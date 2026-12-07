"""iter31 (0.19.0) — instalador em português: binários, hook cs-guarda.sh, atalhos do make e reinstalação sobre alvo
antigo (um único conjunto, sem atalhos de nome antigo). Fixture: pessoa = "Ana"."""
import json
import os
import re
import subprocess
import unittest

import fixture
import hcore
import install
import nomes
import replace

NOVOS = ("cs-estado", "cs-memoria", "cs-sessao", "cs-rota", "cs-autonomo", "cs-pre-commit")
ANTIGOS = ("cs-state", "cs-mem", "cs-session", "cs-route", "cs-auto", "cs-precommit")
ALVOS_MK = ("proximo-passo", "quadro-de-trabalho", "criar-epico", "criar-sprint", "criar-feature", "criar-historia",
            "criar-tarefa", "planejar-item-na-sprint", "iniciar-sprint", "revisar-sprint", "fechar-sprint",
            "gerar-instrucao-da-tarefa", "despachar-tarefa", "verificar-tarefa", "revisar-tarefa", "aceitar-tarefa",
            "rejeitar-tarefa", "abster-se-da-tarefa", "salvar-sessao", "carregar-sessao", "buscar-na-memoria",
            "iniciar-autonomia", "status-autonomia", "rodar-autoteste", "validar-estado",
            "conferir-integridade-do-motor", "ajuda")


def hooks_de(root):
    with open(os.path.join(root, ".claude", "settings.json"), encoding="utf-8") as f:
        st = json.load(f)
    return [(ev, g.get("matcher"), h["command"]) for ev, gs in (st.get("hooks") or {}).items()
            for g in gs for h in g["hooks"]]


