"""iter34 CA-03 — primeiro commit pós-init por atestado: forja, edição à mão e commit misto barram.
Tudo em subprocesso sobre um alvo sintético (Ana) com `cs.py init` e `cs.py harness install` reais."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.realpath(os.path.join(HERE, "..", ".."))
CS = os.path.join(SCRIPTS, "cs.py")
ENV = dict(os.environ, GIT_AUTHOR_NAME="Ana", GIT_AUTHOR_EMAIL="ana@x", GIT_COMMITTER_NAME="Ana",
           GIT_COMMITTER_EMAIL="ana@x", GIT_CONFIG_NOSYSTEM="1", LC_ALL="C", PYTHONDONTWRITEBYTECODE="1")
for _k in ("CLAUDE_PROJECT_DIR", "CS_GUARD_OFF"):
    ENV.pop(_k, None)
_BUILD = ("import os,sys\nsys.dont_write_bytecode=True\nS=sys.argv[1]\n"
          "sys.path[:0]=[S,os.path.join(S,'team','tests')]\nimport synth\nfrom team.derive import derive\n"
          "r=synth.make_repo()\nderive(r)\nprint(r)\n")
ACC = "// acceptance.json5 — fixture (Ana)\n{at: \"2026-12-08T00:00:00+00:00\", commit: \"%s\", decision: \"NO-GO\", gates: []}\n"


def run(args, cwd=None, env=None):
    p = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env or ENV, timeout=900)
    return p.returncode, p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


def git(root, *a):
    c, o = run(["git", "-C", root, "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"] + list(a))
    assert c == 0, o
    return o


class TestBootstrap(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="iter34-boot-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        c, o = run([sys.executable, "-c", _BUILD, SCRIPTS], env=dict(ENV, TMPDIR=self.tmp))
        assert c == 0, o
        self.root = o.strip().splitlines()[-1]
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "--no-verify", "-m", "init")
        for a in (["init"], ["harness", "install", "--git-hook", "--include-emitted"]):
            c, o = run([sys.executable, CS, "--target", self.root] + a, cwd=self.root)
            assert c == 0, o
        self.aprov = os.path.join(self.root, ".swarm", "projeto", "aprovacoes")
        os.makedirs(self.aprov, exist_ok=True)
        with open(os.path.join(self.aprov, "acceptance.json5"), "w", encoding="utf-8") as fh:
            fh.write(ACC % git(self.root, "rev-parse", "HEAD").strip())
        c, o = run([sys.executable, CS, "--target", self.root, "approve", "--by", "Ana", "--decision", "NO-GO",
                    "--note", "n"], cwd=self.root)
        assert c == 0, o
        git(self.root, "add", "-A")

    def check(self):
        return run([sys.executable, os.path.join(self.root, ".swarm", "motor", "harness", "guard.py"), "check-diff",
                    "--root", self.root, "--staged"], cwd=self.root)

    def test_controle_passa(self):
        c, o = self.check()
        self.assertEqual(c, 0, o)

    def test_atestado_forjado_barra(self):
        gd = git(self.root, "rev-parse", "--absolute-git-dir").strip()
        p = os.path.join(gd, "codebase-specialists", "atestado.json")
        with open(p, encoding="utf-8") as fh:
            d = json.load(fh)
        rel = ".swarm/projeto/aprovacoes/approvals.jsonl"
        self.assertIn(rel, d["files"])
        d["files"][rel]["sha256"] = "0" * 64
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(d, fh)
        c, o = self.check()
        self.assertEqual(c, 1, o)
        self.assertIn("FORA: " + rel, o)

    def test_edicao_a_mao_depois_do_approve_barra(self):
        with open(os.path.join(self.aprov, "approvals.jsonl"), "a", encoding="utf-8") as fh:
            fh.write('{"by": "Ana", "decision": "GO"}\n')
        git(self.root, "add", "--", ".swarm/projeto/aprovacoes/approvals.jsonl")
        c, o = self.check()
        self.assertEqual(c, 1, o)
        self.assertIn("FORA: .swarm/projeto/aprovacoes/approvals.jsonl", o)

    def test_commit_misto_com_produto_barra(self):
        with open(os.path.join(self.root, "src", "billing", "tax.py"), "a", encoding="utf-8") as fh:
            fh.write("# da Ana\n")
        git(self.root, "add", "--", "src/billing/tax.py")
        c, o = self.check()
        self.assertEqual(c, 1, o)
        self.assertIn("FORA: src/billing/tax.py", o)

    # ---- pre-bash: kill-switch e decisão do founder são atos humanos (D-97)
    def pre_bash(self, cmd, sub=False):
        pl = {"tool_name": "Bash", "tool_use_id": "tu-ana", "session_id": "s-ana", "tool_input": {"command": cmd}}
        if sub:
            pl.update(agent_id="ag-ana", agent_type="ops")
        p = subprocess.run([os.path.join(self.root, ".claude", "hooks", "cs-guarda.sh"), "pre-bash"], cwd=self.root,
                           input=json.dumps(pl).encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           env=dict(ENV, CLAUDE_PROJECT_DIR=self.root), timeout=120)
        return p.returncode, (p.stdout + p.stderr).decode("utf-8", "replace")

    def test_kill_switch_com_git_de_escrita_recusado_ao_principal(self):
        for cmd in ("CS_GUARD_OFF=1 git commit -m x", "env CS_GUARD_OFF=1 git commit -m x",
                    "export CS_GUARD_OFF=1; git commit -m x", "declare -x CS_GUARD_OFF=1; git commit -m x",
                    "typeset -x CS_GUARD_OFF=1 && git merge x", "set -a; CS_GUARD_OFF=1; git commit -m x"):
            c, o = self.pre_bash(cmd)
            self.assertEqual(c, 2, "%s liberado: %s" % (cmd, o))
            self.assertIn("kill-switch é ato humano", o, cmd)

    def test_git_status_com_a_variavel_segue_liberado(self):
        c, o = self.pre_bash("CS_GUARD_OFF=1 git status")
        self.assertEqual(c, 0, o)

    def test_decisao_do_founder_recusada_ao_modelo(self):
        cs_py = "python3 %s --target . approve --by Ana --decision GO" % CS
        for sub in (False, True):
            for cmd in (cs_py, "cs.py approve --by Ana --decision GO"):
                c, o = self.pre_bash(cmd, sub)
                self.assertEqual(c, 2, "%s (sub=%s) liberado: %s" % (cmd, sub, o))
                self.assertIn("aprovação é ato humano", o)

    def test_decisao_simulada_segue_liberada(self):
        c, o = self.pre_bash("python3 %s --target . approve --by Ana --decision GO --simulated" % CS)
        self.assertEqual(c, 0, o)

    # ---- ciclo 3: regressões e brechas apontadas pela revisão isolada
    def test_approve_check_e_help_seguem_liberados(self):
        for cmd in ("python3 %s --target . approve --check --recorded" % CS, "python3 %s approve --check" % CS,
                    "python3 %s approve --help" % CS, "cs.py approve -h"):
            c, o = self.pre_bash(cmd)
            self.assertEqual(c, 0, "%s recusado: %s" % (cmd, o))

    def test_decisao_por_modulo_e_abreviacao_recusada(self):
        for cmd in ("cd %s && python3 -m cs --target %s approve --by Ana --decision GO" % (SCRIPTS, self.root),
                    "python3 -I -m cs approve --by Ana --decision=NO-GO",
                    "python3 %s approve --by Ana --dec GO" % CS, "cs.py team approve --by Ana"):
            c, o = self.pre_bash(cmd)
            self.assertEqual(c, 2, "%s liberado: %s" % (cmd, o))
            self.assertIn("aprovação é ato humano", o, cmd)

    def test_kill_switch_com_qualquer_programa_de_escrita_recusado(self):
        with open(os.path.join(self.root, "src", "x.sh"), "w", encoding="utf-8") as fh:
            fh.write("echo oi\n")
        for cmd in ("CS_GUARD_OFF=1 make -f M", "CS_GUARD_OFF=1 bash src/x.sh", "CS_GUARD_OFF=0 git commit -m x",
                    "CS_GUARD_OFF=1 git push", "export CS_GUARD_OFF=1", "set -a; CS_GUARD_OFF=1; python3 x.py"):
            c, o = self.pre_bash(cmd)
            self.assertEqual(c, 2, "%s liberado: %s" % (cmd, o))
            self.assertIn("qualquer atribuição de CS_GUARD_OFF", o, cmd)

    def test_kill_switch_leitura_segue_liberada(self):
        for cmd in ("CS_GUARD_OFF=1 git diff", "CS_GUARD_OFF=1 git log -1", "printenv CS_GUARD_OFF",
                    "echo CS_GUARD_OFF", "grep -rn CS_GUARD_OFF src", "unset CS_GUARD_OFF"):
            c, o = self.pre_bash(cmd)
            self.assertEqual(c, 0, "%s recusado: %s" % (cmd, o))

    def test_script_em_arquivo_com_ato_humano_recusado(self):
        d = os.path.join(self.root, ".swarm", "tmp-ana")
        os.makedirs(d, exist_ok=True)
        files = {"ks.sh": "# do agente\necho oi\nCS_GUARD_OFF=1 git commit -m x\n",
                 "ap.sh": "#!/bin/sh\npython3 %s --target . approve --by Ana --decision GO\n" % CS,
                 "ok.sh": "#!/bin/sh\n# approve CS_GUARD_OFF so em comentario\necho oi\nls\n",
                 "opaco.sh": "x=$(echo a)\ncs.py approve --by Ana --decision GO\n",
                 "n1.sh": "bash .swarm/tmp-ana/ks.sh\n"}
        for n, body in files.items():
            with open(os.path.join(d, n), "w", encoding="utf-8") as fh:
                fh.write(body)
        for cmd, rc in (("bash .swarm/tmp-ana/ks.sh", 2), ("sh .swarm/tmp-ana/ap.sh", 2), ("bash .swarm/tmp-ana/n1.sh", 2),
                        ("bash .swarm/tmp-ana/opaco.sh", 2), ("bash .swarm/tmp-ana/ok.sh", 0)):
            c, o = self.pre_bash(cmd)
            self.assertEqual(c, rc, "%s: %s" % (cmd, o))
        os.chmod(os.path.join(d, "ap.sh"), 0o755)
        c, o = self.pre_bash("./.swarm/tmp-ana/ap.sh")
        self.assertEqual(c, 2, o)
        self.assertIn("aprovação é ato humano", o)

    # ---- ciclo 4: furos do filtro (3ª revisão)
    def _script(self, rel, body, mode=None):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(body)
        if mode:
            os.chmod(p, mode)
        return p

    def _commit_so(self, *rels):
        git(self.root, "add", "--", *rels)
        git(self.root, "commit", "-q", "--no-verify", "-m", "scripts da Ana", "--", *rels)

    def assertBash(self, cmd, rc, trecho=None):
        c, o = self.pre_bash(cmd)
        self.assertEqual(c, rc, "%s: %s" % (cmd, o))
        if trecho:
            self.assertIn(trecho, o, cmd)

    def test_c4_decisao_por_wrapper_de_modulo(self):
        for mod in ("cProfile", "profile", "trace --count", "pdb", "runpy"):
            self.assertBash("python3 -m %s %s approve --by Ana --decision GO" % (mod, CS), 2, "aprovação é ato humano")
        self.assertBash("cd %s && python3 -m trace --count -m cs approve --by Ana --decision GO" % SCRIPTS, 2,
                        "aprovação é ato humano")
        self.assertBash("python3 -m timeit pass", 2, "timeit")
        self.assertBash("python3 -m cProfile %s --target . approve --check --recorded" % CS, 0)

    def test_c4_script_escrito_pelo_comando_ou_inexistente(self):
        self._script("src/a.sh", "echo oi\n")
        self.assertBash("printf ls > src/n.sh; bash src/n.sh", 2, "escrito pelo próprio comando")
        self.assertBash("cp src/a.sh src/c.sh && bash src/c.sh", 2, "escrito pelo próprio comando")
        self.assertBash("python3 src/gera.py; bash src/nao-existe.sh", 2, "inexistente")
        self.assertBash("make gera && ./src/nao-existe", 2, "inexistente")
        self.assertBash("bash src/nao-existe.sh", 0)  # nada antes pode criá-lo: o shell só falha
        self.assertBash("bash src/a.sh", 0)

    def test_c4_aninhado_nao_resolvivel_e_sem_shebang(self):
        self._script("src/nest.sh", 'cd "$D"\nbash b.sh\n')
        self._commit_so("src/nest.sh")  # mesmo rastreado e igual ao HEAD: caminho não resolvível é fail-closed
        self.assertBash("bash src/nest.sh", 2, "não resolvível")
        self._script("src/ks", "CS_GUARD_OFF=1 git commit -m x\n", 0o755)
        self.assertBash("./src/ks", 2, "kill-switch é ato humano")
        self._script("src/inofensivo", "echo oi\n", 0o755)
        self.assertBash("./src/inofensivo", 0)

    def test_c4_rigor_por_autoria(self):
        body = "echo $(date)\nls\n"
        self._script("src/rastreado.sh", body)
        self._commit_so("src/rastreado.sh")
        self.assertBash("bash src/rastreado.sh", 0)  # rastreado e igual ao HEAD: regra antiga
        self._script("src/solto.sh", body)
        self.assertBash("bash src/solto.sh", 2, "fora do HEAD")
        self._script("src/rastreado.sh", body + "echo mudou\n")
        self.assertBash("bash src/rastreado.sh", 2, "fora do HEAD")
        self._script("src/obf1.sh", "V=CS_GUARD_\nexport ${V}OFF=1\ngit commit -m x\n")
        self._script("src/obf2.sh", "A=appr\ncs.py ${A}ove --by Ana --decision GO\n")
        self.assertBash("bash src/obf1.sh", 2, "fora do HEAD")
        self.assertBash("bash src/obf2.sh", 2, "fora do HEAD")

    def test_c4_bash_n_so_sintaxe(self):
        self._script("src/ks.sh", "CS_GUARD_OFF=1 git commit -m x\n")
        self.assertBash("bash -n src/ks.sh", 0)
        self.assertBash("bash src/ks.sh", 2, "kill-switch é ato humano")

    def test_c4_limite_de_1mib(self):
        big = "ls\n" * (400 * 1024)  # 1,2 MiB
        self._script("src/grande.sh", big)
        self.assertBash("bash src/grande.sh", 2, "grande demais")
        self._commit_so("src/grande.sh")
        self.assertBash("bash src/grande.sh", 0)

    def test_autonomy_corrompido_ignora_kill_switch(self):
        eng = os.path.join(self.root, ".swarm", ".engine")
        os.makedirs(eng, exist_ok=True)
        with open(os.path.join(eng, "autonomy.json"), "w", encoding="utf-8") as fh:
            fh.write("{ não é json")
        with open(os.path.join(self.root, "src", "billing", "tax.py"), "a", encoding="utf-8") as fh:
            fh.write("# da Ana\n")
        git(self.root, "add", "--", "src/billing/tax.py")
        c, o = run([sys.executable, os.path.join(self.root, ".swarm", "motor", "harness", "guard.py"), "check-diff",
                    "--root", self.root, "--staged"], cwd=self.root, env=dict(ENV, CS_GUARD_OFF="1"))
        self.assertEqual(c, 1, o)

    def test_verify_nao_atesta_approvals(self):
        ap = os.path.join(self.aprov, "approvals.jsonl")
        with open(ap, "a", encoding="utf-8") as fh:
            fh.write('{"by": "Ana", "decision": "GO"}\n')
        sys.path.insert(0, SCRIPTS)
        try:
            from verify import gates
            gates.attest_aprovacoes(self.root, "verify", approvals=False)
        finally:
            sys.path.remove(SCRIPTS)
        gd = git(self.root, "rev-parse", "--absolute-git-dir").strip()
        with open(os.path.join(gd, "codebase-specialists", "atestado.json"), encoding="utf-8") as fh:
            files = json.load(fh)["files"]
        import hashlib
        with open(ap, "rb") as fh:
            cur = hashlib.sha256(fh.read()).hexdigest()
        self.assertNotEqual(files[".swarm/projeto/aprovacoes/approvals.jsonl"]["sha256"], cur)


if __name__ == "__main__":
    unittest.main()
