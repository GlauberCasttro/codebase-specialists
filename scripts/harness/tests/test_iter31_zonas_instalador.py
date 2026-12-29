"""iter31 (0.19.0), task 10 — o instalador grava SÓ nas zonas da .swarm/ (CA-09 instalação, CA-11, CA-13):
motor/harness (com o brief-schema.json5), motor/comandos, motor/atalhos.mk; sem LEIA-ME.md nem docs/; raiz dos binários sem
CLAUDE_PROJECT_DIR; hook do git; Makefile opt-in; `git check-ignore` antes do plano (exit 3). Pessoa = "Ana"."""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

import fixture
import hcore
import install
import nomes
import replace

SCRIPTS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CS = os.path.join(SCRIPTS, "cs.py")
SKILL = os.path.dirname(SCRIPTS)
BINS = ("cs-estado", "cs-memoria", "cs-sessao", "cs-rota", "cs-autonomo", "cs-pre-commit")
COMANDOS = ".swarm/motor/comandos"
MOTOR = ".swarm/motor/harness"


def env_limpo():
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    e.pop("CLAUDE_PROJECT_DIR", None)
    return e


def run(argv, cwd, **kw):
    p = subprocess.run(argv, cwd=cwd, env=env_limpo(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180, **kw)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git_repo(com_git=True):
    root = fixture.make_repo(with_state=False)
    shutil.rmtree(os.path.join(root, ".swarm"))  # o fixture semeia a .swarm/: aqui o alvo nasce sem ela
    if com_git:
        subprocess.run(["git", "init", "-q"], cwd=root, check=False)
    else:
        shutil.rmtree(os.path.join(root, ".git"), ignore_errors=True)
    return root


def cs_install(root, *args):
    return run([sys.executable, CS, "--target", root, "harness", "install"] + list(args), root)


def escrever(root, rel, txt):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)


class Base(unittest.TestCase):
    def setUp(self):
        self.root = git_repo()
        self.addCleanup(fixture.rm, self.root)

    def p(self, *a):
        return os.path.join(self.root, *a)


class TestInstalaSoNasZonas(Base):
    def setUp(self):
        Base.setUp(self)
        self.res = install.install(self.root, git_hook=True, allow_outside=True)

    def test_motor_nas_zonas_e_nada_nos_lugares_antigos(self):
        for rel in ("guard.py", "config.json5", "MANIFEST.json5", "machines.json5", "routing.json5", "nomes.json5",
                    "mem.py", "state.py"):
            self.assertTrue(os.path.isfile(self.p(MOTOR, rel)), rel)
        for b in BINS:
            self.assertTrue(os.access(self.p(COMANDOS, b), os.X_OK), b)
        self.assertTrue(os.path.isfile(self.p(".swarm", "motor", "atalhos.mk")))
        for velho in (".swarm/harness", ".swarm/bin", "specialists.mk"):
            self.assertFalse(os.path.lexists(self.p(velho)), velho)

    def test_zonas_vem_do_mapa_unico(self):
        self.assertEqual(install.MOTOR_HARNESS, ".swarm/" + nomes.pasta_pt("harness"))
        self.assertEqual(install.MOTOR_COMANDOS, ".swarm/" + nomes.pasta_pt("bin"))
        self.assertEqual(hcore.zpath(self.root, "harness"), self.p(MOTOR))

    def test_leia_me_e_brief_schema(self):
        """D-92: sem LEIA-ME.md nem docs/; o brief-schema.json5 mora em motor/harness/."""
        self.assertFalse(os.path.lexists(self.p(".swarm", "LEIA-ME.md")))
        self.assertFalse(os.path.lexists(self.p(".swarm", "docs")))
        with open(os.path.join(SKILL, "references", "brief-schema.json5"), "rb") as f:
            origem = f.read()
        with open(self.p(".swarm", "motor", "harness", "brief-schema.json5"), "rb") as f:
            self.assertEqual(f.read(), origem)

    def test_manifesto_cobre_o_motor_instalado(self):
        man = hcore.read_any(self.p(MOTOR, "MANIFEST.json5"))
        for fn, sha in man["files"].items():
            with open(self.p(MOTOR, fn), "rb") as f:
                self.assertEqual(hcore.sha256_bytes(f.read()), sha, fn)

    def test_hook_do_claude_aponta_o_motor_novo(self):
        txt = open(self.p(".claude", "hooks", "cs-guarda.sh"), encoding="utf-8").read()
        self.assertIn(".swarm/motor/harness/guard.py", txt)
        self.assertNotIn(".swarm/harness/", txt)

    def test_adaptador_e_backups_nas_zonas(self):
        install.install(self.root, platforms=["cursor"], allow_outside=True)
        ad = open(self.p(MOTOR, "adaptadores", "cursor.md"), encoding="utf-8").read()
        self.assertIn(".swarm/motor/comandos/cs-estado", ad)
        self.assertNotIn(".swarm/bin", ad)
        escrever(self.root, ".claude/settings.json", json.dumps({"permissions": {"allow": ["Bash(ls)"]}}))
        install.install(self.root, allow_outside=True)
        copias = os.path.join(hcore.pasta_fabrica(self.root), "copias", "settings")  # D-103: pasta da fábrica
        self.assertTrue(any(n.startswith("settings.json.bak-") for n in os.listdir(copias)))
        self.assertFalse(os.path.exists(self.p(".swarm", "trabalho", "copias")))
        self.assertFalse(os.path.exists(self.p(".swarm", "backups")))

    def test_reinstalar_sem_mudanca_nao_escreve(self):
        self.assertEqual(install.install(self.root, git_hook=True, allow_outside=True)["changes"], [])


