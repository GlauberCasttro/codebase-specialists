"""iter32 task 06 (CA-08) — flag repetida com valores diferentes é recusada antes de o guard julgar o id.
O guard real em subprocesso, por ator, com o MOTIVO; e a tabela fechada do guard (flags que acumulam e booleanas)
conferida contra os parsers reais, nas duas direções. Os comandos aqui são TEXTO de payload: nunca executados."""
import argparse
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

import fixture
import cmds
import guard
import hcore
import nomes

import mem
import router
import session
import state
import validate

GUARD = os.path.join(fixture.ENGINE, "guard.py")
SUB = {"agent_id": "ag-iter32", "agent_type": "dev-billing"}
MAIN = {}
ATORES = (("principal", MAIN), ("subagente", SUB))
MOTIVO = "repetida com valores diferentes"
ENT = "cs-estado entregar "
MEMO = "cs-memoria adicionar --rule x "


def hook(root, command, actor):
    payload = dict({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": root}, **actor)
    e = dict(os.environ, CLAUDE_PROJECT_DIR=root, PYTHONDONTWRITEBYTECODE="1")
    e.pop("CS_GUARD_OFF", None)
    p = subprocess.run([sys.executable, GUARD, "pre-bash"], input=json.dumps(payload).encode(), env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    return p.returncode, (p.stdout + p.stderr).decode()


class TestGuardFlagRepetida(unittest.TestCase):
    """T-1 (dev-billing) despachada, T-2 (dev-users) planejada."""

    @classmethod
    def setUpClass(cls):
        r = cls.root = fixture.make_repo()
        fixture.process(r)
        cmds.add_task(r, "Ana", fixture.task_spec(paths=("src/billing/x.py",)), ready=True)
        cmds.session_cmd(r, "Ana", "execute")
        d = hcore.find(hcore.load_board(r), "deleg", "T-1.d1")
        cmds.dispatch(r, "Ana", "T-1.d1", model=d["route"]["model"], tool_use_id="tu-1",
                      procedencia="declarada-no-despacho")
        cmds.add_task(r, "Ana", fixture.task_spec(
            agent="dev-users", paths=("src/users/novo.py",), title="outra",
            briefing={"references": ["src/users/model.py:1"], "scope": {"in": ["idade"], "out": ["billing"]}}))

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def confere(self, command, actor, rc, motivo=None, sem=None):
        got, out = hook(self.root, command, actor)
        with self.subTest(command=command, ator=actor.get("agent_type", "principal")):
            self.assertEqual(got, rc, out)
            self.assertNotIn("erro interno", out)
            if motivo:
                self.assertIn(motivo, out)
            if sem:
                self.assertNotIn(sem, out)

    def test_recusa_nos_dois_atores(self):
        for c in (ENT + "--tarefa T-1 --task T-2", ENT + "--task T-1 --task T-2", ENT + "--task T-1 --tarefa T-2",
                  ENT + "--task=T-1 --task=T-2", ENT + "--tarefa=T-1 --task T-2", ENT + "--task T-2 --task T-1",
                  "cs-estado abster --tarefa T-1 --task T-2", "cs-state submit --task T-1 --task T-2",
                  "python3 .swarm/motor/harness/state.py submit --task T-1 --task T-2",
                  "cs-estado verificar --tarefa T-1 --task T-2", "cs-estado aceitar --task T-1 --task T-2",
                  "cs-estado despachar --task T-1 --task T-2",
                  "cs-estado revisar --task T-1 --por dev-billing --by dev-users --veredito pass",
                  MEMO + "--agent dev-billing --agent dev-users", MEMO + "--check a --check b",
                  "cs-estado --actor a --actor b status", "cs-estado --root . --root .. quadro",
                  "cs-estado criar tarefa --agent dev-billing --agent dev-users --titulo x",
                  "cs-estado adicionar feature --aceite a --aceite b --titulo x --titulo y",
                  "cs-sessao salvar --feito a --did b", "cs-estado entregar --task T-1 --novidade a --novidade b",
                  "cs-estado inexistente --task T-1 --task T-2"):
            for _, actor in ATORES:
                self.confere(c, actor, 2, MOTIVO)

    def test_motivo_diz_o_que_fazer(self):
        _, out = hook(self.root, ENT + "--tarefa T-1 --task T-2", SUB)
        for trecho in ("não analisável", "--tarefa", "uma só vez"):
            self.assertIn(trecho, out)

    def test_mesmo_valor_lista_e_booleana_como_antes(self):
        for c, main_rc, sub_rc in (
                (ENT + "--task T-1", 2, 0), (ENT + "--task T-1 --task T-1", 2, 0),
                (ENT + "--tarefa T-1 --task=T-1", 2, 0),
                (ENT + "--task T-1 --check a --check b --risco x --risco y", 2, 0),
                (ENT + "--task T-1 --arquivos-alterados a.py --arquivos-alterados b.py", 2, 0),
                ("cs-estado verificar --task T-1 --task T-1", 0, 2),
                ("cs-estado criar tarefa --agent dev-billing --titulo x --caminho-permitido src/billing/a.py "
                 "--caminho-permitido src/billing/b.py", 0, 2),
                ("cs-estado adicionar feature --titulo x --aceite a --aceite b", 0, 2),
                (MEMO + "--agent dev-billing --agent dev-billing", 0, 0), (MEMO + "--agent dev-billing --tag a --tag b", 0, 0),
                ("cs-memoria consolidar --tarefa T-1 --task T-2", 0, 2),
                ("cs-estado aceitar --dry-run T-1 --dry-run", 0, 2),
                ("cs-estado aceitar T-1 -- --task T-1 --task T-2", 0, 2),
                ("cs-estado status --task", 0, 0)):
            self.confere(c, MAIN, main_rc, sem=MOTIVO)
            self.confere(c, SUB, sub_rc, sem=MOTIVO)

    def test_separador_antes_do_subcomando_nao_desliga_a_conferencia(self):
        """O argparse do 3.13 descarta o `--` que vem antes do subcomando (e do 2º nível) e lê as flags depois dele."""
        for c in ("cs-estado -- entregar --task T-1 --task T-2", "cs-estado -- entregar --tarefa T-1 --task T-2",
                  "cs-estado --root . -- entregar --task T-1 --task T-2",
                  "cs-estado -- --root . entregar --task T-1 --task T-2",
                  "python3 .swarm/motor/harness/state.py -- submit --task T-1 --task T-2",
                  "cs-estado -- abster --task T-1 --task T-2", "cs-estado -- verificar --tarefa T-1 --task T-2",
                  "cs-estado -- aceitar --task T-1 --task T-2",
                  "cs-estado adicionar -- tarefa --agent dev-billing --agent dev-users",
                  "cs-memoria -- adicionar --rule x --agent dev-billing --agent dev-users"):
            for _, actor in ATORES:
                self.confere(c, actor, 2, MOTIVO)

    def test_separador_sem_repeticao_como_antes(self):
        for c, main_rc, sub_rc in (
                ("cs-estado -- entregar --task T-1", 2, 0), ("cs-estado -- entregar --task T-2", 2, 2),
                ("cs-estado -- entregar --task T-1 --check a --check b", 2, 0),
                ("cs-estado entregar -- --task T-1 --task T-2", 2, 0),  # nos 2 Pythons o argparse recusa: tudo posicional
                (ENT + "--task T-1 -- --task T-2", 2, 0),
                ("cs-estado adicionar -- tarefa --ac a --ac b --titulo x", 0, 2),
                ("cs-memoria -- adicionar --rule x --agent dev-billing", 0, 0)):
            self.confere(c, MAIN, main_rc, sem=MOTIVO)
            self.confere(c, SUB, sub_rc, sem=MOTIVO)

    def test_texto_livre_que_parece_flag_e_valor(self):
        for c, main_rc, sub_rc in (
                ('cs-memoria adicionar --agent dev-billing --rule "--limite=10 falha" --porque "--limite=20 passa"', 0, 0),
                ('cs-memoria adicionar --agent dev-billing --rule "--model=opus falha" --porque "--model=haiku passa"', 0, 0),
                (ENT + '--task T-1 --handoff-notes "--x=1 a" --risco "--x=2 b"', 2, 0),
                (ENT + '--task T-1 --check "--cov=80 passou" --check "--cov=90 falhou"', 2, 0)):
            self.confere(c, MAIN, main_rc, sem=MOTIVO)
            self.confere(c, SUB, sub_rc, sem=MOTIVO)

    def test_texto_com_espaco_nao_esconde_repeticao(self):
        for c in (ENT + '--task T-1 "--task=T-2 x"', ENT + '"--task=T-1 x" --task T-2', ENT + '--task T-1 --task "T-2 x"',
                  ENT + '--task T-1 --risco "--x=1 a" --task T-2', ENT + '--task "--x=1 a" --task "--x=2 b"',
                  ENT + '--task T-1 "--tarefa=T-2 x"',
                  'cs-memoria adicionar --agent dev-billing --rule "--limite=10 falha" --agent dev-users'):
            for _, actor in ATORES:
                self.confere(c, actor, 2, MOTIVO)

    def test_flag_pt_descartada_leva_o_token_seguinte(self):
        """Com os dois nomes na linha, o motor descarta o português E o token seguinte (`hcore.rewrite_pt_flags`)."""
        for c in (ENT + "--risco --task=T-1 --risk x T-2", ENT + "--risk x --risco --task=T-1 T-2",
                  ENT + "--task=T-1 --risco -- --risk x --task T-2", ENT + "--tarefa T-1 T-2 -- --tarefa --task=z",
                  ENT + '--no --task=T-1 T-2 --handoff-notes "--node=x y"'):
            self.confere(c, SUB, 2)
        for _, actor in ATORES:  # o descarte engole `status` e o motor roda o ato do HUMANO
            self.confere("cs-estado --motivo status dispensar-verificacao --reason status --task T-2", actor, 2, "HUMANO")
        self.confere(ENT + "--tarefa T-1 --task T-1 --risco a --risk b", SUB, 0)

    def test_ato_humano_e_guard_mantem_o_motivo(self):
        for _, actor in ATORES:
            self.confere("cs-estado reconhecer-legado --motivo a --reason b", actor, 2, "HUMANO", sem=MOTIVO)
            self.confere("cs-estado dispensar-verificacao --task T-1 --task T-2", actor, 2, "HUMANO", sem=MOTIVO)
            self.confere("python3 .swarm/motor/harness/guard.py pre-bash --x a --x b", actor, 2,
                         "não é chamado à mão", sem=MOTIVO)


# ---------------------------------------------------------------- tabela x parsers reais
class _Pronto(Exception):
    def __init__(self, ap):
        self.ap = ap


def _captura(main):
    def parse(self, *a, **k):
        raise _Pronto(self)
    with mock.patch.object(argparse.ArgumentParser, "parse_args", parse):
        try:
            main([])
        except _Pronto as e:
            return e.ap
    raise AssertionError("o parser não foi capturado")


def parsers():
    return {"state": state.build_parser(), "mem": _captura(mem.main), "session": _captura(session.main),
            "route": _captura(router.main), "validate": _captura(validate.main)}


def flags_por_comando(ps=None):
    """{(chave, `--flag` canônica): action} de cada parser e subparser; chave = `ferramenta [sub [2º nível]]`."""
    out = {}

    def anda(tool, ap, chave):
        for act in ap._actions:
            if isinstance(act, argparse._SubParsersAction):
                for nome, sp in act._name_parser_map.items():
                    if len(chave) == 1:
                        nome = nomes.subcomando_en("cs-" + tool, nome) or nome
                    else:
                        nome = nomes.valor_en("cs-" + tool, chave[1], nome) or nome
                    anda(tool, sp, chave + [nome])
            elif not isinstance(act, argparse._HelpAction):
                for o in act.option_strings:
                    if o.startswith("--"):
                        out[(" ".join(chave), nomes.flag_en(o) or o)] = act

    for tool, ap in (ps or parsers()).items():
        anda(tool, ap, [tool])
    return out


def _acumula(act):
    return type(act).__name__ in ("_AppendAction", "_AppendConstAction", "_ExtendAction", "_CountAction")


def _varios_sem_acumular(flags):
    """Flags que levam mais de um valor (`+`, `*`, resto ou N > 1) sem acumular: o guard só leria o 1º valor."""
    return sorted(k for k, a in flags.items() if a.nargs not in (None, 0, 1, "?") and not _acumula(a))


class TestTabelaIgualAosParsers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flags = flags_por_comando()

    def test_flags_que_acumulam(self):
        reais = {k for k, a in self.flags.items() if _acumula(a)}
        tabela = {(c, f) for c, fs in guard.LIST_FLAGS.items() for f in fs}
        self.assertEqual(sorted(reais - tabela), [], "parser acumula e a tabela do guard não conhece")
        self.assertEqual(sorted(tabela - reais), [], "tabela do guard libera flag que o parser não acumula")

    def test_flags_booleanas(self):
        reais = {k for k, a in self.flags.items() if a.nargs == 0 and not _acumula(a)}
        tabela = {k for k in self.flags if guard.is_bool_flag(*k)}
        self.assertEqual(sorted(reais ^ tabela), [])
        nomes_reais = {f for _, f in reais}
        self.assertEqual(sorted(set(guard.BOOL_FLAGS) - nomes_reais), [], "booleana que não existe")
        for chave, fs in guard.BOOL_ONLY_IN.items():
            for f in fs:
                self.assertIn((chave, f), reais)

    def test_flags_conhecidas(self):
        reais = {}
        for chave, f in self.flags:
            reais.setdefault(chave.split()[0], set()).add(f)
        self.assertEqual({t: sorted(fs) for t, fs in guard.KNOWN_FLAGS.items()},
                         {t: sorted(fs) for t, fs in reais.items()})

    def test_flag_de_varios_valores_so_se_acumula(self):
        self.assertEqual(_varios_sem_acumular(self.flags), [], "o guard só lê o 1º valor desta flag")

    def test_flag_nova_de_varios_valores_e_pega(self):
        for nargs in ("+", "*", 2, argparse.REMAINDER):
            ap = argparse.ArgumentParser()
            ap.add_subparsers(dest="cmd").add_parser("submit").add_argument("--nova", nargs=nargs)
            with self.subTest(nargs=nargs):
                self.assertEqual(_varios_sem_acumular(flags_por_comando({"state": ap})), [("state submit", "--nova")])

    def test_toda_ferramenta_julgada_tem_parser_conferido(self):
        root = fixture.make_repo()
        try:
            tools = {k.split("~")[0].replace("bin_", "") for k in guard.harness_paths(root)}
        finally:
            fixture.rm(root)
        self.assertEqual(tools - {"guard"}, set(parsers()))


if __name__ == "__main__":
    unittest.main()
