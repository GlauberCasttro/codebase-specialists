"""Emissores por plataforma. Cada um devolve Artifacts (nada é escrito aqui).

Formatos e fontes oficiais: references/platforms.md. Camadas: references/ARCHITECTURE.md §8-ter.
"""
import json
import posixpath
import re
from pathlib import Path
from cslib import zonas
from cslib.paths import STATE_DIR, swarm_path

from emit import j5, maps, render
from emit.common import (ALL_PLATFORMS, GEN_MARK, GEN_MARK_TOML, GEN_TOKEN, WRITE_TOOLS, EmitError, canon,
                         expand_braces, frontmatter, template, toml_multiline, toml_str, yq)

OWNED = "owned"   # arquivo inteiro é gerado (carrega GEN_MARK)
BLOCK = "block"   # só o bloco entre marcadores é gerado; o resto é humano
SHARED = "shared"  # artefato neutro (.swarm/...) usado por mais de uma plataforma
MAPS = "maps"      # .swarm/projeto/conhecimento/*.json5 — sempre emitidos
FONTE = "fonte"    # camada antiga .swarm/fonte/ (D-91: não é mais escrita); segue GOVERNADA para podar a de um alvo antigo

FONTE_DIR = "%s/fonte" % STATE_DIR  # zona nova (não vem de pasta antiga: fora do mapa de zonas)
# contexto por pasta do produto (era <pasta>/AGENTS.md): irmã de `territorios/` no mapa de zonas
CONTEXTO_DIR = "%s/%s" % (STATE_DIR, posixpath.dirname(zonas.pasta("territories")))
TOK_S2, TOK_S4 = "<<cs:ponteiro-s2>>", "<<cs:ponteiro-s4>>"  # ponteiros do cartão que cada plataforma preenche


def contexto_path(pasta):
    """`.swarm/projeto/contexto/<pasta>.md` — contexto de uma pasta do produto, FORA do produto."""
    return "%s/%s.md" % (CONTEXTO_DIR, pasta)


class Artifact(object):
    __slots__ = ("platform", "kind", "layer", "path", "mode", "content", "agent")

    def __init__(self, platform, kind, layer, path, mode, content, agent=None):
        self.platform, self.kind, self.layer, self.path = platform, kind, layer, path
        self.mode, self.content, self.agent = mode, content, agent

    def __repr__(self):
        return "Artifact(%s, %s)" % (self.kind, self.path)


def is_gate(agent):
    return agent["kind"] == "gate"


def writes(agent):
    return any(t in WRITE_TOOLS for t in agent["tools"]) and not is_gate(agent)


def owned_md(fm_pairs, body):
    head = (frontmatter(fm_pairs) + "\n") if fm_pairs else ""
    return "%s%s\n\n%s" % (head, GEN_MARK, body.rstrip("\n") + "\n")


def s0_plus_kernel(team, s1_pointer, contexto=None):
    """Plataformas sem arquivo sempre-carregado separado: núcleo S0 + kernel no mesmo bloco.
    `contexto`: arquivos de contexto por pasta (fora do produto) que o bloco lista."""
    return render.s0_fit(team, s1_pointer, contexto=contexto) + "\n" + render.orchestrator_kernel(team)


def territory_agents(team):
    return [a for a in team["agents"] if a.get("territory")]


def shared_playbook_path(name):
    return ".swarm/playbooks/%s.json5" % name


def shared_territory_path(name):
    return ".swarm/territories/%s.json5" % name


def owned_j5(obj, what):
    return j5.dumps(obj, "%s: %s; não edite: altere .swarm/team.json5 e rode `cs.py emit`" % (GEN_TOKEN, what))


def routing_floor(root, agent):
    """Piso de modelo de um gate declarado em .swarm/routing.json5 (senão None)."""
    if not is_gate(agent):
        return None
    for rel in ("routing.json5", "state/routing.json5"):
        p = Path(swarm_path(str(root), rel))
        if p.is_file():
            try:
                data = j5.load(p)
            except ValueError as exc:
                raise EmitError("%s ilegível: %s" % (p, exc))
            floors = data.get("floors") or data.get("gate_floors") or {}
            per = (data.get("agents") or {}).get(agent["name"]) or {}
            val = floors.get(agent["name"]) or per.get("floor") or data.get("gate_floor")
            if isinstance(val, dict):
                val = val.get("claude-code")
            return val
    return None


