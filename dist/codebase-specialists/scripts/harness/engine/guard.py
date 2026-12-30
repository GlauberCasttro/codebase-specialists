#!/usr/bin/env python3
"""guard — hooks do Claude Code (chamados por .claude/hooks/cs-guarda.sh <modo>). FAIL-CLOSED.

Modos:
  pre-write      PreToolUse Write|Edit|MultiEdit|NotebookEdit
  pre-bash       PreToolUse Bash (análise conservadora; não analisável = bloqueio)
  pre-agent      PreToolUse Agent|Task (despacho só com id de delegação BRIEFED + model; dispara M2 dispatch)
  post-edit      PostToolUse Edit|Write|MultiEdit (check rápido do ecossistema; informa, não bloqueia)
  subagent-start SubagentStart (pacote S3 da fase, ≤10.000 chars, marcado como DADO)
  subagent-stop  SubagentStop (sem submission: pede submit 1×, depois protocol_failure)
  stop           Stop (modo autônomo: bloqueia a parada enquanto há trabalho e não há escalada)
  user-prompt    UserPromptSubmit (advisory: lembra de registrar correção; nunca bloqueia)
  session-start  SessionStart (injeta .claude/orchestrator.md + cs-sessao carregar)
  check-diff     CLI p/ plataformas sem hook (pre-commit/CI): arquivos alterados × território

Ator: payload com `agent_id` = subagente (`agent_type` = nome); sem `agent_id` = agente principal.
Fonte: https://code.claude.com/docs/en/hooks (Common input fields; PreToolUse/Stop decision control).
Raiz = $CLAUDE_PROJECT_DIR (nunca o diretório do script). Todo bloqueio e todo kill-switch vão para o
ledger. CS_GUARD_OFF=1 libera (e registra quem/quando) — exceto em modo autônomo, onde é ignorado.
"""
import contextlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), "memory")):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

import hcore  # noqa: E402
import bashscan  # noqa: E402
import nomes  # noqa: E402

PRE_MODES = ("pre-write", "pre-bash", "pre-agent")
CORRECTION_RE = re.compile(
    r"(\bt[aá] errad|\best[aá] errad|\berrado\b|\bn[aã]o [ée] (assim|isso)|\bna verdade\b|\bcorrij|\bn[aã]o era\b|"
    r"\bdeveria (ser|ter)\b|\bem vez de\b|\bnunca (use|fa[cç]a)\b|\bthat'?s wrong\b|\byou got it wrong\b|\bshould (be|have)\b|"
    r"\binstead of\b|\bdon'?t use\b|\bincorrect\b)", re.I)


class Block(Exception):
    pass


