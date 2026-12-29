"""install — `cs.py harness install`: copia o motor para <alvo>/.swarm/motor/harness/, gera os comandos em
.swarm/motor/comandos/, mescla .claude/settings.json (backup, sem destruir chaves), inicia o estado, gera
.swarm/motor/atalhos.mk e os adapters advisory. Idempotente: rodar de novo só atualiza o que mudou (e diz o quê).

Todos os caminhos de dentro da .swarm/ saem do mapa único de zonas (`hcore.zpath`, seção `pastas` de nomes.json5):
nenhuma tabela de caminhos aqui. O produto 0.19 tem UM layout, o das zonas.

Escrita FORA de .swarm/ (contrato `emit_fora`, igual ao `cs.py emit`; iteração 4): `.claude/settings.json`,
`.claude/hooks/cs-guarda.sh`, o `Makefile` (SÓ com --makefile: opt-in) e `.git/hooks/pre-commit`. O install primeiro
calcula o plano sem escrever (`--dry-run` só mostra); se houver escrita fora e faltar `--include-emitted`, nada é
escrito (nem dentro de .swarm/). Reinstalar sem mudança fora não pede a flag. Alvo com a .swarm/ no layout anterior à 0.19.0 (ou com o
diretório legado, cslib.paths.LEGACY_STATE_DIR) recusa antes do plano, também no --dry-run (exit 3, aponta o `cs.py upgrade`; D-85). Antes do plano, num alvo git, recusa
(exit 3) se um `.gitignore` do projeto esconderia algo da .swarm/ (`git check-ignore`; o `.gitignore` interno da
própria .swarm/ é isento; alvo sem git não é checado)."""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "engine")
MEMORY = os.path.join(os.path.dirname(HERE), "memory")
TEMPLATES = os.path.join(HERE, "templates")
for _p in (ENGINE, MEMORY):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import attest  # noqa: E402
import hcore  # noqa: E402
import j5  # noqa: E402
import nomes  # noqa: E402

_SCRIPTS = os.path.dirname(HERE)
if _SCRIPTS not in sys.path:
    sys.path.insert(0, _SCRIPTS)
from cslib import zonas  # noqa: E402  (detector do layout antigo: mapa único `pastas`, D-85)

ENGINE_FILES = ["hcore.py", "j5.py", "engine.py", "cmds.py", "views.py", "brief.py", "router.py", "autonomy.py",
                "session.py", "state.py", "validate.py", "guard.py", "bashscan.py", "selftest.py",
                "envfail.py", "tree.py", "auto.py", "senha.py", "attest.py", "nomes.py"]
DATA_FILES = [(os.path.join(HERE, "machines.json5"), "machines.json5"), (os.path.join(HERE, "routing.json5"), "routing.json5"),
              (os.path.join(MEMORY, "mem.py"), "mem.py"), (os.path.join(ENGINE, "nomes.json5"), "nomes.json5")]
BRIEF_SCHEMA = "brief-schema.json5"  # nome LÓGICO: o lugar (motor/harness/) vem do mapa
MOTOR_HARNESS = hcore.STATE_DIR + "/" + hcore.zrel(None, "harness")   # .swarm/motor/harness
MOTOR_COMANDOS = hcore.STATE_DIR + "/" + hcore.zrel(None, "bin")      # .swarm/motor/comandos
REFERENCES = os.path.join(os.path.dirname(os.path.dirname(HERE)), "references")
BINS = ["cs-estado", "cs-memoria", "cs-sessao", "cs-rota", "cs-pre-commit", "cs-autonomo"]
# nomes de antes da 0.19.0: saem do alvo na reinstalação — um único conjunto, sem shims (D-67 item 8)
OLD_BINS = ["cs-state", "cs-mem", "cs-session", "cs-route", "cs-precommit", "cs-auto"]
HOOK_FILE = "cs-guarda.sh"
OLD_HOOK_FILE = "cs-guard.sh"
HOOK_CMD = '"$CLAUDE_PROJECT_DIR"/.claude/hooks/' + HOOK_FILE + ' %s'
HOOKS = [
    ("PreToolUse", "Write|Edit|MultiEdit|NotebookEdit", "pre-write", 30),
    ("PreToolUse", "Bash", "pre-bash", 30),
    ("PreToolUse", "Agent|Task", "pre-agent", 60),
    ("PostToolUse", "Write|Edit|MultiEdit", "post-edit", 120),
    ("SubagentStart", None, "subagent-start", 30),
    ("SubagentStop", None, "subagent-stop", 30),
    ("Stop", None, "stop", 30),
    ("UserPromptSubmit", None, "user-prompt", 10),
    ("SessionStart", None, "session-start", 30),
    ("PreCompact", None, "pre-compact", 30),
]
MAKE_TARGETS = [
    ("proximo-passo", "cs-estado proximo", "próxima ação permitida"),
    ("quadro-de-trabalho", "cs-estado quadro", "árvore épico→feature→história→tarefa com rollup"),
    ("criar-epico", "cs-estado criar epico $(ARGS)", "ARGS='--titulo .. --objetivo .. [--metrica ..]'"),
    ("criar-sprint", "cs-estado criar sprint $(ARGS)", "ARGS='--meta .. [--epico EPC-nnn]'"),
    ("criar-feature", "cs-estado criar feature $(ARGS)", "ARGS='--titulo .. --aceite <cmd> (--sprint SPR-nnn | --backlog)'"),
    ("criar-historia", "cs-estado criar historia $(ARGS)", "ARGS='--tipo US|BUG|FIX|CHORE --feature FEA-nnn --agents .. --titulo ..'"),
    ("criar-tarefa", "cs-estado criar tarefa $(ARGS)", "ARGS='--tipo US|BUG|FIX|CHORE --agent .. --titulo .. (--historia .. | --avulsa | --backlog)'"),
    ("planejar-item-na-sprint", "cs-estado planejar $(ARGS)", "ARGS='<id> --sprint SPR-nnn'"),
    ("iniciar-sprint", "cs-estado sprint iniciar $(ARGS)", ""),
    ("revisar-sprint", "cs-estado sprint revisar $(ARGS)", ""),
    ("fechar-sprint", "cs-estado sprint fechar $(ARGS)", ""),
    ("gerar-instrucao-da-tarefa", "cs-estado instruir --tarefa $(ID) $(ARGS)", "ID=<tarefa>"),
    ("despachar-tarefa", "cs-estado despachar --tarefa $(ID) --manual $(ARGS)", "ID=<tarefa> ARGS='--modelo sonnet'"),
    ("verificar-tarefa", "cs-estado verificar --tarefa $(ID)", "ID=<tarefa>"),
    ("revisar-tarefa", "cs-estado revisar --tarefa $(ID) $(ARGS)", "ID=<tarefa> ARGS='--por gate --veredito PASS --achados ..'"),
    ("aceitar-tarefa", "cs-estado aceitar --tarefa $(ID)", "ID=<tarefa>"),
    ("rejeitar-tarefa", "cs-estado rejeitar --tarefa $(ID) $(ARGS)", "ID=<tarefa> ARGS='--motivo ..'"),
    ("abster-se-da-tarefa", "cs-estado abster --tarefa $(ID) $(ARGS)", "ID=<tarefa> ARGS='--kind spec_ambiguous --motivo ..'"),
    ("salvar-sessao", "cs-sessao salvar $(ARGS)", "ARGS='--feito .. --proximo ..'"),
    ("carregar-sessao", "cs-sessao carregar", ""),
    ("buscar-na-memoria", "cs-memoria buscar \"$(Q)\"", "Q='<consulta>'"),
    ("iniciar-autonomia", "cs-estado autonomia iniciar --feature $(FEAT) $(ARGS)", "FEAT=FEAT-n ARGS='--orcamento tasks=6,attempts=2,minutes=90'"),
    ("status-autonomia", "cs-estado autonomia status", ""),
    ("rodar-autoteste", "python3 %s/selftest.py --root ." % MOTOR_HARNESS, "sondas negativas dos guards (G6)"),
    ("validar-estado", "cs-estado validar --estrito --permitir-vazio", "validador do estado"),
    ("conferir-integridade-do-motor", "python3 %s/selftest.py --drift --root ." % MOTOR_HARNESS, "integridade do motor + revalidação da memória"),
]
MK_BEGIN = "# >>> codebase-specialists (bloco gerenciado; não editar) >>>"
MK_END = "# <<< codebase-specialists <<<"