class Ctx(object):
    """Estado compartilhado de uma emissão (para fonte única entre S1 e S2)."""

    def __init__(self, team, kn, root):
        self.team, self.kn, self.root = team, kn, root
        self.shared = {}  # path -> Artifact neutro
        self.fonte = {}   # path -> Artifact de .swarm/fonte/ (agentes, skills, regras: escritos uma vez)
        self._agentes = {}
        self._skills = {}

    def add_shared(self, art):
        self.shared.setdefault(art.path, art)

    def _add_fonte(self, art):
        self.fonte.setdefault(art.path, art)

    def agente(self, ag):
        """Agente da fonte (corpo do cartão com ponteiros em aberto): calculado uma vez, qualquer plataforma."""
        n = ag["name"]
        if n not in self._agentes:
            ptr = {"s2": TOK_S2 if ag.get("territory") else None, "s4": TOK_S4 if render.has_playbooks(ag) else None}
            body, st, sr = render.s1_fit(self.team, ag, self.kn, ptr)
            fm = [("name", n), ("description", yq(ag["card"]["description"])), ("kind", ag["kind"]),
                  ("tools", ", ".join(ag["tools"]))]
            if ag.get("territory"):
                fm.append(("territory", list(ag["territory"])))
            fonte_body = body.replace(TOK_S2, "%s/regras/cs-%s.md" % (FONTE_DIR, n)).replace(
                TOK_S4, "%s/skills/seguir-roteiros-do-%s/SKILL.md" % (FONTE_DIR, n))
            self._add_fonte(Artifact(FONTE, "fonte.agent", "S1", "%s/agentes/%s.md" % (FONTE_DIR, n), OWNED,
                                     owned_md(fm, fonte_body), n))
            self._agentes[n] = (body, st, sr)
        return self._agentes[n]

    def corpo(self, ag, s2=None, s4=None):
        """Corpo do cartão do agente (fonte) com os ponteiros da plataforma: (corpo, mostrados_t, mostrados_r)."""
        body, st, sr = self.agente(ag)
        if s2:
            body = body.replace(TOK_S2, s2)
        if s4:
            body = body.replace(TOK_S4, s4)
        return body, st, sr

    def regra(self, ag, st, sr):
        """Regra do território da fonte (corpo S2 sem plataforma): registra e devolve o corpo."""
        body = render.s2_body(self.team, ag, self.kn, st, sr)
        n = ag["name"]
        self._add_fonte(Artifact(FONTE, "fonte.rule", "S2", "%s/regras/cs-%s.md" % (FONTE_DIR, n), OWNED,
                                 owned_md([("paths", list(ag["territory"]))], body), n))
        return body

    def skill(self, name, desc, body, human=False, hint=None, layer="STATE"):
        """Skill da fonte: registra (uma vez por nome) e devolve o corpo que as plataformas reescrevem."""
        if name not in self._skills:
            fm = [("name", name), ("description", yq(desc))]
            if human:
                fm.append(("disable-model-invocation", "true"))
            if hint:
                fm.append(("argument-hint", yq(hint)))
            self._add_fonte(Artifact(FONTE, "fonte.skill", layer, "%s/skills/%s/SKILL.md" % (FONTE_DIR, name),
                                     OWNED, owned_md(fm, body)))
            self._skills[name] = body
        return self._skills[name]


def _shared_playbooks(ctx, ag):
    if render.has_playbooks(ag):
        data = {"agent": ag["name"], "playbooks": [{"title": p["title"], "steps": list(p["steps"])}
                                                   for p in ag["card"]["playbooks"]]}
        ctx.add_shared(Artifact(SHARED, "shared.playbooks", "S4", shared_playbook_path(ag["name"]), OWNED,
                                owned_j5(data, "playbooks (S4) de %s" % ag["name"]), ag["name"]))
        return shared_playbook_path(ag["name"])
    return None


# ------------------------------------------------------------------ Claude Code

ORCH_CLAUDE = ".claude/orquestrador.md"
ORCH_CURSOR = ".cursor/rules/cs-orquestrador.mdc"

