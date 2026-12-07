"""iter27 (CA-05), invertida na iter31 (D-67): os textos emitidos citam as flags em PORTUGUÊS (0 das flags en da lista do
mapa) e os exemplos EXECUTAM (traduzidos para o en que o motor aceita por baixo).

Varre os textos emitidos num alvo real e os templates (assets/templates/): 0 flag en da lista; e as fontes do produto
(SKILL.md, MODO-DE-USO.md, references/, docs/, assets/templates/): 0 de `--allow-outside` (agora `--include-emitted`).
Isento: linha de TABELA Markdown (começa com `|`) que traz o nome en ao lado do pt/antigo; `references/migrations.json5`
(histórico) e `docs/09-upgrade.md` (é da task de versão/upgrade da iter27: cita os aliases e o comando do upgrade)."""
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
sys.path.insert(0, HERE)
import fixture  # noqa: E402
from emit.common import canon  # noqa: E402

EN_NAMES = ("title objective goal summary as-a i-want so-that failing-test proving-test criterion accept-cmd "
            "verify-cmd allowed-path reviewer request wrong right").split()
EN = re.compile(r"(?<![\w-])--(%s)(?![\w-])" % "|".join(EN_NAMES))
OLD = re.compile(r"(?<![\w-])--allow-outside(?![\w-])")
CITED = re.compile(r"cs-estado criar (epico|sprint|feature|historia|tarefa)\b([^`\n]*)")
KIND_EN = {"epico": "epic", "historia": "story", "tarefa": "task", "sprint": "sprint", "feature": "feature"}
SD = ".swarm"
ISENTOS = {os.path.join("references", "migrations.json5"), os.path.join("docs", "09-upgrade.md")}


def _run(args, cwd):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def _hits(rel, text, rx):
    out = []
    for i, ln in enumerate(text.splitlines(), 1):
        if ln.lstrip().startswith("|") and rx is OLD and "--include-emitted" in ln:
            continue  # linha de tabela de alias: traz o nome antigo E o novo
        if rx.search(ln):
            out.append("%s:%d: %s" % (rel, i, ln.strip()[:120]))
    return out


def _product_sources():
    for rel in ("SKILL.md", "MODO-DE-USO.md"):
        yield rel
    for top, ext in (("references", None), ("docs", ".md"), (os.path.join("assets", "templates"), None)):
        for dp, _, fns in os.walk(os.path.join(SKILL, top)):
            for fn in sorted(fns):
                if ext is None or fn.endswith(ext):
                    yield os.path.relpath(os.path.join(dp, fn), SKILL)


class TestProdutoSemFlagPt(unittest.TestCase):
    def test_fontes_do_produto_sem_flag_en_nem_allow_outside(self):
        hits = []
        for rel in _product_sources():
            if rel in ISENTOS:
                continue
            try:
                with open(os.path.join(SKILL, rel), encoding="utf-8") as f:
                    t = f.read()
            except (UnicodeDecodeError, OSError):
                continue
            hits += _hits(rel, t, OLD)
            if rel.startswith(os.path.join("assets", "templates")):  # docs/SKILL.md em pt: task 07
                hits += _hits(rel, t, EN)
        self.assertEqual(hits, [], "\n".join(hits[:30]))

    def test_fontes_do_produto_sem_flag_pt_nem_allow_outside(self):
        """nome anterior à D-67 (iter31): a garantia foi invertida (o texto cita as flags em pt, 0 das en)
        e vive em test_fontes_do_produto_sem_flag_en_nem_allow_outside."""
        self.test_fontes_do_produto_sem_flag_en_nem_allow_outside()

    def test_stages_validate5_cita_include_emitted(self):
        with open(os.path.join(SKILL, "references", "stages.json5"), encoding="utf-8") as f:
            t = f.read()
        self.assertIn("--include-emitted", t)
        self.assertNotRegex(t, OLD)