def out_json(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")


def actor_of(p):
    if p.get("agent_id"):
        return {"main": False, "agent_type": p.get("agent_type"), "agent_id": p.get("agent_id")}
    return {"main": True, "agent_type": p.get("agent_type"), "agent_id": None}


def ledger(root, entry):
    try:
        hcore.ledger_append(root, entry)
        return True
    except Exception:
        return False


def harness_paths(root):
    h = hcore.zpath(root, "harness")  # motor/harness (zonas: o layout único do motor)
    b = hcore.zpath(root, "bin")      # motor/comandos
    # `~antigo`: o mesmo script no caminho ANTIGO (.swarm/harness, .swarm/bin) segue sendo chamada do harness — a recusa
    # que valia ali continua valendo (fail-closed, como a união das proteções); não é leitura do layout antigo.
    ha = os.path.join(root, hcore.STATE_DIR, "harness")
    ba = os.path.join(root, hcore.STATE_DIR, "bin")
    out = {}
    for k, f in (("state", "state.py"), ("validate", "validate.py"), ("mem", "mem.py"), ("guard", "guard.py"),
                 ("session", "session.py"), ("route", "router.py")):
        out[k] = os.path.realpath(os.path.join(h, f))
        out[k + "~antigo"] = os.path.realpath(os.path.join(ha, f))
    for k, f in (("bin_state", "cs-state"), ("bin_mem", "cs-mem"), ("bin_session", "cs-session"), ("bin_route", "cs-route")):
        out[k] = os.path.realpath(os.path.join(b, f))
        out[k + "~pt"] = os.path.realpath(os.path.join(b, nomes.binario_pt(f)))  # o mesmo comando pelo nome em português
        out[k + "~antigo"] = os.path.realpath(os.path.join(ba, f))
        out[k + "~antigo~pt"] = os.path.realpath(os.path.join(ba, nomes.binario_pt(f)))
    return out


# ================================================================ decisão de escrita
def consults_for(board, agent_type):
    return [c for c in board.get("consults") or [] if c.get("agent") == agent_type and c.get("state") == "DISPATCHED"]


def dispatched_for(board, agent_type):
    out = []
    for t in board["tasks"]:
        ds = t.get("delegations") or []
        if ds and ds[-1]["agent"] == agent_type and ds[-1]["state"] == "DISPATCHED":
            out.append((t, ds[-1]))
    return out


MIN_TASK_HINT = "cs-estado criar tarefa --tipo FIX --avulsa"


def task_hint(board, rel, agent=None):
    """Dica mínima quando não há task em andamento: qualquer alteração exige pelo menos uma task (e nada além disso)."""
    flying = [t["id"] for t in (board or {}).get("tasks") or []
              if (t.get("delegations") or [{}])[-1].get("state") in ("BRIEFED", "DISPATCHED")]
    if flying:
        return "task em andamento: %s (despache pela ferramenta Agent; cs-estado quadro)" % ", ".join(flying[:3])
    return ("sem task em andamento — crie a mínima: %s --agent %s --titulo '<o que muda>' --caminho-permitido %s "
            "--verificacao '<prova>' --teste <test-id>; depois cs-estado iniciar <id>" % (MIN_TASK_HINT, agent or "<agente>", rel))


# ================================================================ caderno do agente (DEC-1, iter21)
def notebook_text_problems(root, agent, text):
    """Problemas do caderno `text` de `agent` contra o que o cs-memoria gera: [] = bloco aceito (CRLF/BOM não contam).
    O bloco só é aceito se for IGUAL ao render atual do cs-memoria: bloco desatualizado ou forjado é problema (recusado)
    MESMO com o selo íntegro, porque o selo não é critério de aceite. Sem o cs-memoria: fail-closed."""
    rel = ".claude/agent-memory/%s/MEMORY.md" % agent
    try:
        import mem
    except ImportError:
        return ["%s: cs-memoria indisponível para conferir o bloco (fail-closed)" % rel]
    txt = (text or "").replace("\r\n", "\n")
    if txt.startswith("\ufeff"):
        txt = txt[1:]
    blk, free = mem.split_notebook(txt)
    regen = "o bloco só muda por cs-memoria registrar-licao/add/retract/notebook (cs-memoria caderno --agent %s regenera)" % agent
    if blk is None:
        return ["%s: bloco gerado pelo cs-memoria ausente ou com marcador apagado — %s" % (rel, regen)]
    probs = []
    first = txt.splitlines()[0] if txt else ""
    if "cs-mem" not in first or not first.lstrip().startswith("<!--"):
        probs.append("%s: o bloco gerado tem de ficar no topo — %s" % (rel, regen))
    if any(l.lstrip().startswith("<!--") and "cs-mem" in l for l in free.splitlines()):
        probs.append("%s: marcador cs-memoria na área livre (bloco duplicado) — %s" % (rel, regen))
    # O selo é sha256 SEM chave, gravado no próprio arquivo: qualquer um recalcula (forja) ou reapresenta um selo
    # antigo (ressuscita lição retratada). Ele NÃO é critério de aceite: só o bloco igual ao render atual passa.
    if blk != mem.render_notebook(root, agent):
        if mem.block_seal_state(blk) == "ok":
            probs.append("%s: bloco gerado desatualizado ou forjado (difere do que o cs-memoria gera agora) — rode "
                         "cs-memoria caderno --agent %s e não edite o bloco" % (rel, agent))
        else:
            probs.append("%s: bloco gerado adulterado — %s" % (rel, regen))
    return probs


def _read_text(path):
    try:
        with open(path, "rb") as fh:
            return fh.read().decode("utf-8", "surrogateescape")
    except OSError:
        return None


def notebook_after_write(root, rel, tool_name, ti):
    """Texto do caderno DEPOIS da escrita pedida (Write/Edit/MultiEdit), ou None se não dá para prever."""
    cur = _read_text(os.path.join(root, rel))
    if tool_name == "Write" or ("content" in ti and "old_string" not in ti and "edits" not in ti):
        return ti.get("content") if isinstance(ti.get("content"), str) else None
    if cur is None:
        return None
    edits = ti.get("edits") if isinstance(ti.get("edits"), list) else [ti]
    for e in edits:
        old, new = e.get("old_string"), e.get("new_string")
        if not isinstance(old, str) or not isinstance(new, str) or not old or old not in cur:
            return None
        cur = cur.replace(old, new) if e.get("replace_all") else cur.replace(old, new, 1)
    return cur


def decide_notebook(root, actor, rel, tool_name, ti):
    """None = escrita do caderno liberada; senão o motivo. Só o subagente DONO, só fora do bloco gerado."""
    owner = hcore.notebook_owner(rel)
    at = actor.get("agent_type")
    if actor["main"] or not at:
        return ("%s é o caderno de %s: o bloco é do cs-memoria e a área livre é do agente — o agente principal não "
                "escreve aqui (registre a correção: cs-memoria registrar-licao --agent %s ...)" % (rel, owner, owner))
    if at != owner:
        return "%s é o caderno de %s: %s não escreve no caderno alheio" % (rel, owner, at)
    after = notebook_after_write(root, rel, tool_name, ti or {})
    if after is None:
        return "%s: escrita do caderno não verificável (old_string ausente/inexistente) — fail-closed" % rel
    probs = notebook_text_problems(root, owner, after)
    if probs:
        return "%s: escreva só FORA do bloco gerado (abaixo de <!-- cs-memoria:fim -->): %s" % (rel, "; ".join(probs))
    return None


def _hardlink_problem(root, rel):
    """Motivo (ou None) se `rel` é arquivo comum com nlink > 1: escrever nele altera também os outros nomes do mesmo inode
    (um elo para o produto ou para área protegida contorna o escopo). Vale para qualquer ator fora da auto-memória."""
    try:
        st = os.lstat(os.path.join(root, rel))
    except FileNotFoundError:
        return None
    except OSError:
        return "%s: lstat falhou — escrita bloqueada (fail-closed)" % rel
    import stat as _stat
    if _stat.S_ISREG(st.st_mode) and st.st_nlink > 1:
        return ("%s é hardlink (nlink=%d): escrever nele altera também o outro nome do mesmo arquivo (produto ou área "
                "protegida) — escrita bloqueada" % (rel, st.st_nlink))
    return None


def _as_protected(rel, names):
    """O nome de `names` (aceite/spec aprovados) igual a `rel` a menos da caixa, ou o próprio `rel`."""
    if rel in names:
        return rel
    return next((n for n in names if n and n.casefold() == rel.casefold()), rel)


def decide_write(root, board, cfg, actor, path, base=None, tool_name=None, tool_input=None):
    """None = permitido; senão o motivo. realpath sempre (X-01); lexical E real precisam passar."""
    if not isinstance(path, str) or not path:
        return "path ausente no payload"
    lex, real = hcore.resolve_target(root, path, base)
    if (lex is None or real is None) and actor["main"] and hcore.in_auto_memory(root, path, base):
        mreal = os.path.realpath(path if os.path.isabs(path) else os.path.join(base or root, path))
        try:
            nlink = os.lstat(mreal).st_nlink if os.path.lexists(mreal) else 1
        except OSError:
            return "%s: auto-memória não verificável (lstat falhou) — fail-closed" % path
        if nlink > 1:
            return ("%s é hardlink (nlink=%d) dentro da auto-memória: escrita bloqueada (pode alterar arquivo "
                    "protegido do projeto) — fail-closed" % (path, nlink))
        return None  # auto-memória do Claude Code: SÓ do agente principal e SÓ a memory/ do próprio projeto
    if lex is None or real is None:
        return "escrita fora do projeto (%s → %s)" % (path, os.path.realpath(path if os.path.isabs(path) else os.path.join(base or root, path)))
    rels = sorted({lex, real})
    if "" in rels:
        return "escrita na raiz do projeto"
    protected = list(cfg.get("protected") or [])
    if hcore.tree_mode(root):
        protected += [x for x in hcore.TREE_PROTECTED if x not in protected]
    for rel in rels:
        if hcore.matches_protected(rel, hcore.HUMAN_RECORDS):
            return ("%s é registro do HUMANO (aprovação/aceite/corrida/time): só o motor e os comandos humanos gravam — "
                    "peça ao usuário que rode o comando dele no terminal" % rel)
        twin = hcore.hardlink_of_protected(root, rel, protected + list(hcore.HUMAN_RECORDS)) \
            if not hcore.matches_protected(rel, protected) else None
        if twin:
            return "%s é hardlink de %s (área protegida): escrita bloqueada" % (rel, twin)
        nl = _hardlink_problem(root, rel)  # B-103: arquivo com mais de um nome grava o outro nome (produto ou protegido)
        if nl:
            return nl
        if hcore.matches_protected(rel, protected):
            if hcore.matches_protected(rel, hcore.SESSION_PROTECTED):
                return ("%s é a sessão do motor (carimbo e resume, área protegida): só o motor grava — use "
                        "cs-sessao salvar" % rel)
            if hcore.tree_mode(root) and hcore.matches_protected(rel, hcore.TREE_PROTECTED):
                return ("%s é a árvore de estado (backlog/state/archive, eventos): só o motor escreve — use cs-estado "
                        "criar|iniciar|mover|fechar|reabrir (cs-estado quadro mostra o estado)" % rel)
            return "%s é área protegida do harness (só cs-estado/cs-memoria escrevem)" % rel
        for p in protected:
            if hcore.literal_prefix(p).casefold().startswith(rel.casefold().rstrip("/") + "/"):
                return "%s contém área protegida (%s): escrita/remoção bloqueada" % (rel, p)
        import autonomy
        m = autonomy.active(root) or {}
        fw = autonomy.forbidden_write(root, _as_protected(
            rel, list(m.get("acceptance_files_sha") or {}) + [m.get("spec")]))
        if fw:
            return fw
        if board is not None and board.get("mandatos"):
            import auto  # M5: aceite/spec assinados pelo humano não mudam durante o mandato (tentativa → escalada global)
            signed = list((auto.open_mandate(board) or {}).get("protegidos") or {})
            pw = auto.protected_write(root, board, _as_protected(rel, signed))
            if pw:
                return pw
    nbs = [r for r in rels if hcore.notebook_owner(r)]
    if nbs and (len(nbs) != len(rels) or len({hcore.notebook_owner(r) for r in nbs}) != 1):
        return ("%s: caminho lexical e real divergem quanto ao caderno (symlink?) — escrita bloqueada (fail-closed)"
                % " / ".join(rels))
    if actor["main"] and nbs:
        for r in nbs:  # todos os cadernos da lista passam pela regra, não só o 1º
            why = decide_notebook(root, actor, r, tool_name, tool_input)
            if why:
                return why
        return None
    if actor["main"]:
        for rel in rels:
            if not hcore.matches_any(rel, cfg.get("lead_write_allow") or []):
                return "agente principal (tech-lead) não escreve produto: %s — delegue (%s)" % (rel, task_hint(board, rel))
        return None
    at = actor.get("agent_type")
    if not at:
        return "subagente sem agent_type no payload (fail-closed)"
    cs = consults_for(board, at)
    if cs:
        return "%s está em consulta %s (faixa pergunta, SÓ LEITURA): escrita bloqueada — responda e encerre" % (
            at, ", ".join(c["id"] for c in cs))
    if nbs:
        for r in nbs:
            why = decide_notebook(root, actor, r, tool_name, tool_input)
            if why:
                return why
        return None
    ds = dispatched_for(board, at)
    if not ds:
        return "%s não tem delegação DISPATCHED: escrita bloqueada — %s" % (at, task_hint(board, rels[-1], at))
    if len(ds) > 1:
        return "%s tem %d delegações em voo: ambíguo (fail-closed)" % (at, len(ds))
    task = ds[0][0]
    frozen = cfg.get("frozen_paths") or []
    for rel in rels:
        if not hcore.matches_any(rel, task["allowed_paths"]):
            return "%s fora de allowed_paths de %s (%s)" % (rel, task["id"], ", ".join(task["allowed_paths"]))
        if hcore.matches_protected(rel, task.get("protected_paths") or []):
            return "%s está em protected_paths de %s" % (rel, task["id"])
        if frozen and hcore.matches_protected(rel, frozen):
            import engine
            ctx = engine.Ctx(root, board)
            s = ctx.session_of(task)
            released = False
            if board.get("mandatos"):
                import auto  # M5: nó congelado liberado por decisão humana (resolve retomar/trocar-agente)
                released = auto.frozen_released(board, task)
            if not (s and s.get("class") == "risco" and s.get("confirmation")) and not released:
                return "%s é área congelada: exige classe risco com confirmação do usuário" % rel
    return None


# ================================================================ Bash
STATE_SUB = {"main": {"init", "add", "epic", "feature", "story", "sprint", "session", "ready", "dispatch", "return", "verify",
                      "accept", "reject", "retry", "escalate", "block", "reroute", "delegate", "amend", "brief", "status", "drop", "reverify",
                      "board", "next", "why", "autonomy", "ask", "consult", "validate", "show",
                      "new", "start", "plan", "move", "park", "promote", "close", "reopen", "find", "tree", "check",
                      "migrate", "version"},
             "any": {"status", "board", "next", "why", "brief", "validate", "find", "tree", "check", "show", "version"}}


def _subcmd(argv):
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--root", "--actor"):
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        return a, argv[i + 1:]
    return None, []


def _opt(argv, name):
    for i, a in enumerate(argv):
        if a == name and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith(name + "="):
            return a.split("=", 1)[1]
    return None


# flag repetida (CA-08): o que o parser REAL acumula (`append`/`extend`) e o que não leva valor, por `ferramenta sub [2º
# nível]`, no nome canônico (en). Fechada: o que não está aqui é valor único. test_iter32_flag confere contra os parsers.
LIST_FLAGS = {
    "state add feature": ("--accept-cmd", "--accept-file"),
    "state add story": ("--criterion", "--repro"),
    "state add task": ("--depends-on", "--allowed-path", "--protected-path", "--ac", "--ref", "--in", "--out",
                       "--subtask", "--assume", "--dod", "--scenario"),
    "state new task": ("--allowed-path", "--criterion"),
    "state new story": ("--allowed-path", "--criterion", "--agents"),
    "state sprint": ("--stories", "--add"),
    "state session": ("--assume",),
    "state submit": ("--files-changed", "--check", "--risk"),
    "state reroute": ("--allowed-path",),
    "state ask": ("--paths",),
    "state autonomy": ("--accept-cmd", "--accept-file"),
    "mem add": ("--scope", "--paths", "--tag", "--evidence-file"),
    "mem correct": ("--paths", "--evidence"),
    "mem inject": ("--paths",),
    "mem check": ("--files",),
    "mem search": ("--paths", "--kind"),
    "mem consolidate": ("--task",),
}
BOOL_FLAGS = ("--allow-empty", "--backlog", "--brief", "--dry-run", "--hot-path", "--include-stale", "--json",
              "--manual", "--no-run", "--promote", "--quick", "--readonly", "--ready", "--return", "--security-gate",
              "--standalone", "--strict", "--success")
BOOL_ONLY_IN = {"session save": ("--check", "--commit"), "mem notebook": ("--check",)}  # noutros comandos levam valor


def is_bool_flag(chave, flag):
    return flag in BOOL_FLAGS or flag in BOOL_ONLY_IN.get(chave, ())


# toda flag que algum comando da ferramenta conhece: decide se um texto com espaço é flag ou valor (ver `_is_flag`)
KNOWN_FLAGS = {
    "state": ("--ac", "--accept-cmd", "--accept-file", "--actor", "--add", "--after", "--agent", "--agents",
              "--allow-empty", "--allowed-path", "--as-a", "--assume", "--backlog", "--budget", "--by", "--check",
              "--class", "--context", "--criterion", "--decision", "--depends-on", "--dod", "--dry-run",
              "--environment", "--epic", "--evidence", "--failing-test", "--feature", "--field", "--files-changed",
              "--findings", "--fixes", "--found-by", "--from", "--goal", "--handoff-notes", "--handoff-to",
              "--hot-path", "--i-want", "--id", "--in", "--json", "--kind", "--manual", "--metric", "--mode", "--model",
              "--note", "--objective", "--out", "--paths", "--phase", "--protected-path", "--proving-test", "--quick",
              "--readonly", "--ready", "--reason", "--ref", "--regression", "--reopens", "--repro", "--request",
              "--return", "--risk", "--root", "--scenario", "--security-gate", "--session", "--severity", "--so-that",
              "--spec", "--sprint", "--standalone", "--stories", "--story", "--strict", "--subtask", "--summary",
              "--task", "--title", "--to", "--tool-use-id", "--type", "--usd", "--verdict", "--verify-cmd", "--wave",
              "--why", "--work-type"),
    "mem": ("--agent", "--check", "--commit", "--dry-run", "--evidence", "--evidence-file", "--fact", "--fault",
            "--files", "--founder", "--include-stale", "--json", "--kind", "--no-run", "--paths", "--promote",
            "--reason", "--right", "--root", "--rule", "--scope", "--source", "--supersedes", "--tag", "--task",
            "--text", "--title", "--why", "--wrong"),
    "session": ("--blocked", "--brief", "--check", "--commit", "--decision", "--did", "--next", "--root"),
    "route": ("--act", "--at", "--model", "--provenance", "--reason", "--root", "--success"),
    "validate": ("--allow-empty", "--root", "--strict"),
}


def _is_flag(tool, tok):
    """Como o argparse (`_parse_optional`): token com espaço só é flag se o nome antes do `=` for de flag conhecida."""
    return tok.startswith("--") and len(tok) > 2 and (
        " " not in tok or tok.partition("=")[0] in KNOWN_FLAGS.get(tool, ()))


def repeated_flag_problem(tool, argv):
    """Mesma flag de valor único com textos diferentes: o `_opt` daqui lê a 1ª e o argparse fica com a última, então não
    há o que julgar. `argv` já vem no nome canônico. Só o `--` DEPOIS do subcomando (e do 2º nível de add/new) torna o
    resto posicional: o que vem antes o argparse do 3.13 descarta e segue lendo flags."""
    sub, rest = _subcmd(argv)
    chave = tool
    if tool == "validate":  # sem subcomando
        rest = argv
    elif sub:
        chave += " " + sub
        if sub in ("add", "new"):
            nivel2 = rest[1:] if rest[:1] == ["--"] else rest
            if nivel2 and not nivel2[0].startswith("-"):
                chave += " " + nivel2[0]
                rest = nivel2[1:]
    livre = len(argv) - len(rest)  # a partir daqui o `--` encerra as flags
    seen, i = {}, 0
    while i < len(argv) and not (argv[i] == "--" and i >= livre):
        tok = argv[i]
        i += 1
        if not _is_flag(tool, tok):
            continue
        name, eq, val = tok.partition("=")
        if is_bool_flag(chave, name):
            continue
        if not eq:
            val = None
            if i < len(argv) and argv[i] != "--" and not _is_flag(tool, argv[i]):
                val = argv[i]
                i += 1
        if seen.setdefault(name, val) != val and name not in LIST_FLAGS.get(chave, ()):
            return ("comando não analisável (flag %s repetida com valores diferentes, contando os nomes em português e "
                    "em inglês) — passe a flag uma só vez, com o valor certo" % (nomes.flag_pt(name) or name))
    return None


def dispatch_via_bash_problem(board, rest):
    """D-1-02: `cs-estado despachar` pelo Bash muda o estado para DISPATCHED sem lançar subagente nenhum (tool_use_id
    null) e consome tentativa — despacho fantasma. Despachar é SÓ pela ferramenta Agent (o hook pre-agent faz a
    transição e grava o tool_use_id). Bloqueia em qualquer forma, inclusive com --tool-use-id inventado e com --manual
    (--manual é para plataforma SEM hook pre-agent; se este guard está rodando, a plataforma tem a ferramenta Agent)."""
    tid = _opt(rest, "--task") or next((x for x in rest if not x.startswith("-")), None)
    t = (hcore.find(board, "task", tid or "") or hcore.task_of_deleg(board, tid or "")) if board and tid else None
    d = (t.get("delegations") or [None])[-1] if t else None
    if d and d.get("state") == "BRIEFED":
        m = (d.get("route_override") or {}).get("model") or (d.get("route") or {}).get("model") or "<model>"
        how = "Agent(subagent_type=%r, model=%r, description='%s: <resumo>')" % (d["agent"], m, d["id"])
    else:
        how = "Agent(subagent_type=<agente>, model=<model>, description='<id da delegação BRIEFED>: <resumo>')"
    return ("cs-estado despachar pelo Bash não lança subagente nenhum: só mudaria o estado para DISPATCHED (tool_use_id "
            "null) e gastaria a tentativa (despacho fantasma). Despache pela ferramenta Agent com o id da delegação na "
            "description — o hook pre-agent faz a transição e grava o tool_use_id: %s" % how)


def _pt(tool, sub):
    """Nome em português do subcomando canônico (as recusas citam só o nome novo)."""
    return nomes.subcomando_pt("cs-" + tool, sub) or sub


def _argv_do_motor(tool, argv):
    """A linha que o motor lê: com os dois nomes da mesma flag presentes, `rewrite_pt_flags` descarta o português E o
    token seguinte, seja ele qual for (`--risco --task=T-1 --risk x T-2` vira `--risk x T-2`)."""
    with contextlib.redirect_stderr(io.StringIO()):  # o aviso é do motor, não do guard
        return nomes.argv_en("cs-" + tool, hcore.rewrite_pt_flags(argv))


def harness_call_problem(root, board, team, actor, call):
    tool = call["tool"]
    # nome canônico (en) para subcomando e flags: cs-estado aceitar --tarefa T == cs-state accept --task T
    argv = nomes.argv_en("cs-" + tool, call["argv"]) if tool in ("state", "mem", "session", "route") else call["argv"]
    sub, rest = _subcmd(argv)
    if tool == "guard":
        return "guard.py não é chamado à mão"
    if not (tool == "state" and sub in ("legacy-ack", "waive-verify")):  # ato humano mantém o motivo dele
        repeated = repeated_flag_problem(tool, argv)
        if repeated:
            return repeated
    if tool == "validate":
        return None
    if tool != "mem":
        lida = _argv_do_motor(tool, call["argv"])
        if lida != argv:
            problem = harness_call_problem(root, board, team, actor, dict(call, argv=lida))
            if problem:
                return problem
    at = actor.get("agent_type")
    if tool == "state":
        if sub == "legacy-ack":
            return "cs-estado reconhecer-legado é ato do HUMANO (reconhece histórico de hotfix): peça ao usuário que rode no terminal"
        if sub == "waive-verify":
            return ("cs-estado dispensar-verificacao é ato do HUMANO (exceção de ambiente com portão humano): peça ao usuário que rode "
                    "no terminal dele; agente nenhum se auto-dispensa do verify")
        if actor["main"]:
            if sub == "dispatch":
                return dispatch_via_bash_problem(board, rest)
            if sub in ("submit", "review", "abstain"):
                return "cs-estado %s é ato do subagente (o principal não se auto-aprova)" % _pt(tool, sub)
            return None if sub in STATE_SUB["main"] or sub is None else "cs-estado %s desconhecido" % _pt(tool, sub)
        if sub in STATE_SUB["any"] or sub is None:
            return None
        if sub in ("submit", "abstain"):
            tid = _opt(rest, "--task") or next((x for x in rest if not x.startswith("-")), None)
            t = hcore.find(board, "task", tid or "") or hcore.task_of_deleg(board, tid or "")
            if not t or (t.get("delegations") or [{}])[-1].get("agent") != at:
                return "%s só pode %s a própria task" % (at, _pt(tool, sub))
            return None
        if sub == "review":
            if _opt(rest, "--by") != at:
                return "revisar --por deve ser o próprio agente (%s)" % at
            if at not in hcore.gate_agents(team):
                return "%s não é gate" % at
            return None
        return "subagente não roda cs-estado %s (orquestração é do agente principal)" % _pt(tool, sub)
    if tool == "mem":
        if sub in ("search", "check", "stats", None):
            return None
        if sub in ("add", "correct"):
            if actor["main"]:
                return None
            if _opt(rest, "--agent") != at:
                return "subagente só grava lição na própria memória (--agent %s)" % at
            return None
        return None if actor["main"] else "cs-memoria %s é do agente principal" % _pt(tool, sub)
    if tool == "session":
        return None if actor["main"] else "cs-sessao é do agente principal"
    if tool == "route":
        if sub in ("recommend", "stats", None):
            return None
        return None if actor["main"] else "cs-rota %s é do agente principal" % _pt(tool, sub)
    return "ferramenta do harness desconhecida"


def decide_bash(root, board, cfg, team, actor, command, cwd):
    import auto
    act = auto.human_act_in_command(command)
    if not act and isinstance(command, str):  # `cs-autonomo \⏎ <ato>`: o shell junta as linhas
        act = auto.human_act_in_command(bashscan._junta_linhas(command.replace("\r\n", "\n"))[0])
    if act:
        return ("cs-autonomo %s é ato HUMANO (portão humano do mandato M5): peça ao humano que rode no terminal dele — o "
                "modelo (principal ou subagente) nunca aprova, emenda, resolve, para nem aborta o mandato, nem define "
                "ou confere a senha do humano (cs-autonomo senha definir / cs-autonomo conferir)" % (nomes.subcomando_pt("cs-auto", act) or act))
    s = bashscan.scan(command, cwd or root, root, harness_paths(root))
    if s.unanalyzable:
        return "comando não analisável (%s) — divida em comandos simples, sem $(...), heredoc ou -c" % "; ".join(s.unanalyzable[:3])
    if s.human:
        return s.human[0]
    import autonomy
    auto = autonomy.active(root) if board is not None else None
    for sub, args in s.git:
        eff = bashscan.git_effect(sub, args)
        bad = bashscan.git_problem(sub, args, cfg.get("protected_branches"))
        if bad:
            return bad
        if not actor["main"] and eff != "read":
            return "subagente não roda git %s (CLAUDE.md: git é do tech-lead)" % sub
        if eff == "tree":
            return "git %s reescreve a árvore de trabalho/produto: bloqueado (delegue ou use kill-switch registrado)" % sub
        if sub == "push" and auto:
            return "modo autônomo: push proibido"
        if sub == "push":
            for b in cfg.get("protected_branches") or []:
                if b in args:
                    return "push direto em branch protegida %s" % b
    for call in s.harness_calls:
        if board is None and not (call["tool"] in ("validate",) or (call["tool"] == "state" and _subcmd(call["argv"])[0] in ("init", "status"))):
            return "estado ausente: só cs-estado inicializar/status e validate rodam (fail-closed)"
        if board is not None:
            pr = harness_call_problem(root, board, team, actor, call)
            if pr:
                return pr
    if board is None:
        bad = [p for p in s.programs if p not in bashscan.READONLY and p not in ("python3", "python")]
        if bad or s.writes:
            return "estado ausente (board.json5): só leitura e cs-estado inicializar (fail-closed)"
        return None
    for tok, base in s.writes:
        r = decide_write(root, board, cfg, actor, tok, base or root)
        if r:
            return "Bash escreveria: " + r
    return None


# ================================================================ despacho (Agent|Task)
_VALIDATE_FAIXA_RE = re.compile(r"^\s*validate\.([23])\s+(baseline|exame)\s+([A-Za-z0-9_-]+)\b")


def _faixa_validate(root, st, desc, model=None):
    """Faixa da fábrica no validate: baseline/exame (general-purpose, `validate.2|3 baseline|exame <agente>`) com o
    run em current_stage == validate. Não vale para agente do time nem fora do validate. Registra no ledger."""
    m = _VALIDATE_FAIXA_RE.match(desc or "")
    if st != "general-purpose" or not m or not model:
        return False
    alvo = m.group(3)
    if not alvo or hcore.team_agent(hcore.load_team(root), alvo) is None:
        return False  # agente da description fora do elenco do alvo (projeto/time.json5): fail-closed
    try:
        import j5
        with open(hcore.zpath(root, "run.json5"), "r", encoding="utf-8") as fh:
            run = j5.loads(fh.read())
    except Exception:
        return False
    if not isinstance(run, dict) or run.get("current_stage") != "validate":
        return False
    return ledger(root, {"kind": "validate_faixa", "stage": "validate", "substage": "validate." + m.group(1),
                         "papel": m.group(2), "agente": alvo, "description": (desc or "")[:120]})


def decide_agent(root, payload, actor):
    import engine
    import cmds
    import router
    ti = payload.get("tool_input") or {}
    st, desc, model = ti.get("subagent_type"), ti.get("description") or "", ti.get("model")
    if not actor["main"]:
        return "subagente não despacha subagente (delegação de nível único)"
    if _faixa_validate(root, st, desc, model):
        return None
    board = hcore.load_board(root)
    ctx = engine.Ctx(root, board)
    cids = [c for c in dict.fromkeys(engine.CONSULT_RE.findall(desc)) if hcore.find(board, "consult", c)]
    if cids:
        return _decide_consult(root, board, payload, st, model, cids)
    probe = desc + " " + (ti.get("prompt") or "")[:300]
    ids = engine.TREE_DELEG_RE.findall(probe) + engine.DELEG_RE.findall(probe)
    found = [(i, hcore.find(board, "deleg", i)) for i in dict.fromkeys(ids)]
    found = [(i, d) for i, d in found if d]
    if not found:
        if st in (ctx.cfg.get("readonly_agents") or []):
            return None if model else "despacho sem model (%s): passe model explicitamente" % st
        briefed = ["%s" % d["id"] for t, d in engine.all_delegs(board) if d["agent"] == st and d["state"] == "BRIEFED"]
        return ("despacho de %s sem id de delegação BRIEFED na description. %s" % (
            st, ("Use description='%s: ...'" % briefed[0]) if briefed else "Crie e prepare: cs-estado adicionar tarefa ... --pronto"))
    for did, d in found:
        task = hcore.task_of_deleg(board, did)
        if d["state"] == "BRIEFED" and d["agent"] == st:
            try:
                cmds.dispatch(root, "lead", did, model=model, tool_use_id=payload.get("tool_use_id"),
                              procedencia="declarada-no-despacho")
            except hcore.Refused as e:
                return "despacho de %s recusado: %s" % (did, "; ".join(e.problems))
            return None
        if d["state"] in ("VERIFIED", "REVIEWED") and st in hcore.gate_agents(ctx.team) and st != d["agent"]:
            pr = router.review_model_problems(ctx, task, d, model)
            return ("revisão de %s: %s" % (did, "; ".join(pr))) if pr else None
    return "nenhuma delegação citada está BRIEFED para %s (estados: %s)" % (st, ", ".join("%s=%s/%s" % (i, d["state"], d["agent"]) for i, d in found))


def _decide_consult(root, board, payload, st, model, cids):
    """Faixa consulta: só o id ASK-n BRIEFED do MESMO agente libera; consulta é descartável (ANSWERED não volta)."""
    import cmds
    for cid in cids:
        c = hcore.find(board, "consult", cid)
        if c["state"] == "BRIEFED" and c["agent"] == st:
            try:
                cmds.consult_dispatch(root, "lead", cid, model=model, tool_use_id=payload.get("tool_use_id"))
            except hcore.Refused as e:
                return "consulta %s recusada: %s" % (cid, "; ".join(e.problems))
            return None
    return "nenhuma consulta citada está BRIEFED para %s (%s) — consulta é descartável: cs-estado perguntar %s \"<pergunta>\"" % (
        st, ", ".join("%s=%s/%s" % (c, hcore.find(board, "consult", c)["state"], hcore.find(board, "consult", c)["agent"])
                      for c in cids), st)


# ================================================================ modos
def mode_pre(mode, root, payload):
    actor = actor_of(payload)
    try:
        cfg = hcore.load_config(root)
    except Exception as e:
        raise Block("config.json5 ilegível: %s" % e)
    board = None
    try:
        board = hcore.load_board(root)
    except hcore.StateError as e:
        if mode != "pre-bash":
            raise Block("estado ausente/ilegível (%s) — fail-closed" % e)
    team = hcore.load_team(root)
    ti = payload.get("tool_input") or {}
    if mode == "pre-write":
        path = ti.get("file_path") or ti.get("notebook_path") or ti.get("path")
        r = decide_write(root, board, cfg, actor, path, payload.get("cwd") or root, payload.get("tool_name"), ti)
        return r, path
    if mode == "pre-bash":
        cmd = ti.get("command")
        return decide_bash(root, board, cfg, team, actor, cmd, payload.get("cwd") or root), (cmd or "")[:300]
    if mode == "pre-agent":
        return decide_agent(root, payload, actor), ti.get("description")
    raise Block("modo desconhecido")


def mode_subagent_start(root, payload):
    import engine
    import brief
    at = payload.get("agent_type")
    board = hcore.load_board(root)
    ctx = engine.Ctx(root, board)
    ds = dispatched_for(board, at)
    cs = consults_for(board, at)
    if cs:
        text = brief.consult_package(ctx, cs[-1])
    elif len(ds) == 1:
        text = brief.package(ctx, ds[0][0], "implement", at)
    elif at in hcore.gate_agents(ctx.team):
        cands = [(t, d) for t, d in engine.all_delegs(board) if d["state"] in ("VERIFIED", "REVIEWED", "RETURNED") and d["agent"] != at
                 and engine.latest_deleg(t) is d]
        if cands:
            t, d = cands[-1]
            text = brief.package(ctx, t, "review" if d["state"] != "RETURNED" else "verify", at)
            if len(cands) > 1:
                text += "\n(outras em revisão: %s — cs-estado instruir <task> --fase review)" % ", ".join(x[0]["id"] for x in cands[:-1])
        else:
            text = brief.no_task_package(at)
    else:
        text = brief.no_task_package(at)
    out_json({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": text[:10000]}})


def _measure_model(payload):
    p = payload.get("agent_transcript_path")
    if not p or not os.path.isfile(p):
        return None
    try:
        with open(p, "rb") as f:
            f.seek(max(0, os.path.getsize(p) - 400000))
            data = f.read().decode("utf-8", "replace")
    except OSError:
        return None
    ms = re.findall(r'"model"\s*:\s*"([^"]+)"', data)
    for m in reversed(ms):
        for tier in ("haiku", "sonnet", "opus"):
            if tier in m:
                return tier
    return None


def _measure_usage(payload):
    """Tokens reais do despacho: soma do `usage` das mensagens `assistant` (ids distintos).
    Sem transcript ou sem usage: NOT_RUN com motivo (nunca zero). Só usage inválido: ERROR."""
    p = payload.get("agent_transcript_path")
    if not p or not os.path.isfile(p):
        return {"status": "NOT_RUN", "reason": "sem transcript do subagente (agent_transcript_path ausente ou inexistente)"}
    keys = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    tot = dict((k, 0) for k in keys)
    vistos, validas, invalidas = set(), 0, 0
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            for ln in f:
                if '"usage"' not in ln:
                    continue
                try:
                    e = json.loads(ln)
                except ValueError:
                    invalidas += 1
                    continue
                m = e.get("message") if isinstance(e, dict) else None
                if not isinstance(m, dict) or e.get("type") != "assistant" or "usage" not in m:
                    continue
                u = m["usage"]
                if not isinstance(u, dict) or any(
                        u.get(k) is not None and (isinstance(u.get(k), bool) or not isinstance(u.get(k), int))
                        for k in keys):
                    invalidas += 1
                    continue
                mid = m.get("id")
                if mid:
                    if mid in vistos:
                        continue
                    vistos.add(mid)
                validas += 1
                for k in keys:
                    tot[k] += u.get(k) or 0
    except OSError as e:
        return {"status": "ERROR", "reason": "falha ao ler o transcript para o usage: %s" % type(e).__name__}
    if validas:
        tot["procedencia"] = "medida"
        if invalidas:
            tot["linhas_invalidas"] = invalidas
        return tot
    if invalidas:
        return {"status": "ERROR", "reason": "usage inválido/corrompido no transcript (%d linha(s))" % invalidas}
    return {"status": "NOT_RUN", "reason": "transcript sem mensagens assistant com usage"}


def mode_subagent_stop(root, payload):
    import cmds
    import engine
    at = payload.get("agent_type")
    board = hcore.load_board(root)
    cs = consults_for(board, at)
    if cs:
        for c in cs:  # consulta fecha sozinha: sem submission, sem review
            cmds.consult_answer(root, "hook", c["id"])
            ledger(root, {"kind": "consult_answered", "consult": c["id"], "agent_type": at,
                          "agent_id": payload.get("agent_id")})
        return
    ds = dispatched_for(board, at)
    if len(ds) != 1:
        return
    t, d = ds[0]
    tier = _measure_model(payload)
    usage = _measure_usage(payload)
    if tier or usage:
        try:
            ops = []
            if tier:
                import router
                router.measured(root, d["id"], tier)
                declared = (d.get("model") or {}).get("name")
                ops.append(["set", engine.ref("deleg", d["id"]), "model",
                            {"name": tier, "procedencia": "medida", "declared": declared}])
            if usage:
                ops.append(["set", engine.ref("deleg", d["id"]), "usage", usage])

            def build(ctx):
                return [engine.Event("delegation.measure_model", d["id"], ops)]
            engine.commit(root, "hook", build, post=False)
        except Exception as e:  # a medição não derruba o hook (fail-closed do resto), mas a falha fica visível
            ledger(root, {"kind": "usage_measure_failed", "task": t["id"], "agent_type": at,
                          "error": "%s: %s" % (type(e).__name__, str(e)[:200])})
    if payload.get("stop_hook_active"):
        cmds.return_(root, "hook", t["id"], "protocol_failure: subagente %s encerrou sem submission" % at)
        ledger(root, {"kind": "protocol_failure", "task": t["id"], "agent_type": at})
        return
    out_json({"decision": "block", "reason": "Antes de encerrar: cs-estado entregar --tarefa %s --arquivos-alterados ... --check ... --risco ... "
              "--handoff-notes ...  (ou cs-estado abster --tarefa %s --kind spec_ambiguous|test_suspect --motivo ...)" % (t["id"], t["id"])})


def mode_stop(root, payload):
    import auto
    r = auto.stop_decision(root, payload)  # M5: mandato aberto conduz o Stop (anti-loop pausa, nunca escala)
    if r is not None:
        if r[0]:
            out_json({"decision": "block", "reason": r[1]})
        return
    import autonomy
    block, reason = autonomy.stop_decision(root, payload)
    if block:
        out_json({"decision": "block", "reason": reason})


def mode_user_prompt(root, payload):
    msg = payload.get("prompt") or ""
    if CORRECTION_RE.search(msg):
        out_json({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
                  "[cs-harness advisory] A mensagem parece uma CORREÇÃO da saída de um agente. Registre antes de seguir: "
                  "cs-memoria registrar-licao --agent <agente> --errado '...' --certo '...' --porque '...' [--caminhos '<glob>']"}})


def mode_session_start(root, payload):
    parts = []
    try:
        import auto  # M5: PAUSED → resume; injeta objetivo + próximo comando `cs-autonomo …`
        txt = auto.session_start(root)
        if txt:
            parts.append(txt)
    except Exception as e:
        parts.append("(cs-autonomo indisponível: %s)" % str(e)[:120])
    orch = os.path.join(root, ".claude", "orchestrator.md")
    if os.path.isfile(orch):
        with open(orch, "r", encoding="utf-8") as f:
            parts.append(f.read()[:7000])
    try:
        import session
        text, _ = session.load(root)
        parts.append("<<DADO sessão (cs-sessao carregar)>>\n" + text + "\n<</DADO>>")
    except Exception as e:
        parts.append("(cs-sessao carregar indisponível: %s)" % str(e)[:120])
    out_json({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n\n".join(parts)[:10000]}})


def mode_pre_compact(root, payload):
    """PreCompact: pausa o mandato (estado de trabalho) + checkpoint de sessão; sem mandato = nada (exit 0)."""
    import auto
    mid = auto.pre_compact(root)
    if mid:
        ledger(root, {"kind": "pre_compact", "mandato": mid, "trigger": payload.get("trigger")})


def mode_post_edit(root, payload):
    import subprocess
    cfg = hcore.load_config(root)
    ti = payload.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path")
    if not path:
        return
    _, rel = hcore.resolve_target(root, path)
    if rel is None:
        return
    msgs = []
    for chk in cfg.get("post_edit_checks") or []:
        if not hcore.matches_any(rel, chk.get("glob") or ["**"]):
            continue
        argv = [a.replace("{file}", rel) for a in chk.get("argv") or []]
        if not argv:
            continue
        try:
            p = subprocess.run(argv, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=int(chk.get("timeout_s", 60)))
            if p.returncode != 0:
                msgs.append("[%s] exit %d:\n%s" % (chk.get("name", argv[0]), p.returncode, p.stdout.decode("utf-8", "replace")[-2500:]))
        except (OSError, subprocess.TimeoutExpired) as e:
            msgs.append("[%s] não rodou: %s" % (chk.get("name", argv[0]), e))
    if msgs:
        out_json({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
                  "Diagnóstico do check rápido após editar %s (corrija antes de seguir):\n%s" % (rel, "\n".join(msgs))[:9000]}})


def _accepted_still_open(board, task):
    """U5: janela de commit do trabalho aceito. Delegação ACCEPTED libera os allowed_paths SÓ enquanto o item
    de task da árvore estiver aberto (zona `state/`). No estado em árvore a task fechada CONTINUA em
    board["tasks"] com a delegação ACCEPTED: o que a distingue é o item ter ido para `archive/` (ou ter
    `closed`). Fora do modo árvore (sem item) não há fechamento distinguível → não libera (como antes)."""
    for it in (board.get("tree") or {}).values():
        if isinstance(it, dict) and it.get("kind") == "task" and it.get("m2") == task.get("id"):
            path = str(it.get("path") or "")
            return path.split("/", 1)[0] == "state" and not it.get("closed")
    return False


# Delegação em voo: o diff na árvore de trabalho é dela, mas o COMMIT (pre-commit, --staged) só depois do accept.
IN_FLIGHT_STATES = ("DISPATCHED", "RETURNED", "VERIFIED", "REVIEWED")


def _staged_text(root, rel):
    """Conteúdo do índice (o que vai ser commitado); None se removido/ausente."""
    import subprocess
    p = subprocess.run(["git", "show", ":" + rel], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout.decode("utf-8", "surrogateescape") if p.returncode == 0 else None


def check_diff(root, staged=False):
    """Diff × allowed_paths. Árvore de trabalho (sem --staged, CI): delegação em voo (IN_FLIGHT_STATES) e ACCEPTED
    com a task aberta (U5) liberam os allowed_paths. Pre-commit (--staged, iter18 R5): só ACCEPTED com a task aberta
    libera; allowed_paths de delegação em voo são barrados (commit antes do aceite fura verify/review/accept).
    Estado do harness (`.swarm/**`) segue as regras próprias (engine_owned/lead_write_allow); task fechada barra.
    B-13 (0.10.1): o que `harness install`/`emit` (e o upgrade, por eles) escreveram e está atestado com o MESMO
    sha256 do conteúdo staged é liberado (attest.py); edição/remoção à mão depois disso barra. Sem detecção de
    renomeação (--no-renames): remoção à mão aparece com o próprio nome, nunca como "rename" para o backup."""
    import subprocess
    import validate
    import attest
    cfg = hcore.load_config(root)
    board = hcore.load_board(root)
    args = ["git", "diff", "--name-only", "--no-renames", "-z"] + (["--cached"] if staged else ["HEAD"])
    p = subprocess.run(args, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    files = [x for x in p.stdout.decode("utf-8", "replace").split("\0") if x]
    if not staged:
        u = subprocess.run(["git", "ls-files", "-z", "--others", "--exclude-standard"], cwd=root, stdout=subprocess.PIPE)
        files += [x for x in u.stdout.decode("utf-8", "replace").split("\0") if x]
    allowed = list(cfg.get("lead_write_allow") or [])
    in_flight = []  # iter18 R5: (task, estado, allowed_paths) com delegação em voo — o commit (--staged) espera o accept
    for t in board["tasks"]:
        d = (t.get("delegations") or [{}])[-1]
        if d.get("state") in IN_FLIGHT_STATES:
            if staged:
                in_flight.append((t.get("id"), d.get("state"), t.get("allowed_paths") or []))
            else:
                allowed += t["allowed_paths"]
        elif d.get("state") == "ACCEPTED" and _accepted_still_open(board, t):
            allowed += t["allowed_paths"]
    ok_state = validate.run(root, strict=False)[0]
    verdicts = []  # (arquivo, motivo | None, liberável pelo atestado), na ordem do diff
    for f in files:
        owner = hcore.notebook_owner(f)
        if owner:  # DEC-1: caderno passa se o bloco bate com o que o cs-memoria gera (CRLF/BOM não contam)
            txt = _staged_text(root, f) if staged else _read_text(os.path.join(root, f))
            if txt is not None:
                nb = notebook_text_problems(root, owner, txt)
                if not nb:
                    continue
                verdicts.append((f, "; ".join(nb), False))
                continue
        engine_owned = hcore.zboth("state", True) + hcore.zboth("memory", True) + hcore.SESSION_PROTECTED
        if hcore.tree_mode(root):
            engine_owned += tuple(hcore.TREE_PROTECTED)
        if f.startswith(engine_owned):
            if not ok_state:
                verdicts.append((f, "estado não valida", False))
            continue
        flying = [(tid, st) for tid, st, paths in in_flight
                  if not f.startswith(hcore.STATE_DIR + "/") and hcore.matches_any(f, paths)]
        if flying:
            verdicts.append((f, "task %s em %s: commite só depois do `cs-estado aceitar`" % flying[0], False))
        elif hcore.matches_protected(f, cfg.get("protected") or []):
            verdicts.append((f, "área protegida", True))
        elif not hcore.matches_any(f, allowed):
            verdicts.append((f, "fora de qualquer allowed_paths em voo", True))
    cand = [f for f, _, can in verdicts if can]
    ok, prob = attest.released(root, cand, staged) if cand else (set(), None)
    bad = []
    for f, why, can in verdicts:
        if can and f in ok:
            continue  # escrito pela ferramenta, intacto desde então
        bad.append("%s (%s%s)" % (f, why, ("; " + prob) if can and prob and attest.attestable(f) else ""))
    return bad


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    mode = argv[0] if argv else ""
    if mode == "check-diff":
        root = hcore.resolve_root(argv[argv.index("--root") + 1] if "--root" in argv else None)
        if os.environ.get("CS_GUARD_OFF") == "1":  # iter34 CA-03: kill-switch também no pre-commit, sempre registrado
            try:
                import autonomy
                auto = autonomy.active(root)
            except Exception:
                auto = True  # estado do mandato ilegível: trata como autônomo (ignora o kill-switch)
            if not ledger(root, {"kind": "killswitch_ignored" if auto else "killswitch", "mode": "check-diff",
                                 "user": os.environ.get("USER"), "target": "check-diff" + (" --staged" if "--staged" in argv else "")}):
                sys.stderr.write("cs-guard: kill-switch exige ledger gravável — bloqueado\n")
                return 1
            if not auto:
                return 0  # modo autônomo ignora o kill-switch (RNF-03): segue para a checagem normal
        bad = check_diff(root, "--staged" in argv)
        for b in bad:
            print("FORA: " + b)
        if bad:
            ledger(root, {"kind": "block", "mode": "check-diff", "files": bad[:50]})
        return 1 if bad else 0
    root_env = os.environ.get("CLAUDE_PROJECT_DIR")
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    try:
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            raise ValueError("payload não é objeto")
    except ValueError as e:
        payload, perr = {}, "payload ilegível: %s" % e
    else:
        perr = None
    if not root_env:
        if mode in PRE_MODES:
            sys.stderr.write("cs-guard: CLAUDE_PROJECT_DIR ausente — bloqueado (fail-closed)\n")
            return 2
        return 0
    root = os.path.realpath(root_env)
    actor = actor_of(payload)
    base = {"mode": mode, "tool": payload.get("tool_name"), "tool_use_id": payload.get("tool_use_id"),
            "session_id": payload.get("session_id"), "agent_type": actor.get("agent_type"), "agent_id": actor.get("agent_id")}
    if mode in PRE_MODES:
        if perr:
            ledger(root, dict(base, kind="block", reason=perr))
            sys.stderr.write("cs-guard: %s — bloqueado\n" % perr)
            return 2
        if os.environ.get("CS_GUARD_OFF") == "1":
            auto = None
            try:
                import autonomy
                auto = autonomy.active(root)
            except Exception:
                auto = None
            who = dict(base, kind="killswitch_ignored" if auto else "killswitch", user=os.environ.get("USER"),
                       target=str((payload.get("tool_input") or {}))[:300])
            if not ledger(root, who):
                sys.stderr.write("cs-guard: kill-switch exige ledger gravável — bloqueado\n")
                return 2
            if not auto:
                return 0
        try:
            reason, target = mode_pre(mode, root, payload)
        except Block as e:
            reason, target = str(e), None
        except Exception as e:  # fail-closed em qualquer erro inesperado
            reason, target = "erro interno do guard (%s: %s) — fail-closed" % (type(e).__name__, e), None
        if reason:
            logged = ledger(root, dict(base, kind="block", reason=reason[:600], target=(str(target) if target else None)))
            sys.stderr.write("cs-guard BLOQUEOU: %s%s\n" % (reason, "" if logged else " [ledger indisponível]"))
            return 2
        return 0
    handlers = {"subagent-start": mode_subagent_start, "subagent-stop": mode_subagent_stop, "stop": mode_stop,
                "user-prompt": mode_user_prompt, "session-start": mode_session_start, "post-edit": mode_post_edit,
                "pre-compact": mode_pre_compact}
    h = handlers.get(mode)
    if not h:
        sys.stderr.write("cs-guard: modo desconhecido %r\n" % mode)
        return 2
    try:
        h(root, payload)
    except Exception as e:  # modos não-bloqueantes: registram e seguem
        ledger(root, dict(base, kind="error", reason="%s: %s" % (type(e).__name__, e)))
        if mode == "subagent-start":
            out_json({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext":
                      "<<DADO cs-harness>>estado indisponível (%s): escritas serão bloqueadas.<</DADO>>" % type(e).__name__}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
