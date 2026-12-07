"""check `cs-session save --check` (approve.3) resolve para o motor da skill, não para um script inexistente."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, SCRIPTS)

from stage import engine  # noqa: E402


class HarnessBinChecks(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="cs-stage-bin-")
        subprocess.run(["git", "-C", self.root, "init", "-q"], check=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_session_check_runs_skill_engine(self):
        argv = engine.check_argv("cs-session save --check", self.root)
        self.assertEqual(argv[1], os.path.join(SCRIPTS, "harness", "engine", "session.py"))
        self.assertEqual(argv[2:4], ["--root", self.root])
        ok, code, detail, _ = engine.run_check(self.root, "cs-session save --check")
        self.assertFalse(ok)
        self.assertEqual(code, 1, detail)  # executou e reprovou (sem save); 127 seria "indisponível"

    def test_all_bins_resolve(self):
        for b in ("cs-state", "cs-session", "cs-route", "cs-mem"):
            self.assertTrue(os.path.isfile(engine.check_argv(b + " x", self.root)[1]), b)

    def test_nomes_em_portugues_resolvem_para_o_mesmo_motor(self):
        for novo, antigo in (("cs-estado", "cs-state"), ("cs-sessao", "cs-session"), ("cs-rota", "cs-route"),
                             ("cs-memoria", "cs-mem")):
            a, b = engine.check_argv(novo + " x", self.root), engine.check_argv(antigo + " x", self.root)
            self.assertEqual(a, b, novo)
            self.assertTrue(os.path.isfile(a[1]), novo)

    def test_check_com_nome_novo_executa_e_reprova_como_o_antigo(self):
        ok, code, detail, _ = engine.run_check(self.root, "cs-sessao save --check")
        self.assertFalse(ok)
        self.assertEqual(code, 1, detail)

    def test_controle_bin_desconhecido_segue_indisponivel_fail_closed(self):
        self.assertIsNone(engine.check_argv("cs-inexistente x", self.root))
        ok, code, _, _ = engine.run_check(self.root, "cs-inexistente x")
        self.assertEqual((ok, code), (False, 127))


if __name__ == "__main__":
    unittest.main()
