"""ORÁCULO campanha-iter28 (0.16.0) — ciclo de vida de story/feature/épico no modo árvore (B-79 + B-83 c).

Mapa requisito → teste e critérios em ESPEC.md (mesma pasta). Tudo pelo caminho REAL: alvo da fixture do emit
(init + harness install + emit pela skill), estado em MODO ÁRVORE (`cs-state init`), comandos pelo bin do PRÓPRIO
alvo (`.swarm/harness/state.py --root <alvo>` = cs-state) e pelo `scripts/cs.py` da skill sob teste (`upgrade`).
O board plano (controle do CA-04) usa a fixture dos testes do harness da skill 0.15.0 (`make_repo(with_state=True)`)
e o `scripts/harness/engine/state.py` de cada skill. Nada do produto é importado no processo do teste.

  CA-01  TestCA01  story composta em state/: TODO sem task iniciada/fechada ("a fazer"); ACTIVE com task iniciada ou
                   fechada; BACKLOG/DONE nas outras zonas; sem evento novo; validate --strict.
  CA-02  TestCA02  `next` sugere `cs-state close <id> --summary …` para story, feature, sprint e épico prontos; o close
                   sugerido não recusa por filho aberto; nada é sugerido com filho aberto.
  CA-03  TestCA03  story planejada numa sprint ativa com a feature no backlog: o `next` e a recusa do `start` da task
                   nomeiam `move FEA --to SPR` + `start FEA`; seguindo a dica, a task inicia (ou só recusa por DoR).
  CA-04  TestCA04  as transições de nível do board plano num alvo em árvore recusam (RC 1) citando o comando da árvore,
                   sem "inexistente", sem gravar; no board plano seguem como hoje (diferencial com a 0.15.0).
  CA-05  TestCA05  `tree_transitions` na machines.json5: todo par (comando, nível) executado está declarado (zonas e
                   guardas) e cada declaração bate com a sonda em alvo temporário (matriz par × zona).
  CA-06  TestCA06  `new story --type US` sem critério/história recusa com a mensagem do `task_dor` (1 agente, vários,
                   --dry-run), nada criado; `--fixes` não validado; US completa segue criada.
  CA-07  TestCA07  alvo 0.15.0 real com story ACTIVE sem task iniciada → `upgrade --apply`: story TODO, events.jsonl
                   igual, validate --strict, idempotente; VERSION > 0.15.0 com UMA entrada nova no catálogo.
  CA-08  TestCA08  textos (orquestrador, close-*, move, docs da árvore) descrevem o rollup da story e o caminho
                   `move FEA --to SPR` + `start FEA`, sem as contradições medidas; doctest de comandos verde.

Versão sempre RELATIVA (>). Skill sob teste: $CS_SKILL_DIR, senão a raiz deste projeto. Skill 0.15.0 REAL:
$CS_OLD_SKILL_DIR ou `git archive 362f3c7` (iter27 entregue; o produto não mudou até 3c67a3b). Temporários:
$CS_ORACLE_TMP, senão o TMPDIR do sistema. Python 3.9+, unittest, só stdlib.
Rodar (desta pasta): python3 -m unittest -v test_iter28
"""
import hashlib
import io
import json
import os
import re
import shlex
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
OLD_COMMIT = "362f3c7"          # skill 0.15.0 real (iter27 entregue)
OLD_VERSION = (0, 15, 0)

GIT_ENV = {"GIT_AUTHOR_NAME": "Ana", "GIT_AUTHOR_EMAIL": "ana@x", "GIT_COMMITTER_NAME": "Ana",
           "GIT_COMMITTER_EMAIL": "ana@x"}
SD = ".swarm"
# mudança oficial 03 (iter31 fase 2, mapa `pastas` de nomes.json5): a .swarm/ em zonas. O alvo instalado pela skill
# 0.15.0 continua no layout antigo até o `upgrade --apply` (é a ENTRADA do upgrade); o resto, nas zonas.
HD = os.path.join(SD, "motor", "harness")                          # harness → motor/harness
OLD_HD = os.path.join(SD, "harness")
ZONE_DIRS = {"backlog": os.path.join(SD, "trabalho", "backlog"),     # backlog → trabalho/backlog
             "state": os.path.join(SD, "trabalho", "estado"),        # state → trabalho/estado
             "archive": os.path.join(SD, "trabalho", "arquivo")}     # archive → trabalho/arquivo
OLD_ZONE_DIRS = {z: os.path.join(SD, z) for z in ("backlog", "state", "archive")}
EVENTS = os.path.join(SD, "trabalho", "eventos.jsonl")               # events.jsonl → trabalho/eventos.jsonl
OLD_EVENTS = os.path.join(SD, "events.jsonl")
_OLD_ROOTS = set()   # alvos ainda no layout antigo (instalados pela skill antiga e ainda não atualizados)


def _hd(root):
    return OLD_HD if root in _OLD_ROOTS else HD


def _zone_dirs(root):
    return OLD_ZONE_DIRS if root in _OLD_ROOTS else ZONE_DIRS


def _events(root):
    return OLD_EVENTS if root in _OLD_ROOTS else EVENTS


def _run_json5(root):
    return os.path.join(SD, "run.json5") if root in _OLD_ROOTS else os.path.join(SD, "projeto", "execucao.json5")   # run.json5 → projeto/execucao.json5


# entradas do mapa `pastas` que a fixture do board plano (make_repo(with_state=True) da 0.15.0) usa; o motor 0.19.0
# tem um layout só, então o clone que roda a skill sob teste recebe a MESMA fixture já nas zonas (bytes intactos).
FLAT_TO_ZONES = (("state", os.path.join("trabalho", "estado")),          # state → trabalho/estado
                 ("facts", os.path.join("projeto", "fatos")),            # facts → projeto/fatos
                 ("knowledge", os.path.join("projeto", "conhecimento")),  # knowledge → projeto/conhecimento
                 ("team.json5", os.path.join("projeto", "time.json5")))  # team.json5 → projeto/time.json5


def _flat_to_zones(root):
    for old, new in FLAT_TO_ZONES:
        src, dst = os.path.join(root, SD, old), os.path.join(root, SD, new)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(src, dst)
AG = "dev-billing"
AG2 = "dev-web"
VERIFY = "python3 -m unittest tests.test_ok"
ACEITE_RED = "python3 -m unittest tests.test_red"
ACEITE_AC = "python3 -m unittest accept.test_ac_1"     # vermelho até src/billing/discount.py ter OK
C1 = "AC-1|Dado pedido Quando aplico Então desconta|tests.test_ok"
HIST = ["--as-a", "cliente", "--i-want", "cupom", "--so-that", "pagar menos"]
WHY = "motivo da Ana"
SUMMARY = "fechado pela Ana"
CREATED_RE = re.compile(r"^criad[oa] (\S+) em (\S+)\s*$", re.M)
ISO_RX = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?|\d{8}T\d{6}\d*Z?")
DATE_RX = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")
HEX_RX = re.compile(r"\b[0-9a-f]{12,}\b")
ZONES = ("backlog", "state", "archive")
LEVELS = ("epic", "sprint", "feature", "story", "task")
TREE_CMDS = ("start", "close", "park", "drop", "reopen", "move", "plan")
_TMP = {}