SESSION_SKILLS = (
    ("salvar-sessao", "salvar-sessao.md",
     "Salva a sessão via `.swarm/bin/cs-sessao salvar` (feito/próximo/bloqueio em 1 linha cada).",
     [("argument-hint", yq("[--commit]")), ("allowed-tools", yq("Bash(.swarm/bin/cs-sessao salvar *)"))]),
    ("carregar-sessao", "carregar-sessao.md",
     "Retoma a sessão: injeta o briefing de `.swarm/bin/cs-sessao carregar` sem ler arquivos de estado.",
     [("allowed-tools", yq("Bash(.swarm/bin/cs-sessao carregar *)"))]),
)

# Demais skills de comando do Claude Code (todas só humanas): (nome, kind, camada, template, descrição, frontmatter).
COMMAND_SKILLS = (
    ("registrar-licao", "claude.session", "SESSION", "registrar-licao.md",
     "Registra a correção do usuário como lição de quem errou (agente ou brief), com prévia e confirmação (`.swarm/bin/cs-memoria registrar-licao`).",
     [("argument-hint", yq("<agente> <o que estava errado> -> <o certo>, porque <porquê>")),
      ("allowed-tools", yq("Bash(.swarm/bin/cs-memoria registrar-licao *) Bash(.swarm/bin/cs-memoria retirar *) "
                           "Bash(.swarm/bin/cs-memoria caderno *)"))]),
    ("planejar-sprint", "claude.command", "CMD", "planejar-sprint.md",
     "Planeja a próxima sprint com stories que passam no DoR, via `.swarm/bin/cs-estado criar sprint` e `cs-estado planejar <id> --sprint`.",
     [("argument-hint", yq("[--dry-run]"))]),
    ("iniciar-feature-autonoma", "claude.command", "CMD", "iniciar-feature-autonoma.md",
     "Inicia o modo autônomo de uma feature: aprovação única de spec, testes de aceite, "
     "classe e orçamento; depois `.swarm/bin/cs-estado proximo` até o relatório.",
     [("argument-hint", yq("<feature-id> <arquivo-spec>")), ("arguments", "[feature, spec]")]),
)

