"""ORÁCULO campanha-iter34 — o pacote instalado fecha o próprio ciclo sem furar o guard (B-113, B-115, B-116, B-118..B-122).

Mapa CA → teste e cenários em ESPEC.md (mesma pasta). Tudo em SUBPROCESSO: nenhum módulo do produto é importado neste
processo. O alvo é o fixture sintético do produto (`scripts/team/tests/synth.py` + `team.derive`) com git, `cs.py init`
e `cs.py harness install --git-hook --include-emitted` reais; o fluxo usa o `cs-estado` INSTALADO no alvo
(`.swarm/motor/comandos/cs-estado`), o hook instalado (`.claude/hooks/cs-guarda.sh pre-bash|pre-agent`, payload na
stdin, CLAUDE_PROJECT_DIR = alvo) e o pre-commit (`.swarm/motor/harness/guard.py check-diff --staged`).
CA-01 lê as regras de inclusão do `package.sh` por `--dry-run --worktree` (não escreve nada; o `package.sh` real só
grava em dist/ e por isso NÃO é rodado) e roda `verify.gates.run_gates` sobre CÓPIAS da skill em tempfile.

Skill sob teste: $CS_SKILL_DIR, senão a raiz deste projeto (`../../..`). Temporários em tempfile (apagados).
Pessoa nos fixtures: Ana. Python 3.9+, unittest, só stdlib. Rodar (desta pasta): python3 -m unittest -v test_iter34
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.realpath(os.path.join(HERE, "..", "..", ".."))
SKILL = os.path.realpath(os.environ.get("CS_SKILL_DIR") or PROJECT)
SCRIPTS = os.path.join(SKILL, "scripts")
CS = os.path.join(SCRIPTS, "cs.py")
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="Ana", GIT_AUTHOR_EMAIL="ana@x", GIT_COMMITTER_NAME="Ana",
               GIT_COMMITTER_EMAIL="ana@x", GIT_CONFIG_NOSYSTEM="1", LC_ALL="C", PYTHONDONTWRITEBYTECODE="1")
GIT_ENV.pop("CLAUDE_PROJECT_DIR", None)
GIT_ENV.pop("CS_GUARD_OFF", None)

_BUILD = r"""
import os, sys
sys.dont_write_bytecode = True
S = sys.argv[1]
sys.path[:0] = [S, os.path.join(S, "team", "tests")]
import synth
from team.derive import derive
r = synth.make_repo()
if len(sys.argv) > 2 and sys.argv[2] == "sem-docs":
    import shutil
    from cslib import json5io, paths
    shutil.rmtree(os.path.join(r, "docs"))
    inv = paths.fact_file(r, "inventory")
    with open(inv, encoding="utf-8") as fh:
        data = json5io.loads(fh.read())
    data["files"] = [f for f in data["files"] if not f["path"].startswith("docs/")]
    with open(inv, "w", encoding="utf-8") as fh:
        fh.write(json5io.dumps(data))
derive(r)
print(r)
"""
_READ = r"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from cslib import json5io
with open(sys.argv[2], encoding="utf-8") as fh:
    print(json.dumps(json5io.loads(fh.read())))
"""
_SET_STAGE = r"""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from cslib import json5io
p = sys.argv[2]
with open(p, encoding="utf-8") as fh:
    d = json5io.loads(fh.read())
d["current_stage"] = sys.argv[3]
with open(p, "w", encoding="utf-8") as fh:
    fh.write(json5io.dumps(d))
"""
_GATES = r"""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
from verify import gates
print(json.dumps(gates.run_gates(sys.argv[2])))
"""
SUITE_GATES = ("G9", "G10", "G11", "G12", "G14", "G15", "G16")


