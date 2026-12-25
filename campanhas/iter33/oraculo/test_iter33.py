"""ORÁCULO campanha-iter33 — sondas de histórico só quando a cópia do exame tem histórico (B-111).

Mapa CA → teste e cenários em ESPEC.md (mesma pasta). Tudo pela CLI REAL (`scripts/cs.py --target <alvo> probes
generate|exam-pack|check`). O alvo é o fixture sintético do produto (`scripts/team/tests/synth.py` + `team.derive`),
montado num SUBPROCESSO (nenhum módulo do produto importado neste processo); leitura de json5 também em subprocesso.
CA-05 é inspeção de código (ast) de `scripts/probes/exam.py` e `scripts/probes/generate.py`.

Skill sob teste: $CS_SKILL_DIR, senão a raiz deste projeto (`../../..`). Temporários em tempfile (apagados).
Pessoa nos fixtures: Ana. Python 3.9+, unittest, só stdlib. Rodar (desta pasta): python3 -m unittest -v test_iter33
"""
import ast
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.realpath(os.path.join(HERE, "..", "..", ".."))
SKILL = os.path.realpath(os.environ.get("CS_SKILL_DIR") or PROJECT)
SCRIPTS = os.path.join(SKILL, "scripts")
CS = os.path.join(SCRIPTS, "cs.py")
NOMES = os.path.join(SCRIPTS, "harness", "engine", "nomes.json5")
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="Ana", GIT_AUTHOR_EMAIL="ana@x", GIT_COMMITTER_NAME="Ana",
               GIT_COMMITTER_EMAIL="ana@x", GIT_CONFIG_NOSYSTEM="1", LC_ALL="C")
GIT_ENV.pop("CLAUDE_PROJECT_DIR", None)

_BUILD = r"""
import os, sys
sys.dont_write_bytecode = True
S = sys.argv[1]
sys.path[:0] = [S, os.path.join(S, "team", "tests")]
import synth
from team.derive import derive
r = synth.make_repo()
derive(r)
print(r)
"""
_READ = r"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from cslib import json5io
with open(sys.argv[2], encoding="utf-8") as fh:
    print(json.dumps(json5io.loads(fh.read())))
