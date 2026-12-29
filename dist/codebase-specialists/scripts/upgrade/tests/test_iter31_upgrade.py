"""iter31 task 12 — kind `mover-para-zonas` do upgrade (CA-14): catálogo, consolidação, mover idempotente e byte a byte.

Fixtures sintéticas (pessoa = "Ana"); o fim a fim com alvo antigo real é do oráculo (registro interno das rodadas)."""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

_HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(_HERE))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from cslib import zonas  # noqa: E402
from upgrade import core, version as V  # noqa: E402

EVENTOS = b'{"seq":0,"ts":"2026-01-01T00:00:00Z"}\n{"seq":1,"ts":"2026-01-02T00:00:00Z"}\n'
APROV = b'{"by":"Ana","note":"roster da Ana","agents":["dev-x","reviewer"]}\n'


def sha(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def rb(p):
    with open(p, "rb") as fh:
        return fh.read()


def rt(p):
    return rb(p).decode("utf-8")


def w(root, rel, data):
    p = os.path.join(root, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    return p


CONFIG = """// config.json5 do harness (protegido)
{
 lead_write_allow: [".swarm/", "docs/state/"],
 protected: [
  ".swarm/state/",
  ".swarm/harness/",
  ".swarm/bin/",
  ".swarm/memory/",
  ".git/",
 ],
 schema_version: 1,
}
"""


def alvo_antigo(tmp):
    """`.swarm/` no layout de antes da 0.19.0 (0.17/0.18) com dado, mecanismo e um resto sem entrada no mapa."""
    w(tmp, ".swarm/events.jsonl", EVENTOS)
    w(tmp, ".swarm/team-approvals.jsonl", APROV)
    w(tmp, ".swarm/interview.jsonl", '{"q":"a Ana disse"}\n')
    w(tmp, ".swarm/run.json5", "{skill_version: \"0.17.0\"}\n")
    w(tmp, ".swarm/team.json5", "{agents: [\n {\n  name: \"reviewer\",\n  reads: [\".swarm/facts/stack.json5\"],\n }\n]}\n")
    w(tmp, ".swarm/facts/stack.json5", "{x: 1}\n")
    w(tmp, ".swarm/facts/inventory.json5", "{inv: 1}\n")
    w(tmp, ".swarm/knowledge/invariants/reviewer.json5", "{r: 1}\n")
    w(tmp, ".swarm/knowledge/deps.json5", "{d: \".swarm/knowledge/tree.json5\"}\n")
    w(tmp, ".swarm/state/item-da-ana.json", "{\"id\": \"TSK-001\"}\n")
    w(tmp, ".swarm/state/memory/agents/dev-x.json5", "{lic: \"zebrafrete\"}\n")
    w(tmp, ".swarm/memory/.lock", "")
    w(tmp, ".swarm/backlog/epicos/EPC-001/epico.json", "{}\n")
    w(tmp, ".swarm/archive/x.json", "{}\n")
    w(tmp, ".swarm/INDEX.md", "# indice\n")
    w(tmp, ".swarm/playbooks/dev-x.json5", "{}\n")
    w(tmp, ".swarm/emit/manifest.json5", "{files: []}\n")
    w(tmp, ".swarm/bin/cs-state", "#!/bin/sh\n")
    w(tmp, ".swarm/harness/hcore.py", "# motor antigo\n")
    w(tmp, ".swarm/harness/adapters/cursor.md", "x\n")
    w(tmp, ".swarm/harness/config.json5", CONFIG)
    w(tmp, ".swarm/.engine/projection.json", "{}\n")
    w(tmp, ".swarm/backups/upgrade-0.16.0-0.17.0/manifest.json5", "{}\n")
    w(tmp, ".swarm/emit/rascunho.txt", "sem entrada no mapa\n")


class Base(unittest.TestCase):
    def setUp(self):
        _fabrica_no_ambiente(self)
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter31-up-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.out = []
        self.say = self.out.append

    def sw(self, rel):
        return os.path.join(self.tmp, ".swarm", *rel.split("/"))


class TestCatalogoEOrdem(unittest.TestCase):
    def test_kind_conhecido_e_sem_parametros(self):
        self.assertIn("mover-para-zonas", V.KINDS)
        cat = {"version": "0.19.0", "migrations": [
            {"to": "0.19.0", "why": "w", "actions": [{"kind": "mover-para-zonas"}]}]}
        self.assertEqual(V.validate_catalog(cat), [])
        cat["migrations"][0]["actions"] = [{"kind": "mover-para-zonas", "from": "x"}]
        self.assertTrue(any("não aceita parâmetros" in e for e in V.validate_catalog(cat)))

    def test_consolidate_uma_vez_e_depois_do_rename_antes_do_harness(self):
        migs = [{"to": "0.18.0", "actions": [{"kind": "harness"}]},
                {"to": "0.19.0", "actions": [{"kind": "mover-para-zonas"}, {"kind": "harness"}, {"kind": "emit"}]},
                {"to": "0.19.1", "actions": [{"kind": "mover-para-zonas"}]}]
        kinds = [a["kind"] for a in core.consolidate(migs)]
        self.assertEqual(kinds, ["mover-para-zonas", "harness", "emit"])
        migs.insert(0, {"to": "0.8.0", "actions": [{"kind": "rename-dir"}]})
        kinds = [a["kind"] for a in core.consolidate(migs)]
        self.assertEqual(kinds[:2], ["rename-dir", "mover-para-zonas"])

    def test_describe_cita_o_kind_e_e_explicito(self):
        self.assertTrue(core.describe({"kind": "mover-para-zonas"}).startswith("mover-para-zonas:"))
        self.assertIn("mover-para-zonas", core.EXPLICIT_KINDS)

    def test_sem_segunda_tabela_de_caminhos(self):
        src = rt(os.path.join(SCRIPTS, "upgrade", "core.py"))
        for lit in ("trabalho/estado", "projeto/fatos", "regeneracao/inventario", "motor/comandos"):
            self.assertNotIn(lit, src, "o mapa de pastas vem só de nomes.json5 (cslib.zonas)")


class TestMover(Base):
    def test_layout_antigo_e_movido_pelo_mapa_com_bytes_intactos(self):
        alvo_antigo(self.tmp)
        self.assertTrue(core.layout_antigo(self.tmp))
        antes = {zonas.pasta(r): sha(self.sw(r)) for r in (
            "events.jsonl", "team-approvals.jsonl", "interview.jsonl", "facts/stack.json5", "facts/inventory.json5",
            "state/item-da-ana.json", "state/memory/agents/dev-x.json5", "backlog/epicos/EPC-001/epico.json",
            "archive/x.json", "INDEX.md", "playbooks/dev-x.json5")}
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        for rel, h in antes.items():
            self.assertEqual(sha(self.sw(rel)), h, rel)
        self.assertEqual(rb(self.sw("trabalho/eventos.jsonl")), EVENTOS)
        self.assertEqual(rb(self.sw("projeto/aprovacoes/team-approvals.jsonl")), APROV)
        self.assertTrue(os.path.isfile(self.sw("projeto/conhecimento/inventario.json5")))
        self.assertTrue(os.path.isfile(self.sw("trabalho/memoria/agents/dev-x.json5")))
        self.assertTrue(os.path.isfile(self.sw("trabalho/copias/upgrade-0.16.0-0.17.0/manifest.json5")))
        self.assertTrue(os.path.isfile(self.sw("regeneracao/manifesto-emit.json5")))
        for velho in ("events.jsonl", "facts", "state", "knowledge", "memory", "backlog", "archive", "bin", "harness",
                      "team.json5", "run.json5", "INDEX.md", "playbooks", "backups"):
            self.assertFalse(os.path.lexists(self.sw(velho)), "resto: " + velho)
        self.assertTrue(os.path.isfile(self.sw(".engine/projection.json")), "fixa não move")

    def test_mecanismo_antigo_sai_e_config_e_o_unico_dado_de_harness(self):
        alvo_antigo(self.tmp)
        core.do_mover(self.tmp, self.say)
        self.assertFalse(os.path.exists(self.sw("motor/comandos/cs-state")))
        self.assertFalse(os.path.exists(self.sw("motor/harness/hcore.py")))
        self.assertTrue(os.path.isfile(self.sw("motor/harness/config.json5")))

    def test_config_ganha_caminhos_das_zonas_e_mantem_os_antigos(self):
        alvo_antigo(self.tmp)
        core.do_mover(self.tmp, self.say)
        txt = rt(self.sw("motor/harness/config.json5"))
        self.assertIn(".swarm/state/", txt)                    # o antigo fica (fail-closed)
        self.assertIn(".swarm/trabalho/estado/", txt)
        self.assertIn(".swarm/motor/harness/", txt)
        self.assertIn(".swarm/motor/comandos/", txt)
        self.assertIn(".swarm/trabalho/memoria/", txt)
        self.assertEqual(txt.count(".swarm/trabalho/estado/"), 1)

    def test_reviewer_vira_revisor_nos_dados_por_agente(self):
        alvo_antigo(self.tmp)
        rec = {}
        core.do_mover(self.tmp, self.say, rec)
        self.assertTrue(os.path.isfile(self.sw("projeto/conhecimento/invariants/revisor.json5")))
        self.assertFalse(os.path.exists(self.sw("projeto/conhecimento/invariants/reviewer.json5")))
        team = rt(self.sw("projeto/time.json5"))
        self.assertIn('name: "revisor"', team)
        self.assertNotIn('name: "reviewer"', team)
        self.assertTrue(rec.get("agente"))
        self.assertEqual(rb(self.sw("projeto/aprovacoes/team-approvals.jsonl")), APROV,
                         "o registro humano do roster não é reescrito")

    def test_referencias_de_caminho_nos_dados_do_emit(self):
        alvo_antigo(self.tmp)
        core.do_mover(self.tmp, self.say)
        team = rt(self.sw("projeto/time.json5"))
        self.assertIn(".swarm/projeto/fatos/stack.json5", team)
        self.assertNotIn(".swarm/facts/", team)
        deps = rt(self.sw("projeto/conhecimento/deps.json5"))
        self.assertIn(".swarm/projeto/conhecimento/tree.json5", deps)

    def test_segunda_execucao_nao_muda_nada(self):
        alvo_antigo(self.tmp)
        core.do_mover(self.tmp, self.say)

        def snap():
            return {os.path.relpath(os.path.join(d, f), self.tmp): sha(os.path.join(d, f))
                    for d, _, fs in os.walk(self.tmp) for f in fs}
        antes = snap()
        self.assertFalse(core.layout_antigo(self.tmp))
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        self.assertEqual(snap(), antes)

    def test_conflito_de_dado_diferente_recusa_sem_escrever(self):
        alvo_antigo(self.tmp)
        w(self.tmp, ".swarm/trabalho/eventos.jsonl", b"outro\n")
        antes = sha(self.sw("events.jsonl"))
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertFalse(ok)
        self.assertIn("existem e diferem", why)
        self.assertEqual(sha(self.sw("events.jsonl")), antes)
        self.assertEqual(rb(self.sw("trabalho/eventos.jsonl")), b"outro\n")

    def test_destino_identico_e_aceito(self):
        alvo_antigo(self.tmp)
        w(self.tmp, ".swarm/trabalho/eventos.jsonl", EVENTOS)
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        self.assertFalse(os.path.exists(self.sw("events.jsonl")))

    def test_resto_sem_entrada_no_mapa_fica_e_e_avisado(self):
        alvo_antigo(self.tmp)
        core.do_mover(self.tmp, self.say)
        self.assertTrue(os.path.isfile(self.sw("emit/rascunho.txt")))
        self.assertTrue(any("sem entrada no mapa" in l for l in self.out))

    def test_plano_nao_escreve(self):
        alvo_antigo(self.tmp)
        antes = {os.path.join(d, f) for d, _, fs in os.walk(self.tmp) for f in fs}
        linhas = core.mover_linhas(self.tmp)
        self.assertTrue(any("→" in l for l in linhas))
        self.assertEqual({os.path.join(d, f) for d, _, fs in os.walk(self.tmp) for f in fs}, antes)

    def test_zonas_sem_layout_antigo_nao_faz_nada(self):
        w(self.tmp, ".swarm/trabalho/eventos.jsonl", EVENTOS)
        self.assertFalse(core.layout_antigo(self.tmp))
        ok, _ = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok)
        self.assertTrue(any("nada a mover" in l for l in self.out))


class TestLayoutEBackup(Base):
    def test_run_lido_nas_zonas_e_no_layout_antigo(self):
        w(self.tmp, ".swarm/projeto/execucao.json5", "{skill_version: \"0.19.0\"}\n")
        self.assertEqual(core.read_run(self.tmp)["skill_version"], "0.19.0")
        shutil.rmtree(os.path.join(self.tmp, ".swarm"))
        w(self.tmp, ".swarm/run.json5", "{skill_version: \"0.17.0\"}\n")
        self.assertEqual(core.read_run(self.tmp)["skill_version"], "0.17.0")

    def test_backup_mora_em_trabalho_copias_e_fica_fora_do_backup(self):
        alvo_antigo(self.tmp)
        rel = core.backup_rel(self.tmp, "0.17.0", "0.19.0")
        self.assertEqual(rel, "fabrica:copias/upgrade-0.17.0-0.19.0")       # o backup mora na pasta da fábrica
        core.make_backup(self.tmp, rel, [])
        bk = core.backup_abs(self.tmp, rel)
        self.assertFalse(bk.startswith(self.tmp + os.sep), "o backup do upgrade ficou dentro do repositório")
        self.assertTrue(os.path.isfile(os.path.join(bk, "specialists", "events.jsonl")))
        self.assertFalse(os.path.exists(os.path.join(bk, "specialists", "backups")))

    def test_restaurar_devolve_o_layout_antigo_e_os_backups_de_antes(self):
        alvo_antigo(self.tmp)
        rel = core.backup_rel(self.tmp, "0.17.0", "0.19.0")
        manifest = core.make_backup(self.tmp, rel, [])
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        core.restore_backup(self.tmp, rel, manifest)
        self.assertEqual(rb(self.sw("events.jsonl")), EVENTOS)
        self.assertTrue(os.path.isfile(self.sw("harness/hcore.py")))
        self.assertTrue(os.path.isfile(self.sw("backups/upgrade-0.16.0-0.17.0/manifest.json5")))
        self.assertFalse(os.path.exists(self.sw("trabalho/eventos.jsonl")))


class TestCiclo2(Base):
    """Revisão do ciclo 1 (findings 2, 4, 5, 6 e 7), em fixture sintética sem git."""

    def test_f2_restauracao_preserva_tmp_e_git_aninhado_movidos_pelo_mover(self):
        alvo_antigo(self.tmp)
        w(self.tmp, ".swarm/tmp/clone-exame/.git/HEAD", "ref: refs/heads/main\n")
        w(self.tmp, ".swarm/tmp/clone-exame/codigo.py", "print('Ana')\n")
        w(self.tmp, ".swarm/knowledge/repo-aninhado/.git/HEAD", "ref: refs/heads/dev\n")
        w(self.tmp, ".swarm/knowledge/repo-aninhado/LEIA.md", "repo da Ana\n")
        rel = core.backup_rel(self.tmp, "0.17.0", "0.19.0")
        manifest = core.make_backup(self.tmp, rel, [])
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        core.restore_backup(self.tmp, rel, manifest)
        for r, data in ((".swarm/tmp/clone-exame/.git/HEAD", b"ref: refs/heads/main\n"),
                        (".swarm/tmp/clone-exame/codigo.py", b"print('Ana')\n"),
                        (".swarm/knowledge/repo-aninhado/.git/HEAD", b"ref: refs/heads/dev\n"),
                        (".swarm/knowledge/repo-aninhado/LEIA.md", b"repo da Ana\n")):
            p = os.path.join(self.tmp, *r.split("/"))
            self.assertTrue(os.path.isfile(p), "sumiu na restauração: " + r)
            self.assertEqual(rb(p), data, r)
        self.assertFalse(os.path.lexists(self.sw("trabalho/temporario")), "o tmp volta ao lugar de antes")

    def test_f4_arquivo_do_usuario_em_bin_e_harness_nao_e_apagado(self):
        alvo_antigo(self.tmp)
        w(self.tmp, ".swarm/bin/meu.sh", "#!/bin/sh\necho Ana\n")
        w(self.tmp, ".swarm/harness/nota-da-ana.md", "nota da Ana\n")
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        self.assertEqual(rb(self.sw("motor/comandos/meu.sh")), b"#!/bin/sh\necho Ana\n")
        self.assertEqual(rb(self.sw("motor/harness/nota-da-ana.md")), b"nota da Ana\n")
        self.assertFalse(os.path.exists(self.sw("motor/comandos/cs-state")), "o que o motor antigo instalou sai")
        self.assertFalse(os.path.exists(self.sw("motor/harness/hcore.py")))
        self.assertFalse(os.path.exists(self.sw("motor/harness/adapters/cursor.md")))
        txt = "\n".join(self.out)
        self.assertIn("bin/meu.sh", txt, "aviso nominal")
        self.assertIn("harness/nota-da-ana.md", txt, "aviso nominal")
        self.assertFalse(core.layout_antigo(self.tmp))

    def test_f4_manifesto_do_motor_antigo_decide_o_que_ele_instalou(self):
        alvo_antigo(self.tmp)
        w(self.tmp, ".swarm/harness/MANIFEST.json5", '{files: {"so-do-antigo.py": "x"}, version: "0.17.0"}\n')
        w(self.tmp, ".swarm/harness/so-do-antigo.py", "# motor antigo\n")
        ok, why = core.do_mover(self.tmp, self.say)
        self.assertTrue(ok, why)
        self.assertFalse(os.path.exists(self.sw("motor/harness/so-do-antigo.py")))
        self.assertFalse(os.path.exists(self.sw("motor/harness/MANIFEST.json5")))

    def test_f5_config_migrado_ganha_o_protegido_do_default_atual(self):
        alvo_antigo(self.tmp)
        core.do_mover(self.tmp, self.say)
        from cslib import json5io
        cfg = json5io.read(self.sw("motor/harness/config.json5"))
        eng = os.path.join(SCRIPTS, "harness", "engine")
        if eng not in sys.path:
            sys.path.insert(0, eng)
        import hcore
        for x in hcore.DEFAULT_CONFIG["protected"]:
            self.assertIn(x, cfg["protected"], "faltou o protegido do default: " + x)
        self.assertIn(".swarm/projeto/aprovacoes/", cfg["protected"])
        self.assertIn(".swarm/motor/", cfg["protected"])
        # o default não amplia permissão: lead_write_allow só ganha o equivalente das zonas do que já havia
        self.assertEqual([x for x in cfg["lead_write_allow"] if not x.startswith(".swarm/")], ["docs/state/"])

    def test_f6_aviso_de_team_approve_no_plano_e_na_saida(self):
        alvo_antigo(self.tmp)
        self.assertTrue(any("team approve" in l for l in core.mover_linhas(self.tmp)), "plano sem o aviso")
        core.do_mover(self.tmp, self.say)
        self.assertTrue(any("team approve" in l for l in self.out), "saída sem o aviso")

    def test_f7_plano_mostra_o_destino_real_do_manifesto_do_emit(self):
        alvo_antigo(self.tmp)
        linhas = core.mover_linhas(self.tmp)
        self.assertIn(".swarm/emit/manifest.json5 → .swarm/regeneracao/manifesto-emit.json5 (move; bytes intactos)",
                      linhas)
        for l in linhas:
            m = re.match(r"^(\S+) → (\S+) ", l)
            if m:
                self.assertNotEqual(m.group(1), m.group(2), "linha falsa: " + l)
        self.assertTrue(any(l.startswith(".swarm/facts/inventory.json5 → .swarm/projeto/conhecimento/inventario.json5")
                            for l in linhas), linhas)


# ---------------------------------------------------------------- ponta a ponta: alvo git REAL da 0.17.0
OLD_COMMIT = "6ebc4d7"
GIT_ENV = {"GIT_AUTHOR_NAME": "Ana", "GIT_AUTHOR_EMAIL": "ana@x", "GIT_COMMITTER_NAME": "Ana",
           "GIT_COMMITTER_EMAIL": "ana@x"}
_E2E = {}


def _fabrica_dir():
    """Pasta-raiz das fábricas dos testes: a do ambiente, ou uma temporária (o produto nunca grava no HOME real)."""
    d = os.environ.get("CS_FABRICA_DIR")
    if not d:
        if "fab" not in _E2E:
            _E2E["fab"] = tempfile.mkdtemp(prefix="cs-fab-iter31-")
        d = _E2E["fab"]
    return d


def _fabrica_no_ambiente(case):
    """Testes em processo (core.make_backup/apply) gravam o backup na fábrica: aponta CS_FABRICA_DIR para a pasta
    temporária dos testes (nunca o HOME real) e desfaz ao fim."""
    p = mock.patch.dict(os.environ, {"CS_FABRICA_DIR": _fabrica_dir()})
    p.start()
    case.addCleanup(p.stop)


def _env():
    e = {k: v for k, v in os.environ.items()
         if not (k.startswith("CS_") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR")}
    e.update(GIT_ENV, PYTHONDONTWRITEBYTECODE="1", CS_FABRICA_DIR=_fabrica_dir())
    return e


def _run(argv, cwd):
    import subprocess
    p = subprocess.run(argv, cwd=cwd, env=_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=900)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def _ok(argv, cwd):
    rc, out, err = _run(argv, cwd)
    if rc != 0:
        raise AssertionError("%s → %d\n%s\n%s" % (" ".join(argv), rc, out[-2000:], err[-2000:]))
    return out


def _old_skill(base):
    """skill 0.17.0 REAL: $CS_SKILL_0170_DIR ou `git archive 6ebc4d7` do repositório da skill (só leitura). Nome
    próprio: o $CS_OLD_SKILL_DIR de harness/tests/test_iter19_estado.py é a skill 0.10.1."""
    import io
    import subprocess
    import tarfile
    d = os.environ.get("CS_SKILL_0170_DIR")
    if d:
        return os.path.realpath(d)
    top = subprocess.run(["git", "-C", _HERE, "rev-parse", "--show-toplevel"], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE).stdout.decode().strip()
    p = subprocess.run(["git", "-C", top or _HERE, "archive", "--format=tar", OLD_COMMIT], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if p.returncode != 0 or not p.stdout:
        raise AssertionError("skill 0.17.0 indisponível (git archive %s; defina $CS_SKILL_0170_DIR): %s"
                             % (OLD_COMMIT, p.stderr.decode("utf-8", "replace")))
    d = os.path.join(base, "skill-0.17.0")
    os.makedirs(d)
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
        if hasattr(tarfile, "data_filter"):
            tf.extractall(d, filter="data")
        else:
            tf.extractall(d)
    return d


def alvo_git_antigo(previos=None):
    """Alvo da Ana gerado pela skill 0.17.0 (git + hook do pre-commit), commitado PELO hook. Montado uma vez por
    `previos` ({rel: bytes} que a Ana já tinha commitado ANTES do hook existir; sem bypass do hook)."""
    chave = "base" if not previos else "base-" + "|".join(sorted(previos))
    if chave in _E2E:
        return _E2E[chave]
    if "dir" not in _E2E:
        _E2E["dir"] = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter31-e2e-"))
    base = os.path.join(_E2E["dir"], "m%d" % len([k for k in _E2E if k.startswith("base")]))
    os.makedirs(base)
    old = _E2E.get("old") or _old_skill(_E2E["dir"])
    _E2E["old"] = old
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); sys.path.insert(0, %r);"
            "import fixture; print(fixture.make_repo())"
            % (os.path.join(old, "scripts"), os.path.join(old, "scripts", "emit", "tests")))
    out = _ok([sys.executable, "-c", code], base)
    root = os.path.join(base, "alvo")
    shutil.move(out.strip().splitlines()[-1], root)
    for rel, dados in sorted((previos or {}).items()):
        p = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as fh:
            fh.write(dados)
    _ok(["git", "init", "-q"], root)
    _ok(["git", "add", "-A"], root)
    _ok(["git", "commit", "-q", "-m", "produto da Ana"], root)
    cs_old = os.path.join(old, "scripts", "cs.py")
    _ok([sys.executable, cs_old, "--target", root, "init", "--platforms", "claude-code,cursor"], root)
    _ok([sys.executable, cs_old, "--target", root, "harness", "install", "--include-emitted", "--git-hook",
         "--platforms", "cursor"], root)
    _ok([sys.executable, cs_old, "--target", root, "emit", "--include-emitted"], root)
    _ok(["git", "add", "-A"], root)
    _ok(["git", "commit", "-q", "-m", "gerado pela skill 0.17.0"], root)      # pelo hook
    _E2E[chave] = root
    return root


def tearDownModule():
    if "dir" in _E2E:
        shutil.rmtree(_E2E["dir"], ignore_errors=True)
    if "fab" in _E2E:
        shutil.rmtree(_E2E["fab"], ignore_errors=True)


class TestPontaAPontaGit(unittest.TestCase):
    """findings 1 e 3: o alvo git migrado commita PELO hook; config enfraquecido à mão não é atestado."""

    def clone(self, tag, previos=None):
        src = alvo_git_antigo(previos)
        dst = os.path.join(os.path.dirname(src), "t-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        return dst

    def upgrade(self, root):
        return _run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", root, "upgrade", "--apply",
                     "--include-emitted"], root)

    def test_f3_alvo_migrado_commita_pelo_hook(self):
        root = self.clone("commit")
        rc, out, err = self.upgrade(root)
        self.assertEqual(rc, 0, (out + err)[-3000:])
        _ok(["git", "add", "-A"], root)
        rc, out, err = _run(["git", "commit", "-q", "-m", "upgrade 0.19.0"], root)      # SEM --no-verify
        fora = "\n".join(l for l in (out + err).splitlines() if "FORA" in l)
        self.assertEqual(rc, 0, "commit pelo hook recusado:\n%s" % (fora[:4000] or (out + err)[-3000:]))
        rc, out, err = self.upgrade(root)                      # 2ª execução: nada muda
        self.assertEqual(rc, 0, (out + err)[-2000:])
        self.assertEqual(_ok(["git", "status", "--porcelain"], root).strip(), "")

    def test_f1_config_enfraquecido_a_mao_nao_e_atestado(self):
        root = self.clone("config")
        cfg = os.path.join(root, ".swarm", "harness", "config.json5")
        txt = rt(cfg)
        self.assertIn('  ".swarm/state/",\n', txt)
        with open(cfg, "w", encoding="utf-8") as fh:
            fh.write(txt.replace('  ".swarm/state/",\n', "", 1))       # a Ana tira o estado do protegido (sem commit)
        rc, out, err = self.upgrade(root)
        self.assertEqual(rc, 0, (out + err)[-3000:])
        self.assertTrue(any("não atestado" in l and "config.json5" in l for l in (out + err).splitlines()),
                        "aviso nominal do config não atestado:\n" + (out + err)[-3000:])
        novo = ".swarm/%s" % zonas.pasta("harness/config.json5")
        _ok(["git", "add", novo], root)
        rc, out, err = _run(["git", "commit", "-q", "-m", "config enfraquecido"], root)   # SEM --no-verify
        self.assertNotEqual(rc, 0, "o hook aceitou o config enfraquecido à mão:\n" + (out + err)[-2000:])

    def test_fa_manifesto_antigo_editado_na_arvore_nao_libera_apagar_arquivo_do_usuario(self):
        """finding A (revisão c2): o "instalado pelo motor" vem do manifesto do HEAD; o MANIFEST antigo editado na
        árvore (sem commit) não transforma arquivo commitado da Ana em arquivo do motor."""
        nota_rel = ".swarm/harness/nota-da-ana.md"
        dados = b"# nota da Ana\nnao apagar\n"
        root = self.clone("manifesto", {nota_rel: dados})          # commitada pela Ana (antes do hook existir)
        nota = os.path.join(root, *nota_rel.split("/"))
        self.assertEqual(rb(nota), dados)
        self.assertEqual(_ok(["git", "ls-files", "--", nota_rel], root).strip(), nota_rel)
        os.remove(nota)                                            # sem o upgrade, o hook recusa apagar a nota
        _ok(["git", "add", "-A", "--", nota_rel], root)
        rc, out, err = _run(["git", "commit", "-q", "-m", "apaga a nota"], root)   # SEM --no-verify
        self.assertNotEqual(rc, 0, "o hook já aceitava apagar a nota:\n" + (out + err)[-2000:])
        _ok(["git", "reset", "-q", "--", nota_rel], root)
        _ok(["git", "checkout", "--", nota_rel], root)
        man = os.path.join(root, ".swarm", "harness", "MANIFEST.json5")
        txt = rt(man)
        m = re.search(r'(["\']?files["\']?\s*:\s*\{)', txt)
        self.assertIsNotNone(m, "manifesto antigo sem `files`:\n" + txt[:800])
        with open(man, "w", encoding="utf-8") as fh:                           # edição na árvore, SEM commit
            fh.write(txt[:m.end()] + '\n    "nota-da-ana.md": {"sha256": "%s"},' % hashlib.sha256(dados).hexdigest()
                     + txt[m.end():])
        rc, out, err = self.upgrade(root)
        self.assertEqual(rc, 0, (out + err)[-3000:])
        dest = os.path.join(root, ".swarm", *zonas.pasta("harness/nota-da-ana.md").split("/"))
        self.assertTrue(os.path.isfile(dest), "a nota da Ana foi apagada:\n" + (out + err)[-3000:])
        self.assertEqual(rb(dest), dados)
        linhas = (out + err).splitlines()
        self.assertTrue(any("AVISO" in l and "nota-da-ana.md" in l for l in linhas),
                        "sem aviso nominal da nota:\n" + (out + err)[-3000:])
        self.assertTrue(any("AVISO" in l and "MANIFEST.json5" in l and "HEAD" in l for l in linhas),
                        "sem aviso nominal do manifesto editado:\n" + (out + err)[-3000:])
        _ok(["git", "add", "-A", "--", nota_rel], root)                         # só a remoção da nota
        rc, out, err = _run(["git", "commit", "-q", "-m", "apaga a nota"], root)   # SEM --no-verify
        self.assertNotEqual(rc, 0, "o hook aceitou remover a nota da Ana:\n" + (out + err)[-2000:])
        self.assertIn("nota-da-ana.md", out + err)


    def test_fb_arquivo_do_usuario_com_nome_do_motor_novo_nao_e_apagado(self):
        """finding 1 (revisão c3): no alvo git com MANIFEST antigo no HEAD, "do motor" é o manifesto do HEAD mais os
        binários antigos; arquivo commitado da Ana com nome que SÓ a skill nova instala (`nomes.py`, `cs-estado`)
        não é apagado nem tem a remoção atestada. O destino dele na zona é exatamente o caminho que o `harness`
        reinstala (motor/harness/nomes.py, motor/comandos/cs-estado): o upgrade recusa sem escrever, nominalmente
        (a regra de conflito existente: o upgrade não sobrescreve dado)."""
        meus = {".swarm/harness/nomes.py": b"# nomes da Ana\nNAO = 'apagar'\n",
                ".swarm/bin/cs-estado": b"#!/bin/sh\necho 'script da Ana'\n"}
        root = self.clone("nomes-novos", meus)                     # commitados pela Ana (antes do hook existir)
        for rel, dados in sorted(meus.items()):
            self.assertEqual(rb(os.path.join(root, *rel.split("/"))), dados)
            self.assertEqual(_ok(["git", "ls-files", "--", rel], root).strip(), rel)
        for rel in sorted(meus):                                   # sem o upgrade, o hook recusa apagar cada um
            os.remove(os.path.join(root, *rel.split("/")))
            _ok(["git", "add", "-A", "--", rel], root)
            rc, out, err = _run(["git", "commit", "-q", "-m", "apaga " + rel], root)   # SEM --no-verify
            self.assertNotEqual(rc, 0, "o hook já aceitava apagar %s:\n%s" % (rel, (out + err)[-2000:]))
            _ok(["git", "reset", "-q", "--", rel], root)
            _ok(["git", "checkout", "--", rel], root)
        def arvore():
            out = {}
            for d, ds, fs in os.walk(root):
                ds[:] = [x for x in ds if x != ".git"]
                for f in fs:
                    p = os.path.join(d, f)
                    out[os.path.relpath(p, root)] = os.readlink(p) if os.path.islink(p) else sha(p)
            return out
        antes = arvore()                                           # o hook anota a recusa no ledger: compara bytes
        plano = core.mover_plano(os.path.join(root, ".swarm"), root)
        for rel in sorted(meus):
            velho = rel[len(".swarm/"):]
            self.assertNotIn(velho, plano["removidos"], "%s classificado como do motor" % rel)
            self.assertIn(velho, plano["suspeitos_listas"])
        rc, out, err = self.upgrade(root)
        self.assertNotEqual(rc, 0, "o upgrade sobrescreveria/apagaria o arquivo da Ana:\n" + (out + err)[-3000:])
        linhas = (out + err).splitlines()
        for rel, dados in sorted(meus.items()):
            self.assertEqual(rb(os.path.join(root, *rel.split("/"))), dados, "%s da Ana mudou" % rel)
            dest = os.path.join(root, ".swarm", *zonas.pasta(rel[len(".swarm/"):]).split("/"))
            self.assertFalse(os.path.lexists(dest), "o upgrade escreveu %s" % dest)
            self.assertTrue(any(rel in l and "usuário" in l for l in linhas),
                            "sem recusa nominal de %s:\n%s" % (rel, (out + err)[-3000:]))
        self.assertEqual(arvore(), antes, "o upgrade recusado escreveu")
        for rel in sorted(meus):                                   # a recusa do hook continua de pé
            os.remove(os.path.join(root, *rel.split("/")))
            _ok(["git", "add", "-A", "--", rel], root)
            rc, out, err = _run(["git", "commit", "-q", "-m", "apaga " + rel], root)   # SEM --no-verify
            self.assertNotEqual(rc, 0, "o hook aceitou remover %s da Ana:\n%s" % (rel, (out + err)[-2000:]))
            self.assertIn(rel.split("/")[-1], out + err)
            _ok(["git", "reset", "-q", "--", rel], root)
            _ok(["git", "checkout", "--", rel], root)


# --------------------------------------------- reabertura (QA fase 2): alvo REAL < 0.17 e review do `reviewer`
# A: o validate de pré-condição do state-format rodava no alvo ainda no layout antigo (board ausente → rc 3).
# B: o mover traduz o agente `reviewer` → `revisor` no roster; os eventos (append-only) guardam `"by":"reviewer"`;
#    a review antiga tem de continuar contando (o motor normaliza pela tabela única `agentes` de nomes.json5).
REAL = {"0.10.1": ("97a1718", "--allow-outside"), "0.18.0": ("4a69380", "--include-emitted")}
VERIFY_OK = "python3 -m unittest tests.test_ok"
CRIT = "AC-1|Dado pedido Quando aplico Então desconta|tests.test_ok"


def _skill_real(versao):
    """Skill `versao` REAL por `git archive` do repositório da skill (só leitura). Sem git → FALHA (não skip)."""
    import io
    import subprocess
    import tarfile
    chave = "skill-" + versao
    if chave in _E2E:
        return _E2E[chave]
    if "dir" not in _E2E:
        _E2E["dir"] = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter31-e2e-"))
    top = subprocess.run(["git", "-C", _HERE, "rev-parse", "--show-toplevel"], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE).stdout.decode().strip()
    p = subprocess.run(["git", "-C", top or _HERE, "archive", "--format=tar", REAL[versao][0]],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0 or not p.stdout:
        raise AssertionError("skill %s indisponível (git archive %s): %s"
                             % (versao, REAL[versao][0], p.stderr.decode("utf-8", "replace")))
    d = os.path.join(_E2E["dir"], chave)
    os.makedirs(d)
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
        if hasattr(tarfile, "data_filter"):
            tf.extractall(d, filter="data")
        else:
            tf.extractall(d)
    if rt(os.path.join(d, "VERSION")).strip() != versao:
        raise AssertionError("skill extraída não é a %s" % versao)
    _E2E[chave] = d
    return d


def _commit_pelo_hook(root, msg):
    _ok(["git", "add", "-A"], root)
    _ok(["git", "commit", "-q", "-m", msg], root)          # SEM --no-verify


def alvo_real_revisado(versao):
    """Alvo da Ana gerado pela skill `versao` REAL (git + pre-commit), com uma task avulsa ACCEPTED revisada pelo gate
    `reviewer` (o nome da versão), tudo pelo motor instalado no alvo e commitado pelo hook. Montado 1 vez."""
    chave = "alvo-" + versao
    if chave in _E2E:
        return _E2E[chave]
    skill = _skill_real(versao)
    flag = REAL[versao][1]
    base = os.path.join(_E2E["dir"], "b-" + versao)
    os.makedirs(base)
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); sys.path.insert(0, %r);"
            "import fixture; print(fixture.make_repo())"
            % (os.path.join(skill, "scripts"), os.path.join(skill, "scripts", "emit", "tests")))
    out = _ok([sys.executable, "-c", code], base)
    root = os.path.join(base, "alvo")
    shutil.move(out.strip().splitlines()[-1], root)
    w(root, "tests/__init__.py", "")
    w(root, "tests/test_ok.py", "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n"
                                "        self.assertTrue(True)\n")
    _ok(["git", "init", "-q"], root)
    _commit_pelo_hook(root, "produto da Ana")
    cs_old = os.path.join(skill, "scripts", "cs.py")
    _ok([sys.executable, cs_old, "--target", root, "init", "--platforms", "claude-code"], root)
    _ok([sys.executable, cs_old, "--target", root, "harness", "install", flag], root)
    _ok([sys.executable, cs_old, "--target", root, "emit", flag], root)
    _commit_pelo_hook(root, "gerado pela skill %s" % versao)
    _ok([sys.executable, cs_old, "--target", root, "harness", "install", flag, "--git-hook"], root)
    st = [sys.executable, os.path.join(root, ".swarm", "harness", "state.py"), "--root", root]
    _ok(st + ["init"], root)
    out = _ok(st + ["new", "task", "--tipo", "US", "--agent", "dev-billing", "--title", "Ajusta boleto", "--avulsa",
                    "--allowed-path", "src/billing/boleto.py", "--verify-cmd", VERIFY_OK, "--como", "cliente",
                    "--quero", "cupom", "--para", "pagar menos", "--criterio", CRIT], root)
    tid = re.findall(r"^criad[oa] (\S+) em", out, re.M)[0]
    _ok(st + ["start", tid], root)
    _ok(st + ["dispatch", tid, "--manual", "--model", "sonnet"], root)
    w(root, "src/billing/boleto.py", "# entregue por %s\n" % tid)
    _ok(st + ["--actor", "dev-billing", "submit", tid, "--files-changed", "src/billing/boleto.py", "--check",
              "unittest: OK", "--risk", "nenhum", "--handoff-notes", "ok"], root)
    _ok(st + ["verify", tid], root)
    _ok(st + ["review", tid, "--by", "reviewer", "--verdict", "PASS", "--findings", "conferido: teste verde"], root)
    _ok(st + ["accept", tid], root)
    _commit_pelo_hook(root, "entrega %s" % tid)
    _ok(st + ["validate"], root)                            # o alvo antigo é válido pelo motor DELE
    ev = rt(os.path.join(root, ".swarm", "events.jsonl"))
    if '"by":"reviewer"' not in ev.replace(" ", ""):
        raise AssertionError("fixture: evento da review sem `by: reviewer`")
    _E2E[chave] = (root, tid)
    return root, tid