# ================================================================================================ infraestrutura
def _env(extra=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith("CS_") or k in ("CLAUDE_PROJECT_DIR", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            e.pop(k, None)
    e.update(GIT_ENV)
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update({"GIT_CONFIG_COUNT": "3", "GIT_CONFIG_KEY_0": "gc.auto", "GIT_CONFIG_VALUE_0": "0",
              "GIT_CONFIG_KEY_1": "maintenance.auto", "GIT_CONFIG_VALUE_1": "false",
              "GIT_CONFIG_KEY_2": "gc.autoDetach", "GIT_CONFIG_VALUE_2": "false"})
    e.update(extra or {})
    return e


def _run(argv, cwd, timeout=900, extra=None):
    p = subprocess.run(argv, cwd=cwd, env=_env(extra), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git(root, *args):
    code, out, err = _run(["git", "-C", root] + list(args), root)
    if code != 0:
        raise AssertionError("git %s: %s%s" % (" ".join(args), out, err))
    return out


def cs(skill, target, *args):
    return _run([sys.executable, os.path.join(skill, "scripts", "cs.py"), "--target", target] + list(args), target)


def cs_ok(skill, target, *args):
    code, out, err = cs(skill, target, *args)
    if code != 0:
        raise AssertionError("cs.py %s → %d\n%s\n%s" % (" ".join(args), code, out[-3000:], err[-3000:]))
    return out


def st(root, *args):
    """cs-state do PRÓPRIO alvo (o motor instalado: .swarm/harness/state.py --root <alvo>)."""
    return _run([sys.executable, os.path.join(root, _hd(root), "state.py"), "--root", root] + list(args), root)


def st_ok(root, *args):
    code, out, err = st(root, *args)
    if code != 0:
        raise AssertionError("cs-state %s → %d\n%s%s" % (" ".join(args), code, out[-3000:], err[-3000:]))
    return out


def new_id(root, *args):
    out = st_ok(root, "new", *args)
    got = CREATED_RE.findall(out)
    if not got:
        raise AssertionError("`new` deveria imprimir `criado <ID> em <path>`: %r" % out)
    return got[0][0]


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write(root, rel, txt):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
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


def load_any(path):
    txt = read_text(path)
    return json.loads(txt) if path.endswith(".json") else _strip_json5(txt)


def all_items(root):
    """{id: (zona, path, dict)} de todos os arquivos de item da árvore (backlog/state/archive)."""
    got = {}
    for zone in ZONES:
        for dp, _, fns in os.walk(os.path.join(root, _zone_dirs(root)[zone])):
            for fn in fns:
                if not fn.endswith((".json", ".json5")):
                    continue
                p = os.path.join(dp, fn)
                try:
                    d = load_any(p)
                except Exception:
                    continue
                if isinstance(d, dict) and d.get("id") and d.get("kind"):
                    got[d["id"]] = (zone, p, d)
    return got


def item(root, iid):
    got = all_items(root)
    if iid not in got:
        # id antigo (alias) ainda resolve: procura nos aliases
        for k, v in got.items():
            if iid in (v[2].get("aliases") or []):
                return v
        raise AssertionError("item %s sem arquivo na árvore" % iid)
    return got[iid]


def zone(root, iid):
    return item(root, iid)[0]


def snapshot(root, skip=(".git",)):
    """{rel: sha256} de todo arquivo da árvore do alvo (fora .git)."""
    got = {}
    for dp, dns, fns in os.walk(root):
        rel_dp = os.path.relpath(dp, root)
        dns[:] = [d for d in dns if not (rel_dp == "." and d in skip) and d != "__pycache__"]
        for fn in fns:
            p = os.path.join(dp, fn)
            if os.path.islink(p):
                got[os.path.relpath(p, root)] = "link:" + os.readlink(p)
            else:
                got[os.path.relpath(p, root)] = hashlib.sha256(read_bytes(p)).hexdigest()
    return got


def snap_diff(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def events(root):
    p = os.path.join(root, _events(root))
    return [json.loads(ln) for ln in read_text(p).splitlines() if ln.strip()]


def tree_status(root, iid):
    """status de exibição do item em `cs-state tree --json`."""
    out = st_ok(root, "tree", "--json")
    data = json.loads(out)
    stack = [data]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            if x.get("id") == iid and "status" in x:
                return x["status"]
            stack.extend(x.values())
        elif isinstance(x, list):
            stack.extend(x)
    raise AssertionError("%s ausente em `cs-state tree --json`" % iid)


def norm(s, *paths):
    for p in sorted((x for x in paths if x), key=len, reverse=True):
        s = s.replace(p, "<P>")
    return HEX_RX.sub("<H>", DATE_RX.sub("<D>", ISO_RX.sub("<T>", s)))


# ================================================================================================ fixtures
def _base_tmp():
    if "base" not in _TMP:
        _TMP["base"] = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter28-",
                                                         dir=os.environ.get("CS_ORACLE_TMP") or None))
    return _TMP["base"]


def tearDownModule():
    if "base" in _TMP and not os.environ.get("CS_ORACLE_KEEP"):
        shutil.rmtree(_TMP["base"], ignore_errors=True)


def old_skill():
    """A skill 0.15.0 REAL: $CS_OLD_SKILL_DIR ou `git archive 362f3c7` extraído num temporário (sem escrever no repo)."""
    if "old" in _TMP:
        return _TMP["old"]
    d = os.environ.get("CS_OLD_SKILL_DIR")
    if not d:
        d = os.path.join(_base_tmp(), "skill-0150")
        p = subprocess.run(["git", "-C", PROJECT, "archive", "--format=tar", OLD_COMMIT], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
        if p.returncode != 0:
            raise AssertionError("não consegui extrair a skill (git archive %s): %s — defina $CS_OLD_SKILL_DIR"
                                 % (OLD_COMMIT, p.stderr.decode()))
        os.makedirs(d)
        with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
            if hasattr(tarfile, "data_filter"):
                tf.extractall(d, filter="data")
            else:
                tf.extractall(d)
    d = os.path.realpath(d)
    v = read_text(os.path.join(d, "VERSION")).strip()
    if vtuple(v) != OLD_VERSION:
        raise AssertionError("skill em %s tem VERSION %s (esperado 0.15.0)" % (d, v))
    _TMP["old"] = d
    return d


ACCEPT_TEST = ("import os\nimport unittest\n\n\nclass A(unittest.TestCase):\n    def test_ac(self):\n"
               "        p = 'src/billing/discount.py'\n"
               "        self.assertTrue(os.path.isfile(p) and 'OK' in open(p).read())\n")


def make_target(skill, name):
    """alvo da fixture do emit, gerado pela `skill` (init + harness install + emit) e em modo árvore."""
    dest = os.path.join(_base_tmp(), name)
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); sys.path.insert(0, %r);"
            "import fixture; print(fixture.make_repo())"
            % (os.path.join(skill, "scripts"), os.path.join(skill, "scripts", "emit", "tests")))
    rc, out, err = _run([sys.executable, "-c", code], _base_tmp())
    if rc != 0:
        raise AssertionError("fixture do emit: %s%s" % (out, err))
    shutil.rmtree(dest, ignore_errors=True)
    shutil.move(out.strip().splitlines()[-1], dest)
    write(dest, "tests/__init__.py", "")
    write(dest, "tests/test_ok.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n"
                                    "        self.assertTrue(True)\n")
    write(dest, "tests/test_red.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_red(self):\n"
                                     "        self.assertTrue(False, 'bug da Ana')\n")
    write(dest, "accept/__init__.py", "")
    write(dest, "accept/test_ac_1.py", ACCEPT_TEST)
    for f in ("coupons.py", "pix.py", "frete.py", "taxa.py", "nota.py", "q.py", "bug.py", "solta.py"):
        write(dest, "src/billing/" + f, "X = 1\n")
    write(dest, "src/web/rotas.py", "X = 1\n")
    git(dest, "init", "-q")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "init")
    if skill == SKILL:
        _OLD_ROOTS.discard(dest)
    else:
        _OLD_ROOTS.add(dest)
    cs_ok(skill, dest, "init", "--platforms", "claude-code")
    cs_ok(skill, dest, "harness", "install", "--include-emitted")
    cs_ok(skill, dest, "emit", "--include-emitted")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "gerado pela skill")
    st_ok(dest, "init")
    if not os.path.isfile(os.path.join(dest, _events(dest))):
        raise AssertionError("fixture: o alvo não ficou em modo árvore (%s ausente)" % _events(dest))
    return dest


def clone(src, name):
    dst = os.path.join(_base_tmp(), name)
    for attempt in range(3):
        shutil.rmtree(dst, ignore_errors=True)
        try:
            shutil.copytree(src, dst, symlinks=True)
            if src in _OLD_ROOTS:
                _OLD_ROOTS.add(dst)
            else:
                _OLD_ROOTS.discard(dst)
            return dst
        except shutil.Error:
            if attempt == 2:
                raise
    return dst


_N = [0]


def _uniq(tag):
    _N[0] += 1
    return "%s-%d" % (tag, _N[0])


def empty_base():
    """alvo vazio (árvore iniciada) gerado pela skill SOB TESTE. Construído 1 vez; cada cenário usa um clone."""
    if "empty" not in _TMP:
        _TMP["empty"] = make_target(SKILL, "base-vazia")
    return _TMP["empty"]


def fresh(tag):
    return clone(empty_base(), "t-" + _uniq(tag))


# ---------------------------------------------------------------- construção de itens pela CLI (flags en)
def new_epic(root):
    return new_id(root, "epic", "--title", "Pagamentos da Ana", "--objective", "pix", "--metric", "conversao")


def new_sprint(root, *extra):
    return new_id(root, "sprint", "--goal", "meta da Ana", *extra)


def new_feature(root, *extra, **kw):
    return new_id(root, "feature", "--title", kw.get("title", "Desconto da Ana"), "--accept-cmd",
                  kw.get("accept", ACEITE_AC), *extra)


def new_story(root, fea, agents=(AG, AG2), title="Cupom da Ana", *extra):
    args = ["story", "--type", "US", "--title", title, "--feature", fea]
    for a in agents:
        args += ["--agents", a]
    args += ["--verify-cmd", VERIFY] + HIST + ["--criterion", C1] + list(extra)
    return new_id(root, *args)


def new_task(root, path, *where):
    return new_id(root, "task", "--type", "US", "--agent", AG, "--title", "Tarefa da Ana", "--allowed-path", path,
                  "--verify-cmd", VERIFY, *(HIST + ["--criterion", C1] + list(where)))


def narrow(root, task, path):
    """estreita o allowed_paths da task ainda não iniciada (a story composta nasce com o território inteiro)."""
    st_ok(root, "amend", task, "--field", "allowed_paths", "--after", json.dumps([path]), "--reason", WHY)


def story_tasks(root, sid):
    return sorted(i for i, (z, p, d) in all_items(root).items() if d.get("kind") == "task" and i.startswith(sid + "/"))


def composite_in_state(root, with_epic=False):
    """[EPC ›] SPR (iniciada) › FEA (iniciada) › US composta (2 agentes, 0 task iniciada) — tudo em state/."""
    ids = {}
    if with_epic:
        ids["epc"] = new_epic(root)
        st_ok(root, "start", ids["epc"])
        ids["spr"] = new_sprint(root, "--epic", ids["epc"])
    else:
        ids["spr"] = new_sprint(root)
    st_ok(root, "start", ids["spr"])
    ids["fea"] = new_feature(root, "--sprint", ids["spr"])
    ids["us"] = new_story(root, ids["fea"])
    st_ok(root, "start", ids["fea"])
    ids["tasks"] = story_tasks(root, ids["us"])
    return ids


