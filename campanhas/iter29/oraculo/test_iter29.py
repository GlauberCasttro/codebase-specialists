"""ORÁCULO campanha-iter29 (0.17.0) — sessão e lições sem perda no modo árvore, consolidate da árvore e teste .NET de
verdade no DoR (B-50 + B-81(a) + B-48).

Mapa requisito → teste e critérios em ESPEC.md (mesma pasta). Tudo pelo caminho REAL: alvo da fixture do emit
(init + harness install + emit pela skill), estado em MODO ÁRVORE (`cs-state init`), comandos pelo PRÓPRIO alvo
(`.swarm/harness/{state,session,mem}.py --root <alvo>` = cs-state, cs-session, cs-mem) e pelo `scripts/cs.py` da skill
sob teste (`upgrade`). O board plano usa a fixture dos testes do harness da skill sob teste (`make_repo(with_state=True)`)
e o `scripts/harness/engine/{state,session}.py` + `scripts/memory/mem.py` dela. Nada do produto é importado no processo
do teste. RNF-03: o `dotnet` real nunca roda — todo subprocesso recebe um PATH sem nenhum `dotnet` real; o .NET é
provado por um `dotnet` FALSO (sh) criado pelo próprio teste, que registra os argumentos e devolve vermelho/nenhum/verde.

  CA-01  TestCA01  `cs-session save --did/--next/--blocked/--decision` na árvore: os 4 valores no carimbo, no `load` e no
                   `load --brief` ANTES dos 8 blocos; episódio "sessão salva"; recusa como no board plano; 8 blocos,
                   `save --check` e save sem argumentos como hoje.
  CA-02  TestCA02  `save --commit` commita só o carimbo novo; checkpoint do M5 (accept com mandato ativo) grava carimbo
                   da árvore e não grava `.swarm/session/resume.json5`; no board plano o checkpoint segue no resume.
  CA-03  TestCA03  arquivo de lições ilegível (truncado/0 bytes) → correct/add/retract/archive/check/revalidate/inject
                   saem 1 nomeando o arquivo, sem regravar; ausente = lista vazia.
  CA-04  TestCA04  promotions.json5 ilegível → registrar/atualizar/descartar promoção sai 1 nomeando o arquivo, sem
                   regravar.
  CA-05  TestCA05  `cs-mem consolidate` na árvore lê `.swarm/events.jsonl` e a task rejeitada (lição ≥ 1; backfill > 0
                   quando faltam episódios); log vazio = zero; board plano igual a hoje.
  CA-06  TestCA06  BUG/FIX (árvore e board plano): teste sem runner, programa ausente (127), não executável (126) ou sem
                   caso executado → recusa com motivo e formatos; o FIX roda o `--proving-test`; vermelho real segue aceito.
  CA-07  TestCA07  alvo .NET: id pontilhado → `dotnet test --filter FullyQualifiedName~<id>` (DoR, verify/test:<id>,
                   config.json5 antigo); dotnet ausente → recusa; duas stacks → pede `cmd:`; Python e `cmd:` como hoje.
  CA-08  TestCA08  textos do `--failing-test`/`--proving-test` com `arq.py::nome`, `cmd:` e exemplo .NET pontilhado;
                   referência do `cs-session save` diz que na árvore did/next/blocked/decision aparecem no `load`.
  CA-09  TestCA09  alvo 0.16.0 (.NET) → `upgrade --apply --include-emitted`: UMA entrada nova (harness + emit), sessão e
                   .NET valem sem mudar o config.json5, textos novos; events.jsonl e lições intactos.

Versão sempre RELATIVA (>). Skill sob teste: $CS_SKILL_DIR, senão a raiz deste projeto. Skill 0.16.0 REAL:
$CS_OLD_SKILL_DIR ou `git archive a97ee91` (rodado da RAIZ do projeto). Temporários: $CS_ORACLE_TMP, senão o TMPDIR
do sistema (apagados no fim; CS_ORACLE_KEEP=1 os mantém). Python 3.9+, unittest, só stdlib.
Rodar (desta pasta): python3 -m unittest -v test_iter29
"""
import glob
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.realpath(os.path.join(HERE, "..", "..", ".."))
SKILL = os.path.realpath(os.environ.get("CS_SKILL_DIR") or PROJECT)
OLD_COMMIT = "a97ee91"          # skill 0.16.0 real (iter28 entregue em 53a1034; a97ee91 só acrescenta campanhas/)
OLD_VERSION = (0, 16, 0)

GIT_ENV = {"GIT_AUTHOR_NAME": "Ana", "GIT_AUTHOR_EMAIL": "ana@x", "GIT_COMMITTER_NAME": "Ana",
           "GIT_COMMITTER_EMAIL": "ana@x"}
SD = ".swarm"
# mudança oficial 03 (iter31 fase 2, mapa `pastas` de nomes.json5): a .swarm/ em zonas. O alvo instalado pela skill
# 0.16.0 continua no layout antigo até o `upgrade --apply` (é a ENTRADA do upgrade); o resto, nas zonas.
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
MEMORIA = os.path.join(SD, "trabalho", "memoria")                      # memory e state/memory → trabalho/memoria
SESSAO = os.path.join(SD, "trabalho", "sessao")                         # session e state/sessoes → trabalho/sessao


def _run_json5(root):
    return os.path.join(SD, "run.json5") if root in _OLD_ROOTS else os.path.join(SD, "projeto", "execucao.json5")   # run.json5 → projeto/execucao.json5


def _state_memory(root):
    return os.path.join(SD, "state", "memory") if root in _OLD_ROOTS else MEMORIA


def _sessoes(root):
    return os.path.join(SD, "state", "sessoes") if root in _OLD_ROOTS else SESSAO
AG = "dev-billing"
AG2 = "dev-web"
VERIFY = "python3 -m unittest tests.test_ok"
ACEITE_AC = "python3 -m unittest accept.test_ac_1"
C1 = "AC-1|Dado pedido Quando aplico Então desconta|tests.test_ok"
HIST = ["--as-a", "cliente", "--i-want", "cupom", "--so-that", "pagar menos"]
STEPS = "1. Ana abre o carrinho 2. aplica o cupom 3. o total fica negativo"
NET_ID = "Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo"
CREATED_RE = re.compile(r"^criad[oa] (\S+) em (\S+)\s*$", re.M)
TITLES = ("Fechado nesta sessão", "Frente atual", "Tasks da frente atual", "Em andamento", "Próximos passos")
# chaves do carimbo da árvore gravado por `cs-session save` SEM argumentos (medido no HEAD; o edge case exige igual)
STAMP_KEYS_TODAY = ["_generated_by", "blocks", "event_count", "head", "last_event_hash", "saved_at"]
# test_runners do config.json5 instalado pela 0.16.0 (hcore.DEFAULT_CONFIG; o alvo antigo fica com eles — F10)
OLD_RUNNERS = [
    {"argv": ["python3", "-m", "pytest", "-q", "{test}"], "match": "^(?P<file>[^:]+\\.py)::(?P<name>.+)$"},
    {"argv": ["python3", "-m", "unittest", "{test}"], "match": "^(?P<mod>[A-Za-z_][\\w]*(\\.[A-Za-z_][\\w]*)+)$"},
    {"match": "^cmd:(?P<cmd>.+)$", "shell": True},
]
# a recusa do DoR cita os formatos aceitos: pytest `arq.py::nome`, `cmd:<comando>` e o .NET
FMT_PYTEST = re.compile(r"::")
FMT_CMD = re.compile(r"cmd:")
FMT_NET = re.compile(r"\.NET|dotnet", re.I)
WHY_127 = re.compile(r"127|não encontrad|não existe|ausente|not found", re.I)
WHY_126 = re.compile(r"126|não execut|sem permiss|permission", re.I)
WHY_NONE = re.compile(r"nenhum\s+(?:caso|teste)|não\s+execut|no test matches|\b0\s+testes?\b|zero\s+test", re.I)
PASSES_RX = re.compile(r"já passa|passa hoje", re.I)
WHY_UNRESOLVED = re.compile(r"TotalNuncaNegativo|resolv|runner|formato", re.I)
PARSE_RX = re.compile(r"parse|json|ilegív|inválid|corromp|malformad|decod|truncad|vazio|expecting|line \d|linha \d|"
                      r"col(?:umn|una)? \d|unexpected|inesperad", re.I)
_TMP = {}


class Base(unittest.TestCase):
    maxDiff = None


# ================================================================================================ infraestrutura
def _base_tmp():
    if "base" not in _TMP:
        _TMP["base"] = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter29-",
                                                         dir=os.environ.get("CS_ORACLE_TMP") or None))
    return _TMP["base"]


def tearDownModule():
    if "base" in _TMP and not os.environ.get("CS_ORACLE_KEEP"):
        shutil.rmtree(_TMP["base"], ignore_errors=True)


def path_sem_dotnet():
    """PATH do ambiente sem nenhum `dotnet` real (RNF-03): diretório que tem `dotnet` vira um espelho com links para
    todos os outros programas dele (python3, git… seguem achados na mesma ordem)."""
    if "path" not in _TMP:
        out = []
        for i, d in enumerate(os.environ.get("PATH", "").split(os.pathsep)):
            if not d:
                continue
            if os.path.lexists(os.path.join(d, "dotnet")):
                shim = os.path.join(_base_tmp(), "path-sem-dotnet-%d" % i)
                os.makedirs(shim, exist_ok=True)
                try:
                    names = os.listdir(d)
                except OSError:
                    names = []
                for n in names:
                    if n == "dotnet" or os.path.lexists(os.path.join(shim, n)):
                        continue
                    try:
                        os.symlink(os.path.join(d, n), os.path.join(shim, n))
                    except OSError:
                        pass
                out.append(shim)
            else:
                out.append(d)
        _TMP["path"] = os.pathsep.join(out)
    return _TMP["path"]


