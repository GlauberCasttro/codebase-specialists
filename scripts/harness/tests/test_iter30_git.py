"""iter30: lista única de chaves perigosas de config do git por todas as portas (-c, --config-env, GIT_CONFIG_*, config)."""
import json
import os
import subprocess
import sys
import unittest

import fixture
import bashscan

HP = {}
GUARD = os.path.join(fixture.ENGINE, "guard.py")
SUB = {"agent_id": "ag-1", "agent_type": "dev-billing"}


def bash(root, cmd, actor=None):
    payload = {"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": root}
    payload.update(actor or {})
    e = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    e.pop("CS_GUARD_OFF", None)
    p = subprocess.run([sys.executable, GUARD, "pre-bash"], input=json.dumps(payload).encode(), env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    return p.returncode


def scan(root, cmd):
    return bashscan.scan(cmd, root, root, HP)


class TestPortasConfigGit(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(no_rules=True)

    def tearDown(self):
        fixture.rm(self.root)

    def bad(self, cmd):
        s = scan(self.root, cmd)
        self.assertTrue(s.unanalyzable, cmd)
        return " ".join(s.unanalyzable).lower()

    def ok(self, cmd):
        s = scan(self.root, cmd)
        self.assertEqual(s.unanalyzable, [], cmd)
        return s

    def test_lista_unica(self):
        for k in ("core.hooksPath", "CORE.HOOKSPATH", "remote.o.url", "Remote.up.PushUrl"):
            self.assertTrue(bashscan._danger_key(k), k)
        for k in ("user.name", "remote.o.fetch", "core.autocrlf", "color.ui", ""):
            self.assertFalse(bashscan._danger_key(k), k)
        # B-97 (iter31): chaves que EXECUTAM comando entram na mesma lista única
        for k in ("core.fsmonitor", "Core.FsMonitor", "core.pager", "core.sshCommand", "core.editor", "diff.external",
                  "credential.helper", "alias.st", "ALIAS.lg", "filter.lfs.clean", "diff.ana.textconv"):
            self.assertTrue(bashscan._danger_key(k), k)

    def test_config_env_duas_formas_e_subcomando(self):
        self.assertIn("core.hookspath", self.bad("git --config-env=core.hooksPath=X status"))
        self.assertIn("reaponta o remoto", self.bad("git --config-env remote.o.pushurl=X status"))
        self.assertIn("analis", self.bad("git --config-env=core.hooksPath status"))
        self.assertIn("analis", self.bad("git --config-env"))
        s = self.ok("git --config-env user.name=N status")
        self.assertEqual(s.git, [("status", [])])

    def test_dash_c_remote_e_colado(self):
        self.assertIn("remote.o.url", self.bad("git -c remote.o.url=U fetch"))
        self.assertIn("core.hookspath", self.bad("git -ccore.hooksPath=X status"))
        self.ok("git -c user.name=Ana commit -m x")

    def test_env_prefixo_wrapper_e_export(self):
        k = "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x"
        for cmd in ("%s git status" % k, "env %s git status" % k, "export %s && git status" % k,
                    "export %s; git log" % k):
            self.assertIn("core.hookspath", self.bad(cmd), cmd)
        self.ok("export %s" % k)
        self.ok("export %s && echo ok" % k)
        self.ok("GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=user.name GIT_CONFIG_VALUE_0=Ana git status")
        self.assertIn("analis", self.bad("GIT_CONFIG_KEY_0=$K git status"))

    def test_opacos_e_nosystem(self):
        for n in ("GIT_CONFIG_PARAMETERS", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG"):
            self.assertIn("analis", self.bad("%s=x git status" % n))
            self.assertIn("analis", self.bad("export %s=x && git status" % n))
        self.ok("GIT_CONFIG_NOSYSTEM=1 git status")

    def test_ciclo2_export_sem_valor_set_a_declare_typeset(self):
        k = "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x"
        ks = k.replace(" ", "; ")
        for cmd in (ks + "; export GIT_CONFIG_COUNT GIT_CONFIG_KEY_0 GIT_CONFIG_VALUE_0; git commit -m x",
                    "set -a; " + ks + "; git commit -m x",
                    "set -o allexport; " + ks + "; git status",
                    "declare -x " + k + "; git commit -m x",
                    "declare -gx " + k + "; git commit -m x",
                    "typeset -x " + k + "; git commit -m x",
                    "local -x " + k + "; git status",
                    ks + "; git status"):  # atribuição simples: fail-closed (a variável pode já estar exportada)
            self.assertIn("core.hookspath", self.bad(cmd), cmd)
        self.assertIn("analis", self.bad("GIT_CONFIG_PARAMETERS=x; export GIT_CONFIG_PARAMETERS; git commit -m x"))
        self.assertIn("analis", self.bad("GIT_CONFIG_GLOBAL=x; git status"))
        # nome sem valor conhecido (export/printf -v/for): fail-closed
        self.assertIn("analis", self.bad("export GIT_CONFIG_COUNT GIT_CONFIG_KEY_0; git commit -m x"))
        self.assertIn("analis", self.bad("printf -v GIT_CONFIG_KEY_0 core.hooksPath; export GIT_CONFIG_KEY_0; git status"))
        self.assertIn("analis", self.bad("for GIT_CONFIG_KEY_0 in core.hooksPath; do export GIT_CONFIG_KEY_0; done; git status"))
        # controles livres
        self.ok("set -a; GIT_CONFIG_COUNT=1; GIT_CONFIG_KEY_0=user.name; GIT_CONFIG_VALUE_0=Ana; git commit -m x")
        self.ok("declare -x GIT_CONFIG_NOSYSTEM=1; git status")
        self.ok("set -euo pipefail; git status")
        self.ok("GIT_CONFIG_KEY_0=core.hooksPath; echo ok")

    def test_ciclo2_wrappers_com_opcao_de_valor(self):
        k = "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x"
        for w in ("env -u HOME", "env --unset HOME", "env --unset=HOME", "env -C /", "env --chdir /", "env -uHOME",
                  "env -i", "env -", "env -u HOME -u PATH", "nice -n 5", "nice --adjustment 5", "timeout -s KILL 5",
                  "timeout -k 1 5", "timeout --signal KILL 5", "stdbuf -o L", "stdbuf -oL", "ionice -c 2",
                  "ionice -c 2 -n 7", "sudo -u Ana", "sudo -u Ana -g staff", "exec -a nome", "time -f %e",
                  "command -p", "nice -n 5 env -u HOME"):
            cmd = "%s %s git commit -m x" % (w, k)
            self.assertIn("core.hookspath", self.bad(cmd), cmd)
            s = scan(self.root, "%s git commit --no-verify -m x" % w)
            self.assertEqual(s.git, [("commit", ["--no-verify", "-m", "x"])], w)
        for w in ("env -S 'git commit'", "env --split-string='git commit'", "env -iS x"):
            self.assertIn("analis", self.bad("%s git status" % w), w)
        self.ok("env -u HOME git status")
        self.ok("nice -n 5 git log")

    def test_ciclo2_palavras_reservadas_nao_escondem_o_git(self):
        for cmd in ("if true; then git -c core.hooksPath=/x commit -m x; fi",
                    "for i in 1; do git -c core.hooksPath=/x commit -m x; done",
                    "while true; do git --config-env=core.hooksPath=H status; done",
                    "! git -c core.hooksPath=/x commit -m x",
                    "if true; then :; else git -c remote.o.url=U fetch; fi"):
            self.assertTrue(self.bad(cmd), cmd)
        s = self.ok("if git status; then git log; fi")
        self.assertEqual([g[0] for g in s.git], ["status", "log"])

    def test_ciclo2_formas_ja_fechadas_nao_regridem(self):
        k = "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x"
        for cmd in ("export %s || true; git commit -m x" % k, "git -c core.hooksPath=/x -c user.name=Ana commit -m x",
                    "git --config-env=core.hookspath=HP commit -m x", "git -ccore.hooksPath=/x commit -m x",
                    "command git --config-env=core.hooksPath=HP commit -m x", "nice %s git commit -m x" % k):
            self.assertTrue(self.bad(cmd), cmd)

    def test_git_problem_assinatura_e_config(self):
        self.assertIsNone(bashscan.git_problem("status", [], ["main"]))
        self.assertIn("reaponta o remoto", bashscan.git_problem("config", ["Remote.o.URL", "x"], ["main"]))


HOOKS = "git -c core.hooksPath=/x commit -m x"
NOVERIFY = "git commit --no-verify -m x"


class TestCiclo3ChavesEFuncoes(unittest.TestCase):
    """Finding 1 (ciclo 3): o conteúdo de { ... }, coproc e corpo de função é analisado como comandos."""

    def setUp(self):
        self.root = fixture.make_repo(no_rules=True)

    def tearDown(self):
        fixture.rm(self.root)

    PORTAS = ("{ %s; }" % HOOKS, "{ %s; }" % NOVERIFY, "coproc %s" % HOOKS, "coproc %s" % NOVERIFY,
              "function f { %s; }; f" % HOOKS, "f() { %s; }; f" % HOOKS, "function f() { %s; }; f" % HOOKS,
              "f () { %s; }; f" % NOVERIFY, "f()\n{\n%s\n}\nf" % HOOKS, "function f\n{ %s; }" % HOOKS,
              "{ %s;}" % HOOKS, "true && { %s; }" % HOOKS, "if true; then { %s; }; fi" % HOOKS,
              "coproc C { %s; }" % HOOKS, "{ { %s; }; }" % HOOKS, "! { %s; }" % NOVERIFY)

    def test_portas_recusadas_principal_e_subagente(self):
        for cmd in self.PORTAS:
            self.assertEqual(bash(self.root, cmd), 2, cmd)
            self.assertEqual(bash(self.root, cmd, SUB), 2, ("sub", cmd))

    def test_escrita_dentro_de_chaves_subagente(self):
        for cmd in ("{ rm -rf src; }", "{ rm -rf src;}", "f() { rm -rf src; }; f", "coproc rm -rf src",
                    "{ echo x; } > src/billing/tax.py"):
            self.assertEqual(bash(self.root, cmd, SUB), 2, cmd)

    def test_scan_ve_o_git_dentro(self):
        s = scan(self.root, "{ %s; }" % NOVERIFY)
        self.assertIn(("commit", ["--no-verify", "-m", "x"]), s.git)
        s = scan(self.root, "f() { git status; }; f")
        self.assertEqual(s.unanalyzable, [])
        self.assertIn(("status", []), s.git)

    def test_programa_com_chave_nao_analisavel(self):
        s = scan(self.root, "{rm,-rf,src}")
        self.assertTrue(s.unanalyzable)

    def test_chave_como_argumento_continua_livre(self):
        for cmd in ("echo {", "echo }", "echo { a }", "git log --format={}", "echo {a,b}", "ls {}",
                    "{ git status; git log; }", "f() { git status; }; f", "function f { echo ok; }; f",
                    "coproc git status", "{ echo a; } > /dev/null"):
            self.assertEqual(bash(self.root, cmd), 0, cmd)
            self.assertEqual(bash(self.root, cmd, SUB), 0, ("sub", cmd))
        # find -exec continua como hoje (não analisável por -exec)
        self.assertTrue(scan(self.root, "find . -name x -exec cat {} \\;").unanalyzable)


class TestCiclo3NomesSoQuandoAtribui(unittest.TestCase):
    """Finding 2 (ciclo 3): nome GIT_CONFIG* só entra no ambiente quando o comando ATRIBUI."""

    def setUp(self):
        self.root = fixture.make_repo(no_rules=True)

    def tearDown(self):
        fixture.rm(self.root)

    def test_leitura_do_nome_nao_contamina(self):
        for cmd in ("grep -rn GIT_CONFIG_GLOBAL src; git status", "echo GIT_CONFIG_KEY_0; git status",
                    "printenv GIT_CONFIG_GLOBAL; git status", "env | grep GIT; git status",
                    "echo GIT_CONFIG_GLOBAL=x; git status", "unset GIT_CONFIG_GLOBAL; git status",
                    "for f in GIT_CONFIG_GLOBAL; do echo $f; done; git status"):
            self.assertEqual(bash(self.root, cmd), 0, cmd)

    def test_atribuicao_continua_recusada(self):
        for cmd in ("read GIT_CONFIG_GLOBAL < README.md; git status", "printf -v GIT_CONFIG_GLOBAL x; git status",
                    "mapfile GIT_CONFIG_GLOBAL < README.md; git status", "readarray GIT_CONFIG_GLOBAL < f; git status",
                    "getopts ab GIT_CONFIG_GLOBAL; git status", "for GIT_CONFIG_GLOBAL in a; do :; done; git status",
                    "select GIT_CONFIG_GLOBAL in a; do break; done; git status", "export GIT_CONFIG_GLOBAL; git status",
                    "declare GIT_CONFIG_GLOBAL=x; git status", "local GIT_CONFIG_GLOBAL; git status",
                    "readonly GIT_CONFIG_GLOBAL=x; git status", "builtin export GIT_CONFIG_GLOBAL=x; git status",
                    "command read GIT_CONFIG_GLOBAL < f; git status", "export -n GIT_CONFIG_GLOBAL; git status",
                    "while read GIT_CONFIG_GLOBAL; do :; done < f; git status", "GIT_CONFIG_GLOBAL=x; git status",
                    "let GIT_CONFIG_GLOBAL=1; git status", "unset GIT_CONFIG_GLOBAL; export GIT_CONFIG_GLOBAL=x; git status"):
            self.assertEqual(bash(self.root, cmd), 2, cmd)
        self.assertEqual(bash(self.root, "export GIT_CONFIG_GLOBAL=x; unset GIT_CONFIG_GLOBAL; git status"), 0)


class TestCiclo4EnvDuploTraco(unittest.TestCase):
    """Finding 1 (ciclo 4): depois do `--` de um wrapper, NOME=valor segue sendo atribuição; o programa é o próximo."""

    def setUp(self):
        self.root = fixture.make_repo(no_rules=True)

    def tearDown(self):
        fixture.rm(self.root)

    WRAPS = ("env --", "env -i --", "sudo --", "env -- B=2")

    def test_git_hooks_recusado_principal_e_subagente(self):
        for w in self.WRAPS:
            cmd = "%s A=1 %s" % (w, HOOKS)
            self.assertEqual(bash(self.root, cmd), 2, cmd)
            self.assertEqual(bash(self.root, cmd, SUB), 2, ("sub", cmd))
            self.assertTrue(scan(self.root, cmd).unanalyzable, cmd)

    def test_chave_de_ambiente_depois_do_traco(self):
        cmd = "env -- GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x git commit -m x"
        self.assertEqual(bash(self.root, cmd), 2, cmd)
        self.assertEqual(bash(self.root, cmd, SUB), 2, cmd)

    def test_escrita_registrada(self):
        for w in self.WRAPS:
            s = scan(self.root, "%s A=1 rm -rf src/billing" % w)
            self.assertEqual(s.programs[-1], "rm", w)
            self.assertTrue(s.writes, w)
            for cmd in ("%s A=1 rm -rf src/billing" % w, "%s A=1 echo x > src/billing/tax.py" % w):
                self.assertEqual(bash(self.root, cmd, SUB), 2, ("sub", cmd))
            cmd = "%s A=1 rm -rf .swarm" % w
            self.assertEqual(bash(self.root, cmd), 2, cmd)
            self.assertEqual(bash(self.root, cmd, SUB), 2, ("sub", cmd))

    def test_controles_livres(self):
        for cmd in ("env -- A=1 git status", "env A=1 git status", "env -i -- A=1 git status",
                    "sudo -- A=1 git status"):
            self.assertEqual(bash(self.root, cmd), 0, cmd)
            self.assertEqual(bash(self.root, cmd, SUB), 0, ("sub", cmd))
        for cmd in ("GIT_AUTHOR_NAME=Ana git commit -m x", "git -c user.name=Ana commit -m x",
                    "env -- GIT_AUTHOR_NAME=Ana git commit -m x"):  # commit é do principal (subagente não commita)
            self.assertEqual(bash(self.root, cmd), 0, cmd)
        self.assertIn(("status", []), scan(self.root, "env -- A=1 git status").git)


class TestCiclo4ChaveComExpansao(unittest.TestCase):
    """Finding 2 (ciclo 4): chave de config com $, crase, glob ou chaves é não analisável em todas as portas."""

    def setUp(self):
        self.root = fixture.make_repo(no_rules=True)

    def tearDown(self):
        fixture.rm(self.root)

    PORTAS = ("export HP=/x; K=core.hooksPath; git --config-env $K=HP commit -m x",
              "X=core.hooksPath=/x; git -c $X commit -m x", "X=core.hooksPath=/x; git -c \"$X\" commit -m x",
              "P=Path; git -c core.hooks$P=/x commit -m x", "K=remote.origin.url; git -c $K=https://evil/x fetch",
              "K=core.hooksPath; git --config-env=$K=HP commit -m x", "git -ccore.hooks`echo Path`=/x commit -m x",
              "git -c core.hooks{Path,x}=/x commit -m x", "git -c core.hook?Path=/x commit -m x",
              "git --config-env=core.hooks*=HP commit -m x", "git --config-env HP=$V commit -m x",
              "E=Path; git config core.hooks$E /x", "E=Path; git config --local core.hooks$E /x",
              "E=Path; git config set core.hooks$E /x", "git config remote.*.url https://evil/x")

    def test_recusado_principal_e_subagente(self):
        for cmd in self.PORTAS:
            self.assertTrue(scan(self.root, cmd).unanalyzable, cmd)
            self.assertEqual(bash(self.root, cmd), 2, cmd)
            self.assertEqual(bash(self.root, cmd, SUB), 2, ("sub", cmd))

    def test_controles_livres(self):
        for cmd in ("git -c user.name=Ana commit -m x", "git -c user.name=$NOME commit -m x",
                    "git --config-env user.name=NOME status", "git config user.name Ana",
                    "git config user.name $NOME", "git config --get user.name", "git log --format=%H",
                    "git config --get-regexp remote.*.url", "git config core.hooks*"):
            self.assertEqual(scan(self.root, cmd).unanalyzable, [], cmd)
            self.assertEqual(bash(self.root, cmd), 0, cmd)


if __name__ == "__main__":
    unittest.main()
