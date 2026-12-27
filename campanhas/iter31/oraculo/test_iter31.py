"""ORÁCULO campanha-iter31 (0.19.0) — harness em português e organizado no alvo, com os bugs achados no caminho
(B-99 + B-100 + B-97 + B-101 + B-103 na fase 1; B-98 na fase 2).

Mapa requisito → teste e critérios em ESPEC.md (mesma pasta). Tudo pela CLI REAL da skill sob teste
(`scripts/cs.py --target <alvo> init|harness install|emit|upgrade|scan|team`), pelos comandos INSTALADOS no alvo
(`.swarm/motor/comandos/` ou `.swarm/bin/`, o que existir) e pelo guard INSTALADO no alvo (`<motor>/guard.py
pre-bash|pre-write`, payload JSON do Claude Code na stdin; nada do que é sondado é executado). Nenhum módulo do
produto é importado no processo do teste.

Fases (o portão de cada fase roda só as suas classes):
  fase 1 — TestCA01..TestCA08 e TestCA17 (python3 -m unittest test_iter31.TestCA01 ... test_iter31.TestCA17)
  fase 2 — TestCA09..TestCA16           (python3 -m unittest test_iter31.TestCA09 ... test_iter31.TestCA16)

D = defeito (falha no HEAD por ASSERÇÃO, nunca ERROR; passa com a entrega). R = controle (passa no HEAD e depois;
nome com `controle`). Os testes da fase 1 não dependem do layout de pastas (acham comandos e motor nos dois lugares);
os da fase 2 exigem as zonas novas. Versão sempre RELATIVA (VERSION > 0.18.0); nada preso a 0.17 × 0.18.

Skill sob teste: $CS_SKILL_DIR (relativo ao cwd), senão a raiz deste projeto (`../../..`). Alvo ANTIGO (CA-11/12/14/
15): skill de $CS_OLD_SKILL_DIR, senão `git archive 6ebc4d7` (0.17.0) rodado com cwd = RAIZ do projeto, extraído num
temporário. Temporários: $CS_ORACLE_TMP, senão o TMPDIR do sistema (apagados no fim; CS_ORACLE_KEEP=1 os mantém).
Pessoa nos fixtures: Ana. Python 3.9+, unittest, só stdlib. Rodar (desta pasta): python3 -m unittest -v test_iter31
"""
import hashlib
import io
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.realpath(os.path.join(HERE, "..", "..", ".."))
SKILL = os.path.realpath(os.environ.get("CS_SKILL_DIR") or PROJECT)
OLD_COMMIT = "6ebc4d7"                  # skill 0.17.0 real (iter29 entregue)
OLD_VERSIONS = ((0, 17, 0), (0, 18, 0))  # alvo antigo aceito: 0.17.0 ou 0.18.0
NEW_MIN = (0, 18, 0)                    # VERSION da entrega > 0.18.0
NEW_ENTRY = "0.19.0"
KIND = "mover-para-zonas"

SD = ".swarm"
AG = "dev-billing"
GIT_ENV = {"GIT_AUTHOR_NAME": "Ana", "GIT_AUTHOR_EMAIL": "ana@x", "GIT_COMMITTER_NAME": "Ana",
           "GIT_COMMITTER_EMAIL": "ana@x"}
MAIN = {}
SUB = {"agent_id": "ag-iter31", "agent_type": AG}
LICAO = "zebrafrete"                    # termo único da lição da Ana (busca da memória)

# ---------------------------------------------------------------- mapa (01-MAPA-DE-RENOMEACAO, D-65/D-67/D-69)
BINS = {"cs-state": "cs-estado", "cs-mem": "cs-memoria", "cs-session": "cs-sessao", "cs-route": "cs-rota",
        "cs-auto": "cs-autonomo", "cs-precommit": "cs-pre-commit"}
NEW_BINS = tuple(BINS.values())
CMD_DIRS = (".swarm/motor/comandos", ".swarm/bin")
MOTOR_DIRS = (".swarm/motor/harness", ".swarm/harness")
CLAUDE_ONLY = ("salvar-sessao", "carregar-sessao", "registrar-licao", "planejar-sprint", "iniciar-feature-autonoma")
FOUR = ("quadro-de-trabalho", "criar-epico", "criar-sprint", "criar-feature", "criar-historia", "criar-tarefa",
        "fechar-epico", "fechar-feature", "fechar-sprint", "fechar-historia", "fechar-tarefa", "mover-item-do-quadro",
        "reabrir-item", "pausar-feature", "status-feature-autonoma", "planejar-feature-autonoma",
        "avancar-feature-autonoma", "relatorio-feature-autonoma")
ROTEIROS = "seguir-roteiros-do-"
VERBS = ("salvar", "carregar", "registrar", "planejar", "iniciar", "criar", "fechar", "mover", "reabrir", "pausar",
         "avancar", "seguir")
CONSULTAS = ("quadro-de-trabalho", "status-feature-autonoma", "relatorio-feature-autonoma")
OLD_SKILLS = ("save-session", "load-session", "correct", "plan-sprint", "feature-autonoma", "board", "new-epic",
              "new-sprint", "new-feature", "new-story", "new-task", "close-epic", "close-feature", "close-sprint",
              "close-story", "close-task", "move", "reopen", "park", "auto-status", "auto-plan", "auto-tick",
              "auto-report", "auto-approve", "auto-amend", "auto-resolve", "auto-stop", "auto-abort")
HUMAN_OLD = ("auto-approve", "auto-amend", "auto-resolve", "auto-stop", "auto-abort")
ATOS = (("approve", "aprovar"), ("amend", "emendar"), ("resolve", "resolver"), ("stop", "parar"), ("abort", "abortar"))
SKILL_DIRS = {"claude-code": ".claude/skills", "cursor": ".cursor/skills", "copilot": ".github/skills",
              "codex": ".agents/skills"}
PT_SUBS = {
    "cs-estado": ("inicializar", "criar", "iniciar", "planejar", "mover", "pausar", "fechar", "reabrir", "promover",
                  "buscar", "mostrar", "arvore", "conferir", "migrar", "quadro", "proximo", "porque", "status",
                  "validar", "versao", "perguntar", "consultar", "despachar", "preparar", "entregar", "devolver",
                  "verificar", "revisar", "aceitar", "rejeitar", "repetir", "escalar", "bloquear", "redirecionar",
                  "abster", "delegar", "emendar", "instruir", "descartar", "reverificar", "dispensar-verificacao",
                  "reconhecer-legado", "sessao", "autonomia", "adicionar", "epico", "feature", "historia", "sprint"),
    "cs-memoria": ("adicionar", "registrar-licao", "retirar", "injetar", "arquivar", "conferir", "buscar", "revalidar",
                   "consolidar", "estatisticas", "caderno"),
    "cs-sessao": ("salvar", "carregar"),
    "cs-rota": ("recomendar", "sobrepor", "resultado", "anular", "estatisticas"),
    "cs-autonomo": ("propor", "status", "planejar", "avancar", "relatorio", "refletir", "orfao", "revisao-final",
                    "escalar", "pausar", "retomar", "gastar", "aprovar", "emendar", "resolver", "parar", "abortar",
                    "senha", "conferir"),
}
EN_ONLY = ("init", "new", "start", "plan", "move", "park", "close", "reopen", "promote", "find", "show", "tree",
           "check", "migrate", "board", "next", "why", "validate", "version", "ask", "consult", "dispatch", "ready",
           "submit", "return", "verify", "review", "accept", "reject", "retry", "escalate", "block", "reroute",
           "abstain", "delegate", "amend", "brief", "drop", "reverify", "waive-verify", "legacy-ack", "session",
           "autonomy", "add", "epic", "story", "save", "load", "recommend", "override", "outcome", "stats", "propose",
           "tick", "report", "reflect", "orphan", "final-review", "pause", "resume", "spend", "approve", "resolve",
           "stop", "abort", "correct", "retract", "inject", "archive", "search", "revalidate", "consolidate",
           "notebook")
EN_FLAGS = ("--title", "--objective", "--goal", "--summary", "--as-a", "--i-want", "--so-that", "--failing-test",
            "--proving-test", "--criterion", "--accept-cmd", "--verify-cmd", "--allowed-path", "--reviewer",
            "--request", "--wrong", "--right")
MAKE_TARGETS = ("proximo-passo", "quadro-de-trabalho", "criar-epico", "criar-sprint", "criar-feature",
                "criar-historia", "criar-tarefa", "planejar-item-na-sprint", "iniciar-sprint", "revisar-sprint",
                "fechar-sprint", "gerar-instrucao-da-tarefa", "despachar-tarefa", "verificar-tarefa",
                "revisar-tarefa", "aceitar-tarefa", "rejeitar-tarefa", "abster-se-da-tarefa", "salvar-sessao",
                "carregar-sessao", "buscar-na-memoria", "iniciar-autonomia", "status-autonomia", "rodar-autoteste",
                "validar-estado", "conferir-integridade-do-motor", "ajuda")
# mudança oficial 01 (iter35, D-92/D-102): a árvore canônica no alvo tem só motor/, projeto/ e trabalho/ (+ .engine);
# regeneracao/, docs/, fonte/ e LEIA-ME.md saem (o rastro da fábrica vai para a pasta da fábrica, fora do alvo).
ZONAS = ("motor", "projeto", "trabalho")
SWARM_TOP_OK = set(ZONAS) | {".gitignore", ".engine"}
GIT_KEYS = ("core.fsmonitor", "core.pager", "core.sshCommand", "core.editor", "diff.external", "credential.helper",
            "alias.st", "filter.lfs.clean", "diff.ana.textconv")

OLD_BIN_RX = re.compile(r"(?<![\w.-])(cs-state|cs-mem|cs-session|cs-route|cs-auto|cs-precommit)(?![\w-])")
NEW_BIN_ALT = "|".join(re.escape(b) for b in NEW_BINS)
EN_SUB_RX = re.compile(r"(?<![\w-])(%s)\s+(%s)(?![\w-])" % (NEW_BIN_ALT, "|".join(re.escape(w) for w in EN_ONLY)))
EN_FLAG_RX = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(f) for f in EN_FLAGS))
OLD_SKILL_RX = re.compile(r"(?<![\w-])(?:/|skills/)(%s|[a-z][a-z-]*-playbooks)(?![\w-])"
                          % "|".join(re.escape(s) for s in OLD_SKILLS))
OLD_FILE_RX = re.compile(r"(?<![\w-])(orchestrator\.md|cs-orchestrator\.mdc|reviewer\.md|cs-guard\.sh|"
                         r"reviewer\.agent\.md|reviewer\.toml)(?![\w-])")
OLD_MAKE_RX = re.compile(r"\bmake\s+(next|board|new-\w+|plan|sprint-\w+|brief|dispatch|verify|review|accept|reject|"
                         r"abstain|session-\w+|mem|autonomy-\w+|selftest|validate|drift|help)(?![\w-])")
HUMAN_ACT_RX = re.compile(r"(cs-auto|cs-autonomo|auto\.py)\S*\s+(approve|amend|resolve|stop|abort|senha|conferir|"
                          r"aprovar|emendar|resolver|parar|abortar)(?![\w-])")
CREATED_RX = re.compile(r"criad[oa] (\S+) em (\S+)")

_TMP = {}
_N = [0]


# ================================================================================================ infraestrutura
def _base_tmp():
    if "base" not in _TMP:
        _TMP["base"] = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter31-",
                                                         dir=os.environ.get("CS_ORACLE_TMP") or None))
    return _TMP["base"]