def _env(fake=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith("CS_") or k in ("CLAUDE_PROJECT_DIR", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            e.pop(k, None)
    e.update(GIT_ENV)
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update({"GIT_CONFIG_COUNT": "3", "GIT_CONFIG_KEY_0": "gc.auto", "GIT_CONFIG_VALUE_0": "0",
              "GIT_CONFIG_KEY_1": "maintenance.auto", "GIT_CONFIG_VALUE_1": "false",
              "GIT_CONFIG_KEY_2": "gc.autoDetach", "GIT_CONFIG_VALUE_2": "false"})
    e["PATH"] = (fake + os.pathsep if fake else "") + path_sem_dotnet()
    return e


def _run(argv, cwd, timeout=900, fake=None):
    p = subprocess.run(argv, cwd=cwd, env=_env(fake), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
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


def tool(root, name, *args, **kw):
    """CLI do PRÓPRIO alvo: .swarm/harness/<name>.py --root <alvo> (state = cs-state, session = cs-session,
    mem = cs-mem)."""
    return _run([sys.executable, os.path.join(root, _hd(root), name + ".py"), "--root", root] + list(args), root,
                fake=kw.get("fake"))


def st(root, *args, **kw):
    return tool(root, "state", *args, **kw)


def st_ok(root, *args, **kw):
    code, out, err = st(root, *args, **kw)
    if code != 0:
        raise AssertionError("cs-state %s → %d\n%s%s" % (" ".join(args), code, out[-3000:], err[-3000:]))
    return out


def ses(root, *args, **kw):
    return tool(root, "session", *args, **kw)


def mem(root, *args, **kw):
    return tool(root, "mem", *args, **kw)


def mem_ok(root, *args):
    code, out, err = mem(root, *args)
    if code != 0:
        raise AssertionError("cs-mem %s → %d\n%s%s" % (" ".join(args), code, out[-3000:], err[-3000:]))
    return out


def new_id(root, *args, **kw):
    out = st_ok(root, "new", *args, **kw)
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


def snapshot(root, skip=(".git",)):
    """{rel: sha256} de todo arquivo do alvo (fora .git e __pycache__)."""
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


def old_skill():
    """A skill 0.16.0 REAL: $CS_OLD_SKILL_DIR ou `git archive a97ee91` (rodado da RAIZ do projeto) num temporário."""
    if "old" in _TMP:
        return _TMP["old"]
    d = os.environ.get("CS_OLD_SKILL_DIR")
    if not d:
        d = os.path.join(_base_tmp(), "skill-0160")
        p = subprocess.run(["git", "archive", "--format=tar", OLD_COMMIT], cwd=PROJECT, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
        if p.returncode != 0 or not p.stdout:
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
        raise AssertionError("skill em %s tem VERSION %s (esperado 0.16.0)" % (d, v))
    _TMP["old"] = d
    return d


# ---------------------------------------------------------------- dotnet FALSO (RNF-03)
FAKE_DOTNET = r"""#!/bin/sh
# dotnet FALSO do oráculo iter29 (RNF-03): registra os argumentos (um por campo, separados por \037; uma chamada por
# linha) em dotnet-args.log e responde `dotnet test` conforme o arquivo `modo` (vermelho | nenhum | verde).
D=$(cd "$(dirname "$0")" && pwd -P)
for a in "$@"; do printf '%s\037' "$a" >> "$D/dotnet-args.log"; done
printf '\n' >> "$D/dotnet-args.log"
case "$1" in
  --version) echo "10.0.100"; exit 0 ;;
  --info|--list-sdks|--list-runtimes) echo "10.0.100 [/fake/sdk]"; exit 0 ;;
  test) ;;
  *) exit 0 ;;
esac
modo=$(cat "$D/modo" 2>/dev/null)
echo "Starting test execution, please wait..."
echo "A total of 1 test files matched the specified pattern."
case "$modo" in
  verde)
    echo "Passed!  - Failed:     0, Passed:     1, Skipped:     0, Total:     1, Duration: 9 ms - Billing.Tests.dll (net8.0)"
    exit 0 ;;
  nenhum)
    echo "No test matches the given testcase filter \`FullyQualifiedName~Contoso\` in /fake/Billing.Tests.dll"
    exit 0 ;;
  *)
    echo "  Failed Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo [12 ms]"
    echo "  Error Message:"
    echo "   Assert.True() Failure (bug da Ana)"
    echo "Failed!  - Failed:     1, Passed:     0, Skipped:     0, Total:     1, Duration: 12 ms - Billing.Tests.dll (net8.0)"
    exit 1 ;;
esac
"""


def fake_dotnet(modo):
    """diretório novo com o `dotnet` falso no modo dado; vai no INÍCIO do PATH do subprocesso."""
    d = os.path.join(_base_tmp(), _uniq("dotnet-falso"))
    os.makedirs(d)
    p = os.path.join(d, "dotnet")
    with open(p, "w") as f:
        f.write(FAKE_DOTNET)
    os.chmod(p, 0o755)
    with open(os.path.join(d, "modo"), "w") as f:
        f.write(modo)
    return d


def dotnet_calls(d):
    p = os.path.join(d, "dotnet-args.log")
    if not os.path.isfile(p):
        return []
    return [ln.split("\x1f")[:-1] for ln in read_text(p).splitlines()]


def has_filter(calls, tid):
    """alguma chamada `dotnet test … --filter FullyQualifiedName~<tid>` (o filtro como 1 argumento ou `--filter=`)."""
    want = "FullyQualifiedName~" + tid
    for argv in calls:
        if "test" not in argv:
            continue
        for i, a in enumerate(argv):
            if a == "--filter" and i + 1 < len(argv) and argv[i + 1] == want:
                return True
            if a == "--filter=" + want:
                return True
    return False


def test_calls(calls):
    return [a for a in calls if "test" in a]


# ---------------------------------------------------------------- alvos
ACCEPT_TEST = ("import os\nimport unittest\n\n\nclass A(unittest.TestCase):\n    def test_ac(self):\n"
               "        p = 'src/billing/discount.py'\n"
               "        self.assertTrue(os.path.isfile(p) and 'OK' in open(p).read())\n")


def spy_test(marker, red):
    """módulo de teste unittest que registra em `marker` (FORA do alvo) que rodou; vermelho ou verde."""
    return ("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_espia(self):\n"
            "        with open(%r, 'a') as f:\n            f.write('rodou\\n')\n"
            "        self.assertTrue(%s, 'bug da Ana')\n" % (marker, "False" if red else "True"))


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
    for f in ("coupons.py", "pix.py", "frete.py", "taxa.py", "nota.py", "bug.py"):
        write(dest, "src/billing/" + f, "X = 1\n")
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


NET_FILES = {
    "Billing.sln": "Microsoft Visual Studio Solution File, Format Version 12.00\n",
    "src/Billing/Billing.csproj": "<Project Sdk=\"Microsoft.NET.Sdk\">\n  <PropertyGroup><TargetFramework>net8.0"
                                  "</TargetFramework></PropertyGroup>\n</Project>\n",
    "src/billing/Discount.cs": "namespace Contoso.Billing { public static class Discount { } }\n",
    "src/billing/Frete.cs": "namespace Contoso.Billing { public static class Frete { } }\n",
    "tests/Billing.Tests/Billing.Tests.csproj": "<Project Sdk=\"Microsoft.NET.Sdk\">\n  <PropertyGroup>"
                                                "<TargetFramework>net8.0</TargetFramework></PropertyGroup>\n</Project>\n",
    "tests/Billing.Tests/DiscountTests.cs": "namespace Contoso.Billing.Tests { public class DiscountTests { } }\n",
}


def to_dotnet(root):
    """vira alvo .NET SEM marcador Python: apaga todo .py fora de .swarm/ e .claude/ (src/, tests/, accept/) e cria
    Billing.sln + csproj; commita."""
    for dp, dns, fns in os.walk(root):
        rel = os.path.relpath(dp, root)
        if rel == ".":
            dns[:] = [d for d in dns if d not in (".git", SD, ".claude")]
        for fn in fns:
            if fn.endswith((".py", ".pyc")) or fn in ("pyproject.toml", "setup.py", "setup.cfg", "requirements.txt"):
                os.remove(os.path.join(dp, fn))
    for d in ("accept", "tests"):
        for dp, dns, fns in os.walk(os.path.join(root, d), topdown=False):
            if not os.listdir(dp):
                os.rmdir(dp)
    for rel, txt in NET_FILES.items():
        write(root, rel, txt)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "alvo .NET da Ana")
    return root


def base_python():
    """alvo Python (árvore iniciada) da skill SOB TESTE + sprint iniciada. Construído 1 vez; cada cenário clona."""
    if "py" not in _TMP:
        root = make_target(SKILL, "base-python")
        spr = new_id(root, "sprint", "--goal", "meta da Ana")
        st_ok(root, "start", spr)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "sprint da Ana")
        _TMP["py"] = (root, spr)
    return _TMP["py"]


def fresh_python(tag):
    src, spr = base_python()
    return clone(src, "t-" + _uniq(tag)), spr


def base_dotnet():
    """alvo .NET (sem marcador Python) da skill SOB TESTE, árvore + sprint iniciada; config.json5 como instalado."""
    if "net" not in _TMP:
        src, spr = base_python()
        root = to_dotnet(clone(src, "base-dotnet"))
        _TMP["net"] = (root, spr)
    return _TMP["net"]


def fresh_dotnet(tag):
    src, spr = base_dotnet()
    return clone(src, "t-" + _uniq(tag)), spr


def both_stacks(tag):
    """alvo com as duas stacks: `pyproject.toml` na raiz e `.csproj` em subpasta (edge case do CA-07)."""
    root, spr = fresh_python(tag)
    write(root, "pyproject.toml", "[project]\nname = \"billing-da-ana\"\nversion = \"0.1.0\"\n")
    write(root, "src/Billing/Billing.csproj", NET_FILES["src/Billing/Billing.csproj"])
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "duas stacks")
    return root, spr


def set_old_runners(root):
    """config.json5 do alvo com os test_runners da 0.16.0 (alvo instalado antes da entrega — F10)."""
    p = os.path.join(root, _hd(root), "config.json5")
    cfg = load_any(p)
    cfg["test_runners"] = OLD_RUNNERS
    with open(p, "w", encoding="utf-8") as f:
        f.write("// config.json5 do harness (oráculo iter29: test_runners da 0.16.0)\n")
        f.write(json.dumps(cfg, indent=1, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- DoR do BUG/FIX na árvore
def bug_args(ft, spr, path="src/billing/bug.py", verify=VERIFY):
    return ["task", "--type", "BUG", "--agent", AG, "--title", "bug da Ana", "--allowed-path", path, "--verify-cmd",
            verify, "--sprint", spr, "--repro", STEPS, "--failing-test", ft]


def fix_args(bug, pt, spr, path="src/billing/frete.py", verify=VERIFY):
    return ["task", "--type", "FIX", "--agent", AG, "--title", "fix da Ana", "--allowed-path", path, "--verify-cmd",
            verify, "--sprint", spr, "--fixes", bug, "--proving-test", pt]


def dor(root, new_args, fake=None):
    """cria (`new`) e inicia (`start`) — o DoR pode recusar em qualquer dos dois. Devolve dict com stage, code, out,
    id e se o events.jsonl mudou no passo que recusou."""
    ev = os.path.join(root, _events(root))
    b0 = read_bytes(ev)
    code, out, err = st(root, "new", *new_args, fake=fake)
    if code != 0:
        return {"stage": "new", "code": code, "out": out + err, "id": None, "wrote": read_bytes(ev) != b0}
    got = CREATED_RE.findall(out)
    if not got:
        raise AssertionError("`new` deveria imprimir `criado <ID> em <path>`: %r" % out)
    iid = got[0][0]
    b1 = read_bytes(ev)
    code, out2, err2 = st(root, "start", iid, fake=fake)
    return {"stage": "start", "code": code, "out": out + out2 + err2, "id": iid,
            "wrote": code != 0 and read_bytes(ev) != b1}


def refusal_problems(r, why_rx=None, why_txt=None, formats=True, no_pass_claim=False):
    """[] se o DoR recusou (RC 1, sem gravar) com o motivo e os formatos aceitos."""
    P = []
    if r["code"] != 1:
        P.append("RC %s (esperado 1: o DoR deveria recusar) no %s" % (r["code"], r["stage"]))
        return P + ["saída: %s" % r["out"].strip()[-400:]]
    if r["wrote"]:
        P.append("a recusa gravou em events.jsonl")
    if why_rx is not None and not why_rx.search(r["out"]):
        P.append("a recusa não diz o motivo (%s)" % why_txt)
    if formats and not (FMT_PYTEST.search(r["out"]) and FMT_CMD.search(r["out"]) and FMT_NET.search(r["out"])):
        P.append("a recusa não cita os formatos aceitos (`arq.py::nome`, `cmd:<comando>`, .NET)")
    if no_pass_claim and PASSES_RX.search(r["out"]):
        P.append("a recusa diz que o teste passa (ele não executou caso nenhum)")
    if P:
        P.append("saída: %s" % r["out"].strip()[-400:])
    return P


# ---------------------------------------------------------------- board plano
def flat_base():
    """board PLANO pela fixture dos testes do harness da skill SOB TESTE (make_repo(with_state=True)), com épico ativo,
    feature READY e 1 story US READY. Construído 1 vez; cada cenário clona."""
    if "flat" not in _TMP:
        code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); import fixture;"
                "print(fixture.make_repo(with_state=True))" % os.path.join(SKILL, "scripts", "harness", "tests"))
        rc, out, err = _run([sys.executable, "-c", code], _base_tmp())
        if rc != 0:
            raise AssertionError("fixture do harness (board plano): %s%s" % (out, err))
        dest = os.path.join(_base_tmp(), "base-plana")
        shutil.move(out.strip().splitlines()[-1], dest)
        if os.path.isfile(os.path.join(dest, EVENTS)):   # fixture da skill sob teste: o log da árvore nas zonas
            raise AssertionError("fixture: o board plano não pode estar em modo árvore")
        for argv in (["add", "epic", "--title", "Billing da Ana", "--objective", "cobrar certo", "--metric", "receita"],
                     ["epic", "activate", "--id", "EPIC-1"],
                     ["add", "feature", "--epic", "EPIC-1", "--title", "Desconto", "--spec", "spec/feat.md",
                      "--accept-cmd", "python3 -m unittest accept.test_accept", "--accept-file",
                      "accept/test_accept.py"],
                     ["feature", "ready", "--id", "FEAT-1"],
                     ["add", "story", "--type", "us", "--feature", "FEAT-1", "--title", "quero desconto", "--as-a",
                      "cliente", "--i-want", "desconto", "--so-that", "pagar menos", "--criterion",
                      "AC-1|Dado pedido Quando aplico Então desconta|tests.test_billing"],
                     ["story", "ready", "--id", "US-1"]):
            flat_ok(dest, *argv)
        _TMP["flat"] = dest
    return _TMP["flat"]


def fresh_flat(tag):
    return clone(flat_base(), "t-" + _uniq(tag))


def flat(root, *args, **kw):
    return _run([sys.executable, os.path.join(SKILL, "scripts", "harness", "engine", "state.py"), "--root", root]
                + list(args), root, fake=kw.get("fake"))


def flat_ok(root, *args, **kw):
    code, out, err = flat(root, *args, **kw)
    if code != 0:
        raise AssertionError("state.py (plano) %s → %d\n%s%s" % (" ".join(args), code, out[-3000:], err[-3000:]))
    return out


def flat_session(root, *args):
    return _run([sys.executable, os.path.join(SKILL, "scripts", "harness", "engine", "session.py"), "--root", root]
                + list(args), root)


def flat_mem(root, *args):
    return _run([sys.executable, os.path.join(SKILL, "scripts", "memory", "mem.py"), "--root", root] + list(args), root)


FLAT_ID_RX = re.compile(r"\b((?:BUG|FIX)-\d+)\b")


def flat_story(root, kind, test, fixes=None, fake=None):
    """`add story --type bug|fix` + `story ready` (DoR do board plano). Devolve dict como `dor`."""
    ev = os.path.join(root, ZONE_DIRS["state"], "events.jsonl")   # board plano: state → trabalho/estado
    b0 = read_bytes(ev)
    if kind == "bug":
        args = ["add", "story", "--type", "bug", "--feature", "FEAT-1", "--title", "total da Ana negativo",
                "--repro", STEPS, "--severity", "high", "--environment", "prod", "--failing-test", test]
    else:
        args = ["add", "story", "--type", "fix", "--feature", "FEAT-1", "--title", "fix da Ana", "--fixes", fixes,
                "--proving-test", test]
    code, out, err = flat(root, *args, fake=fake)
    if code != 0:
        return {"stage": "add", "code": code, "out": out + err, "id": None, "wrote": read_bytes(ev) != b0}
    ids = FLAT_ID_RX.findall(out + err)
    if not ids:
        raise AssertionError("add story deveria imprimir o id: %r" % (out + err))
    b1 = read_bytes(ev)
    code, out2, err2 = flat(root, "story", "ready", "--id", ids[-1], fake=fake)
    return {"stage": "ready", "code": code, "out": out + out2 + err2, "id": ids[-1],
            "wrote": code != 0 and read_bytes(ev) != b1}


# ---------------------------------------------------------------- sessão (árvore)
def stamps(root):
    return set(glob.glob(os.path.join(root, _sessoes(root), "*.json*")))


def new_stamp(root, before):
    got = sorted(stamps(root) - before)
    return got[-1] if got else None


def head_of_load(txt):
    """texto do `load` ANTES do 1º bloco (`## 1. `); None se não há bloco."""
    i = txt.find("## 1. ")
    return txt[:i] if i >= 0 else None


def strings_in(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            for s in strings_in(v):
                yield s
    elif isinstance(obj, list):
        for v in obj:
            for s in strings_in(v):
                yield s


# ================================================================================================ CA-01
MARCAS = [("--did", "FEZ-ANA-111"), ("--next", "PROXIMO-ANA-222"), ("--blocked", "BLOQ-ANA-333"),
          ("--decision", "DECIDE-ANA-444")]


def ca01_state():
    """alvo Python em árvore; `cs-session save` com as 4 marcas; load e load --brief."""
    if "ca01" not in _TMP:
        root, _ = fresh_python("ca01")
        before = stamps(root)
        args = []
        for k, v in MARCAS:
            args += [k, v]
        r = {"root": root, "save": ses(root, "save", *args)}
        r["stamp"] = new_stamp(root, before)
        r["load"] = ses(root, "load")
        r["brief"] = ses(root, "load", "--brief")
        r["check"] = ses(root, "save", "--check")
        _TMP["ca01"] = r
    return _TMP["ca01"]


class TestCA01(Base):
    """save da árvore guarda e mostra a sessão (did/next/blocked/decision) sem mexer nos 8 blocos."""

    def test_ca01_save_grava_os_4_valores_no_carimbo(self):
        r = ca01_state()
        self.assertEqual(r["save"][0], 0, r["save"][1] + r["save"][2])
        self.assertTrue(r["stamp"], "o save deveria gravar um carimbo novo em .swarm/state/sessoes/")
        txt = read_text(r["stamp"])
        miss = [k for k, v in MARCAS if v not in txt]
        self.assertEqual(miss, [], "o carimbo gravado não contém os valores de %s" % miss)

    def test_ca01_load_mostra_antes_dos_8_blocos(self):
        r = ca01_state()
        P = []
        code, out, err = r["load"]
        if code != 0:
            P.append("load RC %d: %s" % (code, err[-300:]))
        head = head_of_load(out)
        if head is None:
            P.append("load sem os blocos (## 1.)")
        else:
            P += ["load: %s (%s) não aparece antes dos 8 blocos" % (k, v) for k, v in MARCAS if v not in head]
        code, out, err = r["brief"]
        try:
            ctx = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        except (ValueError, KeyError, TypeError):
            ctx = None
            P.append("load --brief não é o JSON do SessionStart: %r" % out[:200])
        if ctx is not None:
            head = head_of_load(ctx)
            if head is None:
                P.append("load --brief sem os blocos (## 1.)")
            else:
                P += ["load --brief: %s (%s) não aparece antes dos 8 blocos" % (k, v) for k, v in MARCAS
                      if v not in head]
        self.assertEqual(P, [])

    def test_ca01_episodio_sessao_salva(self):
        r = ca01_state()
        p = os.path.join(r["root"], MEMORIA, "episodes.jsonl")
        want = "sessão salva: fez FEZ-ANA-111; próximo PROXIMO-ANA-222"
        rows = read_text(p).splitlines() if os.path.isfile(p) else []
        self.assertTrue(any(want in ln for ln in rows),
                        "a memória deveria ganhar o episódio %r (%s: %d linhas)" % (want, os.path.relpath(p, r["root"]),
                                                                                    len(rows)))

    def test_ca01_recusa_como_no_board_plano(self):
        # "um valor com quebra de linha recusa como no board plano" + edge case `--next` vazio/ausente com `--did`:
        # a árvore responde com o MESMO RC do board plano para as mesmas entradas; RC 1 não grava carimbo; RC 0 grava
        # o valor em 1 linha (o board plano junta as linhas — medido no HEAD, ver ESPEC/Achados).
        tree_root, _ = fresh_python("ca01-recusa")
        flat_root = fresh_flat("ca01-recusa")
        cases = [("--next vazio", ["--did", "FEZ-ANA", "--next", ""]),
                 ("sem --next", ["--did", "FEZ-ANA"]),
                 ("--next com quebra de linha", ["--did", "FEZ-ANA", "--next", "PROX-ANA\nLINHA-2"]),
                 ("--did com 241 caracteres", ["--did", "A" * 241, "--next", "PROX-ANA"])]
        P = []
        for name, args in cases:
            fcode = flat_session(flat_root, "save", *args)[0]
            before = stamps(tree_root)
            code, out, err = ses(tree_root, "save", *args)
            if code != fcode:
                P.append("%s: árvore RC %d ≠ board plano RC %d" % (name, code, fcode))
                continue
            if code != 0:
                if stamps(tree_root) != before:
                    P.append("%s: recusou mas gravou carimbo" % name)
                continue
            st_path = new_stamp(tree_root, before)
            if not st_path:
                P.append("%s: RC 0 sem carimbo novo" % name)
                continue
            vals = [s for s in strings_in(load_any(st_path)) if "PROX-ANA" in s]
            if not vals:
                P.append("%s: RC 0 mas o carimbo não guardou o --next" % name)
            elif any("\n" in s for s in vals):
                P.append("%s: o carimbo guardou o valor com quebra de linha: %r" % (name, vals))
        self.assertEqual(P, [])

    def test_ca01_controle_8_blocos_e_check_com_argumentos(self):
        # controle: com os argumentos, o carimbo segue com os 8 blocos (títulos de hoje) e o `save --check` passa.
        r = ca01_state()
        self.assertTrue(r["stamp"])
        blocks = load_any(r["stamp"]).get("blocks")
        self.assertEqual(len(blocks or []), 8, "o carimbo deveria ter os 8 blocos")
        self.assertEqual([b.get("title") for b in blocks[:5]], list(TITLES))
        self.assertEqual(r["check"][0], 0, r["check"][1] + r["check"][2])
        self.assertEqual(len(re.findall(r"^## [1-8]\. ", r["load"][1], re.M)), 8, "load sem os 8 blocos")

    def test_ca01_controle_save_sem_argumentos_igual_a_hoje(self):
        # controle (edge case): save sem argumentos = hoje (nenhum campo novo no carimbo); carimbo antigo no `load`
        # mostra só os 8 blocos, sem erro; `save --check` passa.
        root, _ = fresh_python("ca01-sem-args")
        before = stamps(root)
        code, out, err = ses(root, "save")
        self.assertEqual(code, 0, out + err)
        p = new_stamp(root, before)
        self.assertTrue(p, "save sem argumentos deveria gravar o carimbo")
        self.assertEqual(sorted(load_any(p).keys()), STAMP_KEYS_TODAY, "o save sem argumentos ganhou campo novo")
        code, out, err = ses(root, "load")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(re.findall(r"^## [1-8]\. ", out, re.M)), 8)
        self.assertEqual(ses(root, "save", "--check")[0], 0)


# ================================================================================================ CA-02
def ca02_checkpoint(tag):
    """alvo Python em árvore com mandato M5 ATIVO (runtime .swarm/.engine/autonomy.json — ver ESPEC: `cs-state
    autonomy start` recusa na árvore) e uma task levada pela M2 até ACCEPTED (o after_commit dispara o checkpoint)."""
    root, spr = fresh_python(tag)
    fea = new_id(root, "feature", "--title", "Desconto da Ana", "--accept-cmd", ACEITE_AC, "--sprint", spr)
    st_ok(root, "start", fea)
    t = new_id(root, "task", "--type", "US", "--agent", AG, "--title", "Tarefa da Ana", "--allowed-path",
               "src/billing/coupons.py", "--verify-cmd", VERIFY, "--feature", fea, *(HIST + ["--criterion", C1]))
    import time
    mandate = {"state": "ACTIVE", "mode": "autonomo", "target": fea, "spec": None, "acceptance": [ACEITE_AC],
               "class": "pequena", "budget": {"tasks": 5, "attempts": 2}, "started_ts": time.time(),
               "approved_by": "Ana", "counters": {"stop_blocks": 0, "noprogress": 0, "last_event_count": 0},
               "spent": {"usd": 0.0}, "escalation": None}
    with open(os.path.join(root, SD, ".engine", "autonomy.json"), "w", encoding="utf-8") as f:
        json.dump(mandate, f)
    out = st_ok(root, "start", t)
    m = re.search(r"model[= ]'?(\w+)", out)
    before = stamps(root)
    st_ok(root, "dispatch", t, "--manual", "--model", m.group(1) if m else "sonnet")
    with open(os.path.join(root, "src/billing/coupons.py"), "a", encoding="utf-8") as f:
        f.write("# entrega da Ana\n")
    st_ok(root, "submit", t, "--files-changed", "src/billing/coupons.py", "--check", "unittest: OK", "--risk",
          "nenhum", "--handoff-notes", "ok")
    st_ok(root, "verify", t)
    st_ok(root, "review", t, "--by", "revisor", "--verdict", "PASS", "--findings", "conferido pela Ana")
    acc = st(root, "accept", t)
    return {"root": root, "task": t, "accept": acc, "before": before}


class TestCA02(Base):
    """commit e checkpoint da árvore não se perdem."""

    def test_ca02_commit_leva_so_o_carimbo_novo(self):
        root, _ = fresh_python("ca02-commit")
        write(root, "src/billing/pix.py", "X = 2  # sujeira da Ana, fora do save\n")
        head0 = git(root, "rev-parse", "HEAD").strip()
        before = stamps(root)
        code, out, err = ses(root, "save", "--did", "FEZ-ANA", "--next", "PROX-ANA", "--commit")
        self.assertEqual(code, 0, out + err)
        p = new_stamp(root, before)
        self.assertTrue(p, "save --commit deveria gravar o carimbo")
        head1 = git(root, "rev-parse", "HEAD").strip()
        self.assertNotEqual(head1, head0, "save --commit na árvore não commitou nada")
        files = [x for x in git(root, "show", "--name-only", "--format=", "HEAD").splitlines() if x.strip()]
        self.assertEqual(files, [os.path.relpath(p, root)], "o commit deveria levar SÓ o carimbo novo")
        self.assertIn("src/billing/pix.py", git(root, "status", "--porcelain"), "a sujeira alheia foi commitada")

    def test_ca02_checkpoint_grava_carimbo_da_arvore(self):
        r = ca02_checkpoint("ca02-ckpt")
        self.assertEqual(r["accept"][0], 0, r["accept"][1] + r["accept"][2])
        p = new_stamp(r["root"], r["before"])
        self.assertTrue(p, "o checkpoint (accept com mandato ativo) deveria gravar um carimbo em .swarm/state/sessoes/")
        txt = read_text(p)
        self.assertTrue("ACCEPTED" in txt and r["task"] in txt,
                        "o carimbo do checkpoint deveria guardar o did do checkpoint (delegação %s… ACCEPTED)" % r["task"])
        code, out, err = ses(r["root"], "load")
        head = head_of_load(out) or ""
        self.assertTrue("ACCEPTED" in head and r["task"] in head,
                        "o load deveria mostrar o did do checkpoint antes dos 8 blocos: %r" % head[:300])

    def test_ca02_checkpoint_nao_grava_resume_do_board_plano(self):
        r = ca02_checkpoint("ca02-resume")
        self.assertEqual(r["accept"][0], 0, r["accept"][1] + r["accept"][2])
        p = os.path.join(r["root"], SESSAO, "resume.json5")
        self.assertFalse(os.path.exists(p), "no modo árvore o checkpoint não pode gravar .swarm/trabalho/sessao/resume.json5")

    def test_ca02_controle_save_sem_commit_nao_commita(self):
        # controle: sem --commit o HEAD não anda (a sonda do commit mede o --commit, não o save).
        root, _ = fresh_python("ca02-sem-commit")
        head0 = git(root, "rev-parse", "HEAD").strip()
        code, out, err = ses(root, "save", "--did", "FEZ-ANA", "--next", "PROX-ANA")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(git(root, "rev-parse", "HEAD").strip(), head0)

    def test_ca02_controle_board_plano_checkpoint_grava_resume(self):
        # controle (RNF-02): no board plano o checkpoint do M5 segue gravando .swarm/session/resume.json5 com o did.
        root = fresh_flat("ca02-plano")
        for argv in (["session", "start", "--request", "desconto da Ana"],
                     ["session", "triage", "--class", "pequena", "--why", "oráculo"], ["session", "plan"],
                     ["autonomy", "start", "--feature", "FEAT-1", "--budget", "tasks=5,attempts=2,minutes=60",
                      "--class", "pequena"],
                     ["add", "task", "--story", "US-1", "--agent", AG, "--title", "desconto", "--goal",
                      "desconto porque FEAT-1 exige", "--allowed-path", "src/billing/discount.py", "--verify-cmd",
                      "python3 -m unittest tests.test_billing", "--ac",
                      "AC-1|Dado pedido Quando aplico Então desconta|verification_command", "--ref",
                      "src/billing/total.py:1", "--in", "desconto", "--out", "tax: outra", "--wave", "1", "--ready"],
                     ["session", "execute"]):
            flat_ok(root, *argv)
        out = flat_ok(root, "dispatch", "--task", "T-1", "--manual", "--model", "sonnet")
        write(root, "src/billing/discount.py", "RATE = 1\n")
        flat_ok(root, "submit", "--task", "T-1", "--files-changed", "src/billing/discount.py", "--check",
                "unittest: OK", "--risk", "nenhum", "--handoff-notes", "ok")
        flat_ok(root, "verify", "--task", "T-1")
        flat_ok(root, "review", "--task", "T-1", "--by", "reviewer", "--verdict", "PASS", "--findings", "ok")
        flat_ok(root, "accept", "--task", "T-1")
        p = os.path.join(root, SESSAO, "resume.json5")
        self.assertTrue(os.path.isfile(p), "board plano: o checkpoint deveria gravar resume.json5")
        txt = read_text(p)
        self.assertIn("ACCEPTED", txt)
        self.assertIn("T-1", txt)


# ================================================================================================ CA-03
def lessons_file(root, agent=AG):
    return os.path.join(root, _state_memory(root), "agents", agent + ".json5")


def ca03_base():
    """alvo em árvore com 5 lições do dev-billing (cs-mem correct). Construído 1 vez."""
    if "ca03" not in _TMP:
        root, _ = fresh_python("ca03-base")
        ids = []
        for i in range(5):
            out = mem_ok(root, "correct", "--agent", AG, "--wrong", "errou %d da Ana" % i, "--right", "certo %d" % i,
                         "--why", "porque %d" % i)
            ids.append(json.loads(out.strip().splitlines()[-1])["id"])
        n = len(load_any(lessons_file(root)).get("lessons") or [])
        if n != 5:
            raise AssertionError("fixture: esperava 5 lições, há %d" % n)
        _TMP["ca03"] = (root, ids)
    return _TMP["ca03"]


def corrupt(path, how="truncado"):
    data = read_bytes(path)
    with open(path, "wb") as f:
        f.write(b"" if how == "vazio" else data[: len(data) // 2])
    return read_bytes(path)


def strict_problems(code, out, before, after, fname):
    P = []
    if code != 1:
        P.append("RC %d (esperado 1)" % code)
    if fname not in out:
        P.append("a saída não nomeia o arquivo %s" % fname)
    if not PARSE_RX.search(out):
        P.append("a saída não traz o erro de parse")
    if after != before:
        P.append("o arquivo foi REGRAVADO (%d → %d bytes)" % (len(before), len(after)))
    if P:
        P.append("saída: %s" % out.strip()[-300:])
    return P


class TestCA03(Base):
    """lição ilegível nunca vira lista vazia: todo comando do cs-mem que lê/escreve as lições do agente recusa."""

    def _run_on_corrupt(self, args_fn, how="truncado"):
        src, ids = ca03_base()
        root = clone(src, "t-" + _uniq("ca03"))
        p = lessons_file(root)
        before = corrupt(p, how)
        code, out, err = mem(root, *args_fn(ids))
        return strict_problems(code, out + err, before, read_bytes(p), os.path.basename(p))

    def test_ca03_correct_com_arquivo_truncado(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["correct", "--agent", AG, "--wrong", "errou 6",
                                                           "--right", "certo 6", "--why", "porque 6"]), [])

    def test_ca03_correct_com_arquivo_vazio_0_bytes(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["correct", "--agent", AG, "--wrong", "errou 7",
                                                           "--right", "certo 7", "--why", "porque 7"], "vazio"), [])

    def test_ca03_add(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["add", "--agent", AG, "--rule", "regra nova da Ana",
                                                           "--why", "porque sim"]), [])

    def test_ca03_retract(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["retract", ids[0], "--agent", AG, "--reason",
                                                           "a Ana retratou"]), [])

    def test_ca03_archive(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["archive"]), [])

    def test_ca03_check(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["check", "--agent", AG, "--files", "src/billing/total.py",
                                                           "--no-run"]), [])

    def test_ca03_revalidate(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["revalidate"]), [])

    def test_ca03_inject(self):
        self.assertEqual(self._run_on_corrupt(lambda ids: ["inject", "--agent", AG]), [])

    def test_ca03_controle_arquivo_ausente_e_lista_vazia(self):
        # controle: agente SEM arquivo de lições = lista vazia (inject sai 0; correct cria o arquivo com 1 lição).
        src, _ = ca03_base()
        root = clone(src, "t-" + _uniq("ca03-ausente"))
        p = lessons_file(root, AG2)
        self.assertFalse(os.path.exists(p))
        code, out, err = mem(root, "inject", "--agent", AG2)
        self.assertEqual(code, 0, out + err)
        code, out, err = mem(root, "correct", "--agent", AG2, "--wrong", "errou da Ana", "--right", "certo",
                             "--why", "porque")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(len(load_any(p).get("lessons") or []), 1)

    def test_ca03_controle_arquivo_valido_ganha_a_licao(self):
        # controle (anti-vácuo da sonda): arquivo íntegro → correct sai 0 e as 5 lições viram 6.
        src, _ = ca03_base()
        root = clone(src, "t-" + _uniq("ca03-valido"))
        code, out, err = mem(root, "correct", "--agent", AG, "--wrong", "errou 8", "--right", "certo 8", "--why", "p")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(len(load_any(lessons_file(root)).get("lessons") or []), 6)


