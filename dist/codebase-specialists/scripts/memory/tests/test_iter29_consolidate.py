"""iter29 CA-05: backfill/consolidate leem o log e as tasks do estado em árvore; board plano igual a hoje."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "harness", "tests"))
import fixture  # noqa: E402
import hcore  # noqa: E402
import mem  # noqa: E402

EV = {"seq": 1, "at": "2026-01-01T00:00:00Z", "actor": "tech-lead", "type": "delegation.dispatch",
      "entity": "T-1", "ops": [], "data": {"args": {}}}
TASK = {"id": "T-1", "title": "desconto da Ana", "agent": "dev-billing", "status": "REJECTED", "attempts": 1,
        "allowed_paths": ["src/billing/*"], "reject_reason": "cupom da Ana aplicado depois do frete"}


def _jl(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


class TestEpisodeView(unittest.TestCase):
    def test_evento_cru_vira_episodio(self):
        ep = mem._episode_view(EV, {"id": "T-1", "attempts": 2})
        self.assertEqual((ep["type"], ep["task"], ep["data"]["attempt"]), ("dispatch", "T-1", 2))
        self.assertIsNotNone(mem.episode_from_event(ep, {"title": "x"}))

    def test_op_malformada_nao_quebra(self):
        ev = dict(EV, ops=[["set", "task"], ["create"], ["set", "T-1", "gate_report", {}]])
        self.assertEqual(mem._episode_view(ev)["type"], "dispatch")


class TestPlano(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)

    def tearDown(self):
        fixture.rm(self.root)

    def test_plano_le_os_caminhos_de_hoje(self):
        mp = mem.mem_paths(self.root)
        self.assertFalse(hcore.tree_mode(self.root))
        os.makedirs(os.path.dirname(mp["board"]), exist_ok=True)
        with open(mp["board"], "w", encoding="utf-8") as f:
            json.dump({"tasks": [TASK]}, f)
        _jl(mp["events"], [EV])
        self.assertEqual(hcore.state_paths(self.root)["events"], mp["events"])
        self.assertEqual(mem.consolidate(self.root)["lessons_added"], 1)
        self.assertEqual(mem.backfill_episodes(self.root), 0)  # já reconstruído pela consolidação

    def test_plano_sem_estado_zero(self):
        self.assertEqual(mem.consolidate(self.root),
                         {"episodes_backfilled": 0, "lessons_added": 0, "promoted": 0})


class TestArvore(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        _jl(os.path.join(self.root, hcore.STATE_DIR, "trabalho", "eventos.jsonl"), [])

    def tearDown(self):
        fixture.rm(self.root)

    def test_log_vazio_da_arvore_zero(self):
        self.assertTrue(hcore.tree_mode(self.root))
        self.assertEqual(mem.consolidate(self.root),
                         {"episodes_backfilled": 0, "lessons_added": 0, "promoted": 0})

    def test_arvore_le_o_log_e_as_tasks_da_projecao(self):
        sp = hcore.state_paths(self.root)
        _jl(sp["events"], [EV])
        board = {"schema_version": hcore.SCHEMA_VERSION, "tasks": [TASK]}
        orig = hcore.load_board
        hcore.load_board = lambda root: dict(board)
        try:
            r = mem.consolidate(self.root)
        finally:
            hcore.load_board = orig
        self.assertEqual((r["episodes_backfilled"], r["lessons_added"]), (1, 1))

    def test_arvore_sem_projecao_nao_quebra(self):
        _jl(hcore.state_paths(self.root)["events"], [EV])
        self.assertEqual(mem.consolidate(self.root)["lessons_added"], 0)


if __name__ == "__main__":
    unittest.main()