def run(args, cwd=None, inp=None, env=None, timeout=900):
    p = subprocess.run(args, cwd=cwd, input=inp, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=env or GIT_ENV, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git(cwd, *args):
    code, out, err = run(["git", "-C", cwd, "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"]
                         + list(args))
    if code != 0:
        raise AssertionError("git %s: %s" % (args, err))
    return out


def cs(root, *args):
    return run([sys.executable, CS, "--target", root] + list(args), cwd=root)


def read5(path):
    code, out, err = run([sys.executable, "-c", _READ, SCRIPTS, path])
    if code != 0:
        raise AssertionError("json5 ilegível %s: %s" % (path, err))
    return json.loads(out)


def synth_target(tmp, *extra):
    env = dict(GIT_ENV, TMPDIR=tmp)
    code, out, err = run([sys.executable, "-c", _BUILD, SCRIPTS] + list(extra), env=env)
    if code != 0:
        raise AssertionError("fixture: %s" % err)
    return out.strip().splitlines()[-1]


def installed_target(tmp, commit_harness=True):
    """Alvo sintético git + `cs.py init` + `cs.py harness install` reais. commit_harness=False deixa o resultado do
    install SEM commit (o "primeiro commit pós-init" do CA-03)."""
    root = synth_target(tmp)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "--no-verify", "-m", "init")
    for args in (["init"], ["harness", "install", "--git-hook", "--include-emitted"]):
        code, out, err = cs(root, *args)
        if code != 0:
            raise AssertionError("cs.py %s rc=%d: %s%s" % (" ".join(args), code, out, err))
    if commit_harness:
        git(root, "add", "-A")
        git(root, "commit", "-q", "--no-verify", "-m", "harness")
    return root


def estado(root, *args):
    """cs-estado INSTALADO no alvo; devolve (rc, stdout+stderr)."""
    code, out, err = run([os.path.join(root, ".swarm", "motor", "comandos", "cs-estado")] + list(args), cwd=root)
    return code, out + err


def ok(root, *args):
    code, out = estado(root, *args)
    if code != 0:
        raise AssertionError("cs-estado %s rc=%d: %s" % (" ".join(args), code, out))
    return out


def hook(root, mode, payload):
    env = dict(GIT_ENV, CLAUDE_PROJECT_DIR=root)
    code, out, err = run([os.path.join(root, ".claude", "hooks", "cs-guarda.sh"), mode], cwd=root,
                         inp=json.dumps(payload).encode("utf-8"), env=env)
    return code, out + err


def check_diff(root, **env_extra):
    env = dict(GIT_ENV, **env_extra)
    code, out, err = run([sys.executable, os.path.join(root, ".swarm", "motor", "harness", "guard.py"), "check-diff",
                          "--root", root, "--staged"], cwd=root, env=env)
    return code, out + err


def ledger(root):
    """Linhas (dict) de todo harness-ledger.jsonl sob .swarm/ (inclui pastas ocultas)."""
    lines = []
    for dp, _, fns in os.walk(os.path.join(root, ".swarm")):
        for fn in fns:
            if fn == "harness-ledger.jsonl":
                with open(os.path.join(dp, fn), encoding="utf-8") as fh:
                    for ln in fh:
                        if ln.strip():
                            lines.append(json.loads(ln))
    return lines


def edit(root, rel, txt="nota da Ana\n"):
    with open(os.path.join(root, rel), "a", encoding="utf-8") as fh:
        fh.write(txt)


def quick_until_accept(root, klass="trivial"):
    """Sessão trivial + task --rapida (ops, README.md) até ACCEPTED, sem commit do produto."""
    ok(root, "sessao", "iniciar", "--pedido", "ajusta o readme da Ana")
    ok(root, "sessao", "triar", "--classe", klass, "--porque", "um arquivo")
    out = ok(root, "adicionar", "tarefa", "--rapida", "--agent", "ops", "--titulo", "readme",
             "--caminho-permitido", "README.md", "--verificacao", "true")
    model = re.search(r"model=(\w+)", out).group(1)
    ok(root, "sessao", "executar")
    ok(root, "despachar", "T-1", "--manual", "--modelo", model)
    edit(root, "README.md")
    ok(root, "--actor", "ops", "entregar", "T-1", "--arquivos-alterados", "README.md", "--check", "ok",
       "--handoff-notes", "ok")
    ok(root, "verificar", "T-1")
    return ok(root, "aceitar", "T-1")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter34-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)