class TestInstaladorPt(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=False)
        self.res = install.install(self.root, git_hook=True, makefile=True, allow_outside=True)

    def tearDown(self):
        fixture.rm(self.root)

    def p(self, *a):
        return os.path.join(self.root, *a)

    def test_binarios_novos_e_nenhum_antigo(self):
        for b in NOVOS:
            self.assertTrue(os.access(self.p(".swarm", "motor", "comandos", b), os.X_OK), b)
        for b in ANTIGOS:
            self.assertFalse(os.path.lexists(self.p(".swarm", "motor", "comandos", b)), b)

    def test_motor_leva_nomes_e_o_manifesto_os_cobre(self):
        for fn in ("nomes.py", "nomes.json5"):
            self.assertTrue(os.path.isfile(self.p(".swarm", "motor", "harness", fn)), fn)
        man = hcore.read_any(self.p(".swarm", "motor", "harness", "MANIFEST.json5"))
        self.assertIn("nomes.py", man["files"])
        self.assertIn("nomes.json5", man["files"])

    def test_comando_instalado_roda_e_fala_portugues(self):
        p = subprocess.run([self.p(".swarm", "motor", "comandos", "cs-estado"), "--help"], cwd=self.root, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr.decode())
        self.assertIn("proximo", p.stdout.decode())

    def test_hook_cs_guarda_um_conjunto(self):
        self.assertTrue(os.path.isfile(self.p(".claude", "hooks", "cs-guarda.sh")))
        self.assertFalse(os.path.lexists(self.p(".claude", "hooks", "cs-guard.sh")))
        hs = hooks_de(self.root)
        self.assertTrue(hs)
        self.assertTrue(all("cs-guarda.sh" in c for _, _, c in hs), hs)
        self.assertEqual(len(hs), len(set(hs)))

    def test_pre_commit_aponta_o_nome_novo(self):
        self.assertIn("cs-pre-commit", os.readlink(self.p(".git", "hooks", "pre-commit")))

    def test_atalhos_do_make_sao_os_27_do_mapa(self):
        with open(self.p(".swarm", "motor", "atalhos.mk"), encoding="utf-8") as f:
            txt = f.read()
        got = set(re.findall(r"^([A-Za-z0-9][\w-]*):", txt, re.M)) - {"PHONY"}
        self.assertEqual(got, set(ALVOS_MK))
        self.assertEqual(len(ALVOS_MK), 27)
        self.assertEqual(sorted(self.res["make_targets"]), sorted(set(ALVOS_MK) - {"ajuda"}))
        for a in ANTIGOS:
            self.assertIsNone(re.search(r"(?<![\w-])%s(?![\w-])" % a, txt), a)
        for flag in nomes.flags_en_pt():
            self.assertIsNone(re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(flag), txt), flag)

    def test_mapa_do_install_bate_com_a_tabela_unica(self):
        tabela = nomes.tabela()["atalhos"]
        self.assertEqual(sorted(tabela.values()), sorted(ALVOS_MK))
        for nome, _cmd, _h in install.MAKE_TARGETS:
            self.assertIn(nome, tabela.values())

    def test_make_ajuda_lista_os_nomes_novos(self):
        p = subprocess.run(["make", "ajuda"], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("make proximo-passo", p.stdout.decode())

    def test_reinstalar_sobre_alvo_antigo_deixa_um_conjunto(self):
        # alvo "antigo": nomes e hook de antes da 0.19.0, hooks duplicados e elo do pre-commit no nome antigo
        bindir = self.p(".swarm", "motor", "comandos")
        for novo, antigo in zip(NOVOS, ("cs-state", "cs-mem", "cs-session", "cs-route", "cs-auto", "cs-precommit")):
            with open(os.path.join(bindir, novo), "rb") as f:
                data = f.read()
            with open(os.path.join(bindir, antigo), "wb") as f:
                f.write(data)
        hooks = self.p(".claude", "hooks")
        with open(os.path.join(hooks, "cs-guarda.sh"), "rb") as f:
            data = f.read()
        with open(os.path.join(hooks, "cs-guard.sh"), "wb") as f:
            f.write(data)
        sp = self.p(".claude", "settings.json")
        with open(sp, encoding="utf-8") as f:
            st = json.load(f)
        for ev, gs in st["hooks"].items():
            gs.extend(json.loads(json.dumps(gs).replace("cs-guarda.sh", "cs-guard.sh")))
        with open(sp, "w", encoding="utf-8") as f:
            json.dump(st, f)
        link = self.p(".git", "hooks", "pre-commit")
        os.remove(link)
        os.symlink(os.path.join("..", "..", ".swarm", "bin", "cs-precommit"), link)
        install.install(self.root, allow_outside=True)  # sem --git-hook: o elo antigo precisa ser reapontado
        for b in ANTIGOS:
            self.assertFalse(os.path.lexists(os.path.join(bindir, b)), b)
        for b in NOVOS:
            self.assertTrue(os.path.isfile(os.path.join(bindir, b)), b)
        self.assertFalse(os.path.lexists(os.path.join(hooks, "cs-guard.sh")))
        hs = hooks_de(self.root)
        self.assertTrue(all("cs-guarda.sh" in c for _, _, c in hs), hs)
        self.assertEqual(len(hs), len(set(hs)))
        self.assertTrue(os.path.exists(link), "elo do pre-commit pendurado")
        self.assertIn("cs-pre-commit", os.readlink(link))

    def test_reinstalar_sem_mudanca_nao_escreve(self):
        r = install.install(self.root, allow_outside=False)
        self.assertEqual(r["changes"], [])

    def test_dry_run_planeja_a_remocao_dos_antigos_sem_apagar(self):
        old = self.p(".claude", "hooks", "cs-guard.sh")
        with open(old, "w") as f:
            f.write("x")
        r = install.install(self.root, dry_run=True)
        self.assertIn(".claude/hooks/cs-guard.sh", r["changes"])
        self.assertTrue(os.path.exists(old))
        self.assertTrue(any(o["path"] == ".claude/hooks/cs-guard.sh" for o in r["outside"]))

    def test_validar_estado_chama_o_cs_estado_e_passa(self):
        with open(self.p(".swarm", "motor", "atalhos.mk"), encoding="utf-8") as f:
            txt = f.read()
        self.assertIn("validar-estado:\n\t@$(CS_BIN)/cs-estado validar --estrito --permitir-vazio", txt)
        p = subprocess.run(["make", "validar-estado"], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr.decode())
        self.assertIn("validate: OK", p.stdout.decode())

    def test_todos_os_atalhos_do_make_rodam_num_alvo_instalado(self):
        # alvo com variável obrigatória: o --help vai junto (só mostra a ajuda); os demais rodam de verdade
        env_mk = ["ID=TSK-001 --help", "FEAT=FEA-001 --help", "ARGS=--help", "Q=Ana"]
        for nome in ALVOS_MK:
            p = subprocess.run(["make", nome] + env_mk, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=300)
            err = p.stderr.decode()
            self.assertEqual(p.returncode, 0, "make %s → %s\n%s" % (nome, p.returncode, err))
            for ruim in ("unrecognized arguments", "invalid choice", "No such file", "not found"):
                self.assertNotIn(ruim, err, "make %s" % nome)


def _vira_alvo_018(root):
    """Simula o alvo instalado pela 0.18: settings.json chama SÓ o .claude/hooks/cs-guard.sh, que existe."""
    hooks = os.path.join(root, ".claude", "hooks")
    with open(os.path.join(hooks, "cs-guarda.sh"), "rb") as f:
        data = f.read().replace(b"cs-guarda", b"cs-guard")
    old = os.path.join(hooks, "cs-guard.sh")
    with open(old, "wb") as f:
        f.write(data)
    os.chmod(old, 0o755)
    os.remove(os.path.join(hooks, "cs-guarda.sh"))
    sp = os.path.join(root, ".claude", "settings.json")
    with open(sp, encoding="utf-8") as f:
        txt = f.read()
    with open(sp, "w", encoding="utf-8") as f:
        f.write(txt.replace("cs-guarda.sh", "cs-guard.sh"))
    return old


def _arquivos_chamados(root, settings_file="settings.json"):
    with open(os.path.join(root, ".claude", settings_file), encoding="utf-8") as f:
        st = json.load(f)
    out = set()
    for gs in (st.get("hooks") or {}).values():
        for g in gs:
            for h in g["hooks"]:
                rel = h["command"].split('"$CLAUDE_PROJECT_DIR"/', 1)[1].split(" ", 1)[0]
                out.add(rel)
    return out


class TestReinstalarSemSettingsFailClosed(unittest.TestCase):
    """RNF-02: reinstalar com --no-settings sobre a 0.18 não pode apagar o wrapper que os hooks ainda chamam."""

    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=False)
        install.install(self.root, allow_outside=True)
        self.old = _vira_alvo_018(self.root)

    def tearDown(self):
        fixture.rm(self.root)

    def test_no_settings_mantem_o_wrapper_chamado_e_avisa(self):
        r = install.install(self.root, settings=False, allow_outside=True)
        self.assertTrue(os.access(self.old, os.X_OK), "hook antigo apagado: guards desligados em silêncio")
        for rel in _arquivos_chamados(self.root):
            self.assertTrue(os.path.isfile(os.path.join(self.root, rel)), "settings chama %s inexistente" % rel)
        self.assertEqual(_arquivos_chamados(self.root), {".claude/hooks/cs-guard.sh"}, "um único conjunto ativo")
        self.assertTrue(any("cs-guard.sh mantido" in a and "--no-settings" in a for a in r["avisos"]), r["avisos"])
        self.assertNotIn(".claude/hooks/cs-guard.sh (removido)", r["changes"])

    def test_no_settings_o_hook_mantido_ainda_bloqueia_sem_motor(self):
        install.install(self.root, settings=False, allow_outside=True)
        eng = os.path.join(self.root, ".swarm", "motor", "harness", "guard.py")
        os.rename(eng, eng + ".fora")
        try:
            p = subprocess.run([self.old, "pre-write"], cwd=self.root, input=b"{}", stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, timeout=60)
        finally:
            os.rename(eng + ".fora", eng)
        self.assertEqual(p.returncode, 2)

    def test_dry_run_no_settings_nao_planeja_remover_e_avisa(self):
        r = install.install(self.root, settings=False, dry_run=True)
        self.assertNotIn(".claude/hooks/cs-guard.sh", r["changes"])
        self.assertTrue(r["avisos"])

    def test_com_settings_migra_e_remove(self):
        r = install.install(self.root, allow_outside=True)
        self.assertFalse(os.path.lexists(self.old))
        self.assertEqual(_arquivos_chamados(self.root), {".claude/hooks/cs-guarda.sh"})
        self.assertEqual(r["avisos"], [])

    def test_settings_local_citando_o_antigo_tambem_segura(self):
        install.install(self.root, allow_outside=True)  # settings.json migrado
        with open(os.path.join(self.root, ".claude", "hooks", "cs-guard.sh"), "w") as f:
            f.write("#!/bin/sh\nexit 2\n")
        cmd = '"$CLAUDE_PROJECT_DIR"/.claude/hooks/cs-guard.sh pre-bash'
        with open(os.path.join(self.root, ".claude", "settings.local.json"), "w", encoding="utf-8") as f:
            json.dump({"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": cmd}]}]}},
                      f)
        r = install.install(self.root, allow_outside=True)
        self.assertTrue(os.path.isfile(self.old))
        self.assertTrue(any("settings.local.json" in a for a in r["avisos"]), r["avisos"])


