"""iter29: teste que não executa não é vermelho; runner .NET pela stack do alvo (no motor, sem depender do config.json5);
o DoR do FIX roda o proving-test. Usa um `dotnet` FALSO no PATH (nunca o real)."""
import os
import shutil
import tempfile
import unittest

import fixture  # noqa: F401  (ajusta o sys.path do motor)
import engine  # noqa: E402
import hcore  # noqa: E402
import tree  # noqa: E402
from test_iter23_arvore import AG, cs, new_id

NET_ID = "Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo"
FAKE = """#!/bin/sh
D=$(cd "$(dirname "$0")" && pwd -P)
for a in "$@"; do printf '%s\\037' "$a" >> "$D/args.log"; done
printf '\\n' >> "$D/args.log"
case "$(cat "$D/modo")" in
  verde) echo "Passed!  - Failed: 0, Passed: 1, Total: 1"; exit 0 ;;
  nenhum) echo "No test matches the given testcase filter"; exit 0 ;;
  *) echo "Failed!  - Failed: 1, Passed: 0, Total: 1"; exit 1 ;;
esac
"""


def mk(files):
    d = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter29-"))
    for rel, txt in files.items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(txt)
    return d


class Base(unittest.TestCase):
    def setUp(self):
        self.dirs = []
        self.old_path = os.environ["PATH"]

    def tearDown(self):
        os.environ["PATH"] = self.old_path
        for d in self.dirs:
            shutil.rmtree(d, ignore_errors=True)

    def alvo(self, files):
        d = mk(files)
        self.dirs.append(d)
        return d

    def fake(self, modo):
        d = self.alvo({"modo": modo})
        p = os.path.join(d, "dotnet")
        with open(p, "w") as f:
            f.write(FAKE)
        os.chmod(p, 0o755)
        os.environ["PATH"] = d + os.pathsep + self.old_path
        return d

    def calls(self, d):
        p = os.path.join(d, "args.log")
        if not os.path.isfile(p):
            return []
        with open(p) as f:
            return [l.split("\x1f")[:-1] for l in f.read().splitlines()]


NET = {"Billing.sln": "x\n", "src/B/B.csproj": "<Project/>\n", ".claude/hooks/h.py": "x=1\n"}


class Stack(Base):
    def test_deteccao(self):
        self.assertEqual(engine.detect_stack(self.alvo({"a/x.py": ""})), "python")
        self.assertEqual(engine.detect_stack(self.alvo({"README.md": ""})), "python")
        self.assertEqual(engine.detect_stack(self.alvo(NET)), "net")  # .py do .claude/ não é marcador
        self.assertEqual(engine.detect_stack(self.alvo(dict(NET, **{"pyproject.toml": ""}))), "ambiguous")
        # ciclo 3 (R3): `.py` SOLTO não é marcador Python — repo .NET com um script em tools/ segue .NET
        self.assertEqual(engine.detect_stack(self.alvo(dict(NET, **{"tools/x.py": ""}))), "net")

    def test_resolucao(self):
        cfg = hcore.load_config(self.alvo(NET))
        self.assertEqual(engine.resolve_test(cfg, NET_ID), "dotnet test --filter 'FullyQualifiedName~%s'" % NET_ID)
        self.assertEqual(engine.resolve_test(cfg, "cmd:echo oi"), "echo oi")
        self.assertIn("python3 -m pytest", engine.resolve_test(cfg, "t/x.py::n"))
        py = hcore.load_config(self.alvo({"a.py": ""}))
        self.assertEqual(engine.resolve_test(py, "tests.test_a"), "python3 -m unittest tests.test_a")
        amb = hcore.load_config(self.alvo(dict(NET, **{"tests/test_a.py": ""})))
        cmd, why = engine.resolve_test_why(amb, "tests.test_a")
        self.assertIsNone(cmd)
        self.assertIn("cmd:", why)
        cmd, why = engine.resolve_test_why(py, "TotalNuncaNegativo")
        self.assertIsNone(cmd)
        self.assertIn("::", why)
        self.assertIn("dotnet", why)

    def test_classificacao(self):
        f = engine.not_executed_problem
        self.assertIn("127", f("x", {"exit_code": 127, "tail": ""}))
        self.assertIn("126", f("x", {"exit_code": 126, "tail": ""}))
        self.assertIn("nenhum caso", f("x", {"exit_code": 0, "tail": "No test matches the given testcase filter"}))
        self.assertIn("nenhum caso", f("x", {"exit_code": 5, "tail": "no tests ran in 0.01s"}))
        self.assertIsNone(f("x", {"exit_code": 1, "tail": "Failed!  - Failed: 1, Total: 1"}))
        self.assertIsNone(f("x", {"exit_code": 0, "tail": "Passed! Total: 1"}))