def planned_story(root):
    """SPR (iniciada); FEA no backlog (sem sprint); US composta na FEA; `plan US --sprint SPR` (CA-03, F3)."""
    ids = {"spr": new_sprint(root)}
    st_ok(root, "start", ids["spr"])
    ids["fea"] = new_feature(root, "--backlog", accept=ACEITE_RED)
    ids["us"] = new_story(root, ids["fea"])
    ids["tasks"] = story_tasks(root, ids["us"])
    st_ok(root, "plan", ids["us"], "--sprint", ids["spr"])
    return ids


CLOSE_RX = re.compile(r"cs-estado fechar (\S+?)`?\s+--resumo")
CLOSE_CMD_RX = re.compile(r"`(cs-estado fechar [^`]+)`")


def close_suggestions(out):
    """{id: comando sugerido} das linhas `cs-estado fechar <id> --resumo …` do `next`."""
    got = {}
    for ln in out.splitlines():
        m = CLOSE_RX.search(ln)
        if not m:
            continue
        iid = m.group(1).strip("`")
        c = CLOSE_CMD_RX.search(ln)
        got[iid] = c.group(1) if c else ln[ln.index("cs-estado fechar"):].strip()
    return got


def run_suggested_close(root, iid, cmd):
    """roda o close como o `next` sugere; placeholder no resumo (<…>, …, ...) vira um resumo real."""
    try:
        argv = shlex.split(cmd)
    except ValueError:
        argv = []
    if len(argv) < 3 or argv[:2] != ["cs-estado", "fechar"] or argv[2] != iid or "--resumo" not in argv:
        argv = ["cs-estado", "fechar", iid, "--resumo", SUMMARY]
    i = argv.index("--resumo")
    if i + 1 >= len(argv) or re.search(r"[<>]|…|\.\.\.", argv[i + 1]):
        argv = argv[:i + 1] + [SUMMARY] + argv[i + 2:]
    return st(root, *argv[1:])


# ================================================================================================ CA-01
class TestCA01(unittest.TestCase):
    """Status da story composta pelo rollup das tasks (decisão 4: só a story; feature/sprint/épico seguem ACTIVE)."""

    def _scenario(self, tag):
        root = fresh(tag)
        ids = composite_in_state(root, with_epic=True)
        return root, ids

    def test_ca01_story_sem_task_iniciada_e_TODO_a_fazer(self):
        root, ids = self._scenario("ca01-todo")
        z, p, d = item(root, ids["us"])
        self.assertEqual(z, "state", "pré-condição: a story está em state/")
        self.assertEqual(d.get("status"), "TODO",
                         "story composta em state/ com 0 de %d tasks iniciadas: o arquivo deveria gravar TODO"
                         % len(ids["tasks"]))
        self.assertEqual(tree_status(root, ids["us"]), "a fazer", "exibição da story sem task iniciada")
        code, out, err = st(root, "validate", "--strict")
        self.assertEqual(code, 0, "validate --strict com a story TODO: %s%s" % (out[-1500:], err[-1500:]))

    def test_ca01_controle_story_com_task_iniciada_e_ACTIVE_sem_evento_da_story(self):
        # controle: task iniciada (M2) ⇒ story ACTIVE "ativo"; o start só grava evento da task; validate --strict.
        root, ids = self._scenario("ca01-start")
        t1 = ids["tasks"][0]
        narrow(root, t1, "src/billing/coupons.py")
        n0 = len(events(root))
        st_ok(root, "start", t1)
        novos = events(root)[n0:]
        self.assertTrue(novos, "o start da task grava evento")
        self.assertEqual([e for e in novos if e.get("entity") == ids["us"]], [],
                         "o rollup regrava o arquivo da story SEM evento próprio")
        self.assertEqual(item(root, ids["us"])[2].get("status"), "ACTIVE")
        self.assertEqual(tree_status(root, ids["us"]), "ativo")
        self.assertEqual(st(root, "validate", "--strict")[0], 0)

    def test_ca01_controle_story_com_task_fechada_e_ACTIVE(self):
        # controle (edge case): uma task descartada (fechada), a outra não iniciada ⇒ story ACTIVE.
        root, ids = self._scenario("ca01-drop")
        st_ok(root, "drop", ids["tasks"][0], "--reason", WHY)
        self.assertEqual(item(root, ids["tasks"][1])[2].get("status"), "TODO")
        self.assertEqual(item(root, ids["us"])[2].get("status"), "ACTIVE")
        self.assertEqual(st(root, "validate", "--strict")[0], 0)

    def test_ca01_controle_backlog_e_archive(self):
        # controle: story no backlog = BACKLOG; story fechada = DONE em archive/.
        root = fresh("ca01-zonas")
        fea = new_feature(root, "--backlog")
        us = new_story(root, fea)
        self.assertEqual(item(root, us)[2].get("status"), "BACKLOG")
        for t in story_tasks(root, us):
            st_ok(root, "drop", t, "--reason", WHY)
        st_ok(root, "close", us, "--summary", SUMMARY)
        z, p, d = item(root, us)
        self.assertEqual((z, d.get("status")), ("archive", "DONE"))
        self.assertEqual(st(root, "validate", "--strict")[0], 0)

    def test_ca01_controle_feature_sprint_epico_seguem_ACTIVE(self):
        # controle (decisão 4, oráculo iter25): feature, sprint e épico em state/ seguem ACTIVE sem task iniciada.
        root, ids = self._scenario("ca01-niveis")
        got = {k: item(root, ids[k])[2].get("status") for k in ("epc", "spr", "fea")}
        self.assertEqual(got, {"epc": "ACTIVE", "spr": "ACTIVE", "fea": "ACTIVE"})
        vocab = set(d.get("status") for _, (z, p, d) in all_items(root).items())
        fora = sorted(str(v) for v in vocab - {"TODO", "BACKLOG", "ACTIVE", "DONE", "DROPPED"}
                      if not (isinstance(v, str) and "/" in v))
        self.assertEqual(fora, [], "vocabulário gravado fora dos 5 códigos (+ <M2>/<despacho>): %s" % fora)


# ================================================================================================ CA-02
class TestCA02(unittest.TestCase):
    """`next` sugere fechar o que está pronto (story, feature, sprint, épico) e o close sugerido não recusa."""

    def _ladder(self, tag):
        root = fresh(tag)
        ids = composite_in_state(root, with_epic=True)
        return root, ids

    def _story_ready(self, root, ids):
        for t in ids["tasks"]:
            st_ok(root, "drop", t, "--reason", WHY)

    def _next(self, root):
        return close_suggestions(st_ok(root, "next"))

    def _follow(self, root, sug, iid):
        code, out, err = run_suggested_close(root, iid, sug[iid])
        self.assertEqual(code, 0, "o close sugerido de %s (%s) recusou: %s%s" % (iid, sug[iid], out[-1500:], err[-1500:]))
        self.assertEqual(zone(root, iid), "archive")

    def test_ca02_story_pronta_sugere_close(self):
        root, ids = self._ladder("ca02-story")
        self._story_ready(root, ids)
        sug = self._next(root)
        self.assertIn(ids["us"], sug, "story %s sem task aberta: o `next` deveria sugerir `cs-estado fechar %s "
                      "--resumo …` (sugestões: %s)" % (ids["us"], ids["us"], sug))
        self._follow(root, sug, ids["us"])

    def test_ca02_controle_feature_pronta_ja_sugere_close(self):
        # controle (anti-vácuo da sonda): a feature sem filho aberto já tem a linha de close hoje e ela roda.
        self.assertEqual(close_suggestions(""), {}, "calibração: saída vazia não tem sugestão")
        self.assertEqual(close_suggestions('1. `cs-estado fechar US-009 --resumo "entregue"` — fechar a story'),
                         {"US-009": 'cs-estado fechar US-009 --resumo "entregue"'}, "calibração: linha boa conhecida")
        root, ids = self._ladder("ca02-feature")
        self._story_ready(root, ids)
        st_ok(root, "close", ids["us"], "--summary", SUMMARY)
        write(root, "src/billing/discount.py", "OK = 1\n")
        sug = self._next(root)
        self.assertIn(ids["fea"], sug, "sugestões: %s" % sug)
        self._follow(root, sug, ids["fea"])

    def test_ca02_sprint_pronta_sugere_close(self):
        root, ids = self._ladder("ca02-sprint")
        self._story_ready(root, ids)
        st_ok(root, "close", ids["us"], "--summary", SUMMARY)
        write(root, "src/billing/discount.py", "OK = 1\n")
        st_ok(root, "close", ids["fea"], "--summary", SUMMARY)
        sug = self._next(root)
        self.assertIn(ids["spr"], sug, "sprint %s sem filho aberto: o `next` deveria sugerir o close (sugestões: %s)"
                      % (ids["spr"], sug))
        self._follow(root, sug, ids["spr"])

    def test_ca02_epico_pronto_sugere_close(self):
        root, ids = self._ladder("ca02-epico")
        self._story_ready(root, ids)
        st_ok(root, "close", ids["us"], "--summary", SUMMARY)
        write(root, "src/billing/discount.py", "OK = 1\n")
        st_ok(root, "close", ids["fea"], "--summary", SUMMARY)
        st_ok(root, "close", ids["spr"], "--summary", SUMMARY)
        sug = self._next(root)
        self.assertIn(ids["epc"], sug, "épico %s sem sprint aberta: o `next` deveria sugerir o close (sugestões: %s)"
                      % (ids["epc"], sug))
        self._follow(root, sug, ids["epc"])

    def test_ca02_controle_nada_sugerido_com_filho_aberto(self):
        # controle: story com task aberta, feature/sprint/épico com filho aberto — nenhum close de nível sugerido;
        # e a sprint com story planejada aberta não fica pronta (edge case).
        root, ids = self._ladder("ca02-aberto")
        sug = self._next(root)
        self.assertEqual(sorted(set(sug) & {ids["us"], ids["fea"], ids["spr"], ids["epc"]}), [],
                         "close sugerido com filho aberto: %s" % sug)
        root2 = fresh("ca02-planejada")
        p = planned_story(root2)
        self.assertNotIn(p["spr"], self._next(root2))


