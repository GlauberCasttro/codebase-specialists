"""iter28 (0.16.0): `new story --type US` aplica o DoR da história (critério + história) antes de criar; nada é criado
na recusa; US completa e FIX com --fixes inexistente seguem criando."""
import unittest

import fixture
import hcore
from test_iter23_arvore import AG, C1, VERIFY, cs, new_id

HIST = ["--como", "a", "--quero", "b", "--para", "c"]


def tree(root):
    return sorted(hcore.load_board(root)["tree"])


class DorStory(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs(self.root, "init")
        self.fea = new_id(self.root, "feature", "--title", "F", "--backlog", "--aceite", "python3 -m unittest tests.test_red")

    def tearDown(self):
        fixture.rm(self.root)

    def story(self, agents, extra, dry=False):
        a = ["new", "story", "--tipo", "US", "--title", "S", "--feature", self.fea, "--verify-cmd", VERIFY]
        for g in agents:
            a += ["--agents", g]
        return cs(self.root, *(a + extra + (["--dry-run"] if dry else [])))

    def recusa(self, agents, extra, linhas, dry=False):
        antes = tree(self.root)
        r = self.story(agents, extra, dry)
        self.assertEqual(r[0], 1, r[1] + r[2])
        for ln in linhas:
            self.assertIn(ln, r[1] + r[2])
        self.assertEqual(tree(self.root), antes)

    def test_sem_criterio_um_agente(self):
        self.recusa([AG], HIST, ["US sem critério de aceite"])

    def test_sem_historia_varios_agentes(self):
        self.recusa([AG, "dev-users"], ["--criterio", C1], ["US sem --as-a", "US sem --i-want", "US sem --so-that"])

    def test_dry_run(self):
        self.recusa([AG], [], ["US sem critério de aceite", "US sem --as-a"], dry=True)

    def test_us_completa_segue_criando(self):
        for ag in ([AG], [AG, "dev-users"]):
            r = self.story(ag, HIST + ["--criterio", C1])
            self.assertEqual(r[0], 0, r[1] + r[2])


if __name__ == "__main__":
    unittest.main()
