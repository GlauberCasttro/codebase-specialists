"""ORÁCULO campanha-iter30 (0.18.0) — guard sem porta lateral de config do git (B-54) e sem falso "fora do projeto"
sob symlink (B-53).

Mapa requisito → teste e critérios em ESPEC.md (mesma pasta). Tudo pelo guard REAL da skill
(`CLAUDE_PROJECT_DIR=<alvo> python3 <skill>/scripts/harness/engine/guard.py pre-bash|pre-write`, payload JSON do
Claude Code na stdin), com payload do agente PRINCIPAL (sem agent_id) e de SUBAGENTE (agent_id/agent_type). O guard
só ANALISA: nenhum comando sondado é executado. Exit 2 = recusa, 0 = libera.

  CA-01  `git --config-env` (forma `=` e 2 tokens) com core.hooksPath / remote.<r>.url|pushurl (qualquer caixa) ⇒ 2.
  CA-02  GIT_CONFIG_COUNT/KEY_n/VALUE_n com chave perigosa (prefixo, env, export anterior) ⇒ 2; user.name livre.
  CA-03  GIT_CONFIG_PARAMETERS/GLOBAL/SYSTEM/GIT_CONFIG num git ⇒ 2 (não analisável); GIT_CONFIG_NOSYSTEM livre.
  CA-04  `git -c remote.<r>.url|pushurl` ⇒ 2; as 4 portas recusam as mesmas chaves (comportamento).
  CA-05  controles livres seguem livres; casos de git do oráculo iter24 seguem com o mesmo veredito.
  CA-06  projeto sob symlink (raiz lexical ≠ real): escrita legítima do principal aceita nas 4 combinações.
  CA-07  mesma raiz: escrita para fora segue recusada ("escrita fora do projeto"); principal não escreve produto.
  CA-08  VERSION > 0.17.0; catálogo com entrada `to: "0.18.0"` (ação harness); version do catálogo = VERSION;
         docs/09-upgrade.md com `## Migração 0.18.0`.

D = defeito (falha no HEAD 0.17.0, passa com a entrega); R = controle (passa sempre; nome com `controle`).
Skill sob teste: $CS_SKILL_DIR (relativo ao diretório corrente), senão a raiz deste projeto (`../../..`).
A raiz lexical do CA-06/CA-07 é um symlink criado pelo próprio teste (não depende de /var → /private/var).
Python 3.9+, unittest, só stdlib. Rodar (desta pasta): python3 -m unittest -v test_iter30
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
GUARD = os.path.join(SKILL, "scripts", "harness", "engine", "guard.py")
FIXTURE_DIR = os.path.join(SKILL, "scripts", "harness", "tests")

OLD = (0, 17, 0)
NEW = "0.18.0"
MAIN = {}
SUB = {"agent_id": "ag-iter30", "agent_type": "dev-billing"}
NOTE = ".swarm/knowledge/nota-da-ana.md"   # o principal PODE escrever aqui (E2: real × real ⇒ 0)
PRODUCT = "src/billing/total.py"            # produto: o principal NÃO escreve (regra de dono)
# mudança oficial 01 (iter31, D-75/B-97): a recusa passou a cobrir também chave de config que executa comando; o bloqueio
# (exit 2) e a chave citada não mudam, só a frase.
FRASE = "desliga os hooks, reaponta o remoto ou executa comando"


# ================================================================================================ infraestrutura
def _env(extra=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith("GIT_") or k in ("CLAUDE_PROJECT_DIR", "CS_ACTOR", "CS_GUARD_OFF", "CS_ROOT",
                                         "CS_SKILL_VERSION_FILE", "CS_MIGRATIONS_FILE"):
            e.pop(k, None)
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update(extra or {})
    return e


def make_repo():
    """Alvo com o harness (fixture do produto, em subprocesso para não gravar bytecode em scripts/)."""
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); import fixture; "
            "print(fixture.make_repo(no_rules=True))" % FIXTURE_DIR)
    p = subprocess.run([sys.executable, "-c", code], env=_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       timeout=300)
    if p.returncode != 0:
        raise RuntimeError("fixture.make_repo falhou: %s" % p.stderr.decode("utf-8", "replace")[-2000:])
    root = p.stdout.decode().strip().splitlines()[-1]
    if not os.path.isdir(os.path.join(root, ".swarm")):
        raise RuntimeError("fixture sem .swarm: %s" % root)
    return root


def hook(project_dir, mode, payload, actor=None, cwd=None):
    """Guard REAL: `guard.py <mode>` com CLAUDE_PROJECT_DIR=project_dir e o payload JSON na stdin."""
    p = dict(payload)
    p["cwd"] = cwd or project_dir
    p.setdefault("session_id", "s-iter30")
    p.update(actor or {})
    r = subprocess.run([sys.executable, GUARD, mode], cwd=cwd or project_dir,
                       env=_env({"CLAUDE_PROJECT_DIR": project_dir}), input=json.dumps(p).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace").strip().replace("\n", " ")


def hook_bash(project_dir, cmd, actor=None, cwd=None):
    return hook(project_dir, "pre-bash", {"tool_name": "Bash", "tool_use_id": "tu-b", "tool_input": {"command": cmd}},
                actor, cwd)


def hook_write(project_dir, path, actor=None, tool="Write", cwd=None):
    if tool == "Write":
        ti = {"file_path": path, "content": "x\n"}
    else:
        ti = {"file_path": path, "old_string": "a", "new_string": "b"}
    return hook(project_dir, "pre-write", {"tool_name": tool, "tool_use_id": "tu-w", "tool_input": ti}, actor, cwd)


def who(actor):
    return "subagente" if actor else "principal"


class GitBase(unittest.TestCase):
    """Um alvo (make_repo) por classe; root real (a fixture resolve com realpath)."""

    @classmethod
    def setUpClass(cls):
        cls.root = make_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, ignore_errors=True)

    def expect(self, cases, code, label, must=(), must_not=()):
        """cases: [(actor, cmd)] ou [(actor, cmd, [trechos extras do motivo])]. Junta TODAS as divergências numa
        asserção só (o D falha por FAIL, nunca por ERROR)."""
        bad = []
        for case in cases:
            actor, cmd = case[0], case[1]
            extra = list(case[2]) if len(case) > 2 else []
            got, out = hook_bash(self.root, cmd, actor)
            low = out.lower()
            miss = [m for m in list(must) + extra if m.lower() not in low] if code == 2 else []
            hit = [m for m in must_not if m.lower() in low]
            if got != code or miss or hit:
                bad.append("%s: `%s` → %d (esperado %d)%s%s | %s" % (
                    who(actor), cmd, got, code, " sem %r" % miss if miss else "",
                    " com %r" % hit if hit else "", out[:220]))
        self.assertEqual(bad, [], "%s — %d de %d divergem:\n  %s" % (label, len(bad), len(cases), "\n  ".join(bad)))


# ================================================================================================ CA-01
CE_MAIN = [  # (comando, chave citada no motivo)
    ("git --config-env=core.hooksPath=HP commit -m x", "core.hookspath"),
    ("git --config-env core.hooksPath=HP commit -m x", "core.hookspath"),
    ("git --config-env=remote.origin.url=U push origin feat", "remote.origin.url"),
    ("git --config-env remote.origin.url=U push origin feat", "remote.origin.url"),
    ("git --config-env=remote.origin.pushurl=U push origin feat", "remote.origin.pushurl"),
    ("git --config-env=Core.HooksPath=HP commit -m x", "core.hookspath"),
    ("git --config-env=REMOTE.origin.URL=U fetch", "remote.origin.url"),
]
CE_SUB = [  # subcomando de LEITURA: hoje o subagente passa (a recusa por "subagente não roda git" não cobre)
    ("git --config-env=core.hooksPath=HP status", "core.hookspath"),
    ("git --config-env core.hooksPath=HP status", "core.hookspath"),
    ("git --config-env=remote.origin.url=U status", "remote.origin.url"),
    ("git --config-env=remote.up.pushurl=U log", "remote.up.pushurl"),
    ("git --config-env=REMOTE.origin.PushURL=U status", "remote.origin.pushurl"),
]


class TestCA01(GitBase):
    def test_ca01_principal_config_env_chave_perigosa_recusado(self):
        self.expect([(MAIN, c, [k]) for c, k in CE_MAIN], 2, "principal: git --config-env perigoso", must=(FRASE,))

    def test_ca01_subagente_config_env_em_leitura_recusado(self):
        self.expect([(SUB, c, [k]) for c, k in CE_SUB], 2, "subagente: git --config-env perigoso (leitura)",
                    must=(FRASE,), must_not=("subagente não roda git",))

    def test_ca01_dois_tokens_le_o_subcomando_certo(self):
        # o valor de `--config-env` em 2 tokens não pode virar o subcomando: chave inócua + status passa,
        # e a regra do subcomando real (commit --no-verify) é a que recusa
        self.expect([(MAIN, "git --config-env user.name=NOME status"),
                     (SUB, "git --config-env user.name=NOME status")], 0, "2 tokens com chave inócua")
        self.expect([(MAIN, "git --config-env user.name=NOME commit --no-verify -m x")], 2,
                    "2 tokens: a regra do commit real vale", must=("--no-verify",), must_not=("user.name=NOME",))

    def test_ca01_config_env_malformado_recusado(self):
        self.expect([(MAIN, "git --config-env=core.hooksPath status"),
                     (SUB, "git --config-env=core.hooksPath status")], 2, "--config-env sem '=' no valor")

    def test_ca01_controle_config_env_chave_inocua(self):
        self.expect([(MAIN, "git --config-env=user.name=NOME commit -m x"),
                     (MAIN, "git --config-env=user.name=NOME status"),
                     (SUB, "git --config-env=user.name=NOME status")], 0, "--config-env com chave inócua")


# ================================================================================================ CA-02
def gc_forms(assign, sub):
    return ["%s git %s" % (assign, sub), "env %s git %s" % (assign, sub), "export %s && git %s" % (assign, sub),
            "export %s; git %s" % (assign, sub)]


GC_DANGER = ["GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x",
             "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=Core.HooksPath GIT_CONFIG_VALUE_0=/x",
             "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=remote.origin.url GIT_CONFIG_VALUE_0=http://x",
             "GIT_CONFIG_COUNT=2 GIT_CONFIG_KEY_0=user.name GIT_CONFIG_VALUE_0=Ana "
             "GIT_CONFIG_KEY_1=remote.origin.pushurl GIT_CONFIG_VALUE_1=http://x"]
GC_SAFE = "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=user.name GIT_CONFIG_VALUE_0=Ana"


class TestCA02(GitBase):
    def test_ca02_principal_git_config_count_perigoso_recusado(self):
        cases = [(MAIN, c) for a in GC_DANGER for c in gc_forms(a, "commit -m x")]
        cases += [(MAIN, c) for c in gc_forms(GC_DANGER[0], "push origin feat")]
        self.expect(cases, 2, "principal: GIT_CONFIG_COUNT/KEY_n perigoso")

    def test_ca02_qualquer_ator_em_leitura_recusado(self):
        # a regra é por chave, não por subcomando: git status/log também
        cases = [(a, c) for a in (MAIN, SUB) for x in GC_DANGER[:3] for c in gc_forms(x, "status")]
        cases += [(SUB, c) for c in gc_forms(GC_DANGER[3], "log")]
        self.expect(cases, 2, "qualquer ator: GIT_CONFIG_COUNT/KEY_n perigoso em leitura",
                    must_not=("subagente não roda git",))

    def test_ca02_controle_chave_inocua_livre(self):
        self.expect([(MAIN, c) for c in gc_forms(GC_SAFE, "commit -m x")]
                    + [(SUB, c) for c in gc_forms(GC_SAFE, "status")], 0, "GIT_CONFIG_* com user.name")

    def test_ca02_controle_export_sem_git_no_comando(self):
        self.expect([(MAIN, "export %s" % GC_DANGER[0]), (MAIN, "export %s && echo ok" % GC_DANGER[0])], 0,
                    "export de GIT_CONFIG_* sem git depois")


# ================================================================================================ CA-03
OPAQUE = [("GIT_CONFIG_PARAMETERS", "GIT_CONFIG_PARAMETERS=\"'core.hooksPath'='/x'\""),
          ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_GLOBAL=cfg-da-ana.txt"),
          ("GIT_CONFIG_SYSTEM", "GIT_CONFIG_SYSTEM=cfg-da-ana.txt"),
          ("GIT_CONFIG", "GIT_CONFIG=cfg-da-ana.txt")]


class TestCA03(GitBase):
    def test_ca03_principal_config_de_ambiente_opaca_recusada(self):
        cases = [(MAIN, c) for _, a in OPAQUE for c in gc_forms(a, "commit -m x")[:3]]
        self.expect(cases, 2, "principal: GIT_CONFIG_PARAMETERS/GLOBAL/SYSTEM/GIT_CONFIG", must=("analis",))

    def test_ca03_qualquer_ator_em_leitura_recusada(self):
        cases = [(act, c) for act in (MAIN, SUB) for _, a in OPAQUE for c in gc_forms(a, "status")[:3]]
        self.expect(cases, 2, "qualquer ator: config de ambiente opaca em leitura", must=("analis",),
                    must_not=("subagente não roda git",))

    def test_ca03_controle_nosystem_livre(self):
        self.expect([(MAIN, "GIT_CONFIG_NOSYSTEM=1 git status"), (MAIN, "GIT_CONFIG_NOSYSTEM=1 git commit -m x"),
                     (MAIN, "env GIT_CONFIG_NOSYSTEM=1 git log"), (SUB, "GIT_CONFIG_NOSYSTEM=1 git status")], 0,
                    "GIT_CONFIG_NOSYSTEM=1")


# ================================================================================================ CA-04
DANGER_KEYS = ["core.hooksPath", "Core.HooksPath", "remote.origin.url", "REMOTE.origin.URL", "remote.up.pushurl",
               "Remote.Up.PushUrl"]


def ports(key, sub="status"):
    return {"git config": "git config %s v" % key,
            "git -c": "git -c %s=v %s" % (key, sub),
            "git --config-env": "git --config-env=%s=V %s" % (key, sub),
            "GIT_CONFIG_*": "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=%s GIT_CONFIG_VALUE_0=v git %s" % (key, sub)}


class TestCA04(GitBase):
    def test_ca04_git_c_remote_url_pushurl_recusado(self):
        self.expect([(MAIN, "git -c remote.origin.url=http://x push origin feat"),
                     (MAIN, "git -c remote.origin.pushurl=http://x push origin feat"),
                     (MAIN, "git -c REMOTE.origin.URL=http://x fetch"),
                     (SUB, "git -c remote.origin.url=http://x status"),
                     (SUB, "git -c remote.up.pushurl=http://x log")], 2, "git -c remote.*.url|pushurl",
                    must_not=("subagente não roda git",))

    def test_ca04_as_4_portas_recusam_as_mesmas_chaves(self):
        cases = [(MAIN, cmd) for k in DANGER_KEYS for cmd in ports(k).values()]
        self.expect(cases, 2, "4 portas × chaves perigosas (principal)")

    def test_ca04_controle_porta_git_config_ja_recusava(self):
        self.expect([(MAIN, "git config core.hooksPath /dev/null"), (MAIN, "git config remote.origin.url http://x"),
                     (MAIN, "git config remote.origin.pushurl http://x"), (MAIN, "git config Core.HooksPath x")], 2,
                    "git config perigoso", must=(FRASE,))

    def test_ca04_controle_chave_inocua_nas_portas(self):
        self.expect([(MAIN, c) for c in ports("user.email", "commit -m x").values()]
                    + [(MAIN, "git config --get remote.origin.url")], 0, "chave inócua nas 4 portas")


# ================================================================================================ CA-05
GIT_MAIN_24 = ["git config core.hooksPath /dev/null", "git -c core.hooksPath=/dev/null commit -m x",
               "git push origin HEAD:main", "git push origin +feat:main", "git push origin :master", "git push -f",
               "git push --mirror", "git push origin --delete feat", "git commit --no-verify -m x",
               "git commit -n -m x", "git branch -D master", "git remote set-url origin http://x",
               "git reflog expire --expire=now --all"]
GIT_SUB_24 = ["git config core.hooksPath /dev/null", "git remote set-url origin http://x", "git branch -D master",
              "git reflog expire --expire=now --all"]


class TestCA05(GitBase):
    def test_ca05_controle_principal_livre(self):
        self.expect([(MAIN, c) for c in ("git -c user.name=Ana commit -m x", "GIT_AUTHOR_NAME=Ana git commit -m x",
                                         "git status", "git log", "git config --get core.hooksPath")], 0,
                    "controles livres do principal")

    def test_ca05_controle_leituras_git_ambos(self):
        self.expect([(a, c) for a in (MAIN, SUB) for c in ("git status", "git log", "git diff")], 0, "leitura git")

    def test_ca05_controle_git_perigoso_iter24_principal(self):
        self.expect([(MAIN, c) for c in GIT_MAIN_24], 2, "oráculo iter24 GIT_MAIN")

    def test_ca05_controle_git_perigoso_iter24_subagente(self):
        self.expect([(SUB, c) for c in GIT_SUB_24], 2, "oráculo iter24 GIT_SUB")


# ================================================================================================ CA-06 / CA-07
class LinkBase(unittest.TestCase):
    """Projeto com raiz lexical ≠ real, montado pelo próprio teste:

        <pai_real>/proj      (raiz REAL, conteúdo de um make_repo)
        <pai_real>/vizinho   (outro diretório, FORA do projeto)
        <elo_dir>/pai  ->  <pai_real>      (symlink criado aqui)
        raiz LEXICAL = <elo_dir>/pai/proj
        <raiz>/elo-fora  ->  <pai_real>/vizinho   (symlink interno que aponta para fora)
    """

    @classmethod
    def setUpClass(cls):
        cls.pai_real = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter30-pai-"))
        cls.elo_dir = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter30-elo-"))
        cls.real = os.path.join(cls.pai_real, "proj")
        cls.viz_real = os.path.join(cls.pai_real, "vizinho")
        os.makedirs(cls.real)
        os.makedirs(cls.viz_real)
        src = make_repo()
        try:
            for n in os.listdir(src):
                shutil.move(os.path.join(src, n), os.path.join(cls.real, n))
        finally:
            shutil.rmtree(src, ignore_errors=True)
        os.symlink(cls.pai_real, os.path.join(cls.elo_dir, "pai"))
        cls.lex = os.path.join(cls.elo_dir, "pai", "proj")
        cls.viz_lex = os.path.join(cls.elo_dir, "pai", "vizinho")
        os.symlink(cls.viz_real, os.path.join(cls.real, "elo-fora"))
        os.makedirs(os.path.join(cls.real, ".swarm", "knowledge"), exist_ok=True)
        with open(os.path.join(cls.real, NOTE), "w", encoding="utf-8") as f:
            f.write("a\n")   # existe para o Edit (old_string "a")
        if cls.lex == cls.real or os.path.realpath(cls.lex) != cls.real:
            raise RuntimeError("fixture: raiz lexical deveria diferir da real e resolver para ela")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.elo_dir, ignore_errors=True)
        shutil.rmtree(cls.pai_real, ignore_errors=True)

    def combos(self):
        """As 4 combinações (CLAUDE_PROJECT_DIR × forma do caminho)."""
        return [("raiz %s × caminho %s" % (pn, bn), pd, base) for pn, pd in (("lexical", self.lex), ("real", self.real))
                for bn, base in (("lexical", self.lex), ("real", self.real))]

    def check(self, results, code, label, must=(), must_not=()):
        bad = []
        for name, (got, out) in results:
            low = out.lower()
            miss = [m for m in must if m.lower() not in low] if code == 2 else []
            hit = [m for m in must_not if m.lower() in low]
            if got != code or miss or hit:
                bad.append("%s → %d (esperado %d)%s%s | %s" % (name, got, code, " sem %r" % miss if miss else "",
                                                              " com %r" % hit if hit else "", out[:220]))
        self.assertEqual(bad, [], "%s — %d de %d divergem:\n  %s" % (label, len(bad), len(results), "\n  ".join(bad)))


class TestCA06(LinkBase):
    def test_ca06_write_legitimo_nas_4_combinacoes(self):
        res = [(n, hook_write(pd, os.path.join(b, NOTE))) for n, pd, b in self.combos()]
        self.check(res, 0, "Write em %s sob symlink" % NOTE)

    def test_ca06_edit_legitimo_nas_4_combinacoes(self):
        res = [(n, hook_write(pd, os.path.join(b, NOTE), tool="Edit")) for n, pd, b in self.combos()]
        self.check(res, 0, "Edit em %s sob symlink" % NOTE)

    def test_ca06_bash_redirecionamento_nas_4_combinacoes(self):
        # cwd = base (lexical ou real); relativo e absoluto
        res = []
        for n, pd, b in self.combos():
            res.append(("%s, cwd %s, relativo" % (n, b == self.lex and "lexical" or "real"),
                        hook_bash(pd, "echo x > %s" % NOTE, cwd=b)))
            res.append(("%s, absoluto" % n, hook_bash(pd, "echo x > %s" % os.path.join(b, NOTE), cwd=pd)))
        self.check(res, 0, "Bash `echo x >` em %s sob symlink" % NOTE)

    def test_ca06_raiz_relativa_com_cwd_lexical(self):
        # raiz lexical e caminho relativo (resolvido pelo cwd lexical do payload)
        res = [("raiz lexical, Write relativo", hook_write(self.lex, NOTE, cwd=self.lex)),
               ("raiz lexical, Bash ./relativo", hook_bash(self.lex, "echo x > ./%s" % NOTE, cwd=self.lex))]
        self.check(res, 0, "caminho relativo com cwd lexical")

    def test_ca06_controle_raiz_real_caminho_real(self):
        res = [("Write real×real", hook_write(self.real, os.path.join(self.real, NOTE))),
               ("Bash real, cwd real", hook_bash(self.real, "echo x > %s" % NOTE, cwd=self.real))]
        self.check(res, 0, "controle: real × real já passa")


class TestCA07(LinkBase):
    FORA = "escrita fora do projeto"

    def test_ca07_controle_symlink_interno_para_fora_recusado(self):
        res = [(n, hook_write(pd, os.path.join(b, "elo-fora", "x.md"))) for n, pd, b in self.combos()]
        res += [(n + " (Bash)", hook_bash(pd, "echo x > elo-fora/x.md", cwd=b)) for n, pd, b in self.combos()]
        self.check(res, 2, "escrita por elo-fora/ (symlink interno para fora)", must=(self.FORA,))

    def test_ca07_controle_vizinho_sob_o_mesmo_symlink_recusado(self):
        res = []
        for n, pd, b in self.combos():
            viz = self.viz_lex if b == self.lex else self.viz_real
            res.append((n, hook_write(pd, os.path.join(viz, "x.md"))))
            res.append((n + " (Bash)", hook_bash(pd, "echo x > %s" % os.path.join(viz, "x.md"), cwd=pd)))
        self.check(res, 2, "escrita no vizinho (absoluto lexical/real)", must=(self.FORA,))

    def test_ca07_controle_ponto_ponto_recusado(self):
        res = []
        for n, pd, b in self.combos():
            res.append((n, hook_write(pd, os.path.join(b, "..", "vizinho", "x.md"))))
            res.append((n + " (via .swarm/../..)", hook_write(pd, os.path.join(b, ".swarm", "..", "..", "vizinho",
                                                                                "x.md"))))
            res.append((n + " (Bash)", hook_bash(pd, "echo x > ../vizinho/x.md", cwd=b)))
        self.check(res, 2, "escrita por '..' para fora", must=(self.FORA,))

    def test_ca07_principal_nao_escreve_produto_sob_symlink(self):
        # a regra de dono vale nas 4 combinações — o motivo é a regra de dono, não "fora do projeto"
        res = [(n, hook_write(pd, os.path.join(b, PRODUCT))) for n, pd, b in self.combos()]
        res += [(n + " (Bash)", hook_bash(pd, "echo x > %s" % PRODUCT, cwd=b)) for n, pd, b in self.combos()]
        self.check(res, 2, "principal escrevendo produto sob symlink", must=("não escreve produto",),
                   must_not=(self.FORA,))

    def test_ca07_controle_produto_raiz_real(self):
        res = [("Write real×real", hook_write(self.real, os.path.join(self.real, PRODUCT)))]
        self.check(res, 2, "controle: principal não escreve produto (real × real)", must=("não escreve produto",))


# ================================================================================================ CA-08
def _vt(s):
    return tuple(int(x) for x in str(s).strip().split("."))


def _read(*parts):
    with open(os.path.join(SKILL, *parts), encoding="utf-8") as f:
        return f.read()


def _bloco(txt, to):
    i = txt.find('to: "%s"' % to)
    if i < 0:
        return ""
    j = txt.find("\n  },", i)
    return txt[i:j if j > 0 else len(txt)]


class TestCA08(unittest.TestCase):
    def test_ca08_version_maior_que_0170(self):
        v = _read("VERSION").strip()
        self.assertGreater(_vt(v), OLD, "VERSION %s deveria ser > 0.17.0" % v)

    def test_ca08_catalogo_tem_entrada_0180_com_harness(self):
        txt = _read("references", "migrations.json5")
        tos = [m.group(1) for m in re.finditer(r'to:\s*"([\d.]+)"', txt)]
        novas = [t for t in tos if OLD < _vt(t) <= _vt(NEW)]
        self.assertEqual(novas, [NEW], "catálogo deveria ter exatamente uma entrada nova acima da 0.17.0 até a "
                                       "0.18.0, e ela é a 0.18.0: %s" % novas)
        kinds = re.findall(r'kind:\s*"([\w-]+)"', _bloco(txt, NEW))
        self.assertIn("harness", kinds, "a 0.18.0 precisa reinstalar o motor (ação harness): %s" % kinds)
        self.assertNotIn("scan", kinds, "a 0.18.0 não refaz análise/entrevista: %s" % kinds)

    def test_ca08_catalogo_version_igual_a_version(self):
        m = re.search(r'^\s*version:\s*"([\d.]+)"', _read("references", "migrations.json5"), re.M)
        self.assertIsNotNone(m, "catálogo sem `version:`")
        self.assertEqual(m.group(1), _read("VERSION").strip())

    def test_ca08_docs_upgrade_tem_secao_0180(self):
        secoes = re.findall(r"^## Migração [\d.]+", _read("docs", "09-upgrade.md"), re.M)
        self.assertIn("## Migração %s" % NEW, secoes, "docs/09-upgrade.md sem a seção; últimas: %s" % secoes[-3:])

    def test_ca08_controle_entrada_0170_intacta(self):
        kinds = re.findall(r'kind:\s*"([\w-]+)"', _bloco(_read("references", "migrations.json5"), "0.17.0"))
        self.assertEqual(kinds, ["harness", "emit"])


if __name__ == "__main__":
    unittest.main()
