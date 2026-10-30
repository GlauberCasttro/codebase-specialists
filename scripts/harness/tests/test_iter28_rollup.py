"""iter28 (0.16.0): status da story composta pelo rollup das tasks e `next` sugerindo fechar o que está pronto."""
import json
import re
import unittest

import fixture
import hcore
import tree
from test_iter23_arvore import AG, C1, VERIFY, cs, cs_ok, item, new_id

WHY = "motivo da Ana"
SUMMARY = "fechado pela Ana"


def story_tasks(root, sid):
    return sorted(i for i, x in hcore.load_board(root)["tree"].items()
                  if x["kind"] == "task" and i.startswith(sid + "/"))


def status_gravado(root, iid):
    it = hcore.load_board(root)["tree"][iid]
    with open(tree.tree_root(root) + "/" + it["path"], encoding="utf-8") as f:
        return json.loads(f.read())["status"]


def eventos(root):
    recs, _, _ = hcore.read_chain(hcore.state_paths(root)["events"])
    return recs


def sugestoes(out):
    return set(re.findall(r"cs-state close (\S+?)`? --summary", out))


class Rollup(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.spr = new_id(self.root, "sprint", "--meta", "meta da Ana")
        cs_ok(self.root, "start", self.spr)
        self.fea = new_id(self.root, "feature", "--title", "F", "--sprint", self.spr, "--aceite", "false")
        self.us = new_id(self.root, "story", "--tipo", "US", "--title", "S", "--feature", self.fea, "--agents", AG,
                         "--agents", "dev-users", "--verify-cmd", VERIFY, "--como", "a", "--quero", "b",
                         "--para", "c", "--criterio", C1)
        cs_ok(self.root, "start", self.fea)
        self.tasks = story_tasks(self.root, self.us)

    def tearDown(self):
        fixture.rm(self.root)

    def test_pre_condicao(self):
        self.assertEqual(len(self.tasks), 2)

    def test_story_sem_task_iniciada_e_todo_e_valida(self):
        self.assertEqual(status_gravado(self.root, self.us), "TODO")
        tv = tree.load_view(self.root)
        self.assertEqual(tree.status_of(tv, tv.items[self.us]), "a fazer")
        cs_ok(self.root, "validate", "--strict")
        for k in (self.spr, self.fea):
            self.assertEqual(status_gravado(self.root, k), "ACTIVE")
        self.assertNotIn(self.us, sugestoes(cs_ok(self.root, "next")))  # nada feito: não sugere fechar

    def test_uma_task_fechada_deixa_a_story_ativa_sem_evento_novo(self):
        antes = len(eventos(self.root))
        cs_ok(self.root, "drop", self.tasks[0], "--reason", WHY)
        novos = eventos(self.root)[antes:]
        self.assertTrue(novos)  # o drop gravou o(s) seu(s) evento(s)
        self.assertTrue(any(r.get("entity") == self.tasks[0] for r in novos))
        self.assertFalse([r for r in novos if r.get("entity") == self.us])  # a story não ganhou evento
        self.assertEqual(status_gravado(self.root, self.us), "ACTIVE")
        self.assertEqual(status_gravado(self.root, self.tasks[1]), "TODO")
        self.assertNotIn(self.us, sugestoes(cs_ok(self.root, "next")))  # ainda há task aberta
        cs_ok(self.root, "validate", "--strict")

    def test_todas_descartadas_story_pronta_e_o_close_sugerido_roda(self):
        for t in self.tasks:
            cs_ok(self.root, "drop", t, "--reason", WHY)
        self.assertEqual(status_gravado(self.root, self.us), "ACTIVE")
        self.assertIn(self.us, sugestoes(cs_ok(self.root, "next")))
        cs_ok(self.root, "close", self.us, "--summary", SUMMARY)
        self.assertEqual(status_gravado(self.root, self.us), "DONE")
        self.assertIn(self.fea, sugestoes(cs_ok(self.root, "next")))  # a feature da frente segue sugerida
        cs_ok(self.root, "validate", "--strict")

    def test_reopen_tira_a_story_da_sugestao(self):
        for t in self.tasks:
            cs_ok(self.root, "drop", t, "--reason", WHY)
        code, out, err = cs(self.root, "reopen", self.tasks[0], "--reason", WHY)
        self.assertEqual(code, 0, out + err)
        self.assertNotIn(self.us, sugestoes(cs_ok(self.root, "next")))
        self.assertEqual(status_gravado(self.root, self.us), "ACTIVE")


if __name__ == "__main__":
    unittest.main()