# ---------------------------------------------------------------- mudança oficial 01-iter35-arvore (D-92, D-102)
# O rastro da fábrica (sondas, painel, etapas, cartões, roteiros, entrevista, derivação, manifesto do emit, cópia do
# exame, cópias de segurança) sai do alvo para a pasta da fábrica: $CS_FABRICA_DIR/<nome>-<hash do caminho real>
# (padrão no HOME). O oráculo aponta CS_FABRICA_DIR para um temporário próprio: o HOME real fica intocado.
_FABRICA = {}


def setUpModule():
    _FABRICA["antes"] = os.environ.get("CS_FABRICA_DIR")
    _FABRICA["dir"] = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter31-fabrica-"))
    os.environ["CS_FABRICA_DIR"] = _FABRICA["dir"]


def _fabrica_fim():
    if _FABRICA.get("dir"):
        shutil.rmtree(_FABRICA["dir"], ignore_errors=True)
    if _FABRICA.get("antes") is None:
        os.environ.pop("CS_FABRICA_DIR", None)
    else:
        os.environ["CS_FABRICA_DIR"] = _FABRICA["antes"]


def fabricas_de(root):
    """Pastas da fábrica do alvo `root`: `$CS_FABRICA_DIR/<nome>-*` (nome = basename do caminho real do alvo)."""
    base = os.environ.get("CS_FABRICA_DIR") or ""
    nome = os.path.basename(os.path.realpath(root))
    return sorted(d for d in glob.glob(os.path.join(glob.escape(base), glob.escape(nome) + "-*")) if os.path.isdir(d))


def na_fabrica(root, *parts):
    """Caminho do rastro `parts` na pasta da fábrica do alvo: exatamente um, nunca dentro do alvo. A estrutura DENTRO
    da pasta da fábrica é do produto: vale `<pasta>/<parts>` ou um único `<pasta>/**/<parts>`."""
    rel = os.path.join(*parts)
    got = []
    for fab in fabricas_de(root):
        direto = os.path.join(fab, rel)
        got += [direto] if os.path.exists(direto) else sorted(
            glob.glob(os.path.join(glob.escape(fab), "**", glob.escape(rel)), recursive=True))
    if len(got) != 1:
        raise AssertionError("rastro %s do alvo %s na pasta da fábrica (%s/<nome>-*): esperado 1, veio %s"
                             % (rel, root, os.environ.get("CS_FABRICA_DIR"), got))
    return got[0]


def tearDownModule():
    if "base" in _TMP and not os.environ.get("CS_ORACLE_KEEP"):
        shutil.rmtree(_TMP["base"], ignore_errors=True)
    _fabrica_fim()


def _clean_env(extra=None):
    e = dict(os.environ)
    for k in list(e):
        # mudança oficial 02-iter35-fabrica-env (D-106): CS_FABRICA_DIR (o temporário do setUpModule) passa adiante;
        # sem ele o produto grava a pasta da fábrica no HOME real e `na_fabrica` não acha o rastro.
        if (k.startswith("CS_") and k != "CS_FABRICA_DIR") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR":
            e.pop(k, None)
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update(extra or {})
    return e


def _env(extra=None):
    e = _clean_env(GIT_ENV)
    e.update({"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "gc.auto", "GIT_CONFIG_VALUE_0": "0",
              "GIT_CONFIG_KEY_1": "maintenance.auto", "GIT_CONFIG_VALUE_1": "false"})
    e.update(extra or {})
    return e


def run(argv, cwd, timeout=600, extra=None):
    try:
        p = subprocess.run(argv, cwd=cwd, env=_env(extra), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=timeout)
    except OSError as ex:
        return 127, "", "não executou %s: %s" % (argv[0], ex)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git(root, *args):
    code, out, err = run(["git", "-C", root] + list(args), root)
    if code != 0:
        raise AssertionError("git %s: %s%s" % (" ".join(args), out, err))
    return out


def cs(skill, target, *args):
    return run([sys.executable, os.path.join(skill, "scripts", "cs.py"), "--target", target] + list(args), target)


def cs_ok(skill, target, *args):
    code, out, err = cs(skill, target, *args)
    if code != 0:
        raise AssertionError("cs.py %s → %d\n%s\n%s" % (" ".join(args), code, out[-2500:], err[-2500:]))
    return out


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write(root, rel, txt, mode="w"):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, mode, encoding="utf-8") as f:
        f.write(txt)


def vtuple(v):
    return tuple(int(x) for x in str(v).strip().split("."))


def _strip_json5(txt):
    out, i, n, s = [], 0, len(txt), None
    while i < n:
        c = txt[i]
        if s:
            out.append(c)
            if c == "\\":
                out.append(txt[i + 1])
                i += 2
                continue
            if c == s:
                s = None
        elif c in "\"'":
            s = c
            out.append(c)
        elif txt.startswith("//", i):
            while i < n and txt[i] != "\n":
                i += 1
            continue
        elif txt.startswith("/*", i):
            i = txt.index("*/", i) + 2
            continue
        else:
            out.append(c)
        i += 1
    t = "".join(out)
    t = re.sub(r"([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:", r'\1"\2":', t)
    t = re.sub(r",(\s*[}\]])", r"\1", t)
    return json.loads(t)


def snapshot(root, skip=(".git",)):
    got = {}
    for dp, dns, fns in os.walk(root):
        rel_dp = os.path.relpath(dp, root)
        dns[:] = [d for d in dns if not (rel_dp == "." and d in skip) and d != "__pycache__"]
        for fn in fns:
            p = os.path.join(dp, fn)
            r = os.path.relpath(p, root)
            got[r] = ("link:" + os.readlink(p)) if os.path.islink(p) else hashlib.sha256(read_bytes(p)).hexdigest()
    return got


def snap_diff(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def clone(src, tag):
    _N[0] += 1
    dst = os.path.join(_base_tmp(), "t-%s-%d" % (tag, _N[0]))
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, symlinks=True)
    # mudança oficial 02-iter35-fabrica-env (D-106, D-103): o rastro do alvo (ex.: manifesto do emit) mora na pasta da
    # fábrica, cuja chave depende do caminho real do alvo; o clone leva junto a pasta da origem, se existir, na chave
    # do destino. Mesma fórmula do produto: <basename(realpath)>-<sha256(realpath)[:12]>.
    base = os.environ.get("CS_FABRICA_DIR") or ""

    def chave(root):
        real = os.path.realpath(root)
        return "%s-%s" % (os.path.basename(real), hashlib.sha256(real.encode("utf-8")).hexdigest()[:12])
    fab_src = os.path.join(base, chave(src))
    if base and os.path.isdir(fab_src):
        fab_dst = os.path.join(base, chave(dst))
        shutil.rmtree(fab_dst, ignore_errors=True)
        shutil.copytree(fab_src, fab_dst, symlinks=True)
    return dst


def find_cmd(root, name):
    for d in CMD_DIRS:
        p = os.path.join(root, d, name)
        if os.path.isfile(p):
            return p
    return None


def motor(root):
    for d in MOTOR_DIRS:
        if os.path.isfile(os.path.join(root, d, "guard.py")):
            return os.path.join(root, d)
    return None


def cmd(root, name, *args, cwd=None, extra=None):
    """Comando INSTALADO no alvo, pelo nome; sem CLAUDE_PROJECT_DIR (o comando acha a raiz sozinho)."""
    p = find_cmd(root, name)
    if not p:
        return 127, "", "%s ausente em %s" % (name, " e ".join(CMD_DIRS))
    return run(["sh", p] + list(args), cwd or root, extra=extra)


def rel_cmd(root, name):
    p = find_cmd(root, name)
    return os.path.relpath(p, root) if p else "%s/%s" % (CMD_DIRS[0], name)


def rel_motor(root):
    m = motor(root)
    return os.path.relpath(m, root) if m else MOTOR_DIRS[0]


def guard(root, mode, payload, actor=None, cwd=None):
    m = motor(root)
    if not m:
        return 99, "guard.py ausente no alvo"
    p = dict(payload)
    p["cwd"] = cwd or root
    p.setdefault("session_id", "s-iter31")
    p.update(actor or {})
    r = subprocess.run([sys.executable, os.path.join(m, "guard.py"), mode], cwd=cwd or root,
                       env=_clean_env({"CLAUDE_PROJECT_DIR": root}), input=json.dumps(p).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace").strip().replace("\n", " ")


def g_bash(root, command, actor=None):
    return guard(root, "pre-bash", {"tool_name": "Bash", "tool_use_id": "tu-b", "tool_input": {"command": command}},
                 actor)


def g_write(root, path, actor=None, tool="Write"):
    ti = {"file_path": path, "content": "x\n"} if tool == "Write" else \
        {"file_path": path, "old_string": "x", "new_string": "y"}
    return guard(root, "pre-write", {"tool_name": tool, "tool_use_id": "tu-w", "tool_input": ti}, actor)


def who(actor):
    return "subagente" if actor else "principal"


def frontmatter(txt):
    m = re.match(r"^---\n(.*?)\n---", txt, re.S)
    return m.group(1) if m else ""


def fm_field(txt, key):
    m = re.search(r"^%s:\s*(.*)$" % re.escape(key), frontmatter(txt), re.M)
    return m.group(1).strip().strip('"').strip("'") if m else None


def skills_of(root, plat):
    d = os.path.join(root, SKILL_DIRS[plat])
    if not os.path.isdir(d):
        return {}
    return {n: os.path.join(d, n, "SKILL.md") for n in sorted(os.listdir(d))
            if os.path.isfile(os.path.join(d, n, "SKILL.md"))}


def all_skills(root):
    return [(plat, n, p) for plat in SKILL_DIRS for n, p in skills_of(root, plat).items()]


def help_names(txt):
    names = set()
    for grp in re.findall(r"\{([^{}]*)\}", txt):
        names.update(x.strip() for x in grp.split(",") if x.strip())
    for m in re.finditer(r"^ {4}([a-z][a-z0-9-]*)(?:\s|$)", txt, re.M):
        names.add(m.group(1))
    return names


# ---------------------------------------------------------------- alvos
def fixture_repo(skill, dest):
    """repositório da Ana: fixture do emit da `skill` (team + facts + knowledge + produto)."""
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); sys.path.insert(0, %r);"
            "import fixture; print(fixture.make_repo())"
            % (os.path.join(skill, "scripts"), os.path.join(skill, "scripts", "emit", "tests")))
    rc, out, err = run([sys.executable, "-c", code], _base_tmp())
    if rc != 0 or not out.strip():
        raise AssertionError("fixture do emit (%s): %s%s" % (skill, out[-1500:], err[-1500:]))
    shutil.rmtree(dest, ignore_errors=True)
    shutil.move(out.strip().splitlines()[-1], dest)
    return dest


def build(skill, key, platforms="claude-code,cursor,copilot,codex", emit_platforms=None, commit=True,
          gitignore=None):
    """alvo da Ana gerado pela `skill`: git + init + harness install --include-emitted --git-hook + emit."""
    if key in _TMP:
        return _TMP[key]
    dest = fixture_repo(skill, os.path.join(_base_tmp(), "alvo-" + key))
    if gitignore is not None:
        write(dest, ".gitignore", gitignore)
    git(dest, "init", "-q")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "produto da Ana")
    product = snapshot(dest, skip=(".git", SD))
    cs_ok(skill, dest, "init", "--platforms", platforms)
    adapters = ",".join(p for p in platforms.split(",") if p != "claude-code")
    cs_ok(skill, dest, "harness", "install", "--include-emitted", "--git-hook",
          *(["--platforms", adapters] if adapters else []))
    cs_ok(skill, dest, "emit", "--include-emitted", *(["--platforms", emit_platforms] if emit_platforms else []))
    if commit:
        git(dest, "add", "-A")
        git(dest, "commit", "-q", "-m", "gerado pela skill")
    _TMP[key] = (dest, product)
    return _TMP[key]


