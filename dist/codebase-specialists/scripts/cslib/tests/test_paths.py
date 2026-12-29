"""cslib.paths.classify — examples/ fora de pasta de teste é `example` (pode ter dono), não fixture."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import tempfile  # noqa: E402
import shutil  # noqa: E402
from cslib import paths, zonas  # noqa: E402


class Classify(unittest.TestCase):
    def test_example_dirs(self):
        for rel in ("examples/python-client/client.py", "example/main.go", "samples/demo/app.ts",
                    "sdk/examples/basic.py"):
            self.assertEqual(paths.classify(rel), paths.CAT_EXAMPLE, rel)

    def test_examples_under_tests_are_fixtures(self):
        for rel in ("tests/examples/case.json", "src/__tests__/samples/a.ts", "pkg/testdata/examples/x.txt"):
            self.assertEqual(paths.classify(rel), paths.CAT_FIXTURE, rel)

    def test_priority(self):
        self.assertEqual(paths.classify("examples/node_modules/x/index.js"), paths.CAT_VENDOR)
        self.assertEqual(paths.classify("examples/fixtures/a.json"), paths.CAT_FIXTURE)
        self.assertEqual(paths.classify("src/app.py"), paths.CAT_PRODUCT)

    def test_category_sets(self):
        self.assertIn(paths.CAT_EXAMPLE, paths.CATEGORIES)
        self.assertNotIn(paths.CAT_EXAMPLE, paths.IGNORED_CATEGORIES)
        self.assertEqual(paths.NOT_ANALYZED_CATEGORIES, paths.IGNORED_CATEGORIES | {paths.CAT_EXAMPLE})


class Zonas(unittest.TestCase):
    """iter31 (CA-15): o mapa de zonas vem da seção `pastas` de nomes.json5 (fonte única); caminho sem entrada volta igual."""

    def test_prefixo_mais_longo_vence(self):
        self.assertEqual(zonas.pasta("facts/glossary.json5"), "projeto/fatos/glossary.json5")
        self.assertEqual(zonas.pasta("facts/inventory.json5"), "projeto/conhecimento/inventario.json5")
        self.assertEqual(zonas.pasta("facts/graph.json5"), "projeto/conhecimento/grafo.json5")
        self.assertEqual(zonas.pasta("brief-schema.json5"), "motor/harness/brief-schema.json5")
        self.assertEqual(zonas.pasta("state/memory/agents/dev.json5"), "trabalho/memoria/agents/dev.json5")
        self.assertEqual(zonas.pasta("state/board.json5"), "trabalho/estado/board.json5")
        self.assertEqual(zonas.pasta("memory/index"), "trabalho/memoria/index")
        self.assertEqual(zonas.pasta("probes/exams/a.json5"), "regeneracao/sondas/exams/a.json5")

    def test_sem_entrada_volta_inalterado_e_fixos_nao_mudam(self):
        for rel in ("projeto/time.json5", ".engine/x", "instance.json", "algo/que/nao/existe"):
            self.assertEqual(zonas.pasta(rel), rel)

    def test_nenhum_destino_repete_origem_de_outra_entrada(self):
        m = zonas.mapa()
        self.assertTrue(m)
        self.assertEqual(sorted(set(m) & set(m.values())), [], "destino não pode ser origem de outra entrada")

    def test_swarm_path_e_redirecionados(self):
        # zona da fábrica sai do alvo (pasta da fábrica); zona do projeto fica em <alvo>/.swarm/
        fab = tempfile.mkdtemp(prefix="cs-fab-")
        ant = os.environ.get("CS_FABRICA_DIR")
        os.environ["CS_FABRICA_DIR"] = fab
        try:
            p = zonas.swarm_path("/alvo", "probes", "bank.json5")
            self.assertTrue(p.startswith(fab + os.sep) and p.endswith("/regeneracao/sondas/bank.json5"), p)
            self.assertEqual(zonas.swarm_path("/alvo", "facts", "x.json5"), "/alvo/.swarm/projeto/fatos/x.json5")
        finally:
            if ant is None:
                os.environ.pop("CS_FABRICA_DIR", None)
            else:
                os.environ["CS_FABRICA_DIR"] = ant
            shutil.rmtree(fab, ignore_errors=True)
        self.assertEqual(sorted(n for n, _ in zonas.redirecionados("facts")), ["graph.json5", "inventory.json5"])

    def test_resolvedores_de_fatos_em_duas_zonas(self):
        t = tempfile.mkdtemp(prefix="cs-zonas-")
        try:
            self.assertTrue(paths.facts_dir(t).endswith("/.swarm/projeto/fatos"))
            self.assertTrue(paths.fact_file(t, "inventory").endswith("/.swarm/projeto/conhecimento/inventario.json5"))
            self.assertTrue(paths.fact_file(t, "graph").endswith("/.swarm/projeto/conhecimento/grafo.json5"))
            self.assertTrue(paths.fact_file(t, "glossary").endswith("/.swarm/projeto/fatos/glossary.json5"))
            self.assertTrue(paths.state_dir(t).endswith("/.swarm/trabalho/estado"))
            for p in (paths.fact_file(t, "inventory"), paths.fact_file(t, "glossary")):
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "w").close()
            self.assertEqual([n for n, _ in paths.fact_layer_files(t)], ["glossary.json5", "inventory.json5"])  # inventário vem de projeto/conhecimento/
        finally:
            shutil.rmtree(t, ignore_errors=True)


class CaminhosGravadosPeloMapa(unittest.TestCase):
    """Ciclo 2 (F3): caminhos de zona que vão para dado gravado saem do mapa e são EXATAMENTE os de antes."""

    def test_interview_log_rel_igual_ao_valor_atual(self):
        from interview import core
        self.assertEqual(core.LOG_REL, "fabrica:regeneracao/entrevista.jsonl")   # iter35: a entrevista mora na pasta da fábrica
        self.assertEqual(core.LOG_REL, "fabrica:" + zonas.destino_fabrica(zonas.pasta("interview.jsonl")))

    def test_probes_answer_file_igual_ao_valor_atual(self):
        from probes import exam
        self.assertEqual(exam.answer_file_rel("dev"), ".swarm/regeneracao/sondas/exams/dev.answers.json5")

    def test_sem_caminho_de_zona_escrito_a_mao(self):
        raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        for rel in ("interview/core.py", "probes/exam.py"):
            with open(os.path.join(raiz, rel), encoding="utf-8") as fh:
                codigo = [ln for ln in fh.read().splitlines()
                          if ln.lstrip().startswith(("LOG_REL =", '"answer_file":')) and '.swarm/' in ln]
            self.assertEqual(codigo, [], rel)


if __name__ == "__main__":
    unittest.main()
