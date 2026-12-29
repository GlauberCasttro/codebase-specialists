"""iter31 (0.19.0, D-65/D-67): cs-memoria em português — subcomandos e flags em português na ajuda e nas mensagens,
o inglês continua aceito por baixo (sem aparecer na ajuda); o caderno usa o marcador novo e LÊ o antigo (cs-mem).
Fixture: repo sintético do harness; pessoa = "Ana"."""
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "harness", "tests"))
import fixture  # noqa: E402
import mem  # noqa: E402
import j5  # noqa: E402

MEM = os.path.join(os.path.dirname(HERE), "mem.py")
AG = "dev-billing"
PT = ("adicionar", "registrar-licao", "retirar", "injetar", "arquivar", "conferir", "buscar", "revalidar",
      "consolidar", "estatisticas", "caderno")
EN = ("add", "correct", "retract", "inject", "archive", "check", "search", "revalidate", "consolidate", "stats",
      "notebook")
EN_FLAGS = ("--wrong", "--right", "--why", "--reason")


def cli(root, *args):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, MEM] + list(args), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")


def nb_path(root):
    return os.path.join(root, ".claude", "agent-memory", AG, "MEMORY.md")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


class Base(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo()
        with open(os.path.join(self.root, ".swarm", "projeto", "execucao.json5"), "w") as f:
            f.write(j5.dumps({"platforms": ["claude-code"]}))

    def tearDown(self):
        fixture.rm(self.root)

    def licao(self, *flags, **kw):
        code, out, err = cli(self.root, "registrar-licao", "--agent", AG, *flags)
        self.assertEqual(code, 0, out + err)


class TestAjuda(Base):
    def test_ajuda_geral_so_portugues(self):
        code, out, err = cli(self.root, "--help")
        self.assertEqual(code, 0, err)
        names = set(re.findall(r"[a-z][a-z-]+", out.split("{", 1)[1].split("}", 1)[0]))
        for s in PT:
            self.assertIn(s, names)
        self.assertFalse(names & set(EN), names & set(EN))
        self.assertIn("cs-memoria", out)

    def test_ajuda_dos_subcomandos_sem_flag_em_ingles(self):
        for sub in PT:
            code, out, err = cli(self.root, sub, "--help")
            self.assertEqual(code, 0, sub + err)
            for f in EN_FLAGS:
                self.assertIsNone(re.search(r"(?<![\w-])%s(?![\w-])" % f, out), "%s mostra %s" % (sub, f))
        self.assertIn("--errado", cli(self.root, "registrar-licao", "--help")[1])


class TestPortuguesEIngles(Base):
    def test_registrar_licao_pt_e_correct_en_equivalem(self):
        self.licao("--errado", "somar float", "--certo", "somar centavos pt-a1", "--porque", "arredondamento")
        code, out, err = cli(self.root, "correct", "--agent", AG, "--wrong", "dividir sem guarda",
                             "--right", "guardar divisor en-a2", "--why", "divisao por zero")
        self.assertEqual(code, 0, out + err)
        rules = " ".join(l["rule"] for l in mem.load_lessons(self.root, AG))
        self.assertIn("pt-a1", rules)
        self.assertIn("en-a2", rules)

    def test_flag_com_igual_e_valor(self):
        code, out, err = cli(self.root, "registrar-licao", "--agent", AG, "--errado=x", "--certo=somar y-igual",
                             "--porque=z", "--dry-run")
        self.assertEqual(code, 0, out + err)
        self.assertIn("y-igual", out)

    def test_buscar_e_search(self):
        self.licao("--errado", "x", "--certo", "zebrafrete regra", "--porque", "y")
        for sub in ("buscar", "search"):
            code, out, err = cli(self.root, sub, "zebrafrete")
            self.assertEqual(code, 0, err)
            self.assertIn("zebrafrete", out)

    def test_retirar_exige_motivo_e_cita_o_nome_novo(self):
        self.licao("--errado", "x", "--certo", "regra-r1", "--porque", "y")
        lid = mem.load_lessons(self.root, AG)[0]["id"]
        code, out, err = cli(self.root, "retirar", lid)
        self.assertNotEqual(code, 0)
        self.assertIn("cs-memoria retirar", out + err)
        self.assertIn("--motivo", out + err)
        self.assertEqual(cli(self.root, "retirar", lid, "--motivo", "regra errada")[0], 0)
        self.assertEqual(mem.load_lessons(self.root, AG)[0]["status"], "retracted")

    def test_todo_subcomando_antigo_continua_aceito(self):
        for pt, en in zip(PT, EN):
            self.assertEqual(mem.SUBCOMANDOS_EN[pt], en)
            self.assertEqual(mem.normalizar_argv([en, "x"])[0], pt)
            self.assertEqual(mem.normalizar_argv([pt, "x"])[0], pt)

    def test_controle_so_o_primeiro_token_e_subcomando(self):
        # o valor de uma flag igual a um nome antigo NÃO é traduzido (fail-closed: nada muda de significado)
        self.assertEqual(mem.normalizar_argv(["--root", "r", "buscar", "search"]), ["--root", "r", "buscar", "search"])
        self.assertEqual(mem.normalizar_argv(["buscar", "--agent", "check"]), ["buscar", "--agent", "check"])

    def test_controle_sem_subcomando_recusa(self):
        self.assertEqual(cli(self.root)[0], 2)


class TestCadernoMarcador(Base):
    def test_caderno_novo_usa_o_marcador_novo(self):
        self.licao("--errado", "x", "--certo", "regra-n1", "--porque", "y")
        txt = read(nb_path(self.root))
        self.assertTrue(txt.startswith("<!-- cs-memoria:inicio"), txt[:80])
        self.assertIn("<!-- cs-memoria:fim -->", txt)
        self.assertIsNone(re.search(r"cs-mem(?![\w-])", txt), "nome antigo no caderno")
        self.assertIn("cs-memoria buscar", txt)

    def test_caderno_cita_so_flags_em_portugues(self):
        """CA-06: o caderno é texto emitido — nenhuma flag que a tabela traduz aparece no nome inglês."""
        self.licao("--errado", "x", "--certo", "regra-n4", "--porque", "y")
        txt = read(nb_path(self.root))
        self.assertIn("--caminhos", txt)
        rx = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(f) for f in mem.FLAGS_PT))
        self.assertEqual(sorted(set(rx.findall(txt))), [], "flag em inglês no caderno")

    def test_caderno_com_marcador_antigo_e_lido_e_regenerado_sem_duplicar(self):
        self.licao("--errado", "x", "--certo", "regra-n2", "--porque", "y")
        p = nb_path(self.root)
        antigo = read(p).replace("cs-memoria:inicio (gerado pelo cs-memoria;", "cs-mem:inicio (gerado pelo cs-mem;") \
            .replace("cs-memoria:fim", "cs-mem:fim") + "\nnota da Ana\n"
        with open(p, "w", encoding="utf-8") as f:
            f.write(antigo)
        blk, free = mem.split_notebook(antigo)
        self.assertIsNotNone(blk)
        self.assertIn("nota da Ana", free)
        probs = mem.check_notebook_detail(self.root, AG)
        self.assertNotIn("missing", [d["kind"] for d in probs])
        self.assertNotIn("duplicate", [d["kind"] for d in probs])
        self.assertTrue(mem.write_notebook(self.root, AG))
        novo = read(p)
        self.assertEqual(novo.count("<!-- cs-memoria:inicio"), 1)
        self.assertNotIn("cs-mem:", novo)
        self.assertIn("nota da Ana", novo)
        self.assertEqual(mem.check_notebook(self.root, AG), [])

    def test_controle_marcador_antigo_solto_na_area_livre_e_acusado(self):
        self.licao("--errado", "x", "--certo", "regra-n3", "--porque", "y")
        p = nb_path(self.root)
        with open(p, "a", encoding="utf-8") as f:
            f.write("\n<!-- cs-mem:inicio sobra -->\n")
        self.assertIn("duplicate", [d["kind"] for d in mem.check_notebook_detail(self.root, AG)])