class RunTest(Base):
    def test_run_test_net_roda_dotnet_com_filtro(self):
        root = self.alvo(NET)
        d = self.fake("vermelho")
        r = tree.run_test(root, hcore.load_config(root), NET_ID)
        self.assertEqual(r["exit_code"], 1)
        self.assertEqual(self.calls(d), [["test", "--filter", "FullyQualifiedName~" + NET_ID]])

    def test_config_antigo_nao_importa(self):
        root = self.alvo(NET)
        cfg = hcore.load_config(root)
        cfg["test_runners"] = list(hcore.DEFAULT_CONFIG["test_runners"])  # 3 runners Python gravados (0.16.0)
        d = self.fake("verde")
        tree.run_test(root, cfg, NET_ID)
        self.assertEqual(len(self.calls(d)), 1)

    def test_id_sem_runner_nunca_roda_cru(self):
        root = self.alvo({"a.py": ""})
        r = tree.run_test(root, hcore.load_config(root), "touch pwned")
        self.assertIsNone(r["exit_code"])
        self.assertTrue(r["unresolved"])
        self.assertFalse(os.path.exists(os.path.join(root, "pwned")))

    def test_dotnet_ausente_vira_127(self):
        root = self.alvo(NET)
        os.environ["PATH"] = "/usr/bin:/bin"
        if shutil.which("dotnet"):
            self.skipTest("dotnet real no PATH")
        r = tree.run_test(root, hcore.load_config(root), NET_ID)
        self.assertEqual(r["exit_code"], 127)
        self.assertIn("127", engine.not_executed_problem(r["resolved_cmd"], r))


class DorArvore(Base):
    def setUp(self):
        Base.setUp(self)
        self.root = fixture.make_repo(with_state=False)
        cs(self.root, "init")
        os.environ["PATH"] = self.old_path

    def tearDown(self):
        fixture.rm(self.root)
        Base.tearDown(self)

    def start(self, ft):
        sp = new_id(self.root, "sprint", "--goal", "meta da Ana")
        cs(self.root, "start", sp)
        a = ["task", "--type", "BUG", "--agent", AG, "--title", "bug da Ana", "--allowed-path", "src/billing/b.py",
             "--verify-cmd", "python3 -m unittest tests.test_billing", "--sprint", sp, "--repro", "1. Ana abre",
             "--failing-test", ft]
        code, out, err = cs(self.root, "new", *a)
        if code:
            return code, out + err
        iid = out.split("criado ")[1].split()[0]
        code, out, err = cs(self.root, "start", iid)
        return code, out + err

    def test_bug_id_sem_runner_recusa_com_formatos(self):
        code, out = self.start("TotalNuncaNegativo")
        self.assertEqual(code, 1, out)
        for w in ("TotalNuncaNegativo", "::", "cmd:", "dotnet"):
            self.assertIn(w, out)

    def test_bug_127_recusa(self):
        code, out = self.start("cmd:programa-inexistente-da-ana --rode")
        self.assertEqual(code, 1, out)
        self.assertIn("127", out)

    def test_bug_vermelho_de_verdade_aceito(self):
        self.fake("vermelho")
        code, out = self.start("cmd:dotnet test --filter FullyQualifiedName~X")
        self.assertEqual(code, 0, out)