# ================================================================================================ CA-03
MOVE_RX = r"cs-estado mover %s --to %s"
START_RX = r"cs-estado iniciar %s(?![\w/-])"


class TestCA03(unittest.TestCase):
    """Sem beco sem saída no plan de story: a dica nomeia `move FEA --to SPR` + `start FEA` (decisão 6)."""

    def _scenario(self, tag):
        root = fresh(tag)
        return root, planned_story(root)

    def test_ca03_next_nomeia_move_e_start_da_feature(self):
        root, ids = self._scenario("ca03-next")
        out = st_ok(root, "next")
        self.assertRegex(out, MOVE_RX % (ids["fea"], ids["spr"]), "o `next` deveria nomear o passo real (move)")
        self.assertRegex(out, START_RX % ids["fea"], "o `next` deveria nomear o passo real (start da feature)")

    def test_ca03_next_nao_manda_iniciar_task_recusada(self):
        root, ids = self._scenario("ca03-beco")
        out = st_ok(root, "next")
        P = []
        for ln in out.splitlines():
            if ids["us"] in ln and re.search(r"inicie cada task|cs-estado iniciar %s/" % re.escape(ids["us"]), ln):
                P.append("manda iniciar task da story planejada com a feature no backlog: " + ln.strip())
        for tid in re.findall(r"cs-estado iniciar (\S+?)`?(?:\s|$)", out):
            tid = tid.strip("`")
            if not tid.startswith(ids["us"] + "/"):
                continue        # `start FEA` antes do `move` recusa por desenho: é o 2º passo do caminho
            code, o, e = st(root, "start", tid, "--dry-run")
            if code != 0 and re.search(r"backlog|planeje", o + e):
                P.append("`cs-estado iniciar %s` sugerido recusa por zona: %s" % (tid, (o + e).strip()[:200]))
        self.assertEqual(P, [], "\n".join(P))

    def test_ca03_recusa_do_start_da_task_cita_o_passo(self):
        root, ids = self._scenario("ca03-recusa")
        snap = snapshot(root)
        code, out, err = st(root, "start", ids["tasks"][0])
        self.assertEqual(code, 1, "pré-condição: o start da task recusa com a feature no backlog")
        self.assertEqual(snap_diff(snap, snapshot(root)), [], "a recusa não grava nada")
        msg = out + err
        self.assertRegex(msg, MOVE_RX % (ids["fea"], ids["spr"]), "a recusa deveria citar o move da feature")
        self.assertRegex(msg, START_RX % ids["fea"], "a recusa deveria citar o start da feature")

    def test_ca03_seguir_a_dica_inicia_a_task(self):
        root, ids = self._scenario("ca03-seguir")
        t1 = ids["tasks"][0]
        narrow(root, t1, "src/billing/coupons.py")
        out = st_ok(root, "next")
        mv = re.search(MOVE_RX % (ids["fea"], ids["spr"]), out)
        sa = re.search(START_RX % ids["fea"], out)
        self.assertTrue(mv and sa, "o `next` deveria trazer o move e o start da feature para seguir:\n" + out)
        st_ok(root, "move", ids["fea"], "--to", ids["spr"])
        st_ok(root, "start", ids["fea"])
        code, o, e = st(root, "start", t1)
        if code != 0:
            self.assertRegex(o + e, r"DoR", "seguindo a dica a task só pode recusar por DoR:\n" + o + e)
            self.assertNotRegex(o + e, r"backlog|planeje", "recusa por zona depois de seguir a dica:\n" + o + e)

    def test_ca03_controle_caminho_real_funciona_hoje(self):
        # controle: o caminho que o CA nomeia já funciona no motor (move + start da feature → a task inicia).
        bom = "a feature está no backlog: `cs-estado mover FEA-001 --to SPR-001` e `cs-estado iniciar FEA-001`"
        self.assertRegex(bom, MOVE_RX % ("FEA-001", "SPR-001"), "calibração: texto bom conhecido")
        self.assertRegex(bom, START_RX % "FEA-001", "calibração: texto bom conhecido")
        self.assertNotRegex("", MOVE_RX % ("FEA-001", "SPR-001"), "calibração: saída vazia")
        self.assertNotRegex("cs-estado iniciar FEA-001/01", START_RX % "FEA-001", "calibração: start de task ≠ da feature")
        root, ids = self._scenario("ca03-caminho")
        t1 = ids["tasks"][0]
        narrow(root, t1, "src/billing/coupons.py")
        st_ok(root, "move", ids["fea"], "--to", ids["spr"])
        st_ok(root, "start", ids["fea"])
        st_ok(root, "start", t1)
        self.assertEqual(zone(root, t1), "state")


# ================================================================================================ CA-04
# transição do board plano → regex do comando da árvore que a recusa tem de citar (ver ESPEC: "equivalente")
ANY_TREE = r"cs-estado (?:criar|iniciar|fechar|pausar|descartar|reabrir|mover|planejar|conferir|mostrar|feature descartar)\b"
LEVEL_TRANSITIONS = [
    ("epic", "activate", "epc", r"cs-estado iniciar\b"),
    ("epic", "done", "epc", r"cs-estado fechar\b"),
    ("epic", "drop", "epc", ANY_TREE),
    ("feature", "ready", "fea", ANY_TREE),
    ("feature", "start", "fea", r"cs-estado iniciar\b"),
    ("feature", "done", "fea", r"cs-estado fechar\b"),
    ("story", "ready", "us", ANY_TREE),
    ("story", "start", "us", r"cs-estado iniciar\b"),
    ("story", "review", "us", ANY_TREE),
    ("story", "done", "us", r"cs-estado fechar\b"),
    ("story", "reject", "us", ANY_TREE),
    ("story", "requeue", "us", ANY_TREE),
    ("sprint", "start", "spr", r"cs-estado iniciar\b"),
    ("sprint", "review", "spr", ANY_TREE),
    ("sprint", "close", "spr", r"cs-estado fechar\b"),
]
NEEDS_REASON = ("drop", "reject", "requeue")

FLAT_ACC = ["--accept-cmd", "python3 -m unittest accept.test_accept", "--accept-file", "accept/test_accept.py"]
FLAT_SEQ = [
    ["add", "epic", "--title", "Billing da Ana", "--objective", "cobrar certo", "--metric", "receita"],
    ["epic", "activate", "--id", "EPIC-1"],
    ["add", "feature", "--epic", "EPIC-1", "--title", "Desconto", "--spec", "spec/feat.md"] + FLAT_ACC,
    ["feature", "ready", "--id", "FEAT-1"],
    ["feature", "start", "--id", "FEAT-1"],
    ["add", "story", "--type", "us", "--feature", "FEAT-1", "--title", "quero desconto", "--as-a", "cliente",
     "--i-want", "desconto", "--so-that", "pagar menos", "--criterion",
     "AC-1|Dado pedido Quando aplico Então desconta|tests.test_billing"],
    ["story", "ready", "--id", "US-1"],
    ["sprint", "plan", "--goal", "meta da Ana", "--budget", "tasks=4,attempts=2,minutes=60", "--add", "US-1"],
    ["sprint", "start"],
    ["story", "start", "--id", "US-1"],
    ["story", "review", "--id", "US-1"],
    ["story", "reject", "--id", "US-1", "--reason", WHY],
    ["story", "requeue", "--id", "US-1", "--reason", WHY],
    ["story", "done", "--id", "US-1"],
    ["sprint", "review"],
    ["sprint", "close"],
    ["feature", "done", "--id", "FEAT-1"],
    ["epic", "done", "--id", "EPIC-1"],
    ["feature", "drop", "--id", "FEAT-1", "--reason", WHY],
    ["epic", "drop", "--id", "EPIC-1", "--reason", WHY],
]
# no board plano da 0.15.0 estas transições saem 0 na FLAT_SEQ (medido; as outras 4 recusam por guarda)
FLAT_OK_TODAY = {("epic", "activate"), ("feature", "ready"), ("feature", "start"), ("story", "ready"),
                 ("story", "start"), ("story", "reject"), ("story", "requeue"), ("sprint", "start"),
                 ("sprint", "review"), ("sprint", "close"), ("feature", "drop"), ("epic", "drop")}


def flat_base():
    """board PLANO (alvo antigo) pela fixture dos testes do harness da skill 0.15.0 (make_repo(with_state=True))."""
    if "flat" not in _TMP:
        old = old_skill()
        code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); import fixture;"
                "print(fixture.make_repo(with_state=True))" % os.path.join(old, "scripts", "harness", "tests"))
        rc, out, err = _run([sys.executable, "-c", code], _base_tmp())
        if rc != 0:
            raise AssertionError("fixture do harness (board plano): %s%s" % (out, err))
        dest = os.path.join(_base_tmp(), "base-plana")
        shutil.move(out.strip().splitlines()[-1], dest)
        if os.path.isfile(os.path.join(dest, SD, "events.jsonl")):
            raise AssertionError("fixture: o board plano não pode estar em modo árvore")
        _TMP["flat"] = dest
    return _TMP["flat"]