# Skills de estado (árvore de trabalho): finas, tudo mecânico no `cs-estado`. Consulta e criação são
# model-invocable; mudança de estado exige o humano (disable-model-invocation: true).
STATE_SKILLS = (
    ("quadro-de-trabalho", False, "[--json]", ("quadro", "arvore", "buscar"),
     "Mostra o quadro de trabalho (épicos, sprints, features, stories, tasks) via `cs-estado quadro`/`arvore --json`."),
    ("criar-epico", False, "<título> -- <objetivo> [-- <métrica>]", ("criar epico", "quadro"),
     "Cria um épico via `cs-estado criar epico` (mostra antes com --dry-run). Use quando o usuário pedir um épico novo."),
    ("criar-sprint", False, "<meta> [<EPC>]", ("criar sprint", "quadro"),
     "Cria uma sprint via `cs-estado criar sprint` (mostra antes com --dry-run). Use quando o usuário pedir uma sprint nova."),
    ("criar-feature", False, "<título> <SPR|--backlog> <comando de aceite>", ("criar feature", "conferir", "quadro"),
     "Cria uma feature via `cs-estado criar feature` com teste de aceite (mostra antes com --dry-run; DoR por `cs-estado conferir`)."),
    ("criar-tarefa", False, "<US|BUG|FIX|CHORE> <pai> <título>", ("criar tarefa", "conferir", "quadro"),
     "Cria uma task US/BUG/FIX/CHORE via `cs-estado criar tarefa` (mostra antes com --dry-run; DoR por `cs-estado conferir`). "
     "Use antes de qualquer alteração de produto sem task em andamento."),
    ("criar-historia", False, "<US|BUG|FIX> <FEA> <agentes> <título>", ("criar historia", "conferir", "quadro"),
     "Cria uma story (1 agente: task tipada; 2+: story composta) via `cs-estado criar historia` (dry-run antes; DoR por `cs-estado conferir`)."),
    ("fechar-tarefa", True, "<id da task> <resumo>", ("fechar", "quadro"),
     "Fecha uma task via `cs-estado fechar` (o motor confere o DoD e arquiva)."),
    ("fechar-feature", True, "<FEA> <resumo>", ("fechar", "quadro"),
     "Fecha uma feature via `cs-estado fechar` (o motor confere o DoD e arquiva)."),
    ("fechar-sprint", True, "<SPR> <resumo>", ("fechar", "quadro"),
     "Fecha uma sprint via `cs-estado fechar` (o motor confere o DoD e arquiva)."),
    ("fechar-epico", True, "<EPC> <resumo>", ("fechar", "quadro"),
     "Fecha um épico via `cs-estado fechar` (o motor confere o DoD e arquiva)."),
    ("fechar-historia", True, "<US|BUG|FIX id> <resumo>", ("fechar", "quadro"),
     "Fecha uma story composta via `cs-estado fechar` (só com todas as tasks fechadas)."),
    ("reabrir-item", True, "<id> <motivo>", ("reabrir", "buscar", "arvore"),
     "Reabre um item fechado via `cs-estado reabrir` (volta ao mesmo caminho, com motivo)."),
    ("pausar-feature", True, "<FEA> <motivo>", ("pausar", "quadro"),
     "Estaciona uma feature ativa via `cs-estado pausar` (sai de execução com motivo)."),
    ("mover-item-do-quadro", True, "<id> <novo pai|--avulsa>", ("mover", "quadro"),
     "Troca o pai de um item via `cs-estado mover` (o id antigo continua resolvendo em `buscar`)."),
)
# Skills do mandato autônomo (M5): finas, tudo mecânico no `cs-autonomo`. O modelo pode consultar e conduzir
# (status/planejar/avancar/relatorio); aprovar, emendar, resolver, parar e abortar são só humanos e
# só no terminal (ver `status-feature-autonoma`), sem skill.
AUTO_SKILLS = (
    ("status-feature-autonoma", False, "[--brief]", ("status",),
     "Mostra o estado do mandato autônomo via `cs-autonomo status` (objetivo, estado, orçamento, aceite e próximo comando)."),
    ("planejar-feature-autonoma", False, "<adicionar-no|editar-no|reiniciar|submeter> ...", ("planejar", "status"),
     "Monta e submete o plano do mandato via `cs-autonomo planejar` (o motor valida; recusa traz a guarda e o que falta)."),
    ("avancar-feature-autonoma", False, "[--json]", ("avancar", "status"),
     "Pede ao motor a próxima ação do mandato via `cs-autonomo avancar` e executa só ela (o motor decide, integra e para)."),
    ("relatorio-feature-autonoma", False, "[--json]", ("relatorio",),
     "Mostra o relatório do mandato via `cs-autonomo relatorio` (critérios verdes, verificações com hash, devolvidos)."),
)
STATE_SKILL_NAMES = tuple(s[0] for s in STATE_SKILLS) + tuple(s[0] for s in AUTO_SKILLS)
STATE_SKILLS_HUMAN = tuple(s[0] for s in STATE_SKILLS + AUTO_SKILLS if s[1])


def skills_catalog():
    """Fonte única do guia (`cs.py skills-guide`): toda skill de comando que o emit gera, na ordem do Claude Code.
    → [{name, desc, human, hint}] (hint = argument-hint cru ou None; human = disable-model-invocation)."""
    out = []
    for name, _tpl, desc, extra in SESSION_SKILLS:
        out.append(_catalog_entry(name, desc, True, extra))
    for name, _k, _l, _tpl, desc, extra in COMMAND_SKILLS:
        out.append(_catalog_entry(name, desc, True, extra))
    for name, human, hint, _cmds, desc in STATE_SKILLS + AUTO_SKILLS:
        out.append({"name": name, "desc": desc, "human": bool(human), "hint": hint})
    return out


def _catalog_entry(name, desc, human, extra):
    hint = dict(extra).get("argument-hint")
    return {"name": name, "desc": desc, "human": human, "hint": json.loads(hint) if hint is not None else None}


def state_skills(ctx=None):
    """Artifacts das 14 skills de estado (Claude Code). Corpo em assets/templates/state/<nome>.md."""
    arts = []
    for binary, table in (("cs-estado", STATE_SKILLS), ("cs-autonomo", AUTO_SKILLS)):
        arts.extend(_bin_skills(binary, table, ctx))
    return arts