# ================================================================ ciclo 2 (achados F1, F2/F3, F4 do revisor)
NET_MULTI_RED = """Starting test execution, please wait...
A total of 1 test files matched the specified pattern.
No test matches the given testcase filter `FullyQualifiedName~Contoso.Billing.Tests.DiscountTests.X` in /r/Other.Tests/bin/Debug/net8.0/Other.Tests.dll
  Failed Contoso.Billing.Tests.DiscountTests.X [12 ms]
  Error Message:
   Assert.True() Failure (bug da Ana)
Failed!  - Failed:     1, Passed:     0, Skipped:     0, Total:     1, Duration: 12 ms - Billing.Tests.dll (net8.0)
"""
NET_MULTI_NONE = """No test matches the given testcase filter `FullyQualifiedName~X` in /r/Other.Tests.dll
No test matches the given testcase filter `FullyQualifiedName~X` in /r/Billing.Tests.dll
"""
PY_RED_SUBTOTAL = """F
======================================================================
FAIL: test_total (tests.test_total.T)
----------------------------------------------------------------------
AssertionError: -1 != 0 : pedido da Ana — Subtotal: 0, Total: 0.5
----------------------------------------------------------------------
Ran 1 test in 0.001s

FAILED (failures=1)
"""


class Classificacao2(Base):
    def test_f1a_dotnet_multi_projeto_vermelho_executou(self):
        self.assertIsNone(engine.not_executed_problem("dotnet test", {"exit_code": 1, "tail": NET_MULTI_RED}))

    def test_f1a_dotnet_multi_projeto_nenhum_assembly_executou(self):
        self.assertIn("nenhum caso", engine.not_executed_problem("dotnet test", {"exit_code": 0, "tail": NET_MULTI_NONE}))

    def test_f1b_python_vermelho_com_subtotal_0_executou(self):
        self.assertIsNone(engine.not_executed_problem("python3 -m unittest t", {"exit_code": 1, "tail": PY_RED_SUBTOTAL}))
        self.assertIsNone(engine.not_executed_problem("x", {"exit_code": 1, "tail": "AssertionError: Total: 0\n"}))

    def test_f1_total_0_so_no_resumo_do_dotnet(self):
        f = engine.not_executed_problem
        self.assertIn("nenhum caso", f("x", {"exit_code": 0, "tail": "Passed!  - Failed: 0, Passed: 0, Skipped: 0, "
                                                                     "Total: 0, Duration: 1 ms - B.dll (net8.0)\n"}))
        self.assertIn("nenhum caso", f("x", {"exit_code": 0, "tail": "Ran 0 tests in 0.000s\n\nOK\n"}))
        self.assertIsNone(f("x", {"exit_code": 1, "tail": "1 failed in 0.02s\n"}))


AMB = dict(NET, **{"pyproject.toml": "[project]\nname='ana'\n"})


class Ambiguo(Base):
    def test_f2_wrapper_devolve_o_unittest_de_hoje(self):
        cfg = hcore.load_config(self.alvo(AMB))
        self.assertEqual(engine.resolve_test(cfg, "tests.test_a"), "python3 -m unittest tests.test_a")
        cmd, why = engine.resolve_test_why(cfg, "tests.test_a")
        self.assertIsNone(cmd)
        self.assertIn("cmd:", why)
        self.assertIsNone(engine.resolve_test(cfg, "TotalNuncaNegativo"))  # formato não reconhecido: como hoje

    def test_f2_run_test_fora_do_dor_roda_o_unittest(self):
        root = self.alvo(AMB)
        r = tree.run_test(root, hcore.load_config(root), "tests.nao_existe_da_ana", ambiguous_ok=True)
        self.assertEqual(r["resolved_cmd"], "python3 -m unittest tests.nao_existe_da_ana")
        r = tree.run_test(root, hcore.load_config(root), "tests.nao_existe_da_ana")
        self.assertTrue(r["unresolved"])


