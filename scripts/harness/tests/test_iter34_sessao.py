"""iter34 CA-05 — `sessao revisar` recusado deixa rastro no ledger e o relatório alerta; classe com final_review
segue exigindo PASS (nada de review obrigatória em trivial)."""
import json
import re
import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import fixture  # noqa: E402
import hcore  # noqa: E402
from test_faixas_aceite import cs  # noqa: E402


def _ledger(root):
    recs, _, _ = hcore.read_chain(hcore.state_paths(root)["ledger"])
    return recs


class TestRevisaoRecusada(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        self.assertEqual(cs(self.root, "init")[0], 0)
        self.addCleanup(fixture.rm, self.root)
        self.assertEqual(cs(self.root, "sessao", "iniciar", "--pedido", "ajusta o readme da Ana")[0], 0)

    def _ate_executing(self, klass="trivial"):
        self.assertEqual(cs(self.root, "sessao", "triar", "--classe", klass, "--porque", "um arquivo")[0], 0)
        code, out, err = cs(self.root, "adicionar", "tarefa", "--rapida", "--agent", "po", "--titulo", "readme",
                            "--caminho-permitido", "docs/stories/README.md", "--verificacao", "true")
        self.assertEqual(code, 0, out + err)
        self.model = re.search(r"model=(\w+)", out).group(1)
        self.assertEqual(cs(self.root, "sessao", "executar")[0], 0)

    def _entregar_e_aceitar(self):
        c = cs(self.root, "despachar", "T-1", "--manual", "--modelo", self.model)
        self.assertEqual(c[0], 0, c)
        d = os.path.join(self.root, "docs", "stories")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "README.md"), "a", encoding="utf-8") as f:
            f.write("linha da Ana\n")
        c = cs(self.root, "--actor", "po", "entregar", "T-1", "--arquivos-alterados", "docs/stories/README.md",
               "--check", "ok", "--handoff-notes", "ok")
        self.assertEqual(c[0], 0, c)
        self.assertEqual(cs(self.root, "verificar", "T-1")[0], 0)
        return cs(self.root, "aceitar", "T-1")

    def test_revisar_recusado_vai_ao_ledger_e_o_relatorio_alerta(self):
        self._ate_executing()
        self.assertEqual(self._entregar_e_aceitar()[0], 0)
        code, out, err = cs(self.root, "sessao", "revisar", "--por", "revisor", "--veredito", "PASS", "--achados", "ok")
        self.assertEqual(code, 1, out + err)
        rec = [r for r in _ledger(self.root) if r.get("kind") == "revisao_recusada"]
        self.assertEqual(len(rec), 1, json.dumps(rec))
        self.assertEqual(rec[0]["session"], "S-1")
        code, out, err = cs(self.root, "sessao", "verificar")
        self.assertEqual(code, 0, out + err)
        code, out, err = cs(self.root, "sessao", "relatorio")
        self.assertEqual(code, 0, out + err)
        self.assertIn("revisão tentada e recusada", out)

    def test_sem_recusa_sem_alerta(self):
        self._ate_executing()
        self.assertEqual(self._entregar_e_aceitar()[0], 0)
        self.assertEqual(cs(self.root, "sessao", "verificar")[0], 0)
        code, out, err = cs(self.root, "sessao", "relatorio")
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("revisão tentada e recusada", out)

    def test_negativo_final_review_segue_exigindo_pass(self):
        self._ate_executing()
        self.assertEqual(self._entregar_e_aceitar()[0], 0)
        self.assertEqual(cs(self.root, "sessao", "triar", "--classe", "feature", "--porque", "cresceu")[0], 0)
        cs(self.root, "sessao", "verificar")
        code, out, err = cs(self.root, "sessao", "relatorio")
        self.assertEqual(code, 1, out + err)
        self.assertIn("review final PASS", out + err)


if __name__ == "__main__":
    unittest.main()