def arvore_sha(root):
    """sha de toda a árvore do alvo (fora .git): prova de "nada escrito"."""
    h = hashlib.sha256()
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x != ".git")
        for f in sorted(fs):
            p = os.path.join(d, f)
            h.update(os.path.relpath(p, root).encode("utf-8") + b"\0")
            h.update((os.readlink(p).encode("utf-8") if os.path.islink(p) else rb(p)) + b"\0")
    return h.hexdigest()


class TestReaberturaAlvoReal(unittest.TestCase):
    """CA-14 (reabertura): alvo REAL 0.10.1 (layout antigo + state-format) e 0.18.0 sobem com a review do `reviewer`."""

    def clone(self, versao, tag):
        src, tid = alvo_real_revisado(versao)
        dst = os.path.join(os.path.dirname(src), "t-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        return dst, tid

    def cs(self, root, *args):
        return _run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", root] + list(args), root)

    def sobe(self, root):
        rc, out, err = self.cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, (out + err)[-4000:])
        rc, out, err = self.cs(root, "harness", "validate", "--strict")
        self.assertEqual(rc, 0, (out + err)[-3000:])
        ev = rt(os.path.join(root, ".swarm", *zonas.pasta("events.jsonl").split("/")))
        self.assertIn('"by":"reviewer"', ev.replace(" ", ""), "o evento histórico foi reescrito (D-65/D-67)")
        time = rt(os.path.join(root, ".swarm", *zonas.pasta("team.json5").split("/")))
        self.assertIn("revisor", time)
        antes = arvore_sha(root)
        rc, out, err = self.cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, (out + err)[-3000:])
        self.assertEqual(arvore_sha(root), antes, "a 2ª execução mudou o alvo:\n" + (out + err)[-2000:])

    def test_a_alvo_real_0101_layout_antigo_sobe_e_valida(self):
        root, _ = self.clone("0.10.1", "a")
        self.sobe(root)

    def test_b_alvo_real_0180_com_review_do_reviewer_sobe_e_valida(self):
        root, _ = self.clone("0.18.0", "b")
        self.sobe(root)

    def test_e_roster_com_reviewer_e_revisor_recusa_no_plano_e_no_apply_sem_escrever(self):
        """Reabertura ciclo 3 (RNF-02): roster que declara `reviewer` E `revisor` (dois gates distintos). Renomear
        `reviewer` → `revisor` daria um roster com dois `revisor`, e o FAIL histórico de `reviewer` passaria a valer
        como o `revisor` e seria apagado pelo PASS do outro. O upgrade RECUSA no plano e no apply (rc 3, nada
        escrito), citando os dois agentes e o que fazer. Controle (só `reviewer` sobe): testes a/b."""
        from cslib import json5io
        root, _ = self.clone("0.18.0", "e")
        p = os.path.join(root, ".swarm", "team.json5")
        team = json5io.read(p)
        self.assertIn("reviewer", [a.get("name") for a in team["agents"]])
        team["agents"].append({"name": "revisor", "kind": "gate", "territory": []})
        with open(p, "w", encoding="utf-8") as fh:                # uma chave por linha (o que o upgrade casaria)
            fh.write(json.dumps(team, indent=2) + "\n")
        antes = arvore_sha(root)
        for argv in (["upgrade"], ["upgrade", "--apply", "--include-emitted"]):
            rc, out, err = self.cs(root, *argv)
            txt = out + err
            self.assertEqual(rc, 3, "%s: %s" % (" ".join(argv), txt[-3000:]))
            linha = [l for l in txt.splitlines() if "`reviewer`" in l and "`revisor`" in l and "renomeie" in l]
            self.assertTrue(linha, "%s: sem a recusa nominal:\n%s" % (" ".join(argv), txt[-3000:]))
            self.assertEqual(arvore_sha(root), antes, "%s escreveu no alvo" % " ".join(argv))
        self.assertIn("nada escrito", txt)
        self.assertIn("reviewer", [a.get("name") for a in json5io.read(p)["agents"]])

    def test_d_alvo_antigo_com_item_preso_plano_e_apply_listam_item_e_comando(self):
        """3º sintoma (QA fase 2): no layout antigo, o levantamento de itens presos (0.13.0) rodava o motor novo no
        alvo ainda não movido → "não verificados". Agora roda na simulação já nas zonas."""
        root, _ = self.clone("0.10.1", "d")
        st = [sys.executable, os.path.join(root, ".swarm", "harness", "state.py"), "--root", root]
        out = _ok(st + ["new", "task", "--tipo", "BUG", "--agent", "dev-billing", "--title", "Bug sem reproducao",
                        "--avulsa", "--allowed-path", "src/billing/cupom2.py", "--verify-cmd", VERIFY_OK], root)
        preso = re.findall(r"^criad[oa] (\S+) em", out, re.M)[0]
        _commit_pelo_hook(root, "item preso da Ana")
        cmd = re.compile(r"(?:cs-state (?:drop|amend)|cs-estado (?:descartar|emendar)) " + re.escape(preso))
        for argv in (["upgrade"], ["upgrade", "--apply", "--include-emitted"]):
            rc, out, err = self.cs(root, *argv)
            self.assertEqual(rc, 0, (out + err)[-3000:])
            txt = out + err
            self.assertNotIn("itens presos: não verificados", txt)
            linhas = txt.splitlines()
            i = [n for n, l in enumerate(linhas) if preso in l and "Bug sem reproducao" in l]
            self.assertTrue(i, "%s: item preso %s não listado:\n%s" % (" ".join(argv), preso, txt[-3000:]))
            self.assertTrue(cmd.search("\n".join(linhas[i[0]:i[0] + 4])),
                            "%s: sem o comando junto de %s" % (" ".join(argv), preso))

    def test_c_alvo_antigo_com_estado_invalido_recusa_sem_escrever(self):
        root, _ = self.clone("0.10.1", "c")
        sd = os.path.join(root, ".swarm")
        alvos = []
        for d, ds, fs in os.walk(sd):
            for f in fs:
                p = os.path.join(d, f)
                if f.endswith((".json", ".json5")) and "Ajusta boleto" in rt(p):
                    alvos.append(p)
        self.assertTrue(alvos, "item da task não achado")
        for p in alvos:                                   # estado (item/projeção) × events divergente (à mão)
            txt = rt(p)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(txt.replace("Ajusta boleto", "Ajusta boleto editado a mao", 1))
        antes = arvore_sha(root)
        rc, out, err = self.cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 3, (out + err)[-3000:])
        self.assertIn("nada escrito", out + err)
        self.assertEqual(arvore_sha(root), antes, "o upgrade recusado escreveu")
        # a pré-condição do apply (validate --strict ANTES do state-format) recusa sozinha, mesmo que o plano não
        # tivesse acusado: roda sobre o estado já nas zonas (simulação), nunca é pulada no layout antigo
        import io
        real = core.build_plan

        def plano_sem_conflito(t):
            p = real(t)
            self.assertTrue(p.get("layout_old"))
            p["conflict"] = None
            return p
        core.build_plan = plano_sem_conflito
        self.addCleanup(setattr, core, "build_plan", real)
        buf, errbuf = io.StringIO(), io.StringIO()
        velho_err = sys.stderr
        sys.stderr = errbuf
        try:
            rc = core.apply(root, allow_outside=True, out=buf)
        finally:
            sys.stderr = velho_err
        self.assertEqual(rc, 3, (buf.getvalue() + errbuf.getvalue())[-3000:])
        self.assertIn("ANTES da migração de formato", errbuf.getvalue())
        self.assertIn("nada escrito", errbuf.getvalue())
        self.assertEqual(arvore_sha(root), antes, "a pré-condição recusada escreveu")