# ================================================================================================ CA-04
PROMO_RULE = "nunca usar float para dinheiro da Ana"


def promotions_file(root):
    return os.path.join(root, _state_memory(root), "promotions.json5")


def ca04_base():
    """alvo em árvore com 1 lição PROMOVIDA (cs-mem add --promote) e promotions.json5 válido."""
    if "ca04" not in _TMP:
        root, _ = fresh_python("ca04-base")
        out = mem_ok(root, "add", "--agent", AG, "--rule", PROMO_RULE, "--why", "arredonda errado", "--promote")
        lid = json.loads(out.strip().splitlines()[-1])["id"]
        mem_ok(root, "correct", "--agent", AG, "--wrong", "errou da Ana", "--right", "certo", "--why", "porque")
        items = load_any(promotions_file(root)).get("promotions") or []
        if not any(x.get("lesson") == lid for x in items):
            raise AssertionError("fixture: a lição promovida deveria estar em promotions.json5")
        _TMP["ca04"] = (root, lid)
    return _TMP["ca04"]


class TestCA04(Base):
    """promotions.json5 ilegível: registrar, atualizar (reincidência) ou descartar promoção recusa sem regravar."""

    def _run_on_corrupt(self, args_fn):
        src, lid = ca04_base()
        root = clone(src, "t-" + _uniq("ca04"))
        p = promotions_file(root)
        before = corrupt(p)
        lessons0 = read_bytes(lessons_file(root))
        code, out, err = mem(root, *args_fn(lid))
        P = strict_problems(code, out + err, before, read_bytes(p), os.path.basename(p))
        if read_bytes(lessons_file(root)) != lessons0:
            P.append("RNF-04: a recusa regravou o arquivo de lições")
        return P

    def test_ca04_registrar_promocao(self):
        self.assertEqual(self._run_on_corrupt(lambda lid: ["add", "--agent", AG, "--rule", "regra nova da Ana para o "
                                                           "frete", "--why", "porque", "--promote"]), [])

    def test_ca04_reincidencia_atualiza_a_proposta(self):
        self.assertEqual(self._run_on_corrupt(lambda lid: ["add", "--agent", AG, "--rule", PROMO_RULE, "--why",
                                                           "arredonda errado"]), [])

    def test_ca04_descartar_promocao(self):
        self.assertEqual(self._run_on_corrupt(lambda lid: ["retract", lid, "--agent", AG, "--reason",
                                                           "a Ana retratou"]), [])

    def test_ca04_controle_promocoes_validas(self):
        # controle (anti-vácuo): com promotions.json5 íntegro, registrar sai 0 e a proposta nova entra no arquivo.
        src, _ = ca04_base()
        root = clone(src, "t-" + _uniq("ca04-valido"))
        out = mem_ok(root, "add", "--agent", AG, "--rule", "regra nova da Ana para o frete", "--why", "porque",
                     "--promote")
        lid = json.loads(out.strip().splitlines()[-1])["id"]
        items = load_any(promotions_file(root)).get("promotions") or []
        self.assertTrue(any(x.get("lesson") == lid for x in items))