class TestRaizDosBinarios(Base):
    def setUp(self):
        Base.setUp(self)
        install.install(self.root, git_hook=True, allow_outside=True)

    def test_comandos_acham_a_raiz_sem_claude_project_dir(self):
        os.makedirs(self.p("src", "billing"), exist_ok=True)
        for cwd in (self.root, self.p("src", "billing")):
            code, out, err = run(["sh", self.p(COMANDOS, "cs-estado"), "quadro"], cwd)
            self.assertEqual(code, 0, err)
        code, out, err = run(["sh", self.p(COMANDOS, "cs-estado"), "criar", "epico", "--titulo", "Epico da Ana",
                              "--objetivo", "x"], self.p("src"))
        self.assertEqual(code, 0, out + err)
        m = re.search(r"criad[oa] (\S+) em (\S+)", out)
        self.assertTrue(m and m.group(2).startswith(".swarm/trabalho/") and os.path.exists(self.p(m.group(2))), out)
        aninhados = [d for d, _, _ in os.walk(self.p(".swarm")) if os.path.basename(d) == ".swarm" and d != self.p(".swarm")]
        self.assertEqual(aninhados, [], "estado gravado dentro da .swarm")

    def test_nenhum_template_fixa_o_caminho_antigo(self):
        for b in BINS:
            txt = open(self.p(COMANDOS, b), encoding="utf-8").read()
            self.assertNotIn(".swarm/bin", txt, b)
            if b != "cs-pre-commit":
                self.assertIn('"$HERE/../../.."', txt, b)

    def test_pre_commit_roda_pelo_elo_do_git(self):
        h = self.p(".git", "hooks", "pre-commit")
        self.assertEqual(os.readlink(h), os.path.join("..", "..", ".swarm", "motor", "comandos", "cs-pre-commit"))
        fixture.git(self.root, "add", "-A")
        code, out, err = run([h], self.root)
        self.assertEqual(code, 0, out + err)
        code, out, err = run([h], self.p("src") if os.path.isdir(self.p("src")) else self.root)
        self.assertEqual(code, 0, out + err)


class TestHookDoGit(Base):
    def alvo(self):
        return os.path.join("..", "..", ".swarm", "motor", "comandos", "cs-pre-commit")

    def test_elo_do_nome_antigo_e_repontado(self):
        install.install(self.root, allow_outside=True)
        h = self.p(".git", "hooks", "pre-commit")
        os.symlink(os.path.join("..", "..", ".swarm", "bin", "cs-precommit"), h)
        r = install.install(self.root, allow_outside=True)
        self.assertEqual(os.readlink(h), self.alvo())
        self.assertTrue(os.path.exists(h))
        self.assertIn(".git/hooks/pre-commit", r["changes"])

    def test_elo_pendurado_do_harness_na_pasta_antiga_e_recriado(self):
        install.install(self.root, allow_outside=True)
        h = self.p(".git", "hooks", "pre-commit")
        os.symlink(os.path.join("..", "..", ".swarm", "bin", "cs-pre-commit"), h)
        self.assertFalse(os.path.exists(h))
        install.install(self.root, allow_outside=True)
        self.assertEqual(os.readlink(h), self.alvo())
        self.assertTrue(os.path.exists(h))

    def test_elo_certo_nao_e_tocado_e_dry_run_nao_escreve(self):
        install.install(self.root, git_hook=True, allow_outside=True)
        h = self.p(".git", "hooks", "pre-commit")
        self.assertNotIn(".git/hooks/pre-commit", install.install(self.root, allow_outside=True)["changes"])
        os.remove(h)
        os.symlink(os.path.join("..", "..", ".swarm", "bin", "cs-pre-commit"), h)
        d = install.install(self.root, dry_run=True)
        self.assertIn(".git/hooks/pre-commit", d["changes"])
        self.assertEqual(os.readlink(h), os.path.join("..", "..", ".swarm", "bin", "cs-pre-commit"))

    def test_hook_do_usuario_nunca_e_sobrescrito(self):
        h = self.p(".git", "hooks", "pre-commit")
        escrever(self.root, ".git/hooks/pre-commit", "#!/bin/sh\necho Ana\n")
        install.install(self.root, git_hook=True, allow_outside=True)
        self.assertFalse(os.path.islink(h))
        self.assertIn("echo Ana", open(h).read())
        os.remove(h)
        os.makedirs(self.p("tools"), exist_ok=True)
        escrever(self.root, "tools/cs-pre-commit", "#!/bin/sh\nexit 0\n")
        alvo = os.path.join("..", "..", "tools", "cs-pre-commit")
        os.symlink(alvo, h)
        install.install(self.root, git_hook=True, allow_outside=True)
        self.assertEqual(os.readlink(h), alvo)