# ======================================================================== CA-01
def _skill_copy(dst, with_tests):
    def ign(_d, names):
        return [n for n in names if n == "__pycache__" or n.endswith(".pyc") or (n == "tests" and not with_tests)]
    for d in ("scripts", "references", "assets"):
        if os.path.isdir(os.path.join(SKILL, d)):
            shutil.copytree(os.path.join(SKILL, d), os.path.join(dst, d), ignore=ign)
    for f in ("SKILL.md", "VERSION"):
        if os.path.isfile(os.path.join(SKILL, f)):
            shutil.copy(os.path.join(SKILL, f), dst)
    if with_tests:
        shutil.copytree(os.path.join(SKILL, "evals", "reference"), os.path.join(dst, "evals", "reference"),
                        ignore=ign)


def _gates(pkg, target):
    code, out, err = run([sys.executable, "-c", _GATES, os.path.join(pkg, "scripts"), target], cwd=target)
    if code != 0:
        raise AssertionError("run_gates rc=%d: %s" % (code, err[-1500:]))
    return {g["id"]: g for g in json.loads(out.strip().splitlines()[-1])}


class TestCA01(Base):
    """CA-01 — o pacote leva scripts/*/tests/ e evals/reference/; sem eles, os gates dizem NOT_RUN (nunca PASS)."""

    def _dry_run(self):
        pk = os.path.join(SKILL, ".claude", "tools", "package.sh")
        if not os.path.isfile(pk):
            pk = os.path.join(PROJECT, ".claude", "tools", "package.sh")
        code, out, err = run(["bash", pk, "--dry-run", "--worktree"], cwd=SKILL, env=dict(GIT_ENV, TMPDIR=self.tmp))
        self.assertEqual(code, 0, err)
        self.assertIn("ENTRA", out)
        self.assertIn("FICA DE FORA", out)
        entra, fora = out.split("FICA DE FORA", 1)
        return entra, fora

    def test_regra_de_inclusao_leva_tests_e_evals_reference(self):
        entra, fora = self._dry_run()
        self.assertNotIn("scripts/*/tests/", fora, "o pacote ainda tira scripts/*/tests/ (B-113)")
        self.assertRegex(entra, r"(?m)^\s*\d+\s+evals/reference/", "evals/reference/ não entra no pacote (G3)")

    def test_pacote_sem_tests_e_evals_da_not_run_nunca_pass(self):
        pkg = os.path.join(self.tmp, "pkg-antigo")
        _skill_copy(pkg, with_tests=False)
        alvo = os.path.join(self.tmp, "alvo")
        os.makedirs(alvo)
        git(alvo, "init", "-q")
        g = _gates(pkg, alvo)
        for gid in ("G3",) + SUITE_GATES:
            self.assertFalse(g[gid]["passed"], "%s PASS sem medir: %s" % (gid, g[gid]))
            self.assertIn("NOT_RUN", json.dumps(g[gid], ensure_ascii=False),
                          "%s sem suíte/controle não declara NOT_RUN: %s" % (gid, g[gid]["evidence"][:200]))

    def test_calibracao_pacote_com_tests_e_evals_mede(self):
        pkg = os.path.join(self.tmp, "pkg-novo")
        _skill_copy(pkg, with_tests=True)
        alvo = os.path.join(self.tmp, "alvo")
        os.makedirs(alvo)
        git(alvo, "init", "-q")
        g = _gates(pkg, alvo)
        for gid in SUITE_GATES:
            ev = json.dumps(g[gid], ensure_ascii=False)
            self.assertRegex(ev, r"Ran [1-9]\d* tests?", "%s não rodou suíte real: %s" % (gid, ev[:300]))
            self.assertNotIn("NOT_RUN", ev, gid)
            self.assertNotIn("Start directory is not importable", ev, gid)
        self.assertNotIn("controle ausente", g["G3"]["evidence"])
        self.assertNotIn("NOT_RUN", json.dumps(g["G3"], ensure_ascii=False))