class TestEloDoUsuarioIntacto(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=False)

    def tearDown(self):
        fixture.rm(self.root)

    def test_elo_do_usuario_com_o_mesmo_basename_nao_e_repontado(self):
        os.makedirs(os.path.join(self.root, "tools"), exist_ok=True)
        user = os.path.join(self.root, "tools", "cs-precommit")
        with open(user, "w") as f:
            f.write("#!/bin/sh\necho Ana\n")
        os.chmod(user, 0o755)
        link = os.path.join(self.root, ".git", "hooks", "pre-commit")
        alvo = os.path.join("..", "..", "tools", "cs-precommit")
        os.symlink(alvo, link)
        r = install.install(self.root, allow_outside=True)
        self.assertEqual(os.readlink(link), alvo)
        self.assertNotIn(".git/hooks/pre-commit", r["changes"])
        d = install.install(self.root, dry_run=True)
        self.assertNotIn(".git/hooks/pre-commit", d["changes"])
        install.install(self.root, git_hook=True, allow_outside=True)  # elo existente do usuário: não é trocado
        self.assertEqual(os.readlink(link), alvo)

    def test_elo_antigo_do_harness_e_repontado(self):
        install.install(self.root, allow_outside=True)
        link = os.path.join(self.root, ".git", "hooks", "pre-commit")
        os.symlink(os.path.join("..", "..", ".swarm", "bin", "cs-precommit"), link)
        install.install(self.root, allow_outside=True)
        self.assertEqual(os.readlink(link), os.path.join("..", "..", ".swarm", "motor", "comandos", "cs-pre-commit"))
        self.assertTrue(os.path.exists(link))