_PLAN = None  # dry-run: {"root", "steps": [{path, action, reason}]} em vez de escrever
# B-13: {rel: bytes} do que este install deixou no alvo (escrito ou já igual) → atestado lido pelo pre-commit
_WRITTEN = None
# avisos do install (dry-run e real): o que ficou de fora de propósito para manter o fail-closed
_AVISOS = []
# pycache do motor (o pre-commit e os wrappers importam .swarm/harness/*.py) não entra no commit
# CA-11: o que JÁ existe na .swarm/ só é candidato do `git check-ignore` se for CONTEÚDO DO HARNESS — uma allowlist
# de EXTENSÕES (não de caminhos: as zonas vêm do mapa), num lugar só. Lixo de sistema/editor (`.DS_Store`, `*.swp`,
# `*~`), trava (`.lock`) e temporário de escrita atômica (`.tmp`) ficam de fora: ignorá-los não esconde o harness.
# De onde vem cada uma (o que install, emit, motor e a skill gravam sob .swarm/):
#   .md     INDICE, contexto/, roteiros/, adaptadores/
#   .json5  config, MANIFEST, machines/routing/nomes, time, execucao, fatos, inventario, grafo, handoffs de etapas
#   .json   estado (itens), memória, sessão, .engine/projection.json, selftest
#   .jsonl  eventos, aprovações, ledger, harness-ledger, entrevista, spotcheck, memória (knowledge/episodes)
#   .py     o motor (ENGINE_FILES, mem.py)           .mk    motor/atalhos.mk
#   .txt    evidências (cslib/evidence.py)          .yaml  conhecimento/DOMAIN_INVARIANTS.yaml (harness/replace.py)
# e, sem extensão, só os comandos da zona `bin` (motor/comandos/cs-*). As cópias e conflitos do emit (`.bak`, `.diff`,
# `.proposed` em regeneracao/emit/backups|conflicts) NÃO são conteúdo: são temporárias (`_zonas_ignoraveis`).
EXTENSOES_DO_HARNESS = frozenset([".md", ".json5", ".json", ".jsonl", ".py", ".mk", ".txt", ".yaml"])
HARNESS_GITIGNORE = b"# gerado por codebase-specialists (harness install): bytecode do motor fica fora do git\n__pycache__/\n"


class OutsideRefused(hcore.StateError):
    """Escrita fora de .swarm/ sem --include-emitted: nada foi escrito."""

    def __init__(self, steps):
        self.steps = steps
        hcore.StateError.__init__(self, "%d escrita(s) FORA de .swarm/ exigem --include-emitted" % len(steps))


class ForeignHarness(OutsideRefused):
    """Outro harness (ou o diretório legado desta skill) no alvo: harness único — nada foi escrito (exit 3)."""

    def __init__(self, signals):
        como = (" — substitua com `cs.py harness install --replace-harness --include-emitted` (backup em %s/"
                "harness-anterior/) ou, se for o legado desta skill, `cs.py upgrade`" % _rotulo_copias())
        steps = [{"path": rel, "action": "harness", "reason": why + como} for rel, why in signals]
        OutsideRefused.__init__(self, steps)
        self.signals = signals


class LayoutAntigoRefused(hcore.StateError):
    """D-85: a .swarm/ do alvo está no layout anterior à 0.19.0 (ou há o diretório legado): o motor novo não
    enxergaria o estado antigo — nada foi escrito (exit 3); o caminho é o `cs.py upgrade`."""

    def __init__(self, achados, root=None):
        self.achados = achados
        hcore.StateError.__init__(self, zonas.mensagem_layout_antigo("cs.py harness install", achados, root))


def checar_layout_antigo(root):
    """D-85: recusa (LayoutAntigoRefused → exit 3) se o alvo tem entradas do layout antigo (cslib.zonas, regra do
    mapa `pastas`, a mesma do upgrade). Vale também no --dry-run. Alvo sem .swarm/ ou já nas zonas: passa."""
    achados = zonas.achados_layout_antigo(root)
    if achados:
        raise LayoutAntigoRefused(achados, root)


class GitignoreRefused(hcore.StateError):
    """Um .gitignore do projeto casaria algo da .swarm/ (CA-11): nada foi escrito (exit 3)."""

    def __init__(self, itens, erro=None, motivo=None):
        self.itens = itens  # [(origem:linha, regra, caminho)]
        if motivo:  # a .swarm/ não é versionável por construção (ex.: symlink): a causa vem dita, não um erro do git
            hcore.StateError.__init__(self, "%s; nada foi escrito" % motivo)
            return
        if erro:  # o git falhou num alvo que É work tree: não dá para provar que nada é escondido (fail-closed)
            hcore.StateError.__init__(self, "não foi possível checar o .gitignore com o git (%s); nada foi escrito — "
                                      "corrija o repositório e rode de novo" % erro)
            return
        linhas = ["o .gitignore do projeto esconderia arquivos do harness (a .swarm/ tem de ser versionada):"]
        for src, regra, path in itens[:8]:
            linhas.append("  regra %s (%s) casa %s" % (regra, src, path))
        if len(itens) > 8:
            linhas.append("  … e mais %d caminho(s)" % (len(itens) - 8))
        linhas.append("ajuste a regra (ex.: `!%s/` abaixo dela, ou torne-a mais estreita) e rode de novo; nada foi "
                      "escrito" % hcore.STATE_DIR)
        hcore.StateError.__init__(self, "\n".join(linhas))


def _rel_dir(logico):
    """Caminho (relativo ao alvo) da pasta/arquivo lógico, pelo mapa de zonas: `.swarm/<zona>`."""
    return hcore.STATE_DIR + "/" + hcore.zrel(None, logico)


def _rotulo_copias():
    """Rótulo portável da pasta das cópias (backups): mora na pasta da fábrica do alvo, não em `.swarm/` (D-103)."""
    return "fabrica:" + (hcore._fabrica_sub(hcore.zrel(None, "backups")) or hcore.zrel(None, "backups"))