class TestTextosEmitidos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import fixture
        cls.tmp = tempfile.mkdtemp(prefix="cs-iter27-")
        cls.addClassCleanup(shutil.rmtree, cls.tmp, True)
        src = fixture.make_repo()
        cls.root = os.path.join(cls.tmp, "alvo")
        shutil.move(src, cls.root)
        subprocess.run(["git", "init", "-q"], cwd=cls.root)
        cs = [sys.executable, os.path.join(SKILL, "scripts", "cs.py"), "--target", cls.root]
        for a in (["init", "--platforms", "claude-code"], ["harness", "install", "--include-emitted"],
                  ["emit", "--include-emitted"]):
            rc, out, err = _run(cs + a, cls.root)
            assert rc == 0, (a, out[-800:], err[-800:])
        cls.state = [sys.executable, os.path.join(cls.root, SD, "motor", "harness", "state.py"), "--root", cls.root]
        rc, out, err = _run(cls.state + ["init"], cls.root)
        assert rc == 0, (out, err)

    def _texts(self):
        got = []
        for rel in ("CLAUDE.md", "AGENTS.md", "Makefile", os.path.join(SD, "motor", "atalhos.mk")):
            if os.path.isfile(os.path.join(self.root, rel)):
                got.append(rel)
        for d in (".claude", ".cursor", ".github", os.path.join(SD, "regeneracao", "emit")):
            for dp, _, fns in os.walk(os.path.join(self.root, d)):
                if "agent-memory" in dp:
                    continue
                for fn in fns:
                    got.append(os.path.relpath(os.path.join(dp, fn), self.root))
        for rel in got:
            try:
                with open(os.path.join(self.root, rel), encoding="utf-8") as f:
                    yield rel, f.read()
            except (UnicodeDecodeError, OSError):
                continue

    def test_sem_flags_en(self):
        hits = []
        for rel, t in self._texts():
            hits += (_hits(rel, t, EN) if not rel.endswith(".mk") else []) + _hits(rel, t, OLD)  # .mk: instalador (task 04)
        self.assertEqual(hits, [], "\n".join(hits[:30]))

    def test_sem_flags_pt(self):
        """nome anterior à D-67 (iter31): a garantia foi invertida (o texto cita as flags em pt, 0 das en)
        e vive em test_sem_flags_en."""
        self.test_sem_flags_en()

    def test_cada_flag_citada_existe_no_motor(self):
        """toda flag de `cs-estado criar <tipo> ...` citada nos textos aparece (em pt ou em en) no --help real do subcomando."""
        helps = {}
        for kind in ("epic", "sprint", "feature", "story", "task"):
            rc, out, err = _run(self.state + ["new", kind, "--help"], self.root)
            self.assertEqual(rc, 0, kind + err)
            helps[kind] = out
        bad = []
        for rel, t in self._texts():
            for ln in t.splitlines():
                for m in CITED.finditer(ln):
                    for flag in re.findall(r"(?<![\w-])--[a-z][a-z-]*", m.group(2)):
                        en = fixture.para_en("cs-estado", ["criar", m.group(1), flag])[2]
                        if flag not in helps[KIND_EN[m.group(1)]] and en not in helps[KIND_EN[m.group(1)]] \
                                and flag != "--dry-run":
                            bad.append("%s: criar %s %s" % (rel, m.group(1), flag))
        self.assertEqual(bad, [])

    def _ids(self):
        st = self.state
        rc, out, err = _run(st + ["new", "epic", "--title", "E", "--objective", "o"], self.root)
        self.assertEqual(rc, 0, out + err)
        epc = re.search(r"(EPC-\d+)", out).group(1)
        rc, out, err = _run(st + ["new", "sprint", "--goal", "m"], self.root)
        self.assertEqual(rc, 0, out + err)
        spr = re.search(r"(SPR-\d+)", out).group(1)
        rc, out, err = _run(st + ["new", "feature", "--title", "F", "--sprint", spr, "--accept-cmd", "true"], self.root)
        self.assertEqual(rc, 0, out + err)
        return epc, spr, re.search(r"(FEA-\d+)", out).group(1)

    def test_exemplos_do_processo_executam(self):
        """os exemplos `cs-estado criar historia ...` do product-process rodam (--dry-run) numa feature real do alvo."""
        _, _, fea = self._ids()
        agent = re.search(r"dev-[\w-]+", " ".join(os.listdir(os.path.join(self.root, ".claude", "agents")))).group(0)
        ran = 0
        with open(os.path.join(SKILL, "assets", "templates", "product-process.md"), encoding="utf-8") as f:
            tpl = canon(f.read())  # template em layout canônico → zonas (como o emit)
        for rel, t in list(self._texts()) + [("product-process.md", tpl)]:
            for ln in t.splitlines():
                m = re.search(r"`(\.swarm/motor/comandos/cs-estado criar historia [^`]*)`", ln)
                if not m or "<US|BUG|FIX" in m.group(1):
                    continue
                cmd = m.group(1).replace("FEA-003", fea).replace("BUG-7", "BUG-1").replace("<agente>", agent)
                cmd = re.sub(r"<[^>]*>", "src/billing/x.py", cmd)
                argv = shlex.split(cmd)
                if "--tipo" not in argv:
                    continue
                rc, out, err = _run(st_args(self.state) + fixture.para_en(argv[0].rsplit("/", 1)[-1], argv[1:])
                                    + ["--dry-run"], self.root)
                self.assertEqual(rc, 0, "%s: %s\n%s%s" % (rel, cmd, out, err))
                ran += 1
        self.assertGreater(ran, 0)

    def test_exemplos_de_epic_sprint_feature_executam(self):
        """os exemplos `cs-estado criar epico|sprint|feature ...` das skills emitidas rodam (--dry-run) com as flags pt."""
        epc, spr, _ = self._ids()
        ran = {"epico": 0, "sprint": 0, "feature": 0}
        for rel, t in self._texts():
            for ln in t.splitlines():
                for m in re.finditer(r"`(\.swarm/motor/comandos/cs-estado criar (epico|sprint|feature) [^`]*)`", ln):
                    cmd = m.group(1)
                    cmd = re.sub(r"\[[^\]]*\]", "", cmd)                    # opcionais fora
                    cmd = re.sub(r"\(([^|()]*) \| [^()]*\)", r"\1", cmd)     # (a | b) -> a
                    cmd = cmd.replace("<SPR>", spr).replace("<EPC>", epc)
                    cmd = re.sub(r"<[^>]*>", "x", cmd)
                    argv = shlex.split(cmd)
                    rc, out, err = _run(st_args(self.state) + fixture.para_en(argv[0].rsplit("/", 1)[-1], argv[1:])
                                        + ["--dry-run"], self.root)
                    self.assertEqual(rc, 0, "%s: %s\n%s%s" % (rel, cmd, out, err))
                    ran[m.group(2)] += 1
        self.assertTrue(all(ran.values()), ran)


def st_args(state):
    return list(state)


if __name__ == "__main__":
    unittest.main()