# ================================================================================================ CA-05
REVIEW_FAIL = "cupom da Ana aplicado depois do frete dobra o desconto em src/billing/coupons.py:1"


def ca05_state():
    """alvo em árvore: task com review FAIL → reject → retry → … → ACCEPTED → close (commitado)."""
    if "ca05" not in _TMP:
        root, spr = fresh_python("ca05")
        fea = new_id(root, "feature", "--title", "Desconto da Ana", "--accept-cmd", ACEITE_AC, "--sprint", spr)
        st_ok(root, "start", fea)
        t = new_id(root, "task", "--type", "US", "--agent", AG, "--title", "Tarefa da Ana", "--allowed-path",
                   "src/billing/coupons.py", "--verify-cmd", VERIFY, "--feature", fea, *(HIST + ["--criterion", C1]))
        out = st_ok(root, "start", t)
        for attempt, verdict in ((1, "FAIL"), (2, "PASS")):
            m = re.search(r"model[= ]'?(\w+)", out)
            st_ok(root, "dispatch", t, "--manual", "--model", m.group(1) if m else "sonnet")
            with open(os.path.join(root, "src/billing/coupons.py"), "a", encoding="utf-8") as f:
                f.write("# tentativa %d da Ana\n" % attempt)
            st_ok(root, "submit", t, "--files-changed", "src/billing/coupons.py", "--check", "unittest: OK",
                  "--risk", "nenhum", "--handoff-notes", "ok")
            st_ok(root, "verify", t)
            st_ok(root, "review", t, "--by", "revisor", "--verdict", verdict, "--findings",
                  REVIEW_FAIL if verdict == "FAIL" else "conferido")
            if verdict == "FAIL":
                st_ok(root, "reject", t, "--reason", "cupom da Ana aplicado depois do frete")
                out = st_ok(root, "retry", t, "--decision", "aplicar antes do frete")
        st_ok(root, "accept", t)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "entrega da Ana")
        st_ok(root, "close", t, "--summary", "entregue pela Ana")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "close")
        _TMP["ca05"] = (root, t)
    return _TMP["ca05"]