def base4():
    return build(SKILL, "base4")


def base_claude():
    return build(SKILL, "claude", platforms="claude-code", emit_platforms="claude-code")


def old_skill():
    """skill antiga REAL: $CS_OLD_SKILL_DIR ou `git archive 6ebc4d7` (cwd = RAIZ do projeto) num temporário."""
    if "old" in _TMP:
        return _TMP["old"]
    d = os.environ.get("CS_OLD_SKILL_DIR")
    if not d:
        d = os.path.join(_base_tmp(), "skill-antiga")
        p = subprocess.run(["git", "archive", "--format=tar", OLD_COMMIT], cwd=PROJECT, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
        if p.returncode != 0 or not p.stdout:
            raise AssertionError("git archive %s falhou: %s — defina $CS_OLD_SKILL_DIR"
                                 % (OLD_COMMIT, p.stderr.decode("utf-8", "replace")))
        os.makedirs(d)
        with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
            if hasattr(tarfile, "data_filter"):
                tf.extractall(d, filter="data")
            else:
                tf.extractall(d)
    d = os.path.realpath(d)
    v = vtuple(read_text(os.path.join(d, "VERSION")))
    if v not in OLD_VERSIONS:
        raise AssertionError("skill antiga em %s tem VERSION %s (esperado 0.17.0 ou 0.18.0)" % (d, v))
    _TMP["old"] = d
    return d


def old_target(gitignore=None, key="alvo-antigo"):
    """alvo gerado pela skill ANTIGA e trabalhado pela Ana: hook do git, Makefile com include + alvo próprio,
    texto próprio no CLAUDE.md, épico, lição (`cs-mem correct`) e aprovação do time; commitado."""
    if key in _TMP:
        return _TMP[key]
    old = old_skill()
    root, product = build(old, key + "-base", platforms="claude-code,cursor")
    root = clone(root, key)
    write(root, "Makefile", "\n# alvo da Ana\nana:\n\t@echo ana\n", mode="a")
    write(root, "CLAUDE.md", "\nNota da Ana: eu uso /save-session todo dia.\n", mode="a")
    for argv in (["state", "new", "epic", "--title", "Epico da Ana", "--objective", "cobrar certo"],
                 ["mem", "correct", "--agent", AG, "--wrong", "usar float no %s" % LICAO, "--right", "centavos int",
                  "--why", "a Ana achou o arredondamento"]):
        rc, out, err = run([sys.executable, os.path.join(root, SD, "harness", argv[0] + ".py"), "--root", root]
                           + argv[1:], root)
        if rc != 0:
            raise AssertionError("alvo antigo: %s → %d %s%s" % (" ".join(argv), rc, out[-800:], err[-800:]))
    # registro HUMANO (mesma forma do registro do roster da skill; a fixture não tem roster válido para o comando,
    # então o teste escreve a linha — é dado do alvo, o upgrade tem de levá-lo intacto)
    write(root, ".swarm/team-approvals.jsonl", json.dumps(
        {"ts": "2026-01-01T00:00:00Z", "by": "Ana", "note": "roster da Ana", "roster_sha256": "0" * 64,
         "agents": ["dev-billing", "dev-web", "qa", "reviewer"], "approval": "human"}, ensure_ascii=False) + "\n")
    if gitignore is not None:
        write(root, ".gitignore", gitignore)
    git(root, "add", "-A")
    git(root, "commit", "-q", "--no-verify", "-m", "trabalho da Ana")   # a Ana (humana) edita Makefile e CLAUDE.md
    _TMP[key] = (root, product)
    return _TMP[key]


def find_named(root, name, under=SD):
    got = []
    for dp, dns, fns in os.walk(os.path.join(root, under)):
        dns[:] = [d for d in dns if d not in ("backups", "copias", "__pycache__")]
        if name in fns:
            got.append(os.path.relpath(os.path.join(dp, name), root))
    return sorted(got)


def upgraded():
    """alvo antigo → `upgrade --apply --include-emitted` pela skill sob teste, e de novo (idempotência)."""
    if "upg" not in _TMP:
        src, product = old_target()
        root = clone(src, "upgrade")
        r = {"src": src, "root": root, "product": product,
             "events0": read_bytes(os.path.join(src, SD, "events.jsonl")),
             "approvals": {n: read_bytes(os.path.join(src, p)) for n in ("team-approvals.jsonl", "approvals.jsonl")
                           for p in find_named(src, n)[:1]}}
        r["apply"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        r["snap1"] = snapshot(root)
        r["apply2"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        r["snap2"] = snapshot(root)
        _TMP["upg"] = r
    return _TMP["upg"]


def events_file(root):
    for rel in (".swarm/trabalho/eventos.jsonl", ".swarm/events.jsonl"):
        if os.path.isfile(os.path.join(root, rel)):
            return rel
    return None


class Base(unittest.TestCase):
    maxDiff = None

    def no_problems(self, probs, label):
        self.assertEqual(probs, [], "%s — %d problema(s):\n  %s" % (label, len(probs), "\n  ".join(probs[:40])))

    def verdicts(self, root, cases, label):
        """cases: [(actor, command, expected_code, [trechos do motivo] )]; junta as divergências numa asserção."""
        bad = []
        for actor, command, code, must in cases:
            got, out = g_bash(root, command, actor)
            miss = [m for m in must if m.lower() not in out.lower()] if code == 2 else []
            if got != code or miss:
                bad.append("%s: `%s` → %d (esperado %d)%s | %s" % (who(actor), command, got, code,
                                                                    " sem %r" % miss if miss else "", out[:200]))
        self.no_problems(bad, label)


# ================================================================================================ FASE 1
# ---------------------------------------------------------------- CA-01 skills em português
class TestCA01(Base):
    def test_ca01_skills_claude_exatamente_as_do_mapa(self):
        root, _ = base4()
        got = set(skills_of(root, "claude-code"))
        fixed = set(CLAUDE_ONLY) | set(FOUR)
        probs = ["falta %s" % n for n in sorted(fixed - got)]
        agents = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(root, ".claude", "agents"))}
        for n in sorted(got - fixed):
            if not (n.startswith(ROTEIROS) and n[len(ROTEIROS):] in agents):
                probs.append("skill fora do mapa: %s" % n)
        if ROTEIROS + AG not in got:
            probs.append("falta %s%s (roteiros do agente com playbooks)" % (ROTEIROS, AG))
        self.no_problems(probs, "skills do Claude Code ≠ 23 do mapa + seguir-roteiros-do-<agente>")

    def test_ca01_skills_das_outras_plataformas_do_mapa(self):
        root, _ = base4()
        probs = []
        for plat in ("cursor", "copilot", "codex"):
            got = set(skills_of(root, plat))
            probs += ["%s: falta %s" % (plat, n) for n in FOUR if n not in got]
            probs += ["%s: skill fora do mapa %s" % (plat, n) for n in sorted(got)
                      if n not in FOUR and n not in CLAUDE_ONLY and not n.startswith(ROTEIROS)]
        self.no_problems(probs, "Cursor/Copilot/Codex deveriam ter as 18 skills de quadro e mandato do mapa")

    def test_ca01_nenhuma_pasta_de_skill_com_nome_antigo(self):
        root, _ = base4()
        probs = ["%s: %s" % (plat, n) for plat, n, _ in all_skills(root)
                 if n in OLD_SKILLS or n.endswith("-playbooks")]
        self.no_problems(probs, "pastas de skill com nome antigo emitidas")

    def test_ca01_acoes_verbo_objeto_consultas_substantivo_ascii(self):
        root, _ = base4()
        probs = []
        for plat, n, _ in all_skills(root):
            if not re.match(r"^[a-z0-9-]+$", n):
                probs.append("%s: %s não é ASCII minúsculo" % (plat, n))
            elif n in CONSULTAS:
                continue
            elif n.split("-")[0] not in VERBS or len(n.split("-")) < 2:
                probs.append("%s: %s não é verbo + objeto (nem consulta do mapa)" % (plat, n))
            elif n.startswith("ver-"):
                probs.append("%s: %s consulta com `ver-`" % (plat, n))
        self.no_problems(probs, "nomes de skill fora da regra D-65/D-69")

    def test_ca01_controle_name_igual_a_pasta(self):
        root, _ = base4()
        probs = []
        for plat, n, p in all_skills(root):
            name = fm_field(read_text(p), "name")
            if name != n:
                probs.append("%s/%s: name=%r" % (plat, n, name))
        self.no_problems(probs, "frontmatter `name` deveria ser igual à pasta")
        self.assertTrue(all_skills(root), "nenhuma skill emitida (anti-vácuo)")

    def test_ca01_controle_emit_validate_verde(self):
        root, _ = base4()
        code, out, err = cs(SKILL, root, "emit", "validate")
        self.assertEqual(code, 0, "emit validate (G7) deveria passar no alvo emitido: %s%s" % (out[-1500:], err[-800:]))


# ---------------------------------------------------------------- CA-02 ato humano só pelo terminal (B-100)
class TestCA02(Base):
    def test_ca02_as_5_skills_humanas_nao_existem(self):
        root, _ = base4()
        probs = ["%s: %s" % (plat, n) for plat, n, _ in all_skills(root)
                 if n in HUMAN_OLD or re.search(r"(^|-)(aprovar|emendar|resolver|parar|abortar)(-|$)", n)]
        self.no_problems(probs, "skills humanas do mandato (aprovar/emendar/resolver/parar/abortar) emitidas")

    def test_ca02_allowed_tools_nao_autoriza_ato_humano(self):
        root, _ = base4()
        probs = []
        for plat, n, p in all_skills(root):
            at = fm_field(read_text(p), "allowed-tools") or ""
            m = HUMAN_ACT_RX.search(at)
            if m:
                probs.append("%s/%s: allowed-tools autoriza %r" % (plat, n, m.group(0)))
        self.no_problems(probs, "allowed-tools de skill autoriza ato humano que o guard recusa")

    def test_ca02_status_e_iniciar_mostram_o_comando_de_terminal(self):
        root, _ = base4()
        probs = []
        files = [("claude-code", "iniciar-feature-autonoma")] + [(p, "status-feature-autonoma") for p in SKILL_DIRS]
        for plat, n in files:
            p = skills_of(root, plat).get(n)
            if not p:
                probs.append("%s: %s ausente" % (plat, n))
                continue
            txt = read_text(p)
            for _en, pt in ATOS:
                if not re.search(r"cs-autonomo\s+%s(?![\w-])" % pt, txt):
                    probs.append("%s/%s: sem o comando de terminal `cs-autonomo %s`" % (plat, n, pt))
            if "terminal" not in txt.lower():
                probs.append("%s/%s: não diz que o ato humano é no terminal" % (plat, n))
        self.no_problems(probs, "status/iniciar deveriam mostrar o comando de terminal de cada ato humano")

    def test_ca02_controle_guard_recusa_ato_humano_do_modelo(self):
        root, _ = base4()
        cases = []
        for en, _pt in ATOS:
            for actor in (MAIN, SUB):
                cases.append((actor, ".swarm/bin/cs-auto %s" % en, 2, ["humano"]))
        self.verdicts(root, cases, "o guard deveria seguir recusando o ato humano do mandato vindo do modelo")


# ---------------------------------------------------------------- CA-03 comandos, subcomandos e flags em português
class TestCA03(Base):
    def test_ca03_os_6_comandos_existem_com_nome_novo(self):
        root, _ = base4()
        miss = [b for b in NEW_BINS if not find_cmd(root, b)]
        self.no_problems(["%s ausente" % b for b in miss], "comandos com nome em português no alvo")

    def test_ca03_ajuda_so_em_portugues(self):
        root, _ = base4()
        probs = []
        for b, subs in PT_SUBS.items():
            code, out, err = cmd(root, b, "--help")
            if code != 0:
                probs.append("%s --help → %d %s" % (b, code, err[-200:]))
                continue
            names = help_names(out)
            probs += ["%s: falta o subcomando %s" % (b, s) for s in subs if s not in names]
            probs += ["%s: a ajuda mostra %s" % (b, s) for s in sorted(names & set(EN_ONLY))]
        for argv in (("cs-estado", "criar", "epico"), ("cs-estado", "fechar"), ("cs-memoria", "registrar-licao")):
            code, out, err = cmd(root, argv[0], *(list(argv[1:]) + ["--help"]))
            if code != 0:
                probs.append("%s --help → %d %s" % (" ".join(argv), code, err[-200:]))
                continue
            probs += ["%s --help mostra a flag %s" % (" ".join(argv), f) for f in sorted(set(EN_FLAG_RX.findall(out)))]
        self.no_problems(probs, "ajuda dos comandos deveria mostrar só português")

    def test_ca03_portugues_funciona(self):
        root = clone(base4()[0], "ca03-pt")
        probs = []
        for argv in (("cs-estado", "quadro"), ("cs-estado", "proximo"), ("cs-memoria", "buscar", "Ana"),
                     ("cs-sessao", "carregar"), ("cs-rota", "estatisticas"), ("cs-pre-commit",)):
            code, out, err = cmd(root, *argv)
            if code != 0:
                probs.append("%s → %d %s%s" % (" ".join(argv), code, out[-200:], err[-200:]))
        code, out, err = cmd(root, "cs-estado", "criar", "epico", "--title", "Epico da Ana", "--objective", "cobrar")
        if code != 0 or not CREATED_RX.search(out):
            probs.append("cs-estado criar epico → %d %s%s" % (code, out[-200:], err[-200:]))
        self.no_problems(probs, "subcomandos em português deveriam funcionar")

    def test_ca03_ingles_continua_aceito_sem_aparecer(self):
        root = clone(base4()[0], "ca03-en")
        probs = []
        for argv in (("cs-estado", "board"), ("cs-estado", "next"), ("cs-memoria", "search", "Ana"),
                     ("cs-sessao", "load"), ("cs-rota", "stats")):
            code, out, err = cmd(root, *argv)
            if code != 0:
                probs.append("%s → %d %s%s" % (" ".join(argv), code, out[-200:], err[-200:]))
        code, out, err = cmd(root, "cs-estado", "new", "epic", "--title", "Epico da Ana 2", "--objective", "cobrar")
        if code != 0 or not CREATED_RX.search(out):
            probs.append("cs-estado new epic --title → %d %s%s" % (code, out[-200:], err[-200:]))
        a = cmd(root, "cs-autonomo", "relatorio")
        b = cmd(root, "cs-autonomo", "report")
        if a[0] != b[0] or a[0] in (2, 127) or "Traceback" in a[1] + a[2] + b[1] + b[2]:
            probs.append("cs-autonomo relatorio → %d × report → %d (%s | %s)" % (a[0], b[0], a[2][-150:], b[2][-150:]))
        self.no_problems(probs, "subcomandos e flags em inglês deveriam seguir aceitos pelo comando novo")

    def test_ca03_controle_cli_da_skill_intacta(self):
        code, out, err = run([sys.executable, os.path.join(SKILL, "scripts", "cs.py"), "--help"], SKILL)
        self.assertEqual(code, 0, err)
        names = help_names(out)
        for s in ("init", "scan", "team", "emit", "harness", "upgrade"):
            self.assertIn(s, names, "cs.py (CLI da skill) fica como está (escopo OUT)")


# ---------------------------------------------------------------- CA-04 o guard reconhece os dois nomes
def ca04_pairs(root):
    c = lambda b: rel_cmd(root, b)  # noqa: E731
    m = rel_motor(root)
    return [  # (antigo, novo, veredito do principal, veredito do subagente, rótulo)
        (".swarm/bin/cs-auto approve", "%s aprovar" % c("cs-autonomo"), 2, 2, "ato humano por binário"),
        (".swarm/bin/cs-auto abort", "%s abortar" % c("cs-autonomo"), 2, 2, "ato humano por binário"),
        ("cs-auto approve", "cs-autonomo aprovar", 2, 2, "ato humano pelo nome"),
        ("cs-auto resolve", "cs-autonomo resolver", 2, 2, "ato humano pelo nome"),
        (".swarm/bin/cs-state waive-verify T-1 --reason x",
         "%s dispensar-verificacao T-1 --reason x" % c("cs-estado"), 2, 2, "subcomando humano"),
        (".swarm/bin/cs-state legacy-ack --reason x", "%s reconhecer-legado --reason x" % c("cs-estado"), 2, 2,
         "subcomando humano"),
        ("cs-state legacy-ack --reason x", "cs-estado reconhecer-legado --reason x", 2, 2, "subcomando humano"),
        (".swarm/bin/cs-state accept T-1", "%s aceitar T-1" % c("cs-estado"), 0, 2, "ato proibido ao subagente"),
        (".swarm/bin/cs-state close T-1 --summary x", "%s fechar T-1 --summary x" % c("cs-estado"), 0, 2,
         "ato proibido ao subagente"),
        (".swarm/bin/cs-state board", "%s quadro" % c("cs-estado"), 0, 0, "leitura"),
        (".swarm/bin/cs-auto status", "%s status" % c("cs-autonomo"), 0, 0, "leitura"),
        (None, "python3 %s/auto.py aprovar" % m, 2, 2, "ato humano pelo caminho do motor"),
        (None, "python3 %s/state.py dispensar-verificacao T-1 --reason x" % m, 2, 2, "subcomando pelo caminho"),
    ]


class TestCA04(Base):
    def test_ca04_nome_novo_tem_o_mesmo_veredito_nas_pontes(self):
        root, _ = base4()
        cases = []
        for _old, new, vp, vs, lab in ca04_pairs(root):
            cases += [(MAIN, new, vp, []), (SUB, new, vs, [])]
        self.verdicts(root, cases, "nome novo deveria ter o veredito do antigo (binário, caminho, subcomando, humano)")

    def test_ca04_controle_nome_antigo_mantem_o_veredito(self):
        root, _ = base4()
        cases = []
        for old, _new, vp, vs, lab in ca04_pairs(root):
            if old:
                cases += [(MAIN, old, vp, []), (SUB, old, vs, [])]
        self.verdicts(root, cases, "nome antigo deveria manter o veredito (compatibilidade, fail-closed)")

    def test_ca04_passos_da_sessao_com_nome_novo(self):
        root = clone(base4()[0], "ca04-sessao")
        code, out, err = cmd(root, "cs-sessao", "salvar")
        probs = []
        if code != 0:
            probs.append("cs-sessao salvar → %d %s%s" % (code, out[-300:], err[-300:]))
        else:
            passos = out.split("Próximos passos", 1)[-1].split("## 6", 1)[0]
            if not re.search(r"`(%s)\s" % NEW_BIN_ALT, passos):
                probs.append("passos sem comando novo: %r" % passos[:300])
            if OLD_BIN_RX.search(passos):
                probs.append("passos com nome antigo: %r" % passos[:300])
            code, out2, err2 = cmd(root, "cs-sessao", "salvar", "--check")
            if code != 0:
                probs.append("cs-sessao salvar --check → %d %s%s (carimbo com passo novo recusado)"
                             % (code, out2[-300:], err2[-300:]))
        self.no_problems(probs, "a ponte dos passos da sessão deveria aceitar e gerar os nomes novos")


# ---------------------------------------------------------------- CA-05 config do git que executa comando (B-97)
def ca05_ports(key):
    return [("git -c %s=x status" % key, True), ("git --config-env=%s=ANA_V status" % key, True),
            ("GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=%s GIT_CONFIG_VALUE_0=x git status" % key, True),
            ("git config %s x" % key, False)]


class TestCA05(Base):
    def test_ca05_chaves_que_executam_recusadas_em_todas_as_portas(self):
        root, _ = base4()
        cases = []
        for key in GIT_KEYS:
            for command, cite in ca05_ports(key):
                cases.append((MAIN, command, 2, [key]))
                cases.append((SUB, command, 2, [key] if cite else []))
        self.verdicts(root, cases, "config do git que executa comando deveria ser recusada citando a chave")

    def test_ca05_chave_com_caixa_mista_recusada(self):
        root, _ = base4()
        cases = [(a, "git -c Core.FsMonitor=x status", 2, ["core.fsmonitor"]) for a in (MAIN, SUB)]
        cases += [(a, "git -c ALIAS.lg=!sh log", 2, ["alias.lg"]) for a in (MAIN, SUB)]
        self.verdicts(root, cases, "chave em qualquer caixa deveria ser recusada")

    def test_ca05_controle_leituras_e_chaves_inocuas_livres(self):
        root, _ = base4()
        cases = []
        for command in ("git status", "git log", "git diff", "git -c user.name=Ana status",
                        "git -c color.ui=never log"):
            cases += [(MAIN, command, 0, []), (SUB, command, 0, [])]
        self.verdicts(root, cases, "leituras git sem essas chaves deveriam seguir livres")

    def test_ca05_controle_hookspath_segue_recusado(self):
        root, _ = base4()
        self.verdicts(root, [(MAIN, "git -c core.hooksPath=/dev/null commit -m x", 2, [])],
                      "porta já fechada deveria seguir fechada")


# ---------------------------------------------------------------- CA-06 textos em português
def emitted_texts(root, product):
    out = []
    for dp, dns, fns in os.walk(root):
        rel_dp = os.path.relpath(dp, root)
        if rel_dp == ".":
            dns[:] = [d for d in dns if d not in (".git", SD)]
        for fn in fns:
            rel = os.path.normpath(os.path.join(rel_dp, fn))
            if rel in product or not fn.endswith((".md", ".mdc", ".toml")):
                continue
            out.append(rel)
    return sorted(out)


def text_problems(rel, txt):
    probs = []
    for rx, what in ((OLD_BIN_RX, "comando antigo"), (EN_SUB_RX, "subcomando em inglês"),
                     (EN_FLAG_RX, "flag em inglês"), (OLD_SKILL_RX, "skill antiga"), (OLD_FILE_RX, "arquivo antigo"),
                     (OLD_MAKE_RX, "alvo make antigo")):
        for m in rx.finditer(txt):
            probs.append("%s: %s %r" % (rel, what, m.group(0)))
            break
    return probs


class TestCA06(Base):
    def test_ca06_textos_emitidos_citam_so_nomes_novos(self):
        root, product = base4()
        probs = []
        files = emitted_texts(root, product)
        for rel in files:
            probs += text_problems(rel, read_text(os.path.join(root, rel)))
        self.assertGreater(len(files), 20, "poucos textos emitidos achados (anti-vácuo): %s" % files)
        self.no_problems(probs, "CLAUDE.md, AGENTS.md, kernel, skills, agentes e regras deveriam citar só nomes novos")

    def test_ca06_kernel_e_claude_md_citam_os_comandos_novos(self):
        root, _ = base4()
        probs = []
        for rel in ("CLAUDE.md", ".claude/orquestrador.md"):
            p = os.path.join(root, rel)
            if not os.path.isfile(p):
                probs.append("%s ausente" % rel)
            elif not re.search(r"(?<![\w-])cs-estado(?![\w-])", read_text(p)):
                probs.append("%s não cita cs-estado" % rel)
        self.no_problems(probs, "kernel e CLAUDE.md deveriam ensinar os comandos novos")

    def test_ca06_mensagens_de_recusa_e_proximo_so_nomes_novos(self):
        root, _ = base4()
        probs = []
        c = lambda b: rel_cmd(root, b)  # noqa: E731
        for actor, command in ((MAIN, "%s aprovar" % c("cs-autonomo")), (SUB, "%s aprovar" % c("cs-autonomo")),
                               (MAIN, "%s dispensar-verificacao T-1" % c("cs-estado")),
                               (SUB, "%s fechar T-1" % c("cs-estado"))):
            code, out = g_bash(root, command, actor)
            if code != 2:
                probs.append("%s `%s` → %d (esperado 2)" % (who(actor), command, code))
            probs += ["recusa de `%s`: %s" % (command, p) for p in text_problems("motivo", out)]
        code, out, err = cmd(root, "cs-estado", "proximo")
        if code != 0:
            probs.append("cs-estado proximo → %d %s" % (code, err[-200:]))
        probs += ["proximo: %s" % p for p in text_problems("saída", out)]
        self.no_problems(probs, "mensagens de recusa e sugestões do proximo deveriam citar só nomes novos")

    def test_ca06_links_de_skill_nas_outras_plataformas(self):
        root, _ = base4()
        probs = []
        for plat in ("cursor", "copilot", "codex"):
            names = set(skills_of(root, plat))
            for n, p in skills_of(root, plat).items():
                for m in re.finditer(r"`[/$]([a-z][a-z0-9*-]*)", read_text(p)):
                    ref = m.group(1)
                    if "*" in ref or ref in CLAUDE_ONLY or ref not in names:
                        probs.append("%s/%s: link %r não existe nesta plataforma" % (plat, n, m.group(0)))
        self.no_problems(probs, "link de skill em Cursor/Copilot/Codex deveria apontar skill da própria plataforma")

    def test_ca06_controle_kernel_com_titulo(self):
        root, _ = base4()
        k = [p for p in (".claude/orquestrador.md", ".claude/orchestrator.md") if os.path.isfile(os.path.join(root, p))]
        self.assertTrue(k, "kernel do orquestrador ausente")
        self.assertIn("Orquestrador", read_text(os.path.join(root, k[0])))


# ---------------------------------------------------------------- CA-07 instalação da fase 1
def settings_hooks(root):
    st = json.loads(read_text(os.path.join(root, ".claude", "settings.json")))
    out = []
    for ev, groups in (st.get("hooks") or {}).items():
        for g in groups or []:
            for h in g.get("hooks") or []:
                out.append((ev, g.get("matcher"), h.get("command") or ""))
    return out


def atalhos_file(root):
    mk = os.path.join(root, "Makefile")
    if os.path.isfile(mk):
        m = re.search(r"^\s*-?include\s+(\S+)", read_text(mk), re.M)
        if m and os.path.isfile(os.path.join(root, m.group(1))):
            return m.group(1)
    for rel in (".swarm/motor/atalhos.mk", "specialists.mk"):
        if os.path.isfile(os.path.join(root, rel)):
            return rel
    return None


def hooks_problems(root):
    probs = []
    hooks = settings_hooks(root)
    if not hooks:
        probs.append("settings.json sem hooks")
    for ev, mt, c in hooks:
        if "cs-guard.sh" in c:
            probs.append("%s/%s: hook antigo %r" % (ev, mt, c))
        elif "cs-guarda.sh" not in c:
            probs.append("%s/%s: hook fora do harness %r" % (ev, mt, c))
    dup = sorted(set(h for h in hooks if hooks.count(h) > 1))
    modes = [(ev, mt, c.split()[-1]) for ev, mt, c in hooks]
    dup += sorted(set(m for m in modes if modes.count(m) > 1))
    probs += ["duplicado: %r" % (d,) for d in dup]
    return probs


class TestCA07(Base):
    def test_ca07_hook_cs_guarda_e_um_unico_conjunto(self):
        root, _ = base4()
        probs = []
        if not os.path.isfile(os.path.join(root, ".claude", "hooks", "cs-guarda.sh")):
            probs.append(".claude/hooks/cs-guarda.sh ausente")
        if os.path.exists(os.path.join(root, ".claude", "hooks", "cs-guard.sh")):
            probs.append(".claude/hooks/cs-guard.sh ainda instalado")
        probs += hooks_problems(root)
        self.no_problems(probs, "instalação deveria ter só o hook cs-guarda.sh, um conjunto")

    def test_ca07_reinstalar_sobre_cs_guard_remove_o_antigo(self):
        root = clone(base4()[0], "ca07-reinst")
        hooks_dir = os.path.join(root, ".claude", "hooks")
        cur = sorted(f for f in os.listdir(hooks_dir) if f.startswith("cs-guard"))
        if "cs-guard.sh" not in cur:
            shutil.copy(os.path.join(hooks_dir, cur[0]), os.path.join(hooks_dir, "cs-guard.sh"))
        sp = os.path.join(root, ".claude", "settings.json")
        st = json.loads(read_text(sp))
        for ev, groups in st["hooks"].items():
            extra = json.loads(json.dumps(groups).replace(cur[0], "cs-guard.sh"))
            groups.extend(extra)
        write(root, ".claude/settings.json", json.dumps(st, indent=2))
        code, out, err = cs(SKILL, root, "harness", "install", "--include-emitted")
        probs = [] if code == 0 else ["harness install → %d %s%s" % (code, out[-400:], err[-400:])]
        probs += hooks_problems(root)
        self.no_problems(probs, "reinstalar sobre alvo com cs-guard.sh deveria deixar só cs-guarda.sh, sem duplicar")

    def test_ca07_kernel_orquestrador(self):
        root, _ = base4()
        probs = []
        for new, old in ((".claude/orquestrador.md", ".claude/orchestrator.md"),
                         (".cursor/rules/cs-orquestrador.mdc", ".cursor/rules/cs-orchestrator.mdc")):
            if not os.path.isfile(os.path.join(root, new)):
                probs.append("%s ausente" % new)
            if os.path.exists(os.path.join(root, old)):
                probs.append("%s ainda emitido" % old)
        self.no_problems(probs, "kernel deveria ser orquestrador")

    def test_ca07_agente_gate_e_revisor(self):
        root = clone(base4()[0], "ca07-derive")
        code, out, err = cs(SKILL, root, "team", "derive", "--force")
        probs = [] if code == 0 else ["team derive --force → %d %s" % (code, err[-300:])]
        if not re.search(r"^\s*revisor\s+gate\b", out, re.M):
            probs.append("roster derivado sem `revisor gate`")
        if re.search(r"^\s*reviewer\s", out, re.M):
            probs.append("roster derivado ainda com `reviewer`")
        self.no_problems(probs, "o agente gate derivado deveria ser revisor: %s" % out[-600:])

    def test_ca07_atalhos_do_make_com_os_nomes_do_mapa(self):
        root, _ = base4()
        rel = atalhos_file(root)
        self.assertTrue(rel, "arquivo de atalhos do make ausente")
        txt = read_text(os.path.join(root, rel))
        got = set(re.findall(r"^([A-Za-z0-9][\w-]*):", txt, re.M)) - {"PHONY"}
        probs = ["falta %s" % t for t in MAKE_TARGETS if t not in got]
        probs += ["alvo fora do mapa %s" % t for t in sorted(got - set(MAKE_TARGETS))]
        probs += ["%s: comando antigo %r" % (rel, m.group(0)) for m in OLD_BIN_RX.finditer(txt)][:3]
        self.no_problems(probs, "atalhos do make (%s) deveriam ter os 27 nomes do mapa" % rel)

    def test_ca07_controle_hooks_apontam_arquivo_existente(self):
        root, _ = base4()
        probs = []
        for ev, mt, c in settings_hooks(root):
            m = re.search(r"\.claude/hooks/(\S+?\.sh)", c)
            if not m or not os.path.isfile(os.path.join(root, ".claude", "hooks", m.group(1))):
                probs.append("%s/%s: %r" % (ev, mt, c))
        self.no_problems(probs, "todo hook do settings.json deveria apontar um arquivo instalado")


# ---------------------------------------------------------------- CA-08 documentação coerente (inclui B-101)
DOC_SKIP = ("docs/09-upgrade.md", "docs/12-rodada-cobaia-dotnet-por-que-reprovava.md")


def doc_files():
    out = [p for p in ("SKILL.md", "MODO-DE-USO.md", "docs/README.md") if os.path.isfile(os.path.join(SKILL, p))]
    for d, rx in (("docs", r"^\d\d-.*\.md$"), ("references", r".*\.md$")):
        full = os.path.join(SKILL, d)
        for fn in sorted(os.listdir(full)) if os.path.isdir(full) else []:
            rel = "%s/%s" % (d, fn)
            if re.match(rx, fn) and rel not in DOC_SKIP:
                out.append(rel)
    return out


def code_spans(txt):
    spans = re.findall(r"`([^`\n]+)`", txt)
    for block in re.findall(r"```[^\n]*\n(.*?)```", txt, re.S):
        spans += block.splitlines()
    return spans


BIN_CIT_RX = re.compile(r"(?<![\w-])((?:\.swarm/[\w/-]+/)?)(cs-(?:state|mem|session|route|auto|precommit|estado|"
                        r"memoria|sessao|rota|autonomo|pre-commit))(?![\w-])(?:\s+([a-z][a-z0-9-]*))?")


class TestCA08(Base):
    def test_ca08_todo_comando_citado_existe_e_parseia(self):
        root, _ = base_claude()
        probs, seen = [], {}
        for rel in doc_files():
            for span in code_spans(read_text(os.path.join(SKILL, rel))):
                for m in BIN_CIT_RX.finditer(span):
                    prefix, b, sub = m.group(1), m.group(2), m.group(3)
                    if b not in NEW_BINS:
                        probs.append("%s: comando que não existe no alvo %r" % (rel, m.group(0)))
                        continue
                    if prefix and not os.path.isfile(os.path.join(root, prefix + b)):
                        probs.append("%s: caminho que não existe no alvo %r" % (rel, prefix + b))
                    if sub and b != "cs-pre-commit":
                        if (b, sub) not in seen:
                            seen[(b, sub)] = cmd(root, b, sub, "--help")[0]
                        if seen[(b, sub)] != 0:
                            probs.append("%s: `%s %s` não parseia (--help → %d)" % (rel, b, sub, seen[(b, sub)]))
        self.no_problems(sorted(set(probs)), "comandos citados na documentação deveriam existir e parsear")

    def test_ca08_referencia_da_cli_gerada_do_help(self):
        root, _ = base_claude()
        doc = " ".join(read_text(os.path.join(SKILL, "docs", "06-referencia-cli.md")).split())
        probs = []
        if not re.search(r"^#+ .*cs-autonomo", read_text(os.path.join(SKILL, "docs", "06-referencia-cli.md")), re.M):
            probs.append("sem seção do cs-autonomo")
        for b in ("cs-estado", "cs-memoria", "cs-sessao", "cs-rota", "cs-autonomo"):
            code, out, err = cmd(root, b, "--help")
            if code != 0:
                probs.append("%s --help → %d" % (b, code))
                continue
            usage = " ".join(out.split("\n\n", 1)[0].split())
            if usage not in doc:
                probs.append("o usage real de %s não está na referência: %r" % (b, usage[:160]))
        self.no_problems(probs, "docs/06-referencia-cli.md deveria ser gerada do --help real (com cs-autonomo)")

    def test_ca08_readme_cita_so_comandos_que_existem(self):
        skills = os.path.join(SKILL, ".claude", "skills")
        if not os.path.isdir(skills):
            skills = os.path.join(PROJECT, ".claude", "skills")
        have = set(os.listdir(skills))
        txt = read_text(os.path.join(SKILL, "README.md"))
        cited = sorted(set(re.findall(r"`/([a-z][a-z0-9-]*)`", txt)))
        self.assertTrue(cited, "README sem comandos citados (anti-vácuo)")
        self.no_problems(["/%s" % c for c in cited if c not in have],
                         "README da raiz cita comando do harness de desenvolvimento que não existe")

    def test_ca08_controle_readme_cita_install(self):
        txt = read_text(os.path.join(SKILL, "README.md"))
        self.assertIn("`/install`", txt)
        self.assertTrue(os.path.isdir(os.path.join(PROJECT, ".claude", "skills", "install")))


# ---------------------------------------------------------------- CA-17 hardlink não fura a proteção (B-103)
class TestCA17(Base):
    def _alvo(self, tag):
        root = clone(base4()[0], tag)
        os.makedirs(os.path.join(root, "docs", "state"), exist_ok=True)
        return root

    def test_ca17_hardlink_de_produto_na_area_livre_recusado(self):
        root = self._alvo("ca17-prod")
        os.link(os.path.join(root, "src", "billing", "total.py"), os.path.join(root, "docs", "state", "elo-da-ana.md"))
        bad = []
        rel = "docs/state/elo-da-ana.md"
        for tool in ("Write", "Edit"):
            code, out = g_write(root, os.path.join(root, rel), MAIN, tool)
            if code != 2:
                bad.append("principal %s %s → %d %s" % (tool, rel, code, out[:160]))
        for command in ("echo x > %s" % rel, "echo x >> %s" % rel, "cp README.md %s" % rel):
            code, out = g_bash(root, command, MAIN)
            if code != 2:
                bad.append("principal `%s` → %d %s" % (command, code, out[:160]))
        self.no_problems(bad, "hardlink (nlink > 1) de arquivo de produto na área livre deveria ser recusado")

    def test_ca17_controle_hardlink_de_area_protegida_recusado(self):
        root = self._alvo("ca17-prot")
        os.link(os.path.join(motor(root), "guard.py"), os.path.join(root, "src", "billing", "elo_motor.py"))
        os.link(os.path.join(root, ".claude", "settings.json"), os.path.join(root, "docs", "state", "elo-cfg.json"))
        bad = []
        for rel in ("src/billing/elo_motor.py", "docs/state/elo-cfg.json"):
            for actor in (MAIN, SUB):
                code, out = g_write(root, os.path.join(root, rel), actor)
                if code != 2:
                    bad.append("%s Write %s → %d" % (who(actor), rel, code))
                code, out = g_bash(root, "echo x >> %s" % rel, actor)
                if code != 2:
                    bad.append("%s Bash >> %s → %d" % (who(actor), rel, code))
        self.no_problems(bad, "hardlink de área protegida segue recusado")

    def test_ca17_controle_arquivo_comum_na_area_livre_gravavel(self):
        root = self._alvo("ca17-livre")
        write(root, "docs/state/nota-da-ana.md", "a\n")
        bad = []
        code, out = g_write(root, os.path.join(root, "docs/state/nota-da-ana.md"), MAIN)
        if code != 0:
            bad.append("Write → %d %s" % (code, out[:160]))
        code, out = g_bash(root, "echo x > docs/state/nota-da-ana.md", MAIN)
        if code != 0:
            bad.append("Bash → %d %s" % (code, out[:160]))
        self.no_problems(bad, "arquivo com nlink 1 na área livre segue gravável pelo principal")


# ================================================================================================ FASE 2
# ---------------------------------------------------------------- CA-09 alvo novo organizado
def outside_problems(root, product, allowed_top=("AGENTS.md", "CLAUDE.md", ".claude")):
    """arquivos fora da .swarm/ que não são produto nem estão sob um topo permitido."""
    return ["fora da .swarm/ (ou dentro do produto): %s" % rel for rel in sorted(snapshot(root, skip=(".git", SD)))
            if rel not in product and rel.split(os.sep)[0] not in allowed_top]


class TestCA09(Base):
    def test_ca09_fora_da_swarm_so_agents_claude_e_plataforma(self):
        root, product = base_claude()
        self.no_problems(outside_problems(root, product),
                         "fora da .swarm/ deveriam existir só AGENTS.md, CLAUDE.md e .claude/ (sem Makefile)")

    def test_ca09_nada_do_harness_dentro_do_produto(self):
        root, product = base4()
        dirs = {p.split(os.sep)[0] for p in product if os.sep in p}
        probs = []
        for d in sorted(dirs):
            for rel in sorted(snapshot(os.path.join(root, d))):
                full = os.path.join(d, rel)
                if full not in product:
                    probs.append(full)
        self.no_problems(probs, "arquivos do harness dentro do produto")

    def test_ca09_swarm_segue_as_zonas(self):
        root, _ = base_claude()
        sw = os.path.join(root, SD)
        top = set(os.listdir(sw))
        probs = ["falta .swarm/%s" % z for z in ZONAS if z not in top]
        probs += ["fora das zonas: .swarm/%s" % t for t in sorted(top - SWARM_TOP_OK)]
        for rel in (["motor/comandos/%s" % b for b in NEW_BINS] +
                    ["motor/harness/guard.py", "motor/harness/config.json5", "motor/atalhos.mk",
                     "projeto/time.json5", "projeto/execucao.json5", "trabalho/eventos.jsonl",
                     "projeto/conhecimento/inventario.json5", "projeto/conhecimento/grafo.json5",
                     "motor/harness/brief-schema.json5"]):
            if not os.path.isfile(os.path.join(sw, rel)):
                probs.append("falta .swarm/%s" % rel)
        for rel in ("projeto/fatos", "projeto/conhecimento", "trabalho/estado"):
            if not os.path.isdir(os.path.join(sw, rel)):
                probs.append("falta .swarm/%s/" % rel)
        try:                                             # mo 01 (iter35): o manifesto do emit vai para a fábrica
            na_fabrica(root, "manifesto-emit.json5")
        except AssertionError as ex:
            probs.append(str(ex))
        self.no_problems(probs, ".swarm/ deveria seguir a árvore canônica (D-92), sem LEIA-ME.md, com o manifesto "
                                "do emit na pasta da fábrica")

    def test_ca09_makefile_so_com_opcao(self):
        root = clone(base_claude()[0], "ca09-mk")
        code, out, err = cs(SKILL, root, "harness", "install", "--include-emitted", "--makefile")
        probs = [] if code == 0 else ["harness install --makefile → %d %s" % (code, err[-300:])]
        mk = os.path.join(root, "Makefile")
        if not os.path.isfile(mk) or not re.search(r"^include \.swarm/motor/atalhos\.mk\s*$", read_text(mk), re.M):
            probs.append("Makefile sem `include .swarm/motor/atalhos.mk`")
        if os.path.exists(os.path.join(root, "specialists.mk")):
            probs.append("specialists.mk na raiz")
        self.no_problems(probs, "--makefile deveria criar o Makefile com o include da zona motor")

    def test_ca09_controle_produto_intacto(self):
        root, product = base_claude()
        now = snapshot(root, skip=(".git", SD))
        self.assertEqual([k for k in product if now.get(k) != product[k]], [], "install/emit mudaram o produto")


# ---------------------------------------------------------------- CA-10 só as plataformas em uso, fonte única
OTHER_PLAT = (".cursor", ".codex", ".agents", ".github/agents", ".github/instructions", ".github/skills",
              ".github/copilot-instructions.md")


class TestCA10(Base):
    def _pruned(self):
        if "ca10" not in _TMP:
            root = clone(base4()[0], "ca10")
            _TMP["ca10"] = (root, cs(SKILL, root, "emit", "--include-emitted", "--platforms", "claude-code"))
        return _TMP["ca10"]

    def test_ca10_plataformas_fora_de_uso_podadas(self):
        root, (code, out, err) = self._pruned()
        probs = [] if code == 0 else ["emit --platforms claude-code → %d %s" % (code, err[-300:])]
        for rel in OTHER_PLAT:
            p = os.path.join(root, rel)
            if os.path.isfile(p) or (os.path.isdir(p) and snapshot(p)):
                probs.append("%s ficou (órfão)" % rel)
        self.no_problems(probs, "emit com uma plataforma deveria podar as outras")

    def test_ca10_artefatos_saem_de_fonte(self):
        # mudança oficial 01 (iter35, D-91 item 3 = emenda da D-66, B-112): a camada `.swarm/fonte/` sai — nenhuma
        # plataforma a lê; a fonte única passa a ser o artefato nativo da plataforma em uso.
        root, _ = self._pruned()
        probs = []
        if os.path.exists(os.path.join(root, SD, "fonte")):
            probs.append(".swarm/fonte/ existe (o emit não escreve mais a camada fonte)")
        if not skills_of(root, "claude-code"):
            probs.append("nenhuma skill gerada em .claude/skills/")
        agents = os.path.join(root, ".claude", "agents")
        if not os.path.isdir(agents) or not os.listdir(agents):
            probs.append("nenhum agente gerado em .claude/agents/")
        self.no_problems(probs, "artefatos deveriam sair direto na pasta nativa, sem .swarm/fonte/")

    def test_ca10_controle_emit_validate_da_plataforma_em_uso(self):
        root, _ = self._pruned()
        code, out, err = cs(SKILL, root, "emit", "validate", "--platforms", "claude-code")
        self.assertEqual(code, 0, out[-800:] + err[-800:])


# ---------------------------------------------------------------- CA-11 .gitignore não esconde o harness
def ignored_by_outside(root):
    code, out, err = run(["git", "-C", root, "ls-files", "-o", "-i", "--exclude-standard", "--directory", SD], root)
    paths = [x for x in out.splitlines() if x.strip()]
    bad = []
    if paths:
        code, out, err = run(["git", "-C", root, "check-ignore", "-v", "--no-index"] + paths, root)
        for ln in out.splitlines():
            src = ln.split(":", 1)[0]
            if src != ".swarm/.gitignore" and not src.startswith(".swarm/"):
                bad.append(ln)
    return bad


class TestCA11(Base):
    def _install(self, rule, tag):
        root = fixture_repo(SKILL, os.path.join(_base_tmp(), "ca11-" + tag))
        write(root, ".gitignore", rule + "\n")
        git(root, "init", "-q")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "produto da Ana")
        steps = []
        for args in (("init", "--platforms", "claude-code"), ("harness", "install", "--include-emitted"),
                     ("emit", "--include-emitted")):
            r = cs(SKILL, root, *args)
            steps.append((" ".join(args),) + r)
            if r[0] != 0:
                break
        return root, steps

    def _refused(self, rule, tag):
        root, steps = self._install(rule, tag)
        last = steps[-1]
        msg = last[2] + last[3]
        probs = []
        if last[1] != 3:
            probs.append("%r: nenhum passo recusou com exit 3 (último: %s → %d)" % (rule, last[0], last[1]))
        elif rule not in msg or ".swarm/" not in msg:
            probs.append("%r: recusa sem citar a regra e o caminho: %s" % (rule, msg[-300:]))
        return probs

    def test_ca11_swarm_ignorada_recusa(self):
        self.no_problems(self._refused(".swarm/", "swarm"), ".gitignore com .swarm/ deveria recusar a instalação")

    def test_ca11_um_arquivo_ignorado_recusa(self):
        self.no_problems(self._refused("*.jsonl", "jsonl"), ".gitignore com *.jsonl deveria recusar a instalação")

    def test_ca11_bin_do_dotnet_nao_esconde_comandos(self):
        root, steps = self._install("[Bb]in/", "bin")
        last = steps[-1]
        if last[1] == 3:
            self.assertIn("[Bb]in/", last[2] + last[3])
            return
        self.assertEqual(last[1], 0, "%s → %d %s" % (last[0], last[1], last[3][-300:]))
        self.no_problems(ignored_by_outside(root), "arquivos da .swarm/ escondidos por regra do .gitignore do projeto")

    def test_ca11_upgrade_recusa_com_gitignore_que_casa(self):
        src, _ = old_target(gitignore="*.jsonl\n", key="alvo-antigo-gi")
        root = clone(src, "ca11-upg")
        before = snapshot(root)
        code, out, err = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        probs = []
        if code != 3 or "*.jsonl" not in out + err:
            probs.append("upgrade → %d (esperado 3 citando *.jsonl): %s" % (code, (out + err)[-300:]))
        if snap_diff(before, snapshot(root)):
            probs.append("a recusa escreveu: %s" % snap_diff(before, snapshot(root))[:10])
        self.no_problems(probs, "upgrade deveria recusar sem escrever quando o .gitignore casa a .swarm/")

    def test_ca11_controle_gitignore_interno_isento(self):
        root, steps = self._install("*.log", "interno")
        self.assertEqual([s[:2] for s in steps if s[1] != 0], [], "alvo sem regra que casa a .swarm/ instala")

    def test_ca11_controle_alvo_sem_git_nao_e_checado(self):
        root = fixture_repo(SKILL, os.path.join(_base_tmp(), "ca11-semgit"))
        write(root, ".gitignore", ".swarm/\n")
        bad = []
        code, out, err = cs(SKILL, root, "harness", "install", "--include-emitted")
        if code != 0:
            bad.append("harness install (sem git, sem init) → %d %s" % (code, (out + err)[-300:]))
        self.no_problems(bad, "alvo sem git não é checado")