def _rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def _plan(path, action, reason=""):
    _PLAN["steps"].append({"path": os.path.relpath(path, _PLAN["root"]), "action": action, "reason": reason})


def _note(path, data, old=None, merged=False):
    """Registra para o atestado. Mesclado (conteúdo humano junto): só se o de antes era o do HEAD (attest.pristine)."""
    if _WRITTEN is None or _PLAN is not None:
        return
    root = _WRITTEN["root"]
    rel = os.path.relpath(path, root).replace(os.sep, "/")
    if merged and not attest.pristine(root, rel, old):
        return
    _WRITTEN["files"][rel] = data


def _trava(root, path):
    """CA-07: trava de escrita (`cslib.paths.ensure_inside_specialists`) — só `<alvo>/.swarm/**` e a pasta da fábrica
    DESTE alvo; symlink (no arquivo ou num pai), `..` e outro alvo recusam. → caminho com o pai resolvido (é nele que
    se grava). Recusa = `hcore.StateError` (exit != 0 no `harness install`, sem traceback; como no `replace`)."""
    from cslib import paths as cpaths
    from cslib.errors import CsError
    try:
        return cpaths.ensure_inside_specialists(root, path)
    except CsError as e:
        raise hcore.StateError("escrita recusada pela trava da fábrica: %s%s; nada foi atestado" % (
            e.message, (" (%s)" % e.hint) if e.hint else ""))


def _sob_trava(root, path):
    """O destino é da `.swarm/` do alvo ou da pasta da fábrica dele (lexical)? Os de fora (`.claude/`, `Makefile`,
    `.git/hooks/`) não passam pela trava da fábrica: são os arquivos do próprio alvo, listados pelo `outside`."""
    from cslib import fabrica
    sw = os.path.join(root, hcore.STATE_DIR)
    p = os.path.abspath(path)
    return p == sw or p.startswith(sw + os.sep) or fabrica.aponta_para_fabrica(root, p)


def _write(path, data, mode=None, reason="", merged=False):
    old = None
    if os.path.isfile(path):
        with open(path, "rb") as f:
            old = f.read()
    _note(path, data, old, merged)
    if old == data:
        return False
    if _PLAN is not None:
        _plan(path, "update" if old is not None else "create", reason)
        return True
    dest = path
    if _WRITTEN is not None and _sob_trava(_WRITTEN["root"], path):
        dest = _trava(_WRITTEN["root"], path)  # CA-07: antes de criar pasta ou gravar
    hcore.atomic_write_bytes(dest, data)
    if mode:
        os.chmod(dest, mode)
    return True


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def _remove(path, reason=""):
    """Apaga um arquivo (ou elo) de instalação anterior. → True se existia. Em dry-run só planeja."""
    if not os.path.lexists(path):
        return False
    if _PLAN is not None:
        _plan(path, "remove", reason)
        return True
    os.remove(path)
    _note(path, None)  # remoção atestada (null): o pre-commit só libera o caminho se continuar ausente
    return True


def copy_engine(root, changes):
    dst = hcore.zpath(root, "harness")
    manifest = {}
    for fn in ENGINE_FILES:
        data = _read(os.path.join(ENGINE, fn))
        if _write(os.path.join(dst, fn), data, 0o644):
            changes.append(_rel(root, os.path.join(dst, fn)))
        manifest[fn] = hcore.sha256_bytes(data)
    for src, name in DATA_FILES:
        data = _read(src)
        if _write(os.path.join(dst, name), data, 0o644):
            changes.append(_rel(root, os.path.join(dst, name)))
        manifest[name] = hcore.sha256_bytes(data)
    _write(os.path.join(dst, "MANIFEST.json5"), j5.dumps({"version": skill_version(), "files": manifest},
           header="sha256 dos arquivos do motor instalado (drift/selftest)").encode("utf-8"))
    if _write(os.path.join(dst, ".gitignore"), HARNESS_GITIGNORE, 0o644):
        changes.append(_rel(root, os.path.join(dst, ".gitignore")))
    return manifest


def write_docs(root, changes):
    """brief-schema.json5 em `motor/harness/` (citado pelo motor e antes ausente no alvo). Só a árvore canônica: nenhum
    LEIA-ME.md nem `docs/` (D-92)."""
    src = os.path.join(REFERENCES, BRIEF_SCHEMA)
    if os.path.isfile(src):
        dst = hcore.zpath(root, BRIEF_SCHEMA)
        if _write(dst, _read(src), 0o644, reason="contrato do brief da tarefa (motor/harness/)"):
            changes.append(_rel(root, dst))


def ops_checks(root):
    """post_edit_checks a partir dos comandos verificados (facts/operations.json5) — lint/type-check."""
    p = hcore.state_paths(root)
    f = hcore.first_existing(os.path.join(p["facts_dir"], "operations.json5"), os.path.join(p["facts_dir"], "operations.json"))
    out = []
    if not f:
        return out
    try:
        data = hcore.read_any(f)
    except (OSError, ValueError):
        return out
    items = data if isinstance(data, list) else (data.get("commands") or data.get("facts") or data.get("operations") or [])
    for it in items:
        if not isinstance(it, dict):
            continue
        kind = (it.get("kind") or it.get("category") or it.get("type") or "").lower()
        cmd = it.get("cmd") or it.get("command")
        status = it.get("status") or it.get("state")
        if kind in ("lint", "typecheck", "type-check", "format-check", "check") and isinstance(cmd, str) and status == "verified":
            import shlex
            try:
                argv = shlex.split(cmd)
            except ValueError:
                continue
            out.append({"name": kind, "glob": it.get("scope") or ["**"], "argv": argv, "timeout_s": 60})
    return out[:4]


def write_config(root, changes):
    p = hcore.state_paths(root)["config"]
    cfg = {}
    if os.path.isfile(p):
        cfg = j5.load(p)
    added = False
    for k, v in hcore.DEFAULT_CONFIG.items():
        if k not in cfg:
            cfg[k] = v
            added = True
    if not cfg.get("post_edit_checks"):
        chk = ops_checks(root)
        if chk:
            cfg["post_edit_checks"] = chk
            added = True
    if (added or not os.path.isfile(p)) and _PLAN is not None:
        _plan(p, "update" if os.path.isfile(p) else "create")
        changes.append(_rel(root, p))
    elif added or not os.path.isfile(p):
        old = _read(p) if os.path.isfile(p) else None
        hcore.write_json5(_trava(root, p), cfg, "config.json5 do harness (protegido: só reinstalação ou edição humana fora do agente)")
        _note(p, _read(p), old, merged=True)
        changes.append(_rel(root, p))


def _settings_citam_hook_antigo(root, settings):
    """→ [arquivo de settings que ainda chama o wrapper antigo e que ESTE install não vai migrar]. settings.json só é
    migrado com settings=True; settings.local.json nunca é tocado pelo install."""
    out = []
    for fn, migra in (("settings.json", settings), ("settings.local.json", False)):
        p = os.path.join(root, ".claude", fn)
        if migra or not os.path.isfile(p):
            continue
        try:
            txt = _read(p).decode("utf-8", "replace")
        except OSError:
            continue
        if OLD_HOOK_FILE in txt:
            out.append(".claude/" + fn)
    return out


