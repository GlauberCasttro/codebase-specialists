"""iter35 task 02 — pasta da fábrica por alvo (CA-07, CA-08) e a trava de escrita que a admite.

Todo teste aponta CS_FABRICA_DIR para um temporário: nada é gravado em `~/.codebase-specialists` real.
"""

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(SCRIPTS, "harness", "engine"))

from cslib import fabrica, jsonio, paths, zonas  # noqa: E402
from cslib.errors import CsError  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="cs-fab35-"))
        self.fab = os.path.join(self.tmp, "fabrica")
        self._env = {k: os.environ.get(k) for k in ("CS_FABRICA_DIR", "HOME")}
        os.environ["CS_FABRICA_DIR"] = self.fab
        self.addCleanup(self._restore)

    def _restore(self):
        for k, v in self._env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        for dp, dns, _ in os.walk(self.tmp):
            for n in dns:
                try:
                    os.chmod(os.path.join(dp, n), 0o755)
                except OSError:
                    pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def alvo(self, *partes):
        d = os.path.join(self.tmp, *partes)
        os.makedirs(d)
        return d


class ResolvedorCA08(Base):
    def test_pasta_e_nome_mais_hash_do_caminho_real(self):
        a = self.alvo("um", "loja")
        p = fabrica.pasta_fabrica(a)
        self.assertEqual(os.path.dirname(p), self.fab)
        self.assertRegex(os.path.basename(p), r"^loja-[0-9a-f]{12}$")
        self.assertEqual(p, fabrica.pasta_fabrica(a))                      # determinístico
        self.assertFalse(os.path.exists(self.fab), "o resolvedor não cria nada")

    def test_mesmo_nome_em_caminhos_diferentes_tem_pastas_diferentes(self):
        a, b = self.alvo("um", "loja"), self.alvo("dois", "loja")
        self.assertNotEqual(fabrica.pasta_fabrica(a), fabrica.pasta_fabrica(b))
        self.assertEqual(zonas.swarm_path(a, "probes", "bank.json5")[:len(fabrica.pasta_fabrica(a))],
                         fabrica.pasta_fabrica(a))
        self.assertNotEqual(zonas.swarm_path(a, "probes", "bank.json5"), zonas.swarm_path(b, "probes", "bank.json5"))

    def test_symlink_para_o_alvo_usa_a_pasta_do_caminho_real(self):
        a = self.alvo("um", "loja")
        link = os.path.join(self.tmp, "atalho")
        os.symlink(a, link)
        self.assertEqual(fabrica.pasta_fabrica(link), fabrica.pasta_fabrica(a))

    def test_sem_env_vai_para_o_home(self):
        os.environ.pop("CS_FABRICA_DIR")
        os.environ["HOME"] = self.tmp
        self.assertEqual(fabrica.raiz_das_pastas(), os.path.join(os.path.expanduser("~"), ".codebase-specialists"))
        self.assertTrue(fabrica.raiz_das_pastas().startswith(self.tmp))

    def test_motor_copiado_ao_alvo_calcula_a_mesma_pasta(self):
        import hcore
        a = self.alvo("um", "loja")
        self.assertEqual(hcore.pasta_fabrica(a), fabrica.pasta_fabrica(a))
        self.assertEqual(hcore.zpath(a, "backups"), os.path.join(fabrica.pasta_fabrica(a), "copias"))
        self.assertEqual(hcore.zpath(a, "facts"), os.path.join(a, ".swarm", "projeto", "fatos"))


class RaizRelativaRecusada(Base):
    """CS_FABRICA_DIR relativo: a cslib e o motor copiado ao alvo recusam os dois (nada é gravado sob o cwd)."""

    def test_cslib_e_hcore_recusam_raiz_relativa(self):
        import hcore
        a = self.alvo("loja")
        antes = os.getcwd()
        os.chdir(a)
        self.addCleanup(os.chdir, antes)
        os.environ["CS_FABRICA_DIR"] = os.path.join("rel", "fab")
        with self.assertRaises(CsError):
            fabrica.pasta_fabrica(a)
        with self.assertRaises(CsError):
            jsonio.write_json_atomic(zonas.swarm_path(a, "probes", "bank.json5"), {"x": 1}, target=a)
        with self.assertRaises(hcore.StateError) as cm:
            hcore.pasta_fabrica(a)
        self.assertIn("absolut", str(cm.exception))
        with self.assertRaises(hcore.StateError):
            hcore.zpath(a, "backups")
        self.assertFalse(os.path.exists(os.path.join(a, "rel")), "nada gravado sob o cwd (dentro do alvo)")
        self.assertEqual(os.listdir(a), [])


