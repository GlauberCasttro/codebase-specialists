"""iter34 CA-02/CA-06 — faixa do validate no pre-agent e restore --staged como efeito de índice (unidade)."""
import os
import sys
import unittest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
import bashscan  # noqa: E402
import guard  # noqa: E402


class TestRestore(unittest.TestCase):
    def eff(self, *a):
        return bashscan.git_effect("restore", list(a))

    def test_staged_so_indice(self):
        for a in (("--staged", "X"), ("--staged", "--", "X"), ("-S", "X"),
                  ("--staged", "."), ("-S", "--source=HEAD~1", "X"), ("-S", "-s", "HEAD~1", "X")):
            self.assertEqual(self.eff(*a), "lead", a)

    def test_arvore_segue_barrada(self):
        for a in (("X",), ("--staged", "--worktree", "X"), ("--worktree", "--staged", "X"), ("-W", "-S", "X"),
                  ("-SW", "X"), ("-WS", "X"), ("--staged", "--wor", "f"), ("--staged", "--work", "f"),
                  ("--staged", "--worktree=x", "f"), ("--source=HEAD", "X"), ("-s", "HEAD")):
            self.assertEqual(self.eff(*a), "tree", a)


class TestFaixa(unittest.TestCase):
    def test_regex(self):
        r = guard._VALIDATE_FAIXA_RE
        self.assertTrue(r.match("validate.2 baseline dev-x"))
        self.assertTrue(r.match("validate.3 exame dev-x"))
        self.assertFalse(r.match("implementa validate.2 baseline"))
        self.assertFalse(r.match("validate.4 baseline x"))

    def test_so_general_purpose(self):
        self.assertFalse(guard._faixa_validate("/nao/existe", "dev-billing", "validate.2 baseline dev-billing", "sonnet"))
        self.assertFalse(guard._faixa_validate("/nao/existe", "general-purpose", "validate.2 baseline x", "sonnet"))
        self.assertFalse(guard._faixa_validate("/nao/existe", "general-purpose", "validate.2 baseline x", None))


if __name__ == "__main__":
    unittest.main()