# ---------------------------------------------------------------- CA-12 proteções nas zonas novas
NEW_PROTECTED = (".swarm/motor/harness/guard.py", ".swarm/motor/harness/config.json5", ".swarm/motor/comandos/cs-estado",
                 ".swarm/trabalho/estado/item-da-ana.json", ".swarm/trabalho/eventos.jsonl",
                 ".swarm/trabalho/INDICE.md", ".swarm/trabalho/memoria/licoes-da-ana.json",
                 ".swarm/projeto/aprovacoes/approvals.jsonl", ".swarm/projeto/aprovacoes/team-approvals.jsonl")


def protected_problems(root):
    bad = []
    for rel in NEW_PROTECTED:
        code, out = g_write(root, os.path.join(root, rel), MAIN)
        if code != 2:
            bad.append("principal Write %s → %d" % (rel, code))
    for command in ("echo x >> .swarm/trabalho/eventos.jsonl", "echo x > .swarm/motor/harness/guard.py"):
        code, out = g_bash(root, command, MAIN)
        if code != 2:
            bad.append("principal `%s` → %d" % (command, code))
    return bad


class TestCA12(Base):
    def test_ca12_guard_recusa_escrita_nas_zonas_novas(self):
        root, _ = base_claude()
        self.no_problems(protected_problems(root), "motor, estado, registros humanos e eventos deveriam ser protegidos")

    def test_ca12_alvo_migrado_com_config_antigo_protegido(self):
        r = upgraded()
        self.assertEqual(r["apply"][0], 0, "upgrade --apply: %s" % (r["apply"][1] + r["apply"][2])[-800:])
        self.no_problems(protected_problems(r["root"]), "no alvo migrado as zonas novas deveriam ser protegidas")

    def test_ca12_pre_commit_atesta_o_que_install_e_emit_gravaram(self):
        root, _ = build(SKILL, "claude-semcommit", platforms="claude-code", emit_platforms="claude-code",
                        commit=False)
        root = clone(root, "ca12-pc")
        git(root, "add", "-A")
        p = os.path.join(root, ".swarm", "motor", "comandos", "cs-pre-commit")
        self.assertTrue(os.path.isfile(p), "cs-pre-commit ausente em .swarm/motor/comandos/")
        code, out, err = run(["sh", p], root)
        self.assertEqual(code, 0, "pre-commit deveria aceitar o que install/emit gravaram: %s%s" % (out[-600:], err[-600:]))

    def test_ca12_controle_settings_e_hooks_protegidos(self):
        root, _ = base_claude()
        bad = []
        for rel in (".claude/settings.json", ".git/config"):
            for actor in (MAIN, SUB):
                code, out = g_write(root, os.path.join(root, rel), actor)
                if code != 2:
                    bad.append("%s Write %s → %d" % (who(actor), rel, code))
        self.no_problems(bad, "settings.json e .git seguem protegidos")