def run_flat(skill, root):
    state = os.path.join(skill, "scripts", "harness", "engine", "state.py")
    got = []
    for argv in FLAT_SEQ:
        code, out, err = _run([sys.executable, state, "--root", root] + argv, root)
        got.append((tuple(argv[:2]), code, norm(out + err, root, skill)))
    return got


class TestCA04(unittest.TestCase):
    """Comando de nível do board plano num alvo em árvore aponta o da árvore; no board plano, nada muda."""

    def _tree(self, tag):
        root = fresh(tag)
        ids = composite_in_state(root, with_epic=True)
        return root, ids

    def _check_level(self, level):
        root, ids = self._tree("ca04-" + level)
        P = []
        for lvl, tr, key, want in LEVEL_TRANSITIONS:
            if lvl != level:
                continue
            argv = [lvl, tr, "--id", ids[key]] + (["--reason", WHY] if tr in NEEDS_REASON else [])
            snap = snapshot(root)
            code, out, err = st(root, *argv)
            msg = (out + err).strip()
            if code != 1:
                P.append("%s: RC %d (esperado 1): %s" % (" ".join(argv[:2]), code, msg[:200]))
            if re.search(r"inexistente", msg):
                P.append("%s: diz \"inexistente\" para %s, que existe: %s" % (" ".join(argv[:2]), ids[key], msg[:200]))
            if not re.search(want, msg):
                P.append("%s: não cita o comando da árvore equivalente (/%s/): %s" % (" ".join(argv[:2]), want, msg[:200]))
            d = snap_diff(snap, snapshot(root))
            if d:
                P.append("%s: gravou %s" % (" ".join(argv[:2]), d[:5]))
        self.assertEqual(P, [], "\n".join(P))

    def test_ca04_epic_activate_done_drop_apontam_a_arvore(self):
        self._check_level("epic")

    def test_ca04_feature_ready_start_done_apontam_a_arvore(self):
        self._check_level("feature")

    def test_ca04_story_6_transicoes_apontam_a_arvore(self):
        self._check_level("story")

    def test_ca04_sprint_start_review_close_apontam_a_arvore(self):
        self._check_level("sprint")

    def test_ca04_controle_sprint_plan_ja_desvia(self):
        # controle (anti-vácuo): `sprint plan` em árvore já recusa citando `new sprint` e `plan` (state.py:516-519).
        root, ids = self._tree("ca04-plan")
        snap = snapshot(root)
        code, out, err = st(root, "sprint", "plan", "--id", ids["spr"])
        self.assertEqual(code, 1)
        self.assertRegex(out + err, r"cs-estado criar sprint")
        self.assertRegex(out + err, r"cs-estado planejar\b")
        self.assertNotRegex(out + err, r"inexistente")
        self.assertEqual(snap_diff(snap, snapshot(root)), [])

    def test_ca04_controle_feature_drop_segue_comando_da_arvore(self):
        # controle: `feature drop` já é comando da árvore (D-0-12; oráculo iter10) — segue descartando a feature.
        root = fresh("ca04-fdrop")
        fea = new_feature(root, "--backlog")
        code, out, err = st(root, "feature", "drop", "--id", fea, "--reason", WHY)
        self.assertEqual(code, 0, out + err)
        z, p, d = item(root, fea)
        self.assertEqual((z, d.get("status")), ("archive", "DROPPED"))

    def test_ca04_controle_board_plano_segue_como_hoje(self):
        # controle: num board plano as transições de nível (FLAT_SEQ) dão o MESMO RC e a mesma saída na skill sob
        # teste e na 0.15.0; e a 0.15.0 transiciona de fato (anti-vácuo).
        base = flat_base()
        a = clone(base, "plana-" + _uniq("old"))
        b = clone(base, "plana-" + _uniq("new"))
        _flat_to_zones(b)   # mudança oficial 03: a skill sob teste lê o board plano nas zonas
        old = run_flat(old_skill(), a)
        new = run_flat(SKILL, b)
        ok_old = set(k for k, code, _ in old if code == 0)
        self.assertTrue(FLAT_OK_TODAY <= ok_old, "a 0.15.0 deveria transicionar no board plano: faltam %s"
                        % sorted(FLAT_OK_TODAY - ok_old))
        diffs = ["%s: 0.15.0 RC %d %r ≠ sob teste RC %d %r" % (" ".join(o[0]), o[1], o[2][:160], n[1], n[2][:160])
                 for o, n in zip(old, new) if (o[1], o[2]) != (n[1], n[2])]
        self.assertEqual(diffs, [], "\n".join(diffs))
        self.assertFalse([1 for _, _, t in new if re.search(r"árvore|arvore", t)],
                         "no board plano nenhuma saída cita a árvore")


# ================================================================================================ CA-05
# Pares (comando, nível) que o tree.py EXECUTA (o resto recusa por desenho). Cada um com o comando padrão e o preparo.
EXECUTED = [("start", "epic"), ("start", "sprint"), ("start", "feature"), ("start", "task"),
            ("close", "task"), ("close", "story"), ("close", "feature"), ("close", "sprint"), ("close", "epic"),
            ("park", "feature"),
            ("drop", "task"), ("drop", "sprint"), ("drop", "feature"),
            ("reopen", "task"), ("reopen", "story"), ("reopen", "feature"), ("reopen", "sprint"), ("reopen", "epic"),
            ("move", "sprint"), ("move", "feature"), ("move", "story"), ("move", "task"),
            ("plan", "task"), ("plan", "story")]
REFUSED = [("start", "story"), ("move", "epic"), ("park", "epic"), ("park", "sprint"), ("park", "story"),
           ("park", "task"), ("drop", "epic"), ("drop", "story"), ("plan", "epic"), ("plan", "sprint"),
           ("plan", "feature")]
# medido no HEAD (0.15.0) pela sonda abaixo: zonas de origem em que o par sai 0 e a zona de destino de cada uma
EXPECTED_FROM = {
    ("start", "epic"): ["backlog"], ("start", "sprint"): ["backlog"], ("start", "feature"): ["backlog"],
    ("start", "task"): ["state"],
    ("close", "task"): ["state"], ("close", "story"): ["backlog", "state"], ("close", "feature"): ["backlog", "state"],
    ("close", "sprint"): ["backlog", "state"], ("close", "epic"): ["backlog", "state"],
    ("park", "feature"): ["state"],
    ("drop", "task"): ["backlog", "state"], ("drop", "sprint"): ["backlog"], ("drop", "feature"): ["backlog", "state"],
    ("reopen", "task"): ["archive"], ("reopen", "story"): ["archive"], ("reopen", "feature"): ["archive"],
    ("reopen", "sprint"): ["archive"], ("reopen", "epic"): ["archive"],
    ("move", "sprint"): ["backlog", "state"], ("move", "feature"): ["backlog", "state"],
    ("move", "story"): ["backlog", "state"], ("move", "task"): ["backlog", "state"],
    ("plan", "task"): ["backlog", "state", "archive"], ("plan", "story"): ["backlog", "state"],
}
# PRÉ-EXISTENTE (fora do escopo, ESPEC "Achados"): `plan` de task FECHADA sai 0 e devolve a task a state/ na sprint.
# A célula não é travada no controle da matriz (a correção desse defeito não pode quebrar este oráculo); a
# declaração continua conferida contra o que o motor faz (test_ca05_from_declarado_bate_com_a_sonda).
FREE_CELLS = {("plan", "task", "archive")}
TOKENS = ("=", "origin", "parent")
GUARD_RX = re.compile(r"^[a-z][a-z0-9_]*$")


def _build(level, z):
    """item do `level` na zona `z`, só pela CLI (cacheado; cada cenário usa um clone)."""
    key = "m-%s-%s" % (level, z)
    if key in _TMP:
        return _TMP[key]
    root = clone(empty_base(), key)
    ids = {}
    if level == "epic":
        x = new_epic(root)
        if z != "backlog":
            st_ok(root, "start", x)
        if z == "archive":
            st_ok(root, "close", x, "--summary", SUMMARY)
    elif level == "sprint":
        if z == "archive":      # reopen exige o pai aberto: sprint fechada DENTRO de um épico em execução
            ids["epc"] = new_epic(root)
            st_ok(root, "start", ids["epc"])
            x = new_sprint(root, "--epic", ids["epc"])
        else:
            x = new_sprint(root)
        if z != "backlog":
            st_ok(root, "start", x)
        if z == "archive":
            st_ok(root, "close", x, "--summary", SUMMARY)
    elif level == "feature":    # feature com sprint em execução (o start exige); no backlog até o start
        ids["spr"] = new_sprint(root)
        st_ok(root, "start", ids["spr"])
        x = new_feature(root, "--sprint", ids["spr"])
        if z != "backlog":
            st_ok(root, "start", x)
        if z == "archive":      # descartada de state/ (o pai, a sprint, segue aberto: o reopen tem para onde voltar)
            st_ok(root, "feature", "drop", "--id", x, "--reason", WHY)
    elif level == "story":
        if z == "backlog":
            ids["fea"] = new_feature(root, "--backlog")
        else:
            ids["spr"] = new_sprint(root)
            st_ok(root, "start", ids["spr"])
            ids["fea"] = new_feature(root, "--sprint", ids["spr"])
            st_ok(root, "start", ids["fea"])
        x = new_story(root, ids["fea"])
        if z == "archive":
            for t in story_tasks(root, x):
                st_ok(root, "drop", t, "--reason", WHY)
            st_ok(root, "close", x, "--summary", SUMMARY)
    elif level == "task":
        if z == "state":
            ids["spr"] = new_sprint(root)
            st_ok(root, "start", ids["spr"])
            x = new_task(root, "src/billing/coupons.py", "--sprint", ids["spr"])
        else:
            x = new_task(root, "src/billing/coupons.py", "--backlog")
            if z == "archive":
                st_ok(root, "drop", x, "--reason", WHY)
    else:
        raise AssertionError(level)
    if zone(root, x) != z:
        raise AssertionError("fixture: %s %s deveria estar em %s (está em %s)" % (level, x, z, zone(root, x)))
    ids["x"] = x
    _TMP[key] = (root, ids)
    return _TMP[key]