def consolidate(root, runner=mem):
    code, out, err = runner(root, "consolidate")
    try:
        data = json.loads(out)
    except ValueError:
        data = None
    return code, data, out + err


class TestCA05(Base):
    """consolidate lê a árvore (.swarm/events.jsonl + tasks da projeção)."""

    def test_ca05_consolidate_aprende_a_licao_da_task_rejeitada(self):
        src, _ = ca05_state()
        root = clone(src, "t-" + _uniq("ca05-licao"))
        code, data, out = consolidate(root)
        self.assertEqual(code, 0, out)
        self.assertGreaterEqual((data or {}).get("lessons_added", 0), 1,
                                "a lição da task rejeitada deveria entrar no conhecimento: %s" % out.strip())

    def test_ca05_backfill_le_o_log_da_arvore(self):
        src, _ = ca05_state()
        root = clone(src, "t-" + _uniq("ca05-backfill"))
        os.remove(os.path.join(root, MEMORIA, "episodes.jsonl"))
        code, data, out = consolidate(root)
        self.assertEqual(code, 0, out)
        self.assertGreater((data or {}).get("episodes_backfilled", 0), 0,
                           "sem episodes.jsonl, o backfill deveria reconstruir episódios do log da árvore: %s"
                           % out.strip())

    def test_ca05_controle_premissa_da_arvore(self):
        # controle (anti-vácuo): o log da árvore TEM a review FAIL com achado; os caminhos do board plano não existem.
        src, t = ca05_state()
        evs = read_text(os.path.join(src, EVENTS))
        self.assertIn(REVIEW_FAIL, evs)
        self.assertFalse(os.path.exists(os.path.join(src, ZONE_DIRS["state"], "board.json5")))
        self.assertFalse(os.path.exists(os.path.join(src, ZONE_DIRS["state"], "events.jsonl")))

    def test_ca05_controle_log_vazio_zero_sem_erro(self):
        # edge case: `.swarm/events.jsonl` vazio → zero, sem erro.
        root, _ = fresh_python("ca05-vazio")
        with open(os.path.join(root, EVENTS), "wb"):
            pass
        code, data, out = consolidate(root)
        self.assertEqual(code, 0, out)
        self.assertEqual(data, {"episodes_backfilled": 0, "lessons_added": 0, "promoted": 0}, out)

    def test_ca05_controle_board_plano_igual_a_hoje(self):
        # controle (RNF-02): no board plano, a mesma história (review FAIL → reject → retry → accept) dá o resultado
        # medido no HEAD: {episodes_backfilled 0, lessons_added 1, promoted 0}.
        root = fresh_flat("ca05-plano")
        for argv in (["session", "start", "--request", "desconto da Ana"],
                     ["session", "triage", "--class", "pequena", "--why", "oráculo"], ["session", "plan"],
                     ["add", "task", "--story", "US-1", "--agent", AG, "--title", "desconto", "--goal",
                      "desconto porque FEAT-1 exige", "--allowed-path", "src/billing/discount.py", "--verify-cmd",
                      "python3 -m unittest tests.test_billing", "--ac",
                      "AC-1|Dado pedido Quando aplico Então desconta|verification_command", "--ref",
                      "src/billing/total.py:1", "--in", "desconto", "--out", "tax: outra", "--wave", "1", "--ready"],
                     ["session", "execute"]):
            flat_ok(root, *argv)
        model = "sonnet"
        for attempt, verdict in ((1, "FAIL"), (2, "PASS")):
            flat_ok(root, "dispatch", "--task", "T-1", "--manual", "--model", model)
            write(root, "src/billing/discount.py", "RATE = %d\n" % attempt)
            flat_ok(root, "submit", "--task", "T-1", "--files-changed", "src/billing/discount.py", "--check",
                    "unittest: OK", "--risk", "nenhum", "--handoff-notes", "ok")
            flat_ok(root, "verify", "--task", "T-1")
            flat_ok(root, "review", "--task", "T-1", "--by", "reviewer", "--verdict", verdict, "--findings",
                    REVIEW_FAIL if verdict == "FAIL" else "ok")
            if verdict == "FAIL":
                flat_ok(root, "reject", "--task", "T-1", "--reason", "cupom da Ana aplicado depois do frete")
                out = flat_ok(root, "retry", "--task", "T-1", "--decision", "aplicar antes do frete")
                m = re.search(r"model='(\w+)'", out)
                model = m.group(1) if m else model
        flat_ok(root, "accept", "--task", "T-1")
        code, data, out = consolidate(root, flat_mem)
        self.assertEqual(code, 0, out)
        self.assertEqual(data, {"episodes_backfilled": 0, "lessons_added": 1, "promoted": 0}, out)