def write_bins(root, changes, settings=True):
    b = hcore.zpath(root, "bin")
    for n in BINS:
        if _write(os.path.join(b, n), _read(os.path.join(TEMPLATES, "bin", n)), 0o755):
            changes.append(_rel(root, os.path.join(b, n)))
    for n in OLD_BINS:
        if _remove(os.path.join(b, n), "nome antigo do comando (um único conjunto, sem atalho)"):
            changes.append(_rel(root, os.path.join(b, n)) + " (removido)")
    hooks = os.path.join(root, ".claude", "hooks")
    if _write(os.path.join(hooks, HOOK_FILE), _read(os.path.join(TEMPLATES, HOOK_FILE)), 0o755,
              reason="wrapper dos hooks do Claude Code (--no-settings não o evita)"):
        changes.append(".claude/hooks/" + HOOK_FILE)
    old_hook = os.path.join(hooks, OLD_HOOK_FILE)
    citam = _settings_citam_hook_antigo(root, settings) if os.path.lexists(old_hook) else []
    if citam:
        # RNF-02 (fail-closed): apagar o wrapper que os hooks ainda chamam desligaria os guards em silêncio. Fica o
        # antigo (o único conjunto ATIVO continua sendo o que o settings chama); o novo é só gravado, sem uso.
        _AVISOS.append(".claude/hooks/%s mantido: %s ainda o chama%s; para migrar ao cs-guarda.sh, reinstale sem "
                       "--no-settings (ou troque cs-guard.sh por cs-guarda.sh nesse arquivo) e reinstale"
                       % (OLD_HOOK_FILE, " e ".join(citam), " (o install não mescla esse arquivo)"
                          if ".claude/settings.local.json" in citam else ""))
    elif _remove(old_hook, "nome antigo do wrapper dos hooks (um único conjunto)"):
        changes.append(".claude/hooks/" + OLD_HOOK_FILE + " (removido)")


def _destino_backup_settings(root):
    """Destino do backup do settings.json (pasta da fábrica, zona `copias`), já pela trava (CA-07)."""
    bdir = os.path.join(hcore.zpath(root, "backups"), "settings")
    return _trava(root, os.path.join(bdir, "settings.json.bak-%s" % time.strftime("%Y%m%d%H%M%S")))


def _trava_backup_settings(root, path_env=False):
    """Pré-checagem do `_apply` (CA-07): se o merge vai fazer backup do settings.json, o destino passa pela trava
    ANTES da 1ª escrita do install (recusa = nada gravado). settings.json ilegível: o erro continua com o
    `merge_settings` (mesmo ponto de antes)."""
    p = os.path.join(root, ".claude", "settings.json")
    if not os.path.isfile(p):
        return
    try:
        cur, new = _settings_merged(root, p, path_env)
    except hcore.StateError:
        return
    if new != cur:
        _destino_backup_settings(root)


