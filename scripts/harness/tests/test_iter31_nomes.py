"""iter31 task 02 — tabela única de nomes (nomes.json5) e consulta (nomes.py): CA-03/CA-04 (base das pontes do guard)."""
import json
import os
import sys
import unittest

sys.dont_write_bytecode = True
ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine")
sys.path.insert(0, ENGINE)

import j5  # noqa: E402
import nomes  # noqa: E402

BINS = {"cs-state": "cs-estado", "cs-mem": "cs-memoria", "cs-session": "cs-sessao", "cs-route": "cs-rota",
        "cs-auto": "cs-autonomo", "cs-precommit": "cs-pre-commit"}
# subcomandos pt do mapa §3 (mesmos conjuntos do oráculo da feature)
PT_SUBS = {
    "cs-estado": {"inicializar", "criar", "iniciar", "planejar", "mover", "pausar", "fechar", "reabrir", "promover",
                  "buscar", "mostrar", "arvore", "conferir", "migrar", "quadro", "proximo", "porque", "status",
                  "validar", "versao", "perguntar", "consultar", "despachar", "preparar", "entregar", "devolver",
                  "verificar", "revisar", "aceitar", "rejeitar", "repetir", "escalar", "bloquear", "redirecionar",
                  "abster", "delegar", "emendar", "instruir", "descartar", "reverificar", "dispensar-verificacao",
                  "reconhecer-legado", "sessao", "autonomia", "adicionar", "epico", "feature", "historia", "sprint"},
    "cs-memoria": {"adicionar", "registrar-licao", "retirar", "injetar", "arquivar", "conferir", "buscar",
                   "revalidar", "consolidar", "estatisticas", "caderno"},
    "cs-sessao": {"salvar", "carregar"},
    "cs-rota": {"recomendar", "sobrepor", "resultado", "anular", "estatisticas"},
    "cs-autonomo": {"propor", "status", "planejar", "avancar", "relatorio", "refletir", "orfao", "revisao-final",
                    "escalar", "pausar", "retomar", "gastar", "aprovar", "emendar", "resolver", "parar", "abortar",
                    "senha", "conferir"},
}
SKILLS_NOVAS = {
    "salvar-sessao", "carregar-sessao", "registrar-licao", "planejar-sprint", "iniciar-feature-autonoma",
    "quadro-de-trabalho", "criar-epico", "criar-sprint", "criar-feature", "criar-historia", "criar-tarefa",
    "fechar-epico", "fechar-feature", "fechar-sprint", "fechar-historia", "fechar-tarefa", "mover-item-do-quadro",
    "reabrir-item", "pausar-feature", "status-feature-autonoma", "planejar-feature-autonoma",
    "avancar-feature-autonoma", "relatorio-feature-autonoma"}
ATALHOS_NOVOS = {
    "proximo-passo", "quadro-de-trabalho", "criar-epico", "criar-sprint", "criar-feature", "criar-historia",
    "criar-tarefa", "planejar-item-na-sprint", "iniciar-sprint", "revisar-sprint", "fechar-sprint",
    "gerar-instrucao-da-tarefa", "despachar-tarefa", "verificar-tarefa", "revisar-tarefa", "aceitar-tarefa",
    "rejeitar-tarefa", "abster-se-da-tarefa", "salvar-sessao", "carregar-sessao", "buscar-na-memoria",
    "iniciar-autonomia", "status-autonomia", "rodar-autoteste", "validar-estado",
    "conferir-integridade-do-motor", "ajuda"}
BIN_OF = {v: k for k, v in BINS.items()}
# cópia literal de EN_FLAGS do oráculo congelado da feature (campanhas/iter31/oraculo/test_iter31.py); D-73: todas têm par pt
EN_FLAGS = ("--title", "--objective", "--goal", "--summary", "--as-a", "--i-want", "--so-that", "--failing-test",
            "--proving-test", "--criterion", "--accept-cmd", "--verify-cmd", "--allowed-path", "--reviewer",
            "--request", "--wrong", "--right")
# D-73: termo técnico fica em inglês (a tabela não traduz nenhum)
TERMOS_TECNICOS = ("commit", "hook", "hooks", "push", "merge", "branch", "sprint", "backlog", "gate", "harness", "scan",
                   "token", "pipeline", "checkpoint", "diff", "patch")


