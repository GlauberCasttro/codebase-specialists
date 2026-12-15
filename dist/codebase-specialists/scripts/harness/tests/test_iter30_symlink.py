"""iter30 / CA-06 e CA-07 — `resolve_target` dá o mesmo veredito de "dentro do projeto" para raiz e caminho
lexical ou real; escrita para fora segue recusada."""
import os
import shutil
import tempfile
import unittest

import fixture
import hcore


class TestResolveTargetSymlink(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pai = os.path.realpath(tempfile.mkdtemp(prefix="cs-i30-pai-"))
        cls.elo_dir = os.path.realpath(tempfile.mkdtemp(prefix="cs-i30-elo-"))
        cls.real = os.path.join(cls.pai, "proj")
        os.makedirs(cls.real)
        os.makedirs(os.path.join(cls.pai, "vizinho"))
        src = fixture.make_repo()
        try:
            for n in os.listdir(src):
                shutil.move(os.path.join(src, n), os.path.join(cls.real, n))
        finally:
            shutil.rmtree(src, ignore_errors=True)
        os.symlink(cls.pai, os.path.join(cls.elo_dir, "pai"))
        cls.lex = os.path.join(cls.elo_dir, "pai", "proj")
        os.symlink(os.path.join(cls.pai, "vizinho"), os.path.join(cls.real, "elo-fora"))
        os.symlink(os.path.join(cls.real, "src"), os.path.join(cls.real, "elo-dentro"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.elo_dir, ignore_errors=True)
        shutil.rmtree(cls.pai, ignore_errors=True)

    def test_quatro_combinacoes_mesmo_veredito_dentro(self):
        nota = ".swarm/knowledge/nota.md"
        for raiz in (self.lex, self.real):
            for base in (self.lex, self.real):
                lex, real = hcore.resolve_target(raiz, os.path.join(base, nota))
                self.assertEqual((lex, real), (nota, nota), (raiz, base))

    def test_fora_segue_none_nas_combinacoes(self):
        alvos = [os.path.join("elo-fora", "x.md"), os.path.join("..", "vizinho", "x.md"),
                 os.path.join(".swarm", "..", "..", "vizinho", "x.md")]
        for raiz in (self.lex, self.real):
            for base in (self.lex, self.real):
                for a in alvos:
                    lex, real = hcore.resolve_target(raiz, os.path.join(base, a))
                    # o guard recusa se QUALQUER lado é None; o real é o que prova "fora"
                    self.assertIsNone(real, (raiz, base, a))
        for raiz in (self.lex, self.real):
            viz = os.path.join(os.path.dirname(self.lex), "vizinho", "x.md")
            for p in (viz, os.path.join(self.pai, "vizinho", "x.md")):
                lex, real = hcore.resolve_target(raiz, p)
                self.assertIsNone(lex)
                self.assertIsNone(real)

    def test_symlink_interno_para_dentro_resolve_ao_real(self):
        lex, real = hcore.resolve_target(self.lex, os.path.join(self.lex, "elo-dentro", "billing", "total.py"))
        self.assertEqual(real, "src/billing/total.py")
        self.assertEqual(lex, "elo-dentro/billing/total.py")


if __name__ == "__main__":
    unittest.main()