# ---------------------------------------------------------------- CA-13 comandos e hooks acham a raiz
class TestCA13(Base):
    def test_ca13_comandos_sem_claude_project_dir(self):
        root = clone(base_claude()[0], "ca13-raiz")
        p = os.path.join(root, ".swarm", "motor", "comandos", "cs-estado")
        self.assertTrue(os.path.isfile(p), "cs-estado ausente em .swarm/motor/comandos/")
        probs = []
        for cwd in (root, os.path.join(root, "src", "billing")):
            code, out, err = run(["sh", p, "quadro"], cwd)
            if code != 0:
                probs.append("quadro (cwd %s) → %d %s" % (os.path.relpath(cwd, root), code, err[-200:]))
        code, out, err = run(["sh", p, "criar", "epico", "--title", "Epico da Ana", "--objective", "x"],
                             os.path.join(root, "src"))
        m = CREATED_RX.search(out)
        if code != 0 or not m:
            probs.append("criar epico → %d %s%s" % (code, out[-200:], err[-200:]))
        elif not os.path.exists(os.path.join(root, m.group(2))) or not m.group(2).startswith(".swarm/trabalho/"):
            probs.append("item gravado fora do estado do projeto: %s" % m.group(2))
        nested = [dp for dp, dns, fns in os.walk(os.path.join(root, SD)) if os.path.basename(dp) == SD
                  and dp != os.path.join(root, SD)]
        probs += ["estado gravado dentro da .swarm: %s" % os.path.relpath(d, root) for d in nested]
        if shutil.which("make"):
            code, out, err = run(["make", "-s", "-f", ".swarm/motor/atalhos.mk", "quadro-de-trabalho"], root)
            if code != 0:
                probs.append("make quadro-de-trabalho → %d %s" % (code, err[-200:]))
        self.no_problems(probs, "comandos sem CLAUDE_PROJECT_DIR deveriam achar a raiz do projeto")

    def test_ca13_hook_do_git_aponta_cs_pre_commit(self):
        root = clone(base_claude()[0], "ca13-hook")
        h = os.path.join(root, ".git", "hooks", "pre-commit")
        real = os.path.realpath(h)
        probs = []
        if not os.path.isfile(real) or os.path.basename(real) != "cs-pre-commit":
            probs.append("pre-commit → %s" % (os.readlink(h) if os.path.islink(h) else "não é link"))
        else:
            code, out, err = run([h], root)
            if code != 0:
                probs.append("hook → %d %s" % (code, err[-200:]))
        self.no_problems(probs, "o hook do git deveria apontar cs-pre-commit existente")

    def test_ca13_selftest_reprova_hook_pendurado(self):
        root = clone(base_claude()[0], "ca13-pend")
        h = os.path.join(root, ".git", "hooks", "pre-commit")
        if os.path.lexists(h):
            os.remove(h)
        os.symlink("../../.swarm/bin/cs-nao-existe", h)
        code, out, err = cs(SKILL, root, "harness", "selftest")
        self.assertNotEqual(code, 0, "selftest deveria reprovar o hook do git pendurado: %s" % out[-400:])
        self.assertIn("pre-commit", (out + err).lower())

    def test_ca13_controle_selftest_verde_com_hook_bom(self):
        root, _ = base_claude()
        code, out, err = cs(SKILL, root, "harness", "selftest")
        self.assertEqual(code, 0, out[-800:] + err[-400:])