def _ler():
    with open(os.path.join(ENGINE, "nomes.json5"), encoding="utf-8") as f:
        return f.read()


def _raw_pairs():
    """Pares (caminho, chave) do arquivo cru, para achar chave duplicada (o dict engoliria)."""
    txt = _ler()
    dups = []

    def hook(pairs):
        ks = [k for k, _ in pairs]
        dups.extend(k for k in ks if ks.count(k) > 1)
        return dict(pairs)
    json.loads(j5._strip(txt), object_pairs_hook=hook)
    return dups


class TestTabela(unittest.TestCase):
    def test_sem_chave_duplicada_e_valores_unicos_por_escopo(self):
        self.assertEqual(_raw_pairs(), [])
        t = nomes.tabela()
        escopos = [t["binarios"], t["skills"], t["atalhos"], t["arquivos"], t["templates"], t["flags"],
                   t["agentes"]]
        escopos += list(t["subcomandos"].values())
        for porbin in (t["aninhados"], t["valores"]):
            for porsub in porbin.values():
                escopos += list(porsub.values())
        for esc in escopos:
            self.assertEqual(len(set(esc.values())), len(esc.values()), "valor pt repetido: %r" % esc)

    def test_binarios_do_mapa(self):
        self.assertEqual(nomes.tabela()["binarios"], BINS)

    def test_subcomandos_do_mapa_completos(self):
        for pt_bin, esperado in PT_SUBS.items():
            self.assertEqual(set(nomes.subcomandos_pt(pt_bin)), esperado, pt_bin)
            self.assertEqual(len(nomes.subcomandos_en(pt_bin)), len(esperado), pt_bin)

    def test_skills_e_removidas(self):
        t = nomes.tabela()
        self.assertEqual(set(t["skills"].values()), SKILLS_NOVAS)
        self.assertEqual(len(t["skills"]), 23)
        self.assertEqual(set(t["skills_removidas"]),
                         {"auto-approve", "auto-amend", "auto-resolve", "auto-stop", "auto-abort"})
        for antiga in t["skills_removidas"]:
            self.assertNotIn(antiga, t["skills"])
            self.assertTrue(nomes.skill_removida(antiga))

    def test_atalhos_27(self):
        t = nomes.tabela()
        self.assertEqual(set(t["atalhos"].values()), ATALHOS_NOVOS)
        self.assertEqual(len(t["atalhos"]), 27)

    def test_arquivos_emitidos_e_agente(self):
        self.assertEqual(nomes.arquivo_pt(".claude/orchestrator.md"), ".claude/orquestrador.md")
        self.assertEqual(nomes.arquivo_pt(".cursor/rules/cs-orchestrator.mdc"), ".cursor/rules/cs-orquestrador.mdc")
        self.assertEqual(nomes.arquivo_pt(".claude/hooks/cs-guard.sh"), ".claude/hooks/cs-guarda.sh")
        self.assertEqual(nomes.agente_pt("reviewer"), "revisor")
        self.assertEqual(nomes.template_pt("session-save.md"), "salvar-sessao.md")
        self.assertEqual(nomes.template_pt("state/auto-tick.md"), "state/avancar-feature-autonoma.md")

    def test_sem_caminho_absoluto_de_usuario(self):
        txt = _ler()
        for ruim in ("/Users/", "/home/", "C:\\", "@"):
            self.assertNotIn(ruim, txt)


