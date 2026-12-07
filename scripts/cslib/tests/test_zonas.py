"""cslib.zonas — detector do layout ANTIGO da `.swarm/` (D-85): derivado do mapa `pastas`, mesma regra do upgrade.
Controles anti-vácuo: cada "falso" tem um par "verdadeiro" no mesmo formato de alvo."""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from cslib import paths, zonas  # noqa: E402


def w(root, rel, txt="x\n"):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(txt)


class LayoutAntigo(unittest.TestCase):
    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix="cs-zonas-"))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.sd = os.path.join(self.root, ".swarm")

    def test_constantes_espelham_paths(self):
        self.assertEqual(zonas.STATE_DIR, paths.STATE_DIR)

    def test_swarm_inexistente_e_falso(self):
        self.assertEqual(zonas.entradas_antigas(self.sd), [])
        self.assertFalse(zonas.layout_antigo(self.root))
        self.assertEqual(zonas.achados_layout_antigo(self.root), [])

    def test_antigo_state_team_harness_e_verdadeiro_e_lista(self):
        w(self.root, ".swarm/state/board.json5", "{}\n")
        w(self.root, ".swarm/team.json5", "{}\n")
        w(self.root, ".swarm/harness/guard.py", "# motor\n")
        w(self.root, ".swarm/.gitignore", "__pycache__/\n")
        self.assertEqual(zonas.entradas_antigas(self.sd), ["harness", "state", "team.json5"])
        self.assertTrue(zonas.layout_antigo(self.root))
        self.assertEqual(zonas.achados_layout_antigo(self.root), [".swarm/harness/", ".swarm/state/", ".swarm/team.json5"])

    def test_alvo_nas_zonas_e_falso(self):
        for rel in ("projeto/time.json5", "projeto/execucao.json5", "trabalho/estado/board.json5",
                    "motor/harness/guard.py", "regeneracao/manifesto-emit.json5", "docs/brief-schema.json5",
                    "LEIA-ME.md", ".gitignore"):
            w(self.root, ".swarm/" + rel)
        self.assertEqual(zonas.entradas_antigas(self.sd), [])
        self.assertFalse(zonas.layout_antigo(self.root))
        w(self.root, ".swarm/events.jsonl", "{}\n")       # par: um único resíduo antigo junto das zonas já conta
        self.assertEqual(zonas.entradas_antigas(self.sd), ["events.jsonl"])

    def test_so_pastas_fixas_e_gitignore_e_falso(self):
        w(self.root, ".swarm/pastas_fixas/leia.md")
        w(self.root, ".swarm/.gitignore", "__pycache__/\n")
        w(self.root, ".swarm/notas.md", "do usuário\n")    # arquivo solto do usuário fora do mapa não é antigo
        self.assertEqual(zonas.entradas_antigas(self.sd), [])
        self.assertFalse(zonas.layout_antigo(self.root))

    def test_pai_de_chave_composta_so_com_filho_mapeado(self):
        w(self.root, ".swarm/emit/notas.md")                # `emit/` só com coisa do usuário: fica
        self.assertEqual(zonas.entradas_antigas(self.sd), [])
        w(self.root, ".swarm/emit/manifest.json5", "{}\n")  # par: o manifesto antigo do emit marca
        self.assertEqual(zonas.entradas_antigas(self.sd), ["emit"])

    def test_legado_specialists_e_antigo(self):
        w(self.root, paths.LEGACY_STATE_DIR + "/team.json5", "{}\n")
        self.assertTrue(zonas.layout_antigo(self.root))
        self.assertEqual(zonas.achados_layout_antigo(self.root), [paths.LEGACY_STATE_DIR + "/"])

    def test_swarm_symlink_nao_e_lida(self):
        alvo = os.path.join(self.root, "fora")
        w(self.root, "fora/state/board.json5", "{}\n")
        os.symlink(alvo, self.sd)
        self.assertEqual(zonas.entradas_antigas(self.sd), [])

    def test_mensagem_cita_achados_e_upgrade(self):
        msg = zonas.mensagem_layout_antigo("cs.py emit", [".swarm/state/", ".swarm/team.json5"])
        for s in (".swarm/state/", ".swarm/team.json5", "cs.py upgrade", "cs.py upgrade --apply", "nada foi escrito"):
            self.assertIn(s, msg)


if __name__ == "__main__":
    unittest.main()
