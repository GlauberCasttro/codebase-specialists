"""iter34 CA-04 — a task --rapida nasce com o item de árvore (avulsa) iniciado: fechar T-n resolve pelo alias, e o fluxo
completo / classe não trivial seguem como estavam."""
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import fixture  # noqa: E402
import hcore  # noqa: E402
from test_faixas_aceite import cs  # noqa: E402


class TestRapidaArvore(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        self.assertEqual(cs(self.root, "init")[0], 0)
        self.addCleanup(fixture.rm, self.root)

    def _quick(self, klass="trivial"):
        self.assertEqual(cs(self.root, "sessao", "iniciar", "--pedido", "ajusta o readme da Ana")[0], 0)
        self.assertEqual(cs(self.root, "sessao", "triar", "--classe", klass, "--porque", "um arquivo")[0], 0)
        return cs(self.root, "adicionar", "tarefa", "--rapida", "--agent", "po", "--titulo", "readme",
                  "--caminho-permitido", "docs/stories/README.md", "--verificacao", "true")

    def test_rapida_cria_item_de_arvore_com_m2_e_alias(self):
        self.assertTrue(hcore.tree_mode(self.root))
        code, out, err = self._quick()
        self.assertEqual(code, 0, out + err)
        its = [i for i in (hcore.load_board(self.root).get("tree") or {}).values() if i.get("kind") == "task"]
        self.assertEqual(len(its), 1, its)
        it = its[0]
        self.assertEqual(it["m2"], "T-1")
        self.assertIn("T-1", it["aliases"])
        self.assertEqual(it["parent"], "AVULSA")
        self.assertTrue(it["path"].startswith("state/"), it["path"])
        self.assertFalse(it.get("closed"))

    def test_negativo_classe_nao_trivial_recusada_sem_item(self):
        code, out, err = self._quick("feature")
        self.assertEqual(code, 1, out + err)
        tree = hcore.load_board(self.root).get("tree") or {}
        self.assertFalse([i for i in tree.values() if i.get("kind") == "task"])


if __name__ == "__main__":
    unittest.main()