class TestD85bVersaoIgualLayoutAntigo(unittest.TestCase):
    """D-85 ciclo 2 (F2): alvo no layout antigo com a versão já igual à da skill (run.json5 editado, ou o
    `projeto/execucao.json5` criado à parte por um comando cego) → o plano NUNCA diz "nada a fazer": inclui o
    mover-para-zonas (e o harness/emit que ele exige) e o --apply move; depois install e emit (dry-run) dão 0."""

    def clone(self, tag):
        src, _tid = alvo_real_revisado("0.18.0")
        dst = os.path.join(os.path.dirname(src), "t-d85b-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        self.assertTrue(core.layout_antigo(dst), "fixture: não é o layout antigo")
        return dst

    def cs(self, root, *args):
        return _run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", root] + list(args), root)

    def plano_com_mover(self, root):
        rc, out, err = self.cs(root, "upgrade")
        self.assertEqual(rc, 0, (out + err)[-3000:])
        self.assertNotIn("nada a fazer", out)
        self.assertIn("mover-para-zonas", out)
        self.assertIn("0.19.0", out)
        return out

    def sobe_e_opera(self, root):
        rc, out, err = self.cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, (out + err)[-4000:])
        self.assertFalse(core.layout_antigo(root))
        self.assertEqual(zonas.achados_layout_antigo(root), [])
        run = rt(os.path.join(root, ".swarm", *zonas.pasta("run.json5").split("/")))
        self.assertIn("0.19.0", run)
        for args in (("harness", "install", "--dry-run"), ("emit", "--dry-run")):
            rc, out, err = self.cs(root, *args)
            self.assertEqual(rc, 0, (args, (out + err)[-3000:]))
        rc, out, err = self.cs(root, "upgrade")
        self.assertEqual(rc, 0, out + err)
        self.assertIn("nada a fazer", out)          # par: migrado de verdade, aí sim nada a fazer

    def test_run_editado_para_a_versao_da_skill(self):
        root = self.clone("run")
        p = os.path.join(root, ".swarm", "run.json5")
        txt = rt(p)
        self.assertIn("0.18.0", txt)
        w(root, ".swarm/run.json5", txt.replace("0.18.0", "0.19.0").encode("utf-8"))
        self.plano_com_mover(root)
        self.sobe_e_opera(root)


    def test_execucao_criado_a_parte_bloqueia_com_motivo_e_nao_diz_nada_a_fazer(self):
        root = self.clone("exec")
        txt = rt(os.path.join(root, ".swarm", "run.json5"))
        w(root, ".swarm/" + zonas.pasta("run.json5"), txt.replace("0.18.0", "0.19.0").encode("utf-8"))
        out = self.plano_com_mover(root)
        self.assertIn("BLOQUEIO", out)
        self.assertIn(".swarm/run.json5 e .swarm/" + zonas.pasta("run.json5"), out)
        antes = arvore_sha(root)
        rc, out, err = self.cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 3, (out + err)[-3000:])
        self.assertIn("nada escrito", err)
        self.assertEqual(arvore_sha(root), antes)
        os.remove(os.path.join(root, ".swarm", *zonas.pasta("run.json5").split("/")))   # resolvido à mão
        self.sobe_e_opera(root)


