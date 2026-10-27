"""iter27 (0.15.0): entrada do catálogo (harness + item-status + emit); versão relativa à VERSION."""
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


def _vt(s):
    return tuple(int(x) for x in s.strip().split("."))


def _txt():
    return open(os.path.join(SKILL, "references", "migrations.json5"), encoding="utf-8").read()


def _tos(txt):
    return [m.group(1) for m in re.finditer(r'to:\s*"([\d.]+)"', txt)]


def _bloco(txt, to):
    i = txt.index('to: "%s"' % to)
    j = txt.find("\n  },", i)
    return txt[i:j if j > 0 else len(txt)]


class TestCatalogo0150(unittest.TestCase):
    def test_version_nao_menor_que_0150(self):
        v = open(os.path.join(SKILL, "VERSION"), encoding="utf-8").read()
        self.assertGreaterEqual(_vt(v), (0, 15, 0))

    def test_uma_entrada_0150(self):
        self.assertEqual(_tos(_txt()).count("0.15.0"), 1)

    def test_entrada_0150_e_a_ultima_ate_a_version(self):
        tos = _tos(_txt())
        self.assertEqual(tos, sorted(tos, key=_vt))
        v = open(os.path.join(SKILL, "VERSION"), encoding="utf-8").read().strip()
        self.assertEqual(tos[-1], v)

    def test_actions_na_ordem(self):
        blk = _bloco(_txt(), "0.15.0")
        kinds = re.findall(r'kind:\s*"([\w-]+)"', blk)
        self.assertEqual(kinds, ["harness", "item-status", "emit"])

    def test_why_sem_events_jsonl_solto(self):
        blk = _bloco(_txt(), "0.15.0")
        for m in re.finditer(r"events\.jsonl", blk):
            self.assertTrue(blk[:m.end()].endswith(".swarm/events.jsonl"), blk[max(0, m.start() - 20):m.end()])

    def test_doc_do_upgrade_tem_a_secao_e_cita_include_emitted(self):
        d = open(os.path.join(SKILL, "docs", "09-upgrade.md"), encoding="utf-8").read()
        self.assertIn("## Migração 0.15.0", d)
        self.assertIn("--include-emitted", d)


if __name__ == "__main__":
    unittest.main()