# ================================================================================================ CA-06
class TestCA06(Base):
    """teste que não roda nunca conta como vermelho (BUG e FIX, árvore e board plano)."""

    # ---------------- árvore (alvo Python; dotnet falso no PATH)
    def test_ca06_arvore_bug_id_sem_runner_recusa(self):
        root, spr = fresh_python("ca06-sem-runner")
        r = dor(root, bug_args("TotalNuncaNegativo", spr))
        self.assertEqual(refusal_problems(r, WHY_UNRESOLVED, "o id não resolve"), [])

    def test_ca06_arvore_bug_programa_ausente_127_recusa(self):
        root, spr = fresh_python("ca06-127")
        r = dor(root, bug_args("cmd:programa-inexistente-da-ana --rode", spr))
        self.assertEqual(refusal_problems(r, WHY_127, "programa não encontrado / exit 127"), [])

    def test_ca06_arvore_bug_nao_executavel_126_recusa(self):
        root, spr = fresh_python("ca06-126")
        write(root, "scripts/repro-da-ana.sh", "#!/bin/sh\nexit 1\n")
        os.chmod(os.path.join(root, "scripts/repro-da-ana.sh"), 0o644)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "repro sem permissão de execução")
        r = dor(root, bug_args("cmd:./scripts/repro-da-ana.sh", spr))
        self.assertEqual(refusal_problems(r, WHY_126, "não executável / exit 126"), [])

    def test_ca06_arvore_bug_nenhum_caso_executado_recusa(self):
        root, spr = fresh_python("ca06-nenhum")
        fk = fake_dotnet("nenhum")
        r = dor(root, bug_args("cmd:dotnet test --filter FullyQualifiedName~" + NET_ID, spr), fake=fk)
        P = refusal_problems(r, WHY_NONE, "nenhum caso de teste executado", no_pass_claim=True)
        if not test_calls(dotnet_calls(fk)):
            P.append("o dotnet (falso) nem foi chamado")
        self.assertEqual(P, [])

    def test_ca06_arvore_fix_roda_o_proving_test(self):
        root, spr = fresh_python("ca06-fix")
        bug = new_id(root, *bug_args("tests.test_red", spr))
        P = []
        fk = fake_dotnet("nenhum")
        for name, pt, why, txt, path in (
                ("sem runner", "TotalNuncaNegativo", WHY_UNRESOLVED, "o id não resolve",
                 "src/billing/frete.py"),
                ("127", "cmd:programa-inexistente-da-ana", WHY_127, "programa não encontrado", "src/billing/taxa.py"),
                ("nenhum caso", "cmd:dotnet test --filter FullyQualifiedName~" + NET_ID, WHY_NONE, "nenhum caso",
                 "src/billing/nota.py")):
            r = dor(root, fix_args(bug, pt, spr, path=path), fake=fk)
            P += ["FIX %s: %s" % (name, x) for x in refusal_problems(r, why, txt, no_pass_claim=True)]
        self.assertEqual(P, [])

    def test_ca06_controle_arvore_bug_vermelho_de_verdade_aceito(self):
        # controle (RNF-02): teste Python vermelho de verdade e `cmd:` com dotnet (falso) vermelho seguem aceitos.
        root, spr = fresh_python("ca06-vermelho")
        r = dor(root, bug_args("tests.test_red", spr))
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"])
        fk = fake_dotnet("vermelho")
        r = dor(root, bug_args("cmd:dotnet test --filter FullyQualifiedName~" + NET_ID, spr, path="src/billing/pix.py"),
                fake=fk)
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"])
        self.assertTrue(has_filter(dotnet_calls(fk), NET_ID))

    def test_ca06_controle_arvore_bug_verde_recusa_por_passar(self):
        # controle (anti-vácuo: o DoR RODA o teste): teste verde → recusa "já passa".
        root, spr = fresh_python("ca06-verde")
        r = dor(root, bug_args("tests.test_ok", spr))
        self.assertEqual(r["code"], 1, r["out"])
        self.assertRegex(r["out"], PASSES_RX)

    def test_ca06_controle_arvore_fix_com_teste_que_roda_aceito(self):
        # controle: FIX cujo --proving-test executa (vermelho antes da correção) segue aceito.
        root, spr = fresh_python("ca06-fix-ok")
        bug = new_id(root, *bug_args("tests.test_red", spr))
        r = dor(root, fix_args(bug, "tests.test_red", spr))
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"])

    # ---------------- board plano
    def test_ca06_plano_bug_recusa_com_motivo_e_formatos(self):
        P = []
        fk = fake_dotnet("nenhum")
        for name, ft, why, txt, kw in (
                ("sem runner", "TotalNuncaNegativo", WHY_UNRESOLVED, "o id não resolve", {}),
                ("127", "cmd:programa-inexistente-da-ana --rode", WHY_127, "programa não encontrado", {}),
                ("126", "cmd:./scripts/repro-da-ana.sh", WHY_126, "não executável", {}),
                ("nenhum caso", "cmd:dotnet test --filter FullyQualifiedName~" + NET_ID, WHY_NONE, "nenhum caso",
                 {"no_pass_claim": True})):
            root = fresh_flat("ca06-plano")
            write(root, "scripts/repro-da-ana.sh", "#!/bin/sh\nexit 1\n")
            os.chmod(os.path.join(root, "scripts/repro-da-ana.sh"), 0o644)
            r = flat_story(root, "bug", ft, fake=fk)
            P += ["BUG %s: %s" % (name, x) for x in refusal_problems(r, why, txt, **kw)]
        self.assertEqual(P, [])

    def test_ca06_plano_fix_roda_o_proving_test(self):
        P = []
        fk = fake_dotnet("nenhum")
        for name, pt, why, txt in (
                ("sem runner", "TotalNuncaNegativo", WHY_UNRESOLVED, "o id não resolve"),
                ("127", "cmd:programa-inexistente-da-ana", WHY_127, "programa não encontrado"),
                ("nenhum caso", "cmd:dotnet test --filter FullyQualifiedName~" + NET_ID, WHY_NONE, "nenhum caso")):
            root = fresh_flat("ca06-plano-fix")
            b = flat_story(root, "bug", "accept.test_accept")
            if b["code"] != 0:
                raise AssertionError("fixture: BUG vermelho do board plano deveria ficar READY: %s" % b["out"])
            r = flat_story(root, "fix", pt, fixes=b["id"], fake=fk)
            P += ["FIX %s: %s" % (name, x) for x in refusal_problems(r, why, txt, no_pass_claim=True)]
        self.assertEqual(P, [])

    def test_ca06_controle_plano_bug_e_fix_vermelhos_aceitos(self):
        # controle (RNF-02): no board plano, BUG com teste vermelho de verdade e FIX que o cita seguem READY.
        root = fresh_flat("ca06-plano-ok")
        b = flat_story(root, "bug", "accept.test_accept")
        self.assertEqual(b["code"], 0, b["out"])
        f = flat_story(root, "fix", "accept.test_accept", fixes=b["id"])
        self.assertEqual(f["code"], 0, f["out"])
        g = flat_story(root, "bug", "tests.test_billing")
        self.assertEqual(g["code"], 1, "BUG com teste verde deveria recusar (não reproduz): %s" % g["out"])


