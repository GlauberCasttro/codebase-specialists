"""iter35, task 08 (CA-01, CA-05) — o install e o replace gravam SÓ a árvore canônica da `.swarm/` (D-92, D-103):
sem LEIA-ME.md nem docs/; brief-schema.json5 em motor/harness/; backups na pasta da fábrica; o mem.py novo e o
nomes.json5 novo instalados juntos; o veredito protegido (aprovacoes/) nunca é apagado. Pessoa = "Ana"."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import fixture
import hcore
import install
import nomes

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(HERE))
CS = os.path.join(SCRIPTS, "cs.py")
SD = ".swarm"
ARVORE = {"motor", ".engine", "projeto", "trabalho"}


def escrever(root, rel, txt):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(txt)


def cs(root, *args):
    e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    e.pop("CLAUDE_PROJECT_DIR", None)
    p = subprocess.run([sys.executable, CS, "--target", root] + list(args), cwd=root, env=e,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


class Base(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        shutil.rmtree(os.path.join(self.root, SD), ignore_errors=True)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=False)
        self.addCleanup(fixture.rm, self.root)

    def p(self, *a):
        return os.path.join(self.root, *a)


class TestInstallSoArvore(Base):
    def test_ca01_install_nao_escreve_leia_me_nem_docs(self):
        install.install(self.root, allow_outside=True)
        for fora in ("LEIA-ME.md", "docs", "regeneracao", "fonte"):
            self.assertFalse(os.path.lexists(self.p(SD, fora)), fora)
        self.assertTrue(set(os.listdir(self.p(SD))) <= ARVORE, os.listdir(self.p(SD)))

    def test_ca01_brief_schema_em_motor_harness(self):
        install.install(self.root, allow_outside=True)
        self.assertTrue(os.path.isfile(self.p(SD, "motor", "harness", "brief-schema.json5")))

    def test_ca05_reinstalar_nao_recria_zona_fora_da_arvore(self):
        install.install(self.root, allow_outside=True)
        install.install(self.root, platforms=["cursor"], makefile=True, allow_outside=True)
        for fora in ("LEIA-ME.md", "docs", "regeneracao", "fonte"):
            self.assertFalse(os.path.lexists(self.p(SD, fora)), fora)
        self.assertFalse(os.path.lexists(self.p(SD, "trabalho", "copias")))
        self.assertFalse(os.path.lexists(self.p(SD, "trabalho", "temporario")))

    def test_backup_do_settings_vai_para_a_pasta_da_fabrica(self):
        escrever(self.root, ".claude/settings.json", '{"permissions": {"allow": ["Bash(ls)"]}}')
        install.install(self.root, allow_outside=True)
        bak = os.path.join(hcore.pasta_fabrica(self.root), "copias", "settings")
        self.assertTrue(any(n.startswith("settings.json.bak-") for n in os.listdir(bak)))
        self.assertFalse(os.path.lexists(self.p(SD, "trabalho", "copias")))

    def test_mem_e_nomes_instalados_juntos(self):
        install.install(self.root, allow_outside=True)
        motor = self.p(SD, "motor", "harness")
        for fn, origem in (("mem.py", os.path.join(SCRIPTS, "memory", "mem.py")),
                           ("nomes.json5", os.path.join(SCRIPTS, "harness", "engine", "nomes.json5"))):
            with open(os.path.join(motor, fn), "rb") as a, open(origem, "rb") as b:
                self.assertEqual(a.read(), b.read(), fn)
        self.assertEqual(nomes.pasta_pt("facts/inventory.json5"), "projeto/conhecimento/inventario.json5")

    def test_reinstalar_preserva_o_veredito_protegido(self):
        install.install(self.root, allow_outside=True)
        escrever(self.root, SD + "/projeto/aprovacoes/veredito.md", "# veredito da Ana\n")
        install.install(self.root, platforms=["cursor"], makefile=True, allow_outside=True)
        with open(self.p(SD, "projeto", "aprovacoes", "veredito.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "# veredito da Ana\n")

    def test_candidatos_do_gitignore_sem_o_que_saiu_do_alvo(self):
        install.install(self.root, allow_outside=True)
        cand = install._candidatos_gitignore(self.root)
        self.assertNotIn(".swarm/LEIA-ME.md", cand)
        self.assertFalse([c for c in cand if c.startswith((".swarm/regeneracao/", ".swarm/fonte/",
                                                           ".swarm/trabalho/copias/", ".swarm/docs/"))])
        self.assertIn(".swarm/motor/harness/brief-schema.json5", cand)


class TestReplaceNaFabrica(Base):
    def test_replace_grava_o_backup_na_pasta_da_fabrica(self):
        escrever(self.root, SD + "/instance.json", "{}")
        escrever(self.root, ".claude/kernel/k.md", "k da Ana\n")
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertEqual(code, 0, out + err)
        bk = os.path.join(hcore.pasta_fabrica(self.root), "copias", "harness-anterior")
        self.assertTrue(os.path.isfile(os.path.join(bk, SD, "instance.json")))
        self.assertTrue(os.path.isfile(os.path.join(bk, "MANIFEST.json")))
        self.assertFalse(os.path.lexists(self.p(SD, "trabalho", "copias")))
        self.assertFalse(os.path.lexists(self.p(SD, "LEIA-ME.md")))
        self.assertFalse(os.path.lexists(self.p(SD, "docs")))
        self.assertTrue(set(os.listdir(self.p(SD))) <= ARVORE, os.listdir(self.p(SD)))

    def test_replace_nao_apaga_o_veredito_protegido(self):
        escrever(self.root, SD + "/instance.json", "{}")
        escrever(self.root, ".claude/kernel/k.md", "k\n")
        escrever(self.root, SD + "/projeto/aprovacoes/veredito.md", "# veredito da Ana\n")
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertEqual(code, 0, out + err)
        with open(self.p(SD, "projeto", "aprovacoes", "veredito.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "# veredito da Ana\n")


def sha(path):
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class TestReplaceTravas(Base):
    """Ciclo 2 da task 08: o backup passa pela trava da fábrica; ambiente sem raiz absoluta é exit 3 sem traceback;
    o que o replace poupa no alvo também vai (copiado) para o backup."""

    def estranho(self):
        escrever(self.root, SD + "/instance.json", "{}")
        escrever(self.root, ".claude/kernel/k.md", "k da Ana\n")

    def assert_estranho_intacto(self):
        self.assertTrue(os.path.isfile(self.p(SD, "instance.json")))
        self.assertTrue(os.path.isfile(self.p(".claude", "kernel", "k.md")))

    def test_copias_symlink_para_fora_recusa_sem_escrever_fora(self):
        self.estranho()
        fora = fixture.make_repo(with_state=False)
        self.addCleanup(fixture.rm, fora)
        antes = sorted(os.listdir(fora))
        fab = hcore.pasta_fabrica(self.root)
        os.makedirs(fab, exist_ok=True)
        os.symlink(fora, os.path.join(fab, "copias"))
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertNotEqual(code, 0, out + err)
        self.assertNotIn("Traceback", err)
        self.assertIn("symlink", err)
        self.assertEqual(sorted(os.listdir(fora)), antes)
        self.assert_estranho_intacto()

    def test_harness_anterior_symlink_para_fora_recusa(self):
        self.estranho()
        fora = tempfile.mkdtemp(prefix="cs-fora-")   # vazio: o backup cairia direto nele
        self.addCleanup(fixture.rm, fora)
        antes = sorted(os.listdir(fora))
        copias = os.path.join(hcore.pasta_fabrica(self.root), "copias")
        os.makedirs(copias, exist_ok=True)
        os.symlink(fora, os.path.join(copias, "harness-anterior"))
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertNotEqual(code, 0, out + err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(sorted(os.listdir(fora)), antes)
        self.assert_estranho_intacto()

    def test_fabrica_relativa_com_harness_estranho_sai_3_sem_traceback(self):
        self.estranho()
        for extra in ([], ["--replace-harness", "--include-emitted"]):
            e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", CS_FABRICA_DIR="rel/ativo")
            e.pop("CLAUDE_PROJECT_DIR", None)
            p = subprocess.run([sys.executable, CS, "--target", self.root, "harness", "install"] + extra,
                               cwd=self.root, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
            err = p.stderr.decode("utf-8", "replace")
            self.assertEqual(p.returncode, 3, err)
            self.assertNotIn("Traceback", err)
            self.assertIn("CS_FABRICA_DIR", err)
            self.assertFalse(os.path.lexists(self.p("rel")))
            self.assert_estranho_intacto()

    def test_o_que_o_replace_poupa_tambem_vai_para_o_backup(self):
        escrever(self.root, SD + "/instance.json", "{}")
        poupados = (SD + "/projeto/estranho.md", SD + "/motor/outro.txt", SD + "/.engine/x.json")
        for i, rel in enumerate(poupados):
            escrever(self.root, rel, "conteúdo %d da Ana\n" % i)
        escrever(self.root, SD + "/projeto/aprovacoes/veredito.md", "# veredito da Ana\n")
        shas = {rel: sha(self.p(rel)) for rel in poupados}
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertEqual(code, 0, out + err)
        bk = os.path.join(hcore.pasta_fabrica(self.root), "copias", "harness-anterior")
        for rel in poupados:
            self.assertTrue(os.path.isfile(self.p(rel)), rel)
            self.assertEqual(sha(os.path.join(bk, rel)), shas[rel], rel)
        self.assertTrue(os.path.isfile(os.path.join(bk, SD, "projeto", "aprovacoes", "veredito.md")))
        with open(self.p(SD, "projeto", "aprovacoes", "veredito.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "# veredito da Ana\n")
        import json
        with open(os.path.join(bk, "MANIFEST.json"), encoding="utf-8") as f:
            man = json.load(f)
        nomes_ = {x["path"]: x.get("sha256") for x in man["files"]}
        for rel in poupados:
            self.assertEqual(nomes_.get(rel), shas[rel], rel)


class TestReplaceMensagemPortatil(Base):
    """Reabertura da 08 pelo QA: o aviso de onde o backup foi guardado usa o rótulo portátil `fabrica:` — a linha do
    backup na saída não traz o caminho da máquina (nome do alvo + hash) e é idêntica entre dois alvos."""

    def estranho(self, root):
        escrever(root, SD + "/instance.json", "{}")
        escrever(root, ".claude/kernel/k.md", "k da Ana\n")

    @staticmethod
    def linhas_backup(txt):
        return [ln for ln in txt.splitlines() if "backup fiel" in ln or "backup de " in ln]   # onde foi guardado

    def test_dois_alvos_com_nomes_diferentes_linha_do_backup_identica(self):
        outro = fixture.make_repo(with_state=False)
        self.addCleanup(fixture.rm, outro)
        shutil.rmtree(os.path.join(outro, SD), ignore_errors=True)
        subprocess.run(["git", "init", "-q"], cwd=outro, check=False)
        self.assertNotEqual(os.path.basename(self.root), os.path.basename(outro))
        saidas = []
        for root in (self.root, outro):
            self.estranho(root)
            code, out, err = cs(root, "harness", "install")              # plano (recusado, nada escrito)
            self.assertNotEqual(code, 0, out + err)
            plano = self.linhas_backup(err)
            code, out, err = cs(root, "harness", "install", "--replace-harness", "--include-emitted")
            self.assertEqual(code, 0, out + err)
            feito = self.linhas_backup(out)
            self.assertTrue(plano and feito, out + err)
            for ln in plano + feito:
                self.assertIn("fabrica:copias/harness-anterior/", ln)
                self.assertNotIn(hcore.pasta_fabrica(root), ln)
                self.assertNotIn(os.path.basename(root), ln)
            saidas.append((plano, feito))
        self.assertEqual(saidas[0], saidas[1])

    def test_irmao_com_timestamp_tem_rotulo_portatil(self):
        self.estranho(self.root)
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.estranho(self.root)                                         # o harness estranho volta
        code, out, err = cs(self.root, "harness", "install", "--replace-harness", "--include-emitted")
        self.assertEqual(code, 0, out + err)
        feito = self.linhas_backup(out)
        self.assertTrue(feito, out)
        import re
        self.assertRegex(feito[0], r"fabrica:copias/harness-anterior-\d{14}/")
        self.assertNotIn(hcore.pasta_fabrica(self.root), out)
        ts = re.search(r"harness-anterior-(\d{14})", feito[0]).group(1)
        bk = os.path.join(hcore.pasta_fabrica(self.root), "copias", "harness-anterior-" + ts)
        self.assertTrue(os.path.isfile(os.path.join(bk, "MANIFEST.json")))


def _snap(d):
    out = []
    for base, _dirs, files in os.walk(d):
        out += [os.path.relpath(os.path.join(base, f), d) for f in files]
    return sorted(out)


class TestInstallTravaDaFabrica(Base):
    """CA-07 (reabertura pela REVIEW): o backup do settings.json (pasta da fábrica) e as escritas do install na
    `.swarm/` passam pela trava de escrita (`paths.ensure_inside_specialists`): symlink para OUTRO alvo recusa com
    erro, sem gravar lá e sem atestar."""

    SETTINGS = '{"permissions": {"allow": ["Bash(ls)"]}}'

    def setUp(self):
        super().setUp()
        self.outro = fixture.make_repo(with_state=False)  # segundo alvo temporário (o destino do symlink)
        self.addCleanup(fixture.rm, self.outro)
        self.fora = os.path.join(self.outro, "fora")
        os.makedirs(self.fora)

    def copias_para_fora(self):
        fab = hcore.pasta_fabrica(self.root)
        os.makedirs(fab, exist_ok=True)
        os.symlink(self.fora, os.path.join(fab, "copias"))

    def test_backup_do_settings_com_copias_symlink_recusa_sem_gravar_nem_atestar(self):
        escrever(self.root, ".claude/settings.json", self.SETTINGS)
        self.copias_para_fora()
        with mock.patch.object(install.attest, "record", return_value=(0, None)) as rec:
            with self.assertRaises(hcore.StateError) as cm:
                install.install(self.root, allow_outside=True)
        self.assertIn("recusad", str(cm.exception))
        self.assertEqual(rec.call_count, 0, "a instalação recusada foi atestada")
        self.assertEqual(_snap(self.fora), [], "gravou o backup do settings no outro alvo")
        with open(self.p(".claude", "settings.json"), encoding="utf-8") as f:
            self.assertEqual(f.read(), self.SETTINGS, "o settings foi mesclado sem o backup")

    def test_backup_do_settings_por_cli_sai_diferente_de_zero(self):
        escrever(self.root, ".claude/settings.json", self.SETTINGS)
        self.copias_para_fora()
        code, out, err = cs(self.root, "harness", "install", "--include-emitted")
        self.assertNotEqual(code, 0, out + err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(_snap(self.fora), [], "gravou o backup do settings no outro alvo")

    def test_motor_da_swarm_symlink_para_outro_alvo_recusa(self):
        shutil.rmtree(self.p(SD), ignore_errors=True)
        shutil.rmtree(self.p(".git"), ignore_errors=True)  # sem git: a checagem do .gitignore não intercepta antes
        os.makedirs(self.p(SD))
        os.symlink(self.fora, self.p(SD, "motor"))
        with mock.patch.object(install.attest, "record", return_value=(0, None)) as rec:
            with self.assertRaises(hcore.StateError):
                install.install(self.root, allow_outside=True)
        self.assertEqual(rec.call_count, 0)
        self.assertEqual(_snap(self.fora), [], "gravou o motor no outro alvo")

    def test_sem_symlink_o_backup_do_settings_continua_gravando(self):
        escrever(self.root, ".claude/settings.json", self.SETTINGS)
        install.install(self.root, allow_outside=True)
        bak = os.path.join(hcore.pasta_fabrica(self.root), "copias", "settings")
        self.assertTrue([n for n in os.listdir(bak) if n.startswith("settings.json.bak-")])
        self.assertTrue(os.path.isfile(self.p(SD, "motor", "harness", "hcore.py")))


def _snap_bytes(d):
    """{caminho relativo: bytes} de TUDO sob `d` (arquivos e elos; sem seguir elo de pasta)."""
    out = {}
    for base, dirs, files in os.walk(d):
        for n in dirs + files:
            p = os.path.join(base, n)
            rel = os.path.relpath(p, d)
            if os.path.islink(p):
                out[rel] = ("elo", os.readlink(p))
            elif os.path.isfile(p):
                with open(p, "rb") as f:
                    out[rel] = f.read()
            else:
                out[rel] = "dir"
    return out


def _fixture_do_emit():
    """A fixture do emit (time e fatos válidos para emitir), carregada com outro nome (a daqui também é `fixture`)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "fixture_do_emit", os.path.join(SCRIPTS, "emit", "tests", "fixture.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestInstallPreChecagemDoEstado(Base):
    """CA-07 (reabertura pela REVIEW, ciclo 3): o estado do alvo (`tree.init`: `.engine/`, zonas, eventos.jsonl,
    INDICE.md) e a `memoria/agents` passam pela trava ANTES da 1ª escrita do install. Alvo SEM `.git` (a checagem
    do .gitignore não intercepta antes): um symlink no caminho para OUTRO alvo recusa (exit 2), o outro alvo fica
    idêntico e o próprio alvo não ganha nenhum arquivo."""

    def setUp(self):
        super().setUp()
        shutil.rmtree(self.p(".git"), ignore_errors=True)
        self.outro = fixture.make_repo(with_state=False)  # segundo alvo temporário (o destino do symlink)
        self.addCleanup(fixture.rm, self.outro)
        os.makedirs(self.p(SD), exist_ok=True)

    def elo(self, rel):
        """`<alvo>/<rel>` vira symlink para `<outro>/<rel>` (pasta criada vazia no outro alvo)."""
        dest = os.path.join(self.outro, rel)
        os.makedirs(dest, exist_ok=True)
        os.makedirs(os.path.dirname(self.p(rel)), exist_ok=True)
        os.symlink(dest, self.p(rel))

    def recusa_sem_gravar(self, rel):
        self.elo(rel)
        antes_outro, antes_alvo = _snap_bytes(self.outro), _snap_bytes(self.root)
        with mock.patch.object(install.attest, "record", return_value=(0, None)) as rec:
            with self.assertRaises(hcore.StateError) as cm:
                install.install(self.root, allow_outside=True)
        self.assertIn("recusad", str(cm.exception))
        self.assertEqual(rec.call_count, 0, "a instalação recusada foi atestada")
        self.assertEqual(_snap_bytes(self.outro), antes_outro, "gravou no outro alvo")
        novos = sorted(set(_snap_bytes(self.root)) - set(antes_alvo))
        self.assertEqual(novos, [], "o alvo ficou meio escrito")
        self.assertEqual(_snap_bytes(self.root), antes_alvo, "o alvo mudou")

    def test_a_engine_symlink_para_outro_alvo_recusa_sem_gravar(self):
        self.recusa_sem_gravar(os.path.join(SD, ".engine"))

    def test_b_trabalho_symlink_para_outro_alvo_recusa_sem_gravar(self):
        self.recusa_sem_gravar(os.path.join(SD, "trabalho"))

    def test_c_memoria_symlink_recusa_com_zero_arquivos_novos_no_alvo(self):
        self.recusa_sem_gravar(os.path.relpath(hcore.zpath(self.root, "memory"), self.root))

    def test_a_pela_cli_sai_2_sem_traceback(self):
        self.elo(os.path.join(SD, ".engine"))
        antes = _snap_bytes(self.outro)
        code, out, err = cs(self.root, "harness", "install", "--include-emitted")
        self.assertEqual(code, 2, out + err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(_snap_bytes(self.outro), antes, "gravou no outro alvo")

    def test_a_no_dry_run_o_erro_aparece_no_plano(self):
        self.elo(os.path.join(SD, ".engine"))
        antes = _snap_bytes(self.root)
        with self.assertRaises(hcore.StateError) as cm:
            install.install(self.root, dry_run=True)
        self.assertIn("recusad", str(cm.exception))
        self.assertEqual(_snap_bytes(self.root), antes)

    def test_d_pelo_emit_que_reinstala_o_motor_sai_diferente_de_zero(self):
        # alvo com time e fatos (o emit precisa deles), sem .git; motor instalado anterior ao atestado (guard.py sem
        # attest.py): o `cs.py emit` chama o install
        self.root = _fixture_do_emit().make_repo()
        self.addCleanup(fixture.rm, self.root)
        escrever(self.root, os.path.join(SD, "motor", "harness", "guard.py"), "# motor antigo\n")
        self.elo(os.path.join(SD, ".engine"))
        antes = _snap_bytes(self.outro)
        code, out, err = cs(self.root, "emit", "--include-emitted")
        self.assertNotEqual(code, 0, out + err)
        self.assertNotIn("Traceback", err)
        self.assertIn("recusad", err)
        self.assertEqual(_snap_bytes(self.outro), antes, "gravou no outro alvo")

    def test_alvo_normal_sem_git_instala_como_antes(self):
        install.install(self.root, allow_outside=True)
        self.assertTrue(os.path.isfile(self.p(SD, "motor", "harness", "hcore.py")))
        self.assertTrue(hcore.tree_mode(self.root))
        self.assertTrue(os.path.isdir(os.path.join(hcore.zpath(self.root, "memory"), "agents")))
        self.assertTrue(os.path.isfile(hcore.tree_paths(self.root)["board"]))
        # reinstalar (estado já em árvore) continua passando pela pré-checagem
        install.install(self.root, allow_outside=True)


class TestInstallPreChecagemBoardLegado(unittest.TestCase):
    """CA-07 (revisor, ciclo 4): com board plano legado (`state/board.json5`) o install vai para `engine.init_state` e
    nunca chama `tree.migrate` — a pré-checagem não pode travar o backup do migrate (que fica na fábrica): a trava da
    fábrica CRIARIA a pasta da fábrica, e uma raiz de fábricas inutilizável derrubaria um install que antes passava.
    Sem `.claude/settings.json` (o backup do settings precisa da fábrica, e aí ela é criada com razão)."""

    def setUp(self):
        self.root = fixture.make_repo(with_state=True)  # board plano legado
        self.addCleanup(fixture.rm, self.root)
        self.assertTrue(os.path.isfile(os.path.join(hcore.zpath(self.root, "state"), "board.json5")))
        self.assertFalse(os.path.exists(os.path.join(self.root, ".claude", "settings.json")))
        self.raiz = tempfile.mkdtemp(prefix="cs-fab-raiz-")
        self.addCleanup(shutil.rmtree, self.raiz, True)

    def test_install_com_board_legado_nao_cria_a_pasta_da_fabrica(self):
        with mock.patch.dict(os.environ, {"CS_FABRICA_DIR": self.raiz}):
            install.install(self.root, allow_outside=True)
            fab = hcore.pasta_fabrica(self.root)
        self.assertTrue(os.path.isfile(os.path.join(self.root, SD, "motor", "harness", "hcore.py")))
        self.assertFalse(os.path.exists(fab), "o install criou a pasta da fábrica sem gravar nada nela")
        self.assertEqual(os.listdir(self.raiz), [])

    def test_raiz_das_fabricas_inutilizavel_nao_derruba_o_install(self):
        arq = os.path.join(self.raiz, "nao-e-pasta")
        with open(arq, "w", encoding="utf-8") as f:
            f.write("arquivo\n")
        with mock.patch.dict(os.environ, {"CS_FABRICA_DIR": arq}):
            install.install(self.root, allow_outside=True)
        self.assertTrue(os.path.isfile(os.path.join(self.root, SD, "motor", "harness", "hcore.py")))
        self.assertTrue(os.path.isfile(os.path.join(hcore.zpath(self.root, "state"), "board.json5")))

    def test_raiz_das_fabricas_inutilizavel_pela_cli_sai_0(self):
        arq = os.path.join(self.raiz, "nao-e-pasta")
        with open(arq, "w", encoding="utf-8") as f:
            f.write("arquivo\n")
        with mock.patch.dict(os.environ, {"CS_FABRICA_DIR": arq}):
            code, out, err = cs(self.root, "harness", "install", "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.assertTrue(os.path.isfile(os.path.join(self.root, SD, "motor", "harness", "hcore.py")))


if __name__ == "__main__":
    unittest.main()