# ======================================================================== CA-02
def _gp(desc, prompt="Responda às perguntas do arquivo exam/dev-billing/perguntas.json5"):
    return {"tool_name": "Agent", "tool_use_id": "tu-ana-1", "session_id": "s-ana",
            "tool_input": {"subagent_type": "general-purpose", "model": "sonnet", "description": desc,
                           "prompt": prompt}}


class TestCA02(Base):
    """CA-02 — baseline/exame do validate despachado pela faixa da fábrica passa o pre-agent com registro no ledger."""

    def setUp(self):
        super().setUp()
        self.root = installed_target(self.tmp)
        self.run_file = os.path.join(self.root, ".swarm", "projeto", "execucao.json5")

    def stage(self, name):
        code, out, err = run([sys.executable, "-c", _SET_STAGE, SCRIPTS, self.run_file, name])
        self.assertEqual(code, 0, err)

    def test_baseline_e_exame_em_validate_liberam_com_registro(self):
        self.stage("validate")
        for desc in ("validate.2 baseline dev-billing", "validate.3 exame dev-billing"):
            n = len(ledger(self.root))
            code, out = hook(self.root, "pre-agent", _gp(desc))
            self.assertEqual(code, 0, "%s barrado: %s" % (desc, out))
            novas = ledger(self.root)[n:]
            proprio = [e for e in novas if e.get("kind") != "block" and "validate" in json.dumps(e, ensure_ascii=False)]
            self.assertTrue(proprio, "%s liberado sem registro próprio no ledger: %s" % (desc, novas))

    def test_negativo_agente_do_time_sem_briefed_segue_barrado(self):
        self.stage("validate")
        p = _gp("validate.3 exame dev-billing")
        p["tool_input"]["subagent_type"] = "dev-billing"
        code, out = hook(self.root, "pre-agent", p)
        self.assertEqual(code, 2, out)
        self.assertIn("BRIEFED", out)

    def test_negativo_general_purpose_fora_da_faixa_segue_barrado(self):
        self.stage("validate")
        code, out = hook(self.root, "pre-agent", _gp("implementa o desconto", "escreva src/billing/x.py"))
        self.assertEqual(code, 2, out)

    def test_negativo_baseline_fora_do_validate_segue_barrado(self):
        self.stage("finished")
        code, out = hook(self.root, "pre-agent", _gp("validate.2 baseline dev-billing"))
        self.assertEqual(code, 2, out)


# ======================================================================== CA-03
_ACCEPTANCE = """// acceptance.json5 — fixture do oráculo (Ana)
{at: "2026-12-08T00:00:00+00:00", commit: "%s", decision: "NO-GO", gates: [], enforcement: {"claude-code": "hook"}}
"""