class RaizPorSymlink(Base):
    """CS_FABRICA_DIR que passa por symlink (ex.: /tmp -> /private/tmp): a forma realpath da pasta da fábrica DESTE
    alvo é aceita pela trava; `<fab>x`, `..` para outro alvo e symlink plantado dentro da fábrica continuam recusados."""

    def setUp(self):
        super().setUp()
        self.real = os.path.join(self.tmp, "fab-real")
        os.makedirs(self.real)
        self.link = os.path.join(self.tmp, "fab-link")
        os.symlink(self.real, self.link)
        os.environ["CS_FABRICA_DIR"] = self.link
        self.a = self.alvo("a", "loja")
        self.b = self.alvo("b", "outra")
        self.fa_real = os.path.join(self.real, os.path.basename(fabrica.pasta_fabrica(self.a)))
        self.fb_real = os.path.join(self.real, os.path.basename(fabrica.pasta_fabrica(self.b)))

    def test_escrita_pela_forma_realpath_e_aceita(self):
        alvo = os.path.join(self.fa_real, "regeneracao", "sondas", "b.json5")
        jsonio.write_json_atomic(alvo, {"x": 1}, target=self.a)
        self.assertTrue(os.path.isfile(alvo))
        self.assertTrue(os.path.isfile(os.path.join(fabrica.pasta_fabrica(self.a), "regeneracao", "sondas", "b.json5")))
        self.assertEqual(paths.ensure_inside_specialists(self.a, alvo), alvo)

    def test_prefixo_de_nome_continua_recusado(self):
        for p in (os.path.join(self.fa_real + "x", "y.json5"), self.fa_real + "x"):
            with self.assertRaises(CsError, msg=p):
                jsonio.write_json_atomic(p, {}, target=self.a)
        self.assertFalse(os.path.exists(self.fa_real + "x"))

    def test_ponto_ponto_para_outro_alvo_continua_recusado(self):
        jsonio.write_json_atomic(os.path.join(self.fb_real, "regeneracao", "x0.json5"), {}, target=self.b)
        sujo = os.path.join(self.fa_real, "..", os.path.basename(self.fb_real), "regeneracao", "x.json5")
        with self.assertRaises(CsError):
            jsonio.write_json_atomic(sujo, {}, target=self.a)
        self.assertFalse(os.path.exists(os.path.join(self.fb_real, "regeneracao", "x.json5")))

    def test_symlink_dentro_da_fabrica_continua_recusado(self):
        jsonio.write_json_atomic(os.path.join(self.fa_real, "regeneracao", "sondas", "b.json5"), {}, target=self.a)
        fora = os.path.join(self.tmp, "fora3")
        os.makedirs(fora)
        z = os.path.join(self.fa_real, "regeneracao")
        shutil.rmtree(z)
        os.symlink(fora, z)
        with self.assertRaises(CsError):
            jsonio.write_json_atomic(os.path.join(z, "x.json5"), {}, target=self.a)
        alvo_link = os.path.join(self.fa_real, "arquivo-link.json5")
        os.symlink(os.path.join(fora, "y.json5"), alvo_link)
        with self.assertRaises(CsError):
            jsonio.write_json_atomic(alvo_link, {}, target=self.a)
        self.assertEqual(os.listdir(fora), [])

    def test_pasta_da_fabrica_de_outro_alvo_pela_forma_realpath_e_recusada(self):
        p = os.path.join(self.fb_real, "regeneracao", "novo.json5")
        with self.assertRaises(CsError):
            jsonio.write_json_atomic(p, {}, target=self.a)
        self.assertFalse(os.path.exists(p))