class TestMakefileOptIn(Base):
    def test_sem_a_flag_nao_ha_makefile_e_o_atalhos_mk_roda_direto(self):
        code, out, err = cs_install(self.root, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.assertFalse(os.path.exists(self.p("Makefile")))
        self.assertFalse(os.path.exists(self.p("specialists.mk")))
        code, out, err = run(["make", "-s", "-f", ".swarm/motor/atalhos.mk", "ajuda"], self.root)
        self.assertEqual(code, 0, err)
        self.assertIn("make proximo-passo", out)

    def test_com_a_flag_cria_o_makefile_com_o_include_da_zona(self):
        code, out, err = cs_install(self.root, "--include-emitted", "--makefile")
        self.assertEqual(code, 0, out + err)
        mk = open(self.p("Makefile"), encoding="utf-8").read()
        self.assertRegex(mk, r"(?m)^include \.swarm/motor/atalhos\.mk\s*$")
        code, out, err = run(["make", "-s", "quadro-de-trabalho"], self.root)
        self.assertEqual(code, 0, err)
        txt = open(self.p(".swarm", "motor", "atalhos.mk"), encoding="utf-8").read()
        self.assertIn("CS_BIN = .swarm/motor/comandos", txt)
        self.assertIn("python3 .swarm/motor/harness/selftest.py", txt)

    def test_dry_run_sem_a_flag_nao_lista_o_makefile(self):
        code, out, err = cs_install(self.root, "--dry-run")
        self.assertEqual(code, 0, out + err)
        self.assertNotRegex(out, r"(?m)^\s+(create|update)\s+Makefile")

    def test_bloco_existente_e_o_specialists_mk_antigo_sao_migrados(self):
        escrever(self.root, "Makefile", "build:\n\t@echo b\n\n%s\ninclude specialists.mk\n%s\n"
                 % (install.MK_BEGIN, install.MK_END))
        escrever(self.root, "specialists.mk", install.OLD_MK_HEADER + " (gerado)\nCS_BIN = .swarm/bin\n")
        install.install(self.root, allow_outside=True)  # sem --makefile: o bloco já era do harness
        mk = open(self.p("Makefile"), encoding="utf-8").read()
        self.assertIn("include .swarm/motor/atalhos.mk", mk)
        self.assertNotIn("include specialists.mk", mk)
        self.assertIn("build:", mk)
        self.assertFalse(os.path.exists(self.p("specialists.mk")))

    def test_specialists_mk_do_usuario_nao_e_apagado(self):
        escrever(self.root, "specialists.mk", "# da Ana\nana:\n\t@echo ana\n")
        install.install(self.root, allow_outside=True)
        self.assertIn("da Ana", open(self.p("specialists.mk")).read())

    def test_alvo_do_usuario_com_o_mesmo_nome_ganha_prefixo(self):
        escrever(self.root, "Makefile", "proximo-passo:\n\t@echo da-ana\n")
        install.install(self.root, makefile=True, allow_outside=True)
        txt = open(self.p(".swarm", "motor", "atalhos.mk"), encoding="utf-8").read()
        self.assertIn("\ncs-proximo-passo:", txt)


class TestGitignoreNaoEscondeOHarness(Base):
    def _git_com_regra(self, regra):
        escrever(self.root, ".gitignore", regra + "\n")

    def _recusa(self, regra, citar_caminho=".swarm/"):
        self._git_com_regra(regra)
        code, out, err = cs_install(self.root, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn(regra, err)
        self.assertIn(citar_caminho, err)
        self.assertFalse(os.path.exists(self.p(".swarm", "motor")), "a recusa escreveu")
        self.assertFalse(os.path.exists(self.p(".claude", "settings.json")), "a recusa escreveu")

    def test_swarm_ignorada_recusa_com_exit_3_citando_regra_e_caminho(self):
        self._recusa(".swarm/")

    def test_um_arquivo_ignorado_recusa(self):
        self._recusa("*.jsonl", "eventos.jsonl")

    def test_o_dry_run_tambem_recusa_sem_escrever(self):
        self._git_com_regra(".swarm/")
        code, out, err = cs_install(self.root, "--dry-run")
        self.assertEqual(code, 3, out + err)
        self.assertFalse(os.path.exists(self.p(".swarm")))

    def test_regra_que_casa_so_com_o_nome_antigo_da_pasta_nao_recusa(self):
        self._git_com_regra("[Bb]in/")  # o dotnet: a pasta de comandos já não se chama bin/
        code, out, err = cs_install(self.root, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_regra_inocua_nao_recusa(self):
        self._git_com_regra("*.log")
        code, out, err = cs_install(self.root, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_gitignore_interno_da_swarm_e_isento(self):
        escrever(self.root, ".swarm/.gitignore", "*.jsonl\ntemporario/\n")
        code, out, err = cs_install(self.root, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_regra_negada_nao_esconde(self):
        escrever(self.root, ".gitignore", "*.jsonl\n!.swarm/**/*.jsonl\n")
        # o `!` reabre os .jsonl da .swarm/: o check-ignore -v reporta a regra negada; ela não é um esconderijo
        code, out, err = cs_install(self.root, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_alvo_sem_git_nao_e_checado(self):
        sem = git_repo(com_git=False)
        self.addCleanup(fixture.rm, sem)
        escrever(sem, ".gitignore", ".swarm/\n")
        code, out, err = cs_install(sem, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_api_levanta_a_recusa_com_os_itens(self):
        self._git_com_regra("*.jsonl")
        with self.assertRaises(install.GitignoreRefused) as cm:
            install.install(self.root, allow_outside=True)
        self.assertTrue(any(regra == "*.jsonl" for _, regra, _ in cm.exception.itens))
        self.assertFalse(os.path.exists(self.p(".swarm")))


class TestGitignoreCiclo3(unittest.TestCase):
    """Ciclo 3 (achados do revisor): monorepo (alvo numa subpasta de um repositório), arquivos que JÁ existem na
    .swarm/ e zonas do mapa como candidatos, e o aviso do bloco gerenciado com --no-makefile."""

    def setUp(self):
        self.repo = git_repo()  # o repositório (com .git); o alvo é uma subpasta dele
        self.addCleanup(fixture.rm, self.repo)
        self.app = os.path.join(self.repo, "app")
        os.makedirs(self.app, exist_ok=True)

    def test_a_monorepo_regra_do_pai_recusa_citando_o_gitignore_do_pai(self):
        escrever(self.repo, ".gitignore", "app/.swarm/\n")
        self.assertFalse(os.path.lexists(os.path.join(self.app, ".git")))
        for extra in ([], ["--dry-run"]):
            code, out, err = cs_install(self.app, "--include-emitted", *extra)
            self.assertEqual(code, 3, (extra, out + err))
            self.assertIn("app/.swarm/", err)
            self.assertIn(os.path.join(os.path.basename(self.repo), ".gitignore"), err)
            self.assertIn(".swarm/", err)
            self.assertFalse(os.path.exists(os.path.join(self.app, ".swarm")), "a recusa escreveu")
            self.assertFalse(os.path.exists(os.path.join(self.app, ".claude")), "a recusa escreveu")

    def test_b_monorepo_sem_regra_que_case_instala(self):
        escrever(self.repo, ".gitignore", "*.log\nnode_modules/\n")
        code, out, err = cs_install(self.app, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(os.path.isdir(os.path.join(self.app, ".swarm", "motor")))

    def test_c_arquivo_existente_numa_zona_ignorada_recusa_a_reinstalacao(self):
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        escrever(self.repo, ".swarm/projeto/contexto/src.md", "# src da Ana\n")
        for regra, citar in (("contexto/", ".swarm/projeto/contexto/"), ("territorios/", "territorios/"),
                             ("fatos/", "fatos/"), ("src.md", ".swarm/projeto/contexto/src.md")):
            escrever(self.repo, ".gitignore", regra + "\n")
            code, out, err = cs_install(self.repo, "--include-emitted")
            self.assertEqual(code, 3, (regra, out + err))
            self.assertIn(regra, err)
            self.assertIn(citar, err)

    def test_c_candidatos_cobrem_cada_zona_do_mapa_e_os_arquivos_existentes(self):
        install.install(self.repo, allow_outside=True)
        escrever(self.repo, ".swarm/projeto/contexto/src.md", "x\n")
        cand = install._candidatos_gitignore(self.repo)
        self.assertIn(".swarm/projeto/contexto/src.md", cand)
        for pt in nomes.novos("pastas"):
            if pt.startswith(("trabalho/temporario", "trabalho/copias", "regeneracao")):  # zonas da fábrica (D-103)
                continue
            self.assertTrue(any(c == ".swarm/" + pt or c.startswith(".swarm/" + pt + "/") for c in cand), pt)
        self.assertFalse([c for c in cand if c.startswith((".swarm/trabalho/temporario/", ".swarm/trabalho/copias/",
                                                           ".swarm/regeneracao/", ".swarm/LEIA-ME.md"))])

    def test_d_regra_so_das_pastas_ignoraveis_nao_recusa(self):
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        # temporario/ e copias/ moram na pasta da fábrica (D-103): o que nelas há nunca entra no alvo nem na checagem
        escrever(self.repo, os.path.join(hcore.zpath(self.repo, "tmp"), "x.json"), "{}")
        escrever(self.repo, os.path.join(hcore.zpath(self.repo, "backups"), "settings", "settings.json.bak-1"), "{}")
        for regra in ("temporario/", "copias/", ".swarm/trabalho/temporario/\n.swarm/trabalho/copias/"):
            escrever(self.repo, ".gitignore", regra + "\n")
            code, out, err = cs_install(self.repo, "--include-emitted")
            self.assertEqual(code, 0, (regra, out + err))

    def test_e_no_makefile_com_bloco_gerenciado_atualiza_e_avisa(self):
        escrever(self.repo, "Makefile", "build:\n\t@echo b\n\n%s\ninclude specialists.mk\n%s\n"
                 % (install.MK_BEGIN, install.MK_END))
        antes = open(os.path.join(self.repo, "Makefile"), encoding="utf-8").read()
        # o dry-run avisa (no condicional: "seria atualizado") e não toca no Makefile
        code, out, err = cs_install(self.repo, "--include-emitted", "--no-makefile", "--dry-run")
        self.assertEqual(code, 0, out + err)
        self.assertRegex(err, r"AVISO: .*bloco gerenciado seria atualizado.*--no-makefile")
        self.assertNotIn("foi atualizado", err)
        self.assertEqual(open(os.path.join(self.repo, "Makefile"), encoding="utf-8").read(), antes)
        code, out, err = cs_install(self.repo, "--include-emitted", "--no-makefile")
        self.assertEqual(code, 0, out + err)
        mk = open(os.path.join(self.repo, "Makefile"), encoding="utf-8").read()
        self.assertIn("include .swarm/motor/atalhos.mk", mk)
        self.assertNotIn("include specialists.mk", mk)
        self.assertRegex(out + err, r"AVISO: .*bloco gerenciado.*--no-makefile")
        self.assertIn("foi atualizado", err)
        # um bloco já em dia não gera aviso (nada foi atualizado)
        code, out, err = cs_install(self.repo, "--include-emitted", "--no-makefile")
        self.assertEqual(code, 0, out + err)
        self.assertNotIn("bloco gerenciado", err)


def cs_install_env(root, extra_env, *args):
    e = env_limpo()
    e.update(extra_env)
    p = subprocess.run([sys.executable, CS, "--target", root, "harness", "install"] + list(args), cwd=root, env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


class TestGitignoreCiclo4(unittest.TestCase):
    """Ciclo 4 (revisão do ciclo 3): git em outro idioma, lixo de sistema/editor na .swarm/, só os `.gitignore` que o
    harness grava são isentos, e `.swarm` symlink recusa dizendo por quê."""

    ALEMAO = {"LC_ALL": "de_DE.UTF-8", "LANG": "de_DE.UTF-8", "LANGUAGE": "de"}

    def setUp(self):
        self.repo = git_repo()
        self.addCleanup(fixture.rm, self.repo)

    def p(self, *a):
        return os.path.join(self.repo, *a)

    # 1 — a decisão "não é repositório" não depende do idioma do git
    def test_1_git_em_alemao_alvo_sem_git_instala(self):
        sem = git_repo(com_git=False)
        self.addCleanup(fixture.rm, sem)
        escrever(sem, ".gitignore", ".swarm/\n")
        for env in (self.ALEMAO, {"LANGUAGE": "de"}, {"LC_ALL": "fr_FR.UTF-8", "LANGUAGE": "fr"}):
            code, out, err = cs_install_env(sem, env, "--include-emitted", "--dry-run")
            self.assertEqual(code, 0, (env, out + err))
        code, out, err = cs_install_env(sem, self.ALEMAO, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(os.path.isdir(os.path.join(sem, ".swarm", "motor")))

    def test_1_git_em_alemao_monorepo_continua_recusando(self):
        app = self.p("app")
        os.makedirs(app)
        escrever(self.repo, ".gitignore", "app/.swarm/\n")
        code, out, err = cs_install_env(app, self.ALEMAO, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn("app/.swarm/", err)
        self.assertFalse(os.path.exists(os.path.join(app, ".swarm")), "a recusa escreveu")

    # 2 — só conteúdo do harness (allowlist de extensões) entra como candidato
    def _instalado(self):
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_2_ds_store_ignorado_nao_recusa(self):
        self._instalado()
        escrever(self.repo, ".swarm/.DS_Store", "x")
        escrever(self.repo, ".swarm/projeto/.DS_Store", "x")
        escrever(self.repo, ".gitignore", ".DS_Store\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_2_swap_do_editor_ignorado_nao_recusa(self):
        self._instalado()
        escrever(self.repo, ".swarm/projeto/x.md.swp", "x")
        escrever(self.repo, ".swarm/projeto/y.md~", "x")
        escrever(self.repo, ".gitignore", "*.swp\n*~\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_2_conteudo_do_harness_continua_recusando(self):
        self._instalado()
        escrever(self.repo, ".swarm/projeto/contexto/src.md", "# src da Ana\n")
        escrever(self.repo, ".gitignore", "contexto/\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn(".swarm/projeto/contexto/", err)
        # um comando sem extensão em motor/comandos é conteúdo do harness
        escrever(self.repo, ".gitignore", "cs-estado\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn("comandos/cs-estado", err)

    def test_2_allowlist_unica_filtra_os_existentes(self):
        self._instalado()
        for rel in (".swarm/.DS_Store", ".swarm/projeto/x.md.swp", ".swarm/projeto/contexto/src.md",
                    ".swarm/regeneracao/evidencias/e.txt", ".swarm/projeto/conhecimento/DOMAIN_INVARIANTS.yaml"):
            escrever(self.repo, rel, "x")
        cand = install._candidatos_gitignore(self.repo)
        self.assertNotIn(".swarm/.DS_Store", cand)
        self.assertNotIn(".swarm/projeto/x.md.swp", cand)
        for rel in (".swarm/projeto/contexto/src.md", ".swarm/regeneracao/evidencias/e.txt",
                    ".swarm/projeto/conhecimento/DOMAIN_INVARIANTS.yaml", ".swarm/motor/comandos/cs-estado"):
            self.assertIn(rel, cand)
        self.assertIn(".md", install.EXTENSOES_DO_HARNESS)

    # 3 — só o `.gitignore` que o harness grava é isento
    def test_3_gitignore_do_usuario_dentro_da_swarm_recusa(self):
        self._instalado()
        escrever(self.repo, ".swarm/projeto/a.md", "# da Ana\n")
        escrever(self.repo, ".swarm/projeto/.gitignore", "*\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn(".swarm/projeto/.gitignore", err)
        with self.assertRaises(install.GitignoreRefused) as cm:  # a mensagem corta em 8 itens: o a.md, pela API
            install.checar_gitignore(self.repo)
        self.assertIn((".swarm/projeto/.gitignore:1", "*", ".swarm/projeto/a.md"), cm.exception.itens)

    # 4 — `.swarm` symlink: recusa dizendo a causa, sem escrever
    def test_4_swarm_symlink_recusa_dizendo_por_que(self):
        fora = fixture.make_repo(with_state=False)
        self.addCleanup(fixture.rm, fora)
        alvo = os.path.join(fora, "swarm-de-fora")
        os.makedirs(alvo)
        os.symlink(alvo, self.p(".swarm"))
        for extra in (["--dry-run"], []):
            code, out, err = cs_install(self.repo, "--include-emitted", *extra)
            self.assertEqual(code, 3, (extra, out + err))
            self.assertIn("symlink", err)
            self.assertNotIn("pathspec", err)
            self.assertEqual(os.listdir(alvo), [], "a recusa escreveu")
            self.assertFalse(os.path.exists(self.p(".claude")), "a recusa escreveu")


class TestGitignoreCiclo5(unittest.TestCase):
    """Ciclo 5 (revisão do ciclo 4): cópias e conflitos do emit e o índice da memória são temporários/cache (como
    `trabalho/copias`), e o git da checagem ignora GIT_DIR/GIT_WORK_TREE/... herdados do ambiente."""

    EMIT_BAK = ".swarm/regeneracao/emit/backups/CLAUDE/x.md.aa.bak"
    EMIT_DIFF = ".swarm/regeneracao/emit/backups/CLAUDE/x.md.aa.diff"
    EMIT_PROP = ".swarm/regeneracao/emit/conflicts/CLAUDE/x.md.proposed"
    EMIT_CDIFF = ".swarm/regeneracao/emit/conflicts/CLAUDE/x.md.diff"
    INDICE = ".swarm/trabalho/memoria/index/manifest.json"

    def setUp(self):
        self.repo = git_repo()
        self.addCleanup(fixture.rm, self.repo)
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def _com_copias_do_emit(self):
        for rel in (self.EMIT_BAK, self.EMIT_DIFF, self.EMIT_PROP, self.EMIT_CDIFF):
            escrever(self.repo, rel, "x")

    # finding 1 — `Backup*/` do VisualStudio.gitignore com core.ignorecase=true (padrão no macOS e no Windows)
    def test_1_backup_do_visual_studio_com_ignorecase_nao_recusa(self):
        subprocess.run(["git", "config", "core.ignorecase", "true"], cwd=self.repo, check=True)
        self._com_copias_do_emit()
        escrever(self.repo, ".gitignore", "Backup*/\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)

    def test_1_cada_regra_das_copias_do_emit_nao_recusa(self):
        self._com_copias_do_emit()
        for regra in ("*.bak", "*.diff", "*.proposed", "backups/", "conflicts/"):
            escrever(self.repo, ".gitignore", regra + "\n")
            code, out, err = cs_install(self.repo, "--include-emitted")
            self.assertEqual(code, 0, (regra, out + err))

    def test_1_copias_do_emit_nao_sao_candidatas_nem_extensao_do_harness(self):
        self._com_copias_do_emit()
        cand = install._candidatos_gitignore(self.repo)
        for rel in (self.EMIT_BAK, self.EMIT_DIFF, self.EMIT_PROP, self.EMIT_CDIFF):
            self.assertNotIn(rel, cand)
        for ext in (".bak", ".diff", ".proposed"):
            self.assertNotIn(ext, install.EXTENSOES_DO_HARNESS)

    def test_1_conteudo_do_harness_continua_recusando(self):
        self._com_copias_do_emit()
        escrever(self.repo, ".swarm/projeto/contexto/src.md", "# src da Ana\n")
        escrever(self.repo, ".gitignore", "contexto/\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn(".swarm/projeto/contexto/", err)
        # o conhecimento/ (fora das cópias do emit) continua checado; a regeneracao/ saiu do alvo (fábrica, D-103)
        escrever(self.repo, ".gitignore", "conhecimento/\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn(".swarm/projeto/conhecimento/", err)

    # finding 3 — o índice da memória é cache local (o sanitize o põe no .swarm/.gitignore)
    def test_3_indice_da_memoria_ignorado_nao_recusa(self):
        escrever(self.repo, self.INDICE, "{}")
        escrever(self.repo, ".gitignore", "index/\n")
        code, out, err = cs_install(self.repo, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.assertNotIn(self.INDICE, install._candidatos_gitignore(self.repo))

    def test_3_ignoraveis_derivam_do_sanitize_e_do_emit(self):
        if SCRIPTS not in sys.path:
            sys.path.append(SCRIPTS)
        from sanitize.core import GITIGNORE_ENTRIES
        from emit.apply import EMIT_DIR
        ign = install._zonas_ignoraveis()
        for e in GITIGNORE_ENTRIES:
            if "/" in e.rstrip("/"):
                self.assertIn(e.rstrip("/"), ign)
        emit = os.path.relpath(str(EMIT_DIR), hcore.STATE_DIR).replace(os.sep, "/")
        self.assertIn(emit + "/backups", ign)
        self.assertIn(emit + "/conflicts", ign)
        self.assertNotIn("__pycache__", ign)

    # finding 4 — GIT_DIR (e afins) herdado do ambiente não desliga nem desvia a checagem
    def test_4_git_dir_inexistente_no_ambiente_continua_recusando(self):
        escrever(self.repo, ".gitignore", ".swarm/\n")
        for var, val in (("GIT_DIR", os.path.join(self.repo, "nao-existe")),
                         ("GIT_WORK_TREE", os.path.join(self.repo, "nao-existe")),
                         ("GIT_CEILING_DIRECTORIES", self.repo)):
            code, out, err = cs_install_env(self.repo, {var: val}, "--include-emitted")
            self.assertEqual(code, 3, (var, out + err))
            self.assertIn(".swarm/", err)

    def test_4_git_dir_de_outro_repositorio_nao_desvia_a_checagem(self):
        outro = git_repo()
        self.addCleanup(fixture.rm, outro)
        escrever(self.repo, ".gitignore", ".swarm/\n")
        code, out, err = cs_install_env(self.repo, {"GIT_DIR": os.path.join(outro, ".git")}, "--include-emitted")
        self.assertEqual(code, 3, out + err)

    def test_4_git_env_remove_as_variaveis_de_repositorio(self):
        velho = dict(os.environ)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(velho)))
        for v in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CEILING_DIRECTORIES"):
            os.environ[v] = "/x"
        e = install._git_env()
        for v in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_CEILING_DIRECTORIES"):
            self.assertFalse(v in e, v)  # sem despejar o ambiente na falha
        self.assertEqual(e["LC_ALL"], "C")


class TestReplaceReconheceOLayoutNovo(Base):
    def test_swarm_novo_com_instance_json_nao_e_so_do_outro_harness(self):
        install.install(self.root, allow_outside=True)
        escrever(self.root, ".swarm/instance.json", json.dumps({"project": "v8"}))
        self.assertFalse(replace._swarm_is_foreign(self.root))

    def test_swarm_so_com_instance_json_e_do_outro_harness(self):
        escrever(self.root, ".swarm/instance.json", json.dumps({"project": "v8"}))
        self.assertTrue(replace._swarm_is_foreign(self.root))

    def test_so_o_projeto_execucao_ja_basta(self):
        escrever(self.root, ".swarm/instance.json", "{}")
        escrever(self.root, ".swarm/projeto/execucao.json5", "{}")
        self.assertFalse(replace._swarm_is_foreign(self.root))

    def test_backup_do_harness_anterior_vai_para_a_zona_de_copias(self):
        self.assertEqual(replace.BACKUP_REL, "fabrica:copias/harness-anterior")  # pasta da fábrica (D-103)
        escrever(self.root, ".swarm/instance.json", "{}")
        escrever(self.root, ".swarm/init/x.json", "{}")
        self.assertEqual(sorted(replace._swarm_entries(self.root)), [".swarm/init", ".swarm/instance.json"])
        escrever(self.root, ".swarm/trabalho/estado/x.json", "{}")
        self.assertNotIn(".swarm/trabalho", replace._swarm_entries(self.root))

    def test_a_recusa_do_harness_estranho_cita_a_zona_de_copias(self):
        escrever(self.root, ".swarm/instance.json", "{}")
        with self.assertRaises(install.ForeignHarness) as cm:
            install.install(self.root, allow_outside=True)
        self.assertIn("fabrica:copias/harness-anterior/", cm.exception.steps[0]["reason"])
        self.assertNotIn(".swarm/trabalho/copias", cm.exception.steps[0]["reason"])


# ------------------------------------------- D-85: alvo REAL da 0.18.0 (layout antigo) → o install recusa e aponta o upgrade
SHA_0180 = "4a69380"
LEGADO = hcore.LEGACY_STATE_DIR  # o nome legado vem da constante (test_swarm_dir: só na allowlist)
GIT_ID = {"GIT_AUTHOR_NAME": "Ana", "GIT_AUTHOR_EMAIL": "ana@x", "GIT_COMMITTER_NAME": "Ana",
          "GIT_COMMITTER_EMAIL": "ana@x"}
_REAL = {}


def _env_real():
    """Ambiente sem CS_*/GIT_*, mas COM a pasta da fábrica: sem ela o produto cairia em `~/.codebase-specialists`."""
    e = {k: v for k, v in os.environ.items()
         if not (k.startswith("CS_") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR")}
    if "CS_FABRICA_DIR" not in _REAL:
        import tempfile
        _REAL["CS_FABRICA_DIR"] = os.environ.get("CS_FABRICA_DIR") or tempfile.mkdtemp(prefix="cs-fab-real-")
    e["CS_FABRICA_DIR"] = _REAL["CS_FABRICA_DIR"]
    e.update(GIT_ID, PYTHONDONTWRITEBYTECODE="1")
    return e


def _ok(argv, cwd):
    p = subprocess.run(argv, cwd=cwd, env=_env_real(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
    if p.returncode != 0:
        raise AssertionError("%s → %d\n%s\n%s" % (" ".join(argv), p.returncode, p.stdout.decode()[-2000:],
                                                   p.stderr.decode()[-2000:]))
    return p.stdout.decode("utf-8", "replace")


def alvo_real_0180():
    """Alvo da Ana gerado pela skill 0.18.0 REAL (`git archive 4a69380` do repositório da skill, só leitura): init,
    harness install e emit da skill antiga, commitado. Sem o archive → FALHA (não skip). Montado 1 vez por processo."""
    import io
    import tarfile
    import tempfile
    if "alvo" in _REAL:
        return _REAL["alvo"]
    base = os.path.realpath(tempfile.mkdtemp(prefix="cs-d85-install-"))
    _REAL["dir"] = base
    here = os.path.dirname(os.path.abspath(__file__))
    top = subprocess.run(["git", "-C", here, "rev-parse", "--show-toplevel"], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE).stdout.decode().strip()
    p = subprocess.run(["git", "-C", top or here, "archive", "--format=tar", SHA_0180], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if p.returncode != 0 or not p.stdout:
        raise AssertionError("skill 0.18.0 indisponível (git archive %s): %s"
                             % (SHA_0180, p.stderr.decode("utf-8", "replace")))
    skill = os.path.join(base, "skill-0.18.0")
    os.makedirs(skill)
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
        if hasattr(tarfile, "data_filter"):
            tf.extractall(skill, filter="data")
        else:
            tf.extractall(skill)
    with open(os.path.join(skill, "VERSION"), encoding="utf-8") as fh:
        if fh.read().strip() != "0.18.0":
            raise AssertionError("skill extraída não é a 0.18.0")
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); sys.path.insert(0, %r);"
            "import fixture; print(fixture.make_repo())"
            % (os.path.join(skill, "scripts"), os.path.join(skill, "scripts", "emit", "tests")))
    out = _ok([sys.executable, "-c", code], base)
    root = os.path.join(base, "alvo")
    shutil.move(out.strip().splitlines()[-1], root)
    _ok(["git", "init", "-q"], root)
    cs_old = os.path.join(skill, "scripts", "cs.py")
    _ok([sys.executable, cs_old, "--target", root, "init", "--platforms", "claude-code"], root)
    _ok([sys.executable, cs_old, "--target", root, "harness", "install", "--include-emitted"], root)
    _ok([sys.executable, cs_old, "--target", root, "emit", "--include-emitted"], root)
    _ok(["git", "add", "-A"], root)
    _ok(["git", "commit", "-q", "--no-verify", "-m", "gerado pela skill 0.18.0"], root)
    _REAL["alvo"] = root
    return root


def tearDownModule():
    if "dir" in _REAL:
        shutil.rmtree(_REAL["dir"], True)


def arvore_sha(root):
    """sha da árvore inteira do alvo (fora .git): prova de "nada escrito". Conta ARQUIVOS (conteúdo), symlinks (alvo)
    e DIRETÓRIOS (inclusive vazios): um `mkdir` antes da recusa muda o sha (F5 da revisão D-85)."""
    import hashlib
    h = hashlib.sha256()
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != ".git")
        for x in ds:
            q = os.path.join(d, x)
            h.update(b"D:" + os.path.relpath(q, root).encode("utf-8") + b"\0")
            if os.path.islink(q):
                h.update(os.readlink(q).encode("utf-8") + b"\0")
        for f in sorted(fs):
            q = os.path.join(d, f)
            h.update(os.path.relpath(q, root).encode("utf-8") + b"\0")
            if os.path.islink(q):
                h.update(os.readlink(q).encode("utf-8") + b"\0")
            else:
                with open(q, "rb") as fh:
                    h.update(fh.read() + b"\0")
    return h.hexdigest()


class TestD85LayoutAntigoRecusa(unittest.TestCase):
    """D-85: num alvo cuja .swarm/ está no layout anterior à 0.19.0, `harness install` (e o --dry-run) recusa com exit
    3 ANTES de escrever, citando as entradas antigas e o `cs.py upgrade`. Alvo novo e alvo já migrado: como antes."""

    def clone(self, tag):
        src = alvo_real_0180()
        dst = os.path.join(os.path.dirname(src), "t-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        return dst

    def test_alvo_real_0180_recusa_sem_escrever(self):
        root = self.clone("recusa")
        self.assertTrue(os.path.isfile(os.path.join(root, ".swarm", "team.json5")), "fixture: não é o layout antigo")
        for extra in ((), ("--dry-run",), ("--include-emitted",), ("--include-emitted", "--git-hook")):
            antes = arvore_sha(root)
            rc, out, err = cs_install(root, *extra)
            self.assertEqual(rc, 3, (extra, out, err))
            self.assertIn("cs.py upgrade", err)
            self.assertIn("cs.py upgrade --apply", err)
            for velho in (".swarm/team.json5", ".swarm/harness/", ".swarm/state/"):
                self.assertIn(velho, err, extra)
            self.assertEqual(arvore_sha(root), antes, "o install escreveu no alvo antigo: %r" % (extra,))
        with self.assertRaises(install.LayoutAntigoRefused):
            install.install(root, dry_run=True)

    def test_legado_specialists_recusa_tambem_no_dry_run(self):
        root = git_repo()
        self.addCleanup(fixture.rm, root)
        escrever(root, LEGADO + "/team.json5", "{}\n")
        antes = arvore_sha(root)
        rc, out, err = cs_install(root, "--dry-run")
        self.assertEqual(rc, 3, out + err)
        self.assertIn(LEGADO + "/", err)
        self.assertIn("cs.py upgrade", err)
        self.assertEqual(arvore_sha(root), antes)

    def test_controle_alvo_novo_instala(self):
        root = git_repo()
        self.addCleanup(fixture.rm, root)
        rc, out, err = cs_install(root, "--include-emitted")
        self.assertEqual(rc, 0, out + err)
        self.assertTrue(os.path.isfile(os.path.join(root, MOTOR, "guard.py")))

    def test_controle_alvo_migrado_reinstala(self):
        root = self.clone("migrado")
        rc, out, err = run([sys.executable, CS, "--target", root, "upgrade", "--apply", "--include-emitted"], root)
        self.assertEqual(rc, 0, (out + err)[-4000:])
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "team.json5")))
        rc, out, err = cs_install(root, "--dry-run")
        self.assertEqual(rc, 0, out + err)
        rc, out, err = cs_install(root, "--include-emitted")
        self.assertEqual(rc, 0, out + err)
        self.assertTrue(os.path.isfile(os.path.join(root, MOTOR, "guard.py")))



def lista_dirs(root):
    """Diretórios do alvo (fora .git), relativos: o par explícito do sha de árvore."""
    out = []
    for d, ds, _fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != ".git")
        out += [os.path.relpath(os.path.join(d, x), root) for x in ds]
    return out


class TestD85ProvaDeNadaEscrito(unittest.TestCase):
    """F5: a prova de "nada escrito" vê DIRETÓRIO vazio (controle anti-vácuo do próprio helper)."""

    def test_mkdir_vazio_muda_o_sha(self):
        root = git_repo()
        self.addCleanup(fixture.rm, root)
        antes, dirs = arvore_sha(root), lista_dirs(root)
        os.makedirs(os.path.join(root, ".swarm", "projeto"))
        self.assertNotEqual(arvore_sha(root), antes)
        self.assertNotEqual(lista_dirs(root), dirs)


def cs(root, *args):
    return run([sys.executable, CS, "--target", root] + list(args), root)


class TestD85bPorteiro(unittest.TestCase):
    """D-85 ciclo 2 (F1/F2/F3): o porteiro ÚNICO do cs.py recusa QUALQUER subcomando (exceto `upgrade`) num alvo no
    layout antigo ANTES de escrever — inclusive `--replace-harness` com harness estranho, `init` e `scan`."""

    def clone_com_harness_estranho(self, tag):
        src = alvo_real_0180()
        dst = os.path.join(os.path.dirname(src), "t-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        escrever(dst, ".claude/kernel/k.md", "k\n")
        _ok(["git", "add", ".claude/kernel/k.md"], dst)
        _ok(["git", "commit", "-q", "--no-verify", "-m", "harness de terceiros"], dst)
        self.assertTrue(os.path.isfile(os.path.join(dst, ".swarm", "team.json5")), "fixture: não é o layout antigo")
        self.assertTrue(os.path.isdir(os.path.join(dst, ".swarm", "knowledge")), "fixture: sem .swarm/knowledge")
        return dst

    def recusa(self, root, *args):
        antes, dirs = arvore_sha(root), lista_dirs(root)
        rc, out, err = cs(root, *args)
        self.assertEqual(rc, 3, (args, out[-2000:], err[-2000:]))
        self.assertIn("cs.py upgrade", err, args)
        self.assertIn("cs.py upgrade --apply", err, args)
        self.assertIn(".swarm/team.json5", err, args)
        self.assertEqual(arvore_sha(root), antes, "escreveu no alvo antigo: %r\n%s" % (args, out[-1500:]))
        self.assertEqual(lista_dirs(root), dirs, args)
        return out, err

    def test_f1_replace_harness_recusa_antes_de_remover(self):
        root = self.clone_com_harness_estranho("f1")
        for args in (("harness", "install", "--replace-harness", "--include-emitted"),
                     ("harness", "install", "--include-emitted"),
                     ("harness", "install", "--replace-harness", "--include-emitted", "--dry-run")):
            out, err = self.recusa(root, *args)
            self.assertNotIn("substituído", out + err)
            self.assertNotIn("--replace-harness --include-emitted para substituir", err)   # o caminho é o upgrade
        self.assertTrue(os.path.isdir(os.path.join(root, ".swarm", "knowledge")))
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "trabalho", "copias", "harness-anterior")))
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "trabalho")))

    def test_f1_f2_init_recusa_sem_criar_execucao(self):
        root = self.clone_com_harness_estranho("f2")
        for args in (("init", "--platforms", "claude-code"),
                     ("init", "--platforms", "claude-code", "--replace-harness", "--include-emitted")):
            self.recusa(root, *args)
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "projeto", "execucao.json5")))
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "regeneracao")))
        self.assertTrue(os.path.isdir(os.path.join(root, ".swarm", "knowledge")))

    def test_f3_scan_e_stage_recusam(self):
        root = self.clone_com_harness_estranho("f3")
        self.recusa(root, "scan", "--no-exec")
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "projeto", "fatos")))
        self.recusa(root, "stage", "status")
        self.recusa(root, "emit", "--dry-run")
        self.recusa(root, "harness", "status")

    def test_upgrade_plano_segue_funcionando(self):
        root = self.clone_com_harness_estranho("plano")
        antes = arvore_sha(root)
        rc, out, err = cs(root, "upgrade")
        self.assertEqual(rc, 0, (out + err)[-3000:])
        self.assertIn("mover-para-zonas", out)
        self.assertNotIn("nada a fazer", out)
        self.assertEqual(arvore_sha(root), antes)

    def test_controle_alvo_nas_zonas_como_hoje(self):
        root = git_repo()
        self.addCleanup(fixture.rm, root)
        for args in (("init", "--platforms", "claude-code"), ("scan", "--no-exec"),
                     ("harness", "install", "--include-emitted"), ("harness", "install", "--dry-run")):
            rc, out, err = cs(root, *args)
            self.assertEqual(rc, 0, (args, out[-2000:], err[-2000:]))
        self.assertTrue(os.path.isfile(os.path.join(root, ".swarm", "projeto", "execucao.json5")))
        self.assertTrue(os.path.isdir(os.path.join(root, ".swarm", "projeto", "fatos")))
        self.assertTrue(os.path.isfile(os.path.join(root, MOTOR, "guard.py")))

    def test_controle_alvo_migrado_emite_e_instala(self):
        src = alvo_real_0180()
        root = os.path.join(os.path.dirname(src), "t-ctl-migrado")
        shutil.copytree(src, root, symlinks=True)
        self.addCleanup(shutil.rmtree, root, True)
        rc, out, err = cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, (out + err)[-4000:])
        for args in (("harness", "install", "--dry-run"), ("emit", "--dry-run"), ("stage", "status")):
            rc, out, err = cs(root, *args)
            self.assertEqual(rc, 0, (args, out[-2000:], err[-2000:]))


class TestD85bResiduoLegado(unittest.TestCase):
    """F4: resíduo do diretório legado num alvo cuja .swarm/ JÁ está nas zonas → a recusa continua (fail-closed), mas
    a mensagem diz que o upgrade não tem o que migrar e manda remover/mover à mão, citando o caminho (arquivo sem /)."""

    def migrado(self, tag):
        src = alvo_real_0180()
        root = os.path.join(os.path.dirname(src), "t-res-" + tag)
        shutil.copytree(src, root, symlinks=True)
        self.addCleanup(shutil.rmtree, root, True)
        rc, out, err = cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, (out + err)[-4000:])
        return root

    def test_residuo_dir_vazio_dir_com_conteudo_e_arquivo(self):
        root = self.migrado("tres")
        lg = os.path.join(root, LEGADO)
        for forma, rotulo in (("dir", LEGADO + "/"), ("vazio", LEGADO + "/"), ("arquivo", LEGADO)):
            if forma == "dir":
                escrever(root, LEGADO + "/notas.md", "resto\n")
            elif forma == "vazio":
                os.makedirs(lg)
            else:
                escrever(root, LEGADO, "resto\n")
            for args in (("harness", "install", "--dry-run"), ("emit", "--dry-run"), ("stage", "status")):
                antes, dirs = arvore_sha(root), lista_dirs(root)
                rc, out, err = cs(root, *args)
                self.assertEqual(rc, 3, (forma, args, out, err))
                self.assertIn(rotulo, err, (forma, args))
                if forma == "arquivo":
                    self.assertNotIn(LEGADO + "/", err, args)
                self.assertIn("não tem o que migrar", err, (forma, args))
                self.assertIn("à mão", err, (forma, args))
                self.assertNotIn("cs.py upgrade --apply", err, (forma, args))
                self.assertEqual(arvore_sha(root), antes)
                self.assertEqual(lista_dirs(root), dirs)
            rc, out, err = cs(root, "upgrade")                 # o upgrade, de fato, não tem o que migrar
            self.assertEqual(rc, 0, out + err)
            self.assertIn("nada a fazer", out)
            if os.path.isdir(lg) and not os.path.islink(lg):
                shutil.rmtree(lg)
            else:
                os.remove(lg)
        rc, out, err = cs(root, "harness", "install", "--dry-run")   # par: sem o resíduo, segue
        self.assertEqual(rc, 0, out + err)

    def test_controle_legado_de_verdade_mantem_a_mensagem_do_upgrade(self):
        root = git_repo()
        self.addCleanup(fixture.rm, root)
        escrever(root, LEGADO + "/run.json5", "{skill_version: \"0.5.0\"}\n")
        escrever(root, LEGADO + "/team.json5", "{}\n")
        rc, out, err = cs(root, "harness", "install", "--dry-run")
        self.assertEqual(rc, 3, out + err)
        self.assertIn("cs.py upgrade --apply", err)
        self.assertNotIn("não tem o que migrar", err)


if __name__ == "__main__":
    unittest.main()