def merge_settings(root, changes, path_env=False):
    p = os.path.join(root, ".claude", "settings.json")
    cur, new = _settings_merged(root, p, path_env)
    if new != cur:
        if os.path.isfile(p) and _PLAN is None:
            dst = _destino_backup_settings(root)  # CA-07: trava ANTES do makedirs e da cópia
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(p, dst)
        _write(p, (json.dumps(new, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
               reason="merge dos hooks cs-guarda%s (evite: --no-settings)" % (
                   " + backup em %s/settings/settings.json.bak-*" % _rotulo_copias() if os.path.isfile(p)
                   else ""), merged=True)
        changes.append(".claude/settings.json")


def _settings_merged(root, p, path_env=False):
    """(settings atual, settings com os hooks cs-guarda mesclados) — sem escrever nada."""
    cur = {}
    if os.path.isfile(p):
        try:
            cur = json.loads(_read(p).decode("utf-8"))
        except ValueError as e:
            raise hcore.StateError("settings.json inválido (%s): não sobrescrevo; corrija à mão" % e)
        if not isinstance(cur, dict):
            raise hcore.StateError("settings.json não é objeto")
    new = json.loads(json.dumps(cur))
    hooks = new.setdefault("hooks", {})
    for ev in list(hooks):
        kept = []
        for grp in hooks[ev] or []:
            hs = [h for h in grp.get("hooks") or [] if not any(n in (h.get("command") or "") for n in (OLD_HOOK_FILE, HOOK_FILE))]
            if hs:
                g2 = dict(grp)
                g2["hooks"] = hs
                kept.append(g2)
        hooks[ev] = kept
    for ev, matcher, mode, timeout in HOOKS:
        grp = {"hooks": [{"type": "command", "command": HOOK_CMD % mode, "timeout": timeout}]}
        if matcher:
            grp = dict({"matcher": matcher}, **grp)
        hooks.setdefault(ev, []).append(grp)
    env = new.setdefault("env", {})
    env.setdefault("CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH", "1")
    # env.PATH desligado por padrão: congela o PATH da instalação e não há garantia documentada de que chegue
    # a hooks/Bash (só após trust do workspace). Os artefatos chamam `.swarm/motor/comandos/cs-*` por caminho.
    if path_env and "PATH" not in env:
        env["PATH"] = hcore.zpath(root, "bin") + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")
    return cur, new


def _existing_targets(text):
    return set(m.group(1) for m in re.finditer(r"^([A-Za-z0-9_.\-]+)\s*:(?!=)", text, re.M))


MK_HEADER = "# atalhos.mk — alvos finos do harness: cada alvo chama o script e nada mais (gerado; não editar)."
OLD_MK_HEADER = "# specialists.mk — alvos finos do harness"  # arquivo da raiz de antes da 0.19.0


def write_makefile(root, changes, opt_in=True):
    """`.swarm/motor/atalhos.mk` SEMPRE (alvos do make, mesmo sem Makefile na raiz: `make -f .swarm/motor/atalhos.mk`).
    O `Makefile` da raiz é OPT-IN (`--makefile`): cria/mescla o bloco gerenciado com o `include` só se opt_in; um
    bloco gerenciado que já existe é atualizado mesmo sem a flag (a escolha foi feita antes; sem isso o include
    ficaria apontando para o arquivo que saiu da raiz). → {alvo: ajuda}."""
    mk = os.path.join(root, "Makefile")
    existing = ""
    if os.path.isfile(mk):
        existing = _read(mk).decode("utf-8", "replace")
    outside = existing
    if MK_BEGIN in existing:
        a = existing.index(MK_BEGIN)
        b = existing.find(MK_END, a)
        outside = existing[:a] + (existing[b + len(MK_END):] if b >= 0 else "")
    taken = _existing_targets(outside)
    names = []
    lines = [MK_HEADER,
             "# Compatível com GNU make 3.81+ e BSD make. Variáveis: ID=<tarefa> FEAT=<feature> Q=<consulta> ARGS='<flags>'.",
             "# Rode da raiz do projeto: `make -f %s <alvo>` (ou `--makefile` para o include no Makefile)." % _rel_dir(
                 "specialists.mk"),
             "CS_BIN = %s" % MOTOR_COMANDOS, ""]
    for name, cmd, helptxt in MAKE_TARGETS:
        tname = ("cs-" + name) if name in taken else name
        names.append((tname, helptxt))
        full = cmd if cmd.startswith("python3") else "$(CS_BIN)/" + cmd
        lines += ["%s:" % tname, "\t@%s" % full, ""]
    help_name = "cs-ajuda" if "ajuda" in taken else "ajuda"
    lines += ["%s:" % help_name]
    for tname, helptxt in names + [(help_name, "esta lista")]:
        lines.append("\t@echo '  make %-30s %s'" % (tname, helptxt.replace("'", "")))
    lines += ["", ".PHONY: %s %s" % (" ".join(n for n, _ in names), help_name), ""]
    atalhos = hcore.zpath(root, "specialists.mk")
    if _write(atalhos, "\n".join(lines).encode("utf-8"), reason="alvos make do harness (zona motor/)"):
        changes.append(_rel(root, atalhos))
    old = os.path.join(root, "specialists.mk")  # o arquivo da raiz de antes da 0.19.0, só se for gerado por nós
    if os.path.isfile(old) and _read(old).decode("utf-8", "replace").startswith(OLD_MK_HEADER):
        if _remove(old, "o atalhos.mk agora mora em %s (um único conjunto)" % _rel_dir("specialists.mk")):
            changes.append("specialists.mk (removido)")
    if not opt_in and MK_BEGIN not in existing:
        return dict(names)
    block = "%s\ninclude %s\n%s\n" % (MK_BEGIN, _rel_dir("specialists.mk"), MK_END)
    if not existing:
        content = "# Makefile mínimo gerado por codebase-specialists\n" + block
    elif MK_BEGIN in existing:
        a = existing.index(MK_BEGIN)
        b = existing.find(MK_END, a)
        content = existing[:a] + block.rstrip("\n") + (existing[b + len(MK_END):] if b >= 0 else "\n")
    else:
        content = existing + ("" if existing.endswith("\n") else "\n") + "\n" + block
    if _write(mk, content.encode("utf-8"), reason="bloco gerenciado `include %s` (opt-in: --makefile)" %
              _rel_dir("specialists.mk"), merged=True):
        changes.append("Makefile (bloco gerenciado)")
        if not opt_in:
            _AVISOS.append("Makefile: o bloco gerenciado %s (`include %s`) apesar de --no-makefile (ou "
                           "sem --makefile): ele já existia, e sem a atualização o `include` ficaria apontando para "
                           "o specialists.mk que saiu da raiz; para tirar o Makefile do harness, apague o bloco "
                           "inteiro (de `%s` a `%s`)" % ("seria atualizado" if _PLAN is not None else "foi atualizado",
                                                         _rel_dir("specialists.mk"), MK_BEGIN, MK_END))
    return dict(names)


ADVISORY = {
    "cursor": ("Cursor", "E1 (+E2 com cs-pre-commit)", ".cursor/rules (emitido) instrui; não instalamos hooks do Cursor — os guards "
               "de pré-execução deste harness são do Claude Code"),
    "copilot": ("GitHub Copilot", "E1 (+E2 com cs-pre-commit/CI)", ".github/copilot-instructions.md instrui; sem hooks de pré-execução"),
    "codex": ("Codex / AGENTS.md", "E1 (+E2 com cs-pre-commit/CI)", "AGENTS.md instrui; sem hooks de pré-execução"),
}


def write_adapters(root, platforms, changes):
    d = hcore.zpath(root, "harness/adapters")
    for p in platforms or []:
        if p not in ADVISORY:
            continue
        name, level, how = ADVISORY[p]
        txt = """# Harness codebase-specialists em %(name)s — modo ADVISORY (enforcement %(level)s)

%(how)s. O estado e as regras são os mesmos do Claude Code; muda só QUEM impede o erro.

Protocolo (rode no terminal; a máquina de estado é só o script):
1. `%(cmd)s/cs-estado proximo` — a próxima ação permitida.
2. Antes de escrever: `%(cmd)s/cs-estado instruir --tarefa <id>` — escopo, checklist, invariantes (mesmo pacote do hook).
3. Escreva SÓ em `allowed_paths` da task; nunca em `%(estado)s`, `%(motor)s`, `.claude/`.
4. Entregue: `cs-estado entregar --tarefa <id> --arquivos-alterados ... --check ... --risco ...`; o orquestrador roda
   `cs-estado verificar` (executa o comando e confere git diff × allowed_paths — pega escrita fora do território depois do fato).
5. Ative o pre-commit: `ln -s ../../%(cmd)s/cs-pre-commit .git/hooks/pre-commit` (E2: bloqueia o commit).

Honestidade: sem hooks de pré-execução nada impede o agente de escrever fora do território no momento da escrita; o
`verificar` e o `cs-pre-commit` detectam e reprovam depois. Ver references/harness.md (escada E0–E3).
""" % dict(name=name, level=level, how=how, cmd=MOTOR_COMANDOS, estado=_rel_dir("state"), motor=MOTOR_HARNESS)
        if _write(os.path.join(d, "%s.md" % p), txt.encode("utf-8")):
            changes.append(_rel(root, os.path.join(d, "%s.md" % p)))


def init_target_state(root):
    """Estado do alvo. Alvo NOVO nasce em ÁRVORE (backlog/ state/ archive/ + events.jsonl com 1º evento `init`
    layout tree; sem board plano, sem migrate). Já em árvore: nada. Board plano legado: preservado como está
    (a migração é explícita: `cs-estado migrar state-tree`). → True se criou."""
    import engine
    import tree
    legacy = os.path.join(hcore.zpath(root, "state"), "board.json5")
    if hcore.tree_mode(root):
        return False
    if os.path.isfile(legacy):
        return engine.init_state(root)
    return bool(tree.init(root))


def _destinos_da_instalacao(root, platforms):
    """CA-07: TODOS os destinos que o install (cópia do motor, docs, config, comandos, atalhos, adapters) e o init
    do estado (`tree.init` / `engine.init_state`) gravam ou apagam sob a `.swarm/` e na fábrica. O `tree.migrate` não
    entra: o install nunca migra (board plano legado vai para `engine.init_state`), e travar o backup dele criaria a
    pasta da fábrica à toa.
    Os caminhos saem do mapa (`hcore.zpath`, `hcore.tree_paths`, `hcore.state_paths`, `hcore.TREE_ZONES`), nunca
    de uma tabela daqui. O backup do settings fica com `_trava_backup_settings` (só existe se o merge mudar algo)."""
    h = hcore.zpath(root, "harness")
    out = [os.path.join(h, fn) for fn in ENGINE_FILES]                      # copy_engine
    out += [os.path.join(h, name) for _src, name in DATA_FILES]
    out += [os.path.join(h, "MANIFEST.json5"), os.path.join(h, ".gitignore")]
    out.append(hcore.zpath(root, BRIEF_SCHEMA))                             # write_docs
    out.append(hcore.zpath(root, "harness/config.json5"))                    # write_config (state_paths["config"])
    b = hcore.zpath(root, "bin")                                            # write_bins (grava e apaga)
    out += [os.path.join(b, n) for n in BINS + OLD_BINS]
    out.append(hcore.zpath(root, "specialists.mk"))                         # write_makefile (motor/atalhos.mk)
    ad = hcore.zpath(root, "harness/adapters")                              # write_adapters
    out += [os.path.join(ad, "%s.md" % p) for p in platforms or [] if p in ADVISORY]
    tp = hcore.tree_paths(root)                                             # tree.init: .engine/ + projeção + lock
    out += [tp[k] for k in ("state_dir", "board", "events", "index", "ledger", "autonomy", "lock", "evidence",
                            "selftest")]
    out += [hcore.zpath(root, z) for z in hcore.TREE_ZONES]                 # tree.init: as zonas
    sd = hcore.zpath(root, "state")                                         # engine.init_state (board plano legado)
    out += [os.path.join(sd, n) for n in ("board.json5", "events.jsonl", "harness-ledger.jsonl", ".lock")]
    out.append(os.path.join(hcore.zpath(root, "memory"), "agents"))         # memória dos agentes
    return out


def _pre_checar(root, platforms, dry):
    """CA-07: pré-checagem do `_apply`, ANTES da 1ª escrita: cada destino da instalação passa pela trava
    (`_trava`: resolve o pai pelo realpath, então um symlink em QUALQUER diretório do caminho — `.swarm/.engine`,
    `.swarm/trabalho`, `.swarm/trabalho/memoria` — recusa, como um `..` ou outro alvo). Recusa = `hcore.StateError`
    (exit 2, sem traceback): nada gravado no outro alvo nem no próprio alvo, nada atestado. No plano (dry) roda
    também — o `install` real calcula o plano antes, então recusa ali —, mas sem os destinos da fábrica: a trava da
    fábrica cria a pasta da fábrica, e o plano não escreve nada."""
    for p in _destinos_da_instalacao(root, platforms):
        if not _sob_trava(root, p):
            continue
        sw = os.path.join(root, hcore.STATE_DIR)
        if dry and not (os.path.abspath(p) == sw or os.path.abspath(p).startswith(sw + os.sep)):
            continue
        try:
            _trava(root, p)
        except hcore.StateError as e:
            raise hcore.StateError("pré-checagem do install: %s; nada foi escrito" % e)


def _apply(root, platforms, settings, makefile, git_hook, path_env):
    dry = _PLAN is not None
    changes = []
    _pre_checar(root, platforms, dry)  # CA-07: o estado e a memória também, antes de qualquer escrita
    if settings and not dry:
        _trava_backup_settings(root, path_env)  # CA-07: a recusa do backup vem antes de qualquer escrita
    copy_engine(root, changes)
    write_docs(root, changes)
    write_config(root, changes)
    write_bins(root, changes, settings)
    if settings:
        merge_settings(root, changes, path_env)
    if dry:
        if not os.path.isdir(hcore.zpath(root, "state")):
            changes.append(_rel_dir("state") + " (init)")
    else:
        sys.path.insert(0, hcore.zpath(root, "harness"))
        if init_target_state(root):
            changes.append(_rel_dir("state") + " (init)")
        os.makedirs(_trava(root, os.path.join(hcore.zpath(root, "memory"), "agents")), exist_ok=True)
    targets = write_makefile(root, changes, opt_in=makefile)
    write_adapters(root, platforms, changes)
    _git_hook(root, git_hook, dry, changes)
    return changes, targets


def _git_hook(root, git_hook, dry, changes):
    """`.git/hooks/pre-commit` → cs-pre-commit da zona motor/comandos. Elo DESTE harness que não aponta para lá (nome
    antigo, ou o motor mudou de lugar e ele ficou pendurado) é repontado; hook do usuário (arquivo, ou elo para outro
    lugar) nunca é tocado; sem hook e com --git-hook, cria."""
    gh = os.path.join(root, ".git", "hooks", "pre-commit")
    alvo = os.path.join("..", "..", MOTOR_COMANDOS, "cs-pre-commit")
    if _elo_do_harness(root, gh):
        if os.readlink(gh) == alvo:
            return
        if dry:
            _plan(gh, "update", "elo → %s/cs-pre-commit (o motor mudou de lugar ou o nome antigo saiu)" % MOTOR_COMANDOS)
        else:
            os.remove(gh)
            os.symlink(alvo, gh)
        changes.append(".git/hooks/pre-commit")
    elif git_hook:
        if os.path.isdir(os.path.dirname(gh)) and not os.path.lexists(gh):
            if dry:
                _plan(gh, "create", "symlink → %s/cs-pre-commit (evite: sem --git-hook)" % MOTOR_COMANDOS)
            else:
                os.symlink(alvo, gh)
            changes.append(".git/hooks/pre-commit")


def _elo_do_harness(root, gh):
    """Elo .git/hooks/pre-commit que é DESTE harness: basename cs-precommit (0.18) ou cs-pre-commit e alvo na pasta
    de comandos do alvo — a de agora (motor/comandos) ou a de antes (bin). Um elo do usuário com o mesmo basename
    (ex.: ../../tools/cs-precommit) não é tocado."""
    if not os.path.islink(gh):
        return False
    dest = os.readlink(gh)
    if os.path.basename(dest) not in ("cs-precommit", "cs-pre-commit"):
        return False
    if not os.path.isabs(dest):
        dest = os.path.join(os.path.dirname(gh), dest)
    pasta = os.path.realpath(os.path.dirname(dest))
    return pasta in (os.path.realpath(hcore.zpath(root, "bin")),
                     os.path.realpath(os.path.join(root, hcore.STATE_DIR, "bin")))


def _elo_antigo_do_harness(root, gh):
    """Compatibilidade: elo de uma instalação anterior (basename cs-precommit) → ver `_elo_do_harness`."""
    return _elo_do_harness(root, gh) and os.path.basename(os.readlink(gh)) == "cs-precommit"


def _candidatos_gitignore(root):
    """Caminhos (relativos ao alvo) que o install, o emit e o estado gravam dentro da .swarm/ — o que um .gitignore do
    projeto não pode esconder. Só os versionáveis: as zonas ignoráveis de propósito (`_zonas_ignoraveis`) ficam de
    fora, e as zonas da fábrica (`regeneracao/`, `temporario/`, `copias/`) nem moram no alvo (D-103). Os nomes de zona
    vêm do mapa único."""
    zr = lambda l: _rel_dir(l)
    out = [zr("specialists.mk")]
    out += ["%s/%s" % (zr("harness"), fn) for fn in ENGINE_FILES + [n for _, n in DATA_FILES] + ["MANIFEST.json5",
            "config.json5"]]
    out += ["%s/%s" % (zr("bin"), n) for n in BINS]
    out += [zr(BRIEF_SCHEMA), zr("harness/adapters") + "/cursor.md"]
    out += ["%s/%s" % (zr("state"), "item-da-ana.json"), "%s/item.json5" % zr("backlog"), "%s/item.json" % zr("archive"),
            zr("events.jsonl"), zr("INDEX.md"), "%s/licao.json" % zr("memory"), "%s/carimbo.json" % zr("session"),
            zr("team.json5"), zr("run.json5"), "%s/regras.json5" % zr("facts"), "%s/arvore.json5" % zr("knowledge"),
            zr("approvals.jsonl"), zr("team-approvals.jsonl"), zr("acceptance.json5"),
            zr("facts/inventory.json5"), zr("facts/graph.json5"), zr("playbooks") + "/dev.md",
            hcore.STATE_DIR + "/" + hcore.TREE_RUNTIME + "/projection.json"]
    ignoraveis = _zonas_ignoraveis()
    out += _sentinelas_das_zonas(ignoraveis)
    out += _existentes_na_swarm(root, ignoraveis)
    seen = set()
    return [c for c in out if not (c in seen or seen.add(c))]


def _zonas_ignoraveis():
    """Zonas que podem ser ignoradas de propósito, DERIVADAS das fontes que já as definem (nenhum literal de zona aqui):
    - `sanitize.core.GITIGNORE_ENTRIES`: o que é local por desenho e mora no alvo (o sanitize grava no
      `.swarm/.gitignore`): hoje `trabalho/memoria/index/` (cache); o `__pycache__/` é por nome, não zona (o walk já o
      pula). `trabalho/temporario/` e `trabalho/copias/` saíram do alvo — moram na pasta da fábrica (D-103) e
      `GITIGNORE_ENTRIES` já as filtra;
    - `emit.apply.EMIT_DIR`: as subpastas `backups/` (`--force`) e `conflicts/` que `emit/apply.py` (`_backup`,
      `write_conflicts`) grava — cópias de recuperação e rascunho de resolução, ignoráveis de propósito.
    install.py mora em `scripts/harness/` do pacote da skill: `scripts/` (onde estão `sanitize` e `emit`) é o pai."""
    scripts = os.path.dirname(HERE)
    if scripts not in sys.path:
        sys.path.append(scripts)  # no fim: não sombreia o motor (engine/) nem a memória
    from sanitize.core import GITIGNORE_ENTRIES
    from emit.apply import EMIT_DIR
    locais = [e.strip("/") for e in GITIGNORE_ENTRIES if "/" in e.strip("/")]  # zonas (o `__pycache__/` é por nome)
    emit = os.path.relpath(str(EMIT_DIR), hcore.STATE_DIR).replace(os.sep, "/")
    return tuple(locais + [emit + "/backups", emit + "/conflicts"])


def _sob(rel, zonas):
    return any(rel == z or rel.startswith(z + "/") for z in zonas)


def _sentinelas_das_zonas(ignoraveis):
    """Um caminho sentinela por zona/subpasta do mapa de `nomes.json5` (seção `pastas`), com as pastas-mãe
    (`projeto/contexto/` de `projeto/contexto/territorios`): uma regra `contexto/`, `sondas/`… casa aqui. Entrada com
    extensão no último segmento é arquivo (vira ela mesma); o resto é pasta (vira `<pasta>/sentinela.md`)."""
    pastas, arquivos = set(), set()
    for pt in nomes.novos("pastas"):
        partes = pt.strip("/").split("/")
        for n in range(1, len(partes)):
            pastas.add("/".join(partes[:n]))
        (arquivos if "." in partes[-1] else pastas).add(pt.strip("/"))
    # zona da fábrica (regeneracao, temporario, copias) não mora no alvo: nada a esconder ali (D-103)
    fora = lambda c: _sob(c, ignoraveis) or zonas.destino_fabrica(c) is not None
    out = ["%s/%s/sentinela.md" % (hcore.STATE_DIR, d) for d in sorted(pastas) if not fora(d)]
    out += ["%s/%s" % (hcore.STATE_DIR, f) for f in sorted(arquivos) if not fora(f)]
    return out


def _conteudo_do_harness(rel):
    """`rel` (relativo à .swarm/) é conteúdo do harness? Extensão em EXTENSOES_DO_HARNESS, ou arquivo sem extensão
    direto na zona `bin` (os comandos `cs-*`). Nome só de ponto (`.DS_Store`, `.lock`) não tem extensão."""
    nome = rel.rsplit("/", 1)[-1]
    ext = os.path.splitext(nome)[1]
    if ext:
        return ext.lower() in EXTENSOES_DO_HARNESS
    return not nome.startswith(".") and rel.rsplit("/", 1)[0] == hcore.zrel(None, "bin")


def _existentes_na_swarm(root, ignoraveis):
    """Os arquivos que JÁ existem sob a .swarm/ do alvo e são CONTEÚDO DO HARNESS (`_conteudo_do_harness`; fora das
    zonas ignoráveis e do bytecode, que o `.gitignore` interno ignora de propósito): uma regra que esconda um deles
    esconderia conteúdo real do harness. Lixo de sistema/editor não conta."""
    base = os.path.join(root, hcore.STATE_DIR)
    out = []
    if not os.path.isdir(base) or os.path.islink(base):
        return out
    for d, dirs, files in os.walk(base):
        rd = os.path.relpath(d, base).replace(os.sep, "/")
        rd = "" if rd == "." else rd
        dirs[:] = sorted(x for x in dirs if x != "__pycache__" and not _sob((rd + "/" + x).lstrip("/"), ignoraveis))
        for fn in sorted(files):
            rel = (rd + "/" + fn).lstrip("/")
            if not fn.endswith(".pyc") and _conteudo_do_harness(rel):
                out.append("%s/%s" % (hcore.STATE_DIR, rel))
    return out


def _git_env():
    """Ambiente do git do CA-11: mensagens em inglês fixo (LC_ALL/LANG=C, LANGUAGE vazio), para que nenhuma decisão
    dependa do idioma do usuário."""
    e = dict(os.environ)
    e.update({"LC_ALL": "C", "LANG": "C", "LANGUAGE": ""})
    # o repositório é o do ALVO (`git -C root`), nunca o herdado do ambiente (ex.: cs.py chamado de dentro de um hook
    # do git): GIT_DIR inexistente faria "not a git repository" (checagem desligada); válido, checaria o repo errado
    for v in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CEILING_DIRECTORIES"):
        e.pop(v, None)
    return e


def _work_tree(root):
    """→ topo (realpath) do work tree git que contém `root` (o alvo pode ser subpasta de um repositório: monorepo), ou
    None se não há git (binário ausente) ou o alvo não está num work tree. Outra falha do git → GitignoreRefused."""
    try:
        p = subprocess.run(["git", "-C", root, "rev-parse", "--is-inside-work-tree", "--show-toplevel"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, env=_git_env())
    except OSError:
        return None  # sem o binário git: não há o que checar
    except subprocess.SubprocessError as e:
        raise GitignoreRefused([], "git rev-parse: %s" % e)
    out = p.stdout.decode("utf-8", "replace").splitlines()
    err = p.stderr.decode("utf-8", "replace").strip()
    if p.returncode != 0:
        if "not a git repository" in err.lower():  # LC_ALL=C (`_git_env`): a mensagem é a do git em inglês
            return None
        raise GitignoreRefused([], "git rev-parse saiu %d: %s" % (p.returncode, err[:300]))
    if not out or out[0].strip() != "true":
        return None  # dentro de .git/ ou repositório bare: não é work tree
    if len(out) < 2 or not out[1].strip():
        raise GitignoreRefused([], "git rev-parse não informou o topo do work tree")
    return os.path.realpath(out[1].strip())


def _origem(top, root, src):
    """Origem da regra como o git a dá (relativa ao topo do work tree, ou absoluta) → caminho legível a partir do alvo:
    relativo ao alvo se estiver dentro dele; absoluto se for de fora (o `.gitignore` do pai num monorepo)."""
    ab = os.path.realpath(src if os.path.isabs(src) else os.path.join(top, src))
    if ab == root or ab.startswith(root + os.sep):
        return os.path.relpath(ab, root).replace(os.sep, "/"), ab
    return ab, ab


def _gitignores_do_harness(root):
    """Os `.gitignore` que a skill grava DENTRO da .swarm/ — os únicos isentos (CA-11): o interno da própria .swarm/
    (`.swarm/.gitignore`, do sanitize) e o do motor (`<zona harness>/.gitignore`, do install: `__pycache__/`), este
    pelo mapa único. Qualquer outro `.gitignore` sob a .swarm/ é do usuário e é checado como os de fora."""
    return {os.path.realpath(os.path.join(root, hcore.STATE_DIR, ".gitignore")),
            os.path.realpath(os.path.join(hcore.zpath(root, "harness"), ".gitignore"))}


def checar_gitignore(root):
    """CA-11: num alvo git, recusa (GitignoreRefused → exit 3) se uma regra de FORA da .swarm/ (.gitignore do projeto,
    .git/info/exclude, global) casaria um caminho do harness. `git check-ignore -v --no-index` (vale mesmo para o que
    já está versionado); regra negada (`!x`) não esconde; regra dos `.gitignore` que o harness grava é isenta; alvo sem
    git (ou sem o binário git) não é checado. "Alvo git" = dentro de um work tree (`git rev-parse`), não "tem .git":
    num monorepo (`repo/app`) a regra do `.gitignore` do PAI também esconde a .swarm/ e é citada. Os candidatos
    (sentinelas, zonas do mapa e o que já existe na .swarm/) vão numa chamada só (`--stdin`), relativos ao alvo.
    Falha do git num work tree NÃO passa em silêncio: recusa (fail-closed). O git roda com LC_ALL=C (`_git_env`).
    `.swarm` symlink num work tree recusa dizendo a causa (o git não versiona através de symlink)."""
    root = os.path.realpath(root)
    top = _work_tree(root)
    if top is None:
        return
    swarm = os.path.join(root, hcore.STATE_DIR)
    if os.path.islink(swarm):
        raise GitignoreRefused([], motivo="%s/ é um symlink (-> %s): o git não versiona o conteúdo de um symlink, e "
                               "a .swarm/ tem de ser versionada; troque o symlink pela pasta real e rode de novo"
                               % (hcore.STATE_DIR, os.readlink(swarm)))
    cand = _candidatos_gitignore(root)
    try:
        p = subprocess.run(["git", "-C", root, "check-ignore", "-v", "--no-index", "--stdin", "-z"],
                           input=("\0".join(cand) + "\0").encode("utf-8"), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=60, env=_git_env())
    except OSError as e:
        raise GitignoreRefused([], "git check-ignore: %s" % e)
    except subprocess.SubprocessError as e:
        raise GitignoreRefused([], "git check-ignore: %s" % e)
    if p.returncode not in (0, 1):
        raise GitignoreRefused([], "git check-ignore saiu %d: %s" % (
            p.returncode, p.stderr.decode("utf-8", "replace").strip()[:300]))
    isentos = _gitignores_do_harness(root)
    campos = p.stdout.decode("utf-8", "replace").split("\0")
    itens = []
    for k in range(0, len(campos) - 3, 4):  # -z: <origem> NUL <linha> NUL <padrão> NUL <caminho> NUL
        src, linha, padrao, path = campos[k:k + 4]
        if not padrao or padrao.startswith("!"):
            continue
        legivel, ab = _origem(top, root, src)
        if ab in isentos:  # só os `.gitignore` que o harness grava; um do usuário sob a .swarm/ é citado
            continue
        itens.append(("%s:%s" % (legivel, linha), padrao, path))
    if itens:
        raise GitignoreRefused(itens)


def plan(root, platforms=None, settings=True, makefile=False, git_hook=False, path_env=False):
    """→ [{path, action, reason}] de TUDO que o install escreveria (nada é escrito)."""
    global _PLAN
    _PLAN = {"root": os.path.realpath(root), "steps": []}
    del _AVISOS[:]
    try:
        _apply(_PLAN["root"], platforms, settings, makefile, git_hook, path_env)
        return list(_PLAN["steps"])
    finally:
        _PLAN = None


def outside(steps):
    return [s for s in steps if not s["path"].startswith(hcore.STATE_DIR + "/")]


def render_outside(steps):
    if not steps:
        return "outside: nenhuma escrita fora de .swarm/"
    lines = ["outside: %d escrita(s) FORA de .swarm/ (exigem --include-emitted):" % len(steps)]
    for s in steps:
        lines.append("  %-8s %s%s" % (s["action"], s["path"], ("  (%s)" % s["reason"]) if s.get("reason") else ""))
    return "\n".join(lines)


def install(root, platforms=None, settings=True, makefile=False, git_hook=False, path_env=False, dry_run=False,
            allow_outside=False):
    root = os.path.realpath(root)
    skill_root = os.path.realpath(os.path.dirname(os.path.dirname(HERE)))
    if root == skill_root or root.startswith(skill_root + os.sep):
        raise hcore.StateError("alvo é a própria skill: recusado")
    if not dry_run:
        sig = hcore.foreign_harness_signals(root)
        if sig:
            raise ForeignHarness(sig)
    checar_layout_antigo(root)  # antes do plano: layout de antes da 0.19.0 → `cs.py upgrade` (D-85; também no dry-run)
    checar_gitignore(root)  # antes do plano: recusa sem escrever nada (CA-11)
    steps = plan(root, platforms, settings, makefile, git_hook, path_env)
    out = outside(steps)
    if dry_run:
        _avisar()
        return {"root": root, "changes": [s["path"] for s in steps], "outside": out, "dry_run": True,
                "make_targets": [], "avisos": list(_AVISOS)}
    if out and not allow_outside:
        raise OutsideRefused(out)
    global _WRITTEN
    fresh = not attest.harness_state(root)  # o estado nasce agora: adota o atestado do emit anterior (sem âncora)
    _WRITTEN = {"root": root, "files": {}}
    del _AVISOS[:]
    try:
        changes, targets = _apply(root, platforms, settings, makefile, git_hook, path_env)
        written = dict(_WRITTEN["files"])
    finally:
        _WRITTEN = None
    n, prob = attest.record(root, written, "harness install", skill_version(), adopt_unanchored=fresh)
    _avisar()
    return {"root": root, "changes": changes, "outside": out, "make_targets": sorted(targets),
            "attested": n, "attest_problem": prob, "avisos": list(_AVISOS)}


def _avisar():
    for a in _AVISOS:
        sys.stderr.write("AVISO: %s\n" % a)


def skill_version():
    try:
        with open(os.path.join(os.path.dirname(os.path.dirname(HERE)), "VERSION"), encoding="utf-8") as f:
            return f.read().strip() or None
    except OSError:
        return None