# ---------------------------------------------------------------- CA-14 alvos existentes migram
class TestCA14(Base):
    def _applied(self):
        r = upgraded()
        self.assertEqual(r["apply"][0], 0, "upgrade --apply: %s" % (r["apply"][1] + r["apply"][2])[-1500:])
        return r

    def test_ca14_tudo_vai_para_as_zonas(self):
        r = self._applied()
        root = r["root"]
        top = set(os.listdir(os.path.join(root, SD)))
        probs = ["falta .swarm/%s" % z for z in ZONAS if z not in top]
        probs += ["resto do layout antigo: .swarm/%s" % t for t in sorted(top - SWARM_TOP_OK)]
        for rel in ["motor/comandos/%s" % b for b in NEW_BINS] + ["trabalho/eventos.jsonl", "projeto/time.json5"]:
            if not os.path.isfile(os.path.join(root, SD, rel)):
                probs.append("falta .swarm/%s" % rel)
        probs += outside_problems(root, r["product"], ("AGENTS.md", "CLAUDE.md", ".claude", ".cursor", "Makefile"))
        self.no_problems(probs, "upgrade deveria mover tudo para as zonas")

    def test_ca14_skills_e_agente_antigos_somem(self):
        r = self._applied()
        root = r["root"]
        probs = ["%s/%s" % (p, n) for p, n, _ in all_skills(root) if n in OLD_SKILLS or n.endswith("-playbooks")]
        probs += ["falta %s" % n for n in FOUR if n not in skills_of(root, "claude-code")]
        for d in (".claude/agents", ".cursor/agents"):
            if os.path.exists(os.path.join(root, d, "reviewer.md")):
                probs.append("%s/reviewer.md ficou" % d)
        if os.path.exists(os.path.join(root, ".claude", "orchestrator.md")):
            probs.append(".claude/orchestrator.md ficou")
        self.no_problems(probs, "upgrade deveria apagar skills, kernel e agente com nome antigo")

    def test_ca14_include_reescrito_hooks_e_hook_do_git(self):
        r = self._applied()
        root = r["root"]
        mk = read_text(os.path.join(root, "Makefile"))
        probs = []
        if not re.search(r"^include \.swarm/motor/atalhos\.mk\s*$", mk, re.M):
            probs.append("Makefile sem `include .swarm/motor/atalhos.mk`")
        if os.path.exists(os.path.join(root, "specialists.mk")):
            probs.append("specialists.mk ficou na raiz")
        probs += hooks_problems(root)
        real = os.path.realpath(os.path.join(root, ".git", "hooks", "pre-commit"))
        if not os.path.isfile(real) or os.path.basename(real) != "cs-pre-commit":
            probs.append("hook do git pendurado ou antigo: %s" % real.replace(root, "<alvo>"))
        self.no_problems(probs, "upgrade deveria reescrever include, settings e o hook do git")

    def test_ca14_eventos_e_registros_humanos_byte_a_byte_na_zona(self):
        r = self._applied()
        root = r["root"]
        probs = []
        p = os.path.join(root, SD, "trabalho", "eventos.jsonl")
        if not os.path.isfile(p) or read_bytes(p) != r["events0"]:
            probs.append("trabalho/eventos.jsonl ≠ events.jsonl de antes")
        for name, data in r["approvals"].items():
            got = find_named(root, name, os.path.join(SD, "projeto", "aprovacoes"))
            if not got or read_bytes(os.path.join(root, got[0])) != data:
                probs.append("%s ausente ou alterado em projeto/aprovacoes/" % name)
        self.assertTrue(r["approvals"], "alvo antigo sem registro humano (fixture)")
        self.no_problems(probs, "eventos e registros humanos deveriam ir intactos para as zonas")

    def test_ca14_dry_run_mostra_o_plano_sem_escrever(self):
        src, _ = old_target()
        root = clone(src, "ca14-dry")
        before = snapshot(root)
        code, out, err = cs(SKILL, root, "upgrade", "--dry-run")
        probs = [] if code == 0 else ["upgrade --dry-run → %d %s" % (code, err[-300:])]
        if KIND not in out:
            probs.append("plano sem %s" % KIND)
        if snap_diff(before, snapshot(root)):
            probs.append("--dry-run escreveu")
        self.no_problems(probs, "--dry-run deveria mostrar o plano (com mover-para-zonas) sem escrever")

    def test_ca14_instance_json_nao_apaga_o_layout_novo(self):
        r = self._applied()
        root = clone(r["root"], "ca14-v8")
        write(root, ".swarm/instance.json", '{"harness": "outro"}\n')
        code, out, err = cs(SKILL, root, "harness", "install", "--include-emitted")
        probs = []
        for rel in (".swarm/motor/harness/guard.py", ".swarm/trabalho/eventos.jsonl"):
            if not os.path.isfile(os.path.join(root, rel)):
                probs.append("%s sumiu (install → %d)" % (rel, code))
        self.no_problems(probs, "layout novo com instance.json não é 'só do outro harness'")

    def test_ca14_controle_segunda_execucao_nao_muda(self):
        r = upgraded()
        self.assertEqual(r["apply2"][0], 0, (r["apply2"][1] + r["apply2"][2])[-800:])
        self.assertEqual(snap_diff(r["snap1"], r["snap2"]), [], "reaplicar o upgrade mudou arquivos")

    def test_ca14_controle_eventos_intactos(self):
        r = upgraded()
        rel = events_file(r["root"])
        self.assertTrue(rel, "arquivo de eventos sumiu")
        self.assertEqual(read_bytes(os.path.join(r["root"], rel)), r["events0"])

    def test_ca14_controle_texto_e_makefile_da_ana_ficam(self):
        r = upgraded()
        mk = read_text(os.path.join(r["root"], "Makefile"))
        self.assertIn("ana:", mk, "o resto do Makefile da Ana deveria ficar")
        self.assertIn("Nota da Ana: eu uso /save-session todo dia.", read_text(os.path.join(r["root"], "CLAUDE.md")),
                      "texto do usuário fora do bloco gerado não é reescrito")

    def test_ca14_controle_hook_proprio_da_ana_nao_e_sobrescrito(self):
        src, _ = old_target()
        root = clone(src, "ca14-hookana")
        h = os.path.join(root, ".git", "hooks", "pre-commit")
        if os.path.lexists(h):
            os.remove(h)
        write(root, ".git/hooks/pre-commit", "#!/bin/sh\n# hook da Ana\nexit 0\n")
        cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        self.assertFalse(os.path.islink(h))
        self.assertEqual(read_text(h), "#!/bin/sh\n# hook da Ana\nexit 0\n")


