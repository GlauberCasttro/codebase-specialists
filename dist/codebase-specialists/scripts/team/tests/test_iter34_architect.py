"""iter34 CA-08 — o architect sempre nasce com docs/adr/** e tools de escrita, mesmo sem docs/ no repo."""
import os
import shutil
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth  # noqa: E402

from cslib import json5io, paths  # noqa: E402
from team.derive import derive  # noqa: E402


def _architect(sem_docs, sem_ops=False, keep=False):
    root = synth.make_repo()
    if sem_docs:
        shutil.rmtree(os.path.join(root, "docs"))
        inv = paths.fact_file(root, "inventory")
        with open(inv, encoding="utf-8") as fh:
            data = json5io.loads(fh.read())
        data["files"] = [f for f in data["files"] if not f["path"].startswith("docs/")]
        with open(inv, "w", encoding="utf-8") as fh:
            fh.write(json5io.dumps(data))
    if sem_ops:
        for rel in (".github", "Dockerfile"):
            full = os.path.join(root, rel)
            shutil.rmtree(full) if os.path.isdir(full) else os.remove(full)
        inv = paths.fact_file(root, "inventory")
        with open(inv, encoding="utf-8") as fh:
            data = json5io.loads(fh.read())
        data["files"] = [f for f in data["files"] if not f["path"].startswith(".github/")
                         and f["path"] != "Dockerfile"]
        with open(inv, "w", encoding="utf-8") as fh:
            fh.write(json5io.dumps(data))
    derive(root)
    with open(os.path.join(root, ".swarm", "projeto", "time.json5"), encoding="utf-8") as fh:
        team = json5io.loads(fh.read())
    arch = [a for a in team["agents"] if a["name"] == "architect"][0]
    if keep:
        return arch, team, root
    synth.cleanup(root)
    return arch, team


class ArchitectSempreEscreveAdr(unittest.TestCase):
    def test_sem_docs_territorio_adr_e_escrita(self):
        a, team = _architect(True)
        self.assertIn("docs/adr/**", a["territory"])
        self.assertIn("Write", a["tools"])
        self.assertIn("Edit", a["tools"])
        outros = [b["name"] for b in team["agents"] if b["name"] != "architect"
                  and any(t.startswith("docs/adr") for t in b.get("territory") or [])]
        self.assertEqual(outros, [])

    def test_sem_docs_e_sem_ops_architect_ganha_config_e_adr(self):
        a, team = _architect(True, sem_ops=True)
        self.assertNotIn("ops", [b["name"] for b in team["agents"]])
        self.assertIn("README.md", a["territory"])
        self.assertIn("docs/adr/**", a["territory"])
        self.assertIn("Write", a["tools"])
        self.assertIn("Edit", a["tools"])

    def test_com_docs_continua_com_territorio_e_escrita(self):
        a, _ = _architect(False)
        self.assertTrue(a["territory"])
        self.assertIn("Write", a["tools"])


class SementeAdrNaoDerrubaG2(unittest.TestCase):
    """Defeito pós-revisão: a semente docs/adr/** sem arquivo virava citação inexistente (G2 25/26) e warn da regra 3."""

    def setUp(self):
        self.arch, self.team, self.root = _architect(True, keep=True)

    def tearDown(self):
        synth.cleanup(self.root)

    def test_semente_marcada_e_ratio_um(self):
        from probes.existence import existence_report
        self.assertIn("docs/adr/**", self.arch["territory"])
        self.assertEqual(self.arch.get("seeded"), ["docs/adr/**"])
        rep = existence_report(self.root, self.team)
        self.assertEqual(rep["agents"]["architect"]["missing"], [])
        self.assertEqual(rep["agents"]["architect"]["ratio"], 1.0)
        self.assertEqual(rep["ratio"], 1.0)

    def test_glob_nao_semeado_sem_arquivo_continua_faltante(self):
        import copy
        from probes.existence import existence_report
        team = copy.deepcopy(self.team)
        arch = [a for a in team["agents"] if a["name"] == "architect"][0]
        arch["territory"].append("naoexiste/**")  # não semeado
        rep = existence_report(self.root, team)
        vals = [m["value"] for m in rep["agents"]["architect"]["missing"]]
        self.assertEqual(vals, ["naoexiste/**"])
        # semente fora do território não é brecha
        arch["seeded"] = ["docs/adr/**", "outro/**"]
        arch["territory"].remove("naoexiste/**")
        arch["territory"].append("outro/**")
        arch["seeded"] = ["docs/adr/**", "fora/**"]
        rep = existence_report(self.root, team)
        self.assertEqual([m["value"] for m in rep["agents"]["architect"]["missing"]], ["outro/**"])
        # semente arbitrária no território (time editado à mão) não esconde glob sem arquivo
        arch["seeded"] = ["docs/adr/**", "outro/**"]
        rep = existence_report(self.root, team)
        self.assertEqual([m["value"] for m in rep["agents"]["architect"]["missing"]], ["outro/**"])
        # semente em outro agente não vale
        dev = [a for a in team["agents"] if a["name"] not in ("architect",) and a.get("kind") == "dev"][0]
        dev["territory"] = list(dev.get("territory") or []) + ["nao/existe/**"]
        dev["seeded"] = ["nao/existe/**"]
        rep = existence_report(self.root, team)
        self.assertIn("nao/existe/**", [m["value"] for m in rep["agents"][dev["name"]]["missing"]])

    def test_validate_sem_warn_da_semente(self):
        from team.validate import validate
        out = validate(self.root, stage="final", team=self.team, write=False)
        w3 = " ".join(out["rules"]["3"]["warnings"])
        self.assertNotIn("docs/adr/**", w3)
        self.assertEqual(out["rules"]["5"]["errors"], [])
        import copy
        team = copy.deepcopy(self.team)
        [a for a in team["agents"] if a["name"] == "architect"][0].pop("seeded")
        out = validate(self.root, stage="final", team=team, write=False)
        self.assertIn("docs/adr/**", " ".join(out["rules"]["3"]["warnings"]))
        self.assertTrue(out["rules"]["5"]["errors"])

    def test_com_docs_adr_real_nao_marca_semente(self):
        a, _ = _architect(False)
        self.assertNotIn("seeded", a)


if __name__ == "__main__":
    unittest.main()
