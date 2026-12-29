"""iter35 (0.21.0), task 09: o upgrade leva o rastro da fábrica para a pasta da fábrica (fora do repositório, com
backup), o inventário/grafo/roteiros para projeto/conhecimento/, preserva o resto byte a byte, é idempotente e não
recria nada num alvo já podado. Unidades sobre `.swarm/` sintética (pessoa = "Ana"); o ponta a ponta (alvo 0.19.x real)
é o oráculo `test_iter35.TestCA04`. Toda pasta da fábrica é temporária (CS_FABRICA_DIR): o HOME real nunca é tocado."""
import hashlib
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

_HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(_HERE))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from cslib import CsError, fabrica, zonas  # noqa: E402
from upgrade import core, version as V  # noqa: E402

SD = ".swarm"
INV = b'{layer: "inventory", facts: [{id: "inv.ana"}]}\n'
GRAFO = b'{layer: "graph", facts: [{id: "graph.ana"}]}\n'


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def w(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    return p


def tree(root):
    """{rel: sha|link} de tudo sob `root` (sem seguir symlink)."""
    out = {}
    for d, dirs, files in os.walk(root):
        for n in dirs + files:
            p = os.path.join(d, n)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            out[rel] = ("link:" + os.readlink(p)) if os.path.islink(p) else (None if os.path.isdir(p) else sha(p))
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter35-up-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.fab_raiz = os.path.join(self.tmp, "fabricas")
        os.makedirs(self.fab_raiz)
        p = mock.patch.dict(os.environ, {"CS_FABRICA_DIR": self.fab_raiz})
        p.start()
        self.addCleanup(p.stop)
        self.alvo = os.path.join(self.tmp, "loja")
        os.makedirs(self.alvo)
        self.say = []

    def sw(self, rel):
        return os.path.join(self.alvo, SD, *rel.split("/"))

    def fab(self, rel=""):
        return os.path.join(fabrica.pasta_fabrica(self.alvo), *[x for x in rel.split("/") if x])

    def alvo_020(self):
        """`.swarm/` de um alvo 0.19.x/0.20.0: zonas, com o rastro da fábrica dentro e o trabalho da Ana."""
        w(self.alvo, SD + "/projeto/execucao.json5", '{skill_version: "0.19.1"}\n')
        w(self.alvo, SD + "/projeto/time.json5", "{agents: []}\n")
        w(self.alvo, SD + "/projeto/fatos/stack.json5", "{x: 1}\n")
        w(self.alvo, SD + "/projeto/aprovacoes/team-approvals.jsonl", '{"by":"Ana"}\n')
        w(self.alvo, SD + "/projeto/aprovacoes/veredito.md", "# veredito (registro gerado pela máquina)\n")
        w(self.alvo, SD + "/trabalho/eventos.jsonl", '{"seq":0}\n')
        w(self.alvo, SD + "/trabalho/memoria/episodes.jsonl", '{"lic":"zebrafrete"}\n')
        w(self.alvo, SD + "/trabalho/sessao/s1.json", "{}\n")
        w(self.alvo, SD + "/regeneracao/inventario.json5", INV)
        w(self.alvo, SD + "/regeneracao/grafo.json5", GRAFO)
        w(self.alvo, SD + "/regeneracao/roteiros/dev-billing.json5", "{roteiro: 1}\n")
        w(self.alvo, SD + "/regeneracao/sondas/bank.json5", "{bank: 1}\n")
        w(self.alvo, SD + "/regeneracao/painel/plan.json5", "{plan: 1}\n")
        w(self.alvo, SD + "/regeneracao/entrevista.jsonl", '{"q":"a Ana disse"}\n')
        w(self.alvo, SD + "/regeneracao/report.md", "# relatório\n")
        w(self.alvo, SD + "/regeneracao/manifesto-emit.json5", "{files: []}\n")
        w(self.alvo, SD + "/trabalho/temporario/exame/x.txt", "rascunho\n")
        w(self.alvo, SD + "/trabalho/copias/upgrade-0.18.0-0.19.0/manifest.json5", "{}\n")
        w(self.alvo, SD + "/fonte/agentes/qa.md", "fonte\n")
        w(self.alvo, SD + "/docs/brief-schema.json5", "{}\n")
        w(self.alvo, SD + "/LEIA-ME.md", "# leia-me\n")
        w(self.alvo, SD + "/sanitize.json5", "{sanitize: 1}\n")
        w(self.alvo, SD + "/outra-ferramenta/plano.md", "plano de outra ferramenta\n")


class TestCatalogoEOrdem(unittest.TestCase):
    def test_kind_conhecido_sem_parametros_e_explicito(self):
        self.assertIn("mover-para-fabrica", V.KINDS)
        cat = {"version": "0.21.0", "migrations": [
            {"to": "0.21.0", "why": "w", "actions": [{"kind": "mover-para-fabrica"}]}]}
        self.assertEqual(V.validate_catalog(cat), [])
        cat["migrations"][0]["actions"] = [{"kind": "mover-para-fabrica", "x": 1}]
        self.assertTrue(any("não aceita parâmetros" in e for e in V.validate_catalog(cat)))
        self.assertIn("mover-para-fabrica", core.EXPLICIT_KINDS)
        self.assertTrue(core.describe({"kind": "mover-para-fabrica"}).startswith("mover-para-fabrica:"))

    def test_ordem_depois_do_mover_para_zonas_e_antes_do_harness_e_do_emit(self):
        migs = [{"to": "0.21.0", "actions": [{"kind": "emit"}, {"kind": "mover-para-fabrica"}, {"kind": "harness"},
                                             {"kind": "mover-para-zonas"}]}]
        self.assertEqual([a["kind"] for a in core.consolidate(migs)],
                         ["mover-para-zonas", "mover-para-fabrica", "harness", "emit"])


class TestAcaoEntraSozinha(Base):
    def test_com_rastro_entra_antes_do_harness_uma_vez(self):
        self.alvo_020()
        got = core._com_fabrica([{"kind": "harness"}, {"kind": "emit"}], self.alvo)
        self.assertEqual([a["kind"] for a in got], ["mover-para-fabrica", "harness", "emit"])
        self.assertEqual(core._com_fabrica(got, self.alvo), got, "entrou duas vezes")

    def test_alvo_podado_nao_ganha_a_acao_nem_recria_nada(self):
        w(self.alvo, SD + "/projeto/execucao.json5", '{skill_version: "0.19.1"}\n')
        w(self.alvo, SD + "/trabalho/eventos.jsonl", "")
        acoes = [{"kind": "harness"}]
        self.assertEqual(core._com_fabrica(acoes, self.alvo), acoes)
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(ok, why)
        self.assertFalse(os.path.lexists(self.fab()), "criou a pasta da fábrica de um alvo podado")
        self.assertEqual(sorted(os.listdir(self.sw(""))), ["projeto", "trabalho"])


class TestDoFabrica(Base):
    def test_leva_o_rastro_com_bytes_intactos_e_o_conhecimento_para_projeto_conhecimento(self):
        self.alvo_020()
        antes = tree(os.path.join(self.alvo, SD))
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(ok, why)
        for rel, dest in (("regeneracao/sondas/bank.json5", "regeneracao/sondas/bank.json5"),
                          ("regeneracao/painel/plan.json5", "regeneracao/painel/plan.json5"),
                          ("regeneracao/entrevista.jsonl", "regeneracao/entrevista.jsonl"),
                          ("regeneracao/report.md", "regeneracao/report.md"),
                          ("regeneracao/manifesto-emit.json5", "regeneracao/manifesto-emit.json5"),
                          ("trabalho/temporario/exame/x.txt", "temporario/exame/x.txt"),
                          ("trabalho/copias/upgrade-0.18.0-0.19.0/manifest.json5",
                           "copias/upgrade-0.18.0-0.19.0/manifest.json5"),
                          ("fonte/agentes/qa.md", "fonte/agentes/qa.md"), ("docs/brief-schema.json5",
                                                                           "docs/brief-schema.json5"),
                          ("LEIA-ME.md", "LEIA-ME.md"), ("sanitize.json5", "sanitize.json5")):
            self.assertEqual(sha(self.fab(dest)), antes[rel], dest)
            self.assertFalse(os.path.lexists(self.sw(rel)), "não saiu do alvo: " + rel)
        for rel, dest in (("regeneracao/inventario.json5", "projeto/conhecimento/inventario.json5"),
                          ("regeneracao/grafo.json5", "projeto/conhecimento/grafo.json5"),
                          ("regeneracao/roteiros/dev-billing.json5",
                           "projeto/conhecimento/roteiros/dev-billing.json5")):
            self.assertEqual(sha(self.sw(dest)), antes[rel], dest)
            self.assertFalse(os.path.lexists(self.sw(rel)), rel)
            self.assertFalse(os.path.lexists(self.fab(rel)), "inventário/grafo/roteiros são de USO: não vão à fábrica")
        for gone in ("regeneracao", "fonte", "docs", "LEIA-ME.md", "sanitize.json5", "trabalho/temporario",
                     "trabalho/copias"):
            self.assertFalse(os.path.lexists(self.sw(gone)), gone)

    def test_o_que_nao_e_do_rastro_fica_byte_a_byte_inclusive_o_veredito_e_a_outra_ferramenta(self):
        self.alvo_020()
        antes = tree(os.path.join(self.alvo, SD))
        core.do_fabrica(self.alvo, self.say.append)
        depois = tree(os.path.join(self.alvo, SD))
        ficam = [k for k in antes if k.split("/")[0] in ("projeto", "outra-ferramenta")
                 or k.startswith(("trabalho/memoria", "trabalho/sessao", "trabalho/eventos.jsonl"))
                 if not k.startswith("projeto/conhecimento/")]
        self.assertTrue(any(k.endswith("veredito.md") for k in ficam))
        self.assertTrue(any(k.startswith("outra-ferramenta/") for k in ficam))
        self.assertEqual([k for k in ficam if antes[k] != depois.get(k)], [])

    def test_segunda_execucao_nao_muda_nada(self):
        self.alvo_020()
        core.do_fabrica(self.alvo, self.say.append)
        a, f = tree(os.path.join(self.alvo, SD)), tree(self.fab())
        self.say.clear()
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(ok, why)
        self.assertIn("nada a mover", " ".join(self.say))
        self.assertEqual(tree(os.path.join(self.alvo, SD)), a)
        self.assertEqual(tree(self.fab()), f)

    def test_destino_com_outro_conteudo_recusa_sem_escrever(self):
        self.alvo_020()
        w(self.fab(), "regeneracao/report.md", "relatório de OUTRA coisa\n")
        antes = tree(os.path.join(self.alvo, SD))
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertFalse(ok)
        self.assertIn("existem e diferem", why)
        self.assertEqual(tree(os.path.join(self.alvo, SD)), antes, "escreveu apesar do conflito")
        self.assertTrue(core.fabrica_conflito(self.alvo))

    def test_destino_identico_descarta_a_origem(self):
        self.alvo_020()
        w(self.fab(), "regeneracao/report.md", "# relatório\n")
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(ok, why)
        self.assertFalse(os.path.lexists(self.sw("regeneracao")))

    def test_inventario_do_conhecimento_com_outro_conteudo_recusa(self):
        self.alvo_020()
        w(self.alvo, SD + "/projeto/conhecimento/inventario.json5", "{layer: 'inventory', outro: 1}\n")
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertFalse(ok)
        self.assertEqual(sha(self.sw("regeneracao/inventario.json5")), hashlib.sha256(INV).hexdigest())

    def test_pasta_da_fabrica_symlink_recusa(self):
        self.alvo_020()
        alvo_real = os.path.join(self.tmp, "fora")
        os.makedirs(alvo_real)
        os.symlink(alvo_real, self.fab())
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append)
        self.assertEqual(os.listdir(alvo_real), [], "escreveu por um symlink")
        self.assertTrue(os.path.isfile(self.sw("regeneracao/report.md")))

    def test_roteiros_do_0_20_0_vao_para_o_conhecimento_e_nao_para_a_fabrica(self):
        w(self.alvo, SD + "/projeto/execucao.json5", '{skill_version: "0.20.0"}\n')
        w(self.alvo, SD + "/regeneracao/roteiros/a/b.json5", "{r: 1}\n")
        core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(os.path.isfile(self.sw("projeto/conhecimento/roteiros/a/b.json5")))
        self.assertFalse(os.path.lexists(self.fab("regeneracao")))


