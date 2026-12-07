"""iter31 (CA-09 parte do emit, CA-10; D-65..D-69): o emit grava nas zonas da `.swarm/` pelo mapa ÚNICO (cslib.zonas),
escreve agentes/skills/regras UMA vez em `.swarm/fonte/`, emite só as plataformas em uso (poda as outras) e tira o
contexto por pasta de dentro do produto (`projeto/contexto/<pasta>.md`, listado no AGENTS.md da raiz).
Controles anti-vácuo em cada grupo (o que se afirma "ausente" tem um par que prova a presença)."""
import json
import os
import re
import shutil
import sys
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(HERE))
for _p in (SCRIPTS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fixture  # noqa: E402
from cslib import paths, zonas  # noqa: E402
from emit import j5  # noqa: E402
from emit.common import GEN_TOKEN, canon  # noqa: E402
from test_emit import run, snapshot  # noqa: E402

ALL = "claude-code,cursor,copilot,codex"
OUTRAS = (".cursor", ".codex", ".agents", ".github")
# pastas do layout canônico (antigo) que o emit não pode mais gravar nem citar: vêm do MAPA, não de uma lista à mão
ANTIGAS = sorted({k.split("/")[0] for k in zonas.mapa() if "." not in k.split("/")[0]} - {"state"} | {"state"})
OLD_REF = re.compile(r"\.swarm/(bin|harness|facts|knowledge|playbooks|territories|emit|memory|state|panel)(/|\b)")


class EmitZonas(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo()
        self.addCleanup(shutil.rmtree, self.root, True)

    def emit(self, *extra, plats=ALL):
        args = ["--target", self.root, "--include-emitted"]
        if plats:
            args += ["--platforms", plats]
        return run(*(args + list(extra)))

    def ok(self, *extra, plats=ALL):
        code, out, err = self.emit(*extra, plats=plats)
        self.assertEqual(code, 0, out + err)
        return out

    def p(self, rel):
        return Path(self.root) / rel

    def files(self, base):
        d = self.p(base)
        return sorted(str(f.relative_to(d)) for f in d.rglob("*") if f.is_file()) if d.is_dir() else []


class TestZonasPeloMapa(EmitZonas):
    def test_manifesto_conhecimento_e_roteiros_nas_zonas(self):
        self.ok()
        sw = self.p(".swarm")
        self.assertTrue((sw / "regeneracao" / "manifesto-emit.json5").is_file())
        self.assertTrue((sw / "projeto" / "conhecimento" / "tree.json5").is_file())
        self.assertTrue((sw / "projeto" / "conhecimento" / "stack.json5").is_file())
        self.assertTrue(self.files(".swarm/regeneracao/roteiros"), "roteiros por agente (S4) na zona regeneracao")
        self.assertTrue(self.files(".swarm/projeto/conhecimento/invariants"))

    def test_nada_do_layout_antigo(self):
        self.ok()
        for velho in ANTIGAS:
            self.assertFalse(self.p(".swarm/" + velho).exists(), ".swarm/%s: pasta do layout antigo" % velho)
        for name in ("team.json5", "run.json5", "specialists.mk", "events.jsonl"):
            self.assertFalse(self.p(".swarm/" + name).exists(), name)

    def test_nenhum_texto_emitido_cita_o_caminho_antigo(self):
        self.ok()
        vistos, ruins = 0, []
        for base in (".claude", ".cursor", ".github", ".codex", ".agents", ".swarm", "AGENTS.md", "CLAUDE.md"):
            alvo = self.p(base)
            arquivos = [alvo] if alvo.is_file() else sorted(f for f in alvo.rglob("*") if f.is_file())
            for f in arquivos:
                rel = f.relative_to(self.root).as_posix()
                if rel.startswith(".swarm/regeneracao/manifesto"):
                    continue
                vistos += 1
                for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
                    if OLD_REF.search(ln):
                        ruins.append("%s: %s" % (rel, ln.strip()[:100]))
        self.assertGreater(vistos, 50, "controle: o teste olhou os artefatos")
        self.assertEqual(ruins, [])

    def test_comandos_citados_estao_em_motor_comandos(self):
        self.ok()
        txt = self.p(".claude/skills/quadro-de-trabalho/SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".swarm/motor/comandos/cs-estado", txt)
        self.assertIn("Bash(.swarm/motor/comandos/cs-estado quadro *)", txt)
        self.assertIn(".swarm/motor/comandos/cs-sessao", self.p("CLAUDE.md").read_text(encoding="utf-8"))

    def test_marca_de_gerado_aponta_para_time_json5_das_zonas(self):
        self.ok()
        t = self.p(".claude/agents/dev-billing.md").read_text(encoding="utf-8")
        self.assertIn(GEN_TOKEN, t)
        self.assertIn(".swarm/projeto/time.json5", t)

    def test_canon_pelo_mapa(self):
        self.assertEqual(canon("`.swarm/bin/cs-estado quadro` e `.swarm/knowledge/`."),
                         "`.swarm/motor/comandos/cs-estado quadro` e `.swarm/projeto/conhecimento/`.")
        self.assertEqual(canon(".swarm/team.json5, .swarm/state/memory/a.json5"),
                         ".swarm/projeto/time.json5, .swarm/trabalho/memoria/a.json5")
        for ja_novo in (".swarm/projeto/time.json5", ".swarm/motor/comandos/cs-estado", ".swarm/fonte/skills/x",
                        ".swarm/", ".swarm/.engine/x", "sem swarm aqui"):
            self.assertEqual(canon(ja_novo), ja_novo, "idempotente / fora do mapa")
        for antigo, novo in zonas.mapa().items():  # cada entrada do mapa vale (controle: o mapa não está vazio)
            self.assertEqual(canon(".swarm/" + antigo), ".swarm/" + novo)
        self.assertGreater(len(zonas.mapa()), 20)

    def test_canon_so_reescreve_swarm_da_raiz_do_alvo(self):
        # muda: `.swarm/` que começa um caminho da raiz (início de texto/linha, espaço, crase, aspas, parêntese, = ou <)
        for antes, depois in (
                ("`.swarm/bin/cs-state`", "`.swarm/motor/comandos/cs-state`"),
                ("ver (.swarm/facts/x)", "ver (.swarm/" + zonas.pasta("facts") + "/x)"),
                (".swarm/bin/x", ".swarm/motor/comandos/x"),
                ("linha 1\n.swarm/bin/x", "linha 1\n.swarm/motor/comandos/x"),
                ("a \".swarm/bin/x\" 'b' '.swarm/bin/y'", "a \".swarm/motor/comandos/x\" 'b' '.swarm/motor/comandos/y'"),
                ("K=.swarm/bin/x <.swarm/bin/y>", "K=.swarm/motor/comandos/x <.swarm/motor/comandos/y>"),
                ("\t.swarm/bin/x", "\t.swarm/motor/comandos/x")):
            self.assertEqual(canon(antes), depois, antes)
        # NÃO muda: `.swarm/` de OUTRA pasta (monorepo com .swarm aninhado), URL, nome com sufixo .swarm
        for fica in ("my.swarm/bin/foo", "services/api/.swarm/bin/x", "http://x/.swarm/facts/a", "foo/.swarm/state",
                     "a_.swarm/bin/x", "a-.swarm/bin/x", "9.swarm/bin/x", "..swarm/bin/x", "c:.swarm/bin/x",
                     "`services/api/.swarm/bin/x`", "(foo/.swarm/facts/a)"):
            self.assertEqual(canon(fica), fica, fica)

    def test_backups_e_conflitos_ficam_na_zona_regeneracao(self):
        self.ok()
        alvo = self.p(".claude/agents/dev-billing.md")
        alvo.write_text("# do time\n", encoding="utf-8")
        code, out, err = self.emit()
        self.assertEqual(code, 3, out + err)
        self.assertTrue(self.p(".swarm/regeneracao/emit/conflicts/.claude/agents/dev-billing.md.proposed").is_file())
        self.assertFalse(self.p(".swarm/emit").exists())


class TestFonteUnica(EmitZonas):
    def test_fonte_tem_agentes_skills_e_regras(self):
        self.ok()
        ag = self.files(".swarm/fonte/agentes")
        self.assertEqual(sorted(ag), ["dev-billing.md", "dev-web.md", "qa.md", "revisor.md"])
        sk = self.files(".swarm/fonte/skills")
        for n in ("salvar-sessao", "quadro-de-trabalho", "criar-feature", "status-feature-autonoma",
                  "seguir-roteiros-do-dev-billing"):
            self.assertIn("%s/SKILL.md" % n, sk)
        self.assertEqual(sorted(self.files(".swarm/fonte/regras")), ["cs-dev-billing.md", "cs-dev-web.md", "cs-qa.md"])

    def test_toda_artefato_de_plataforma_tem_fonte(self):
        self.ok()
        fonte_skills = {p.split("/")[0] for p in self.files(".swarm/fonte/skills")}
        fonte_ag = {p.split(".")[0] for p in self.files(".swarm/fonte/agentes")}
        for d in (".claude/skills", ".cursor/skills", ".github/skills", ".agents/skills"):
            nomes = {p.split("/")[0] for p in self.files(d)}
            self.assertTrue(nomes, d)
            self.assertLessEqual(nomes, fonte_skills, d)
        for d in (".claude/agents", ".cursor/agents", ".github/agents", ".codex/agents"):
            nomes = {p.split(".")[0] for p in self.files(d)}
            self.assertTrue(nomes, d)
            self.assertLessEqual(nomes, fonte_ag, d)
        for r in self.files(".claude/rules"):
            self.assertIn(r, self.files(".swarm/fonte/regras"))

    def test_corpo_da_skill_e_o_da_fonte(self):
        self.ok()
        fonte = self.p(".swarm/fonte/skills/criar-feature/SKILL.md").read_text(encoding="utf-8")
        corpo = fonte.split("-->", 1)[1].strip()
        self.assertGreater(len(corpo), 80)
        for rel in (".claude/skills/criar-feature/SKILL.md", ".cursor/skills/criar-feature/SKILL.md",
                    ".github/skills/criar-feature/SKILL.md", ".agents/skills/criar-feature/SKILL.md"):
            txt = self.p(rel).read_text(encoding="utf-8")
            self.assertIn(corpo.replace("$ARGUMENTS", "<argumentos do pedido>"), txt.replace("$ARGUMENTS", "<argumentos do pedido>"),
                          rel)

    def test_agente_da_fonte_traz_o_cartao_e_aponta_para_a_fonte(self):
        self.ok()
        t = self.p(".swarm/fonte/agentes/dev-billing.md").read_text(encoding="utf-8")
        self.assertIn("name: dev-billing", t)
        self.assertIn(".swarm/fonte/regras/cs-dev-billing.md", t)
        self.assertIn(".swarm/fonte/skills/seguir-roteiros-do-dev-billing/SKILL.md", t)
        self.assertNotIn("<<cs:", t)
        for rel in (".claude/agents/dev-billing.md", ".cursor/agents/dev-billing.md",
                    ".github/agents/dev-billing.agent.md", ".codex/agents/dev-billing.toml"):
            self.assertNotIn("<<cs:", self.p(rel).read_text(encoding="utf-8"), rel)

    def test_so_claude_gera_fonte_so_do_que_emite(self):
        self.ok(plats="claude-code")
        self.assertIn("salvar-sessao/SKILL.md", self.files(".swarm/fonte/skills"))
        self.ok(plats="cursor")  # troca de plataforma: a skill só do Claude sai da fonte (nada órfão)
        self.assertNotIn("salvar-sessao/SKILL.md", self.files(".swarm/fonte/skills"))
        self.assertIn("quadro-de-trabalho/SKILL.md", self.files(".swarm/fonte/skills"))

    def test_validate_pega_fonte_editada_e_orfa(self):
        self.ok()
        alvo = self.p(".swarm/fonte/agentes/qa.md")
        alvo.write_text(alvo.read_text(encoding="utf-8") + "\nlinha à mão\n", encoding="utf-8")
        code, out, err = run("validate", "--target", self.root, "--platforms", ALL)
        self.assertEqual(code, 1, out)
        self.assertIn(".swarm/fonte/agentes/qa.md", err)
        self.ok()  # reemite: volta
        code, out, err = run("validate", "--target", self.root, "--platforms", ALL)
        self.assertEqual(code, 0, err)
        orfa = self.p(".swarm/fonte/agentes/fantasma.md")
        orfa.write_text("<!-- %s -->\n" % GEN_TOKEN, encoding="utf-8")
        code, out, err = run("validate", "--target", self.root, "--platforms", ALL)
        self.assertEqual(code, 1, out)
        self.assertIn("órfão", err)


class TestSoPlataformasEmUso(EmitZonas):
    def test_emit_com_uma_plataforma_poda_as_outras(self):
        self.ok()
        for d in OUTRAS:
            self.assertTrue(self.files(d), "controle: %s existia" % d)
        self.assertTrue(self.files(".swarm/regeneracao/roteiros"), "controle: roteiros compartilhados existiam")
        out = self.ok(plats="claude-code")
        self.assertIn("fora de uso", out)
        for d in OUTRAS:
            self.assertFalse(self.p(d).exists(), "%s ficou (órfão)" % d)
        self.assertEqual(self.files(".swarm/regeneracao/roteiros"), [], "compartilhados das outras saem também")
        self.assertTrue(self.files(".claude/agents"), "a plataforma em uso fica")
        man = j5.loads(self.p(".swarm/regeneracao/manifesto-emit.json5").read_text(encoding="utf-8"))
        self.assertEqual({e["platform"] for e in man["files"]} - {"maps", "fonte"}, {"claude-code"})
        code, out, err = run("validate", "--target", self.root, "--platforms", "claude-code")
        self.assertEqual(code, 0, err)

    def test_bloco_gerenciado_sai_e_humano_fica(self):
        self.ok()
        agents = self.p("AGENTS.md")
        agents.write_text("# Do time\n\nregra da Ana\n\n" + agents.read_text(encoding="utf-8"), encoding="utf-8")
        self.ok(plats="claude-code")
        self.assertTrue(agents.is_file(), "arquivo com conteúdo humano não some")
        txt = agents.read_text(encoding="utf-8")
        self.assertIn("regra da Ana", txt)
        self.assertNotIn("codebase-specialists:begin", txt)
        self.assertFalse(self.p(".github/copilot-instructions.md").exists())

    def test_arquivo_humano_na_pasta_da_plataforma_removida_fica(self):
        self.ok()
        mine = self.p(".cursor/rules/da-ana.mdc")
        mine.write_text("minha regra\n", encoding="utf-8")
        self.ok(plats="claude-code")
        self.assertTrue(mine.is_file())
        self.assertEqual(self.files(".cursor"), ["rules/da-ana.mdc"], "só o humano sobrou")

    def test_volta_a_plataforma_e_reemite(self):
        self.ok()
        antes = snapshot(self.root)
        self.ok(plats="claude-code")
        self.assertFalse(self.p(".cursor").exists())
        self.ok()
        self.assertEqual(snapshot(self.root), antes, "emitir de novo com as 4 recria exatamente o que havia")

    def test_dry_run_mostra_a_poda_sem_apagar(self):
        self.ok()
        code, out, err = self.emit("--dry-run", plats="claude-code")
        self.assertEqual(code, 0, err)
        self.assertRegex(out, r"delete\s+\.cursor/")
        self.assertTrue(self.files(".cursor"))

    def test_default_vem_do_execucao_json5(self):
        exe = self.p(".swarm/projeto/execucao.json5")
        exe.parent.mkdir(parents=True, exist_ok=True)
        exe.write_text(json.dumps({"platforms": ["claude-code", "cursor"]}), encoding="utf-8")
        self.ok(plats=None)
        self.assertTrue(self.files(".claude/agents"))
        self.assertTrue(self.files(".cursor/agents"))
        for d in (".codex", ".agents", ".github"):
            self.assertFalse(self.p(d).exists(), d)
        # controle: sem o registro, o default é o do time (as 4)
        exe.unlink()
        self.ok(plats=None)
        for d in OUTRAS:
            self.assertTrue(self.files(d), d)

    def test_plataforma_desconhecida_recusa(self):
        code, out, err = self.emit(plats="claude-code,vscode")
        self.assertEqual(code, 2, out + err)


class TestContextoForaDoProduto(EmitZonas):
    def test_nada_de_agents_md_dentro_do_produto(self):
        self.ok()
        dentro = [f for f in self.files(".") if f.endswith("AGENTS.md") and f != "AGENTS.md"
                  and not f.startswith(".swarm/")]
        self.assertEqual(dentro, [])
        ctx = self.files(".swarm/projeto/contexto")
        self.assertIn("src/billing.md", ctx)
        self.assertIn("src/web.md", ctx)

    def test_contexto_aninhado_tem_o_territorio_do_dono(self):
        self.ok()
        t = self.p(".swarm/projeto/contexto/src/billing.md").read_text(encoding="utf-8")
        self.assertIn(GEN_TOKEN, t)
        self.assertIn("dev-billing", t)
        self.assertIn("Território deste diretório", t)

    def test_agents_md_da_raiz_lista_o_contexto_e_o_agente_aponta(self):
        self.ok()
        raiz = self.p("AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`.swarm/projeto/contexto/src/billing.md`", raiz)
        self.assertIn("`.swarm/projeto/contexto/src/web.md`", raiz)
        toml = self.p(".codex/agents/dev-billing.toml").read_text(encoding="utf-8")
        self.assertIn(".swarm/projeto/contexto/src/billing.md", toml)
        self.assertNotIn("src/billing/AGENTS.md", toml)

    def test_sem_codex_nao_ha_contexto(self):
        self.ok(plats="claude-code")
        self.assertEqual(self.files(".swarm/projeto/contexto"), [])
        self.assertNotIn("Contexto por pasta", self.p("CLAUDE.md").read_text(encoding="utf-8"))

    def test_codex_sem_pasta_estatica_usa_territorio_compartilhado_nas_zonas(self):
        (self.p("Dockerfile")).write_text("FROM x\nCOPY src /app/src\n", encoding="utf-8")  # pasta vai para a imagem
        self.ok(plats="codex")
        self.assertEqual(self.files(".swarm/projeto/contexto"), [
            "territorios/dev-billing.json5", "territorios/dev-web.json5", "tests.md"])  # tests/ não está na imagem
        raiz = self.p("AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`.swarm/projeto/contexto/tests.md`", raiz)
        self.assertNotIn("contexto/src/", raiz)  # src/ vai para a imagem: não ganha arquivo por pasta

    def test_contexto_removido_quando_o_agente_sai_da_pasta(self):
        self.ok()
        self.assertTrue(self.p(".swarm/projeto/contexto/src/web.md").is_file())
        team = fixture.team()
        team["agents"] = [a for a in team["agents"] if a["name"] != "dev-web"]
        for a in team["agents"]:
            a["invariants"] = [i for i in a.get("invariants") or []]
        fixture.write_team(self.root, team)
        code, out, err = self.emit()
        if code == 0:
            self.assertFalse(self.p(".swarm/projeto/contexto/src/web.md").exists())
            self.assertFalse(self.p(".swarm/projeto/contexto/src").is_dir() and
                             "web.md" in self.files(".swarm/projeto/contexto/src"))


# ------------------------------------------- D-85: alvo REAL da 0.18.0 (layout antigo) → o emit recusa e aponta o upgrade
SHA_0180 = "4a69380"
_REAL = {}


def _env_real():
    e = {k: v for k, v in os.environ.items()
         if not (k.startswith("CS_") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR")}
    e.update(GIT_AUTHOR_NAME="Ana", GIT_AUTHOR_EMAIL="ana@x", GIT_COMMITTER_NAME="Ana", GIT_COMMITTER_EMAIL="ana@x",
             PYTHONDONTWRITEBYTECODE="1")
    return e


def _ok(argv, cwd):
    import subprocess
    p = subprocess.run(argv, cwd=cwd, env=_env_real(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
    if p.returncode != 0:
        raise AssertionError("%s → %d\n%s\n%s" % (" ".join(argv), p.returncode, p.stdout.decode()[-2000:],
                                                   p.stderr.decode()[-2000:]))
    return p.stdout.decode("utf-8", "replace")


def alvo_real_0180():
    """Alvo da Ana gerado pela skill 0.18.0 REAL (`git archive 4a69380` do repositório da skill, só leitura): init,
    harness install e emit da skill antiga, commitado. Sem o archive → FALHA (não skip). Montado 1 vez por processo."""
    import io
    import subprocess
    import tarfile
    import tempfile
    if "alvo" in _REAL:
        return _REAL["alvo"]
    base = os.path.realpath(tempfile.mkdtemp(prefix="cs-d85-emit-"))
    _REAL["dir"] = base
    top = subprocess.run(["git", "-C", HERE, "rev-parse", "--show-toplevel"], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE).stdout.decode().strip()
    p = subprocess.run(["git", "-C", top or HERE, "archive", "--format=tar", SHA_0180], stdout=subprocess.PIPE,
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
    if Path(skill, "VERSION").read_text(encoding="utf-8").strip() != "0.18.0":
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
            h.update((os.readlink(q).encode("utf-8") if os.path.islink(q) else Path(q).read_bytes()) + b"\0")
    return h.hexdigest()


class TestD85LayoutAntigoRecusa(unittest.TestCase):
    """D-85: num alvo cuja .swarm/ está no layout anterior à 0.19.0, `emit` (run, --dry-run, validate, budget) recusa
    com exit 3 ANTES de ler o roster, sem escrever, citando as entradas antigas e o `cs.py upgrade`."""

    def clone(self, tag):
        src = alvo_real_0180()
        dst = os.path.join(os.path.dirname(src), "t-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        return dst

    def test_alvo_real_0180_recusa_sem_escrever(self):
        root = self.clone("recusa")
        self.assertTrue(os.path.isfile(os.path.join(root, ".swarm", "team.json5")), "fixture: não é o layout antigo")
        for extra in (["--include-emitted"], ["--dry-run"], ["validate"], ["budget"], []):
            antes = arvore_sha(root)
            code, out, err = run(*(["--target", root] + extra))
            self.assertEqual(code, 3, (extra, out, err))
            self.assertIn("cs.py upgrade", err)
            self.assertIn("cs.py upgrade --apply", err)
            self.assertIn(".swarm/team.json5", err)
            self.assertNotIn("team.json5 ausente", err)     # a mensagem enganosa de antes
            self.assertEqual(arvore_sha(root), antes, "o emit escreveu no alvo antigo: %r" % (extra,))

    def test_legado_specialists_recusa(self):
        root = fixture.make_repo()
        self.addCleanup(shutil.rmtree, root, True)
        legado = paths.LEGACY_STATE_DIR  # o nome legado vem da constante (test_swarm_dir: só na allowlist)
        os.makedirs(os.path.join(root, legado))
        Path(root, legado, "team.json5").write_text("{}\n", encoding="utf-8")
        antes = arvore_sha(root)
        code, out, err = run("--target", root, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn(legado + "/", err)
        self.assertIn("cs.py upgrade", err)
        self.assertEqual(arvore_sha(root), antes)


class TestD85ControleZonas(EmitZonas):
    def test_alvo_nas_zonas_emite_como_hoje(self):
        self.assertEqual(zonas.achados_layout_antigo(self.root), [])
        out = self.ok()
        self.assertIn("validação G7: ok", out)
        code, out, err = self.emit("--dry-run")
        self.assertEqual(code, 0, out + err)



def lista_dirs(root):
    """Diretórios do alvo (fora .git), relativos: o par explícito do sha de árvore."""
    out = []
    for d, ds, _fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != ".git")
        out += [os.path.relpath(os.path.join(d, x), root) for x in ds]
    return out


class TestD85bResiduoLegado(EmitZonas):
    """F4/F5: resíduo do diretório legado num alvo JÁ nas zonas (com `projeto/execucao.json5`): o emit recusa
    (fail-closed) dizendo que o upgrade não tem o que migrar e mandando remover à mão; arquivo sai sem barra final.
    A prova de "nada escrito" compara arquivos E diretórios."""

    def test_mkdir_vazio_muda_a_prova(self):
        antes, dirs = arvore_sha(self.root), lista_dirs(self.root)
        os.makedirs(os.path.join(self.root, "vazio"))
        self.assertNotEqual(arvore_sha(self.root), antes)
        self.assertNotEqual(lista_dirs(self.root), dirs)

    def test_residuo_dir_vazio_dir_com_conteudo_e_arquivo(self):
        legado = paths.LEGACY_STATE_DIR
        Path(self.root, ".swarm", *zonas.pasta("run.json5").split("/")).write_text(
            '{skill_version: "0.19.0"}\n', encoding="utf-8")
        lg = Path(self.root, legado)
        for forma, rotulo in (("dir", legado + "/"), ("vazio", legado + "/"), ("arquivo", legado)):
            if forma == "dir":
                lg.mkdir()
                (lg / "notas.md").write_text("resto\n", encoding="utf-8")
            elif forma == "vazio":
                lg.mkdir()
            else:
                lg.write_text("resto\n", encoding="utf-8")
            for extra in (["--include-emitted"], ["--dry-run"], ["validate"]):
                antes, dirs = arvore_sha(self.root), lista_dirs(self.root)
                code, out, err = run(*(["--target", self.root] + extra))
                self.assertEqual(code, 3, (forma, extra, out, err))
                self.assertIn(rotulo, err)
                if forma == "arquivo":
                    self.assertNotIn(legado + "/", err)
                self.assertIn("não tem o que migrar", err)
                self.assertIn("à mão", err)
                self.assertNotIn("cs.py upgrade --apply", err)
                self.assertEqual(arvore_sha(self.root), antes)
                self.assertEqual(lista_dirs(self.root), dirs)
            if lg.is_dir():
                shutil.rmtree(str(lg))
            else:
                lg.unlink()
        self.ok("--dry-run")                                   # par: sem o resíduo, emite

    def test_controle_legado_de_verdade_mantem_a_mensagem_do_upgrade(self):
        root = fixture.make_repo()
        self.addCleanup(shutil.rmtree, root, True)
        shutil.rmtree(os.path.join(root, ".swarm"))
        legado = paths.LEGACY_STATE_DIR
        os.makedirs(os.path.join(root, legado))
        Path(root, legado, "run.json5").write_text('{skill_version: "0.5.0"}\n', encoding="utf-8")
        Path(root, legado, "team.json5").write_text("{}\n", encoding="utf-8")
        code, out, err = run("--target", root, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertIn("cs.py upgrade --apply", err)
        self.assertNotIn("não tem o que migrar", err)


if __name__ == "__main__":
    unittest.main()