def _prep_and_argv(cmd, level, root, ids, z):
    """preparo tolerante (RC ignorado) + argv do comando padrão + id do destino (move/plan)."""
    x = ids["x"]
    dest = None
    if cmd == "close":
        if level == "task":
            st(root, "start", x)
            st(root, "escalate", x, "--reason", WHY)
            st(root, "drop", x, "--reason", WHY)
        elif level == "story":
            for t in story_tasks(root, x):
                if zone(root, t) != "archive":
                    st(root, "drop", t, "--reason", WHY)
        elif level == "feature":
            write(root, "src/billing/discount.py", "OK = 1\n")
        return ["close", x, "--summary", SUMMARY], dest
    if cmd == "start":
        return ["start", x], dest
    if cmd == "park":
        return ["park", x, "--reason", WHY], dest
    if cmd == "drop":
        if level == "feature":
            return ["feature", "drop", "--id", x, "--reason", WHY], dest
        return ["drop", x, "--reason", WHY], dest
    if cmd == "reopen":
        return ["reopen", x, "--reason", WHY], dest
    if cmd == "move":
        if level == "epic":
            dest = new_sprint(root)
        elif level == "sprint":
            dest = new_epic(root)
            if z == "state":
                st(root, "start", dest)
        elif level == "feature":
            dest = new_sprint(root)
            st(root, "start", dest)
        else:
            dest = new_feature(root, "--backlog", title="Outra da Ana")
        return ["move", x, "--to", dest], dest
    if cmd == "plan":
        dest = new_sprint(root)
        st(root, "start", dest)
        return ["plan", x, "--sprint", dest], dest
    raise AssertionError(cmd)


def probe(cmd, level, z):
    """roda o par (cmd, level) num item na zona z → {rc, out, after, origin, dest_zone, wrote}."""
    key = "p-%s-%s-%s" % (cmd, level, z)
    if key in _TMP:
        return _TMP[key]
    src, ids0 = _build(level, z)
    root = clone(src, "s-" + _uniq(key))
    ids = dict(ids0)
    origin = None
    if z == "archive":
        origin = (item(root, ids["x"])[2].get("closed") or {}).get("origin")
    argv, dest = _prep_and_argv(cmd, level, root, ids, z)
    snap = snapshot(root)
    code, out, err = st(root, *argv)
    r = {"rc": code, "out": (out + err).strip(), "argv": argv, "origin": origin,
         "after": zone(root, ids["x"]) if code == 0 else z,
         "dest_zone": zone(root, dest) if dest else None, "wrote": snap_diff(snap, snapshot(root))}
    _TMP[key] = r
    return r


def matrix():
    if "matrix" not in _TMP:
        _TMP["matrix"] = {(c, l, z): probe(c, l, z) for c, l in EXECUTED for z in ZONES}
    return _TMP["matrix"]


def tree_table():
    m = load_any(os.path.join(SKILL, "scripts", "harness", "machines.json5"))
    t = m.get("tree_transitions")
    if not isinstance(t, dict):
        raise AssertionError("machines.json5 sem a tabela `tree_transitions` (as transições da árvore não estão "
                             "declaradas; chaves de topo: %s)" % sorted(m))
    return t


def declared(t, cmd, level):
    return (t.get(cmd) or {}).get(level) if isinstance(t.get(cmd), dict) else None


def resolve_to(to, z, r):
    if to == "=":
        return z
    if to == "origin":
        return r["origin"]
    if to == "parent":
        return r["dest_zone"]
    return to


class TestCA05(unittest.TestCase):
    """Transições da árvore declaradas numa fonte só (`tree_transitions` na machines.json5), com sonda nos 2 sentidos."""

    def test_ca05_tabela_existe_com_formato(self):
        t = tree_table()
        P = []
        for cmd, lv in t.items():
            if cmd not in TREE_CMDS:
                P.append("comando desconhecido na tabela: %r" % cmd)
                continue
            if not isinstance(lv, dict):
                P.append("%s: esperado objeto por nível" % cmd)
                continue
            for level, d in lv.items():
                pair = "%s × %s" % (cmd, level)
                if level not in LEVELS:
                    P.append("%s: nível desconhecido" % pair)
                    continue
                if not isinstance(d, dict):
                    P.append("%s: esperado objeto" % pair)
                    continue
                if "refused" in d:
                    if not (isinstance(d["refused"], str) and d["refused"].strip()) or "from" in d or "to" in d:
                        P.append("%s: recusa declarada exige `refused: \"<motivo>\"` e nem from nem to" % pair)
                    continue
                fr, to, gs = d.get("from"), d.get("to"), d.get("guards")
                if not (isinstance(fr, list) and fr and set(fr) <= set(ZONES)):
                    P.append("%s: from %r (lista não vazia de %s)" % (pair, fr, "/".join(ZONES)))
                if to not in ZONES + TOKENS:
                    P.append("%s: to %r (zona ou %s)" % (pair, to, "/".join(TOKENS)))
                if not (isinstance(gs, list) and gs and all(isinstance(g, str) and GUARD_RX.match(g) for g in gs)):
                    P.append("%s: guards %r (lista não vazia de nomes [a-z0-9_])" % (pair, gs))
        self.assertEqual(P, [], "\n".join(P))

    def test_ca05_todo_par_executado_esta_declarado(self):
        t = tree_table()
        miss = ["%s × %s" % p for p in EXECUTED
                if not isinstance(declared(t, *p), dict) or "refused" in declared(t, *p) or "from" not in declared(t, *p)]
        self.assertEqual(miss, [], "pares executados pelo tree.py sem declaração (de %d): %s" % (len(EXECUTED), miss))

    def test_ca05_par_recusado_nao_e_declarado_executavel(self):
        t = tree_table()
        bad = ["%s × %s" % p for p in REFUSED if isinstance(declared(t, *p), dict) and "refused" not in declared(t, *p)]
        self.assertEqual(bad, [], "par que o motor recusa por desenho declarado como executável: %s" % bad)

    def test_ca05_from_declarado_bate_com_a_sonda(self):
        # cada zona de origem declarada sai 0 na sonda, e cada zona fora do `from` recusa sem gravar.
        t = tree_table()
        mx = matrix()
        P = []
        for cmd, level in EXECUTED:
            d = declared(t, cmd, level)
            if not isinstance(d, dict) or not isinstance(d.get("from"), list):
                P.append("%s × %s: sem from declarado" % (cmd, level))
                continue
            for z in ZONES:
                r = mx[(cmd, level, z)]
                if z in d["from"] and r["rc"] != 0:
                    P.append("%s × %s: from inclui %s, mas a sonda recusa: %s" % (cmd, level, z, r["out"][:160]))
                if z not in d["from"] and (r["rc"] == 0 or r["wrote"]):
                    P.append("%s × %s: from exclui %s, mas a sonda executa (RC %d, gravou %d arquivo(s))"
                             % (cmd, level, z, r["rc"], len(r["wrote"])))
        self.assertEqual(P, [], "\n".join(P))

    def test_ca05_to_declarado_bate_com_a_sonda(self):
        t = tree_table()
        mx = matrix()
        P = []
        for cmd, level in EXECUTED:
            d = declared(t, cmd, level)
            if not isinstance(d, dict) or "to" not in d:
                P.append("%s × %s: sem to declarado" % (cmd, level))
                continue
            for z in ZONES:
                r = mx[(cmd, level, z)]
                if r["rc"] != 0:
                    continue
                want = resolve_to(d["to"], z, r)
                if r["after"] != want:
                    P.append("%s × %s: de %s foi para %s, a declaração (to %r) diz %s"
                             % (cmd, level, z, r["after"], d["to"], want))
        self.assertEqual(P, [], "\n".join(P))

    def test_ca05_recusa_declarada_recusa_sem_gravar(self):
        t = tree_table()
        P = []
        for cmd, lv in t.items():
            for level, d in (lv.items() if isinstance(lv, dict) else []):
                if not (isinstance(d, dict) and "refused" in d):
                    continue
                if (cmd, level) not in REFUSED:
                    P.append("%s × %s declarado recusado, mas o motor executa" % (cmd, level))
                    continue
                for z in ("backlog", "state"):
                    r = refused_probe(cmd, level, z)
                    if r["rc"] != 1 or r["wrote"]:
                        P.append("%s × %s em %s: RC %d, gravou %s" % (cmd, level, z, r["rc"], r["wrote"][:3]))
        self.assertEqual(P, [], "\n".join(P))

    def test_ca05_controle_matriz_medida_no_head(self):
        # controle (anti-vácuo da sonda): a matriz par × zona medida é a do HEAD (EXPECTED_FROM, ESPEC) — a sonda
        # executa os 24 pares e distingue zona aceita de recusada; a declaração não muda comportamento.
        mx = matrix()
        got = {(c, l): [z for z in ZONES if mx[(c, l, z)]["rc"] == 0 and (c, l, z) not in FREE_CELLS]
               for c, l in EXECUTED}
        want = {(c, l): [z for z in EXPECTED_FROM[(c, l)] if (c, l, z) not in FREE_CELLS] for c, l in EXECUTED}
        diff = ["%s × %s: medido %s, esperado %s" % (c, l, got[(c, l)], want[(c, l)])
                for c, l in EXECUTED if got[(c, l)] != want[(c, l)]]
        self.assertEqual(diff, [], "\n".join(diff))
        wrote = ["%s × %s em %s" % k for k, r in mx.items() if r["rc"] != 0 and r["wrote"]]
        self.assertEqual(wrote, [], "recusa que gravou: %s" % wrote)

    def test_ca05_controle_recusados_recusam_hoje(self):
        # controle: os 11 pares recusados por desenho recusam (RC 1) sem gravar.
        P = []
        for cmd, level in REFUSED:
            r = refused_probe(cmd, level, "backlog")
            if r["rc"] != 1 or r["wrote"]:
                P.append("%s × %s: RC %d %s" % (cmd, level, r["rc"], r["out"][:120]))
        self.assertEqual(P, [], "\n".join(P))