class ZonasDaFabrica(Base):
    def test_marcadas_no_mapa(self):
        self.assertEqual(zonas.fabrica_zonas(), {"regeneracao": "regeneracao", "trabalho/temporario": "temporario",
                                                 "trabalho/copias": "copias"})

    def test_zonas_da_fabrica_saem_do_alvo_e_as_da_arvore_ficam(self):
        a = self.alvo("loja")
        fab = fabrica.pasta_fabrica(a)
        for logico, sub in (("probes/bank.json5", "regeneracao/sondas/bank.json5"),
                            ("panel/plan.json5", "regeneracao/painel/plan.json5"),
                            ("interview.jsonl", "regeneracao/entrevista.jsonl"),
                            ("ledger.jsonl", "regeneracao/ledger.jsonl"),
                            ("report.md", "regeneracao/report.md"),
                            ("evidence/x.txt", "regeneracao/evidencias/x.txt"),
                            ("tmp/exam/dev", "temporario/exam/dev"),
                            ("backups/settings/x", "copias/settings/x")):
            self.assertEqual(zonas.swarm_path(a, logico), os.path.join(fab, *sub.split("/")), logico)
        sw = os.path.join(a, ".swarm")
        for logico, zona in (("facts/glossary.json5", "projeto/fatos/glossary.json5"),
                             ("facts/inventory.json5", "projeto/conhecimento/inventario.json5"),
                             ("facts/graph.json5", "projeto/conhecimento/grafo.json5"),
                             ("knowledge/a.json5", "projeto/conhecimento/a.json5"),
                             ("team.json5", "projeto/time.json5"),
                             ("state/board.json5", "trabalho/estado/board.json5"),
                             ("brief-schema.json5", "motor/harness/brief-schema.json5"),
                             ("bin/cs-x", "motor/comandos/cs-x")):
            self.assertEqual(zonas.swarm_path(a, logico), os.path.join(sw, *zona.split("/")), logico)
        self.assertTrue(zonas.eh_da_fabrica("probes/bank.json5"))
        self.assertTrue(zonas.eh_da_fabrica("backups"))
        self.assertFalse(zonas.eh_da_fabrica("facts/inventory.json5"))
        self.assertFalse(zonas.eh_da_fabrica("state/board.json5"))

    def test_pasta_continua_devolvendo_o_caminho_da_zona(self):
        self.assertEqual(zonas.pasta("probes/bank.json5"), "regeneracao/sondas/bank.json5")
        self.assertEqual(zonas.pasta("backups/x"), "trabalho/copias/x")


class RotuloExibido(Base):
    """`zonas.rotulo(rel, target=None)`: caminho EXIBIDO. Zona do alvo: `.swarm/...`; zona da fábrica: `fabrica:...`
    sem alvo (ajuda/aviso) e o caminho REAL com alvo (erro que manda abrir/consertar o arquivo), `~` sob o HOME."""

    def test_zona_do_alvo_inalterada(self):
        a = self.alvo("loja")
        for rel, esperado in (("team.json5", ".swarm/projeto/time.json5"),
                              ("facts/glossary.json5", ".swarm/projeto/fatos/glossary.json5"),
                              ("state/board.json5", ".swarm/trabalho/estado/board.json5"),
                              ("", ".swarm")):
            self.assertEqual(zonas.rotulo(rel), esperado, rel)
            self.assertEqual(zonas.rotulo(rel, a), esperado, rel)
            self.assertEqual(zonas.rotulo(rel, target=a), esperado, rel)

    def test_zona_da_fabrica_sem_alvo_usa_rotulo_fabrica(self):
        self.assertEqual(zonas.rotulo("panel/x.json5"), "fabrica:regeneracao/painel/x.json5")
        self.assertEqual(zonas.rotulo("interview.jsonl"), "fabrica:regeneracao/entrevista.jsonl")
        self.assertEqual(zonas.rotulo("backups/settings/y"), "fabrica:copias/settings/y")
        self.assertEqual(zonas.rotulo("tmp/exam"), "fabrica:temporario/exam")

    def test_zona_da_fabrica_com_alvo_mostra_o_caminho_real(self):
        a = self.alvo("loja")
        r = zonas.rotulo("panel/x.json5", a)
        self.assertEqual(r, os.path.join(fabrica.pasta_fabrica(a), "regeneracao", "painel", "x.json5"))
        self.assertEqual(r, zonas.swarm_path(a, "panel/x.json5"))
        self.assertRegex(r.replace(os.sep, "/"), r"/loja-[0-9a-f]{12}/regeneracao/painel/x\.json5$")
        self.assertTrue(r.startswith(self.fab + os.sep), r)              # fora do HOME: sem `~`
        self.assertNotIn(".swarm", r)
        self.assertFalse(os.path.exists(self.fab), "rotulo é consulta pura: não cria a pasta da fábrica")

    def test_fabrica_sob_o_home_abrevia_com_til(self):
        home = os.path.join(self.tmp, "home")
        os.makedirs(home)
        os.environ.pop("CS_FABRICA_DIR")
        os.environ["HOME"] = home
        a = self.alvo("loja")
        r = zonas.rotulo("panel/x.json5", a)
        self.assertTrue(r.startswith("~" + os.sep + fabrica.PADRAO_DIRNAME + os.sep), r)
        self.assertRegex(r.replace(os.sep, "/"), r"^~/\.codebase-specialists/loja-[0-9a-f]{12}/regeneracao/painel/x\.json5$")
        self.assertEqual(os.path.expanduser(r), zonas.swarm_path(a, "panel/x.json5"))
        self.assertFalse(os.path.exists(os.path.join(home, fabrica.PADRAO_DIRNAME)), "não cria nada no HOME")

    def test_prefixo_de_nome_do_home_nao_abrevia(self):
        home = os.path.join(self.tmp, "home")
        os.makedirs(home)
        os.environ["HOME"] = home
        os.environ["CS_FABRICA_DIR"] = home + "2"                        # irmão com o mesmo prefixo: não é o HOME
        a = self.alvo("loja")
        r = zonas.rotulo("panel/x.json5", a)
        self.assertFalse(r.startswith("~"), r)
        self.assertTrue(r.startswith(home + "2" + os.sep), r)