class TestCA03(Base):
    """CA-03 — primeiro commit pós-init (harness instalado + aprovações) passa o check-diff --staged sem kill-switch."""

    def setUp(self):
        super().setUp()
        self.root = installed_target(self.tmp, commit_harness=False)
        acc = os.path.join(self.root, ".swarm", "projeto", "aprovacoes", "acceptance.json5")
        os.makedirs(os.path.dirname(acc), exist_ok=True)
        with open(acc, "w", encoding="utf-8") as fh:
            fh.write(_ACCEPTANCE % git(self.root, "rev-parse", "HEAD").strip())
        code, out, err = cs(self.root, "approve", "--by", "Ana", "--decision", "NO-GO", "--note", "primeiro commit")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(acc), "approvals.jsonl")))
        git(self.root, "add", "-A")

    def test_primeiro_commit_so_do_harness_e_aprovacoes_passa(self):
        staged = git(self.root, "diff", "--cached", "--name-only").split()
        self.assertTrue(any("/aprovacoes/" in f for f in staged), staged)
        self.assertTrue(any(f.startswith(".claude/") for f in staged), staged)
        code, out = check_diff(self.root)
        self.assertEqual(code, 0, "primeiro commit pós-init barrado: %s" % out)

    def test_negativo_commit_misto_com_produto_segue_barrado(self):
        edit(self.root, "src/billing/tax.py", "# da Ana\n")
        git(self.root, "add", "--", "src/billing/tax.py")
        code, out = check_diff(self.root)
        self.assertEqual(code, 1, out)
        self.assertIn("FORA: src/billing/tax.py", out)

    def test_kill_switch_no_check_diff_libera_e_registra(self):
        edit(self.root, "src/billing/tax.py", "# da Ana\n")
        git(self.root, "add", "--", "src/billing/tax.py")
        n = len(ledger(self.root))
        code, out = check_diff(self.root, CS_GUARD_OFF="1")
        self.assertEqual(code, 0, "CS_GUARD_OFF=1 ignorado pelo check-diff: %s" % out)
        novas = [e for e in ledger(self.root)[n:] if e.get("kind") == "killswitch"]
        self.assertTrue(novas, "kill-switch do check-diff sem linha kind=killswitch no ledger")
        self.assertIn("check-diff", json.dumps(novas, ensure_ascii=False))

    def test_negativo_kill_switch_ignorado_no_modo_autonomo(self):
        eng = os.path.join(self.root, ".swarm", ".engine")
        os.makedirs(eng, exist_ok=True)
        with open(os.path.join(eng, "autonomy.json"), "w", encoding="utf-8") as fh:
            json.dump({"state": "ACTIVE", "mode": "autonomo", "target": "F", "budget": {}, "counters": {}}, fh)
        edit(self.root, "src/billing/tax.py", "# da Ana\n")
        git(self.root, "add", "--", "src/billing/tax.py")
        code, out = check_diff(self.root, CS_GUARD_OFF="1")
        self.assertEqual(code, 1, "modo autônomo honrou CS_GUARD_OFF: %s" % out)


# ======================================================================== CA-04
class TestCA04(Base):
    """CA-04 — task --rapida aceita: commit do allowed_path passa e o fechar acha o item."""

    def setUp(self):
        super().setUp()
        self.root = installed_target(self.tmp)

    def test_rapida_aceita_commita_e_fecha(self):
        quick_until_accept(self.root)
        git(self.root, "add", "--", "README.md")
        code, out = check_diff(self.root)
        self.assertEqual(code, 0, "commit do allowed_path da --rapida aceita barrado: %s" % out)
        git(self.root, "commit", "-q", "--no-verify", "-m", "readme da Ana")
        code, out = estado(self.root, "fechar", "T-1", "--resumo", "readme ajustado")
        self.assertEqual(code, 0, "fechar não achou a task --rapida: %s" % out)
        # negativo: janela fechada — nova edição do mesmo caminho volta a barrar
        edit(self.root, "README.md", "depois do fechar\n")
        git(self.root, "add", "--", "README.md")
        code, out = check_diff(self.root)
        self.assertEqual(code, 1, out)

    def test_negativo_commit_antes_do_aceite_segue_barrado(self):
        ok(self.root, "sessao", "iniciar", "--pedido", "ajusta o readme da Ana")
        ok(self.root, "sessao", "triar", "--classe", "trivial", "--porque", "um arquivo")
        out = ok(self.root, "adicionar", "tarefa", "--rapida", "--agent", "ops", "--titulo", "readme",
                 "--caminho-permitido", "README.md", "--verificacao", "true")
        ok(self.root, "sessao", "executar")
        ok(self.root, "despachar", "T-1", "--manual", "--modelo", re.search(r"model=(\w+)", out).group(1))
        edit(self.root, "README.md")
        git(self.root, "add", "--", "README.md")
        code, out = check_diff(self.root)
        self.assertEqual(code, 1, out)

    def test_negativo_rapida_em_classe_nao_trivial_segue_recusada(self):
        ok(self.root, "sessao", "iniciar", "--pedido", "feature da Ana")
        ok(self.root, "sessao", "triar", "--classe", "feature", "--porque", "vários territórios")
        code, out = estado(self.root, "adicionar", "tarefa", "--rapida", "--agent", "ops", "--titulo", "readme",
                           "--caminho-permitido", "README.md", "--verificacao", "true")
        self.assertEqual(code, 1, out)