class TestPlanoEBackup(Base):
    def test_plano_nao_escreve_e_cita_o_destino(self):
        self.alvo_020()
        antes = (tree(os.path.join(self.alvo, SD)), os.path.lexists(self.fab()))
        dentro, fora = core.fabrica_linhas(self.alvo)
        self.assertEqual((tree(os.path.join(self.alvo, SD)), os.path.lexists(self.fab())), antes)
        self.assertTrue(any("inventario.json5 → .swarm/projeto/conhecimento/inventario.json5" in l for l in dentro))
        self.assertTrue(any("fabrica:regeneracao" in l for l in fora), fora)
        self.assertTrue(any("fabrica:copias" in l for l in fora), fora)
        self.assertFalse(any(self.fab_raiz in l for l in dentro + fora), "caminho da máquina no plano")

    def test_backup_mora_na_fabrica_e_a_restauracao_devolve_o_rastro(self):
        self.alvo_020()
        rel = core.backup_rel(self.alvo, "0.19.1", "0.21.0")
        self.assertEqual(rel, "fabrica:copias/upgrade-0.19.1-0.21.0")
        antes = tree(os.path.join(self.alvo, SD))
        manifest = core.make_backup(self.alvo, rel, [])
        bk = core.backup_abs(self.alvo, rel)
        self.assertTrue(bk.startswith(fabrica.pasta_fabrica(self.alvo) + os.sep))
        self.assertEqual(sha(os.path.join(bk, "specialists", "projeto", "time.json5")), antes["projeto/time.json5"])
        self.assertEqual(sha(os.path.join(bk, "specialists", "regeneracao", "inventario.json5")),
                         antes["regeneracao/inventario.json5"])
        self.assertEqual(core.backup_rel(self.alvo, "0.19.1", "0.21.0"), rel + "-2")
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(ok, why)
        core.restore_backup(self.alvo, rel, manifest)
        depois = tree(os.path.join(self.alvo, SD))
        for k, v in antes.items():
            if k.startswith(("trabalho/temporario", "trabalho/copias")):
                continue                               # fora do backup por desenho: ficam na fábrica
            self.assertEqual(depois.get(k), v, k)
        self.assertFalse(os.path.lexists(self.sw("trabalho/copias")), "a restauração deixou pasta vazia")

    def test_verify_pula_o_emit_validate_sem_inventario_e_roda_com_inventario(self):
        w(self.alvo, SD + "/projeto/execucao.json5", '{skill_version: "0.19.1"}\n')
        chamadas = []

        def falso(alvo, argv, timeout=0):
            chamadas.append(tuple(argv))
            return 0, "", ""
        with mock.patch.object(core, "run_cs", falso):
            ok, _ = core.verify(self.alvo, self.say.append)
            self.assertTrue(ok)
            self.assertNotIn(("emit", "validate"), chamadas)
            self.assertIn("pulado", " ".join(self.say))
            w(self.alvo, SD + "/projeto/conhecimento/inventario.json5", INV)
            del chamadas[:]
            core.verify(self.alvo, self.say.append)
            self.assertIn(("emit", "validate"), chamadas)