class DorUSAmbigua(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        p = os.path.join(self.root, "src", "B", "B.csproj")
        os.makedirs(os.path.dirname(p))
        with open(p, "w") as f:
            f.write("<Project/>\n")
        cs(self.root, "init")

    def tearDown(self):
        fixture.rm(self.root)

    def test_f2_arvore_us_com_ac_pontilhado_recusa_pedindo_cmd(self):
        sp = new_id(self.root, "sprint", "--goal", "meta da Ana")
        cs(self.root, "start", sp)
        a = ["task", "--type", "US", "--agent", AG, "--title", "desconto da Ana", "--allowed-path", "src/billing/d.py",
             "--verify-cmd", "python3 -m unittest tests.test_billing", "--sprint", sp, "--como", "cliente", "--quero",
             "cupom", "--para", "pagar menos", "--criterio", "AC-1|Dado pedido Quando aplico Então desconta|"
             "tests.test_billing"]
        code, out, err = cs(self.root, "new", *a)
        if code == 0:
            iid = out.split("criado ")[1].split()[0]
            code, out2, err2 = cs(self.root, "start", iid)
            out, err = out + out2, err + err2
        self.assertEqual(code, 1, out + err)
        self.assertIn("cmd:", out + err)
        self.assertIn("AC-1", out + err)

    def test_f2_arvore_us_com_cmd_aceita(self):
        sp = new_id(self.root, "sprint", "--goal", "meta da Ana")
        cs(self.root, "start", sp)
        a = ["task", "--type", "US", "--agent", AG, "--title", "desconto da Ana", "--allowed-path", "src/billing/d.py",
             "--verify-cmd", "python3 -m unittest tests.test_billing", "--sprint", sp, "--como", "cliente", "--quero",
             "cupom", "--para", "pagar menos", "--criterio", "AC-1|Dado pedido Quando aplico Então desconta|"
             "cmd:python3 -m unittest tests.test_billing"]
        iid = new_id(self.root, *a)
        code, out, err = cs(self.root, "start", iid)
        self.assertEqual(code, 0, out + err)


class DorStoryPlanoAmbigua(unittest.TestCase):
    def setUp(self):
        from test_faixas_aceite import cs as fcs
        self.fcs = fcs
        self.root = fixture.make_repo(with_state=True)
        p = os.path.join(self.root, "src", "B", "B.csproj")
        os.makedirs(os.path.dirname(p))
        with open(p, "w") as f:
            f.write("<Project/>\n")

    def tearDown(self):
        fixture.rm(self.root)

    def ok(self, *args):
        code, out, err = self.fcs(self.root, *args)
        self.assertEqual(code, 0, "%s → %d %s%s" % (args, code, out, err))

    def test_f2_plano_story_ready_com_ac_pontilhado_recusa_pedindo_cmd(self):
        self.ok("add", "epic", "--title", "Billing", "--objective", "cobrar certo", "--metric", "receita")
        self.ok("epic", "activate", "--id", "EPIC-1")
        self.ok("add", "feature", "--epic", "EPIC-1", "--title", "Desconto", "--spec", "spec/feat.md",
                "--accept-cmd", "python3 -m unittest accept.test_accept", "--accept-file", "accept/test_accept.py")
        self.ok("feature", "ready", "--id", "FEAT-1")
        self.ok("add", "story", "--type", "us", "--feature", "FEAT-1", "--title", "Como Ana quero desconto",
                "--as-a", "cliente", "--i-want", "desconto", "--so-that", "pagar menos",
                "--criterion", "AC-1|Dado pedido Quando aplico Então desconta|tests.test_billing")
        code, out, err = self.fcs(self.root, "story", "ready", "--id", "US-1")
        self.assertEqual(code, 1, out + err)
        self.assertIn("cmd:", out + err)


class Memo(Base):
    def test_f4_segunda_chamada_nao_varre_de_novo(self):
        from unittest import mock
        root = self.alvo(NET)
        with mock.patch.object(engine.os, "walk", wraps=os.walk) as w:
            self.assertEqual(engine.detect_stack(root), "net")
            n = w.call_count
            self.assertEqual(engine.detect_stack(root), "net")
            self.assertEqual(engine.detect_stack(root + os.sep + "."), "net")
            self.assertEqual(w.call_count, n)

    def test_f4_packages_e_testresults_fora(self):
        root = self.alvo({"a.py": "", "packages/X/X.csproj": "", "TestResults/r/Y.csproj": ""})
        self.assertEqual(engine.detect_stack(root), "python")


# ================================================================ ciclo 3 (achados R1, R2, R3 do revisor)
import shlex  # noqa: E402
import sys  # noqa: E402

DLL_BLOCK = """Microsoft (R) Test Execution Command Line Tool Version 17.8.0 (x64)
Copyright (c) Microsoft Corporation.  All rights reserved.

Test run for /r/tests/Other{n}.Tests/bin/Debug/net8.0/Contoso.Other{n}.Tests.dll (.NETCoreApp,Version=v8.0)
Starting test execution, please wait...
A total of 1 test files matched the specified pattern.
No test matches the given testcase filter `FullyQualifiedName~Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` in /r/tests/Other{n}.Tests/bin/Debug/net8.0/Contoso.Other{n}.Tests.dll
"""
NET_RED_BLOCK = """Test run for /r/tests/Billing.Tests/bin/Debug/net8.0/Contoso.Billing.Tests.dll (.NETCoreApp,Version=v8.0)
Starting test execution, please wait...
A total of 1 test files matched the specified pattern.
  Failed Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo [12 ms]
  Error Message:
   Assert.True() Failure (bug da Ana)
Failed!  - Failed:     1, Passed:     0, Skipped:     0, Total:     1, Duration: 12 ms - Contoso.Billing.Tests.dll (net8.0)
"""
PYTEST_DESELECTED = """============================= test session starts ==============================
platform darwin -- Python 3.12.0, pytest-8.0.0, pluggy-1.4.0
rootdir: /r
collected 3 items / 3 deselected / 0 selected

============================ 3 deselected in 0.01s =============================
"""


def py_print(text, code):
    """comando de shell que imprime `text` e sai com `code` (o `run_cmd` real, sem dotnet/pytest instalados)."""
    prog = "import sys; sys.stdout.write(%r); sys.stdout.flush(); sys.exit(%d)" % (text, code)
    return "%s -c %s" % (shlex.quote(sys.executable), shlex.quote(prog))


class SaidaInteira(Base):
    """R1: a classificação "executou?" olha a saída INTEIRA (no `run_cmd`), não só o `tail` de 1500 bytes."""

    def test_r1_vermelho_seguido_de_3_assemblies_sem_o_teste_executou(self):
        for n_after in (3, 4, 6):
            out = DLL_BLOCK.format(n=0) + NET_RED_BLOCK + "".join(DLL_BLOCK.format(n=i) for i in range(1, n_after + 1))
            cmd = py_print(out, 1)
            r = engine.run_cmd(self.alvo({}), cmd, 60)
            self.assertEqual(r["exit_code"], 1)
            self.assertLessEqual(len(r["tail"]), 1500)  # formato da evidência: tail de 1500 bytes
            self.assertNotIn("Failed!", r["tail"], "pré-condição: o vermelho saiu do tail")
            self.assertIsNone(engine.not_executed_problem(cmd, r), "%d assemblies depois do vermelho" % n_after)

    def test_r1_saida_longa_so_de_no_test_matches_e_nenhum_caso(self):
        out = "".join(DLL_BLOCK.format(n=i) for i in range(8))
        cmd = py_print(out, 0)
        r = engine.run_cmd(self.alvo({}), cmd, 60)
        self.assertGreater(len(out), 1500)
        self.assertIn("nenhum caso", engine.not_executed_problem(cmd, r))

    def test_r1_no_test_matches_fora_do_tail_tambem_e_nenhum_caso(self):
        out = DLL_BLOCK.format(n=0) + "Build succeeded.\n" + "  restaurando pacotes da Ana...\n" * 80
        cmd = py_print(out, 0)
        r = engine.run_cmd(self.alvo({}), cmd, 60)
        self.assertNotIn("No test matches", r["tail"])
        self.assertIn("nenhum caso", engine.not_executed_problem(cmd, r))

    def test_r1_resultado_antigo_sem_flags_usa_o_tail(self):
        f = engine.not_executed_problem
        self.assertIn("nenhum caso", f("x", {"exit_code": 0, "tail": "No test matches the given testcase filter"}))
        self.assertIsNone(f("x", {"exit_code": 1, "tail": "Failed!  - Failed: 1, Total: 1"}))


class PytestSemCaso(Base):
    """R2: pytest sem caso selecionado (exit 5, `0 selected`, só `deselected`) é "nenhum caso"."""

    def test_r2_k_que_nao_casa_exit_5_e_nenhum_caso(self):
        cmd = "python3 -m pytest tests -k nao_existe_da_ana"
        self.assertIn("nenhum caso", engine.not_executed_problem(cmd, {"exit_code": 5, "tail": PYTEST_DESELECTED}))
        r = engine.run_cmd(self.alvo({}), py_print(PYTEST_DESELECTED, 5), 60)
        self.assertIn("nenhum caso", engine.not_executed_problem(cmd, r))

    def test_r2_exit_5_do_pytest_sem_resumo_e_nenhum_caso(self):
        self.assertIn("nenhum caso", engine.not_executed_problem("pytest tests -k x", {"exit_code": 5, "tail": ""}))

    def test_r2_controles_executou(self):
        f = engine.not_executed_problem
        self.assertIsNone(f("pytest -k a", {"exit_code": 0, "tail": "==== 2 passed, 1 deselected in 0.02s ====\n"}))
        self.assertIsNone(f("pytest -k a", {"exit_code": 1, "tail": "==== 1 failed, 2 deselected in 0.02s ====\n"}))
        self.assertIsNone(f("cmd-da-ana", {"exit_code": 5, "tail": "falhou\n"}))  # exit 5 fora do pytest: vermelho


FIXTURE_PY = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, os.pardir, os.pardir, "evals",
                          "fixtures", "py-billing", "repo")


