"""iter27: flags en com alias pt depreciado (cs-state, cs-auto, cs-route), UM aviso agregado por chamada e o item
no dry-run do `new`. Pela CLI real (state.py) e pelo helper comum (hcore.rewrite_pt_flags)."""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import unittest

import fixture
import auto
import hcore
import router
import state
from test_iter23_arvore import AG, VERIFY, cs, cs_ok, new_id

PT_NAMES = ("como", "quero", "para", "criterio", "teste", "reproducao", "tipo", "motivo", "objetivo",
            "metrica", "meta", "epico", "aceite", "avulsa", "devolver")
PT_RX = re.compile(r"(?<![\w-])--(?:%s)(?![\w-])" % "|".join(PT_NAMES))

ENGINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine")


def rewrite(argv, table, bools=()):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        out = hcore.rewrite_pt_flags(argv, table, "cs-x", bools)
    return out, err.getvalue()


class Helper(unittest.TestCase):
    def test_uma_linha_com_todos_os_pares(self):
        out, err = rewrite(["--objetivo", "a", "--metrica=b", "--avulsa"],
                           {"--objetivo": "--objective", "--metrica": "--metric", "--avulsa": "--standalone"},
                           ("--avulsa",))
        self.assertEqual(out, ["--objective", "a", "--metric=b", "--standalone"])
        self.assertEqual(len(err.strip().splitlines()), 1)
        for pair in ("--objetivo -> --objective", "--metrica -> --metric", "--avulsa -> --standalone"):
            self.assertIn(pair, err)
        self.assertIn("depreciad", err)

    def test_en_vence_e_pt_e_ignorado(self):
        out, err = rewrite(["--objective", "novo", "--objetivo", "velho"], {"--objetivo": "--objective"})
        self.assertEqual(out, ["--objective", "novo"])
        self.assertIn("ignorad", err)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_prefixo_no_nao_casa_e_sem_pt_nao_avisa(self):
        out, err = rewrite(["--no-settings", "--nodes"], {"--no": "--node"})
        self.assertEqual(out, ["--no-settings", "--nodes"])
        self.assertEqual(err, "")


class Tabelas(unittest.TestCase):
    def test_nomes_pt_de_hoje_seguem_na_tabela(self):
        self.assertEqual(state.PT_NEW_FLAGS["--objetivo"], "--objective")
        self.assertEqual(state.PT_NEW_FLAGS["--devolver"], "--return")
        self.assertEqual(auto.PT_FLAGS["--no"], "--node")
        self.assertEqual(auto.PT_FLAGS["--condicao"], "--condition")
        self.assertEqual(router.PT_FLAGS, {"--procedencia": "--provenance", "--motivo": "--reason"})

    def test_help_sem_flag_pt(self):
        for script, args in (("state.py", ["new", "task", "--help"]), ("state.py", ["close", "--help"]),
                             ("auto.py", ["propose", "--help"]), ("auto.py", ["escalate", "--help"]),
                             ("router.py", ["outcome", "--help"]), ("router.py", ["anular", "--help"])):
            r = subprocess.run([sys.executable, os.path.join(ENGINE, script)] + args, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            for pt in ("--objetivo", "--criterio", "--avulsa", "--devolver", "--motivo", "--procedencia", "--condicao"):
                self.assertNotRegex(r.stdout, r"(?<![\w-])" + pt + r"(?![\w-])")


class StateCli(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")

    def tearDown(self):
        fixture.rm(self.root)

    def test_epic_en_e_pt_e_um_aviso(self):
        new_id(self.root, "epic", "--title", "A da Ana", "--objective", "nota", "--metric", "m")
        code, out, err = cs(self.root, "new", "epic", "--title", "B da Ana", "--objetivo", "nota", "--metrica", "m")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(len([x for x in err.splitlines() if "deprecad" in x.lower() or "depreciad" in x.lower()]), 1)
        self.assertIn("--objetivo -> --objective", err)
        self.assertIn("--metrica -> --metric", err)

    def test_dry_run_traz_o_item_e_nao_escreve(self):
        code, out, err = cs(self.root, "new", "epic", "--title", "C da Ana", "--objective", "nota", "--dry-run")
        self.assertEqual(code, 0, out + err)
        plan = json.loads(out)
        for k in ("ids", "criar", "mover", "eventos"):
            self.assertIn(k, plan)
        item = plan["itens"][0]
        self.assertEqual(item["id"], plan["ids"][0])
        self.assertEqual(item["kind"], "epic")
        self.assertNotIn("objetivo", item)
        self.assertNotIn("_generated_by", item)
        self.assertEqual(hcore.load_board(self.root)["tree"].get(item["id"]), None)


    def test_recusa_do_dor_da_us_cita_so_flag_en(self):
        spr = new_id(self.root, "sprint", "--goal", "meta da Ana")
        code, out, err = cs(self.root, "new", "task", "--type", "US", "--agent", AG, "--title", "Sem criterio da Ana",
                            "--allowed-path", "src/billing/q.py", "--verify-cmd", VERIFY, "--sprint", spr)
        txt = out + err
        self.assertNotEqual(code, 0, txt)
        for en in ("--criterion", "--as-a", "--i-want", "--so-that"):
            self.assertRegex(txt, re.escape(en) + r"(?![\w-])")
        self.assertEqual(PT_RX.findall(txt), [], txt)

    def test_recusa_de_dois_pais_cita_standalone_e_nao_avulsa(self):
        spr = new_id(self.root, "sprint", "--goal", "meta da Ana")
        code, out, err = cs(self.root, "new", "task", "--type", "CHORE", "--agent", AG, "--title", "c",
                            "--allowed-path", "src/billing/q.py", "--verify-cmd", VERIFY, "--reason", "m",
                            "--sprint", spr, "--standalone")
        txt = out + err
        self.assertNotEqual(code, 0, txt)
        self.assertIn("--standalone", txt.split("veio:")[1])
        self.assertEqual(PT_RX.findall(txt), [], txt)


if __name__ == "__main__":
    unittest.main()