def _bin_skills(binary, table, ctx=None):
    arts = []
    for name, human, hint, cmds, desc in table:
        tools = " ".join("Bash(.swarm/bin/%s %s *)" % (binary, c) for c in cmds)
        fm = [("name", name), ("description", yq(desc))]
        if human:
            fm.append(("disable-model-invocation", "true"))
        fm += [("argument-hint", yq(hint)), ("allowed-tools", yq(tools))]
        body = template("state/%s.md" % name)
        if ctx is not None:
            body = ctx.skill(name, desc, body, human, hint)
        arts.append(Artifact("claude-code", "claude.state", "STATE", ".claude/skills/%s/SKILL.md" % name,
                             OWNED, owned_md(fm, body)))
    return arts


# Skills de estado/mandato nas demais plataformas (formato nativo de Agent Skills de cada uma; fontes em
# references/platforms.md). Cursor e Copilot têm `disable-model-invocation`; o Codex não tem o campo, então a
# skill humana diz no corpo, explicitamente, que só o humano a executa (o guard continua bloqueando o comando).
SKILL_DIRS = {"cursor": ".cursor/skills", "copilot": ".github/skills", "codex": ".agents/skills"}
HUMAN_ONLY_TEXT = "Só o humano executa"
HUMAN_ONLY_LINE = ("%s esta skill: o modelo não a invoca por conta própria nem roda os comandos de mudança "
                   "abaixo; ele só mostra a saída e o comando ao humano (o guard bloqueia o ato humano vindo do "
                   "modelo)." % HUMAN_ONLY_TEXT)


def skill_path(platform, name):
    return "%s/%s/SKILL.md" % (SKILL_DIRS[platform], name)


def portable_skill_body(platform, name, human, base=None):
    body = (template("state/%s.md" % name) if base is None else base).replace("$ARGUMENTS", "<argumentos do pedido>")
    if platform == "codex":  # o Codex chama skill por `$nome`; Cursor e Copilot, por `/nome`
        body = re.sub(r"`/(%s)`" % "|".join(re.escape(n) for n in STATE_SKILL_NAMES), r"`$\1`", body)
    if platform == "codex" and human:
        body = HUMAN_ONLY_LINE + "\n\n" + body
    return body


def portable_state_skills(platform, ctx=None):
    """Artifacts das 23 skills finas (cs-estado + cs-autonomo) para Cursor, Copilot ou Codex."""
    arts = []
    for binary, table in (("cs-estado", STATE_SKILLS), ("cs-autonomo", AUTO_SKILLS)):
        for name, human, hint, cmds, desc in table:
            fm = [("name", name), ("description", yq(desc))]
            if human and platform in ("cursor", "copilot"):
                fm.append(("disable-model-invocation", "true"))
            if platform == "copilot":
                fm.append(("argument-hint", yq(hint)))
            base = ctx.skill(name, desc, template("state/%s.md" % name), human, hint) if ctx is not None else None
            arts.append(Artifact(platform, "%s.skill" % platform, "STATE", skill_path(platform, name), OWNED,
                                 owned_md(fm, portable_skill_body(platform, name, human, base))))
    return arts


def _hint(extra):
    """`argument-hint` cru do frontmatter extra de uma skill de comando (ou None)."""
    raw = dict(extra).get("argument-hint")
    return json.loads(raw) if raw is not None else None