def _cs(alvo, *args, home=None):
    """`cs.py --target <alvo> <args>` num subprocesso (CS_FABRICA_DIR do teste; HOME temporário). → (rc, saída)."""
    import subprocess
    env = dict(os.environ)
    if home:
        env["HOME"] = home
    p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", alvo] + list(args),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, timeout=600)
    return p.returncode, p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


class TestTravaDeEscrita(Base):
    """CA-07 (review c2): toda escrita do upgrade na `.swarm/` passa por `paths.ensure_inside_specialists` e na fábrica
    pela trava da fábrica — ANTES de mover qualquer coisa. Alvos SEM `.git` (o `git check-ignore` não barra por acaso)."""

    def setUp(self):
        super().setUp()
        self.outro = os.path.join(self.tmp, "vizinho", "loja")
        w(self.outro, SD + "/projeto/execucao.json5", '{skill_version: "0.19.1"}\n')
        w(self.outro, SD + "/projeto/conhecimento/deps.json5", "{deps: 'do vizinho'}\n")
        w(self.outro, SD + "/regeneracao/inventario.json5", "{layer: 'inventory', dono: 'vizinho'}\n")
        w(self.outro, SD + "/regeneracao/report.md", "# relatório do vizinho\n")
        w(self.outro, SD + "/trabalho/temporario/rascunho.txt", "rascunho do vizinho\n")
        w(self.outro, SD + "/trabalho/eventos.jsonl", "")
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)

    def link(self, rel, dest):
        p = self.sw(rel)
        if os.path.isdir(p) and not os.path.islink(p):
            shutil.rmtree(p)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        os.symlink(dest, p)

    def fotos(self):
        return tree(self.outro), tree(self.alvo)

    def sem_escrita(self, antes):
        self.assertEqual(tree(self.outro), antes[0], "o OUTRO alvo foi alterado")
        self.assertEqual(tree(self.alvo), antes[1], "o alvo foi alterado apesar da recusa")
        self.assertFalse(os.path.lexists(self.fab()), "criou a pasta da fábrica apesar da recusa")

    def conhecimento_do_vizinho(self):
        self.alvo_020()
        self.link("projeto/conhecimento", os.path.join(self.outro, SD, "projeto", "conhecimento"))

    # (a) unidade: destino do move "conhecimento" por symlink para outro alvo
    def test_a_conhecimento_symlink_para_outro_alvo_recusa_sem_mover(self):
        self.conhecimento_do_vizinho()
        antes = self.fotos()
        why = core.fabrica_conflito(self.alvo)
        self.assertTrue(why and "trava" in why, why)
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append)
        self.sem_escrita(antes)
        self.assertEqual(sha(self.sw("regeneracao/inventario.json5")), hashlib.sha256(INV).hexdigest())
        self.assertTrue(os.path.isfile(self.sw("regeneracao/report.md")), "a regeneracao/ do alvo sumiu")

    # (b) ponta a ponta: cs.py upgrade --apply --include-emitted
    def test_b_cli_apply_recusa_com_exit_3_e_nada_escrito(self):
        self.conhecimento_do_vizinho()
        antes = self.fotos()
        rc, out = _cs(self.alvo, "upgrade", "--apply", "--include-emitted", home=self.home)
        self.assertEqual(rc, 3, out[-2000:])
        self.assertIn("nada escrito", out)
        self.sem_escrita(antes)

    # (c) o plano (--dry-run) mostra a recusa
    def test_c_dry_run_mostra_a_recusa(self):
        self.conhecimento_do_vizinho()
        antes = self.fotos()
        rc, out = _cs(self.alvo, "upgrade", "--dry-run", home=self.home)
        self.assertIn("BLOQUEIO", out, out[-2000:])
        self.assertIn("trava de escrita", out)
        self.assertIn("projeto/conhecimento", out)
        self.sem_escrita(antes)

    # (d) outros escritores do mover-para-fabrica
    def test_d_origem_regeneracao_symlink_para_outro_alvo_recusa(self):
        self.alvo_020()
        self.link("regeneracao", os.path.join(self.outro, SD, "regeneracao"))
        antes = self.fotos()
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append)
        self.sem_escrita(antes)

    def test_d_pai_da_zona_symlink_para_outro_alvo_recusa(self):
        self.alvo_020()
        self.link("trabalho", os.path.join(self.outro, SD, "trabalho"))
        antes = self.fotos()
        self.assertTrue(core.fabrica_conflito(self.alvo))
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append)
        self.sem_escrita(antes)

    def test_d_zona_copias_inteira_symlink_recusa_no_plano(self):
        self.alvo_020()
        fora = os.path.join(self.tmp, "fora")
        os.makedirs(fora)
        self.link("trabalho/copias", fora)
        antes = self.fotos()
        self.assertIn("trava", core.fabrica_conflito(self.alvo) or "")
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append)
        self.sem_escrita(antes)
        self.assertEqual(os.listdir(fora), [])

    def test_d_destino_na_fabrica_por_symlink_de_subpasta_recusa_sem_mover(self):
        self.alvo_020()
        fora = os.path.join(self.tmp, "fora")
        os.makedirs(fora)
        os.makedirs(self.fab())
        os.symlink(fora, self.fab("regeneracao"))
        antes = (tree(self.alvo), tree(self.outro))
        self.assertIn("trava", core.fabrica_conflito(self.alvo) or "")
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append)
        self.assertEqual((tree(self.alvo), tree(self.outro)), antes, "moveu algo antes de recusar")
        self.assertEqual(os.listdir(fora), [])

    def test_d_simulacao_do_plano_nao_cria_a_fabrica_real(self):
        self.conhecimento_do_vizinho()
        sim_raiz = os.path.join(self.tmp, "fab-sim")
        os.makedirs(sim_raiz)
        antes = self.fotos()
        with self.assertRaises(CsError):
            core.do_fabrica(self.alvo, self.say.append, fab_raiz=sim_raiz)
        self.sem_escrita(antes)
        self.assertEqual(os.listdir(sim_raiz), [])
        core.fabrica_plano(self.alvo, sim_raiz)
        core.fabrica_linhas(self.alvo)
        self.assertFalse(os.path.lexists(self.fab()), "o plano criou a pasta da fábrica real")

    # (d) mover-para-zonas (layout antigo) e escritores no ponto da escrita
    def test_d_mover_para_zonas_destino_por_symlink_recusa(self):
        w(self.alvo, SD + "/facts/novo.json5", "{novo: 1}\n")
        w(self.outro, SD + "/projeto/time.json5", "{agents: []}\n")
        os.remove(os.path.join(self.outro, SD, "projeto", "execucao.json5"))
        self.link("projeto", os.path.join(self.outro, SD, "projeto"))
        antes = self.fotos()
        why = core.mover_conflito(self.alvo)
        self.assertTrue(why and "trava" in why, why)
        ok, why = core.do_mover(self.alvo, self.say.append)
        self.assertFalse(ok)
        self.assertEqual(tree(self.outro), antes[0], "o mover-para-zonas gravou no outro alvo")
        self.assertEqual(tree(self.alvo), antes[1])

    def test_d_mover_backups_symlink_para_copias_recusa(self):
        w(self.alvo, SD + "/run.json5", '{skill_version: "0.18.0"}\n')
        fora = os.path.join(self.tmp, "fora")
        os.makedirs(fora)
        self.link("backups", fora)
        why = core.mover_conflito(self.alvo)
        self.assertTrue(why and "trava" in why, why)

    def test_d_escreve_texto_tmp_symlink_recusa(self):
        p = w(self.alvo, SD + "/projeto/time.json5", "{agents: []}\n")
        fora = w(self.tmp, "fora/alvo.txt", "intacto\n")
        os.symlink(fora, p + ".cs-zonas.tmp")
        with self.assertRaises(CsError):
            core._escreve_texto(p, "{agents: [1]}\n", sp=os.path.join(self.alvo, SD))
        with open(fora) as fh:
            self.assertEqual(fh.read(), "intacto\n")

    def test_d_translate_emit_data_tmp_symlink_recusa(self):
        p = w(self.alvo, SD + "/projeto/time.json5", "{agents: [{path: '.specialists/x'}]}\n")
        fora = w(self.tmp, "fora/alvo.txt", "intacto\n")
        os.symlink(fora, p + ".cs-rename.tmp")
        with self.assertRaises(CsError):
            core.translate_emit_data(os.path.join(self.alvo, SD))
        with open(fora) as fh:
            self.assertEqual(fh.read(), "intacto\n")

    def test_d_rewrite_por_pai_symlink_fora_do_alvo_recusa(self):
        fora = os.path.join(self.tmp, "fora")
        f = w(fora, "AGENTS.md", "veja .specialists/x\n")
        os.symlink(fora, os.path.join(self.alvo, "docs"))
        with self.assertRaises(CsError):
            core._rewrite(os.path.join(self.alvo, "docs", "AGENTS.md"), target=self.alvo)
        with open(f) as fh:
            self.assertEqual(fh.read(), "veja .specialists/x\n")

    def test_d_rewrite_tmp_symlink_na_swarm_recusa(self):
        p = w(self.alvo, SD + "/motor/x.sh", "veja .specialists/x\n")
        fora = w(self.tmp, "fora/alvo.txt", "intacto\n")
        os.symlink(fora, p + ".cs-rename.tmp")
        with self.assertRaises(CsError):
            core._rewrite(p, target=self.alvo)
        with open(fora) as fh:
            self.assertEqual(fh.read(), "intacto\n")

    def test_d_agente_por_symlink_para_outro_alvo_recusa(self):
        w(self.outro, SD + "/projeto/conhecimento/roteiros/reviewer.json5", "{r: 'vizinho'}\n")
        self.link("projeto/conhecimento", os.path.join(self.outro, SD, "projeto", "conhecimento"))
        antes = tree(self.outro)
        with self.assertRaises(CsError):
            core._migra_agente(os.path.join(self.alvo, SD), self.alvo, {})
        self.assertEqual(tree(self.outro), antes)

    def test_d_apaga_antigos_por_pai_symlink_fora_do_alvo_recusa(self):
        fora = os.path.join(self.tmp, "fora")
        f = w(fora, "reviewer.md", "gerado\n")
        os.makedirs(os.path.join(self.alvo, ".claude"))
        os.symlink(fora, os.path.join(self.alvo, ".claude", "agents"))
        with mock.patch.object(core, "antigos_do_manifesto", lambda t: ([".claude/agents/reviewer.md"], [])):
            with self.assertRaises(CsError):
                core._apaga_antigos(self.alvo, self.say.append)
        self.assertTrue(os.path.isfile(f))

    def test_d_restauracao_nao_usa_copias_por_symlink(self):
        sp = os.path.join(self.alvo, SD)
        w(self.alvo, SD + "/trabalho/temporario/x.txt", "rascunho\n")
        fora = os.path.join(self.tmp, "fora")
        w(fora, "upgrade-velho/manifest.json5", "{}\n")
        self.link("trabalho/copias", fora)
        with self.assertRaises(CsError):
            core._stash_excluded(self.alvo, sp, [SD + "/trabalho/temporario"])
        self.assertEqual(sorted(os.listdir(fora)), ["upgrade-velho"])
        self.assertTrue(os.path.isfile(self.sw("trabalho/temporario/x.txt")))
        core._devolve_backups(sp, "atual")
        self.assertEqual(sorted(os.listdir(fora)), ["upgrade-velho"], "trouxe de fora por symlink")
        self.assertFalse(os.path.lexists(self.sw("backups")))

    # não-regressão: o upgrade normal (sem symlink) segue igual
    def test_nao_regressao_alvo_normal_sem_conflito_de_trava(self):
        self.alvo_020()
        self.assertIsNone(core.fabrica_conflito(self.alvo))
        ok, why = core.do_fabrica(self.alvo, self.say.append)
        self.assertTrue(ok, why)
        self.assertTrue(os.path.isfile(self.sw("projeto/conhecimento/inventario.json5")))


if __name__ == "__main__":
    unittest.main()
