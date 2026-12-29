"""iter35 (CA-02, CA-05): o veredito curto do exame e do painel mora em projeto/aprovacoes/veredito.md (nota, decisão,
data por agente); o verify lê o rastro na pasta da fábrica e, sem ela (outra máquina), o G4 diz NOT_RUN com o motivo."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from helpers import cs as run_cs, synth

from cslib import fabrica, json5io
from cslib.errors import CsError
from cslib.paths import STATE_DIR
from facts import store
from verify import gates as G
from verify import report


def allpass(t, c):
    return [G.gate(g, n, True, "ok", "x") for g, n in G.GATES]


CARD = {"description": "d", "mission": "m", "done_when": "x"}
DATE_RX = re.compile(r"\d{4}-\d{2}-\d{2}")


class Base(unittest.TestCase):
    def setUp(self):
        self._env = os.environ.get(fabrica.ENV_DIR)
        self._raiz = os.path.realpath(tempfile.mkdtemp(prefix="cs-fab-veredito-"))
        os.environ[fabrica.ENV_DIR] = self._raiz  # a fábrica deste teste nunca cai no HOME real
        self.root = synth.make_repo()
        self.dump(("projeto", "time.json5"), {"agents": [{"name": "dev-a", "kind": "dev", "card": CARD}]}, alvo=True)

    def tearDown(self):
        synth.cleanup(self.root)
        shutil.rmtree(self._raiz, ignore_errors=True)
        if self._env is None:
            os.environ.pop(fabrica.ENV_DIR, None)
        else:
            os.environ[fabrica.ENV_DIR] = self._env

    def dump(self, parts, doc, alvo=False):
        p = os.path.join(self.root, STATE_DIR, *parts) if alvo else store.sp(self.root, *parts)
        json5io.dump(doc, p, "teste", target=self.root)

    def veredito_path(self):
        return os.path.join(self.root, STATE_DIR, "projeto", "aprovacoes", "veredito.md")

    def veredito(self):
        with open(self.veredito_path(), encoding="utf-8") as fh:
            return fh.read()

    def rastro(self):
        self.dump(("probes", "report.json5"), {"schema_version": 1, "agents": {
            "dev-a": {"decision": "PASS", "status": "especialista", "score_territory": 0.9}}})
        self.dump(("probes", "cycles.json5"), {"dev-a": [{"at": "2026-03-04T10:00:00+00:00", "decision": "PASS"}]})
        self.dump(("panel", "dev-a.json5"), {"schema_version": 1, "agent": "dev-a", "verdict": "PASS",
                                             "confirmed": {"afirmacoes_sem_evidencia": []}, "rejected": [],
                                             "at": "2026-03-05T11:00:00+00:00"})


class VereditoCurto(Base):
    def test_report_grava_o_veredito_em_aprovacoes(self):
        self.rastro()
        report.write(self.root)
        txt = self.veredito()
        self.assertIn("dev-a", txt)
        self.assertRegex(txt, DATE_RX)
        self.assertRegex(txt.lower(), r"exam|sonda|probe")
        self.assertRegex(txt.lower(), r"painel|panel")

    def test_nota_decisao_e_data_vem_do_rastro_da_fabrica(self):
        self.rastro()
        report.write(self.root)
        linha = [x for x in self.veredito().splitlines() if x.startswith("| dev-a")][0]
        for esperado in ("0.9", "especialista", "2026-03-04", "PASS", "2026-03-05"):
            self.assertIn(esperado, linha)

    def test_verify_tambem_grava_o_veredito(self):
        self.rastro()
        G.verify(self.root, gates_fn=allpass)
        self.assertIn("dev-a", self.veredito())

    def test_sem_caminho_absoluto_no_veredito(self):
        self.rastro()
        report.write(self.root)
        txt = self.veredito()
        self.assertNotIn(self.root, txt)
        self.assertNotIn(self._raiz, txt)
        self.assertNotIn(os.path.expanduser("~"), txt)

    def test_formato_de_acceptance_e_approvals_nao_muda(self):
        doc = G.verify(self.root, gates_fn=allpass)
        self.assertEqual(sorted(doc), ["at", "commit", "decision", "enforcement", "gates", "inputs",
                                       "non_specialist", "pending_reexam", "schema_version"])

    def test_agente_sem_exame_diz_nao_examinado(self):
        # fábrica já rodou (banco de sondas gerado), só não houve exame — a pasta VAZIA não é rastro (ciclo 2)
        self.dump(("probes", "bank.json5"), {"schema_version": 1, "probes": []})
        report.write(self.root)
        linha = [x for x in self.veredito().splitlines() if x.startswith("| dev-a")][0]
        self.assertIn("não examinado", linha)

    def test_sem_mudanca_nao_reescreve_o_arquivo(self):
        self.rastro()
        report.write(self.root)
        antes = os.stat(self.veredito_path()).st_mtime_ns
        report.write(self.root)
        self.assertEqual(os.stat(self.veredito_path()).st_mtime_ns, antes)


    def test_cabecalho_sem_data_do_dia_nao_reescreve_em_outro_dia(self):
        self.rastro()
        with mock.patch.object(store, "now", return_value="2026-01-01T09:00:00+00:00"):
            report.write(self.root)
        antes, mt = self.veredito(), os.stat(self.veredito_path()).st_mtime_ns
        with mock.patch.object(store, "now", return_value="2026-01-02T09:00:00+00:00"):
            report.write(self.root)
        self.assertEqual(self.veredito(), antes)
        self.assertEqual(os.stat(self.veredito_path()).st_mtime_ns, mt)
        self.assertNotIn("2026-01-0", antes)

    def test_data_de_emissao_das_sondas_vem_do_rastro_mesmo_sem_exame(self):
        # fábrica rodou (sondas emitidas), exame ainda não: a data por agente é a da emissão, estável por rastro
        self.dump(("probes", "bank.json5"), {"schema_version": 1, "probes": []})
        self.dump(("probes", "issued.json5"), {"dev-a": 1772618400.0})  # 2026-03-04T10:00:00Z
        report.write(self.root)
        linha = [x for x in self.veredito().splitlines() if x.startswith("| dev-a")][0]
        self.assertIn("não examinado", linha)
        self.assertIn("2026-03-04", linha)

    def test_coluna_exame_status_e_aviso_de_registro_da_maquina(self):
        self.rastro()
        report.write(self.root)
        txt = self.veredito()
        self.assertIn("exame: status", txt)
        self.assertNotIn("exame: decisão", txt)
        self.assertRegex(txt.lower(), r"gerado pela máquina.*não (é )?aprovação humana")


class SemAFabrica(Base):
    def apaga_fabrica(self):
        shutil.rmtree(fabrica.pasta_fabrica(self.root), ignore_errors=True)
        self.assertFalse(os.path.isdir(fabrica.pasta_fabrica(self.root)))

    def test_g4_sem_a_pasta_da_fabrica_e_not_run_com_o_motivo(self):
        self.apaga_fabrica()
        g = G.g4(self.root, "G4")
        self.assertFalse(g["passed"])
        self.assertTrue(g["evidence"].startswith("NOT_RUN"), g)
        self.assertIn("pasta da fábrica", g["evidence"])
        self.assertNotIn(self._raiz, g["evidence"])

    def test_g4_com_a_fabrica_mede_de_verdade(self):
        self.rastro()
        g = G.g4(self.root, "G4")
        self.assertNotIn("NOT_RUN", g["evidence"])

    def test_veredito_existente_nao_e_apagado_sem_a_fabrica(self):
        self.rastro()
        report.write(self.root)
        antes = self.veredito()
        self.apaga_fabrica()
        report.write(self.root)
        self.assertEqual(self.veredito(), antes)

    def test_sem_a_fabrica_e_sem_veredito_nao_inventa_nota(self):
        self.apaga_fabrica()
        report.write(self.root)
        self.assertFalse(os.path.isfile(self.veredito_path()))  # sem rastro não se inventa nota

    def test_pasta_vazia_nao_e_rastro_veredito_intacto_e_g4_not_run(self):
        self.rastro()
        report.write(self.root)
        antes = self.veredito()
        self.apaga_fabrica()
        os.makedirs(fabrica.pasta_fabrica(self.root))  # outra máquina: um comando criou a pasta VAZIA
        self.assertFalse(G.fabrica_presente(self.root))
        g = G.g4(self.root, "G4")
        self.assertFalse(g["passed"])
        self.assertTrue(g["evidence"].startswith("NOT_RUN"), g)
        report.write(self.root)
        report.write(self.root)  # 2º report: a pasta já existe (o 1º gravou report.md nela)
        G.verify(self.root, gates_fn=allpass)
        self.assertEqual(self.veredito(), antes)

    def test_run_gates_sem_rastro_g4_not_run(self):
        self.apaga_fabrica()
        os.makedirs(fabrica.pasta_fabrica(self.root))
        with mock.patch.object(G, "cs", return_value=(0, "ok", "x")), \
                mock.patch.object(G, "suite", return_value=(0, "ok", "x")):
            gs = {g["id"]: g for g in G.run_gates(self.root)}
        self.assertTrue(gs["G4"]["evidence"].startswith("NOT_RUN"), gs["G4"])


class TravaDaFabrica(Base):
    """CA-07 (reabertura pela REVIEW): o veredito e o report.md passam pela trava de escrita
    (`paths.ensure_inside_specialists`): symlink para OUTRO alvo recusa com erro, nada é gravado lá e nada é atestado."""

    def setUp(self):
        super().setUp()
        self.outro = synth.make_repo()  # segundo alvo temporário (o destino do symlink)
        self.addCleanup(synth.cleanup, self.outro)

    def snap(self, d):
        out = []
        for base, _dirs, files in os.walk(d):
            out += [os.path.relpath(os.path.join(base, f), d) for f in files]
        return sorted(out)

    def test_aprovacoes_symlink_para_outro_alvo_recusa_sem_gravar_nem_atestar(self):
        self.rastro()
        dest = os.path.join(self.outro, STATE_DIR, "projeto", "aprovacoes")
        os.makedirs(dest, exist_ok=True)
        antes = self.snap(dest)
        aprov = os.path.join(self.root, STATE_DIR, "projeto", "aprovacoes")
        shutil.rmtree(aprov, ignore_errors=True)
        os.makedirs(os.path.dirname(aprov), exist_ok=True)
        os.symlink(dest, aprov)
        with mock.patch.object(G, "attest_aprovacoes") as att:
            with self.assertRaises(CsError):
                report.write_veredito(self.root, True)
            with self.assertRaises(CsError):
                report.write(self.root)
        self.assertEqual(att.call_count, 0, "a escrita recusada foi atestada")
        self.assertEqual(self.snap(dest), antes, "gravou no outro alvo")
        self.assertFalse(os.path.lexists(os.path.join(dest, "veredito.md")))

    def test_report_md_com_regeneracao_symlink_para_fora_recusa(self):
        fab = fabrica.pasta_fabrica(self.root)
        os.makedirs(fab, exist_ok=True)
        fora = os.path.join(self.outro, "fora")
        os.makedirs(fora)
        os.symlink(fora, os.path.join(fab, "regeneracao"))
        with self.assertRaises(CsError):
            report.write(self.root)
        self.assertEqual(os.listdir(fora), [], "gravou o report.md fora da pasta da fábrica")

    def test_report_por_cli_sai_diferente_de_zero(self):
        self.rastro()
        dest = os.path.join(self.outro, STATE_DIR, "projeto", "aprovacoes")
        os.makedirs(dest, exist_ok=True)
        antes = self.snap(dest)
        aprov = os.path.join(self.root, STATE_DIR, "projeto", "aprovacoes")
        shutil.rmtree(aprov, ignore_errors=True)
        os.symlink(dest, aprov)
        code, out, err = run_cs(self.root, "report")
        self.assertNotEqual(code, 0, out + err)
        self.assertNotIn("Traceback", err)
        self.assertRegex(err, r"symlink|recusad")
        self.assertEqual(self.snap(dest), antes, "gravou no outro alvo")

    def test_sem_symlink_continua_gravando(self):
        self.rastro()
        report.write(self.root)
        self.assertTrue(os.path.isfile(self.veredito_path()))
        self.assertTrue(os.path.isfile(report.report_path(self.root)))
        self.assertFalse(os.path.lexists(self.veredito_path() + ".tmp"))


class SuiteIsolaFabrica(unittest.TestCase):
    """Regressão (review da iter35): os autotestes do motor que o verify roda (`suite()`, G9–G12, G14–G16) criam alvos
    temporários; sem isolar a fábrica, cada `cs.py verify` num alvo real deixava pastas órfãs em ~/.codebase-specialists."""

    def chama_suite(self):
        vistos = []

        def fake_run(argv, cwd, env_extra=None):
            fab = (env_extra or {}).get(fabrica.ENV_DIR)
            vistos.append((fab, bool(fab) and os.path.isdir(fab)))
            return 0, "Ran 3 tests in 0.1s | OK"

        with mock.patch.object(G, "_run", side_effect=fake_run):
            res = G.suite("stage", "test_*.py")
        return res, vistos

    def test_suite_roda_com_fabrica_temporaria_nova_e_remove_no_fim(self):
        pre = os.path.realpath(tempfile.mkdtemp(prefix="cs-fab-pre-"))
        self.addCleanup(shutil.rmtree, pre, True)
        padrao = os.path.join(os.path.expanduser("~"), fabrica.PADRAO_DIRNAME)
        with mock.patch.dict(os.environ, {fabrica.ENV_DIR: pre}):
            (code, _tail, _cmd), vistos = self.chama_suite()
        self.assertEqual(code, 0)
        self.assertEqual(len(vistos), 1)
        fab, existia = vistos[0]
        self.assertTrue(fab, "suite() não passou CS_FABRICA_DIR no env_extra")
        self.assertTrue(existia, "a pasta temporária não existia durante a suíte")
        self.assertNotEqual(os.path.realpath(fab), os.path.realpath(padrao))
        self.assertNotEqual(os.path.realpath(fab), pre, "reusou o CS_FABRICA_DIR do processo")
        self.assertFalse(os.path.exists(fab), "a pasta temporária ficou depois da suíte")
        self.assertTrue(os.path.isdir(pre), "mexeu no CS_FABRICA_DIR pré-existente")

    def test_suite_remove_a_fabrica_temporaria_mesmo_com_excecao(self):
        vistos = []

        def fake_run(argv, cwd, env_extra=None):
            vistos.append((env_extra or {}).get(fabrica.ENV_DIR))
            raise RuntimeError("falha no _run")

        with mock.patch.object(G, "_run", side_effect=fake_run):
            with self.assertRaises(RuntimeError):
                G.suite("stage", "test_*.py")
        self.assertTrue(vistos and vistos[0], "suite() não passou CS_FABRICA_DIR no env_extra")
        self.assertFalse(os.path.exists(vistos[0]), "a pasta temporária ficou depois da exceção")

    def test_suite_real_sem_cs_fabrica_dir_nao_suja_o_home(self):
        """Integração: HOME temporário e SEM CS_FABRICA_DIR, a menor classe que vazava (stage Init)."""
        home = os.path.realpath(tempfile.mkdtemp(prefix="cs-home-suite-"))
        self.addCleanup(shutil.rmtree, home, True)
        env = dict(os.environ, HOME=home, PYTHONDONTWRITEBYTECODE="1")
        env.pop(fabrica.ENV_DIR, None)
        env.pop("CLAUDE_PROJECT_DIR", None)
        prog = ("import sys; from verify import gates; c, t, _ = gates.suite('stage', 'test_check_audit.py', 'Init');"
                " print(t); sys.exit(c)")
        p = subprocess.run([sys.executable, "-c", prog], cwd=G.SCRIPTS, env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=300)
        out = p.stdout.decode("utf-8", "replace")
        self.assertEqual(p.returncode, 0, out)
        fab = os.path.join(home, fabrica.PADRAO_DIRNAME)
        sobra = sorted(os.listdir(fab)) if os.path.isdir(fab) else []
        self.assertEqual(sobra, [], "a suíte deixou pastas órfãs na fábrica do HOME")


if __name__ == "__main__":
    unittest.main()