def claude_code(ctx):
    team, arts = ctx.team, []
    for ag in team["agents"]:
        n = ag["name"]
        skill_dir = "seguir-roteiros-do-%s" % n
        pointers = {"s2": ".claude/rules/cs-%s.md" % n if ag.get("territory") else None,
                    "s4": ".claude/skills/%s/SKILL.md" % skill_dir if render.has_playbooks(ag) else None}
        body, st, sr = ctx.corpo(ag, pointers["s2"], pointers["s4"])
        fm = [("name", n),
              ("description", yq(ag["card"]["description"])),
              ("tools", ", ".join(ag["tools"])),
              ("model", routing_floor(ctx.root, ag) or "inherit"),  # tier é decidido por despacho (cs-rota)
              ("memory", "project")]
        if is_gate(ag):
            fm.append(("disallowedTools", ", ".join(WRITE_TOOLS)))
        arts.append(Artifact("claude-code", "claude.agent", "S1", ".claude/agents/%s.md" % n, OWNED,
                             owned_md(fm, body), n))
        if pointers["s4"]:
            titles = "; ".join(p["title"] for p in ag["card"]["playbooks"])
            desc = "Procedimentos passo a passo de %s neste repo. Use quando %s for executar: %s" % (n, n, titles)
            sfm = [("name", skill_dir), ("description", yq(desc[:1400]))]
            sbody = ctx.skill(skill_dir, desc[:1400], render.s4_playbooks(ag), layer="S4")
            arts.append(Artifact("claude-code", "claude.skill", "S4", pointers["s4"], OWNED,
                                 owned_md(sfm, sbody), n))
        if pointers["s2"]:
            arts.append(Artifact("claude-code", "claude.rule", "S2", pointers["s2"], OWNED,
                                 owned_md([("paths", list(ag["territory"]))], ctx.regra(ag, st, sr)), n))
    for cmd, tpl, desc, extra in SESSION_SKILLS:
        sfm = [("name", cmd), ("description", yq(desc)), ("disable-model-invocation", "true")] + extra
        sbody = ctx.skill(cmd, desc, template(tpl), True, _hint(extra), "SESSION")
        arts.append(Artifact("claude-code", "claude.session", "SESSION", ".claude/skills/%s/SKILL.md" % cmd,
                             OWNED, owned_md(sfm, sbody)))
    arts.append(Artifact("claude-code", "claude.memory", "S0", "CLAUDE.md", BLOCK,
                         render.s0_fit(team, ".claude/agents/{n}.md", "native", render.orch_pointer(ORCH_CLAUDE))))
    for cmd, kind, layer, tpl, desc, extra in COMMAND_SKILLS:
        sfm = [("name", cmd), ("description", yq(desc)), ("disable-model-invocation", "true")] + extra
        sbody = ctx.skill(cmd, desc, template(tpl), True, _hint(extra), layer)
        arts.append(Artifact("claude-code", kind, layer, ".claude/skills/%s/SKILL.md" % cmd,
                             OWNED, owned_md(sfm, sbody)))
    arts.extend(state_skills(ctx))
    arts.append(Artifact("claude-code", "claude.orchestrator", "ORCH", ORCH_CLAUDE, OWNED,
                         owned_md(None, render.orchestrator_kernel(team))))
    return arts


# ------------------------------------------------------------------ Cursor

def cursor(ctx):
    team, arts = ctx.team, []
    core_fm = [("description", yq("Núcleo do repositório e mapa de agentes (codebase-specialists)")),
               ("alwaysApply", "true")]
    arts.append(Artifact("cursor", "cursor.rule.core", "S0", ".cursor/rules/cs-core.mdc", OWNED,
                         owned_md(core_fm, render.s0_fit(team, ".cursor/agents/{n}.md",
                                                         orchestrator_line=render.orch_pointer(ORCH_CURSOR)))))
    ofm = [("description", yq("Kernel do orquestrador (agente principal)")), ("alwaysApply", "true")]
    arts.append(Artifact("cursor", "cursor.rule.orchestrator", "ORCH", ORCH_CURSOR, OWNED,
                         owned_md(ofm, render.orchestrator_kernel(team))))
    for ag in team["agents"]:
        n = ag["name"]
        pointers = {"s2": ".cursor/rules/cs-%s.mdc" % n if ag.get("territory") else None,
                    "s4": _shared_playbooks(ctx, ag)}
        body, st, sr = ctx.corpo(ag, pointers["s2"], pointers["s4"])
        fm = [("name", n), ("description", yq(ag["card"]["description"])), ("model", "inherit"),
              ("readonly", "false" if writes(ag) else "true")]
        arts.append(Artifact("cursor", "cursor.agent", "S1", ".cursor/agents/%s.md" % n, OWNED,
                             owned_md(fm, body), n))
        if pointers["s2"]:
            rfm = [("description", yq("Regras do território de %s" % n)),
                   ("globs", ",".join(expand_braces(ag["territory"]))),  # vírgulas, sem aspas (docs Cursor)
                   ("alwaysApply", "false")]
            arts.append(Artifact("cursor", "cursor.rule.territory", "S2", pointers["s2"], OWNED,
                                 owned_md(rfm, ctx.regra(ag, st, sr)), n))
    arts.extend(portable_state_skills("cursor", ctx))
    return arts


# ------------------------------------------------------------------ GitHub Copilot

COPILOT_TOOL_MAP = (("read", ("Read", "NotebookRead")),
                    ("search", ("Grep", "Glob", "LS")),
                    ("edit", ("Edit", "Write", "MultiEdit", "NotebookEdit")),
                    ("execute", ("Bash",)),
                    ("web", ("WebFetch", "WebSearch")))
