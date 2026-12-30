"""iter32 (0.22.0): hotfix do guard por `{kind: "harness"}`. Catálogo e docs, mais o ponta a ponta num alvo 0.21.0
sintético (pessoa = "Ana"): o motor antigo, simulado por sobrescrita no fim do bashscan.py instalado, é reinstalado; o
guard DO ALVO passa a recusar, `eventos.jsonl` fica byte a byte e o segundo upgrade não muda nada. Ancorado na 0.21.0;
só o que é 'VERSION atual' é relativo à VERSION."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SCRIPTS = os.path.join(SKILL, "scripts")
OLD = (0, 21, 0)
# o motor antigo não tinha estas recusas: programa que recebe `git` e variável que muda de onde o git lê config
MOTOR_VELHO = b"\n\n_runs_git = lambda prog, args: False\nENV_GIT_RUN = ()\n"
NOVAS = ("setsid git status", "HOME=/tmp/ana git status")
LEGITIMOS = ("git status", "env LANG=C git log", "nice git status")


def _vt(s):
    return tuple(int(x) for x in s.strip().split("."))


def _ler(*rel):
    with open(os.path.join(SKILL, *rel), encoding="utf-8") as fh:
        return fh.read()


def _txt():
    return _ler("references", "migrations.json5")


def _tos(txt):
    return [m.group(1) for m in re.finditer(r'to:\s*"([\d.]+)"', txt)]


def _version():
    return _ler("VERSION").strip()


def _bloco(txt, to):
    i = txt.index('to: "%s"' % to)
    j = txt.find("\n  },", i)
    return txt[i:j if j > 0 else len(txt)]


class TestCatalogo0220(unittest.TestCase):
    def test_version_maior_que_0210(self):
        self.assertGreater(_vt(_version()), OLD)

    def test_uma_entrada_nova_acima_da_0210(self):
        self.assertEqual([t for t in _tos(_txt()) if OLD < _vt(t) <= (0, 22, 0)], ["0.22.0"])

    def test_catalogo_version_igual_a_version(self):
        m = re.search(r'^\s*version:\s*"([\d.]+)"', _txt(), re.M)
        self.assertEqual(m.group(1), _version())

    def test_actions_so_harness(self):
        self.assertEqual(re.findall(r'kind:\s*"([\w-]+)"', _bloco(_txt(), "0.22.0")), ["harness"])

    def test_entradas_antigas_intactas(self):
        self.assertEqual(re.findall(r'kind:\s*"([\w-]+)"', _bloco(_txt(), "0.21.0")), ["harness"])

    def test_doc_do_upgrade_tem_a_secao(self):
        d = _ler("docs", "09-upgrade.md")
        self.assertIn("## Migração 0.22.0", d)
        nota = d[d.index("## Migração 0.22.0"):]
        for termo in ("não analisável", "NÃO cobre", "go test ./internal/git -v", "pytest -v tests/git"):
            self.assertIn(termo, nota)

    def test_secao_de_guards_descreve_a_regra(self):
        h = _ler("references", "harness.md")
        secao = h[h.index("## 4. Guards"):h.index("## 5.")]
        self.assertIn("não analisável ⇒ recusa", secao)

    def test_readme_cita_a_version(self):
        self.assertIn("**%s**" % _version(), _ler("README.md"))


class TestUpgradeDoAlvo0210(unittest.TestCase):
    def setUp(self):
        self.fab = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter32-fab-"))
        self.addCleanup(shutil.rmtree, self.fab, True)
        self.env = dict(os.environ, CS_FABRICA_DIR=self.fab)
        for n in ("CS_GUARD_OFF", "CS_SKILL_VERSION_FILE", "CS_MIGRATIONS_FILE"):
            self.env.pop(n, None)
        # repo sintético da suíte do harness, num processo à parte (o motor não entra no sys.path desta suíte)
        fx = os.path.join(SCRIPTS, "harness", "tests")
        self.alvo = self.run_ok([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import fixture; "
                                 "print(fixture.make_repo(no_rules=True))", fx]).strip()
        self.addCleanup(shutil.rmtree, self.alvo, True)
        self.cs("harness", "install", "--include-emitted")
        with open(self.p(".swarm/projeto/execucao.json5"), "w", encoding="utf-8") as fh:
            fh.write('{skill_version: "0.21.0"}\n')
        self.motor = self.p(".swarm/motor/harness/bashscan.py")
        with open(self.motor, "ab") as fh:
            fh.write(MOTOR_VELHO)

    def p(self, rel):
        return os.path.join(self.alvo, *rel.split("/"))

    def run_ok(self, argv):
        r = subprocess.run(argv, env=self.env, capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, "%s\n%s\n%s" % (argv, r.stdout[-3000:], r.stderr[-3000:]))
        return r.stdout

    def cs(self, *args):
        return self.run_ok([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", self.alvo] + list(args))

    def guard(self, cmd):
        """(exit, stderr) do guard INSTALADO no alvo."""
        e = dict(self.env, CLAUDE_PROJECT_DIR=self.alvo, PYTHONDONTWRITEBYTECODE="1")
        payload = {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": self.alvo}
        r = subprocess.run([sys.executable, self.p(".swarm/motor/harness/guard.py"), "pre-bash"],
                           input=json.dumps(payload), env=e, capture_output=True, text=True, timeout=60)
        return r.returncode, r.stderr

    def sha(self, path):
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()

    def eventos(self):
        achados = [os.path.join(d, n) for d, _, ns in os.walk(self.p(".swarm")) for n in ns
                   if n in ("eventos.jsonl", "events.jsonl")]
        self.assertTrue(achados, "alvo sem eventos.jsonl")
        out = {}
        for a in achados:
            with open(a, "rb") as fh:
                out[os.path.relpath(a, self.alvo)] = fh.read()
        return out

    def test_motor_reinstalado_eventos_intactos_e_idempotente(self):
        for cmd in NOVAS:
            self.assertEqual(self.guard(cmd)[0], 0, "o motor velho já recusava %r" % cmd)
        antes = self.eventos()
        self.assertTrue(any(antes.values()), "eventos.jsonl vazio")
        self.cs("upgrade", "--apply")
        with open(self.p(".swarm/projeto/execucao.json5"), encoding="utf-8") as fh:
            run = fh.read()
        self.assertIn(_version(), run)
        self.assertEqual(self.sha(self.motor), self.sha(os.path.join(SCRIPTS, "harness", "engine", "bashscan.py")))
        for cmd in NOVAS:
            rc, err = self.guard(cmd)
            self.assertEqual(rc, 2, cmd)
            self.assertIn("não analisável", err, cmd)
        for cmd in LEGITIMOS:
            rc, err = self.guard(cmd)
            self.assertEqual(rc, 0, "%s: %s" % (cmd, err))
        self.assertEqual(self.eventos(), antes)
        motor = self.sha(self.motor)
        self.assertIn("nada a fazer", self.cs("upgrade", "--apply"))
        with open(self.p(".swarm/projeto/execucao.json5"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), run)
        self.assertEqual(self.sha(self.motor), motor)
        self.assertEqual(self.eventos(), antes)


if __name__ == "__main__":
    unittest.main()