# ======================================================================== CA-05
class TestCA05(Base):
    """CA-05 — `sessao revisar` recusado deixa rastro no ledger e o relatório alerta."""

    def setUp(self):
        super().setUp()
        self.root = installed_target(self.tmp)
        quick_until_accept(self.root)

    def test_revisar_recusado_no_ledger_e_relatorio_alerta(self):
        n = len(ledger(self.root))
        code, out = estado(self.root, "sessao", "revisar", "--por", "revisor", "--veredito", "PASS", "--achados", "ok")
        self.assertEqual(code, 1, "pré-condição: revisar em EXECUTING é recusado: %s" % out)
        novas = [e for e in ledger(self.root)[n:] if "S-1" in json.dumps(e, ensure_ascii=False)
                 and re.search(r"revis|review", json.dumps(e, ensure_ascii=False), re.I)]
        self.assertTrue(novas, "revisar recusado sem rastro no ledger")
        ok(self.root, "sessao", "verificar")
        code, rel = estado(self.root, "sessao", "relatorio")
        self.assertEqual(code, 0, "classe trivial fecha sem review (desenho): %s" % rel)
        self.assertRegex(rel, re.compile(r"revis[aã]o tentada e recusada", re.I), rel)

    def test_negativo_final_review_segue_exigindo_pass(self):
        ok(self.root, "sessao", "triar", "--classe", "feature", "--porque", "cresceu")
        ok(self.root, "sessao", "verificar")
        code, out = estado(self.root, "sessao", "relatorio")
        self.assertEqual(code, 1, out)
        self.assertIn("review final PASS", out)


# ======================================================================== CA-06
def _bash(cmd, sub=False):
    p = {"tool_name": "Bash", "tool_use_id": "tu-ana-2", "session_id": "s-ana", "tool_input": {"command": cmd}}
    if sub:
        p.update(agent_id="ag-ana", agent_type="ops")
    return p


class TestCA06(Base):
    """CA-06 — `git restore --staged X` do principal liberado (só índice); o resto segue barrado."""

    def setUp(self):
        super().setUp()
        self.root = installed_target(self.tmp)
        edit(self.root, "README.md")
        git(self.root, "add", "--", "README.md")

    def test_principal_restore_staged_liberado(self):
        for cmd in ("git restore --staged README.md", "git restore --staged -- README.md"):
            code, out = hook(self.root, "pre-bash", _bash(cmd))
            self.assertEqual(code, 0, "%s barrado: %s" % (cmd, out))

    def test_negativo_restore_da_arvore_segue_barrado(self):
        for cmd in ("git restore README.md", "git restore --staged --worktree README.md",
                    "git restore --worktree --staged README.md", "git restore -W -S README.md"):
            code, out = hook(self.root, "pre-bash", _bash(cmd))
            self.assertEqual(code, 2, "%s liberado: %s" % (cmd, out))

    def test_negativo_subagente_sem_git(self):
        code, out = hook(self.root, "pre-bash", _bash("git restore --staged README.md", sub=True))
        self.assertEqual(code, 2, out)


