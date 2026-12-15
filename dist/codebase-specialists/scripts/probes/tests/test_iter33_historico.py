"""iter33 task 02 — `history_unsafe` recusa só pelo layout desta skill (legado/zona), `.swarm` arquivo ou git falho."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "team", "tests"))
from probes import exam  # noqa: E402

ENV = dict(os.environ, GIT_AUTHOR_NAME="Ana", GIT_AUTHOR_EMAIL="ana@example.com", GIT_COMMITTER_NAME="Ana",
           GIT_COMMITTER_EMAIL="ana@example.com", GIT_CONFIG_NOSYSTEM="1")


def git(cwd, *args):
    subprocess.run(["git", "-C", cwd, "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"] + list(args),
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV)


class _RepoCase(unittest.TestCase):
    """Base só com setUp/tearDown/helpers (sem testes): repositório git mínimo em tempdir."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="cs-hist-")
        git(self.root, "init", "-q")
        with open(os.path.join(self.root, "a.txt"), "w") as fh:
            fh.write("x\n")
        git(self.root, "add", "--", "a.txt")
        git(self.root, "commit", "-q", "-m", "base")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def commit(self, rel):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            fh.write("Ana\n")
        git(self.root, "add", "-f", "--", rel)
        git(self.root, "commit", "-q", "-m", "swarm")


class HistoryUnsafe(_RepoCase):
    def test_no_swarm_is_safe(self):
        self.assertIsNone(exam.history_unsafe(self.root))

    def test_other_tool_is_safe(self):
        self.commit(".swarm/fabrica/plano.md")
        self.commit(".swarm/fabrica/fila/tarefa-1.json")
        self.assertIsNone(exam.history_unsafe(self.root))

    def test_legacy_and_zone_refuse_citing_path(self):
        for rel in (".swarm/probes/bank.json5", ".swarm/team.json5", ".swarm/regeneracao/sondas/x.md",
                    ".swarm/projeto/time.json5"):
            with self.subTest(rel=rel):
                self.tearDown()
                self.setUp()
                self.commit(rel)
                why = exam.history_unsafe(self.root)
                self.assertTrue(why and rel in why, why)

    def test_swarm_as_file_refuses(self):
        with open(os.path.join(self.root, ".swarm"), "w") as fh:
            fh.write("arquivo\n")
        git(self.root, "add", "-f", "--", ".swarm")
        git(self.root, "commit", "-q", "-m", "arquivo")
        self.assertIn("arquivo", exam.history_unsafe(self.root))

    def test_git_failure_refuses(self):
        self.assertIn("git log falhou", exam.history_unsafe(os.path.join(self.root, "nao-existe")))

    def test_old_name_delegates(self):
        self.assertTrue(callable(exam._history_unsafe))
        self.assertIsNot(exam._history_unsafe, exam.history_unsafe)
        self.assertEqual(exam._history_unsafe(self.root), exam.history_unsafe(self.root))
        self.assertEqual(exam._history_unsafe(os.path.join(self.root, "nao-existe")),
                         exam.history_unsafe(os.path.join(self.root, "nao-existe")))


class GenerateHistoryReason(_RepoCase):
    """generate usa o MESMO critério do exam-pack (task 03): motivo gravado em history_probes; sem motivo, emitted."""

    def test_clean_repo_emits(self):
        from probes import generate
        self.assertIsNone(generate._history_reason(self.root))
        self.assertEqual(generate.history_status(None), {"emitted": True})

    def test_layout_path_reason_matches_exam(self):
        from probes import generate
        self.commit(".swarm/probes/bank.json5")
        why = generate._history_reason(self.root)
        self.assertEqual(why, exam.history_unsafe(self.root))
        self.assertEqual(generate.history_status(why), {"emitted": False, "reason": why})

    def test_non_repo_target_reason_mentions_git(self):
        from probes import generate
        plain = tempfile.mkdtemp(prefix="cs-nogit-")
        try:
            self.assertIn("git", generate._history_reason(plain))
        finally:
            shutil.rmtree(plain, ignore_errors=True)


class PackageHistoryIsolation(unittest.TestCase):
    """Alvo com `.swarm/` desta skill commitado no histórico: generate e rotate não emitem sonda `history`
    e mantêm o total por agente do alvo limpo (CA-01)."""

    def setUp(self):
        import synth
        from team.derive import derive
        self.synth = synth
        self.root = synth.make_repo()
        git(self.root, "init", "-q")
        with open(os.path.join(self.root, ".git", "info", "exclude"), "a") as fh:
            fh.write(".swarm/\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "initial")
        with open(os.path.join(self.root, "src", "billing", "tax.py"), "a") as fh:
            fh.write("# fix rounding\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "fix rounding in tax")
        derive(self.root)

    def tearDown(self):
        self.synth.cleanup(self.root)

    @staticmethod
    def _per_agent(bank):
        n = {}
        for p in bank["probes"]:
            n[p["agent"]] = n.get(p["agent"], 0) + 1
        return n

    def _commit_layout_path(self):
        rel = ".swarm/regeneracao/sondas/x.md"  # caminho do layout desta skill (zona), só no histórico
        full = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as fh:
            fh.write("Ana\n")
        git(self.root, "add", "-f", "--", rel)
        git(self.root, "commit", "-q", "-m", "versionou layout")
        git(self.root, "rm", "-q", "--cached", "--", rel)
        git(self.root, "commit", "-q", "-m", "tirou do índice")
        os.remove(full)

    def test_generate_and_rotate_emit_no_history_when_layout_in_history(self):
        from probes.generate import generate, rotate
        ref = generate(self.root)
        hist = [p for p in ref["probes"] if p["type"] == "history"]
        self.assertTrue(hist, "pré-condição: alvo limpo gera sonda history")
        self.assertEqual(ref["history_probes"], {"emitted": True})
        agent = hist[0]["agent"]
        ref_rot = rotate(self.root, agent)[0]
        ref_rot_n = sum(1 for p in ref_rot["probes"] if p["agent"] == agent)
        self._commit_layout_path()
        bank = generate(self.root)
        self.assertIs(bank["history_probes"]["emitted"], False)
        self.assertTrue(bank["history_probes"].get("reason"))
        self.assertFalse([p for p in bank["probes"] if p["type"] == "history"])
        self.assertEqual(self._per_agent(bank), self._per_agent(ref))
        rb = rotate(self.root, agent)[0]
        self.assertIs(rb["history_probes"]["emitted"], False)
        self.assertFalse([p for p in rb["probes"] if p["type"] == "history"])
        self.assertEqual(sum(1 for p in rb["probes"] if p["agent"] == agent), ref_rot_n)


if __name__ == "__main__":
    unittest.main()
