"""Iteração 4 — stages.json5 coerente com a CLI (rodada 3: validate.3 mandava `--out <dir fora do alvo>` enquanto o
SKILL mandava `.swarm/trabalho/temporario/exam`; nenhum texto dizia a regra de GO nem a saída `--allow-non-specialist` do
--fast) e o pacote de `stage load validate` continua ≤ handoff_max_tokens com os textos novos."""
import os
import shutil
import sys
import tempfile
import unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, SCRIPTS)

from stage import engine  # noqa: E402
from cslib import fabrica  # noqa: E402


_FAB = {}


def setUpModule():
    """Os alvos temporários daqui criam a pasta da fábrica: sem CS_FABRICA_DIR (verify ou portão já isolam) usa uma
    fábrica temporária, para não deixar órfãs na do usuário."""
    if not os.environ.get(fabrica.ENV_DIR):
        _FAB["dir"] = tempfile.mkdtemp(prefix="cs-fab-it4-")
        os.environ[fabrica.ENV_DIR] = _FAB["dir"]


def tearDownModule():
    d = _FAB.pop("dir", None)
    if d:
        os.environ.pop(fabrica.ENV_DIR, None)
        shutil.rmtree(d, ignore_errors=True)


class StagesText(unittest.TestCase):
    def setUp(self):
        self.cfg = engine.load_stages()
        self.subs = {s["id"]: s for n in self.cfg["order"] for s in self.cfg["stages"][n]["substages"]}

    def test_exam_pack_inside_specialists_tmp_with_history(self):
        do = self.subs["validate.3"]["do"]
        self.assertIn("{tmp}/exam/<agente>", do)
        self.assertNotIn("fora do alvo>", do)
        self.assertIn("git -C <out>/repo log", do)

    def test_go_rule_and_fast_exit(self):
        self.assertIn("--allow-non-specialist", self.subs["validate.4"]["do"])
        self.assertIn("nao-especialista", self.subs["validate.6"]["do"])
        self.assertIn("NO-GO", self.subs["validate.6"]["do"])

    def test_harness_install_shows_outside_first(self):
        do = self.subs["validate.5"]["do"]
        self.assertIn("--dry-run", do)
        # references/stages.json5 (task 05) ainda cita o alias; aceita os dois até a task 05 trocar o texto
        self.assertTrue("--include-emitted" in do or "--allow-outside" in do)

    def test_validate_package_fits_handoff(self):
        run = {"schema_version": 1, "stages": {n: {"status": "done", "substages": {}} for n in self.cfg["order"]}}
        run["stages"]["validate"] = {"status": "pending", "substages": {}}
        import tempfile
        import shutil
        root = tempfile.mkdtemp(prefix="cs-it4-")
        try:
            from cslib import json5io
            os.makedirs(os.path.dirname(engine.handoff_path(root, "round-table-deep-specialize")), exist_ok=True)
            json5io.dump({"produced": ["x"], "numbers": {"agents": 11}, "pending": []},
                         engine.handoff_path(root, "round-table-deep-specialize"), "teste", target=root)
            pkg, text = engine.load_package(root, self.cfg, run, "validate")
            self.assertLessEqual(engine.est_tokens(text), self.cfg["limits"]["handoff_max_tokens"])
            got = {c["id"]: c["do"] for c in pkg["checklist"]}
            for sid in ("validate.3", "validate.4", "validate.5", "validate.6"):  # o texto novo chega inteiro (sem encolher)
                self.assertEqual(got[sid], self.subs[sid]["do"])
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