# ======================================================================== CA-07
class TestCA07(Base):
    """CA-07 — aceitar manda commitar o produto antes de fechar (cita --resumo); fechar diz que o commit seguinte
    leva só o estado movido; nenhuma das duas manda commitar o produto depois do fechar."""

    def setUp(self):
        super().setUp()
        self.root = installed_target(self.tmp)
        spr = re.search(r"criado (\S+) em", ok(self.root, "criar", "sprint", "--meta", "meta da Ana")).group(1)
        ok(self.root, "iniciar", spr)
        t = re.search(r"criado (\S+) em", ok(self.root, "criar", "task", "--tipo", "CHORE", "--agent", "ops",
                                              "--titulo", "chore", "--caminho-permitido", "README.md",
                                              "--verificacao", "true", "--motivo", "manutencao",
                                              "--sprint", spr)).group(1)
        model = re.search(r"--modelo (\w+)", ok(self.root, "iniciar", t)).group(1)
        ok(self.root, "despachar", t, "--manual", "--modelo", model)
        edit(self.root, "README.md")
        ok(self.root, "--actor", "ops", "entregar", t, "--arquivos-alterados", "README.md", "--check", "ok",
           "--handoff-notes", "ok")
        ok(self.root, "verificar", t)
        ok(self.root, "--actor", "revisor", "revisar", t, "--por", "revisor", "--veredito", "PASS",
           "--achados", "ok da Ana")
        self.task = t
        self.aceitar = ok(self.root, "aceitar", t)

    @staticmethod
    def _commit_depois_do_fechar(txt):
        return [ln for ln in txt.splitlines() if re.search(r"commit", ln, re.I)
                and re.search(r"(depois|ap[oó]s)\s+(de\s+|do\s+|o\s+)?fech", ln, re.I)]

    def test_aceitar_manda_commitar_antes_de_fechar_e_cita_resumo(self):
        txt = self.aceitar
        m = re.search(r"commit", txt, re.I)
        self.assertTrue(m, "aceitar não manda commitar o produto: %s" % txt)
        f = re.search(r"fech", txt[m.start():], re.I)
        self.assertTrue(f, "aceitar não diz 'depois feche' após o commit: %s" % txt)
        self.assertIn("--resumo", txt)
        self.assertRegex(txt, re.compile(r"obrigat", re.I), "aceitar não diz que --resumo é obrigatório")
        self.assertEqual(self._commit_depois_do_fechar(txt), [], txt)

    def test_fechar_diz_que_o_commit_seguinte_e_so_do_estado(self):
        git(self.root, "add", "--", "README.md")
        self.assertEqual(check_diff(self.root)[0], 0)
        git(self.root, "commit", "-q", "--no-verify", "-m", "produto da Ana")
        txt = ok(self.root, "fechar", self.task, "--resumo", "chore feito")
        linhas = [ln for ln in txt.splitlines() if re.search(r"commit", ln, re.I)]
        self.assertTrue(linhas, "fechar sem orientação de commit: %s" % txt)
        for ln in linhas:
            self.assertRegex(ln, re.compile(r"estado", re.I), "linha de commit do fechar não fala do estado: %s" % ln)
        self.assertTrue(any(re.search(r"\b(s[oó]|somente|apenas)\s+(o\s+)?estado", ln, re.I) for ln in linhas),
                        "fechar não diz que o commit seguinte leva SÓ o estado: %s" % linhas)
        self.assertEqual(self._commit_depois_do_fechar(txt), [], txt)


# ======================================================================== CA-08
class TestCA08(Base):
    """CA-08 — repo sem docs/: o architect nasce com território docs/adr/** e Write/Edit."""

    def _architect(self, *extra):
        root = synth_target(self.tmp, *extra)
        team = read5(os.path.join(root, ".swarm", "projeto", "time.json5"))
        arch = [a for a in team["agents"] if a["name"] == "architect"]
        self.assertEqual(len(arch), 1, [a["name"] for a in team["agents"]])
        return root, arch[0], team

    def test_sem_docs_architect_escreve_adr(self):
        root, a, team = self._architect("sem-docs")
        self.assertFalse(os.path.exists(os.path.join(root, "docs")))
        self.assertIn("docs/adr/**", a["territory"], a)
        self.assertIn("Write", a["tools"], a)
        self.assertIn("Edit", a["tools"], a)
        outros = [b["name"] for b in team["agents"] if b["name"] != "architect"
                  and any(t.startswith("docs/adr") for t in b.get("territory") or [])]
        self.assertEqual(outros, [], "docs/adr/** com dois donos")

    def test_calibracao_com_docs_architect_escreve(self):
        _, a, _ = self._architect()
        self.assertTrue(a["territory"], a)
        self.assertIn("Write", a["tools"], a)


if __name__ == "__main__":
    unittest.main()