def refused_probe(cmd, level, z):
    key = "r-%s-%s-%s" % (cmd, level, z)
    if key in _TMP:
        return _TMP[key]
    src, ids0 = _build(level, z)
    root = clone(src, "s-" + _uniq(key))
    argv, dest = _prep_and_argv(cmd, level, root, dict(ids0), z)
    snap = snapshot(root)
    code, out, err = st(root, *argv)
    _TMP[key] = {"rc": code, "out": (out + err).strip(), "wrote": snap_diff(snap, snapshot(root))}
    return _TMP[key]


# ================================================================================================ CA-06
DOR_LINE = re.compile(r"^\s*-\s*(US sem .+)$", re.M)


class TestCA06(unittest.TestCase):
    """`new story` com o DoR da história (B-83 c): mesma mensagem do task_dor, nada criado."""

    def _base(self, tag):
        root = fresh(tag)
        return root, new_feature(root, "--backlog")

    def _reference(self, root, fea, with_criterion, with_hist):
        """as linhas de DoR que o `new task` (task_dor) dá para os MESMOS campos faltando."""
        args = ["task", "--type", "US", "--agent", AG, "--title", "Ref da Ana", "--feature", fea, "--allowed-path",
                "src/billing/q.py", "--verify-cmd", VERIFY]
        args += (["--criterion", C1] if with_criterion else []) + (HIST if with_hist else [])
        snap = snapshot(root)
        code, out, err = st(root, "new", *args)
        ref = DOR_LINE.findall(out + err)
        if code != 1 or not ref or snap_diff(snap, snapshot(root)):
            raise AssertionError("referência do task_dor (new task) deveria recusar sem gravar: RC %d %s" % (code, out + err))
        return ref

    def _story(self, root, fea, agents, with_criterion, with_hist, dry):
        args = ["story", "--type", "US", "--title", "Story da Ana", "--feature", fea]
        for a in agents:
            args += ["--agents", a]
        args += ["--allowed-path", "src/billing/q.py", "--verify-cmd", VERIFY]
        args += (["--criterion", C1] if with_criterion else []) + (HIST if with_hist else [])
        args += ["--dry-run"] if dry else []
        return st(root, "new", *args)

    def _check(self, tag, agents, with_criterion, with_hist, dry=False):
        root, fea = self._base(tag)
        ref = self._reference(root, fea, with_criterion, with_hist)
        snap = snapshot(root)
        code, out, err = self._story(root, fea, agents, with_criterion, with_hist, dry)
        P = []
        if code != 1:
            P.append("RC %d (esperado 1)" % code)
        miss = [ln for ln in ref if ln not in out + err]
        if miss:
            P.append("sem a mensagem do task_dor: %s" % miss)
        d = snap_diff(snap, snapshot(root))
        if d:
            P.append("gravou: %s" % d[:5])
        self.assertEqual(P, [], "new story %s (%s): %s\nsaída: %s" % (
            "sem critério" if not with_criterion else "sem história", "/".join(agents), "; ".join(P), (out + err)[:600]))

    def test_ca06_us_sem_criterio_um_agente(self):
        self._check("ca06-1a", [AG], with_criterion=False, with_hist=True)

    def test_ca06_us_sem_historia_varios_agentes(self):
        self._check("ca06-2a", [AG, AG2], with_criterion=True, with_hist=False)

    def test_ca06_us_sem_criterio_nem_historia_dry_run(self):
        self._check("ca06-dry", [AG], with_criterion=False, with_hist=False, dry=True)

    def test_ca06_us_sem_criterio_varios_agentes_dry_run(self):
        self._check("ca06-dry2", [AG, AG2], with_criterion=False, with_hist=True, dry=True)

    def test_ca06_controle_referencia_do_task_dor(self):
        # controle (anti-vácuo): o `new task` dá as linhas de DoR que o CA exige do `new story`.
        root, fea = self._base("ca06-ref")
        self.assertEqual(len(self._reference(root, fea, False, False)), 4)
        self.assertEqual(len(self._reference(root, fea, True, False)), 3)

    def test_ca06_controle_us_completa_segue_criada(self):
        root, fea = self._base("ca06-ok")
        code, out, err = self._story(root, fea, [AG], True, True, False)
        self.assertEqual(code, 0, out + err)
        code, out, err = self._story(root, fea, [AG, AG2], True, True, False)
        self.assertEqual(code, 0, out + err)
        sid = CREATED_RE.findall(out)[0][0]
        self.assertEqual(item(root, sid)[2].get("kind"), "story")
        self.assertEqual(len(story_tasks(root, sid)), 2)

    def test_ca06_controle_fixes_nao_validado(self):
        # controle: `--fixes` não é conferido contra BUG existente no `new story` (com e sem --dry-run).
        root, fea = self._base("ca06-fix")
        base = ["story", "--type", "FIX", "--title", "Fix da Ana", "--feature", fea, "--agents", AG, "--fixes",
                "BUG-999", "--proving-test", "tests.test_ok", "--allowed-path", "src/billing/bug.py",
                "--verify-cmd", VERIFY]
        code, out, err = st(root, "new", *(base + ["--dry-run"]))
        self.assertEqual(code, 0, out + err)
        code, out, err = st(root, "new", *base)
        self.assertEqual(code, 0, out + err)


