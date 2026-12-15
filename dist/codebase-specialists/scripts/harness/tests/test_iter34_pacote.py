"""iter34 CA-01 — package.sh leva tests/ e evals/reference; gates dizem NOT_RUN sem suíte/controle."""
import os
import subprocess
import sys
import unittest

SKILL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
sys.path.insert(0, os.path.join(SKILL, "scripts", "verify"))


class TestPacoteMede(unittest.TestCase):
    def test_suite_sem_diretorio_tests_da_not_run(self):
        import gates
        old = gates.SCRIPTS
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            gates.SCRIPTS = d
            try:
                code, tail, _ = gates.suite("harness", "test_*.py")
            finally:
                gates.SCRIPTS = old
        self.assertNotEqual(code, 0)
        self.assertIn("NOT_RUN", tail)

    def test_suite_toda_pulada_da_not_run(self):
        import gates
        import tempfile
        old = gates.SCRIPTS
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "pk", "tests"))
            with open(os.path.join(d, "pk", "tests", "test_s.py"), "w") as f:
                f.write("import unittest\n\n\nclass T(unittest.TestCase):\n    @unittest.skip('x')\n"
                        "    def test_a(self):\n        pass\n")
            gates.SCRIPTS = d
            try:
                code, tail, _ = gates.suite("pk", "test_*.py")
            finally:
                gates.SCRIPTS = old
        self.assertNotEqual(code, 0)
        self.assertIn("NOT_RUN", tail)

    def test_package_sh_inclui_tests_e_evals_reference(self):
        pk = os.path.join(SKILL, ".claude", "tools", "package.sh")
        if not os.path.isfile(pk):
            self.skipTest("package.sh só existe no projeto de desenvolvimento")
        p = subprocess.run(["bash", pk, "--dry-run", "--worktree"], cwd=SKILL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, universal_newlines=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        entra, fora = p.stdout.split("FICA DE FORA", 1)
        self.assertNotIn("scripts/*/tests/", fora)
        self.assertIn("evals/reference/", entra)

    def _validador(self):
        import importlib.util
        pv = os.path.join(SKILL, ".claude", "tools", "package_validar.py")
        if not os.path.isfile(pv):
            self.skipTest("package_validar.py só existe no projeto de desenvolvimento")
        spec = importlib.util.spec_from_file_location("package_validar_iter34", pv)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m

    def _pacote(self, d, arquivos):
        for rel in arquivos:
            f = os.path.join(d, *rel.split("/"))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "w").write("x\n")

    def test_validador_aceita_scripts_tests_e_evals_reference(self):
        import tempfile
        v = self._validador()
        with tempfile.TemporaryDirectory() as d:
            self._pacote(d, ["SKILL.md", "scripts/x/tests/test_a.py", "scripts/x/tests/sub/b.py",
                             "evals/reference/generic-cards/a.md"])
            self.assertEqual(v.vazamentos(d), [])

    def test_validador_reprova_evals_tests_e_tests_na_raiz(self):
        import tempfile
        v = self._validador()
        for rel in ("scripts/x/tests/local/y", "scripts/x/tests/.claude/a", "scripts/x/tests/evals/a",
                    "evals/tests/t.py", "evals/check_run.py", "tests/t.py", "scripts/t.py/../tests/z.py",
                    "registro interno das rodadas ".claude/x", "scripts/x/__pycache__/a.pyc"):
            with tempfile.TemporaryDirectory() as d:
                self._pacote(d, ["evals/reference/a.md", rel])
                self.assertTrue(v.vazamentos(d), rel)


if __name__ == "__main__":
    unittest.main()