# ================================================================================================ CA-07
class TestCA07(Base):
    """id pontilhado num alvo .NET roda `dotnet test --filter FullyQualifiedName~<id>`; Python e `cmd:` como hoje."""

    def _net_bug(self, tag, modo, old_config=False):
        root, spr = fresh_dotnet(tag)
        if old_config:
            set_old_runners(root)
        fk = fake_dotnet(modo) if modo else None
        r = dor(root, bug_args(NET_ID, spr, path="src/billing/Discount.cs", verify="true"), fake=fk)
        return r, (dotnet_calls(fk) if fk else [])

    def test_ca07_dor_id_pontilhado_roda_dotnet_test_filter(self):
        r, calls = self._net_bug("ca07-vermelho", "vermelho")
        P = []
        if not has_filter(calls, NET_ID):
            P.append("o DoR não chamou `dotnet test --filter FullyQualifiedName~%s` (chamadas: %s)" % (NET_ID, calls))
        if (r["stage"], r["code"]) != ("start", 0):
            P.append("teste .NET vermelho deveria ser aceito: %s %s %s" % (r["stage"], r["code"], r["out"][-300:]))
        self.assertEqual(P, [])

    def test_ca07_config_json5_antigo_tambem_roda_dotnet(self):
        r, calls = self._net_bug("ca07-config-antigo", "vermelho", old_config=True)
        self.assertTrue(has_filter(calls, NET_ID), "com o config.json5 da 0.16.0 o id pontilhado num alvo .NET "
                                                   "deveria rodar o dotnet (chamadas: %s)" % calls)
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"][-400:])

    def test_ca07_dor_teste_net_verde_recusa_por_passar(self):
        r, calls = self._net_bug("ca07-verde", "verde")
        self.assertTrue(has_filter(calls, NET_ID), "chamadas: %s" % calls)
        self.assertEqual(r["code"], 1, "teste .NET verde: o BUG não reproduz → recusa: %s" % r["out"][-300:])
        self.assertRegex(r["out"], PASSES_RX)

    def test_ca07_dor_nenhum_caso_recusa(self):
        r, calls = self._net_bug("ca07-nenhum", "nenhum")
        P = []
        if not has_filter(calls, NET_ID):
            P.append("o DoR não chamou o dotnet test com o filtro (chamadas: %s)" % calls)
        P += refusal_problems(r, WHY_NONE, "nenhum caso executado", no_pass_claim=True)
        self.assertEqual(P, [])

    def test_ca07_dotnet_ausente_recusa_nunca_vermelho(self):
        r, _ = self._net_bug("ca07-ausente", None)
        P = refusal_problems(r, re.compile(r"dotnet"), "programa dotnet não encontrado")
        self.assertEqual(P, [])

    def test_ca07_verify_test_id_roda_dotnet(self):
        # verify: o critério da US com id pontilhado vira `test:<id>` na M2; o verify roda o dotnet com o filtro.
        root, spr = fresh_dotnet("ca07-verify")
        fk = fake_dotnet("verde")
        fea = new_id(root, "feature", "--title", "Desconto da Ana", "--accept-cmd", "false", "--sprint", spr, fake=fk)
        st_ok(root, "start", fea, fake=fk)
        t = new_id(root, "task", "--type", "US", "--agent", AG, "--title", "Tarefa da Ana", "--allowed-path",
                   "src/billing/Frete.cs", "--verify-cmd", "true", "--feature", fea, *HIST,
                   "--criterion", "AC-1|Dado pedido Quando aplico Então desconta|" + NET_ID, fake=fk)
        out = st_ok(root, "start", t, fake=fk)
        m = re.search(r"model[= ]'?(\w+)", out)
        st_ok(root, "dispatch", t, "--manual", "--model", m.group(1) if m else "sonnet", fake=fk)
        with open(os.path.join(root, "src/billing/Frete.cs"), "a", encoding="utf-8") as f:
            f.write("// entrega da Ana\n")
        st_ok(root, "submit", t, "--files-changed", "src/billing/Frete.cs", "--check", "dotnet test: OK", "--risk",
              "nenhum", "--handoff-notes", "ok", fake=fk)
        code, out, err = st(root, "verify", t, fake=fk)
        calls = dotnet_calls(fk)
        self.assertTrue(has_filter(calls, NET_ID), "o verify (test:<id>) deveria rodar `dotnet test --filter "
                                                   "FullyQualifiedName~%s` (chamadas: %s)\n%s" % (NET_ID, calls,
                                                                                                  (out + err)[-600:]))
        self.assertIn("verify PASS", out + err)

    def test_ca07_duas_stacks_id_pontilhado_pede_cmd(self):
        root, spr = both_stacks("ca07-duas")
        marker = os.path.join(_base_tmp(), _uniq("espia") + ".txt")
        write(root, "tests/test_espia.py", spy_test(marker, red=True))
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "espia")
        fk = fake_dotnet("vermelho")
        r = dor(root, bug_args("tests.test_espia", spr), fake=fk)
        P = refusal_problems(r, FMT_CMD, "id pontilhado ambíguo: use cmd:", formats=False)
        if os.path.exists(marker):
            P.append("rodou o unittest com o id ambíguo")
        if test_calls(dotnet_calls(fk)):
            P.append("rodou o dotnet com o id ambíguo")
        self.assertEqual(P, [])

    def test_ca07_controle_alvo_python_id_pontilhado_e_unittest(self):
        # controle (RNF-02): alvo Python — o id pontilhado roda `python3 -m unittest <id>` (espião registra), o dotnet
        # nunca é chamado e o vermelho é aceito.
        root, spr = fresh_python("ca07-python")
        marker = os.path.join(_base_tmp(), _uniq("espia") + ".txt")
        write(root, "tests/test_espia.py", spy_test(marker, red=True))
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "espia")
        fk = fake_dotnet("verde")
        r = dor(root, bug_args("tests.test_espia", spr), fake=fk)
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"])
        self.assertTrue(os.path.exists(marker), "o unittest do id pontilhado não rodou")
        self.assertEqual(test_calls(dotnet_calls(fk)), [])

    def test_ca07_controle_cmd_explicito_vence(self):
        # controle: `cmd:` explícito vence sempre — alvo .NET (dotnet test do cmd, vermelho → aceito) e duas stacks.
        root, spr = fresh_dotnet("ca07-cmd")
        fk = fake_dotnet("vermelho")
        r = dor(root, bug_args("cmd:dotnet test --filter FullyQualifiedName~" + NET_ID, spr,
                               path="src/billing/Discount.cs", verify="true"), fake=fk)
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"])
        self.assertTrue(has_filter(dotnet_calls(fk), NET_ID))
        root, spr = both_stacks("ca07-cmd-duas")
        r = dor(root, bug_args("cmd:python3 -m unittest tests.test_red", spr))
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"])

    def test_ca07_controle_dotnet_falso_e_sonda(self):
        # calibração: o dotnet falso responde os 3 modos e registra; a sonda do filtro casa o bom e reprova o vazio.
        for modo, want in (("vermelho", 1), ("nenhum", 0), ("verde", 0)):
            fk = fake_dotnet(modo)
            code, out, err = _run(["dotnet", "test", "--filter", "FullyQualifiedName~" + NET_ID], _base_tmp(), fake=fk)
            self.assertEqual(code, want, out + err)
            self.assertTrue(has_filter(dotnet_calls(fk), NET_ID))
            if modo == "nenhum":
                self.assertRegex(out, WHY_NONE)
        self.assertFalse(has_filter([], NET_ID))
        self.assertFalse(has_filter([["test", "--filter", "FullyQualifiedName~Outro"]], NET_ID))
        self.assertTrue(has_filter([["test", "--filter=FullyQualifiedName~" + NET_ID]], NET_ID))
        code, out, err = _run(["sh", "-c", "command -v dotnet || echo AUSENTE"], _base_tmp())
        self.assertIn("AUSENTE", out, "o PATH do oráculo não pode ter o dotnet real (RNF-03)")


# ================================================================================================ CA-08
FORMAT_TEXTS = ["assets/templates/product-process.md", "assets/templates/state/criar-historia.md",
                "assets/templates/state/criar-tarefa.md", "references/harness.md", "docs/02-harness.md",
                "docs/06-referencia-cli.md", "docs/10-arvore-de-estado.md"]
TEST_FLAG = re.compile(r"--reproducao(?![\w-])|--teste(?![\w-])")
EX_PYTEST = re.compile(r"[\w./-]+\.py::\w")
EX_CMD = re.compile(r"cmd:\s?[<\w`'\"]")
EX_NET_ID = re.compile(r"\b[A-Z]\w*(?:\.[A-Za-z_]\w*){3,}\b")
NET_WORD = re.compile(r"\.NET|dotnet")


def format_problems(txt):
    P = []
    if not EX_PYTEST.search(txt):
        P.append("sem exemplo pytest `arq.py::nome`")
    if not EX_CMD.search(txt):
        P.append("sem `cmd:<comando>`")
    if not (EX_NET_ID.search(txt) and NET_WORD.search(txt)):
        P.append("sem exemplo .NET (id pontilhado tipo Contoso.Billing.Tests.X + .NET/dotnet)")
    return P


def session_ref_ok(txt):
    """seção `cs-sessao salvar` da referência da CLI cita árvore + carregar + did/next/blocked/decision."""
    m = re.search(r"#### `cs-sessao salvar`(.*?)(?=\n#### |\n## |\Z)", txt, re.S)
    if not m:
        return False
    sec = m.group(1)
    return bool(re.search(r"árvore", sec) and re.search(r"\bcarregar\b", sec)
                and all(re.search(r"\b%s\b" % w, sec) for w in ("did", "next", "blocked", "decision")))


