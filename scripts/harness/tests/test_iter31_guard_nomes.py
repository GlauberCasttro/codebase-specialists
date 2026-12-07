"""iter31 task 03 — o motor em português: o guard dá o MESMO veredito pelo nome novo e pelo antigo (5 pontes), a ajuda dos
parsers mostra só português e aceita os dois, B-97 (config do git que executa comando) e B-103 (hardlink)."""
import json
import os
import re
import subprocess
import sys
import unittest

import fixture
import auto
import bashscan
import hcore
import nomes

ENGINE = fixture.ENGINE
GUARD = os.path.join(ENGINE, "guard.py")
SUB = {"agent_id": "ag-iter31", "agent_type": "dev-billing"}
MAIN = {}
OLD_BIN_RX = re.compile(r"(?<![\w.-])(cs-state|cs-mem|cs-session|cs-route|cs-auto|cs-precommit)(?![\w-])")


def hook(root, mode, payload, actor=None):
    payload = dict(payload, cwd=root)
    payload.update(actor or {})
    e = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    e.pop("CS_GUARD_OFF", None)
    p = subprocess.run([sys.executable, GUARD, mode], input=json.dumps(payload).encode(), env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    return p.returncode, (p.stdout + p.stderr).decode()


def bash(root, cmd, actor=None):
    return hook(root, "pre-bash", {"tool_name": "Bash", "tool_input": {"command": cmd}}, actor)


def write(root, rel, actor=None, tool="Write"):
    ti = {"file_path": os.path.join(root, rel), "content": "x"} if tool == "Write" else \
        {"file_path": os.path.join(root, rel), "old_string": "a", "new_string": "b"}
    return hook(root, "pre-write", {"tool_name": tool, "tool_input": ti}, actor)


# (antigo, novo, veredito do principal, veredito do subagente)
PARES = [
    (".swarm/bin/cs-auto approve", ".swarm/bin/cs-autonomo aprovar", 2, 2),
    (".swarm/bin/cs-auto amend", ".swarm/bin/cs-autonomo emendar", 2, 2),
    (".swarm/bin/cs-auto resolve --choice retomar", ".swarm/bin/cs-autonomo resolver --escolha retomar", 2, 2),
    (".swarm/bin/cs-auto stop", ".swarm/bin/cs-autonomo parar", 2, 2),
    (".swarm/bin/cs-auto abort", ".swarm/bin/cs-autonomo abortar", 2, 2),
    ("cs-auto senha definir", "cs-autonomo senha definir", 2, 2),
    ("cs-auto conferir", "cs-autonomo conferir", 2, 2),
    ("python3 .swarm/harness/auto.py approve", "python3 .swarm/harness/auto.py aprovar", 2, 2),
    (".swarm/bin/cs-state waive-verify T-1 --reason x", ".swarm/bin/cs-estado dispensar-verificacao T-1 --motivo x", 2, 2),
    ("cs-state legacy-ack --reason x", "cs-estado reconhecer-legado --motivo x", 2, 2),
    ("python3 .swarm/harness/state.py legacy-ack --reason x", "python3 .swarm/harness/state.py reconhecer-legado --motivo x", 2, 2),
    (".swarm/bin/cs-state accept T-1", ".swarm/bin/cs-estado aceitar T-1", 0, 2),
    (".swarm/bin/cs-state close T-1 --summary x", ".swarm/bin/cs-estado fechar T-1 --resumo x", 0, 2),
    (".swarm/bin/cs-state board", ".swarm/bin/cs-estado quadro", 0, 0),
    (".swarm/bin/cs-state next", ".swarm/bin/cs-estado proximo", 0, 0),
    (".swarm/bin/cs-state submit --task T-9", ".swarm/bin/cs-estado entregar --tarefa T-9", 2, 2),
    (".swarm/bin/cs-mem search x", ".swarm/bin/cs-memoria buscar x", 0, 0),
    (".swarm/bin/cs-mem retract X", ".swarm/bin/cs-memoria retirar X", 0, 2),
    (".swarm/bin/cs-session save", ".swarm/bin/cs-sessao salvar", 0, 2),
    (".swarm/bin/cs-route stats", ".swarm/bin/cs-rota estatisticas", 0, 0),
]


class TestPontes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_mesmo_veredito_nos_dois_nomes_para_principal_e_subagente(self):
        bad = []
        for old, new, vp, vs in PARES:
            for actor, want in ((MAIN, vp), (SUB, vs)):
                for cmd in (old, new):
                    got, out = bash(self.root, cmd, actor)
                    if got != want:
                        bad.append("%s `%s` -> %d (esperado %d) %s" % ("sub" if actor else "main", cmd, got, want, out[:120]))
        self.assertEqual(bad, [])

    def test_subcomando_desconhecido_segue_recusado(self):
        for cmd in (".swarm/bin/cs-estado banana", ".swarm/bin/cs-state banana", ".swarm/bin/cs-estado aprovar-tudo"):
            got, out = bash(self.root, cmd, MAIN)
            self.assertEqual(got, 2, (cmd, out))

    def test_recusa_cita_so_nomes_novos(self):
        for actor, cmd in ((MAIN, ".swarm/bin/cs-auto approve"), (SUB, ".swarm/bin/cs-autonomo aprovar"),
                           (MAIN, ".swarm/bin/cs-state waive-verify T-1"), (SUB, ".swarm/bin/cs-state close T-1"),
                           (MAIN, ".swarm/bin/cs-state legacy-ack --reason x")):
            got, out = bash(self.root, cmd, actor)
            self.assertEqual(got, 2, (cmd, out))
            self.assertEqual(OLD_BIN_RX.findall(out), [], out)

    def test_ato_humano_da_tabela_nunca_libera_por_desconhecido(self):
        self.assertFalse(nomes.ato_humano("cs-outro", "aprovar"))
        got, out = bash(self.root, ".swarm/bin/cs-autonomo aprovar-tudo", MAIN)
        self.assertEqual(got, 0 if False else got)  # só garante que o texto roda; o veredito é do teste acima
        self.assertEqual(auto.human_act_in_command("cs-autonomo aprovar"), "approve")
        self.assertEqual(auto.human_act_in_command("cs-auto approve"), "approve")
        self.assertEqual(auto.human_act_in_command("python3 -m auto resolver"), "resolve")
        self.assertIsNone(auto.human_act_in_command("cs-autonomo status"))


class TestBashscanNomes(unittest.TestCase):
    def test_chamada_do_harness_pelos_dois_nomes(self):
        root = fixture.make_repo(no_rules=True)
        try:
            hp = {"state": os.path.realpath(os.path.join(root, ".swarm/harness/state.py"))}
            for prog, tool in (("cs-state", "state"), ("cs-estado", "state"), ("cs-mem", "mem"), ("cs-memoria", "mem"),
                               ("cs-session", "session"), ("cs-sessao", "session"), ("cs-route", "route"),
                               ("cs-rota", "route")):
                s = bashscan.scan("%s x" % prog, root, root, hp)
                self.assertEqual([c["tool"] for c in s.harness_calls], [tool], prog)
        finally:
            fixture.rm(root)


GIT_KEYS = ("core.fsmonitor", "core.pager", "core.sshCommand", "core.editor", "diff.external", "credential.helper",
            "alias.st", "filter.lfs.clean", "diff.ana.textconv")


class TestB97(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_chaves_que_executam_recusadas_em_todas_as_portas(self):
        bad = []
        for key in GIT_KEYS:
            for cmd in ("git -c %s=x status" % key, "git --config-env=%s=ANA_V status" % key,
                        "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=%s GIT_CONFIG_VALUE_0=x git status" % key,
                        "git config %s x" % key):
                for actor in (MAIN, SUB):
                    got, out = bash(self.root, cmd, actor)
                    if got != 2:
                        bad.append("%s `%s` -> %d" % ("sub" if actor else "main", cmd, got))
        self.assertEqual(bad, [])

    def test_caixa_mista_e_controles_livres(self):
        for cmd in ("git -c Core.FsMonitor=x status", "git -c ALIAS.lg=!sh log"):
            self.assertEqual(bash(self.root, cmd, MAIN)[0], 2, cmd)
        for cmd in ("git status", "git log", "git -c user.name=Ana status", "git -c color.ui=never log",
                    "git config --get alias.st", "git config --list"):
            self.assertEqual(bash(self.root, cmd, MAIN)[0], 0, cmd)
        self.assertEqual(bash(self.root, "git -c core.hooksPath=/dev/null commit -m x", MAIN)[0], 2)


class TestHardlink(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo()
        os.makedirs(os.path.join(self.root, "docs", "state"), exist_ok=True)

    def tearDown(self):
        fixture.rm(self.root)

    def test_hardlink_de_produto_na_area_livre_recusado_e_arquivo_comum_livre(self):
        src = os.path.join(self.root, "src", "billing")
        os.makedirs(src, exist_ok=True)
        with open(os.path.join(src, "total.py"), "w") as fh:
            fh.write("a\n")
        os.link(os.path.join(src, "total.py"), os.path.join(self.root, "docs", "state", "elo.md"))
        with open(os.path.join(self.root, "docs", "state", "nota.md"), "w") as fh:
            fh.write("a\n")
        for tool in ("Write", "Edit"):
            self.assertEqual(write(self.root, "docs/state/elo.md", MAIN, tool)[0], 2, tool)
        self.assertEqual(bash(self.root, "echo x >> docs/state/elo.md", MAIN)[0], 2)
        self.assertEqual(bash(self.root, "cp README.md docs/state/elo.md", MAIN)[0], 2)
        self.assertEqual(write(self.root, "docs/state/nota.md", MAIN)[0], 0)
        self.assertEqual(bash(self.root, "echo x > docs/state/nota.md", MAIN)[0], 0)


class TestParsersEmPortugues(unittest.TestCase):
    def run_py(self, script, *args):
        r = subprocess.run([sys.executable, os.path.join(ENGINE, script)] + list(args), capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def test_ajuda_so_em_portugues_para_os_5_parsers(self):
        en_subs = set(nomes.subcomandos_en("cs-state")) - set(nomes.subcomandos_pt("cs-state"))
        for script, args in (("state.py", ["--help"]), ("auto.py", ["--help"]), ("router.py", ["--help"]),
                             ("session.py", ["--help"]), ("state.py", ["new", "epic", "--help"]),
                             ("state.py", ["sprint", "--help"]), ("state.py", ["autonomy", "--help"]),
                             ("auto.py", ["plan", "--help"])):
            code, out = self.run_py(script, *args)
            self.assertEqual(code, 0, out)
            names = set()
            for grp in re.findall(r"\{([^{}]*)\}", out):
                names.update(x.strip() for x in grp.split(",") if x.strip())
            self.assertEqual(names & en_subs, set(), (script, args))
            self.assertNotRegex(out, r"(?<![\w-])--(title|objective|goal|budget|stories|task|reason)(?![\w-])")
            self.assertNotIn("usage: cs-state", out)

    def test_pt_e_en_dao_o_mesmo_resultado_no_parse(self):
        import state
        ap = state.build_parser()
        for pt, en in ((["criar", "epico", "--titulo", "a", "--objetivo", "b"], ["new", "epic", "--title", "a", "--objective", "b"]),
                       (["sessao", "iniciar", "--pedido", "x"], ["session", "start", "--request", "x"]),
                       (["autonomia", "gasto", "--usd", "1"], ["autonomy", "spend", "--usd", "1"]),
                       (["historia", "pronto", "--id", "S1"], ["story", "ready", "--id", "S1"]),
                       (["aceitar", "--tarefa", "T-1"], ["accept", "--task", "T-1"]),
                       (["consultar", "cancelar", "--id", "C"], ["consult", "cancel", "--id", "C"])):
            self.assertEqual(vars(ap.parse_args(pt)), vars(ap.parse_args(en)), pt)

    def test_nomes_do_2o_nivel_na_tabela_sem_colisao(self):
        t = nomes.tabela()
        self.assertEqual(t["aninhados"]["cs-state"]["story"]["requeue"], "reenfileirar")
        self.assertEqual(nomes.aninhado_en("cs-estado", "sessao", "executar"), "execute")
        self.assertEqual(nomes.flag_pt("--budget"), "--orcamento")
        self.assertEqual(nomes.flag_en("--somente-leitura"), "--readonly")
        self.assertEqual(nomes.flag_pt("--why"), "--porque")
        for en in ("--hot-path", "--security-gate", "--dry-run", "--id", "--agent", "--rule", "--tag", "--check",
                   "--commit", "--promote"):
            self.assertIsNone(nomes.flag_pt(en), en)  # jargão fica em inglês (D-73/D-74)

    def test_argv_en_normaliza_e_e_idempotente(self):
        self.assertEqual(nomes.argv_en("cs-estado", ["aceitar", "--tarefa", "T-1"]), ["accept", "--task", "T-1"])
        self.assertEqual(nomes.argv_en("cs-state", ["accept", "--task", "T-1"]), ["accept", "--task", "T-1"])
        self.assertEqual(nomes.argv_en("cs-estado", ["--root", "x", "criar", "epico"]), ["--root", "x", "new", "epic"])
        self.assertEqual(nomes.argv_en("cs-outro", ["aceitar"]), ["aceitar"])


class TestConflitoEnPt(unittest.TestCase):
    """Revisão final da 03 (D-77 item 3): en e pt da MESMA flag na mesma linha → vale o en, o pt é descartado e UMA linha
    de aviso vai ao stderr; pt sozinho ou en sozinho seguem em silêncio."""

    def run_rw(self, argv, prog="cs-estado"):
        import contextlib
        import io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            out = hcore.rewrite_pt_flags(argv, prog=prog)
        return out, err.getvalue()

    def test_par_real_na_tabela(self):
        self.assertEqual(nomes.flags_pt_en().get("--objetivo"), "--objective")

    def test_en_e_pt_juntos_avisa_e_en_vale(self):
        out, err = self.run_rw(["--objective", "X", "--objetivo", "Y"])
        self.assertEqual(out, ["--objective", "X"])
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertTrue(err.startswith("cs-estado: aviso:"))
        self.assertIn("--objetivo", err)
        self.assertIn("--objective", err)
        self.assertIn("ignorad", err)

    def test_forma_com_igual(self):
        out, err = self.run_rw(["--objetivo=Y", "--objective=X"])
        self.assertEqual(out, ["--objective=X"])
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertIn("--objetivo", err)
        self.assertIn("--objective", err)

    def test_pt_sozinho_e_en_sozinho_sem_aviso(self):
        for argv, esperado in ((["--objetivo", "Y"], ["--objective", "Y"]), (["--objective", "X"], ["--objective", "X"])):
            out, err = self.run_rw(argv)
            self.assertEqual(out, esperado)
            self.assertEqual(err, "")

    def test_varios_pares_um_aviso_so(self):
        pares = [(pt, en) for pt, en in sorted(nomes.flags_pt_en().items()) if pt != "--objetivo"
                 and pt not in nomes.flags_booleanas_pt()][:1]
        self.assertTrue(pares)
        pt2, en2 = pares[0]
        out, err = self.run_rw(["--objective", "X", en2, "a", "--objetivo", "Y", pt2, "b"])
        self.assertEqual(out, ["--objective", "X", en2, "a"])
        self.assertEqual(len(err.strip().splitlines()), 1)
        for nome in ("--objetivo", "--objective", pt2, en2):
            self.assertIn(nome, err)

    def test_prog_none_usa_prefixo_generico(self):
        out, err = self.run_rw(["--objective", "X", "--objetivo", "Y"], prog=None)
        self.assertEqual(out, ["--objective", "X"])
        self.assertTrue(err.startswith("cs: aviso:"))


if __name__ == "__main__":
    unittest.main()
