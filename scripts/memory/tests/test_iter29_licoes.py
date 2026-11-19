"""iter29 CA-03/CA-04: lição/promoção ilegível recusa (ValueError com caminho e motivo); ausente = vazio."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "harness", "tests"))
import fixture  # noqa: E402
import mem  # noqa: E402


def _rb(p):
    with open(p, "rb") as f:
        return f.read()


class TestLicoesIlegiveis(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        mem.add_lesson(self.root, "dev-billing", "arredondar com Decimal para a Ana", "float erra")
        self.lp = mem.lessons_path(self.root, "dev-billing")

    def tearDown(self):
        fixture.rm(self.root)

    def _corrupt(self, path, how):
        data = _rb(path)
        with open(path, "wb") as f:
            f.write(b"" if how == "vazio" else data[: len(data) // 2])
        return _rb(path)

    def test_ausente_e_lista_vazia(self):
        self.assertEqual(mem.load_lessons(self.root, "dev-web"), [])
        self.assertEqual(mem._load_promotions(self.root), [])

    def test_ilegivel_recusa_com_caminho_e_nao_regrava(self):
        for how in ("truncado", "vazio"):
            before = self._corrupt(self.lp, how)
            with self.assertRaises(ValueError) as cm:
                mem.load_lessons(self.root, "dev-billing")
            self.assertIn("dev-billing.json5", str(cm.exception))
            with self.assertRaises(ValueError):
                mem.add_lesson(self.root, "dev-billing", "outra regra da Ana", "porque")
            self.assertEqual(_rb(self.lp), before)

    def test_inject_cli_estrito_e_brief_tolerante(self):
        self._corrupt(self.lp, "truncado")
        self.assertEqual(mem.inject_lessons(self.root, "dev-billing", []), [])
        with self.assertRaises(ValueError):
            mem.inject_lessons(self.root, "dev-billing", [], strict=True)

    def test_promocoes_ilegiveis_recusam_sem_regravar_licoes(self):
        l, _ = mem.add_lesson(self.root, "dev-billing", "nunca float para dinheiro da Ana", "erra", promote=True)
        pp = mem.mem_paths(self.root)["promotions"]
        before = self._corrupt(pp, "truncado")
        lessons0 = _rb(self.lp)
        with self.assertRaises(ValueError) as cm:
            mem.retract(self.root, l["id"], "a Ana retratou", "dev-billing")
        self.assertIn("promotions.json5", str(cm.exception))
        with self.assertRaises(ValueError):
            mem.add_lesson(self.root, "dev-billing", "nunca float para dinheiro da Ana", "erra")
        with self.assertRaises(ValueError):
            mem.add_lesson(self.root, "dev-billing", "regra nova da Ana", "p", promote=True)
        self.assertEqual(_rb(pp), before)
        self.assertEqual(_rb(self.lp), lessons0)


if __name__ == "__main__":
    unittest.main()