class StackMarcadores(Base):
    """R3: fixture/terceiros/exemplo não contam; `.py` solto não é marcador Python; as duas stacks de verdade seguem
    ambíguas."""

    def test_r3_fixture_py_billing_e_python(self):
        self.assertTrue(os.path.isdir(FIXTURE_PY), FIXTURE_PY)
        d = self.alvo({})
        dst = os.path.join(d, "repo")
        shutil.copytree(FIXTURE_PY, dst)
        self.assertTrue(os.path.isfile(os.path.join(dst, "tests", "fixtures", "legacy-dotnet",
                                                    "Billing.Legacy.csproj")))
        self.assertEqual(engine.detect_stack(dst), "python")
        cmd, why = engine.resolve_test_why(hcore.load_config(dst), "tests.test_x")
        self.assertEqual(cmd, "python3 -m unittest tests.test_x", why)

    def test_r3_net_com_script_py_solto_e_net(self):
        root = self.alvo(dict(NET, **{"tools/gerar.py": "print('Ana')\n", "scripts/deploy.py": ""}))
        self.assertEqual(engine.detect_stack(root), "net")
        self.assertEqual(engine.resolve_test(hcore.load_config(root), NET_ID),
                         "dotnet test --filter 'FullyQualifiedName~%s'" % NET_ID)

    def test_r3_pastas_ignoradas_case_insensitive(self):
        for pasta in ("fixtures", "Fixture", "testdata", "test-data", "Samples", "sample", "examples", "Example",
                      "vendor", "third_party", "ThirdParty"):
            root = self.alvo({"pyproject.toml": "", pasta + "/legado/L.csproj": "<Project/>\n"})
            self.assertEqual(engine.detect_stack(root), "python", pasta)
            root = self.alvo(dict(NET, **{pasta + "/py/pkg/__init__.py": "", pasta + "/requirements.txt": ""}))
            self.assertEqual(engine.detect_stack(root), "net", pasta)

    def test_r3_duas_stacks_de_verdade_seguem_ambiguas(self):
        for py in ({"pyproject.toml": ""}, {"setup.py": ""}, {"setup.cfg": ""}, {"requirements.txt": ""},
                   {"requirements-dev.txt": ""}, {"Pipfile": ""}, {"src/pkg/__init__.py": ""},
                   {"tests/test_a.py": ""}, {"tests/a_test.py": ""}):
            self.assertEqual(engine.detect_stack(self.alvo(dict(NET, **py))), "ambiguous", py)
        self.assertEqual(engine.detect_stack(self.alvo({"src/B/B.csproj": "", "tests/__init__.py": ""})), "ambiguous")

    def test_r3_sem_marcador_segue_python(self):
        self.assertEqual(engine.detect_stack(self.alvo({"README.md": "", "tools/x.py": ""})), "python")


if __name__ == "__main__":
    unittest.main()