class TravaCA07(Base):
    def setUp(self):
        super().setUp()
        self.a = self.alvo("a", "loja")
        self.b = self.alvo("b", "outra")

    def escreve(self, alvo, *logico):
        jsonio.write_json_atomic(zonas.swarm_path(alvo, *logico), {"x": 1}, target=alvo)

    def test_grava_na_pasta_da_fabrica_e_em_swarm(self):
        self.escreve(self.a, "probes", "bank.json5")
        self.escreve(self.a, "facts", "inventory.json5")
        self.assertTrue(os.path.isfile(os.path.join(fabrica.pasta_fabrica(self.a), "regeneracao", "sondas", "bank.json5")))
        self.assertTrue(os.path.isfile(os.path.join(self.a, ".swarm", "projeto", "conhecimento", "inventario.json5")))
        self.assertFalse(os.path.exists(os.path.join(self.a, ".swarm", "regeneracao")))

    def test_recusa_fora_de_swarm_e_da_fabrica(self):
        for p in (os.path.join(self.a, "src", "x.py"), os.path.join(self.tmp, "solto.json"),
                  os.path.join(self.fab, "qualquer", "x")):
            with self.assertRaises(CsError, msg=p):
                paths.ensure_inside_specialists(self.a, p)

    def test_recusa_a_pasta_da_fabrica_de_outro_alvo(self):
        self.escreve(self.b, "probes", "bank.json5")
        alheio = os.path.join(fabrica.pasta_fabrica(self.b), "regeneracao", "sondas", "novo.json5")
        with self.assertRaises(CsError):
            paths.ensure_inside_specialists(self.a, alheio)
        self.assertFalse(os.path.exists(alheio))

    def test_recusa_ponto_ponto_para_a_pasta_de_outro_alvo(self):
        self.escreve(self.a, "probes", "bank.json5")
        self.escreve(self.b, "probes", "bank.json5")
        fa = fabrica.pasta_fabrica(self.a)
        sujo = os.path.join(fa, "..", os.path.basename(fabrica.pasta_fabrica(self.b)), "regeneracao", "x.json5")
        with self.assertRaises(CsError):
            jsonio.write_json_atomic(sujo, {}, target=self.a)
        self.assertFalse(os.path.exists(os.path.join(fabrica.pasta_fabrica(self.b), "regeneracao", "x.json5")))

    def test_recusa_pasta_da_fabrica_symlink(self):
        self.escreve(self.a, "probes", "bank.json5")
        self.escreve(self.b, "probes", "bank.json5")
        fa = fabrica.pasta_fabrica(self.a)
        shutil.rmtree(fa)
        os.symlink(fabrica.pasta_fabrica(self.b), fa)
        antes = sorted(os.listdir(os.path.join(fabrica.pasta_fabrica(self.b), "regeneracao", "sondas")))
        with self.assertRaises(CsError):
            self.escreve(self.a, "probes", "novo.json5")
        self.assertEqual(sorted(os.listdir(os.path.join(fabrica.pasta_fabrica(self.b), "regeneracao", "sondas"))), antes)

    def test_recusa_symlink_relativo_com_ponto_ponto_sem_criar_pasta(self):
        fora = os.path.join(self.tmp, "fora")
        os.makedirs(fora)
        os.makedirs(self.fab)
        os.symlink(os.path.join("..", "fora"), fabrica.pasta_fabrica(self.a))
        with self.assertRaises(CsError):
            self.escreve(self.a, "probes", "bank.json5")
        self.assertEqual(os.listdir(fora), [])

    def test_recusa_zona_interna_que_e_symlink_para_fora(self):
        self.escreve(self.a, "probes", "bank.json5")
        fora = os.path.join(self.tmp, "fora2")
        os.makedirs(fora)
        z = os.path.join(fabrica.pasta_fabrica(self.a), "regeneracao")
        shutil.rmtree(z)
        os.symlink(fora, z)
        with self.assertRaises(CsError):
            self.escreve(self.a, "probes", "bank.json5")
        self.assertEqual(os.listdir(fora), [])

    def test_raiz_nao_gravavel_recusa_com_mensagem_e_sem_cair_no_alvo(self):
        if os.name == "nt" or os.geteuid() == 0:
            self.skipTest("permissão POSIX não gravável não se aplica")
        home = os.path.join(self.tmp, "home-ro")
        os.makedirs(home)
        os.chmod(home, stat.S_IRUSR | stat.S_IXUSR)
        os.environ.pop("CS_FABRICA_DIR")
        os.environ["HOME"] = home
        with self.assertRaises(CsError) as cm:
            self.escreve(self.a, "probes", "bank.json5")
        self.assertIn("pasta da fábrica", str(cm.exception))
        self.assertFalse(os.path.exists(os.path.join(self.a, ".swarm")))