def text(rel):
    return read_text(os.path.join(SKILL, rel))


class TestCA08(Base):
    """os textos ensinam o formato do test-id que funciona e o save da árvore."""

    def test_ca08_textos_do_test_id_ensinam_os_formatos(self):
        miss = []
        for rel in FORMAT_TEXTS:
            txt = text(rel)
            if TEST_FLAG.search(txt):
                miss += ["%s: %s" % (rel, x) for x in format_problems(txt)]
        self.assertEqual(miss, [], "textos que mostram --reproducao/--teste sem os formatos aceitos")

    def test_ca08_referencia_do_save_na_arvore(self):
        self.assertTrue(session_ref_ok(text("docs/06-referencia-cli.md")),
                        "docs/06-referencia-cli.md (#### `cs-sessao salvar`) deveria dizer que na árvore "
                        "did/next/blocked/decision aparecem no `carregar`")

    def test_ca08_controle_textos_existem_e_sonda_reconhece(self):
        # calibração: os textos existem e mostram as flags; texto bom casa; vazio reprova.
        for rel in FORMAT_TEXTS:
            self.assertTrue(TEST_FLAG.search(text(rel)), "%s não mostra --reproducao/--teste" % rel)
        bom = ("`--reproducao` aceita: pytest `tests/test_x.py::test_total`, unittest `tests.test_billing`, "
               ".NET (alvo com .sln/.csproj, roda `dotnet test --filter`) `Contoso.Billing.Tests.DiscountTests.Total` "
               "ou `cmd:<comando>`.")
        self.assertEqual(format_problems(bom), [])
        self.assertEqual(len(format_problems("")), 3)
        ref = ("#### `cs-sessao salvar`\n\nNa árvore, --did/--next/--blocked/--decision ficam no carimbo e o `carregar` "
               "mostra did, next, blocked e decision antes dos 8 blocos.\n\n#### `cs-sessao carregar`\n")
        self.assertTrue(session_ref_ok(ref))
        self.assertFalse(session_ref_ok("#### `cs-sessao salvar`\n\n#### `cs-sessao carregar`\n"))

    def test_ca08_controle_doctest_de_comandos(self):
        # controle: todo comando citado nos textos parseia na CLI real (doctest da skill sob teste).
        code, out, err = _run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/doctests/tests", "-t", ".",
                               "-p", "test_commands_parse.py"], SKILL)
        self.assertEqual(code, 0, "doctest de comandos: %s" % (out + err)[-3000:])


# ================================================================================================ CA-09
def ca09_state():
    """alvo .NET gerado e trabalhado pela skill 0.16.0 REAL (árvore, sprint, 3 lições), commitado; depois
    `upgrade --apply --include-emitted` pela skill sob teste, e de novo (idempotência)."""
    if "ca09" not in _TMP:
        old = old_skill()
        src = make_target(old, "base-0160")
        spr = new_id(src, "sprint", "--goal", "meta da Ana")
        st_ok(src, "start", spr)
        for i in range(3):
            mem_ok(src, "correct", "--agent", AG, "--wrong", "errou %d da Ana" % i, "--right", "certo %d" % i,
                   "--why", "porque %d" % i)
        git(src, "add", "-A")
        git(src, "commit", "-q", "-m", "arvore da Ana (0.16.0)")
        to_dotnet(src)
        root = clone(src, "ca09-atualizado")
        r = {"src": src, "root": root, "spr": spr,
             "events0": read_bytes(os.path.join(root, _events(root))),
             "lessons0": read_bytes(lessons_file(root)),
             "config0": read_bytes(os.path.join(root, _hd(root), "config.json5"))}
        r["apply"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        _OLD_ROOTS.discard(root)   # o upgrade 0.19.0 (mover-para-zonas) leva o alvo para as zonas
        r["snap1"] = snapshot(root)
        r["apply2"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        r["snap2"] = snapshot(root)
        _TMP["ca09"] = r
    return _TMP["ca09"]


def ca09_work(tag):
    """clone do alvo atualizado, com o config.json5 de ANTES do upgrade (o CA-07 tem de valer sem mudá-lo)."""
    r = ca09_state()
    code, out, err = r["apply"]
    if code != 0:
        raise AssertionError("upgrade --apply no alvo 0.16.0: %s%s" % (out[-2000:], err[-2000:]))
    root = clone(r["root"], "t-" + _uniq(tag))
    with open(os.path.join(root, _hd(root), "config.json5"), "wb") as f:
        f.write(r["config0"])
    return root, r["spr"]


class TestCA09(Base):
    """a versão nova chega aos alvos (migração 0.17.0: harness + emit) sem mexer em events.jsonl e lições."""

    def _applied(self):
        r = ca09_state()
        code, out, err = r["apply"]
        self.assertEqual(code, 0, "upgrade --apply no alvo 0.16.0: %s%s" % (out[-2000:], err[-2000:]))
        return r

    def test_ca09_versao_e_uma_entrada_nova_no_catalogo(self):
        v = read_text(os.path.join(SKILL, "VERSION")).strip()
        self.assertGreater(vtuple(v), OLD_VERSION, "VERSION %s não é maior que a do alvo (0.16.0)" % v)
        cat = load_any(os.path.join(SKILL, "references", "migrations.json5"))
        news = [m for m in cat.get("migrations") or [] if vtuple(m.get("to")) > OLD_VERSION]
        # mudança oficial 01 (iter30): a entrada da iter29 é a `to: "0.17.0"` — UMA, a primeira acima da 0.16.0 —
        # e a cadeia acima dela chega à VERSION; versões seguintes acrescentam entradas sem quebrar este teste.
        tos = [vtuple(m.get("to")) for m in news]
        self.assertEqual(len(tos), len(set(tos)), "entradas repetidas acima da 0.16.0: %s" % [m.get("to") for m in news])
        ent = [m for m in news if vtuple(m.get("to")) == (0, 17, 0)]
        self.assertEqual(len(ent), 1, "o catálogo deveria ter UMA entrada to 0.17.0: %s" % [m.get("to") for m in news])
        self.assertEqual(min(tos), (0, 17, 0), "a 0.17.0 deveria ser a primeira acima da 0.16.0: %s"
                         % [m.get("to") for m in news])
        self.assertEqual(max(tos), vtuple(v), "a última entrada deveria levar à VERSION %s" % v)
        self.assertEqual(vtuple(cat.get("version")), vtuple(v), "version do catálogo ≠ VERSION")
        kinds = [a.get("kind") for a in ent[0].get("actions") or []]
        for k in ("harness", "emit"):
            self.assertIn(k, kinds, "a entrada nova deveria ter a ação %s (tem %s)" % (k, kinds))
        run = read_text(os.path.join(self._applied()["root"], _run_json5(self._applied()["root"])))
        m = re.search(r'skill_version:\s*"([\d.]+)"', run)
        self.assertTrue(m and vtuple(m.group(1)) == vtuple(v), "run.json5 do alvo: %s" % (m and m.group(1)))

    def test_ca09_sessao_da_arvore_no_alvo_atualizado(self):
        root, _ = ca09_work("ca09-sessao")
        code, out, err = ses(root, "save", "--did", "FEZ-ANA-0170", "--next", "PROX-ANA-0170")
        self.assertEqual(code, 0, out + err)
        head = head_of_load(ses(root, "load")[1]) or ""
        self.assertTrue("FEZ-ANA-0170" in head and "PROX-ANA-0170" in head,
                        "depois do upgrade, o load da árvore deveria mostrar did/next: %r" % head[:300])

    def test_ca09_id_pontilhado_net_sem_mudar_o_config(self):
        root, spr = ca09_work("ca09-net")
        fk = fake_dotnet("vermelho")
        r = dor(root, bug_args(NET_ID, spr, path="src/billing/Discount.cs", verify="true"), fake=fk)
        calls = dotnet_calls(fk)
        self.assertTrue(has_filter(calls, NET_ID), "alvo atualizado com o config.json5 de antes: o id pontilhado "
                                                   "deveria rodar o dotnet (chamadas: %s)" % calls)
        self.assertEqual((r["stage"], r["code"]), ("start", 0), r["out"][-400:])

    def test_ca09_textos_emitidos_novos(self):
        r = self._applied()
        miss = []
        for rel in (".claude/skills/criar-tarefa/SKILL.md", ".claude/skills/criar-historia/SKILL.md"):
            p = os.path.join(r["root"], rel)
            if not os.path.isfile(p):
                miss.append("%s ausente" % rel)
                continue
            miss += ["%s: %s" % (rel, x) for x in format_problems(read_text(p))]
        self.assertEqual(miss, [], "os textos emitidos da 0.17.0 deveriam chegar ao alvo pelo upgrade")

    def test_ca09_controle_events_e_licoes_intactos(self):
        r = self._applied()
        self.assertEqual(read_bytes(os.path.join(r["root"], EVENTS)), r["events0"],
                         "o upgrade não pode reescrever events.jsonl")
        self.assertEqual(read_bytes(lessons_file(r["root"])), r["lessons0"],
                         "o upgrade não pode reescrever o arquivo de lições")

    def test_ca09_controle_reaplicar_nao_muda(self):
        r = self._applied()
        self.assertEqual(r["apply2"][0], 0, r["apply2"][1][-1500:] + r["apply2"][2][-1500:])
        self.assertEqual(snap_diff(r["snap1"], r["snap2"]), [], "reaplicar o upgrade mudou arquivos")

    def test_ca09_controle_alvo_0160_nao_roda_dotnet(self):
        # controle (anti-vácuo): no alvo .NET da 0.16.0 (antes do upgrade) o id pontilhado NÃO chama o dotnet.
        r = ca09_state()
        root = clone(r["src"], "t-" + _uniq("ca09-antes"))
        fk = fake_dotnet("vermelho")
        dor(root, bug_args(NET_ID, r["spr"], path="src/billing/Discount.cs", verify="true"), fake=fk)
        self.assertEqual(test_calls(dotnet_calls(fk)), [])
        self.assertEqual(vtuple(read_text(os.path.join(old_skill(), "VERSION"))), OLD_VERSION)


if __name__ == "__main__":
    unittest.main()