class TestReplaceReconheceOsDoisNomes(unittest.TestCase):
    def test_hook_names(self):
        self.assertEqual(set(replace.HOOK_NAMES), {"cs-guarda.sh", "cs-guard.sh"})

    def test_foreign_hook_cmds_ignora_os_dois_nomes_do_harness(self):
        root = fixture.make_repo(with_state=False)
        try:
            os.makedirs(os.path.join(root, ".claude"), exist_ok=True)
            cmds = ["$D/.claude/hooks/cs-guard.sh pre-write", "$D/.claude/hooks/cs-guarda.sh pre-bash",
                    "$D/.claude/hooks/outro.sh x"]
            st = {"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": c}]} for c in cmds]}}
            with open(os.path.join(root, ".claude", "settings.json"), "w") as f:
                json.dump(st, f)
            got = [c for _ev, c in replace._foreign_hook_cmds(root)]
            self.assertEqual(got, ["$D/.claude/hooks/outro.sh x"])
        finally:
            fixture.rm(root)


if __name__ == "__main__":
    unittest.main()


class TestRemocaoAtestada(unittest.TestCase):
    """Reinstalar sobre alvo de antes da 0.19 apaga os nomes antigos: a remoção sai no atestado (null) e o
    pre-commit (`check-diff --staged`) não barra o commit do upgrade; arquivo antigo editado à mão continua barrado."""

    GUARD = os.path.join(fixture.ENGINE, "guard.py")

    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        self.addCleanup(fixture.rm, self.root)
        install.install(self.root, allow_outside=True)
        bindir = os.path.join(self.root, ".swarm", "motor", "comandos")
        for novo, antigo in zip(NOVOS, ANTIGOS):
            with open(os.path.join(bindir, novo), "rb") as f:
                data = f.read()
            with open(os.path.join(bindir, antigo), "wb") as f:
                f.write(data)
        _vira_alvo_018(self.root)
        fixture.git(self.root, "add", "-A")
        fixture.git(self.root, "commit", "-q", "--no-verify", "-m", "alvo 0.18")

    def check_diff(self):
        e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        e.pop("CLAUDE_PROJECT_DIR", None)
        p = subprocess.run(["python3", self.GUARD, "check-diff", "--root", self.root, "--staged"], cwd=self.root,
                           env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        return p.returncode, p.stdout.decode() + p.stderr.decode()

    def test_remocao_dos_antigos_atestada_libera_o_commit(self):
        res = install.install(self.root, allow_outside=True)
        self.assertIsNone(res.get("attest_problem"))
        for b in ANTIGOS:
            self.assertFalse(os.path.lexists(os.path.join(self.root, ".swarm", "motor", "comandos", b)), b)
        fixture.git(self.root, "add", "-A")
        code, out = self.check_diff()
        self.assertEqual(code, 0, out)
        self.assertNotIn("FORA:", out)

    def test_dry_run_nao_atesta_remocao(self):
        install.install(self.root, allow_outside=True, dry_run=True)
        files, _ = __import__("attest").load(self.root)
        for b in ANTIGOS:
            self.assertNotIn(".swarm/motor/comandos/" + b, files)
