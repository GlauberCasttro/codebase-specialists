"""DEC-SANITIZE (2026-10-03) — um teste por cenário SANITIZE-1..4 + cópia de exame apagada após `probes check`.

Layout pós-init reproduz o medido no repositório-piloto (projeto-legado): `tmp/` com cópia de exame (clone com `.git`), pacote de
entrada, rascunhos e scripts de contorno (`fix_g2.py`…), `harness/__pycache__`, sem `.gitignore`.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(HERE))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from cslib import fabrica, json5io, paths, zonas  # noqa: E402
from sanitize import core  # noqa: E402

CS = os.path.join(SCRIPTS, "cs.py")
SKILL = os.path.dirname(SCRIPTS)
D = paths.SPECIALISTS_DIRNAME
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t", GIT_CONFIG_NOSYSTEM="1", LC_ALL="C")
GIT_ENV.pop("CLAUDE_PROJECT_DIR", None)
_FAB = {}


def setUpModule():
    """Os alvos temporários daqui criam a pasta da fábrica (in-process e pelo `cs.py`): sem CS_FABRICA_DIR (verify ou
    portão já isolam) usa uma fábrica temporária, para não deixar órfãs na do usuário. GIT_ENV foi montado no import."""
    if not os.environ.get(fabrica.ENV_DIR):
        _FAB["dir"] = tempfile.mkdtemp(prefix="cs-fab-sanitize-")
        os.environ[fabrica.ENV_DIR] = _FAB["dir"]
    GIT_ENV[fabrica.ENV_DIR] = os.environ[fabrica.ENV_DIR]


def tearDownModule():
    d = _FAB.pop("dir", None)
    if d:
        os.environ.pop(fabrica.ENV_DIR, None)
        GIT_ENV.pop(fabrica.ENV_DIR, None)
        shutil.rmtree(d, ignore_errors=True)


def git(cwd, *args):
    p = subprocess.run(["git", "-C", cwd, "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"]
                       + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=GIT_ENV)
    if p.returncode != 0:
        raise AssertionError("git %s: %s" % (args, p.stderr.decode()))
    return p.stdout.decode()


def cs(root, *args):
    p = subprocess.run([sys.executable, CS, "--target", root] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=GIT_ENV)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def write(path, text="x\n", mode=None):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)
    if mode:
        os.chmod(path, mode)


def tree_hash(root):
    h = hashlib.sha256()
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for n in sorted(fn + [d for d in dn if os.path.islink(os.path.join(dp, d))]):
            p = os.path.join(dp, n)
            st = os.lstat(p)
            h.update(("%s|%o|%d\n" % (os.path.relpath(p, root), st.st_mode, st.st_mtime_ns)).encode())
            if os.path.isfile(p) and not os.path.islink(p):
                with open(p, "rb") as fh:
                    h.update(fh.read())
        h.update(("D %s %s\n" % (os.path.relpath(dp, root), dn)).encode())
    return h.hexdigest()


def sp_path(root, *parts):
    """Zona do layout canônico: `.swarm/...` ou, se é da fábrica (rascunho, rastro), a pasta da fábrica do alvo."""
    return zonas.swarm_path(root, *parts)


def post_init_repo():
    """Repo git com produto commitado e uma pasta da skill como o init a deixa hoje (lixo incluído)."""
    root = os.path.realpath(tempfile.mkdtemp(prefix="cs-sanitize-"))
    write(os.path.join(root, "src", "app.py"), "print('produto')\n")
    write(os.path.join(root, "README.md"), "# produto\n")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "produto")
    sp = os.path.join(root, D)
    # artefatos que ficam (estado, fatos, harness, manifesto do emit)
    write(os.path.join(sp, "projeto", "execucao.json5"), "{schema_version: 1}\n")
    write(os.path.join(sp, "projeto", "fatos", "index.json5"), "{facts: []}\n")
    write(os.path.join(sp, "motor", "harness", "engine.py"), "X = 1\n")
    write(os.path.join(sp, "motor", "harness", "__pycache__", "engine.cpython-313.pyc"), "bytecode")
    write(os.path.join(sp, "trabalho", "memoria", "index", "bm25.json"), "{}")
    json5io.dump({"schema_version": 1, "files": [{"path": "CLAUDE.md", "platform": "claude-code"}]},
                 sp_path(root, "emit", "manifest.json5"), "manifesto de teste")
    write(os.path.join(root, "CLAUDE.md"), "<!-- gerado -->\n")
    write(os.path.join(root, ".claude", "settings.json"), "{}\n")
    # lixo de tmp/: cópia de exame (clone com .git próprio), pacote de entrada, rascunhos, contornos
    tmp = sp_path(root, "tmp")
    exam = os.path.join(tmp, "exam", "dev-a")
    write(os.path.join(exam, "exam.json5"), '{agent: "dev-a"}\n')
    repo = os.path.join(exam, "repo")
    write(os.path.join(repo, "src", "app.py"), "print('produto')\n")
    write(os.path.join(repo, "scripts", "build.sh"), "#!/bin/sh\n", 0o755)  # do produto: não é contorno
    git(repo, "init", "-q")
    write(os.path.join(tmp, "in", "pacote.json5"), "{}" + " " * 4096)
    write(os.path.join(tmp, "cards", "dev-a.json5"), "{}")
    write(os.path.join(tmp, "fix_g2.py"), "import sys\n")
    write(os.path.join(tmp, "inspect_g2.py"), "import os\n")
    write(os.path.join(tmp, "roster", "run"), "#!/bin/sh\necho\n")
    return root


class Sanitize(unittest.TestCase):
    def setUp(self):
        self.root = post_init_repo()
        self.sp = os.path.join(self.root, D)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_sanitize_1_apply_leaves_clean_small_committable_dir(self):
        code, out, err = cs(self.root, "sanitize", "--apply")
        self.assertEqual(code, 0, out + err)
        self.assertFalse(os.path.exists(sp_path(self.root, "tmp")), "tmp/ tem de sumir")
        self.assertFalse(os.path.exists(os.path.join(self.root, D, "trabalho", "temporario")), "nada no alvo")
        for dp, dn, _ in os.walk(self.sp):
            self.assertNotIn("__pycache__", dn, dp)
            self.assertNotIn(".git", dn, dp)
        with open(os.path.join(self.sp, ".gitignore")) as fh:
            lines = set(fh.read().splitlines())
        # rascunho e cópias moram na pasta da fábrica: só o que ainda mora em .swarm/ entra no .gitignore
        for e in ("trabalho/memoria/index/", "__pycache__/"):
            self.assertIn(e, lines)
        for e in ("trabalho/temporario/", "trabalho/copias/"):
            self.assertNotIn(e, lines)
        st = git(self.root, "status", "--porcelain", "-uall").splitlines()
        self.assertTrue(st)
        for ln in st:
            rel = ln[3:]
            self.assertTrue(rel.startswith(D + "/") or rel in ("CLAUDE.md", ".claude/settings.json"), ln)
            self.assertFalse(rel.startswith(D + "/trabalho/memoria/index/"), ln)
        self.assertLessEqual(core.size_of(self.sp), 5 * 1024 * 1024)
        self.assertIn("fica", out)
        self.assertIn("entra no commit", out)
        self.assertIn("%s/projeto/execucao.json5" % D, out)
        self.assertNotIn("bm25", out)
        self.assertFalse(os.path.exists(os.path.join(self.sp, "sanitize.json5")), "registro fora do alvo")
        rec = json5io.load(os.path.join(fabrica.pasta_fabrica(self.root), "sanitize.json5"))
        self.assertTrue(rec["applied"])
        self.assertEqual(rec["product_changes"], [])
        code, out, err = cs(self.root, "sanitize", "--check")
        self.assertEqual(code, 0, out + err)
        # idempotente
        code, out, err = cs(self.root, "sanitize", "--apply")
        self.assertEqual(code, 0, out + err)

    def test_sanitize_1b_product_change_is_reported(self):
        write(os.path.join(self.root, "src", "app.py"), "print('mexeram')\n")
        code, out, _ = cs(self.root, "sanitize", "--apply")
        self.assertEqual(code, 0)
        self.assertIn("aviso: alterado fora do esperado (produto?): ", out)
        self.assertIn("src/app.py", out)

    def test_sanitize_2_plan_without_apply_deletes_nothing(self):
        before = tree_hash(self.root)
        code, out, err = cs(self.root, "sanitize")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(tree_hash(self.root), before, "plano não pode escrever nada")
        self.assertIn("nada foi apagado", out)
        self.assertIn("apagar: fabrica:temporario/", out)
        self.assertIn("%s/motor/harness/__pycache__/" % D, out)
        self.assertIn("gravar + trabalho/memoria/index/, __pycache__/", out)
        code, out, _ = cs(self.root, "sanitize", "--json")
        self.assertEqual(code, 0)
        rep = json.loads(out)
        self.assertFalse(rep["applied"])
        self.assertGreater(rep["delete"]["tmp"]["bytes"], 4096)
        self.assertEqual(tree_hash(self.root), before)

    def test_sanitize_3_script_left_in_tmp_is_reported_as_workaround_before_deletion(self):
        code, out, err = cs(self.root, "sanitize", "--apply")
        self.assertEqual(code, 0, out + err)
        defects = [ln for ln in out.splitlines() if ln.startswith("DEFEITO (contorno manual")]
        got = sorted(ln.split(": ", 1)[1].split(" (")[0] for ln in defects)
        self.assertEqual(got, ["fabrica:temporario/fix_g2.py", "fabrica:temporario/inspect_g2.py",
                               "fabrica:temporario/roster/run"])
        self.assertNotIn("build.sh", out, "script do produto na cópia de exame não é contorno")
        self.assertFalse(os.path.exists(os.path.join(sp_path(self.root, "tmp"), "fix_g2.py")))
        rec = json5io.load(os.path.join(fabrica.pasta_fabrica(self.root), "sanitize.json5"))
        self.assertEqual(len(rec["defects"]["workaround_scripts"]), 3)
        # o plano (sem --apply) também já aponta o contorno
        self.root2 = post_init_repo()
        try:
            _, out2, _ = cs(self.root2, "sanitize")
            self.assertIn("DEFEITO (contorno manual do executor, script deixado em fabrica:temporario/): fabrica:temporario/fix_g2.py",
                          out2)
        finally:
            shutil.rmtree(self.root2, ignore_errors=True)

    def test_sanitize_4_approve_4_does_not_close_dirty(self):
        from stage import engine
        cfg = engine.load_stages()
        subs = [s for s in cfg["stages"]["approve"]["substages"]]
        ids = [s["id"] for s in subs]
        self.assertIn("approve.4", ids)
        self.assertLess(ids.index("approve.4"), ids.index("approve.3"), "antes do cs-session save final")
        chk = [s for s in subs if s["id"] == "approve.4"][0]["check"]
        self.assertFalse(engine.run_check(self.root, chk)[0], "tmp/ cheio e sem .gitignore")
        self.assertEqual(cs(self.root, "sanitize", "--apply")[0], 0)
        self.assertTrue(engine.run_check(self.root, chk)[0])
        # tmp/ não vazio de novo → não fecha
        write(os.path.join(sp_path(self.root, "tmp"), "rascunho.json5"), "{}")
        ok, code, detail, _ = engine.run_check(self.root, chk)
        self.assertFalse(ok)
        self.assertIn("temporario/", detail)
        shutil.rmtree(sp_path(self.root, "tmp"))
        self.assertTrue(engine.run_check(self.root, chk)[0])
        # sem .gitignore → não fecha; .gitignore incompleto → não fecha
        os.remove(os.path.join(self.sp, ".gitignore"))
        ok, _, detail, _ = engine.run_check(self.root, chk)
        self.assertFalse(ok)
        self.assertIn(".gitignore", detail)
        write(os.path.join(self.sp, ".gitignore"), "trabalho/temporario/\n")
        self.assertFalse(engine.run_check(self.root, chk)[0])
        # .git aninhado fora de tmp/ → não fecha
        self.assertEqual(cs(self.root, "sanitize", "--apply")[0], 0)
        os.makedirs(os.path.join(self.sp, "copia", ".git"))
        ok, _, detail, _ = engine.run_check(self.root, chk)
        self.assertFalse(ok)
        self.assertIn(".git aninhado", detail)


class SanitizeFabricaLock(unittest.TestCase):
    """CA-07 (iter35, R12): o `sanitize --apply` só apaga na pasta da fábrica DESTE alvo. Pasta da fábrica de A como
    symlink para a de B: recusa ANTES de apagar, e B fica idêntico (explorador: apagava `B/temporario/exam/r.txt`)."""

    def setUp(self):
        self.a = post_init_repo()
        self.b = post_init_repo()
        self.fab_a = fabrica.pasta_fabrica(self.a)
        self.fab_b = fabrica.pasta_fabrica(self.b)
        write(os.path.join(sp_path(self.b, "tmp"), "exam", "r.txt"), "do alvo B\n")

    def tearDown(self):
        for root in (self.a, self.b):
            fab = fabrica.pasta_fabrica(root)
            if os.path.islink(fab):
                os.unlink(fab)
            shutil.rmtree(fab, ignore_errors=True)
            shutil.rmtree(root, ignore_errors=True)

    def _fab_a_aponta_para_b(self):
        shutil.rmtree(self.fab_a)
        os.symlink(self.fab_b, self.fab_a)

    def test_apply_cli_recusa_pasta_da_fabrica_symlink_para_outro_alvo(self):
        self._fab_a_aponta_para_b()
        before = tree_hash(self.fab_b)
        code, out, err = cs(self.a, "sanitize", "--apply")
        self.assertNotEqual(code, 0, "sanitize gravou/apagou pela pasta da fábrica que aponta para outro alvo")
        self.assertIn("symlink", out + err)
        self.assertEqual(tree_hash(self.fab_b), before, "a pasta da fábrica do outro alvo foi alterada")
        self.assertTrue(os.path.isfile(os.path.join(sp_path(self.b, "tmp"), "exam", "r.txt")))

    def test_apply_recusa_symlink_e_nao_apaga_nada(self):
        self._fab_a_aponta_para_b()
        before = tree_hash(self.fab_b)
        caches_a = core.pycaches(self.a)
        self.assertTrue(caches_a, "pré-condição: __pycache__ na .swarm/ de A")
        with self.assertRaises(core.CsError):
            core.apply(self.a)
        self.assertEqual(tree_hash(self.fab_b), before)
        self.assertEqual(core.pycaches(self.a), caches_a, "a recusa vem antes de qualquer remoção")

    def test_temporario_symlink_so_desfaz_o_link(self):
        # não-regressão: `temporario/` como symlink (pasta da fábrica real) continua sendo só desfeito — o destino
        # (aqui, o rascunho de B) não é tocado
        tmp_a = sp_path(self.a, "tmp")
        shutil.rmtree(tmp_a)
        os.symlink(sp_path(self.b, "tmp"), tmp_a)
        before = tree_hash(self.fab_b)
        code, out, err = cs(self.a, "sanitize", "--apply")
        self.assertEqual(code, 0, out + err)
        self.assertFalse(os.path.lexists(tmp_a))
        self.assertEqual(tree_hash(self.fab_b), before)

    def test_caminho_normal_continua_apagando_e_gravando(self):
        code, out, err = cs(self.a, "sanitize", "--apply")
        self.assertEqual(code, 0, out + err)
        self.assertFalse(os.path.exists(sp_path(self.a, "tmp")))
        self.assertTrue(os.path.isfile(os.path.join(self.fab_a, core.RECORD)))
        self.assertTrue(os.path.isfile(os.path.join(sp_path(self.b, "tmp"), "exam", "r.txt")), "B intacto")


AGENT = "dev-billing"


class ExamCopyRemovedAfterCheck(unittest.TestCase):
    """Causa do lixo: cada cópia de exame (clone com .git) é apagada logo após o `probes check` do agente."""

    def setUp(self):
        sys.path.insert(0, os.path.join(SCRIPTS, "team", "tests"))
        sys.path.insert(0, os.path.join(SCRIPTS, "probes", "tests"))
        import synth
        from team.derive import derive
        from probes.generate import generate
        self.synth = synth
        self.root = synth.make_repo()
        derive(self.root)
        generate(self.root)
        write(os.path.join(self.root, ".gitignore"), "%s/\n" % D)
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "init")
        self.outside = os.path.realpath(tempfile.mkdtemp(prefix="cs-exam-out-"))

    def tearDown(self):
        self.synth.cleanup(self.root)
        shutil.rmtree(self.outside, ignore_errors=True)

    def _exam(self, out):
        from probes.generate import load_bank
        from test_probes import perfect
        code, o, e = cs(self.root, "probes", "exam-pack", AGENT, "--out", out)
        self.assertEqual(code, 0, o + e)
        self.assertTrue(os.path.isdir(os.path.join(out, "repo", ".git")))
        items = [perfect(p) for p in load_bank(self.root)["probes"] if p["agent"] == AGENT]
        # iter11 (P-1): caminho ÚNICO das respostas = `answer_file` de questions.json5; check SEM --answers
        answer_file = json5io.load(os.path.join(out, "questions.json5"))["answer_file"]
        self.assertEqual(os.path.realpath(answer_file), os.path.realpath(os.path.join(
            sp_path(self.root, "probes"), "exams", "%s.answers.json5" % AGENT)))
        with open(answer_file, "w") as fh:
            fh.write(json.dumps(items))
        code, o, e = cs(self.root, "probes", "check", AGENT)
        self.assertIn(code, (0, 1), o + e)  # G4 pode reprovar (sem baseline): o que importa é a cópia
        self.assertIn("%s:" % AGENT, o)
        self.assertTrue(os.path.isfile(os.path.join(sp_path(self.root, "probes"), "exams", "%s.answers.json5" % AGENT)))
        self.assertTrue(os.path.isfile(os.path.join(sp_path(self.root, "probes"), "reports", "%s.json5" % AGENT)))
        # iter6 (cobaia .NET): com painel POR-QUÊ pendente a cópia FICA (os juízes leem o repo nela); só sai no check
        # que roda depois de o painel registrar os vereditos
        pend = json5io.load(os.path.join(sp_path(self.root, "probes"), "reports", "%s.json5" % AGENT)).get("panel_pending")
        # pré-condição EXPLÍCITA (iter16): sem `why` pendente o contrato novo não seria exercido e o teste passaria
        # em silêncio; o banco do synth tem POR-QUÊ para dev-billing e `perfect` cita a fonte → painel pendente
        self.assertTrue(pend, "pré-condição: o exame de %s precisa de sonda why pendente de painel" % AGENT)
        self.assertTrue(os.path.isdir(os.path.join(out, "repo")), "cópia apagada com painel pendente")
        for pid in pend:
            code, o, e = cs(self.root, "panel", "why", AGENT, "--probe", pid, "--verdict", "PASS")
            self.assertEqual(code, 0, o + e)
        code, o, e = cs(self.root, "probes", "check", AGENT)
        self.assertIn(code, (0, 1), o + e)
        self.assertFalse(json5io.load(os.path.join(sp_path(self.root, "probes"), "reports", "%s.json5" % AGENT))
                         .get("panel_pending"), "painel registrado: nada pendente no check seguinte")

    def test_copy_inside_tmp_is_removed_after_check(self):
        out = os.path.join(sp_path(self.root, "tmp"), "exam", AGENT)
        self._exam(out)
        self.assertFalse(os.path.exists(os.path.join(out, "repo")), "cópia de exame acumulada após o check")
        self.assertFalse(os.path.exists(os.path.join(sp_path(self.root, "probes"), "exams",
                                                     "%s.exam-copy.json5" % AGENT)))
        self.assertTrue(os.path.isfile(os.path.join(self.root, "src", "billing", "invoice.py")), "alvo intacto")

    def test_copy_outside_target_is_removed_after_check(self):
        out = os.path.join(self.outside, AGENT)
        self._exam(out)
        self.assertFalse(os.path.exists(os.path.join(out, "repo")))
        # refino: novo exam-pack no mesmo --out continua funcionando
        code, o, e = cs(self.root, "probes", "exam-pack", AGENT, "--out", out)
        self.assertEqual(code, 0, o + e)
        self.assertTrue(os.path.isdir(os.path.join(out, "repo")))

    def test_foreign_dir_is_never_removed(self):
        from probes.exam import remove_exam_copy
        foreign = os.path.join(sp_path(self.root, "tmp"), "exam", AGENT, "repo")
        write(os.path.join(foreign, "keep.txt"))
        self.assertIsNone(remove_exam_copy(self.root, AGENT), "sem exam.json5 do agente não é cópia de exame")
        self.assertTrue(os.path.isfile(os.path.join(foreign, "keep.txt")))


if __name__ == "__main__":
    unittest.main()