def _opcoes_da_ajuda(sub):
    """Opções longas que a ajuda de `cs-memoria <sub>` mostra (o que o usuário vê)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            mem.main(["--root", HERE, sub, "--help"])
        except SystemExit:
            pass
    return set(re.findall(r"(?<![\w-])(--[a-z][a-z0-9-]*)", buf.getvalue()))


def divergencias_de_nomes(sub_local, flags_local, nomes_mod, subs_ajuda):
    """Compara a tabela LOCAL do mem.py com a seção da memória na tabela única (nomes.json5), nos dois sentidos.
    Subcomandos: `subcomandos["cs-mem"]` inteiro. Flags: a tabela única é global; a seção da memória são as flags dela
    que o parser do cs-memoria conhece (pelo nome pt ou en que a ajuda de cada subcomando mostra)."""
    probs = []
    unica_sub = nomes_mod.subcomandos_en_pt("cs-mem") if hasattr(nomes_mod, "subcomandos_en_pt") else \
        dict((nomes_mod.tabela().get("subcomandos") or {}).get("cs-mem") or {})
    for en, pt in sorted(sub_local.items()):
        if unica_sub.get(en) != pt:
            probs.append("subcomando %s: mem.py=%s, nomes.json5=%s" % (en, pt, unica_sub.get(en)))
    for en, pt in sorted(unica_sub.items()):
        if en not in sub_local:
            probs.append("subcomando %s->%s só na tabela única" % (en, pt))
    unica_fl = nomes_mod.flags_en_pt()
    for en, pt in sorted(flags_local.items()):
        if unica_fl.get(en) != pt:
            probs.append("flag %s: mem.py=%s, nomes.json5=%s" % (en, pt, unica_fl.get(en)))
    pt_en = {pt: en for en, pt in unica_fl.items()}
    for sub, opcoes in sorted(subs_ajuda.items()):
        for o in sorted(opcoes):
            if o in unica_fl:
                probs.append("%s: a ajuda mostra %s, que a tabela única traduz para %s" % (sub, o, unica_fl[o]))
            elif o in pt_en and flags_local.get(pt_en[o]) != o:
                probs.append("%s: %s (de %s) falta na tabela local do mem.py" % (sub, o, pt_en[o]))
    return probs


class TestNomesIgualATabelaUnica(unittest.TestCase):
    """A tabela local do mem.py (ele roda isolado no alvo) não pode divergir da tabela única nomes.json5."""

    @classmethod
    def setUpClass(cls):
        import nomes
        cls.nomes = nomes
        cls.ajuda = {pt: _opcoes_da_ajuda(pt) for pt in mem.SUBCOMANDOS_PT.values()}

    def test_tabela_local_igual_a_unica(self):
        self.assertEqual(divergencias_de_nomes(mem.SUBCOMANDOS_PT, mem.FLAGS_PT, self.nomes, self.ajuda), [])

    def test_controle_divergencia_e_acusada_nos_dois_sentidos(self):
        sub = dict(mem.SUBCOMANDOS_PT)
        sub["search"] = "procurar"
        del sub["stats"]
        fl = dict(mem.FLAGS_PT)
        fl["--why"] = "--razao"
        del fl["--reason"]
        ajuda = {k: set(v) for k, v in self.ajuda.items()}
        ajuda["buscar"].add("--text")
        probs = "\n".join(divergencias_de_nomes(sub, fl, self.nomes, ajuda))
        for frag in ("subcomando search", "subcomando stats", "flag --why", "--motivo (de --reason) falta",
                     "a ajuda mostra --text"):
            self.assertIn(frag, probs)


class TestAjudaDoCli(unittest.TestCase):
    """CA-03: `cs.py --help` mostra a linha do cli.py da memória — binário e subcomandos só em português."""

    def test_ajuda_do_cli_so_portugues(self):
        import argparse
        import importlib.util
        spec = importlib.util.spec_from_file_location("cli_memoria", os.path.join(os.path.dirname(HERE), "cli.py"))
        cli = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cli)
        ap = argparse.ArgumentParser(prog="cs")
        cli.register(ap.add_subparsers(dest="cmd"))
        txt = ap.format_help()
        self.assertIn("cs-memoria", txt)
        self.assertIsNone(re.search(r"cs-mem(?![\w-])", txt), txt)
        for pt in mem.SUBCOMANDOS_PT.values():
            self.assertRegex(txt, r"(?<![\w-])%s(?![\w-])" % re.escape(pt))
        velhos = [en for en, pt in mem.SUBCOMANDOS_PT.items() if en != pt
                  and re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(en), txt)]
        self.assertEqual(velhos, [], txt)


class TestZonasDaMemoria(Base):
    """CA-15: memória, lições e índice vivem em trabalho/memoria/; fatos em projeto/fatos (inventário e grafo em
    regeneracao/); o índice antigo (INDEX_VERSION anterior) é refeito, e a busca acha a lição gravada."""

    def test_caminhos_nas_zonas(self):
        mp = mem.mem_paths(self.root)
        sw = os.path.join(self.root, ".swarm")
        self.assertEqual(mp["dir"], os.path.join(sw, "trabalho", "memoria"))
        self.assertEqual(mp["agents"], os.path.join(sw, "trabalho", "memoria", "agents"))
        self.assertEqual(mp["index"], os.path.join(sw, "trabalho", "memoria", "index"))
        self.assertEqual(mp["facts"], os.path.join(sw, "projeto", "fatos"))
        self.assertEqual(mp["team"], os.path.join(sw, "projeto", "time.json5"))
        self.assertEqual(mp["events"], os.path.join(sw, "trabalho", "estado", "events.jsonl"))
        self.assertGreaterEqual(mem.INDEX_VERSION, 3)

    def test_licao_gravada_e_achada_nas_zonas_sem_pasta_antiga(self):
        code, out, err = cli(self.root, "registrar-licao", "--agent", AG, "--wrong", "usar float no total-zona",
                             "--right", "centavos int", "--why", "a Ana achou")
        self.assertEqual(code, 0, out + err)
        sw = os.path.join(self.root, ".swarm")
        self.assertTrue(os.path.isfile(os.path.join(sw, "trabalho", "memoria", "agents", AG + ".json5")))
        for velha in ("memory", "state"):
            self.assertFalse(os.path.exists(os.path.join(sw, velha)), velha)
        code, out, err = cli(self.root, "buscar", "total-zona")
        self.assertEqual(code, 0, out + err)
        self.assertIn("total-zona", out)

    def test_inventario_e_grafo_em_conhecimento_entram_na_memoria(self):
        kd = os.path.join(self.root, ".swarm", "projeto", "conhecimento")
        os.makedirs(kd, exist_ok=True)
        with open(os.path.join(kd, "inventario.json5"), "w") as f:
            f.write(j5.dumps({"facts": [{"id": "inv.zona", "claim": "inventario-zebra listado", "scope": []}]}))
        with open(os.path.join(kd, "grafo.json5"), "w") as f:
            f.write(j5.dumps({"facts": [{"id": "gra.zona", "claim": "grafo-zebra listado", "scope": []}]}))
        res = mem.search(self.root, "inventario-zebra", k=3)
        self.assertIn("inv.zona", [r["id"] for r in res])
        self.assertIn("gra.zona", [r["id"] for r in mem.search(self.root, "grafo-zebra", k=3)])

    def test_inventario_e_grafo_em_regeneracao_entram_na_memoria(self):
        """lugar antigo (até a 0.20.0): o mem.py ainda lê, até o upgrade mover"""
        reg = os.path.join(self.root, ".swarm", "regeneracao")
        os.makedirs(reg, exist_ok=True)
        with open(os.path.join(reg, "inventario.json5"), "w") as f:
            f.write(j5.dumps({"facts": [{"id": "inv.velho", "claim": "inventario-zebra velho", "scope": []}]}))
        with open(os.path.join(reg, "grafo.json5"), "w") as f:
            f.write(j5.dumps({"facts": [{"id": "gra.velho", "claim": "grafo-zebra velho", "scope": []}]}))
        self.assertIn("inv.velho", [r["id"] for r in mem.search(self.root, "inventario-zebra", k=3)])
        self.assertIn("gra.velho", [r["id"] for r in mem.search(self.root, "grafo-zebra", k=3)])

    def test_indice_de_versao_antiga_e_refeito(self):
        mem.search(self.root, "centavos")
        man_p = os.path.join(mem.mem_paths(self.root)["index"], "manifest.json")
        import json
        with open(man_p) as f:
            man = json.load(f)
        self.assertEqual(man["v"], mem.INDEX_VERSION)
        man["v"] = mem.INDEX_VERSION - 1
        with open(man_p, "w") as f:
            json.dump(man, f)
        mem.search(self.root, "centavos")
        with open(man_p) as f:
            self.assertEqual(json.load(f)["v"], mem.INDEX_VERSION)


    def _status(self, did, query):
        return {r["id"]: r.get("status") for r in mem.search(self.root, query, k=10, include_stale=True)}.get(did)

    def test_reconstrucao_incremental_com_indice_existente(self):
        """Índice já existe e uma fonte muda: o ramo que decide manter/refazer roda (antes: NameError `root`)."""
        self.licao("--errado", "usar float no total incrum", "--certo", "centavos inteiros", "--porque", "a Ana achou")
        self.assertIn("incrum", " ".join(r["text"] for r in mem.search(self.root, "incrum")))
        self.licao("--errado", "abrir socket sem timeout incrdois", "--certo", "timeout explicito no cliente http",
                   "--porque", "travou em producao")
        code, out, err = cli(self.root, "buscar", "incrdois")
        self.assertEqual(code, 0, out + err)
        self.assertIn("incrdois", out)
        self.assertIn("incrum", " ".join(r["text"] for r in mem.search(self.root, "incrum")))

    def test_stale_refaz_fato_nas_duas_zonas_de_fatos(self):
        """Mudou o stale.json5: fato em projeto/fatos E fato em projeto/conhecimento (mapa de zonas) são refeitos;
        a lição (fonte que não é fato e não mudou) é mantida."""
        sw = os.path.join(self.root, ".swarm")
        reg = os.path.join(sw, "projeto", "conhecimento")
        fat = os.path.join(sw, "projeto", "fatos")
        os.makedirs(reg, exist_ok=True)
        os.makedirs(fat, exist_ok=True)
        with open(os.path.join(reg, "inventario.json5"), "w") as f:
            f.write(j5.dumps({"facts": [{"id": "inv.st", "claim": "inventario-stalezona listado", "scope": []}]}))
        with open(os.path.join(fat, "regras.json5"), "w") as f:
            f.write(j5.dumps({"facts": [{"id": "fat.st", "claim": "fatos-stalezona listado", "scope": []}]}))
        self.licao("--errado", "usar float stalezona", "--certo", "centavos stalezona", "--porque", "a Ana achou")
        self.assertEqual(self._status("inv.st", "inventario-stalezona"), "active")
        self.assertEqual(self._status("fat.st", "fatos-stalezona"), "active")
        mp = mem.mem_paths(self.root)
        os.makedirs(os.path.dirname(mp["stale"]), exist_ok=True)
        with open(mp["stale"], "w") as f:
            f.write(j5.dumps({"ids": ["inv.st", "fat.st"]}))
        self.assertEqual(self._status("inv.st", "inventario-stalezona"), "stale")
        self.assertEqual(self._status("fat.st", "fatos-stalezona"), "stale")
        self.assertTrue(mem.search(self.root, "stalezona", kinds=["lesson"]))


if __name__ == "__main__":
    unittest.main()
