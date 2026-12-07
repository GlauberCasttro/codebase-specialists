"""iter28 (0.16.0): story planejada por referência com a feature no backlog: o `next` e a recusa do `start` nomeiam o
passo real (move + start da feature); nada implícito."""
import re
import unittest

import fixture
import hcore
from test_iter23_arvore import AG, C1, VERIFY, cs, cs_ok, item, new_id

WHY = "motivo da Ana"
RED = "python3 -m unittest tests.test_red"


def story_tasks(root, sid):
    return sorted(i for i, x in hcore.load_board(root)["tree"].items()
                  if x["kind"] == "task" and i.startswith(sid + "/"))


def saida(r):
    return (r[1] + r[2]) if isinstance(r, tuple) else str(r)


class PlanSemBeco(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.spr = new_id(self.root, "sprint", "--meta", "meta da Ana")
        cs_ok(self.root, "start", self.spr)
        self.fea = new_id(self.root, "feature", "--title", "F", "--backlog", "--aceite", RED)
        self.us = new_id(self.root, "story", "--tipo", "US", "--title", "S", "--feature", self.fea, "--agents", AG,
                         "--agents", "dev-users", "--verify-cmd", VERIFY, "--como", "a", "--quero", "b",
                         "--para", "c", "--criterio", C1)
        self.tasks = story_tasks(self.root, self.us)
        cs_ok(self.root, "plan", self.us, "--sprint", self.spr)

    def tearDown(self):
        fixture.rm(self.root)

    def passo(self):
        return (r"cs-estado mover %s --to %s" % (self.fea, self.spr), r"cs-estado iniciar %s`" % self.fea)

    def test_next_nomeia_move_e_start_da_feature(self):
        out = cs_ok(self.root, "next")
        for rx in self.passo():
            self.assertRegex(out, re.escape(rx).replace(r"\ ", " "))
        for ln in out.splitlines():
            if self.us in ln:
                self.assertNotIn("inicie cada task", ln)
                self.assertNotRegex(ln, r"cs-estado iniciar %s/" % re.escape(self.us))

    def test_recusa_do_start_cita_o_mesmo_passo_e_nao_grava(self):
        antes = hcore.load_board(self.root)["tree"][self.tasks[0]]["path"]
        r = cs(self.root, "start", self.tasks[0])
        self.assertEqual(r[0], 1)
        for rx in self.passo():
            self.assertIn(rx.rstrip("`"), r[1] + r[2])
        self.assertEqual(hcore.load_board(self.root)["tree"][self.tasks[0]]["path"], antes)
        self.assertTrue(antes.startswith("backlog/"))

    def test_seguir_a_dica_inicia_a_task_ou_so_recusa_por_dor(self):
        cs_ok(self.root, "move", self.fea, "--to", self.spr)
        cs_ok(self.root, "start", self.fea)
        r = cs(self.root, "start", self.tasks[0])
        if r[0] != 0:
            self.assertIn("DoR", r[1] + r[2])
            self.assertNotRegex(r[1] + r[2], r"backlog|planeje")

    def test_guardas_intactas_start_da_story_e_plan_seguem_iguais(self):
        r = cs(self.root, "start", self.tasks[0])
        self.assertEqual(r[0], 1)
        self.assertEqual(cs(self.root, "plan", self.us, "--sprint", self.spr)[0], 0)  # idempotente, sem erro


class PlanDicaPorEstado(unittest.TestCase):
    """A dica de planned_step acompanha o estado da sprint-alvo e da feature (sem mover nada sozinha)."""
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.fea = new_id(self.root, "feature", "--title", "F", "--backlog", "--accept-cmd", RED)
        self.us = new_id(self.root, "story", "--tipo", "US", "--title", "S", "--feature", self.fea, "--agents", AG,
                         "--agents", "dev-users", "--verify-cmd", VERIFY, "--como", "a", "--quero", "b",
                         "--para", "c", "--criterio", C1)
        self.task = story_tasks(self.root, self.us)[0]

    def tearDown(self):
        fixture.rm(self.root)

    def spr(self, start=True):
        s = new_id(self.root, "sprint", "--meta", "meta da Ana")
        if start:
            cs_ok(self.root, "start", s)
        return s

    def dicas(self):
        r = cs(self.root, "start", self.task)
        self.assertEqual(r[0], 1)
        return saida(r), cs_ok(self.root, "next")

    def segue(self, cmds):
        for c in cmds:
            r = cs(self.root, *c)
            self.assertEqual(r[0], 0, "%s → %s" % (c, saida(r)))
        r = cs(self.root, "start", self.task)
        if r[0] != 0:
            self.assertIn("DoR", saida(r))
            self.assertNotRegex(saida(r), r"backlog|planeje|SPR-\d+ .*inici")

    def test_sprint_alvo_no_backlog_manda_iniciar_a_sprint_primeiro(self):
        spr = self.spr(start=False)
        cs_ok(self.root, "plan", self.us, "--sprint", spr)
        rec, nxt = self.dicas()
        for txt in (rec, nxt):
            self.assertRegex(txt, r"`cs-estado iniciar %s` e `cs-estado mover %s --to %s` e `cs-estado iniciar %s`"
                             % (spr, self.fea, spr, self.fea))
        self.segue([("start", spr), ("move", self.fea, "--to", spr), ("start", self.fea)])

    def test_feature_ja_movida_para_a_mesma_sprint_nao_repete_o_move(self):
        spr = self.spr()
        cs_ok(self.root, "plan", self.us, "--sprint", spr)
        cs_ok(self.root, "move", self.fea, "--to", spr)
        rec, nxt = self.dicas()
        for txt in (rec, nxt):
            self.assertIn("`cs-estado iniciar %s`" % self.fea, txt)
            self.assertNotIn("cs-estado mover %s" % self.fea, txt)
        self.segue([("start", self.fea)])

    def test_feature_em_outra_sprint_aponta_o_conflito_e_as_duas_saidas(self):
        a, b = self.spr(), self.spr()
        cs_ok(self.root, "move", self.fea, "--to", a)
        cs_ok(self.root, "plan", self.us, "--sprint", b)
        rec, nxt = self.dicas()
        for txt in (rec, nxt):
            self.assertIn("a feature %s está na %s e a story %s foi planejada na %s" % (self.fea, a, self.us, b), txt)
            self.assertIn("`cs-estado planejar %s --sprint %s`" % (self.us, a), txt)
            self.assertIn("`cs-estado mover %s --to %s`" % (self.fea, b), txt)
            self.assertNotRegex(txt, r"cs-estado iniciar %s`" % self.fea)
        self.assertEqual(hcore.load_board(self.root)["tree"][self.fea].get("sprint"), a)  # nada foi movido
        # saída 1: replanejar a story na sprint da feature
        cs_ok(self.root, "plan", self.us, "--sprint", a)
        self.segue([("start", self.fea)])


class SprintComStoryPlanejada(unittest.TestCase):
    """ready_to_close da sprint conta a story planejada por referência (aberta ou fechada) como filho."""

    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.spr = new_id(self.root, "sprint", "--meta", "meta da Ana")
        cs_ok(self.root, "start", self.spr)
        self.fea = new_id(self.root, "feature", "--title", "F", "--backlog", "--aceite", RED)
        self.us = new_id(self.root, "story", "--tipo", "US", "--title", "S", "--feature", self.fea, "--agents", AG,
                         "--agents", "dev-users", "--verify-cmd", VERIFY, "--como", "a", "--quero", "b",
                         "--para", "c", "--criterio", C1)
        self.tasks = story_tasks(self.root, self.us)
        cs_ok(self.root, "plan", self.us, "--sprint", self.spr)

    def tearDown(self):
        fixture.rm(self.root)

    def sugere(self, iid):
        return iid in re.findall(r"cs-estado fechar (\S+?)`? --resumo", cs_ok(self.root, "next"))

    def test_story_planejada_aberta_nao_deixa_sugerir_a_sprint(self):
        self.assertFalse(self.sugere(self.spr))

    def test_story_planejada_fechada_deixa_sugerir_e_o_close_roda(self):
        for t in self.tasks:
            cs_ok(self.root, "drop", t, "--reason", WHY)
        cs_ok(self.root, "close", self.us, "--summary", "fechado pela Ana")
        self.assertTrue(self.sugere(self.spr))
        cs_ok(self.root, "close", self.spr, "--summary", "fechado pela Ana")


if __name__ == "__main__":
    unittest.main()
