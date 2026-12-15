"""iter27 task 04 — `--include-emitted` autoriza escrita fora de .swarm/; `--allow-outside` é alias depreciado."""
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CS = os.path.join(SCRIPTS, "cs.py")
EMIT_CLI = os.path.join(SCRIPTS, "emit", "cli.py")
HARNESS_CLI = os.path.join(SCRIPTS, "harness", "cli.py")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)


def run(script, *args):
    r = subprocess.run([sys.executable, script] + list(args), capture_output=True, text=True, timeout=120)
    return r.returncode, r.stdout, r.stderr


def cs(*args):
    return run(CS, *args)


def deprec_lines(err):
    return [l for l in err.splitlines() if "deprec" in l.lower()]


class IncludeEmitted(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        subprocess.run(["git", "init", "-q", self.root], check=True)
        with open(os.path.join(self.root, "app.py"), "w") as f:
            f.write("x = 1\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_help_shows_new_name_only(self):
        for cmd in (["emit"], ["upgrade"], ["harness", "install"]):
            code, out, _ = cs(*(cmd + ["--help"]))
            self.assertEqual(code, 0)
            self.assertIn("--include-emitted", out)
            self.assertNotIn("--allow-outside", out)

    def test_alias_accepted_with_deprecation(self):
        code, _, err = cs("upgrade", "--target", self.root, "--allow-outside")
        self.assertIn(code, (0, 2, 3))
        lines = [l for l in err.splitlines() if "deprec" in l.lower()]
        self.assertEqual(len(lines), 1)
        self.assertIn("--allow-outside", lines[0])
        self.assertIn("--include-emitted", lines[0])

    def test_new_name_no_warning(self):
        _, _, err = cs("upgrade", "--target", self.root, "--include-emitted")
        self.assertNotIn("deprec", err.lower())


    # ciclo 2 — o aviso nasce no PARSER: vale para as entradas diretas, para a abreviação e é UMA linha por chamada
    def assertOneWarning(self, err):
        lines = deprec_lines(err)
        self.assertEqual(len(lines), 1, err)
        self.assertIn("--allow-outside", lines[0])
        self.assertIn("--include-emitted", lines[0])

    def test_emit_cli_direct_alias_warns(self):
        _, _, err = run(EMIT_CLI, "--target", self.root, "--dry-run", "--allow-outside")
        self.assertOneWarning(err)

    def test_harness_cli_direct_alias_warns(self):
        code, _, err = run(HARNESS_CLI, "install", "--target", self.root, "--allow-outside", "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertOneWarning(err)

    def test_abbreviated_alias_warns(self):
        code, _, err = cs("--target", self.root, "upgrade", "--allow")
        self.assertIn(code, (0, 2, 3))
        self.assertOneWarning(err)

    def test_repeated_alias_single_line(self):
        _, _, err = cs("upgrade", "--target", self.root, "--allow-outside", "--allow-outside")
        self.assertOneWarning(err)
        code, _, err = run(HARNESS_CLI, "install", "--target", self.root, "--allow-outside", "--allow-outside",
                           "--dry-run")
        self.assertEqual(code, 0, err)
        self.assertOneWarning(err)

    def test_init_alias_warns_once(self):
        _, _, err = cs("init", "--target", self.root, "--check", "--allow-outside")
        self.assertOneWarning(err)

    def test_new_name_no_warning_direct_entries(self):
        _, _, err = run(EMIT_CLI, "--target", self.root, "--dry-run", "--include-emitted")
        self.assertEqual(deprec_lines(err), [])
        _, _, err = run(HARNESS_CLI, "install", "--target", self.root, "--include-emitted", "--dry-run")
        self.assertEqual(deprec_lines(err), [])


class EventsPathInPlan(unittest.TestCase):
    """Toda ocorrência de events.jsonl em texto do plano/apply termina em .swarm/events.jsonl."""

    def test_state_format_describe_full_path(self):
        import re
        from upgrade import core
        txt = core.describe({"kind": "state-format"})
        self.assertIn(".swarm/events.jsonl", txt)
        self.assertEqual(re.findall(r"(?<!\.swarm/)events\.jsonl", txt), [])

    def test_all_describes_full_path(self):
        import re
        from upgrade import core
        for kind in ("state-format", "state-tree", "item-status", "rename-dir"):
            txt = core.describe({"kind": kind, "layers": [], "argv": []})
            self.assertEqual(re.findall(r"(?<!\.swarm/)events\.jsonl", txt), [], kind)
        for line in core.PRESERVED:
            self.assertEqual(re.findall(r"(?<!\.swarm/)events\.jsonl", line), [], line)


if __name__ == "__main__":
    unittest.main()