# ================================================================================================ CA-07
def ca07_state():
    """alvo gerado e trabalhado pela skill 0.15.0 REAL: story composta ACTIVE sem task iniciada; depois
    `upgrade --apply --include-emitted` pela skill sob teste, e de novo (idempotência)."""
    if "ca07" not in _TMP:
        old = old_skill()
        src = make_target(old, "base-0150")
        ids = composite_in_state(src, with_epic=True)
        git(src, "add", "-A")
        git(src, "commit", "-q", "-m", "arvore da Ana (0.15.0)")
        root = clone(src, "ca07-atualizado")
        r = {"src": src, "root": root, "ids": ids, "events0": read_bytes(os.path.join(root, _events(root))),
             "status0": item(root, ids["us"])[2].get("status"),
             "validate0": st(root, "validate", "--strict")[0]}
        r["apply"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        _OLD_ROOTS.discard(root)   # o upgrade 0.19.0 (mover-para-zonas) leva o alvo para as zonas
        r["snap1"] = snapshot(root)
        r["apply2"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        r["snap2"] = snapshot(root)
        _TMP["ca07"] = r
    return _TMP["ca07"]


class TestCA07(unittest.TestCase):
    """A versão nova chega aos alvos sem regressão (migração item-status, events.jsonl intacto)."""

    def _applied(self):
        r = ca07_state()
        code, out, err = r["apply"]
        self.assertEqual(code, 0, "upgrade --apply no alvo 0.15.0: %s%s" % (out[-2000:], err[-2000:]))
        return r

    def test_ca07_story_passa_a_TODO(self):
        r = self._applied()
        self.assertEqual(item(r["root"], r["ids"]["us"])[2].get("status"), "TODO",
                         "depois do upgrade a story composta sem task iniciada deveria gravar TODO (item-status)")

    def test_ca07_versao_e_uma_entrada_nova_no_catalogo(self):
        v = read_text(os.path.join(SKILL, "VERSION")).strip()
        self.assertGreater(vtuple(v), OLD_VERSION, "VERSION %s não é maior que a do alvo (0.15.0)" % v)
        cat = load_any(os.path.join(SKILL, "references", "migrations.json5"))
        news = [m for m in cat.get("migrations") or [] if vtuple(m.get("to")) > OLD_VERSION]
        # mudança oficial 01 (D-62, iter29): a entrada da iter28 é a `to: "0.16.0"` — UMA, a primeira acima da 0.15.0 —
        # e a cadeia acima dela chega à VERSION; versões seguintes acrescentam entradas sem quebrar este teste.
        tos = [vtuple(m.get("to")) for m in news]
        self.assertEqual(len(tos), len(set(tos)), "entradas repetidas acima da 0.15.0: %s" % [m.get("to") for m in news])
        ent = [m for m in news if vtuple(m.get("to")) == (0, 16, 0)]
        self.assertEqual(len(ent), 1, "o catálogo deveria ter UMA entrada to 0.16.0: %s" % [m.get("to") for m in news])
        self.assertEqual(min(tos), (0, 16, 0), "a 0.16.0 deveria ser a primeira acima da 0.15.0: %s"
                         % [m.get("to") for m in news])
        self.assertEqual(max(tos), vtuple(v), "a última entrada deveria levar à VERSION %s" % v)
        self.assertEqual(vtuple(cat.get("version")), vtuple(v), "version do catálogo ≠ VERSION")
        kinds = [a.get("kind") for a in ent[0].get("actions") or []]
        for k in ("harness", "item-status", "emit"):
            self.assertIn(k, kinds, "a entrada nova deveria ter a ação %s (tem %s)" % (k, kinds))
        run = read_text(os.path.join(self._applied()["root"], _run_json5(self._applied()["root"])))
        m = re.search(r'skill_version:\s*"([\d.]+)"', run)
        self.assertTrue(m and vtuple(m.group(1)) == vtuple(v), "run.json5 do alvo: %s" % (m and m.group(1)))

    def test_ca07_controle_events_jsonl_intacto(self):
        r = self._applied()
        self.assertEqual(read_bytes(os.path.join(r["root"], EVENTS)), r["events0"],
                         "o upgrade não pode reescrever events.jsonl")

    def test_ca07_controle_validate_strict_e_reaplicar_nao_muda(self):
        r = self._applied()
        code, out, err = st(r["root"], "validate", "--strict")
        self.assertEqual(code, 0, "validate --strict depois do upgrade: %s%s" % (out[-1500:], err[-1500:]))
        self.assertEqual(r["apply2"][0], 0, r["apply2"][1][-1500:] + r["apply2"][2][-1500:])
        self.assertEqual(snap_diff(r["snap1"], r["snap2"]), [], "reaplicar o upgrade mudou arquivos")

    def test_ca07_controle_feature_sprint_epico_seguem_ACTIVE(self):
        r = self._applied()
        got = {k: item(r["root"], r["ids"][k])[2].get("status") for k in ("epc", "spr", "fea")}
        self.assertEqual(got, {"epc": "ACTIVE", "spr": "ACTIVE", "fea": "ACTIVE"})

    def test_ca07_controle_alvo_0150_tem_story_ACTIVE_sem_task_iniciada(self):
        # controle (anti-vácuo): na 0.15.0 a story composta sem task iniciada grava ACTIVE e o alvo valida.
        r = ca07_state()
        self.assertEqual(r["status0"], "ACTIVE")
        self.assertEqual(r["validate0"], 0)
        st0 = [item(r["src"], t)[2].get("status") for t in r["ids"]["tasks"]]
        self.assertEqual(st0, ["TODO"] * len(r["ids"]["tasks"]))


# ================================================================================================ CA-08
TEXTS = ["assets/templates/orquestrador.md", "assets/templates/state/fechar-epico.md",
         "assets/templates/state/fechar-feature.md", "assets/templates/state/fechar-sprint.md",
         "assets/templates/state/fechar-historia.md", "assets/templates/state/fechar-tarefa.md",
         "assets/templates/state/mover-item-do-quadro.md", "references/harness.md", "references/ARCHITECTURE.md",
         "docs/02-harness.md", "docs/06-referencia-cli.md", "docs/09-upgrade.md", "docs/10-arvore-de-estado.md",
         "README.md"]
ROLLUP_IN = ["docs/10-arvore-de-estado.md", "references/harness.md", "assets/templates/orquestrador.md",
             "assets/templates/state/fechar-historia.md"]
PATH_IN = ["assets/templates/orquestrador.md", "assets/templates/state/mover-item-do-quadro.md", "references/harness.md",
           "docs/10-arvore-de-estado.md"]
PATH_MOVE = re.compile(r"mover\s+`?<?FEA[\w<>-]*>?`?\s+--to\s+`?<?SPR")
PATH_START = re.compile(r"iniciar\s+`?<?FEA")
# 2ª rodada (D-78): o histórico de upgrade não é reescrito — cada entrada fica com os nomes da versão em que foi escrita;
# nele vale o caminho pelo nome antigo ou pelo novo (os demais textos seguem exigindo o novo).
HISTORY = {"docs/09-upgrade.md"}
PATH_MOVE_HIST = re.compile(r"(?:move|mover)\s+`?<?FEA[\w<>-]*>?`?\s+--to\s+`?<?SPR")
PATH_START_HIST = re.compile(r"(?:start|iniciar)\s+`?<?FEA")
PLAN_STORY = re.compile(r"(?:plan|planejar)\s+<story|(?:plan|planejar)\s+<id>\s+--sprint|(?:plan|planejar)\s+US-|plan de story|plan da story", re.I)
CONTRADICTIONS = [
    (re.compile(r"(?:plan|planejar) <story\|task>[^\n]*\(move para a sprint"), "o plan da story não move (vínculo por referência)"),
    (re.compile(r"[Mm]ove uma story ou task para a sprint"), "o plan da story não move (vínculo por referência)"),
    (re.compile(r"inicie cada task da story"), "beco sem saída do F3 (feature no backlog)"),
]


def paragraphs(txt):
    """blocos separados por linha em branco; item de lista começa bloco novo."""
    out, cur = [], []
    for ln in txt.splitlines():
        if not ln.strip() or re.match(r"^\s*(?:[-*]|\d+\.)\s", ln):
            if cur:
                out.append("\n".join(cur))
            cur = [ln] if ln.strip() else []
        else:
            cur.append(ln)
    if cur:
        out.append("\n".join(cur))
    return out


def describes_rollup(txt):
    for p in paragraphs(txt):
        # 2ª rodada (D-78; nomes.json5 `valores`: story → historia, task → tarefa): a redação pt também vale
        if (re.search(r"\bstor(?:y|ies)\b|\bhist[oó]rias?\b", p, re.I) and re.search(r"\bTODO\b|a fazer", p)
                and re.search(r"\bACTIVE\b|\bativ[ao]\b", p) and re.search(r"\btasks?\b|\btarefas?\b", p, re.I)
                and re.search(r"inici|start", p, re.I)):
            return True
    return False


def text(rel):
    return read_text(os.path.join(SKILL, rel))


class TestCA08(unittest.TestCase):
    """Os textos ensinam o fluxo real (rollup da story; `move FEA --to SPR` + `start FEA`); comandos parseiam."""

    def test_ca08_rollup_da_story_descrito(self):
        miss = [rel for rel in ROLLUP_IN if not describes_rollup(text(rel))]
        self.assertEqual(miss, [], "sem a regra do rollup da story (story + TODO/a fazer + ACTIVE/ativo + task + "
                                   "iniciar, no mesmo parágrafo): %s" % miss)

    def test_ca08_caminho_move_e_start_da_feature(self):
        need = set(PATH_IN) | set(rel for rel in TEXTS if PLAN_STORY.search(text(rel)))
        rx = lambda rel: (PATH_MOVE_HIST, PATH_START_HIST) if rel in HISTORY else (PATH_MOVE, PATH_START)  # noqa
        miss = sorted(rel for rel in need if not (rx(rel)[0].search(text(rel)) and rx(rel)[1].search(text(rel))))
        self.assertEqual(miss, [], "sem o caminho `cs-estado mover FEA-nnn --to SPR-nnn` + `cs-estado iniciar FEA-nnn`: %s"
                         % miss)

    def test_ca08_sem_contradicao_com_o_fluxo(self):
        hits = []
        for rel in TEXTS:
            for n, ln in enumerate(text(rel).splitlines(), 1):
                for rx, why in CONTRADICTIONS:
                    if rx.search(ln):
                        hits.append("%s:%d (%s): %s" % (rel, n, why, ln.strip()[:160]))
        self.assertEqual(hits, [], "texto que contradiz o fluxo:\n  " + "\n  ".join(hits))

    def test_ca08_controle_doctest_de_comandos(self):
        # controle: todo comando citado nos textos parseia na CLI real (doctest da skill sob teste).
        code, out, err = _run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/doctests/tests", "-t", ".",
                               "-p", "test_commands_parse.py"], SKILL)
        self.assertEqual(code, 0, "doctest de comandos: %s" % (out + err)[-3000:])

    def test_ca08_controle_textos_existem_e_sonda_reconhece(self):
        # controle (calibração): os textos existem; a sonda do rollup e do caminho reconhece o texto bom e
        # reprova o vazio.
        for rel in TEXTS:
            self.assertTrue(os.path.isfile(os.path.join(SKILL, rel)), rel)
        bom = ("- A story composta grava TODO (\"a fazer\") enquanto nenhuma task foi iniciada; ACTIVE quando uma "
               "task inicia ou fecha.\n\nPlanejada com a feature no backlog: `cs-estado mover FEA-001 --to SPR-001` e "
               "`cs-estado iniciar FEA-001`.\n")
        self.assertTrue(describes_rollup(bom))
        self.assertTrue(PATH_MOVE.search(bom) and PATH_START.search(bom))
        self.assertFalse(describes_rollup(""))
        self.assertFalse(PATH_MOVE.search("") or PATH_START.search(""))


if __name__ == "__main__":
    unittest.main()
