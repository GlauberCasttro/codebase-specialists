"""iter35 (CA-06, D-91 item 3): o emit não escreve `.swarm/fonte/` e grava o manifesto, os backups e os conflitos na
pasta da fábrica do alvo (fora do repositório), pelo resolvedor `cslib.zonas`. As pastas nativas de cada plataforma
saem como antes; `projeto/contexto/` só existe com o Codex."""
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(HERE))
for _p in (SCRIPTS, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fixture  # noqa: E402
from cslib import fabrica  # noqa: E402
from cslib.errors import CsError  # noqa: E402
from emit import j5  # noqa: E402
from emit.apply import emit_dir, manifest_path  # noqa: E402
from test_emit import ALL, run  # noqa: E402


class TestCA06Emit(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo()
        self.addCleanup(shutil.rmtree, self.root, True)

    def ok(self, plats=ALL, *extra):
        code, out, err = run("--target", self.root, "--platforms", plats, "--include-emitted", *extra)
        self.assertEqual(code, 0, out + err)

    def test_sem_fonte_nas_4_plataformas_e_so_claude(self):
        for plats in (ALL, "claude-code"):
            self.ok(plats)
            self.assertFalse(os.path.lexists(os.path.join(self.root, ".swarm", "fonte")), plats)

    def test_validate_g7_verde_sem_a_camada_fonte(self):
        self.ok()
        code, out, err = run("validate", "--target", self.root, "--platforms", ALL)
        self.assertEqual(code, 0, out + err)

    def test_manifesto_na_pasta_da_fabrica_e_nao_no_alvo(self):
        self.ok()
        man = manifest_path(self.root)
        self.assertTrue(man.is_file())
        self.assertTrue(str(man).startswith(fabrica.pasta_fabrica(self.root) + os.sep), str(man))
        self.assertFalse(os.path.lexists(os.path.join(self.root, ".swarm", "regeneracao", "manifesto-emit.json5")))
        files = j5.loads(man.read_text(encoding="utf-8"))["files"]
        self.assertFalse([e for e in files if e["platform"] == "fonte" or "/fonte/" in e["path"]])
        self.assertTrue([e for e in files if e["platform"] == "claude-code"], "controle: o manifesto lista o Claude")

    def test_reemissao_idempotente_com_o_manifesto_na_fabrica(self):
        self.ok()
        antes = manifest_path(self.root).read_bytes()
        code, out, err = run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        self.assertIn("unchanged", out)
        self.assertEqual(manifest_path(self.root).read_bytes(), antes)

    def test_poda_de_plataforma_usa_o_manifesto_da_fabrica(self):
        self.ok()
        self.assertTrue(Path(self.root, ".cursor").is_dir())
        self.ok("claude-code")
        self.assertFalse(Path(self.root, ".cursor").exists(), "o manifesto da fábrica não guiou a poda")

    def test_pastas_nativas_e_contexto_so_com_codex(self):
        self.ok()
        for rel in (".claude/agents/dev-billing.md", ".cursor/agents/dev-billing.md",
                    ".github/agents/dev-billing.agent.md", ".codex/agents/dev-billing.toml", "AGENTS.md"):
            self.assertTrue(Path(self.root, rel).is_file(), rel)
        self.assertTrue(Path(self.root, ".swarm/projeto/contexto").is_dir())
        self.ok("claude-code")
        self.assertFalse(Path(self.root, ".swarm/projeto/contexto").exists(), "projeto/contexto/ sem o Codex")

    def test_backups_e_conflitos_na_pasta_da_fabrica(self):
        self.ok()
        Path(self.root, ".claude/agents/dev-billing.md").write_text("# do time\n", encoding="utf-8")
        code, out, err = run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(code, 3, out + err)
        self.assertTrue((emit_dir(self.root) / "conflicts/.claude/agents/dev-billing.md.proposed").is_file())
        self.assertFalse(os.path.lexists(os.path.join(self.root, ".swarm", "regeneracao", "emit")))

    def test_roteiros_no_conhecimento_e_nada_em_regeneracao_no_alvo(self):
        """D-105: os roteiros por agente (S4 compartilhado, lido em uso pelos cartões de Cursor, Copilot e Codex)
        nascem em `.swarm/projeto/conhecimento/roteiros/<agente>.json5`; `.swarm/regeneracao/` não nasce no alvo."""
        self.ok()
        rot = Path(self.root, ".swarm", "projeto", "conhecimento", "roteiros")
        agentes = sorted(f.stem for f in rot.glob("*.json5")) if rot.is_dir() else []
        self.assertTrue(agentes, "roteiros por agente fora de projeto/conhecimento/roteiros/")
        self.assertFalse(os.path.lexists(os.path.join(self.root, ".swarm", "regeneracao")), "regeneracao/ no alvo")
        for ag in agentes:
            novo = ".swarm/projeto/conhecimento/roteiros/%s.json5" % ag
            for card in (".cursor/agents/%s.md" % ag, ".github/agents/%s.agent.md" % ag, ".codex/agents/%s.toml" % ag):
                texto = Path(self.root, card).read_text(encoding="utf-8")
                self.assertIn(novo, texto, "%s não aponta para o roteiro novo" % card)
                self.assertNotIn("regeneracao/roteiros", texto, card)

    def test_validate_so_claude_nao_acusa_os_roteiros_dentro_do_conhecimento(self):
        """Os roteiros são do grupo compartilhado (Cursor/Copilot/Codex), agora DENTRO de projeto/conhecimento/ (zona
        dos mapas, sempre governada): o G7 de uma emissão só-Claude não os toma por órfãos, como antes da D-105."""
        self.ok()
        code, out, err = run("validate", "--target", self.root, "--platforms", "claude-code")
        self.assertEqual(code, 0, out + err)
        orfao = Path(self.root, ".swarm/projeto/conhecimento/roteiros/fantasma.json5")  # controle: órfão de verdade
        orfao.write_text(Path(self.root, ".swarm/projeto/conhecimento/roteiros/dev-billing.json5").read_text(
            encoding="utf-8"), encoding="utf-8")
        code, out, err = run("validate", "--target", self.root, "--platforms", ALL)
        self.assertEqual(code, 1, out)
        self.assertIn("fantasma.json5", err)


def _snap(d):
    out = []
    for base, _dirs, files in os.walk(d):
        out += [os.path.relpath(os.path.join(base, f), d) for f in files]
    return sorted(out)


class TestCA07TravaDoEmit(unittest.TestCase):
    """CA-07 (reabertura pela REVIEW): manifesto, backups (.bak/.diff) e conflitos (.proposed/.diff) do emit passam
    pela trava de escrita (`paths.ensure_inside_specialists`): com a pasta da fábrica apontando (symlink) para OUTRO
    alvo, o emit recusa com erro e não grava nada lá — nem os artefatos no próprio alvo."""

    def setUp(self):
        self.root = fixture.make_repo()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.outro = fixture.make_repo()  # segundo alvo temporário (o destino do symlink)
        self.addCleanup(shutil.rmtree, self.outro, True)
        self.fora = os.path.join(self.outro, "fora")

    def regeneracao_para_fora(self):
        """`<pasta da fábrica>/regeneracao` vira symlink para o outro alvo (o rastro já existente vai junto)."""
        reg = os.path.join(fabrica.pasta_fabrica(self.root), "regeneracao")
        if os.path.isdir(reg):
            shutil.move(reg, self.fora)
        else:
            os.makedirs(self.fora)
            os.makedirs(os.path.dirname(reg), exist_ok=True)
        os.symlink(self.fora, reg)

    def emit_para_fora(self):
        """`<pasta da fábrica>/regeneracao/emit` (backups/ e conflicts/) vira symlink para o outro alvo."""
        os.makedirs(self.fora)
        d = str(emit_dir(self.root))
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        os.symlink(self.fora, d)

    def test_manifesto_com_regeneracao_symlink_para_outro_alvo_recusa(self):
        self.regeneracao_para_fora()
        antes = _snap(self.fora)
        with self.assertRaises(CsError):
            run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(_snap(self.fora), antes, "gravou o manifesto no outro alvo")
        self.assertFalse(os.path.lexists(os.path.join(self.root, ".claude", "agents", "dev-billing.md")),
                         "a recusa deixou artefato emitido no alvo")

    def test_backup_com_emit_symlink_para_outro_alvo_recusa(self):
        code, out, err = run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        humano = Path(self.root, ".claude/agents/dev-billing.md")
        humano.write_text("# do time\n", encoding="utf-8")
        self.emit_para_fora()
        with self.assertRaises(CsError):
            run("--target", self.root, "--platforms", ALL, "--include-emitted", "--force")
        self.assertEqual(_snap(self.fora), [], "gravou o .bak/.diff no outro alvo")
        self.assertEqual(humano.read_text(encoding="utf-8"), "# do time\n", "sobrescreveu sem backup")

    def test_conflito_com_emit_symlink_para_outro_alvo_recusa(self):
        code, out, err = run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        Path(self.root, ".claude/agents/dev-billing.md").write_text("# do time\n", encoding="utf-8")
        self.emit_para_fora()
        with self.assertRaises(CsError):
            run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(_snap(self.fora), [], "gravou o .proposed/.diff no outro alvo")

    def test_por_cli_sai_diferente_de_zero(self):
        self.regeneracao_para_fora()
        antes = _snap(self.fora)
        e = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        e.pop("CLAUDE_PROJECT_DIR", None)
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", self.root, "emit",
                            "--platforms", ALL, "--include-emitted"], cwd=self.root, env=e,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        err = p.stderr.decode("utf-8", "replace")
        self.assertNotEqual(p.returncode, 0, err)
        self.assertNotIn("Traceback", err)
        self.assertNotIn("G7: ok", p.stdout.decode("utf-8", "replace"))
        self.assertEqual(_snap(self.fora), antes, "gravou no outro alvo")

    def test_sem_symlink_backup_e_manifesto_continuam_na_fabrica(self):
        code, out, err = run("--target", self.root, "--platforms", ALL, "--include-emitted")
        self.assertEqual(code, 0, out + err)
        Path(self.root, ".claude/agents/dev-billing.md").write_text("# do time\n", encoding="utf-8")
        code, out, err = run("--target", self.root, "--platforms", ALL, "--include-emitted", "--force")
        self.assertEqual(code, 0, out + err)
        bk = emit_dir(self.root) / "backups" / ".claude" / "agents"
        nomes = sorted(os.listdir(str(bk)))
        self.assertTrue([n for n in nomes if n.endswith(".bak")] and [n for n in nomes if n.endswith(".diff")], nomes)
        self.assertTrue(manifest_path(self.root).is_file())


if __name__ == "__main__":
    unittest.main()