"""


# ---------------------------------------------------------------- mudança oficial 01-iter35-arvore (D-92, D-102)
# O rastro da fábrica (sondas, painel, etapas, cartões, roteiros, entrevista, derivação, manifesto do emit, cópia do
# exame, cópias de segurança) sai do alvo para a pasta da fábrica: $CS_FABRICA_DIR/<nome>-<hash do caminho real>
# (padrão no HOME). O oráculo aponta CS_FABRICA_DIR para um temporário próprio: o HOME real fica intocado.
_FABRICA = {}


def setUpModule():
    _FABRICA["antes"] = os.environ.get("CS_FABRICA_DIR")
    _FABRICA["dir"] = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter33-fabrica-"))
    os.environ["CS_FABRICA_DIR"] = _FABRICA["dir"]
    GIT_ENV["CS_FABRICA_DIR"] = _FABRICA["dir"]   # GIT_ENV é o env de todo subprocesso


def _fabrica_fim():
    if _FABRICA.get("dir"):
        shutil.rmtree(_FABRICA["dir"], ignore_errors=True)
    if _FABRICA.get("antes") is None:
        os.environ.pop("CS_FABRICA_DIR", None)
    else:
        os.environ["CS_FABRICA_DIR"] = _FABRICA["antes"]
    GIT_ENV.pop("CS_FABRICA_DIR", None)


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
    _fabrica_fim()


def run(args, cwd=None):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=GIT_ENV)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git(cwd, *args, check=True):
    code, out, err = run(["git", "-C", cwd, "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"]
                         + list(args))
    if check and code != 0:
        raise AssertionError("git %s: %s" % (args, err))
    return code, out.strip()


def cs(root, *args):
    return run([sys.executable, CS, "--target", root] + list(args))


def read5(path):
    code, out, err = run([sys.executable, "-c", _READ, SCRIPTS, path])
    if code != 0:
        raise AssertionError("json5 ilegível %s: %s" % (path, err))
    return json.loads(out)


def build_target(tmp):
    env_tmp = dict(GIT_ENV, TMPDIR=tmp)
    p = subprocess.run([sys.executable, "-c", _BUILD, SCRIPTS], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=env_tmp)
    if p.returncode != 0:
        raise AssertionError("fixture: %s" % p.stderr.decode())
    return p.stdout.decode().strip().splitlines()[-1]


def probes_dir(root):
    # mudança oficial 01 (iter35, D-92/D-102): as sondas são rastro da fábrica — moram na pasta da fábrica do alvo
    # ($CS_FABRICA_DIR/<nome>-<hash>/.../sondas), não mais em .swarm/regeneracao/sondas nem em .swarm/probes.
    return na_fabrica(root, "sondas")


def generate(root):
    code, out, err = cs(root, "probes", "generate")
    if code != 0:
        raise AssertionError("probes generate rc=%d: %s%s" % (code, out, err))
    return read5(os.path.join(probes_dir(root), "bank.json5"))


def per_agent(bank):
    n = {}
    for p in bank["probes"]:
        n[p["agent"]] = n.get(p["agent"], 0) + 1
    return n


def history_of(bank):
    return [p for p in bank["probes"] if p.get("type") == "history"]


def git_clean_target(root):
    """Alvo git: .swarm/ ignorada (só no working tree), commit inicial + commit de correção."""
    shutil.rmtree(os.path.join(root, ".git"), ignore_errors=True)
    with open(os.path.join(root, ".gitignore"), "w") as fh:
        fh.write(".swarm/\n")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    with open(os.path.join(root, "src", "billing", "tax.py"), "a") as fh:
        fh.write("# fix rounding\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "fix rounding in tax")


def commit_swarm_path(root, rel, msg="versionou %s"):
    """Versiona `rel` (sob .swarm/) num commit e o tira do índice no commit seguinte: fica SÓ no histórico."""
    full = os.path.join(root, rel)
    created = not os.path.exists(full)
    made = []
    d = os.path.dirname(full)
    while not os.path.isdir(d):
        made.append(d)
        d = os.path.dirname(d)
    if created:
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write("{conteudo: 'da Ana'}\n")
    git(root, "add", "-f", "--", rel)
    git(root, "commit", "-q", "-m", msg % rel)
    git(root, "rm", "-q", "--cached", "--", rel)
    git(root, "commit", "-q", "-m", "tirou %s do índice" % rel)
    if created:
        os.remove(full)
    for d in made:  # do mais fundo ao mais raso: o working tree volta ao layout de antes
        os.rmdir(d)


def commit_swarm_as_file(root, tmp):
    """`.swarm` como ARQUIVO num commit do histórico (a pasta real é movida para fora e volta)."""
    aside = os.path.join(tmp, "swarm-aside")
    shutil.move(os.path.join(root, ".swarm"), aside)
    with open(os.path.join(root, ".swarm"), "w") as fh:
        fh.write("arquivo, não pasta\n")
    git(root, "add", "-f", "--", ".swarm")
    git(root, "commit", "-q", "-m", ".swarm como arquivo")
    git(root, "rm", "-q", "--cached", "--", ".swarm")
    git(root, "commit", "-q", "-m", "tirou .swarm")
    os.remove(os.path.join(root, ".swarm"))
    shutil.move(aside, os.path.join(root, ".swarm"))


def exam_pack(test, root, agent, out):
    code, o, e = cs(root, "probes", "exam-pack", agent, "--out", out)
    test.assertEqual(code, 0, o + e)
    return read5(os.path.join(out, "exam.json5")), os.path.join(out, "repo")


def copy_shas(repo):
    code, out = git(repo, "log", "--all", "--format=%H", check=False)
    return code, set(out.split()) if code == 0 else set()


def layout_paths():
    """(legado, zona) de cada entrada de `pastas` em nomes.json5 → caminhos sob .swarm/ (pasta ganha um arquivo)."""
    with open(NOMES, encoding="utf-8") as fh:
        txt = fh.read()
    m = re.search(r"\n\s*pastas:\s*\{(.*?)\n\s*\}", txt, re.S)
    assert m, "seção pastas não achada em nomes.json5"
    pairs = re.findall(r'^\s*"?([^":\n]+?)"?\s*:\s*"([^"]+)"', m.group(1), re.M)
    assert len(pairs) >= 20, pairs
    out = []
    for k, v in pairs:
        for rel in (k, v):
            base = os.path.basename(rel)
            p = ".swarm/" + rel + ("" if "." in base else "/item-da-ana.md")
            if p not in out:
                out.append(p)
    return out


class _Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter33-"))
        cls.root = build_target(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)
        if not cls.root.startswith(cls.tmp):
            shutil.rmtree(cls.root, ignore_errors=True)


class TestCA01(_Base):
    """A — banco sem sonda history quando a cópia não terá histórico; total por agente mantido; motivo gravado."""

    def test_layout_path_in_history_no_history_probes_same_totals(self):
        git_clean_target(self.root)
        ref = generate(self.root)
        self.assertTrue(history_of(ref), "pré-condição: alvo git limpo gera sondas history")
        commit_swarm_path(self.root, ".swarm/probes/bank.json5")
        bank = generate(self.root)
        self.assertEqual(history_of(bank), [], "sonda history emitida com o gabarito no histórico do alvo")
        self.assertEqual(per_agent(bank), per_agent(ref), "total por agente mudou (vagas não repostas)")
        hp = bank.get("history_probes")
        self.assertIsInstance(hp, dict, "banco sem history_probes")
        self.assertIs(hp.get("emitted"), False)
        self.assertTrue(str(hp.get("reason") or "").strip(), "sem motivo")

    def test_zone_path_in_history_no_history_probes(self):
        git_clean_target(self.root)
        commit_swarm_path(self.root, ".swarm/regeneracao/sondas/bank.json5")
        bank = generate(self.root)
        self.assertEqual(history_of(bank), [])
        self.assertIs((bank.get("history_probes") or {}).get("emitted"), False)

    def test_non_git_target_no_history_probes_reason(self):
        git_clean_target(self.root)
        ref = generate(self.root)
        shutil.rmtree(os.path.join(self.root, ".git"))
        os.remove(os.path.join(self.root, ".gitignore"))
        bank = generate(self.root)
        self.assertEqual(history_of(bank), [], "alvo sem git com sonda history")
        self.assertEqual(per_agent(bank), per_agent(ref))
        hp = bank.get("history_probes") or {}
        self.assertIs(hp.get("emitted"), False)
        self.assertIn("git", str(hp.get("reason") or "").lower())


class TestCA02(_Base):
    """B — sonda history fora do score quando o exame saiu sem histórico; modo lido do ponteiro na .swarm/."""

    def _scenario(self, unsafe, tamper_to):
        git_clean_target(self.root)
        bank = generate(self.root)  # banco "antigo": com sondas history
        hist = history_of(bank)
        self.assertTrue(hist, "pré-condição: banco com sondas history")
        agent = hist[0]["agent"]
        mine = [p for p in bank["probes"] if p["agent"] == agent]
        nh = sum(1 for p in mine if p["type"] == "history")
        if unsafe:
            commit_swarm_path(self.root, ".swarm/team.json5")
        out = os.path.join(self.tmp, "exams", agent)
        shutil.rmtree(out, ignore_errors=True)
        man, _ = exam_pack(self, self.root, agent, out)
        self.assertEqual(man["history"]["mode"], "none" if unsafe else "clone")
        # adultera o manifesto FORA do alvo: não pode mudar a pontuação
        mp = os.path.join(out, "exam.json5")
        man["history"] = {"mode": tamper_to}
        with open(mp, "w", encoding="utf-8") as fh:
            json.dump(man, fh)
        ans = []
        for p in mine:
            if p["type"] == "history":
                ans.append({"id": p["id"], "answer": p["answer"]["sha"][:10], "evidence": ["git log --oneline"]})
            else:
                ans.append({"id": p["id"], "answer": "não sei", "evidence": []})
        with open(os.path.join(probes_dir(self.root), "exams", "%s.answers.json5" % agent), "w") as fh:
            json.dump(ans, fh)
        code, o, e = cs(self.root, "probes", "check", agent)
        self.assertIn(code, (0, 1), o + e)
        rep = read5(os.path.join(probes_dir(self.root), "reports", "%s.json5" % agent))
        return rep, nh, mine

    def test_exam_without_history_excludes_history_probes(self):
        rep, nh, mine = self._scenario(unsafe=True, tamper_to="clone")
        self.assertEqual(rep.get("excluded_no_history"), nh, "excluded_no_history ausente/errado")
        # só as history estavam certas: fora do score, território e cross não podem ter acerto
        self.assertIn(rep["score_territory"], (0.0, None), "sonda history pontuou no território")
        self.assertIn(rep["score_cross"], (0.0, None), "sonda history pontuou no cross")
        blob = json.dumps(rep, ensure_ascii=False).lower()
        self.assertTrue("sem histórico" in blob or "no_history" in blob.replace("excluded_no_history", ""),
                        "relatório não cita o motivo")

    def test_exam_with_history_counts_history_probes(self):
        rep, nh, mine = self._scenario(unsafe=False, tamper_to="none")
        self.assertEqual(rep.get("excluded_no_history"), 0, "modo lido do manifesto adulterado, não do ponteiro")
        terr_hist = [p for p in mine if p["type"] == "history" and p["scope"] == "territory"]
        if terr_hist:
            self.assertGreater(rep["score_territory"] or 0, 0.0)


class TestCA03(_Base):
    """C — .swarm/ de outra ferramenta no histórico não tira o histórico da cópia."""

    def test_foreign_swarm_keeps_clone_and_history_probes(self):
        git_clean_target(self.root)
        commit_swarm_path(self.root, ".swarm/fabrica/plano.md")
        commit_swarm_path(self.root, ".swarm/fabrica/fila/tarefa-1.json")
        _, mine = git(self.root, "log", "--all", "--format=%H")
        bank = generate(self.root)
        self.assertTrue(history_of(bank), "sem sonda history com .swarm/ alheio no histórico")
        self.assertIsNot((bank.get("history_probes") or {}).get("emitted"), False)
        agent = history_of(bank)[0]["agent"]
        man, repo = exam_pack(self, self.root, agent, os.path.join(self.tmp, "exams3", agent))
        self.assertEqual(man["history"]["mode"], "clone", man["history"])
        code, got = copy_shas(repo)
        self.assertEqual(code, 0, "git log da cópia falhou")
        self.assertEqual(got, set(mine.split()))
        self.assertFalse(os.path.exists(os.path.join(repo, ".swarm")))


class TestCA04(_Base):
    """C — isolamento: caminho do layout desta skill (legado ou zona) ou .swarm arquivo ⇒ mode none, 0 commits."""

    def _assert_isolated(self, label, out):
        man, repo = exam_pack(self, self.root, self.agent, out)
        self.assertEqual(man["history"]["mode"], "none", "%s: %s" % (label, man["history"]))
        self.assertEqual(copy_shas(repo)[1], set(), "%s: cópia com commits" % label)

    def test_every_layout_path_legacy_and_zone(self):
        git_clean_target(self.root)
        bank = generate(self.root)
        self.agent = sorted(per_agent(bank))[0]
        paths = layout_paths()
        for must in (".swarm/probes/item-da-ana.md", ".swarm/team.json5", ".swarm/regeneracao/sondas/item-da-ana.md",
                     ".swarm/projeto/time.json5", ".swarm/facts/item-da-ana.md", ".swarm/cards/item-da-ana.md"):
            self.assertIn(must, paths)
        paths += [".swarm/probes/bank.json5", ".swarm/regeneracao/sondas/bank.json5", ".swarm/facts/history.json5", ".swarm/cards/dev-billing.md", ".swarm/projeto/fatos/history.json5",
                  ".swarm/regeneracao/cartoes/dev-billing.md", ".swarm/probes/exams/x.answers.json5"]
        for i, rel in enumerate(paths):
            with self.subTest(rel=rel):
                git_clean_target(self.root)
                commit_swarm_path(self.root, rel)
                self._assert_isolated(rel, os.path.join(self.tmp, "exams4", str(i)))

    def test_swarm_as_file(self):
        git_clean_target(self.root)
        bank = generate(self.root)
        self.agent = sorted(per_agent(bank))[0]
        commit_swarm_as_file(self.root, self.tmp)
        self._assert_isolated(".swarm arquivo", os.path.join(self.tmp, "exams4", "arquivo"))


def _calls(node):
    names = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            names.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None))
    return names


def _funcs(tree):
    return {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}


class TestCA05(unittest.TestCase):
    """Uma regra só: generate e exam-pack chamam a mesma função; caminhos vêm de nomes.json5."""

    def setUp(self):
        self.src = {}
        for dp, _, fn in os.walk(SCRIPTS):
            if os.sep + "tests" in dp or "__pycache__" in dp:
                continue
            for f in fn:
                if f.endswith(".py"):
                    p = os.path.join(dp, f)
                    with open(p, encoding="utf-8") as fh:
                        self.src[p] = fh.read()
        self.exam = ast.parse(self.src[os.path.join(SCRIPTS, "probes", "exam.py")])
        self.gen = ast.parse(self.src[os.path.join(SCRIPTS, "probes", "generate.py")])

    def _criterion(self):
        cfe = _funcs(self.exam).get("copy_for_exam")
        self.assertIsNotNone(cfe, "copy_for_exam sumiu")
        cand = sorted(c for c in _calls(cfe) if c and "hist" in c.lower())
        self.assertTrue(cand, "copy_for_exam não chama critério de histórico")
        gen_calls = _calls(self.gen)
        shared = [c for c in cand if c in gen_calls]
        self.assertTrue(shared, "generate.py não chama o mesmo critério de copy_for_exam (%s)" % cand)
        return shared

    def test_same_function_both_sides(self):
        self._criterion()

    def test_no_zone_path_literal_in_criterion(self):
        shared = self._criterion()
        with open(NOMES, encoding="utf-8") as fh:
            m = re.search(r"\n\s*pastas:\s*\{(.*?)\n\s*\}", fh.read(), re.S)
        zones = set(re.findall(r':\s*"([^"]+/[^"]+)"', m.group(1)))
        defs = []
        for p, s in self.src.items():
            t = ast.parse(s)
            for name in shared:
                if name in _funcs(t):
                    defs.append((p, _funcs(t)[name], s))
        self.assertTrue(defs, "definição do critério não achada")
        for p, fn, s in defs:
            lits = [n.value for n in ast.walk(fn) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
            bad = [l for l in lits for z in zones if z in l]
            self.assertEqual(bad, [], "%s: caminho de zona copiado no critério" % p)
            seg = ast.get_source_segment(s, fn) or ""
            self.assertTrue("nomes" in s or "pastas" in s or "nomes" in seg,
                            "%s: critério não deriva de nomes.json5/pastas" % p)


if __name__ == "__main__":
    unittest.main()
