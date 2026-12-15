"""iter30 (0.18.0): entrada do catálogo (só harness) e seção do docs; ancorado na 0.17.0; só o que é 'VERSION atual' (VERSION > 0.17.0, catálogo e README em dia) é relativo à VERSION."""
import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OLD = (0, 17, 0)


def _vt(s):
    return tuple(int(x) for x in s.strip().split("."))


def _txt():
    return open(os.path.join(SKILL, "references", "migrations.json5"), encoding="utf-8").read()


def _tos(txt):
    return [m.group(1) for m in re.finditer(r'to:\s*"([\d.]+)"', txt)]


def _version():
    return open(os.path.join(SKILL, "VERSION"), encoding="utf-8").read().strip()


def _bloco(txt, to):
    i = txt.index('to: "%s"' % to)
    j = txt.find("\n  },", i)
    return txt[i:j if j > 0 else len(txt)]


class TestCatalogo0180(unittest.TestCase):
    def test_version_maior_que_0170(self):
        self.assertGreater(_vt(_version()), OLD)

    def test_uma_entrada_nova_acima_da_0170_e_leva_a_version(self):
        novas = [t for t in _tos(_txt()) if OLD < _vt(t) <= (0, 18, 0)]
        self.assertEqual(novas, ["0.18.0"])

    def test_catalogo_version_igual_a_version(self):
        m = re.search(r'^\s*version:\s*"([\d.]+)"', _txt(), re.M)
        self.assertEqual(m.group(1), _version())

    def test_actions_so_harness(self):
        blk = _bloco(_txt(), "0.18.0")
        self.assertEqual(re.findall(r'kind:\s*"([\w-]+)"', blk), ["harness"])

    def test_entradas_antigas_intactas(self):
        blk = _bloco(_txt(), "0.17.0")
        self.assertEqual(re.findall(r'kind:\s*"([\w-]+)"', blk), ["harness", "emit"])

    def test_doc_do_upgrade_tem_a_secao(self):
        d = open(os.path.join(SKILL, "docs", "09-upgrade.md"), encoding="utf-8").read()
        self.assertIn("## Migração 0.18.0", d)
        self.assertIn("NÃO cobre", d)

    def test_readme_cita_a_version(self):
        r = open(os.path.join(SKILL, "README.md"), encoding="utf-8").read()
        self.assertIn("**%s**" % _version(), r)


if __name__ == "__main__":
    unittest.main()