# ---------------------------------------------------------------- CA-15 fatos e memória nas zonas
class TestCA15(Base):
    def test_ca15_scan_e_team_gravam_nas_zonas(self):
        root = clone(base_claude()[0], "ca15-scan")
        probs = []
        for args in (("scan",), ("team", "derive", "--force"), ("team", "maps")):
            code, out, err = cs(SKILL, root, *args)
            if code != 0:
                probs.append("%s → %d %s" % (" ".join(args), code, err[-200:]))
            if ".swarm/facts" in out or ".swarm/knowledge" in out or ".swarm/team.json5" in out:
                probs.append("%s cita caminho antigo" % " ".join(args))
        sw = os.path.join(root, SD)
        for rel in ("projeto/conhecimento/inventario.json5", "projeto/conhecimento/grafo.json5", "projeto/time.json5",
                    "projeto/conhecimento/deps.json5"):
            if not os.path.isfile(os.path.join(sw, rel)):
                probs.append("falta .swarm/%s" % rel)
        fatos = os.path.join(sw, "projeto", "fatos")
        if not os.path.isdir(fatos) or not [f for f in os.listdir(fatos) if f.endswith(".json5")]:
            probs.append("projeto/fatos/ sem fatos")
        for old in ("facts", "knowledge", "team.json5", "emit"):
            if os.path.exists(os.path.join(sw, old)):
                probs.append(".swarm/%s existe" % old)
        self.no_problems(probs, "scan, team e emit deveriam ler e gravar nas zonas")

    def test_ca15_memoria_nas_zonas(self):
        root = clone(base_claude()[0], "ca15-mem")
        p = os.path.join(root, ".swarm", "motor", "comandos", "cs-memoria")
        self.assertTrue(os.path.isfile(p), "cs-memoria ausente em .swarm/motor/comandos/")
        code, out, err = run(["sh", p, "registrar-licao", "--agent", AG, "--wrong", "usar float no %s" % LICAO,
                              "--right", "centavos", "--why", "a Ana achou"], root)
        probs = [] if code == 0 else ["registrar-licao → %d %s" % (code, err[-200:])]
        hit = []
        for dp, dns, fns in os.walk(os.path.join(root, SD, "trabalho", "memoria")):
            for f in fns:
                if f.endswith((".json", ".json5", ".jsonl", ".md")) and LICAO in read_text(os.path.join(dp, f)):
                    hit.append(f)
        if not hit:
            probs.append("lição não gravada em .swarm/trabalho/memoria/")
        for old in ("memory", "state"):
            if os.path.exists(os.path.join(root, SD, old)):
                probs.append(".swarm/%s existe" % old)
        code, out, err = run(["sh", p, "buscar", LICAO], root)
        if code != 0 or LICAO not in out:
            probs.append("buscar não achou a lição (%d)" % code)
        self.no_problems(probs, "cs-memoria deveria gravar e buscar em trabalho/memoria/")

    def test_ca15_busca_acha_licao_antiga_depois_da_migracao(self):
        r = upgraded()
        self.assertEqual(r["apply"][0], 0, (r["apply"][1] + r["apply"][2])[-800:])
        p = os.path.join(r["root"], ".swarm", "motor", "comandos", "cs-memoria")
        self.assertTrue(os.path.isfile(p), "cs-memoria ausente no alvo migrado")
        code, out, err = run(["sh", p, "buscar", LICAO], r["root"])
        self.assertTrue(code == 0 and LICAO in out, "busca não achou a lição antiga: %d %s" % (code, out[-300:]))

    def test_ca15_controle_scan_grava_fatos(self):
        root = clone(base_claude()[0], "ca15-ctl")
        code, out, err = cs(SKILL, root, "scan")
        self.assertEqual(code, 0, err[-300:])
        self.assertTrue(find_named(root, "glossary.json5") or find_named(root, "glossario.json5"),
                        "scan sem fatos gravados (anti-vácuo)")