COPILOT_ALIASES = ("read", "search", "edit", "execute", "web", "agent", "todo")


def copilot_tools(agent):
    out = []
    for alias, names in COPILOT_TOOL_MAP:
        if alias == "edit" and is_gate(agent):
            continue
        if any(t in names for t in agent["tools"]):
            out.append(alias)
    return out


def copilot(ctx):
    team = ctx.team
    arts = [Artifact("copilot", "copilot.instructions", "S0", ".github/copilot-instructions.md", BLOCK,
                     s0_plus_kernel(team, ".github/agents/{n}.agent.md"))]
    for ag in team["agents"]:
        n = ag["name"]
        pointers = {"s2": ".github/instructions/cs-%s.instructions.md" % n if ag.get("territory") else None,
                    "s4": _shared_playbooks(ctx, ag)}
        body, st, sr = ctx.corpo(ag, pointers["s2"], pointers["s4"])
        tools = "[%s]" % ", ".join(yq(t) for t in copilot_tools(ag))
        fm = [("name", n), ("description", yq(ag["card"]["description"])), ("tools", tools)]
        arts.append(Artifact("copilot", "copilot.agent", "S1", ".github/agents/%s.agent.md" % n, OWNED,
                             owned_md(fm, body), n))
        if pointers["s2"]:
            ifm = [("applyTo", yq(",".join(expand_braces(ag["territory"]))))]
            arts.append(Artifact("copilot", "copilot.instructions.path", "S2", pointers["s2"], OWNED,
                                 owned_md(ifm, ctx.regra(ag, st, sr)), n))
    arts.extend(portable_state_skills("copilot", ctx))
    return arts


# ------------------------------------------------------------------ Codex / AGENTS.md

STATIC_DIR = re.compile(r"^([^*?\[\]{}]+?)/\*\*(?:/\*)?$")


def nested_dir_map(agent, root):
    """Diretórios para AGENTS.md aninhado, ou None se algum glob não for `dir/**` existente."""
    dirs = []
    for glob in agent.get("territory") or []:
        m = STATIC_DIR.match(glob)
        if not m:
            return None
        d = m.group(1).strip("/")
        if not d or d.startswith(".") or not (Path(root) / d).is_dir():
            return None
        dirs.append(d)
    return dirs or None


COPY_RE = re.compile(r"^\s*(?:COPY|ADD)\s+(?:--\S+\s+)*(.+)$", re.I | re.M)


def shipped_dirs(root):
    """Diretórios que um Dockerfile copia para a imagem (None = copia a raiz inteira).

    AGENTS.md aninhado nessas pastas iria para o artefato de build; o S2 vai para o arquivo
    de território compartilhado. `.dockerignore` que exclua AGENTS.md libera o aninhamento.
    """
    root = Path(root)
    ign = root / ".dockerignore"
    if ign.is_file() and re.search(r"(^|/|\*\*/)AGENTS\.md\s*$", ign.read_text(errors="replace"), re.M):
        return set()
    out = set()
    for df in list(root.glob("Dockerfile*")) + list(root.glob("*/Dockerfile*")) + list(root.glob("*.Dockerfile")):
        if not df.is_file():
            continue
        for m in COPY_RE.finditer(df.read_text(errors="replace")):
            parts = m.group(1).split()
            if parts and parts[0].startswith("["):
                continue  # forma JSON: conservador, trata como raiz
            for src in parts[:-1]:
                src = src.strip("./") if src not in (".", "./") else ""
                if src == "":
                    return None
                out.add(src.split("/")[0])
    return out


