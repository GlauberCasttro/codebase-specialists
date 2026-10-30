"""iter28 CA-04: as 15 transições de nível do board plano, num alvo em árvore, recusam (RC 1) apontando o comando da
árvore, sem "inexistente" e sem gravar nada. O `feature drop` segue sendo o comando da árvore. Cada comando apontado
(entre crases) parseia com as flags obrigatórias e é o comando que a árvore aceita no estado equivalente."""
import contextlib
import io
import re
import shlex
import unittest

import fixture
import state
from test_iter23_arvore import cs, cs_ok, new_id, snapshot, us_args

LEGACY = [("epic", "activate"), ("epic", "done"), ("epic", "drop"),
          ("feature", "ready"), ("feature", "start"), ("feature", "done"),
          ("story", "ready"), ("story", "start"), ("story", "review"), ("story", "done"),
          ("story", "reject"), ("story", "requeue"),
          ("sprint", "start"), ("sprint", "review"), ("sprint", "close")]
CMD_RX = re.compile(r"`(cs-state [^`]+)`")
PLACEHOLDER = {"<EPC-nnn>": "EPC-001", "<SPR-nnn>": "SPR-001", "<FEA-nnn>": "FEA-001", "<FEA-nnn do backlog>": "FEA-002",
               "<id da story>": "US-001", "<id da task>": "US-001/01", "<agente gate>": "reviewer",
               "<PASS|FAIL|NEEDS_SPECIALIST>": "PASS", "<motivo>": "motivo da Ana", "<resumo>": "resumo da Ana",
               "<achados>": "achados da Ana", "<decisão>": "decisão da Ana"}


def pointed(lvl, tr):
    return CMD_RX.findall("\n".join(state.LEGACY_LEVEL_TO_TREE[(lvl, tr)]))


def argv_of(cmd):
    for k in sorted(PLACEHOLDER, key=len, reverse=True):
        cmd = cmd.replace(k, PLACEHOLDER[k])
    if "<" in cmd:
        raise AssertionError("placeholder sem valor de teste: %s" % cmd)
    return shlex.split(cmd)[1:]


class TabelaApontaComandosReais(unittest.TestCase):
    def test_cada_comando_apontado_parseia_com_as_flags_obrigatorias(self):
        for lvl, tr in LEGACY:
            cmds = pointed(lvl, tr)
            with self.subTest("%s %s" % (lvl, tr)):
                self.assertTrue(cmds, "nenhum comando entre crases")
                for cmd in cmds:
                    err = io.StringIO()
                    try:
                        with contextlib.redirect_stderr(err):
                            a = state.build_parser().parse_args(argv_of(cmd))
                    except SystemExit as e:
                        self.fail("%s → argparse RC %s: %s" % (cmd, e.code, err.getvalue().strip()[-200:]))
                    self.assertNotIn(a.cmd, ("epic", "feature", "story", "sprint"), cmd)  # nunca o próprio legado

    def test_close_apontado_sempre_leva_summary(self):
        for lvl, tr in LEGACY:
            for cmd in pointed(lvl, tr):
                if cmd.startswith("cs-state close"):
                    self.assertIn("--summary", cmd, "%s %s: %s" % (lvl, tr, cmd))

    def test_corrigidos_nao_apontam_comando_que_recusa_no_estado(self):
        txt = lambda lvl, tr: "\n".join(state.LEGACY_LEVEL_TO_TREE[(lvl, tr)])  # noqa: E731
        self.assertNotRegex(txt("epic", "drop"), r"cs-state drop <EPC")
        for lvl, tr in (("story", "review"), ("sprint", "review")):
            self.assertNotRegex(txt(lvl, tr), r"cs-state check\b")
            self.assertRegex(txt(lvl, tr), r"`cs-state review <id da task> --by ")
        for lvl, tr in (("story", "reject"), ("story", "requeue")):
            self.assertNotRegex(txt(lvl, tr), r"cs-state reopen\b")
        self.assertRegex(txt("story", "reject"), r"`cs-state reject <id da task> --reason ")
        self.assertRegex(txt("story", "requeue"), r"`cs-state (park|move) ")
        self.assertRegex(txt("story", "requeue"), r"`cs-state escalate <id da task> --reason ")  # antes do submit

    def test_placeholder_neutro_para_story_e_task(self):
        for lvl, tr in LEGACY:
            self.assertNotIn("<US-nnn>", "\n".join(state.LEGACY_LEVEL_TO_TREE[(lvl, tr)]))


class NivelLegadoEmArvore(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.ids = {
            "epic": new_id(self.root, "epic", "--title", "Epico da Ana", "--objective", "nota"),
            "sprint": new_id(self.root, "sprint", "--meta", "meta da Ana"),
            "story": new_id(self.root, *us_args("us a", "src/billing/total.py", "--backlog")),
        }
        self.ids["feature"] = self.ids["story"]  # o dispatch recusa antes de resolver o id

    def tearDown(self):
        fixture.rm(self.root)

    def test_tabela_cobre_as_15(self):
        self.assertEqual(sorted(state.LEGACY_LEVEL_TO_TREE), sorted(LEGACY))

    def test_15_recusam_apontando_a_arvore_sem_gravar(self):
        for lvl, tr in LEGACY:
            argv = [lvl, tr, "--id", self.ids[lvl], "--reason", "motivo da Ana"]
            snap = snapshot(self.root)
            code, out, err = cs(self.root, *argv)
            msg = out + err
            with self.subTest(" ".join(argv[:2])):
                self.assertEqual(code, 1, msg)
                self.assertNotRegex(msg, r"inexistente")
                self.assertRegex(msg, r"`cs-state (start|close|drop|check|park|move|review|reject)\b")
                self.assertEqual(snapshot(self.root), snap)

    def test_pares_start_close_exatos(self):
        for (lvl, tr), want in {("epic", "activate"): "start", ("feature", "start"): "start", ("story", "start"): "start",
                                ("sprint", "start"): "start", ("epic", "done"): "close", ("feature", "done"): "close",
                                ("story", "done"): "close", ("sprint", "close"): "close"}.items():
            code, out, err = cs(self.root, lvl, tr, "--id", self.ids[lvl])
            self.assertEqual(code, 1)
            self.assertIn("cs-state " + want, out + err)

    def test_epic_drop_aponta_o_caminho_que_a_arvore_executa(self):
        # sem descarte de épico na árvore: descartar a sprint nunca iniciada e encerrar o épico com o motivo.
        cs_ok(self.root, "start", self.ids["epic"])
        spr = new_id(self.root, "sprint", "--goal", "meta da Ana", "--epic", self.ids["epic"])
        code, out, err = cs(self.root, "epic", "drop", "--id", self.ids["epic"], "--reason", "motivo da Ana")
        self.assertEqual(code, 1, out + err)
        cmds = CMD_RX.findall(out + err)
        real = {"<SPR-nnn>": spr, "<EPC-nnn>": self.ids["epic"]}
        run = [c for c in cmds if c.startswith("cs-state drop <SPR") or c.startswith("cs-state close <EPC")]
        self.assertEqual(len(run), 2, cmds)
        for c in run:
            for k, v in real.items():
                c = c.replace(k, v)
            cs_ok(self.root, *argv_of(c))
        self.assertIn("/archive/", cs_ok(self.root, "show", self.ids["epic"]))


if __name__ == "__main__":
    unittest.main()