class TravaMostraTil(Base):
    """[MENOR·REGRESSÃO] erro que pede ao usuário para consertar algo na pasta da fábrica mostra o caminho REAL
    abreviado com `~` (zonas._abrevia_home), nunca o absoluto do HOME."""

    def setUp(self):
        super().setUp()
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)
        os.environ.pop("CS_FABRICA_DIR")
        os.environ["HOME"] = self.home
        self.a = self.alvo("a", "loja")

    def til(self, msg):
        self.assertNotIn(self.home, msg)
        self.assertIn("~" + os.sep + fabrica.PADRAO_DIRNAME + os.sep, msg)

    def test_garantir_pasta_symlink_mostra_til(self):
        fora = os.path.join(self.tmp, "fora")
        os.makedirs(fora)
        os.makedirs(os.path.join(self.home, fabrica.PADRAO_DIRNAME))
        os.symlink(fora, fabrica.pasta_fabrica(self.a))
        with self.assertRaises(CsError) as cm:
            fabrica.garantir(self.a)
        self.til(cm.exception.render())

    def test_garantir_pasta_que_e_arquivo_mostra_til(self):
        os.makedirs(os.path.join(self.home, fabrica.PADRAO_DIRNAME))
        with open(fabrica.pasta_fabrica(self.a), "w") as fh:
            fh.write("x")
        with self.assertRaises(CsError) as cm:
            fabrica.garantir(self.a)
        self.til(cm.exception.render())

    def test_ensure_inside_fora_e_symlink_mostram_til(self):
        outro = self.alvo("b", "outra")
        alheio = os.path.join(fabrica.garantir(outro), "x.json5")
        with self.assertRaises(CsError) as cm:
            fabrica.ensure_inside_fabrica(self.a, alheio)
        self.til(cm.exception.render())
        fa = fabrica.garantir(self.a)
        os.symlink(os.path.join(self.tmp, "nada"), os.path.join(fa, "lnk"))
        with self.assertRaises(CsError) as cm:
            fabrica.ensure_inside_fabrica(self.a, os.path.join(fa, "lnk"))
        self.til(cm.exception.render())

    def test_raiz_nao_gravavel_mostra_til(self):
        if os.name == "nt" or os.geteuid() == 0:
            self.skipTest("permissão POSIX não gravável não se aplica")
        os.chmod(self.home, stat.S_IRUSR | stat.S_IXUSR)
        with self.assertRaises(CsError) as cm:
            fabrica.garantir(self.a)
        msg = cm.exception.render()
        self.assertNotIn(self.home + os.sep, msg)
        self.assertIn("~" + os.sep + fabrica.PADRAO_DIRNAME, msg)