class TestGitignoreInternoUnidade(unittest.TestCase):
    """Reabertura 12 (QA fase 2): o `.swarm/.gitignore` interno (o do sanitize) acompanha as zonas pelo mapa único."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="cs-iter31-gi-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.sp = os.path.join(self.tmp, ".swarm")
        os.makedirs(self.sp)

    def test_troca_so_as_do_sanitize_e_mantem_o_resto_byte_a_byte(self):
        from sanitize import core as S
        txt = ("# cabeçalho da Ana\r\n/tmp\r\n*.log\n!tmp/guarda\nmemory/\nmemory/index/\nbackups/\n"
               "meu-rascunho.txt\n\xe9\n")
        w(self.tmp, ".swarm/.gitignore", txt.encode("latin-1"))
        g = core.gitignore_zonas(self.sp)
        # só `memory/index/` ainda é entrada do sanitize na árvore; `tmp/` e `backups/` moram na fábrica e ficam como o
        # usuário deixou (byte a byte, na ordem)
        esperado = ("# cabeçalho da Ana\r\n/tmp\r\n*.log\n!tmp/guarda\nmemory/\n"
                    + zonas.pasta("memory/index") + "/\nbackups/\nmeu-rascunho.txt\n\xe9\n"
                    "__pycache__/\n")
        self.assertEqual(g["novo"].encode("utf-8", "surrogateescape"), esperado.encode("latin-1"))
        self.assertEqual(g["faltam"], ["__pycache__/"])
        for e in S.GITIGNORE_ENTRIES:
            self.assertIn(e.rstrip("/"), g["novo"])

    def test_nova_ja_presente_nao_duplica_e_zonas_nao_muda(self):
        from sanitize import core as S
        w(self.tmp, ".swarm/.gitignore", "memory/index/\n" + "".join(e + "\n" for e in S.GITIGNORE_ENTRIES))
        g = core.gitignore_zonas(self.sp)
        self.assertEqual(g["novo"], "".join(e + "\n" for e in S.GITIGNORE_ENTRIES))
        w(self.tmp, ".swarm/.gitignore", "# x\n" + "".join(e + "\n" for e in S.GITIGNORE_ENTRIES))
        self.assertIsNone(core.gitignore_zonas(self.sp)["novo"])
        self.assertEqual(core.gitignore_linhas(self.sp), [])
        self.assertFalse(core.aplica_gitignore_zonas(self.tmp, self.sp, lambda s: None))

    def test_ausente_e_criado_com_o_cabecalho_do_sanitize_e_idempotente(self):
        from sanitize import core as S
        self.assertTrue(core.aplica_gitignore_zonas(self.tmp, self.sp, lambda s: None))
        txt = rt(os.path.join(self.sp, ".gitignore"))
        self.assertTrue(txt.startswith("# gerado por codebase-specialists (sanitize)"))
        self.assertTrue(txt.endswith("".join(e + "\n" for e in S.GITIGNORE_ENTRIES)))
        antes = sha(os.path.join(self.sp, ".gitignore"))
        self.assertFalse(core.aplica_gitignore_zonas(self.tmp, self.sp, lambda s: None))
        self.assertEqual(sha(os.path.join(self.sp, ".gitignore")), antes)


class TestGitignoreInternoAlvoReal(unittest.TestCase):
    """Reabertura 12 (QA fase 2, regressão): alvo REAL 0.18.0 que passou pelo sanitize tem `.swarm/.gitignore` com
    `tmp/`, `memory/index/`, `backups/`; depois do upgrade o backup (hoje na pasta da fábrica, fora do repositório)
    não pode entrar no `git add -A`."""

    def setUp(self):
        _fabrica_no_ambiente(self)

    def clone(self, tag, sanitiza=True, extra=None):
        src, _tid = alvo_real_revisado("0.18.0")
        dst = os.path.join(os.path.dirname(src), "t-gi-" + tag)
        shutil.copytree(src, dst, symlinks=True)
        self.addCleanup(shutil.rmtree, dst, True)
        if sanitiza:
            _ok([sys.executable, os.path.join(_skill_real("0.18.0"), "scripts", "cs.py"), "--target", dst,
                 "sanitize", "--apply"], dst)
            gi = rt(os.path.join(dst, ".swarm", ".gitignore"))
            for e in ("tmp/", "memory/index/", "backups/"):
                self.assertIn(e + "\n", gi, "fixture: o sanitize 0.18.0 não gravou %s" % e)
            if extra:
                w(dst, ".swarm/.gitignore", gi + extra)
            _commit_pelo_hook(dst, "sanitize da Ana")
        return dst

    def cs(self, root, *args):
        return _run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", root] + list(args), root)

    def sobe(self, root):
        rc, out, err = self.cs(root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, (out + err)[-4000:])
        return out

    def confere_ignorado(self, root):
        gi = rt(os.path.join(root, ".swarm", ".gitignore"))
        linhas = [l.strip() for l in gi.splitlines()]
        for e in ("trabalho/memoria/index/", "__pycache__/"):      # as entradas do sanitize que ficam na árvore
            self.assertIn(e, linhas, gi)
        self.assertNotIn("memory/index/", linhas, gi)
        st = _ok(["git", "status", "--porcelain", "-uall"], root)
        self.assertEqual([l for l in st.splitlines() if "copias" in l], [], st[-3000:])
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", "trabalho", "copias")),
                         "backup/cópias dentro do repositório")
        from cslib import fabrica
        bk = os.path.join(_fabrica_dir(), fabrica.nome_da_pasta(root), "copias")
        arqs = [os.path.join(d, f) for d, _, fs in os.walk(bk) for f in fs]
        self.assertTrue(arqs, "sem backup na pasta da fábrica (copias/)")
        return gi

    def test_sanitizado_com_linha_do_usuario_sobe_ignorando_o_backup_e_e_idempotente(self):
        root = self.clone("san", extra="# rascunho da Ana\nmeu-rascunho.txt\n")
        p = os.path.join(root, ".swarm", ".gitignore")
        velho = rt(p)
        self.sobe(root)
        gi = self.confere_ignorado(root)
        esperado = "".join((zonas.pasta(l.rstrip("/")) + "/" if l in ("memory/index/",) else l)
                           + "\n" for l in velho.splitlines())
        self.assertEqual(gi, esperado, "linhas do usuário fora de ordem ou alteradas")
        self.assertIn("# rascunho da Ana\nmeu-rascunho.txt\n", gi)
        antes = sha(p)
        core.do_mover(root, lambda s: None)
        self.assertEqual(sha(p), antes, "o mover de novo mudou o .gitignore")
        self.sobe(root)
        self.assertEqual(sha(p), antes, "o upgrade de novo mudou o .gitignore")
        _commit_pelo_hook(root, "upgrade da Ana")              # o pre-commit do alvo aceita o .gitignore novo
        st = _ok(["git", "status", "--porcelain", "-uall"], root)
        self.assertEqual(st.strip(), "", st)

    def test_sem_gitignore_interno_e_criado_e_o_backup_nao_aparece(self):
        root = self.clone("sem", sanitiza=False)
        self.assertFalse(os.path.lexists(os.path.join(root, ".swarm", ".gitignore")), "fixture: já tem .gitignore")
        out = _ok([sys.executable, os.path.join(SCRIPTS, "cs.py"), "--target", root, "upgrade"], root)
        self.assertIn(".swarm/.gitignore: criado", out)
        self.sobe(root)
        gi = self.confere_ignorado(root)
        self.assertTrue(gi.startswith("# gerado por codebase-specialists (sanitize)"))

    def test_plano_cita_o_gitignore_e_nao_escreve(self):
        root = self.clone("plano")
        antes = arvore_sha(root)
        rc, out, err = self.cs(root, "upgrade")
        self.assertEqual(rc, 0, (out + err)[-3000:])
        bloco = out.split("muda dentro de .swarm/", 1)[1].split("fora de .swarm/", 1)[0]
        linha = [l for l in bloco.splitlines() if ".swarm/.gitignore" in l]
        self.assertTrue(linha, out[-3000:])
        for a, n in (("memory/index/", "trabalho/memoria/index/"),):
            self.assertIn("%s → %s" % (a, n), linha[0])
        self.assertEqual(arvore_sha(root), antes, "o plano escreveu")

    def test_falha_na_verificacao_restaura_o_gitignore_antigo(self):
        import io
        root = self.clone("falha")
        p = os.path.join(root, ".swarm", ".gitignore")
        velho = rb(p)
        real = core.verify
        core.verify = lambda *a, **k: (False, "falha simulada da verificação")
        self.addCleanup(setattr, core, "verify", real)
        buf, errbuf, velho_err = io.StringIO(), io.StringIO(), sys.stderr
        sys.stderr = errbuf
        try:
            rc = core.apply(root, allow_outside=True, out=buf)
        finally:
            sys.stderr = velho_err
        self.assertEqual(rc, 1, (buf.getvalue() + errbuf.getvalue())[-3000:])
        self.assertIn("acompanha as zonas", buf.getvalue())     # chegou a gravar antes da falha
        self.assertEqual(rb(p), velho, "a restauração não devolveu o .gitignore antigo")


if __name__ == "__main__":
    unittest.main()
