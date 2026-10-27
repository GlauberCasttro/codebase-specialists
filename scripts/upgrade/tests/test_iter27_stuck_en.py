"""iter27 (0.15.0, task 03): o relatório de itens presos do upgrade lê o item da árvore na forma interna EM INGLÊS
(`type`, `epic`, `goal`) — o motor da skill não guarda mais as chaves pt em memória. A chave de SAÍDA do snippet
(`tipo`) segue como contrato com `render_stuck`. Pessoa = "Ana"."""
import copy
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.join(SCRIPTS, "harness", "engine")
HARNESS_TESTS = os.path.join(SCRIPTS, "harness", "tests")
for p in (SCRIPTS, ENGINE, HARNESS_TESTS):
    if p not in sys.path:
        sys.path.insert(0, p)

import fixture  # noqa: E402
import tree  # noqa: E402
from upgrade import core  # noqa: E402

STATE = os.path.join(ENGINE, "state.py")


def cs_ok(root, *args):
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    p = subprocess.run([sys.executable, STATE, "--root", root] + list(args), cwd=root, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    assert p.returncode == 0, "cs-state %s → %d: %s%s" % (" ".join(args), p.returncode, p.stdout.decode(),
                                                          p.stderr.decode())
    return p.stdout.decode()


def new_id(root, *args):
    return re.search(r"criado (\S+) em", cs_ok(root, "new", *args)).group(1)


class TestStuckLeItemEn(unittest.TestCase):
    """Estado que o motor novo já não aceitaria (2ª sprint aberta do épico; FIX sem `fixes`), gravado pelo próprio
    motor: o `upgrade --plan` precisa listar os dois, com o tipo da task."""

    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo(with_state=False)
        root = cls.root
        cs_ok(root, "init")
        epc = new_id(root, "epic", "--title", "Fiscal da Ana", "--objective", "nota")
        spr = new_id(root, "sprint", "--goal", "meta 1 da Ana", "--epic", epc)
        ch = new_id(root, "task", "--type", "CHORE", "--agent", "dev-billing", "--title", "fix da Ana",
                    "--allowed-path", "src/billing/tax.py", "--verify-cmd", "python3 -m unittest tests.test_billing",
                    "--reason", "m", "--standalone")
        cls.epc, cls.spr, cls.task = epc, spr, ch

        def legado(tv):
            sp = copy.deepcopy(tv.items[spr])
            sp["id"] = "SPR-902"
            sp["path"] = sp["path"].replace(spr, "SPR-902")
            sp["goal"] = "meta 2 da Ana"
            sp.pop("title", None)
            tv.put(sp)
            t = copy.deepcopy(tv.items[ch])
            t["type"] = "FIX"
            t.pop("reason", None)
            tv.put(t)
            return [tv.event("teste", t["id"])]
        tree.run_build(root, "lead", legado)
        cls.stuck = core.stuck_items(root)

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_lista_e_lista(self):
        self.assertIsInstance(self.stuck, list, self.stuck)

    def test_task_presa_sai_com_o_tipo(self):
        rows = [x for x in self.stuck if x["id"] == self.task]
        self.assertEqual(len(rows), 1, self.stuck)
        self.assertEqual(rows[0]["tipo"], "FIX")
        txt = "\n".join(core.render_stuck(self.stuck))
        self.assertIn("%s (FIX) fix da Ana" % self.task, txt)

    def test_segunda_sprint_aberta_do_epico_aparece(self):
        rows = [x for x in self.stuck if x["kind"] == "sprint"]
        self.assertEqual([x["id"] for x in rows], ["SPR-902"], self.stuck)
        self.assertEqual(rows[0]["title"], "meta 2 da Ana")      # sem title: cai no goal
        self.assertIn("o épico %s já tem a sprint aberta %s" % (self.epc, self.spr), rows[0]["problems"][0])

    def test_snippet_nao_le_chave_pt_do_item(self):
        for k in ("tipo", "epico", "meta"):
            self.assertNotIn('it.get("%s")' % k, core._STUCK_SNIPPET)
            self.assertNotIn('it["%s"]' % k, core._STUCK_SNIPPET)


if __name__ == "__main__":
    unittest.main()