class TestConsulta(unittest.TestCase):
    def test_binario_por_basename_nos_dois_nomes(self):
        for en, pt in BINS.items():
            for forma in (en, pt, "/x/.swarm/motor/comandos/" + pt, "./" + en, ".swarm/bin/" + en):
                self.assertEqual(nomes.binario_en(forma), en, forma)
            self.assertEqual(nomes.binario_pt("/y/" + en), pt)

    def test_binario_desconhecido_e_entradas_estranhas(self):
        for ruim in ("cs-outro", "", None, 7, "cs-estado-x", "/x/cs-estad", "ls"):
            self.assertIsNone(nomes.binario_en(ruim), repr(ruim))
            self.assertIsNone(nomes.binario_pt(ruim), repr(ruim))

    def test_subcomando_ida_e_volta(self):
        for pt_bin, subs in PT_SUBS.items():
            for en_sub in nomes.subcomandos_en(pt_bin):
                pt_sub = nomes.subcomando_pt(pt_bin, en_sub)
                self.assertIn(pt_sub, subs)
                self.assertEqual(nomes.subcomando_en(pt_bin, pt_sub), en_sub)
                self.assertEqual(nomes.subcomando_en(pt_bin, en_sub), en_sub)
                # o binário pode vir em qualquer dos dois nomes
                self.assertEqual(nomes.subcomando_en(BIN_OF[pt_bin], pt_sub), en_sub)

    def test_subcomando_e_por_binario(self):
        self.assertEqual(nomes.subcomando_en("cs-estado", "conferir"), "check")
        self.assertEqual(nomes.subcomando_en("cs-memoria", "conferir"), "check")
        self.assertEqual(nomes.subcomando_en("cs-autonomo", "conferir"), "conferir")
        self.assertEqual(nomes.subcomando_en("cs-estado", "init"), "init")
        self.assertEqual(nomes.subcomando_pt("cs-estado", "init"), "inicializar")
        self.assertEqual(nomes.subcomando_en("cs-estado", "iniciar"), "start")
        self.assertEqual(nomes.subcomando_en("cs-memoria", "registrar-licao"), "correct")
        self.assertEqual(nomes.subcomando_en("cs-sessao", "salvar"), "save")

    def test_subcomando_desconhecido_ou_binario_desconhecido(self):
        self.assertIsNone(nomes.subcomando_en("cs-estado", "nao-existe"))
        self.assertIsNone(nomes.subcomando_en("cs-estado", "salvar"))      # é de outro binário
        self.assertIsNone(nomes.subcomando_en("cs-outro", "criar"))
        self.assertIsNone(nomes.subcomando_en("cs-estado", None))
        self.assertIsNone(nomes.subcomando_pt("cs-pre-commit", "criar"))

    def test_aninhados_e_valores(self):
        self.assertEqual(nomes.aninhado_pt("cs-auto", "plan", "add-node"), "adicionar-no")
        self.assertEqual(nomes.aninhado_en("cs-autonomo", "planejar", "editar-no"), "edit-node")
        self.assertEqual(nomes.aninhado_en("cs-autonomo", "planejar", "reiniciar"), "reset")
        self.assertEqual(nomes.aninhado_en("cs-autonomo", "planejar", "submeter"), "submit")
        self.assertIsNone(nomes.aninhado_en("cs-autonomo", "pausar", "reset"))
        self.assertEqual(nomes.valor_en("cs-estado", "criar", "historia"), "story")
        self.assertEqual(nomes.valor_en("cs-estado", "criar", "epico"), "epic")
        self.assertEqual(nomes.valor_pt("cs-state", "new", "task"), "tarefa")
        self.assertIsNone(nomes.valor_en("cs-estado", "criar", "banana"))

    def test_atos_humanos_nos_dois_nomes(self):
        for b, sub in (("cs-auto", "approve"), ("cs-autonomo", "aprovar"), ("cs-auto", "amend"),
                       ("cs-autonomo", "emendar"), ("cs-auto", "resolve"), ("cs-autonomo", "resolver"),
                       ("cs-auto", "stop"), ("cs-autonomo", "parar"), ("cs-auto", "abort"),
                       ("cs-autonomo", "abortar"), ("cs-state", "waive-verify"),
                       ("cs-estado", "dispensar-verificacao"), ("cs-state", "legacy-ack"),
                       ("cs-estado", "reconhecer-legado"), ("/a/b/cs-autonomo", "aprovar"),
                       # senha e conferir também são atos humanos no motor atual (auto.py HUMAN_CMDS)
                       ("cs-auto", "senha"), ("cs-autonomo", "senha"), ("cs-auto", "conferir"),
                       ("cs-autonomo", "conferir")):
            self.assertTrue(nomes.ato_humano(b, sub), (b, sub))

    def test_ato_humano_controle_o_que_nao_e_ato(self):
        for b, sub in (("cs-estado", "fechar"), ("cs-estado", "emendar"), ("cs-autonomo", "status"),
                       ("cs-autonomo", "propor"), ("cs-memoria", "adicionar"), ("cs-outro", "aprovar"),
                       ("cs-autonomo", "nada"), ("cs-autonomo", None), ("", "")):
            self.assertFalse(nomes.ato_humano(b, sub), (b, sub))

    def test_flags_ida_e_volta_com_igual(self):
        self.assertEqual(nomes.flag_en("--objetivo"), "--objective")
        self.assertEqual(nomes.flag_en("--objetivo=x=y"), "--objective=x=y")
        self.assertEqual(nomes.flag_en("--objective"), "--objective")
        self.assertEqual(nomes.flag_pt("--reviewer=ana"), "--revisor=ana")
        self.assertEqual(nomes.flag_en("--revisor"), "--reviewer")
        for ruim in ("--nada", "-x", "objetivo", "", None, "--obj"):
            self.assertIsNone(nomes.flag_en(ruim), repr(ruim))
            self.assertIsNone(nomes.flag_pt(ruim), repr(ruim))
        for en, pt in nomes.tabela()["flags"].items():
            self.assertEqual(nomes.flag_pt(en), pt)
            self.assertEqual(nomes.flag_en(pt), en)
        self.assertEqual(set(nomes.flags_booleanas_pt()), {"--avulsa", "--devolver"})

    def test_flags_nao_colidem_com_subcomandos_nem_entre_si(self):
        t = nomes.tabela()
        fl = t["flags"]
        self.assertEqual(set(fl) & set(fl.values()), set())
        for f in list(fl) + list(fl.values()):
            self.assertTrue(f.startswith("--") and len(f) > 2, f)
        # nenhum subcomando (1º nível, aninhado ou valor, nos dois nomes) pode ser lido como flag
        subs = set()
        for porbin in t["subcomandos"].values():
            subs |= set(porbin) | set(porbin.values())
        for porbin in (t["aninhados"], t["valores"]):
            for porsub in porbin.values():
                for d in porsub.values():
                    subs |= set(d) | set(d.values())
        self.assertTrue(subs)
        for s in subs:
            self.assertFalse(s.startswith("-"), s)
            self.assertIsNone(nomes.flag_en(s), s)
            self.assertIsNone(nomes.flag_pt(s), s)
        self.assertEqual(subs & (set(fl) | set(fl.values())), set())

    def test_todo_en_flags_do_oraculo_tem_par_pt_d73(self):
        esperado = {"--title": "--titulo", "--summary": "--resumo", "--verify-cmd": "--verificacao",
                    "--allowed-path": "--caminho-permitido", "--request": "--pedido", "--wrong": "--errado",
                    "--right": "--certo"}
        for en, pt in esperado.items():
            self.assertEqual(nomes.flag_pt(en), pt)
            self.assertEqual(nomes.flag_en(pt), en)
        for en in EN_FLAGS:
            pt = nomes.flag_pt(en)
            self.assertIsNotNone(pt, en)
            self.assertNotEqual(pt, en, en)
            self.assertEqual(nomes.flag_en(pt), en)
            self.assertEqual(nomes.flag_en(en), en)   # inglês segue aceito por baixo

    def test_termo_tecnico_nao_e_traduzido_d73(self):
        import re
        t = nomes.tabela()
        pares = []
        for sec in ("binarios", "skills", "atalhos", "arquivos", "templates", "flags", "agentes", "pastas"):
            pares += list(t[sec].items())
        for porbin in t["subcomandos"].values():
            pares += list(porbin.items())
        for porbin in (t["aninhados"], t["valores"]):
            for porsub in porbin.values():
                for d in porsub.values():
                    pares += list(d.items())
        for en, pt in pares:
            toks_en = set(re.split(r"[-_./]+", en.lower()))
            toks_pt = set(re.split(r"[-_./]+", pt.lower()))
            for termo in TERMOS_TECNICOS:
                if termo in toks_en:
                    self.assertIn(termo, toks_pt, "%r -> %r traduz o termo técnico %r" % (en, pt, termo))

    def test_skill_ida_e_volta_e_por_agente(self):
        for en, pt in nomes.tabela()["skills"].items():
            self.assertEqual(nomes.skill_pt(en), pt)
            self.assertEqual(nomes.skill_en(pt), en)
            self.assertEqual(nomes.skill_pt(pt), pt)
        self.assertEqual(nomes.skill_pt("dev-billing-playbooks"), "seguir-roteiros-do-dev-billing")
        self.assertEqual(nomes.skill_en("seguir-roteiros-do-dev-billing"), "dev-billing-playbooks")
        self.assertIsNone(nomes.skill_pt("auto-approve"))
        self.assertIsNone(nomes.skill_en("seguir-roteiros-do-"))
        self.assertIsNone(nomes.skill_pt("-playbooks"))
        self.assertIsNone(nomes.skill_pt(None))

    def test_skill_por_agente_so_aceita_nome_de_agente_valido(self):
        self.assertEqual(nomes.skill_en("dev-billing-playbooks"), "dev-billing-playbooks")
        self.assertEqual(nomes.skill_pt("seguir-roteiros-do-dev-2"), "seguir-roteiros-do-dev-2")
        for ruim in ("x/../y", "../x", "X", "dev x", "dev_x", "a/b", "dev.x", "-x", "x\\y", "dév"):
            self.assertIsNone(nomes.skill_en("seguir-roteiros-do-" + ruim), ruim)
            self.assertIsNone(nomes.skill_pt("seguir-roteiros-do-" + ruim), ruim)
            self.assertIsNone(nomes.skill_pt(ruim + "-playbooks"), ruim)
            self.assertIsNone(nomes.skill_en(ruim + "-playbooks"), ruim)

    def test_atalhos_ida_e_volta(self):
        for en, pt in nomes.tabela()["atalhos"].items():
            self.assertEqual(nomes.atalho_pt(en), pt)
            self.assertEqual(nomes.atalho_en(pt), en)
        self.assertIsNone(nomes.atalho_pt("naoexiste"))

    def test_pastas_prefixo_mais_longo_vence(self):
        self.assertEqual(nomes.pasta_pt("bin/cs-state"), "motor/comandos/cs-state")
        self.assertEqual(nomes.pasta_pt("harness/adapters/cursor.md"), "motor/harness/adaptadores/cursor.md")
        self.assertEqual(nomes.pasta_pt("harness/guard.py"), "motor/harness/guard.py")
        self.assertEqual(nomes.pasta_pt("state/memory/l.json"), "trabalho/memoria/l.json")
        self.assertEqual(nomes.pasta_pt("state/T-1.json"), "trabalho/estado/T-1.json")
        self.assertEqual(nomes.pasta_pt("facts/inventory.json5"), "projeto/conhecimento/inventario.json5")
        self.assertEqual(nomes.pasta_pt("facts/rules.json5"), "projeto/fatos/rules.json5")
        self.assertEqual(nomes.pasta_pt("state\\sessoes\\a.json"), "trabalho/sessao/a.json")
        self.assertEqual(nomes.pasta_pt("events.jsonl"), "trabalho/eventos.jsonl")
        self.assertEqual(nomes.pasta_pt("approvals.jsonl"), "projeto/aprovacoes/approvals.jsonl")
        self.assertEqual(nomes.pasta_pt("emit/manifest.json5"), "regeneracao/manifesto-emit.json5")
        self.assertEqual(nomes.pasta_pt("tmp/x"), "trabalho/temporario/x")
        # não casa nome parcial de segmento, nem o que não está no mapa, nem pasta fixa
        self.assertIsNone(nomes.pasta_pt("statement/x"))
        self.assertIsNone(nomes.pasta_pt("harness2/x"))
        self.assertIsNone(nomes.pasta_pt(".engine/x"))
        self.assertIsNone(nomes.pasta_pt("instance.json"))
        self.assertIsNone(nomes.pasta_pt(""))
        self.assertIsNone(nomes.pasta_pt(None))

    def test_pastas_destino_nao_usa_nome_de_gitignore(self):
        proibidos = {"bin", "obj", "build", "dist", "out", "target", "tmp", "cache", "logs", "env", "venv"}
        for novo in nomes.novos("pastas"):
            self.assertFalse(set(novo.lower().split("/")) & proibidos, novo)

    def test_antigos_e_novos(self):
        self.assertEqual(len(nomes.antigos("binarios")), 6)
        self.assertEqual(len(nomes.novos("atalhos")), 27)
        self.assertEqual(nomes.antigos("secao-inexistente"), [])


if __name__ == "__main__":
    unittest.main()
