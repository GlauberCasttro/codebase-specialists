"""iter29 (0.17.0): save da árvore guarda did/next/blocked/decision; --commit leva só o carimbo; checkpoint na árvore."""
import json
import os
import subprocess
import sys
import unittest

import fixture
import hcore
from test_iter23_arvore import cs_ok

SESSION = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine", "session.py")


def ses(root, *args):
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    p = subprocess.run([sys.executable, SESSION, "--root", root] + list(args), cwd=root, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def stamps(root):
    d = os.path.join(root, hcore.STATE_DIR, "state", "sessoes")
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def git(root, *a):
    return subprocess.run(["git"] + list(a), cwd=root, stdout=subprocess.PIPE).stdout.decode()


class SessaoArvore(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")

    def test_save_grava_campos_e_load_mostra_antes_dos_blocos(self):
        code, out, err = ses(self.root, "save", "--did", "fez a Ana", "--next", "segue a Ana", "--blocked", "trava",
                             "--decision", "decide")
        self.assertEqual(code, 0, err)
        d = os.path.join(self.root, hcore.STATE_DIR, "state", "sessoes")
        with open(os.path.join(d, stamps(self.root)[-1]), encoding="utf-8") as f:
            rec = json.load(f)
        self.assertEqual((rec["did"], rec["next"], rec["blocked"], rec["decision"]),
                         ("fez a Ana", "segue a Ana", "trava", "decide"))
        self.assertEqual(len(rec["blocks"]), 8)
        txt = ses(self.root, "load")[1]
        head = txt[:txt.index("## 1. ")]
        for v in ("fez a Ana", "segue a Ana", "trava", "decide"):
            self.assertIn(v, head)

    def test_recusa_como_board_plano(self):
        for args in (["--did", "x"], ["--did", "x", "--next", ""], ["--did", "A" * 241, "--next", "y"]):
            self.assertEqual(ses(self.root, "save", *args)[0], 1)
        self.assertEqual(stamps(self.root), [])

    def test_sem_argumentos_nao_ganha_campos(self):
        self.assertEqual(ses(self.root, "save")[0], 0)
        d = os.path.join(self.root, hcore.STATE_DIR, "state", "sessoes")
        with open(os.path.join(d, stamps(self.root)[-1]), encoding="utf-8") as f:
            rec = json.load(f)
        self.assertFalse({"did", "next", "blocked", "decision"} & set(rec))

    def test_commit_leva_so_o_carimbo(self):
        with open(os.path.join(self.root, "sujo.txt"), "w") as f:
            f.write("Ana\n")
        self.assertEqual(ses(self.root, "save", "--did", "a", "--next", "b", "--commit")[0], 0)
        files = [x for x in git(self.root, "show", "--name-only", "--format=", "HEAD").split() if x]
        self.assertEqual(len(files), 1)
        self.assertIn("sessoes", files[0])
        self.assertIn("sujo.txt", git(self.root, "status", "--porcelain"))

    def test_checkpoint_na_arvore_grava_carimbo_e_nao_resume(self):
        import autonomy
        autonomy.checkpoint(self.root, {"entity": "T-9"})  # sem mandato ativo: não grava
        self.assertEqual(stamps(self.root), [])
        mandate = {"state": "ACTIVE", "mode": "autonomo", "target": "F", "budget": {}, "counters": {}}
        os.makedirs(os.path.join(self.root, hcore.STATE_DIR, ".engine"), exist_ok=True)
        with open(os.path.join(self.root, hcore.STATE_DIR, ".engine", "autonomy.json"), "w") as f:
            json.dump(mandate, f)
        autonomy.checkpoint(self.root, {"entity": "T-9"})
        self.assertEqual(len(stamps(self.root)), 1)
        self.assertFalse(os.path.exists(os.path.join(self.root, hcore.STATE_DIR, "session", "resume.json5")))


if __name__ == "__main__":
    unittest.main()
