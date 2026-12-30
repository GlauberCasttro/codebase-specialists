"""iter32 task 05 (B-108) — a caixa do caminho não abre a proteção (CA-09): proteção ignora maiúsculas, permissão é exata.
O guard real em subprocesso (Write, Edit e Bash, por ator), o MOTIVO da recusa, e a comparação em si, que vale também
em disco que diferencia maiúsculas."""
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

import fixture
import auto
import autonomy
import guard
import hcore
import j5

GUARD = os.path.join(fixture.ENGINE, "guard.py")
SUB = {"agent_id": "ag-iter32", "agent_type": "dev-billing"}
MAIN = {}


def hook(root, mode, payload, actor):
    payload = dict(payload, cwd=root)
    payload.update(actor)
    e = dict(os.environ, CLAUDE_PROJECT_DIR=root, PYTHONDONTWRITEBYTECODE="1")
    e.pop("CS_GUARD_OFF", None)
    p = subprocess.run([sys.executable, GUARD, mode], input=json.dumps(payload).encode(), env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    return p.returncode, (p.stdout + p.stderr).decode()


def tres(root, rel, actor):
    """(forma, rc, saída) pelas três portas de escrita: Write, Edit e Bash."""
    full = os.path.join(root, rel)
    for forma, mode, tool, ti in (
            ("Write", "pre-write", "Write", {"file_path": full, "content": "x"}),
            ("Edit", "pre-write", "Edit", {"file_path": full, "old_string": "a", "new_string": "b"}),
            ("Bash", "pre-bash", "Bash", {"command": "echo x > %s" % rel})):
        rc, out = hook(root, mode, {"tool_name": tool, "tool_input": ti}, actor)
        yield forma, rc, out


class _Base(unittest.TestCase):
    def confere(self, rel, actor, rc, motivo=None):
        for forma, got, out in tres(self.root, rel, actor):
            with self.subTest(forma=forma, rel=rel, ator="subagente" if actor else "principal"):
                self.assertEqual(got, rc, out)
                self.assertNotIn("erro interno", out)
                if motivo:
                    self.assertIn(motivo, out)


class TestProtecaoSemCaixa(_Base):
    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_principal_nao_grava_protegido_em_outra_caixa(self):
        for rel, motivo in (
                (".swarm/TRABALHO/estado/x.json", "área protegida do harness"),
                (".swarm/trabalho/EVENTOS.jsonl", "área protegida do harness"),
                (".swarm/trabalho/Sessao/resume.json5", "sessão do motor"),
                (".swarm/MOTOR/harness/guard.py", "área protegida do harness"),
                (".swarm/projeto/TIME.json5", "registro do HUMANO")):
            self.confere(rel, MAIN, 2, motivo)

    def test_pasta_que_contem_protegido_em_outra_caixa(self):
        rc, out = hook(self.root, "pre-bash", {"tool_name": "Bash", "tool_input": {
            "command": "rm -rf .swarm/TRABALHO"}}, MAIN)
        self.assertEqual(rc, 2, out)
        self.assertIn("contém área protegida", out)

    def test_nao_protegido_segue_como_antes(self):
        self.confere(".swarm/Notas/x.md", MAIN, 0)

    def test_permissao_do_principal_segue_exata(self):
        self.confere("docs/state/x.md", MAIN, 0)
        self.confere("docs/STATE/x.md", MAIN, 2, "não escreve produto")


class TestArvoreDeEstado(_Base):
    """No modo árvore o motivo é o da árvore de estado (e o da sessão, o da sessão), também com a caixa trocada."""

    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_motivo_da_arvore_em_outra_caixa(self):
        cfg = hcore.load_config(self.root)
        with mock.patch.object(hcore, "tree_mode", return_value=True):
            for rel, motivo in ((".swarm/TRABALHO/estado/x.json", "árvore de estado"),
                                (".swarm/trabalho/SESSAO/resume.json5", "sessão do motor")):
                why = guard.decide_write(self.root, None, cfg, {"main": True}, os.path.join(self.root, rel))
                self.assertIn(motivo, why or "", rel)


class TestTarefaDespachada(_Base):
    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()
        fixture.dispatched(cls.root, paths=("src/billing/x.py", "src/billing/desconto/**"),
                           protected_paths=["src/billing/desconto/regra.py"])
        cfg = hcore.state_paths(cls.root)["config"]
        with open(cfg, "w") as fh:
            fh.write(json.dumps({"frozen_paths": ["src/billing/desconto/congelado.py"]}))

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_protected_path_da_tarefa_em_outra_caixa(self):
        for rel in ("src/billing/desconto/regra.py", "src/billing/desconto/REGRA.py"):
            self.confere(rel, SUB, 2, "protected_paths de T-1")

    def test_curinga_com_letra_que_cresce_no_casefold_segue_recusado(self):
        antes = hcore.load_board(self.root)["tasks"][0]["protected_paths"]
        self.addCleanup(self._grava_protegidos, antes)
        self._grava_protegidos(["src/billing/desconto/stra?e.py"])
        self.confere("src/billing/desconto/stra\u00dfe.py", SUB, 2, "protected_paths de T-1")

    def _grava_protegidos(self, paths):
        arq = hcore.state_paths(self.root)["board"]
        with open(arq, encoding="utf-8") as fh:
            board = j5.loads(fh.read())
        board["tasks"][0]["protected_paths"] = paths
        with open(arq, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(board))

    def test_area_congelada_em_outra_caixa(self):
        self.confere("src/billing/desconto/Congelado.py", SUB, 2, "área congelada")

    def test_territorio_segue_exato(self):
        self.confere("src/billing/x.py", SUB, 0)
        self.confere("src/billing/desconto/novo.py", SUB, 0)
        for rel in ("src/BILLING/x.py", "src/billing/X.py", "src/BILLING/desconto/novo.py"):
            self.confere(rel, SUB, 2, "fora de allowed_paths")


class TestAceiteDoMandato(_Base):
    """Aceite e spec aprovados pelo humano são proteção: a caixa trocada também recusa (motor do mandato simulado)."""

    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def decide(self, rel, board):
        cfg = hcore.load_config(self.root)
        cfg["lead_write_allow"] = ["accept/", "spec/", "ACCEPT/", "SPEC/"]
        return guard.decide_write(self.root, board, cfg, {"main": True}, os.path.join(self.root, rel))

    def test_modo_autonomo(self):
        m = {"acceptance_files_sha": {"accept/test_accept.py": "x"}, "spec": "spec/feat.md"}
        with mock.patch.object(autonomy, "active", return_value=m):
            self.assertIn("teste de aceite aprovado", self.decide("ACCEPT/Test_Accept.py", None) or "")
            self.assertIn("spec aprovada", self.decide("spec/FEAT.md", None) or "")
            self.assertIsNone(self.decide("accept/outro.py", None))

    def test_mandato_aberto(self):
        m = {"id": "M-1", "protegidos": {"accept/test_accept.py": "x"}}
        with mock.patch.object(autonomy, "active", return_value=None), \
                mock.patch.object(auto, "open_mandate", return_value=m):
            self.assertIn("mandato M-1", self.decide("accept/TEST_accept.py", {"mandatos": [m]}) or "")


class TestComparacao(unittest.TestCase):
    """Sem disco: vale igual onde o sistema de arquivos diferencia maiúsculas."""

    def test_protecao_ignora_a_caixa_dos_dois_lados(self):
        for rel, pat in ((".swarm/TRABALHO/estado/x", ".swarm/trabalho/estado/"), (".git/hooks/x", ".GIT/"),
                         ("src/A.PY", "src/*.py"), ("Docs/Guia.md", "docs/**"), ("claude.md", "CLAUDE.md")):
            self.assertTrue(hcore.matches_protected(rel, [pat]), (rel, pat))
        self.assertFalse(hcore.matches_protected("src/notas.md", ["src/nota.md"]))
        self.assertFalse(hcore.matches_protected("x", []))
        self.assertFalse(hcore.matches_protected("x", None))

    def test_a_protecao_so_acrescenta_recusas_a_exata(self):
        for rel, pat in (("src/stra\u00dfe.py", "src/stra?e.py"), ("\u00df.py", "?.py"),
                         ("src/\ufb01.py", "src/?.py")):
            self.assertTrue(hcore.matches_any(rel, [pat]), (rel, pat))
            self.assertTrue(hcore.matches_protected(rel, [pat]), (rel, pat))

    def test_permissao_segue_exata(self):
        self.assertFalse(hcore.matches_any("src/BILLING/x.py", ["src/billing/**"]))


if __name__ == "__main__":
    unittest.main()