TOPS_RASTRO = ("regeneracao", "trabalho/temporario", "trabalho/copias", "fonte", "docs", "LEIA-ME.md", "sanitize.json5")


class DetectorRastro(Base):
    """CA-04 (review r12): o porteiro do `cs.py` acha o rastro da fábrica que um alvo 0.19.x/0.20.0 ainda guarda na
    `.swarm/` com a MESMA regra do upgrade (`upgrade.core._tem_rastro`)."""

    def novo(self, *partes):
        a = self.alvo(*(partes or ("loja",)))
        for rel in ("projeto/execucao.json5", "projeto/time.json5", "trabalho/eventos.jsonl", "motor/comandos/cs-estado",
                    "projeto/conhecimento/inventario.json5", ".gitignore"):
            p = os.path.join(a, ".swarm", *rel.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as fh:
                fh.write("{}\n")
        return a

    def test_lista_igual_a_do_upgrade(self):
        from upgrade import core as up
        self.assertEqual(tuple(zonas.RASTRO_FORA_DAS_ZONAS), tuple(up.RASTRO_FORA_DAS_ZONAS))
        self.assertEqual(sorted(list(zonas.fabrica_zonas()) + list(zonas.RASTRO_FORA_DAS_ZONAS)), sorted(TOPS_RASTRO))

    def test_acha_cada_top_de_rastro(self):
        from upgrade import core as up
        for i, top in enumerate(TOPS_RASTRO):
            a = self.novo("t%d" % i, "loja")
            p = os.path.join(a, ".swarm", *top.split("/"))
            if "." in os.path.basename(top):
                with open(p, "w") as fh:
                    fh.write("x\n")
                esperado = ".swarm/" + top
            else:
                os.makedirs(os.path.join(p, "sub"))
                with open(os.path.join(p, "sub", "ledger.jsonl"), "w") as fh:
                    fh.write("{}\n")
                esperado = ".swarm/" + top + "/"
            self.assertEqual(zonas.achados_rastro_fabrica(a), [esperado], top)
            self.assertTrue(up._tem_rastro(os.path.join(a, ".swarm")), "mesma regra do upgrade: " + top)

    def test_alvo_novo_e_sem_swarm_nao_acham_nada(self):
        from upgrade import core as up
        a = self.novo()
        self.assertEqual(zonas.achados_rastro_fabrica(a), [])
        self.assertFalse(up._tem_rastro(os.path.join(a, ".swarm")))
        self.assertEqual(zonas.achados_rastro_fabrica(self.alvo("vazio")), [])

    def test_swarm_symlink_nao_acha_como_o_upgrade(self):
        from upgrade import core as up
        real = self.novo("real", "loja")
        os.makedirs(os.path.join(real, ".swarm", "regeneracao"))
        a = self.alvo("link", "loja")
        os.symlink(os.path.join(real, ".swarm"), os.path.join(a, ".swarm"))
        self.assertFalse(up._tem_rastro(os.path.join(a, ".swarm")))
        self.assertEqual(zonas.achados_rastro_fabrica(a), [])

    def test_mensagem_cita_achados_upgrade_e_pasta_da_fabrica(self):
        a = self.novo()
        msg = zonas.mensagem_rastro_fabrica("cs.py sanitize", [".swarm/regeneracao/", ".swarm/sanitize.json5"], a)
        for needle in ("cs.py sanitize recusado", ".swarm/regeneracao/", ".swarm/sanitize.json5", "nada foi escrito",
                       "pasta da fábrica", "cs.py upgrade", "cs.py upgrade --apply", "projeto/conhecimento"):
            self.assertIn(needle, msg)


CS_PY = os.path.join(SCRIPTS, "cs.py")


class PorteiroRastroCLI(Base):
    """CA-04 (review r12, BLOQUEANTE): num alvo 0.19.x/0.20.0 com rastro na `.swarm/`, todo subcomando exceto
    `upgrade` recusa ANTES de escrever (exit 3), citando `cs.py upgrade`; nada vai para a pasta da fábrica nem para a
    `.swarm/`. Alvo novo, ou já atualizado, não é afetado."""

    def setUp(self):
        super().setUp()
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)
        self.a = self.alvo("loja")

    def put(self, rel, txt):
        p = os.path.join(self.a, ".swarm", *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(txt)

    def alvo_0191(self, versao="0.19.1"):
        self.put("projeto/execucao.json5", '{schema_version: 1, run_id: "r", platforms: ["claude-code"], '
                                           'stages: {}, skill_version: "%s"}\n' % versao)
        self.put("projeto/time.json5", "{agents: []}\n")
        self.put("trabalho/eventos.jsonl", '{"seq":0}\n')
        self.put("regeneracao/ledger.jsonl", '{"by":"Ana"}\n')
        self.put("regeneracao/sondas/bank.json5", "{probes: []}\n")
        self.put("sanitize.json5", "{ok: true}\n")

    def cs(self, *argv):
        env = dict(os.environ, CS_FABRICA_DIR=self.fab, HOME=self.home, PYTHONDONTWRITEBYTECODE="1")
        env.pop("CLAUDE_PROJECT_DIR", None)
        p = subprocess.run([sys.executable, CS_PY, "--target", self.a] + list(argv), cwd=self.a, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

    def foto(self):
        out = {}
        for d, _dirs, files in os.walk(self.tmp):
            for f in files:
                p = os.path.join(d, f)
                with open(p, "rb") as fh:
                    out[os.path.relpath(p, self.tmp)] = fh.read()
        return out

    def gate(self, command, **kw):
        import argparse
        import cs as cli
        return cli._layout_gate(argparse.Namespace(command=command, target=self.a, **kw))

    def test_subcomandos_que_gravam_recusam_com_exit_3_e_nada_escrito(self):
        self.alvo_0191()
        antes = self.foto()
        for argv in (["sanitize", "--apply"], ["stage", "load", "init"], ["scan"], ["team", "derive"], ["team", "core", "pack", "--out", os.path.join(self.tmp, "fora-pack")],
                     ["interview", "ask", "--id", "q1", "--question", "prazo"], ["harness", "selftest"],
                     ["probes", "generate"], ["report"]):
            rc, out, err = self.cs(*argv)
            self.assertEqual(rc, 3, "%s → %d\n%s%s" % (argv, rc, out[-800:], err[-800:]))
            self.assertIn("cs.py upgrade", err, argv)
            self.assertIn(".swarm/regeneracao/", err, argv)
            self.assertIn(".swarm/sanitize.json5", err, argv)
            self.assertEqual(self.foto(), antes, "%s escreveu algo" % argv)
            self.assertFalse(os.path.exists(self.fab), "%s criou a pasta da fábrica" % argv)

    def test_harness_validate_so_le_e_passa(self):
        """O próprio `upgrade --apply` roda `harness validate --strict` no alvo real antes de mover o rastro (pré-
        condição do state-format): só lê o estado, passa pelo porteiro e não escreve nada."""
        self.alvo_0191()
        antes = self.foto()
        self.assertIsNone(self.gate("harness", harness_cmd="validate"))
        rc, out, err = self.cs("harness", "validate", "--strict", "--allow-empty")
        self.assertNotIn("ainda guarda o rastro", err)
        self.assertEqual(self.foto(), antes, "harness validate escreveu algo")
        self.assertFalse(os.path.exists(self.fab))

    def test_upgrade_passa_pelo_porteiro(self):
        self.alvo_0191()
        self.assertIsNone(self.gate("upgrade"))
        rc, out, err = self.cs("upgrade")
        self.assertNotIn("ainda guarda o rastro", err)

    def test_alvo_ja_na_versao_da_skill_nao_e_afetado(self):
        with open(os.path.join(os.path.dirname(SCRIPTS), "VERSION")) as fh:
            versao = fh.read().strip()
        self.alvo_0191(versao)
        self.assertIsNone(self.gate("sanitize", apply=True))

    def test_alvo_novo_sem_rastro_nao_e_afetado(self):
        subprocess.run(["git", "-C", self.a, "init", "-q"], check=True)
        rc, out, err = self.cs("init")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(zonas.achados_rastro_fabrica(self.a), [], "o init da skill nova não planta rastro")
        self.assertIsNone(self.gate("sanitize", apply=True))
        self.assertIsNone(self.gate("stage"))

    def test_alvo_0191_podado_sem_rastro_nao_e_afetado(self):
        self.alvo_0191()
        shutil.rmtree(os.path.join(self.a, ".swarm", "regeneracao"))
        os.remove(os.path.join(self.a, ".swarm", "sanitize.json5"))
        self.assertIsNone(self.gate("sanitize", apply=True))


if __name__ == "__main__":
    unittest.main()