def codex(ctx):
    team, arts = ctx.team, []
    by_dir, shown = {}, {}
    shipped = shipped_dirs(ctx.root)
    for ag in team["agents"]:
        n = ag["name"]
        dirs = nested_dir_map(ag, ctx.root) if ag.get("territory") else None
        if dirs and (shipped is None or any(d.split("/")[0] in shipped for d in dirs)):
            dirs = None  # pasta vai para a imagem de build: S2 no arquivo compartilhado
        if dirs:
            s2 = ", ".join(contexto_path(d) for d in dirs)
        elif ag.get("territory"):
            s2 = shared_territory_path(n)
        else:
            s2 = None
        pointers = {"s2": s2, "s4": _shared_playbooks(ctx, ag)}
        body, st, sr = ctx.corpo(ag, pointers["s2"], pointers["s4"])
        shown[n] = (st, sr)
        if dirs:
            for d in dirs:
                by_dir.setdefault(d, []).append(ag)
        elif s2:
            ctx.add_shared(Artifact(SHARED, "shared.territory", "S2F", s2, OWNED,
                                    owned_j5(render.s2_data(ag, ctx.kn, st, sr), "território (S2) de %s" % n), n))
        content = "\n".join([
            GEN_MARK_TOML,
            "name = %s" % toml_str(n),
            "description = %s" % toml_str(ag["card"]["description"]),
            "sandbox_mode = %s" % toml_str("workspace-write" if writes(ag) else "read-only"),
            "developer_instructions = %s" % toml_multiline(body),
        ]) + "\n"
        arts.append(Artifact("codex", "codex.agent", "S1", ".codex/agents/%s.toml" % n, OWNED, content, n))
    for d, agents in sorted(by_dir.items()):  # contexto por pasta: FORA do produto (era <pasta>/AGENTS.md)
        arts.append(Artifact("codex", "codex.contexto", "S2", contexto_path(d), OWNED,
                             owned_md(None, render.nested_block(team, agents, ctx.kn, shown))))
    arts.append(Artifact("codex", "codex.agents_md", "S0", "AGENTS.md", BLOCK,
                         s0_plus_kernel(team, ".codex/agents/{n}.toml", [contexto_path(d) for d in sorted(by_dir)])))
    arts.extend(portable_state_skills("codex", ctx))
    return arts


EMITTERS = {"claude-code": claude_code, "cursor": cursor, "copilot": copilot, "codex": codex}


def build(team, kn, root, platforms):
    ctx = Ctx(team, kn, root)
    arts = []
    for p in platforms:
        arts.extend(EMITTERS[p](ctx))
    arts.extend(ctx.shared.values())
    # a camada `fonte/` deixou de ser escrita (D-91 item 3): `ctx.fonte` só serve de registro interno da emissão
    s5 = render.s5_items(team)
    if s5:  # camadas.s5_memoria dos cartões → indexado por cs-memoria (fonte única: não aparece em S0–S2)
        arts.append(Artifact(MAPS, "maps.s5-memoria", "S5", "%s/s5-memoria.json5" % maps.KNOW_DIR, OWNED,
                             owned_j5({"schema_version": 1, "items": s5},
                                      "S5 memória (camadas.s5_memoria dos cartões), lida por cs-memoria buscar")))
    for ag in team["agents"]:  # lista completa e priorizada de invariantes (o cartão do gate aponta para ela)
        if render.invariant_count(ag, kn.facts):
            arts.append(Artifact(MAPS, "maps.invariants", "S5", render.invariants_path(ag["name"]), OWNED,
                                 owned_j5(render.invariants_data(ag, kn.facts),
                                          "invariantes de %s (lista completa, priorizada)" % ag["name"]), ag["name"]))
    texts, _ = maps.build(root, team)
    for name in sorted(texts):
        arts.append(Artifact(MAPS, "maps." + name.split(".")[0], "S5", "%s/%s" % (maps.KNOW_DIR, name), OWNED,
                             texts[name]))
    for a in arts:  # caminhos do layout canônico → zonas, pelo mapa único (cslib.zonas)
        a.path, a.content = canon(a.path), canon(a.content)
    paths = [a.path for a in arts]
    dup = sorted({p for p in paths if paths.count(p) > 1})
    if dup:
        raise EmitError("dois artefatos no mesmo caminho: %s" % dup)
    return sorted(arts, key=lambda a: a.path)


def manifest_platforms(platforms):
    """Plataformas cujo manifesto esta emissão governa (SHARED vai junto de qualquer não-Claude)."""
    out = set(platforms) | {MAPS, FONTE}
    if out - {"claude-code", MAPS, FONTE}:
        out.add(SHARED)
    return out


def governed_platforms(platforms=None):
    """O que `cs.py emit` GOVERNA no manifesto: toda plataforma conhecida + mapas, fonte e compartilhados. Quem não
    está em `platforms` (as em uso) tem seus artefatos podados — nada órfão de plataforma removida."""
    return set(ALL_PLATFORMS) | {MAPS, FONTE, SHARED}