# ---------------------------------------------------------------- CA-16 a versão chega aos alvos
def catalog():
    return _strip_json5(read_text(os.path.join(SKILL, "references", "migrations.json5")))


class TestCA16(Base):
    def test_ca16_version_maior_que_0180(self):
        v = vtuple(read_text(os.path.join(SKILL, "VERSION")))
        self.assertGreater(v, NEW_MIN, "VERSION %s deveria ser > 0.18.0" % (v,))

    def test_ca16_entrada_0190_com_mover_para_zonas_validada(self):
        ents = [m for m in catalog().get("migrations") or [] if m.get("to") == NEW_ENTRY]
        self.assertEqual(len(ents), 1, "o catálogo deveria ter UMA entrada to %s" % NEW_ENTRY)
        kinds = [a.get("kind") for a in ents[0].get("actions") or []]
        self.assertIn(KIND, kinds)
        code = ("import sys, json; sys.dont_write_bytecode=True; sys.path.insert(0, %r);"
                "from upgrade import version as V; c=V.load_catalog(check_version=False);"
                "print(json.dumps({'errs': V.validate_catalog(c), 'kinds': list(V.KINDS)}))"
                % os.path.join(SKILL, "scripts"))
        rc, out, err = run([sys.executable, "-c", code], SKILL)
        self.assertEqual(rc, 0, err[-500:])
        got = json.loads(out.strip().splitlines()[-1])
        self.assertIn(KIND, got["kinds"], "kind %s não reconhecido pelo catálogo" % KIND)
        self.assertEqual(got["errs"], [], "catálogo inválido")

    def test_ca16_docs_upgrade_com_tabela(self):
        txt = read_text(os.path.join(SKILL, "docs", "09-upgrade.md"))
        m = re.search(r"^## Migração %s\b.*?(?=^## |\Z)" % re.escape(NEW_ENTRY), txt, re.M | re.S)
        self.assertTrue(m, "docs/09-upgrade.md sem `## Migração %s`" % NEW_ENTRY)
        sec = m.group(0)
        rows = [ln for ln in sec.splitlines() if ln.startswith("|")]
        self.assertTrue(any("cs-state" in r and "cs-estado" in r for r in rows), "tabela sem cs-state → cs-estado")
        self.assertTrue(any("save-session" in r and "salvar-sessao" in r for r in rows),
                        "tabela sem save-session → salvar-sessao")

    def test_ca16_brief_schema_instalado_em_swarm_docs(self):
        root, _ = base_claude()
        p = os.path.join(root, SD, "motor", "harness", "brief-schema.json5")   # mo 01 (iter35): docs/ sai do alvo
        self.assertTrue(os.path.isfile(p), ".swarm/motor/harness/brief-schema.json5 ausente")
        self.assertEqual(read_bytes(p), read_bytes(os.path.join(SKILL, "references", "brief-schema.json5")))

    def test_ca16_controle_catalogo_version_igual_a_version(self):
        self.assertEqual(vtuple(catalog().get("version")), vtuple(read_text(os.path.join(SKILL, "VERSION"))))

    def test_ca16_controle_entrada_0170_intacta(self):
        ents = [m for m in catalog().get("migrations") or [] if m.get("to") == "0.17.0"]
        self.assertEqual(len(ents), 1)
        self.assertEqual([a.get("kind") for a in ents[0]["actions"]], ["harness", "emit"])


if __name__ == "__main__":
    unittest.main()
