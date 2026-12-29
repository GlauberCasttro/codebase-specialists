"""iter31 fase 2 (task 09): o MOTOR entende as zonas novas da `.swarm/` (motor/ projeto/ trabalho/ regeneracao/).

Fonte única do mapa: a seção `pastas` de nomes.json5 (via nomes.pasta_pt/pasta_en). O dado grava o caminho LÓGICO
(`state/…`, `backlog/…`, `archive/…` — D-65/D-67); o disco e as mensagens usam a pasta física do layout do alvo.
Cada teste prova um comportamento pelo motor real (state.py, guard.py, validate.py) num repositório de fixture:
  CA-12 proteções (guard + config antigo mesclado + atestado + check-diff) · CA-13 selftest (hook pendurado) ·
  CA-09 (parte do motor) o estado nasce só nas zonas novas · controles: layout ÚNICO (sem sinal de layout; o antigo
  só é lido pelo upgrade) e os caminhos antigos seguem protegidos (união fail-closed)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

import fixture
import hcore
import nomes

STATE = os.path.join(fixture.ENGINE, "state.py")
GUARD = os.path.join(fixture.ENGINE, "guard.py")
VALIDATE = os.path.join(fixture.ENGINE, "validate.py")
SUB = {"agent_id": "ag-1", "agent_type": "dev-billing"}

NOVAS_PROTEGIDAS = (".swarm/motor/harness/guard.py", ".swarm/motor/harness/config.json5", ".swarm/motor/comandos/cs-estado",
                    ".swarm/trabalho/estado/item-da-ana.json", ".swarm/trabalho/eventos.jsonl",
                    ".swarm/trabalho/INDICE.md", ".swarm/trabalho/memoria/licoes-da-ana.json",
                    ".swarm/projeto/aprovacoes/approvals.jsonl", ".swarm/projeto/aprovacoes/team-approvals.jsonl",
                    ".swarm/projeto/time.json5", ".swarm/projeto/execucao.json5")


def novo_layout(root):
    """A fixture já nasce no layout das zonas (o único): aqui só se confere que nada ficou nas pastas antigas."""
    sp = os.path.join(root, ".swarm")
    for velho in ("facts", "team.json5", "knowledge", "harness", "bin"):
        assert not os.path.lexists(os.path.join(sp, velho)), "fixture com %s no layout antigo" % velho
    return root


def sem_motor(root):
    """Alvo das zonas SEM a pasta `motor/`: prova que o motor não usa `motor/` (nem nada) como sinal de layout."""
    shutil.rmtree(os.path.join(root, ".swarm", "motor"), ignore_errors=True)
    return root


def repo(novo):
    root = novo_layout(fixture.make_repo(with_state=False))
    if not novo:
        sem_motor(root)
    code, out, err = cs(root, "inicializar")
    assert code == 0, out + err
    return root


def cs(root, *args):
    env = dict(os.environ)
    env.pop("CLAUDE_PROJECT_DIR", None)
    p = subprocess.run([sys.executable, STATE, "--root", root] + list(args), cwd=root, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return p.returncode, p.stdout.decode(), p.stderr.decode()


def guard(root, mode, payload, actor=None):
    p = dict(payload)
    p["cwd"] = root
    p.setdefault("session_id", "s-iter31")
    p.update(actor or {})
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    r = subprocess.run([sys.executable, GUARD, mode], cwd=root, env=env, input=json.dumps(p).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace").strip().replace("\n", " ")


def g_write(root, rel, actor=None):
    return guard(root, "pre-write", {"tool_name": "Write", "tool_use_id": "tu-w",
                                     "tool_input": {"file_path": os.path.join(root, rel), "content": "x\n"}}, actor)


def g_bash(root, command, actor=None):
    return guard(root, "pre-bash", {"tool_name": "Bash", "tool_use_id": "tu-b", "tool_input": {"command": command}}, actor)


class Base(unittest.TestCase):
    def tearDown(self):
        for r in getattr(self, "_roots", []):
            fixture.rm(r)

    def make(self, novo=True):
        r = repo(novo)
        self._roots = getattr(self, "_roots", []) + [r]
        return r


class TestMapa(unittest.TestCase):
    def test_nomes_pasta_en_inverte_pasta_pt(self):
        for velho in ("state/x.json", "backlog/epicos/e/epico.json", "archive/tasks/a", "events.jsonl", "harness/config.json5",
                      "bin/cs-state", "state/sessoes/s.json", "team.json5", "approvals.jsonl", "facts/rules.json5"):
            novo = nomes.pasta_pt(velho)
            self.assertIsNotNone(novo, velho)
            self.assertEqual(nomes.pasta_en(novo), velho if not velho.startswith("state/sessoes") else "session/s.json")
        self.assertIsNone(nomes.pasta_en("state/x"), "caminho lógico não tem inverso")

    def test_zrel_identidade_no_layout_antigo_e_mapa_no_novo(self):
        r = sem_motor(fixture.make_repo(with_state=False))
        try:
            self.assertTrue(hcore.zones_new(r), "layout único: sem sinal, nem a ausência de motor/ volta ao antigo")
            self.assertEqual(hcore.zrel(r, "state/memory/search.jsonl"), "trabalho/memoria/search.jsonl")
            novo_layout(r)
            self.assertTrue(hcore.zones_new(r))
            self.assertEqual(hcore.zrel(r, "state/memory/search.jsonl"), "trabalho/memoria/search.jsonl")
            self.assertEqual(hcore.zrel(r, "state/sessoes"), "trabalho/sessao")
            self.assertEqual(hcore.zrel(r, "events.jsonl"), "trabalho/eventos.jsonl")
            self.assertEqual(hcore.zrel(r, "trabalho/estado/x"), "trabalho/estado/x", "já novo passa intacto")
            self.assertEqual(hcore.zrel(r, ".engine/projection.json"), ".engine/projection.json", ".engine não muda")
            self.assertEqual(hcore.zlogic("trabalho/arquivo/tasks/t"), "archive/tasks/t")
        finally:
            fixture.rm(r)

    def test_state_paths_nas_duas_zonas(self):
        a = sem_motor(fixture.make_repo(with_state=False))
        b = novo_layout(fixture.make_repo(with_state=False))
        try:
            pa, pb = hcore.state_paths(a), hcore.state_paths(b)
            self.assertEqual(pa, {k: v.replace(b, a) if isinstance(v, str) else v for k, v in pb.items()},
                             "sem motor/ os caminhos são os mesmos das zonas (nenhuma leitura do layout antigo)")
            self.assertTrue(pa["config"].endswith(".swarm/motor/harness/config.json5"))
            self.assertTrue(pb["config"].endswith(".swarm/motor/harness/config.json5"))
            self.assertTrue(pb["team"].endswith(".swarm/projeto/time.json5"))
            self.assertTrue(pb["facts_dir"].endswith(".swarm/projeto/fatos"))
            self.assertTrue(pb["session_dir"].endswith(".swarm/trabalho/sessao"))
            self.assertTrue(pb["run"].endswith(".swarm/projeto/execucao.json5"))
            self.assertTrue(pa["team"].endswith(".swarm/projeto/time.json5"))
            self.assertIsNotNone(hcore.load_team(b), "o time é lido de projeto/time.json5")
        finally:
            fixture.rm(a)
            fixture.rm(b)


class TestCA09Motor(Base):
    def test_estado_nasce_so_nas_zonas_novas(self):
        r = self.make(True)
        sp = os.path.join(r, ".swarm")
        self.assertTrue(os.path.isfile(os.path.join(sp, "trabalho", "eventos.jsonl")))
        self.assertTrue(os.path.isfile(os.path.join(sp, "trabalho", "INDICE.md")))
        for z in ("estado", "backlog", "arquivo"):
            self.assertTrue(os.path.isdir(os.path.join(sp, "trabalho", z)), z)
        for velho in ("state", "backlog", "archive", "events.jsonl", "INDEX.md"):
            self.assertFalse(os.path.lexists(os.path.join(sp, velho)), "sobrou %s no layout antigo" % velho)
        self.assertTrue(hcore.tree_mode(r))

    def test_item_criado_na_zona_nova_valida_e_o_dado_guarda_a_zona_logica(self):
        r = self.make(True)
        code, out, err = cs(r, "criar", "epico", "--titulo", "Epico da Ana", "--objetivo", "cobrar certo")
        self.assertEqual(code, 0, out + err)
        m = re.search(r"criado (\S+) em (\S+)", out)
        self.assertTrue(m.group(2).startswith(".swarm/trabalho/backlog/"), out)
        self.assertTrue(os.path.isfile(os.path.join(r, m.group(2))))
        board = hcore.load_board(r)
        paths = [it["path"] for it in board["tree"].values()]
        self.assertTrue(paths and all(p.startswith(("backlog/", "state/", "archive/")) for p in paths), paths)
        p = subprocess.run([sys.executable, VALIDATE, "--root", r, "--strict"], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stdout.decode() + p.stderr.decode())
        code, out, err = cs(r, "mostrar", m.group(1))
        self.assertEqual(code, 0, out + err)
        self.assertIn(".swarm/trabalho/backlog/", out)

    def test_arquivo_a_mao_na_zona_nova_e_acusado(self):
        r = self.make(True)
        cs(r, "criar", "epico", "--titulo", "E", "--objetivo", "o")
        d = os.path.join(r, ".swarm", "trabalho", "estado", "epicos", "orfao")
        os.makedirs(d)
        with open(os.path.join(d, "epico.json"), "w") as f:
            f.write("{}\n")
        p = subprocess.run([sys.executable, VALIDATE, "--root", r, "--strict"], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        self.assertNotEqual(p.returncode, 0, "órfão na zona nova deve ser acusado")
        self.assertIn("órfão", p.stdout.decode() + p.stderr.decode())

    def test_controle_layout_antigo_segue_nas_pastas_antigas(self):
        r = self.make(False)  # sem motor/: o estado nasce nas zonas mesmo assim (as pastas antigas nunca nascem)
        code, out, err = cs(r, "criar", "epico", "--titulo", "E", "--objetivo", "o")
        self.assertEqual(code, 0, out + err)
        self.assertIn("em .swarm/trabalho/backlog/", out)
        self.assertTrue(os.path.isfile(os.path.join(r, ".swarm", "trabalho", "eventos.jsonl")))
        for velho in ("state", "backlog", "archive", "events.jsonl", "INDEX.md"):
            self.assertFalse(os.path.lexists(os.path.join(r, ".swarm", velho)), velho)

    def test_caminho_citado_pela_zona_nova_acha_o_mesmo_item(self):
        import tree
        self.assertEqual(tree.path_ident(".swarm/trabalho/backlog/epicos/EPC-001-x/epico.json"),
                         tree.path_ident("backlog/epicos/EPC-001-x/epico.json"))
        self.assertTrue(tree.path_ident("trabalho/backlog/epicos/EPC-001-x/epico.json").startswith("backlog/"))

    def test_pasta_do_mandato_segue_a_zona(self):
        import auto
        m = {"id": "MND-1", "state": "ACTIVE"}
        a = sem_motor(fixture.make_repo(with_state=False))
        b = novo_layout(fixture.make_repo(with_state=False))
        self._roots = [a, b]
        self.assertEqual(auto.pasta_rel(m, a), ".swarm/trabalho/estado/mandatos/MND-1")
        self.assertEqual(auto.pasta_rel(m, b), ".swarm/trabalho/estado/mandatos/MND-1")
        self.assertEqual(auto.pasta_rel({"id": "MND-1", "state": "DONE"}, b), ".swarm/trabalho/arquivo/mandatos/MND-1")

    def test_sessao_e_busca_nas_zonas_novas(self):
        import session
        r = novo_layout(fixture.make_repo(with_state=False))
        self._roots = [r]
        self.assertTrue(session.sessoes_dir(r).endswith(".swarm/trabalho/sessao"))
        self.assertTrue(session.resume_path(r).endswith(".swarm/trabalho/sessao/resume.json5"))


class TestCA12(Base):
    def test_guard_recusa_escrita_nas_zonas_novas(self):
        r = self.make(True)
        bad = []
        for rel in NOVAS_PROTEGIDAS:
            for actor in (None, SUB):
                code, out = g_write(r, rel, actor)
                if code != 2:
                    bad.append("%s Write %s → %d" % ("subagente" if actor else "principal", rel, code))
                elif not re.search(r"protegid|HUMANO|árvore de estado|contém área", out):
                    bad.append("%s negado por outro motivo: %s" % (rel, out[:120]))
        for command in ("echo x >> .swarm/trabalho/eventos.jsonl", "echo x > .swarm/motor/harness/guard.py",
                        "echo x > .swarm/projeto/aprovacoes/approvals.jsonl", "rm -rf .swarm/trabalho/estado"):
            code, out = g_bash(r, command)
            if code != 2:
                bad.append("principal `%s` → %d" % (command, code))
        self.assertEqual(bad, [])

    def test_controle_zona_livre_do_lead_segue_gravavel(self):
        r = self.make(True)
        code, out = g_write(r, "docs/state/nota.md")
        self.assertEqual(code, 0, out)
        code, out = g_write(r, ".swarm/projeto/conhecimento/roteiros/novo.md")
        self.assertEqual(code, 0, "os roteiros (conhecimento/) são do lead (como playbooks/): %s" % out)

    def test_config_antigo_e_mesclado_com_as_zonas_novas(self):
        r = self.make(True)
        cfgp = hcore.state_paths(r)["config"]
        os.makedirs(os.path.dirname(cfgp), exist_ok=True)
        with open(cfgp, "w") as f:  # o config.json5 que um alvo antigo traz: só as pastas antigas
            f.write('{ schema_version: 1, protected: [".swarm/state/", ".swarm/harness/", ".git/", "meu/extra/"] }\n')
        prot = hcore.load_config(r)["protected"]
        self.assertIn("meu/extra/", prot, "o que o alvo protegia segue protegido")
        for novo in (".swarm/trabalho/estado/", ".swarm/motor/harness/", ".swarm/trabalho/eventos.jsonl"):
            self.assertIn(novo, prot)
        code, out = g_write(r, ".swarm/trabalho/memoria/licao.json")
        self.assertEqual(code, 2, out)
        code, out = g_write(r, "meu/extra/x.py")
        self.assertEqual(code, 2, out)

    def test_atestado_nao_libera_estado_nem_registro_nas_zonas_novas(self):
        import attest
        for rel in (".swarm/trabalho/estado/a.json", ".swarm/trabalho/backlog/a.json", ".swarm/trabalho/arquivo/a.json",
                    ".swarm/trabalho/eventos.jsonl", ".swarm/trabalho/INDICE.md", ".swarm/trabalho/memoria/m.json",
                    ".swarm/trabalho/sessao/resume.json5", ".swarm/.engine/projection.json"):
            self.assertFalse(attest.attestable(rel), rel)
        for rel in (".swarm/motor/harness/guard.py", ".swarm/motor/comandos/cs-estado", ".swarm/projeto/time.json5",
                    ".swarm/regeneracao/manifesto-emit.json5", ".swarm/projeto/contexto/billing.md"):
            self.assertTrue(attest.attestable(rel), rel)
        self.assertTrue(attest.attestable(".swarm/harness/guard.py"), "controle: o layout antigo segue atestável")
        self.assertFalse(attest.attestable(".swarm/state/a.json"), "controle: estado antigo segue fora")

    def test_check_diff_trata_zona_nova_como_estado_do_motor(self):
        import guard as G
        r = self.make(True)
        cs(r, "criar", "epico", "--titulo", "E", "--objetivo", "o")
        env = dict(os.environ)
        subprocess.run(["git", "-C", r, "add", "-A"], check=True, env=env)
        self.assertEqual(G.check_diff(r, staged=True), [], "estado gravado pelo motor passa")
        d = os.path.join(r, ".swarm", "trabalho", "estado", "epicos", "orfao")
        os.makedirs(d)
        with open(os.path.join(d, "epico.json"), "w") as f:
            f.write("{}\n")
        subprocess.run(["git", "-C", r, "add", "-A"], check=True, env=env)
        bad = G.check_diff(r, staged=True)
        self.assertTrue(any("trabalho/estado/epicos/orfao" in b for b in bad), bad)

    def test_script_do_harness_por_caminho_novo_e_chamada_do_harness(self):
        import bashscan
        import guard as G
        r = self.make(True)
        hp = G.harness_paths(r)
        self.assertTrue(hp["state"].endswith(".swarm/motor/harness/state.py"), hp["state"])
        self.assertTrue(hp["bin_state"].endswith(".swarm/motor/comandos/cs-state"), hp["bin_state"])
        self.assertTrue(hp["bin_state~pt"].endswith(".swarm/motor/comandos/cs-estado"), hp["bin_state~pt"])
        for cmd in ("python3 .swarm/motor/harness/state.py quadro", "sh .swarm/motor/comandos/cs-estado quadro",
                    "python3 \"$X/.swarm/motor/harness/state.py\" quadro"):
            s = bashscan.scan(cmd, r, r, hp)
            tools = [c["tool"].split("~")[0] for c in s.harness_calls]
            if "$X" in cmd:
                self.assertTrue(s.unanalyzable or "state" in tools, "variável não resolvida deve ser recusada")
            else:
                self.assertIn("state", tools, cmd)
        s = bashscan.scan("python3 .swarm/motor/harness/state.py quadro", r, r, G.harness_paths(self.make(False)))
        self.assertNotIn("state", [c["tool"].split("~")[0] for c in s.harness_calls],
                         "fora do motor do alvo (caminho de outro layout) não vira chamada do harness")

    def test_ato_humano_pelo_script_recusado_no_caminho_novo_e_no_antigo(self):
        r = self.make(True)
        bad = []
        for cmd in ("python3 .swarm/harness/state.py reconhecer-legado --motivo x",
                    "python3 .swarm/motor/harness/state.py reconhecer-legado --motivo x",
                    "sh .swarm/motor/comandos/cs-estado reconhecer-legado --motivo x",
                    "sh .swarm/bin/cs-estado dispensar-verificacao T-1 --motivo x"):
            for actor in (None, SUB):
                code, out = g_bash(r, cmd, actor)
                if code != 2:
                    bad.append("%s `%s` → %d" % ("subagente" if actor else "principal", cmd, code))
        self.assertEqual(bad, [])

    def test_sessao_do_motor_protegida_por_write_e_bash(self):
        """F1 (ciclo 3): o carimbo e o resume da sessão (trabalho/sessao/) só o motor grava; antes moravam em
        `.swarm/state/sessoes/` (protegido). Principal E subagente, Write E Bash (redireção, rm, mv, cp)."""
        r = self.make(True)
        bad = []
        for rel in (".swarm/trabalho/sessao/20261201T000000Z.json5", ".swarm/trabalho/sessao/resume.json5"):
            for actor in (None, SUB):
                code, out = g_write(r, rel, actor)
                if code != 2:
                    bad.append("%s Write %s → %d" % ("subagente" if actor else "principal", rel, code))
        for command in ("echo x > .swarm/trabalho/sessao/z.json5", "echo x >> .swarm/trabalho/sessao/resume.json5",
                        "rm -f .swarm/trabalho/sessao/resume.json5", "rm -rf .swarm/trabalho/sessao",
                        "mv docs/a.json5 .swarm/trabalho/sessao/z.json5", "cp docs/a.json5 .swarm/trabalho/sessao/z.json5"):
            for actor in (None, SUB):
                code, out = g_bash(r, command, actor)
                if code != 2:
                    bad.append("%s `%s` → %d" % ("subagente" if actor else "principal", command, code))
        self.assertEqual(bad, [])
        prot = hcore.load_config(r)["protected"]
        self.assertIn(".swarm/trabalho/sessao/", prot)
        self.assertIn(".swarm/trabalho/sessao/", hcore.TREE_PROTECTED)

    def test_sessao_config_antigo_mesclado_protege_a_sessao(self):
        r = self.make(True)
        cfgp = hcore.state_paths(r)["config"]
        os.makedirs(os.path.dirname(cfgp), exist_ok=True)
        with open(cfgp, "w") as f:
            f.write('{ schema_version: 1, protected: [".swarm/state/", ".git/"] }\n')
        self.assertIn(".swarm/trabalho/sessao/", hcore.load_config(r)["protected"])
        code, out = g_write(r, ".swarm/trabalho/sessao/20261201T000000Z.json5")
        self.assertEqual(code, 2, out)

    def test_check_diff_trata_sessao_como_estado_do_motor(self):
        import guard as G
        r = self.make(True)
        d = os.path.join(r, ".swarm", "trabalho", "sessao")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "20261201T000000Z.json5"), "w") as f:
            f.write("{}\n")
        subprocess.run(["git", "-C", r, "add", "-A"], check=True)
        bad = [b for b in G.check_diff(r, staged=True) if "trabalho/sessao" in b]
        self.assertEqual(bad, [], "sessão é estado do motor (o validate decide), não área a atestar")

    def test_controle_motor_grava_e_le_a_sessao(self):
        """O próprio motor (cs-sessao salvar/carregar) não se tranca para fora de trabalho/sessao/."""
        r = self.make(True)
        sess = os.path.join(fixture.ENGINE, "session.py")
        env = dict(os.environ, CLAUDE_PROJECT_DIR=r)
        p = subprocess.run([sys.executable, sess, "--root", r, "salvar", "--feito", "sonda da Ana", "--proximo", "y"],
                           cwd=r, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(p.returncode, 0, (p.stdout + p.stderr).decode())
        import session
        d = session.sessoes_dir(r)
        self.assertTrue(d.endswith(".swarm/trabalho/sessao"), d)
        gravados = [x for x in os.listdir(d) if x.endswith(".json")]
        self.assertEqual(len(gravados), 1, gravados)
        p = subprocess.run([sys.executable, sess, "--root", r, "carregar"], cwd=r, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(p.returncode, 0, (p.stdout + p.stderr).decode())
        self.assertIn(gravados[0], p.stdout.decode())
        self.assertIn("fez: sonda da Ana", p.stdout.decode())
        code, out = g_bash(r, "python3 .swarm/motor/harness/session.py salvar --feito x --proximo y")
        self.assertEqual(code, 0, "a chamada do motor pelo principal segue permitida: %s" % out)

    def test_controle_layout_antigo_protegido_como_antes(self):
        r = self.make(False)  # os caminhos ANTIGOS seguem protegidos no layout das zonas (união fail-closed)
        for rel in (".swarm/harness/guard.py", ".swarm/state/x.json", ".swarm/events.jsonl", ".swarm/approvals.jsonl",
                    ".swarm/memory/m.json", ".swarm/bin/cs-state"):
            code, out = g_write(r, rel)
            self.assertEqual(code, 2, "%s → %d %s" % (rel, code, out))


class TestCA13(Base):
    def test_selftest_reprova_hook_pendurado(self):
        import selftest
        r = self.make(True)
        h = os.path.join(r, ".git", "hooks", "pre-commit")
        os.makedirs(os.path.dirname(h), exist_ok=True)
        if os.path.lexists(h):
            os.remove(h)
        os.symlink("../../.swarm/motor/comandos/cs-nao-existe", h)
        res = selftest.git_hook_probes(r)
        self.assertEqual(len(res), 1)
        self.assertFalse(res[0]["ok"])
        self.assertIn("pre-commit", res[0]["probe"] + res[0]["msg"])

    def test_controle_hook_bom_e_hook_do_projeto_nao_reprovam(self):
        import selftest
        r = self.make(True)
        h = os.path.join(r, ".git", "hooks", "pre-commit")
        os.makedirs(os.path.dirname(h), exist_ok=True)
        alvo = os.path.join(r, ".swarm", "motor", "comandos", "cs-pre-commit")
        os.makedirs(os.path.dirname(alvo), exist_ok=True)
        with open(alvo, "w") as f:
            f.write("#!/bin/sh\nexit 0\n")
        if os.path.lexists(h):
            os.remove(h)
        os.symlink("../../.swarm/motor/comandos/cs-pre-commit", h)
        self.assertTrue(all(x["ok"] for x in selftest.git_hook_probes(r)))
        os.remove(h)
        with open(h, "w") as f:  # hook próprio do projeto (arquivo comum): não é nosso, fica fora
            f.write("#!/bin/sh\nexit 0\n")
        self.assertEqual(selftest.git_hook_probes(r), [])

    def test_sondas_do_selftest_valem_nos_dois_layouts(self):
        import selftest
        for novo in (True, False):
            fio = os.path.join(tempfile.mkdtemp(prefix="cs-z-"), "guarda.sh")
            with open(fio, "w") as f:  # wrapper de teste: o do alvo é do instalador (task 10)
                f.write('#!/bin/sh\nexec "%s" "%s" "$1"\n' % (sys.executable, GUARD))
            sb = selftest.make_sandbox(novo)
            try:
                self.assertTrue(hcore.zones_new(sb))
                self.assertTrue(os.path.isdir(os.path.join(sb, ".swarm", "motor")), "o sandbox nasce nas zonas")
                self.assertFalse(os.path.lexists(os.path.join(sb, ".swarm", "team.json5")), "nada no layout antigo")
                res = selftest.probes(fio, sb)
                falhas = [x["probe"] + " " + x.get("msg", "") for x in res if not x["ok"]]
                self.assertEqual(falhas, [], "make_sandbox(%s)" % novo)
                nomes_sondas = " | ".join(x["probe"] for x in res)
                for esperado in ("subagente escreve no motor", "principal escreve no eventos.jsonl",
                                 "principal escreve registro humano", "principal escreve carimbo de sessão",
                                 "Bash grava carimbo de sessão"):
                    self.assertIn(esperado, nomes_sondas)
            finally:
                shutil.rmtree(sb, ignore_errors=True)
                shutil.rmtree(os.path.dirname(fio), ignore_errors=True)


class TestAgenteHistorico(unittest.TestCase):
    """Reabertura (QA fase 2, B): o upgrade traduz o gate `reviewer` → `revisor` no roster, mas o dado histórico
    (eventos append-only, board) guarda `by: "reviewer"`. O motor normaliza o NOME DE AGENTE pela tabela única
    (`agentes` de nomes.json5) ao comparar review/autor/gates — fail-closed: só `reviewer` vale como `revisor`."""

    def setUp(self):
        import cmds
        from fixture import A
        self.root = fixture.make_repo()
        fixture.dispatched(self.root)
        fixture.submit_ok(self.root)
        cmds.verify(self.root, A, "T-1")

    def tearDown(self):
        fixture.rm(self.root)

    def probs(self, reviews, gates, autor=None):
        import engine
        board = hcore.load_board(self.root)
        task = hcore.find(board, "task", "T-1")
        task["reviews"] = [{"by": b, "verdict": v, "attempt": task["attempts"], "findings": "ok x.py:1"}
                           for b, v in reviews]
        ctx = engine.Ctx(self.root, board)
        ctx.team = {"agents": [a for a in ctx.team["agents"] if a.get("kind") != "gate"]
                    + [{"name": g, "kind": "gate", "territory": []} for g in gates]}
        ent = dict(engine.latest_deleg(task))
        if autor:
            ent["agent"] = autor
        return engine.GUARDS["reviews_satisfy_class"](ctx, "deleg", ent, {})

    def test_review_historica_do_reviewer_conta_para_o_gate_revisor(self):
        self.assertEqual(self.probs([("reviewer", "PASS")], ["revisor", "security"]), [])

    def test_controle_review_do_revisor_conta_para_o_gate_revisor(self):
        self.assertEqual(self.probs([("revisor", "PASS")], ["revisor"]), [])

    def test_failclosed_reviewer_sem_gate_revisor_nao_conta(self):
        p = self.probs([("reviewer", "PASS")], ["security"])
        self.assertTrue(any("tem 0" in x for x in p), p)

    def test_failclosed_autor_revisor_e_review_reviewer_e_auto_review(self):
        p = self.probs([("reviewer", "PASS")], ["revisor", "security"], autor="revisor")
        self.assertTrue(any("tem 0" in x for x in p), p)
        p = self.probs([("revisor", "PASS")], ["revisor", "security"], autor="reviewer")
        self.assertTrue(any("tem 0" in x for x in p), p)

    def test_reviewer_e_revisor_sao_o_mesmo_gate_o_ultimo_vale(self):
        import engine
        board = hcore.load_board(self.root)
        task = hcore.find(board, "task", "T-1")
        task["reviews"] = [{"by": "reviewer", "verdict": "FAIL", "attempt": task["attempts"]},
                           {"by": "revisor", "verdict": "PASS", "attempt": task["attempts"]}]
        self.assertEqual(sorted(engine.current_reviews(task)), ["revisor"])
        self.assertEqual(engine.review_outcome(task), "PASS")
        self.assertEqual(self.probs([("reviewer", "PASS"), ("revisor", "PASS")], ["revisor"]),
                         [], "o mesmo gate não pode contar duas vezes, mas basta 1")
        self.assertEqual(task["reviews"][0]["by"], "reviewer", "o dado não é reescrito")

    def test_needs_specialist_do_reviewer_resolvido_pelo_proprio_revisor_continua_aberto(self):
        import engine
        board = hcore.load_board(self.root)
        task = hcore.find(board, "task", "T-1")
        task["reviews"] = [{"by": "reviewer", "verdict": "NEEDS_SPECIALIST", "attempt": task["attempts"]},
                           {"by": "revisor", "verdict": "PASS", "attempt": task["attempts"]}]
        self.assertEqual(len(engine.open_specialist_requests(task)), 1, "o próprio gate não resolve o NEEDS_SPECIALIST")


class TestRosterReviewerERevisorDistintos(unittest.TestCase):
    """Reabertura ciclo 2 (RNF-02): a tradução histórica `reviewer`→`revisor` só vale quando o ROSTER não declara
    `reviewer` como agente próprio. Roster com os DOIS gates ⇒ duas identidades (nome cru, como antes da reabertura):
    FAIL de um não é apagado pelo PASS do outro, min 2 conta os dois, e não há agent_conflict falso."""

    GATES = ["reviewer", "revisor"]

    def setUp(self):
        import cmds
        from fixture import A
        self.root = fixture.make_repo()
        fixture.dispatched(self.root)
        fixture.submit_ok(self.root)
        cmds.verify(self.root, A, "T-1")

    def tearDown(self):
        fixture.rm(self.root)

    def ctx_task(self, reviews, gates=None, min_reviews=None):
        import engine
        board = hcore.load_board(self.root)
        task = hcore.find(board, "task", "T-1")
        task["reviews"] = [{"by": b, "verdict": v, "attempt": task["attempts"], "findings": "ok x.py:1"}
                           for b, v in reviews]
        ctx = engine.Ctx(self.root, board)
        ctx.team = {"agents": [a for a in ctx.team["agents"] if a.get("kind") != "gate"]
                    + [{"name": g, "kind": "gate", "territory": []} for g in (gates or self.GATES)]}
        if min_reviews is not None:
            c = dict(ctx.cls(ctx.task_class(task)), min_gate_reviews=min_reviews, review_required=True)
            ctx.cls = lambda name, _c=c: _c
        return ctx, task

    def guard(self, ctx, task):
        import engine
        return engine.GUARDS["reviews_satisfy_class"](ctx, "deleg", dict(engine.latest_deleg(task)), {})

    def test_reviewer_fail_e_revisor_pass_fail_vence(self):
        import engine
        ctx, task = self.ctx_task([("reviewer", "FAIL"), ("revisor", "PASS")])
        self.assertEqual(engine.review_outcome(task, ctx.team), "FAIL")
        p = self.guard(ctx, task)
        self.assertTrue(any("FAIL de reviewer" in x and "FAIL vence" in x for x in p), p)

    def test_revisor_fail_e_reviewer_pass_fail_vence(self):
        import engine
        ctx, task = self.ctx_task([("revisor", "FAIL"), ("reviewer", "PASS")])
        self.assertEqual(engine.review_outcome(task, ctx.team), "FAIL")
        p = self.guard(ctx, task)
        self.assertTrue(any("FAIL de revisor" in x and "FAIL vence" in x for x in p), p)

    def test_min_2_com_pass_dos_dois_conta_2(self):
        import engine
        ctx, task = self.ctx_task([("reviewer", "PASS"), ("revisor", "PASS")], min_reviews=2)
        self.assertEqual(sorted(engine.current_reviews(task, ctx.team)), ["reviewer", "revisor"])
        self.assertEqual(self.guard(ctx, task), [])
        ctx, task = self.ctx_task([("reviewer", "PASS")], min_reviews=2)
        p = self.guard(ctx, task)
        self.assertTrue(any("tem 1" in x for x in p), p)

    def test_needs_specialist_do_reviewer_e_roteavel_ao_revisor_sem_conflito_falso(self):
        import autonomy
        import engine
        ctx, task = self.ctx_task([("reviewer", "NEEDS_SPECIALIST")])
        self.assertEqual([b for b, _ in engine.open_specialist_requests(task, ctx.team)], ["reviewer"])
        conds = [c for c, _ in autonomy._conditions(self.root, ctx.board, {}, ctx, [task])]
        self.assertNotIn("agent_conflict", conds, "há outro gate (revisor) para quem rotear")
        # o PASS do OUTRO gate resolve o pedido (são identidades distintas)
        ctx, task = self.ctx_task([("reviewer", "NEEDS_SPECIALIST"), ("revisor", "PASS")])
        self.assertEqual(engine.open_specialist_requests(task, ctx.team), [])
        self.assertEqual(engine.review_outcome(task, ctx.team), "PASS")

    def test_controle_roster_so_com_reviewer_nome_cru(self):
        import engine
        ctx, task = self.ctx_task([("reviewer", "PASS")], gates=["reviewer"])
        self.assertEqual(self.guard(ctx, task), [])
        self.assertEqual(hcore.agente_atual("reviewer", ctx.team), "reviewer")
        self.assertEqual(hcore.agente_atual("reviewer", {"agents": [{"name": "revisor", "kind": "gate"}]}), "revisor")

    def test_pick_gate_exclui_o_reviewer_historico_no_roster_migrado(self):
        import auto
        ctx, _ = self.ctx_task([], gates=["revisor", "security"])
        self.assertEqual(auto.pick_gate(ctx, {}, None, exclude={"reviewer"}), "security")
        # roster com os dois: `reviewer` excluído não exclui o `revisor` (identidades distintas)
        ctx, _ = self.ctx_task([], gates=["reviewer", "revisor"])
        self.assertEqual(auto.pick_gate(ctx, {}, None, exclude={"reviewer"}), "revisor")



def _scripts_no_path():
    sc = os.path.dirname(os.path.dirname(fixture.ENGINE))
    if sc not in sys.path:
        sys.path.insert(0, sc)


class TestRosterDuplicadoNaoTraduz(unittest.TestCase):
    """Reabertura ciclo 3 (RNF-02, defesa em camadas): o roster que declarava `reviewer` E `revisor` não pode virar,
    pelo upgrade ou à mão, um roster com dois `revisor` em que o FAIL histórico de `reviewer` passe a valer como o
    `revisor` e seja apagado pelo PASS do outro gate. (1) o upgrade não renomeia (e recusa: test_iter31_upgrade);
    (2) o motor não traduz o nome histórico se o nome novo aparece mais de uma vez no roster (nome cru)."""

    def setUp(self):
        import cmds
        from fixture import A
        self.root = fixture.make_repo()
        p = hcore.zpath(self.root, "team.json5")
        team = hcore.read_any(p)
        team["agents"].append({"name": "revisor", "kind": "gate", "territory": []})
        with open(p, "w") as fh:                           # uma chave por linha, como o roster que o emit grava
            fh.write(json.dumps(team, indent=2) + "\n")
        fixture.dispatched(self.root)
        fixture.submit_ok(self.root)
        cmds.verify(self.root, A, "T-1")

    def tearDown(self):
        fixture.rm(self.root)

    def gates(self):
        return [a["name"] for a in hcore.read_any(hcore.zpath(self.root, "team.json5"))["agents"]
                if a.get("kind") == "gate"]

    def accept_recusa(self):
        import cmds
        from fixture import A
        with self.assertRaises(hcore.Refused) as cm:
            cmds.accept(self.root, A, "T-1")
        self.assertIn("FAIL de reviewer", str(cm.exception))
        task = hcore.find(hcore.load_board(self.root), "task", "T-1")
        self.assertNotEqual(task["status"], "ACCEPTED")

    def reviews(self):
        import cmds
        from fixture import A
        cmds.review(self.root, A, "T-1", "reviewer", "FAIL", "quebra src/billing/discount.py:1")
        cmds.review(self.root, A, "T-1", "revisor", "PASS", "ok src/billing/discount.py:1")

    def test_agente_atual_com_duplicata_do_nome_novo_volta_cru(self):
        dup = {"agents": [{"name": "revisor", "kind": "gate"}, {"name": "revisor", "kind": "gate"}]}
        self.assertEqual(hcore.agente_atual("reviewer", dup), "reviewer")
        self.assertEqual(hcore.gate_agents_atuais(dup), {"revisor"})
        self.assertEqual(hcore.agente_atual("reviewer", {"agents": [{"name": "revisor", "kind": "gate"}]}), "revisor",
                         "controle: sem duplicata a tradução do ciclo 1 segue valendo")

    def test_roster_com_dois_revisor_fail_historico_do_reviewer_vence(self):
        import engine
        board = hcore.load_board(self.root)
        task = hcore.find(board, "task", "T-1")
        task["reviews"] = [{"by": b, "verdict": v, "attempt": task["attempts"], "findings": "ok x.py:1"}
                           for b, v in (("reviewer", "FAIL"), ("revisor", "PASS"))]
        ctx = engine.Ctx(self.root, board)
        ctx.team = {"agents": [a for a in ctx.team["agents"] if a.get("kind") != "gate"]
                    + [{"name": g, "kind": "gate", "territory": []} for g in ("revisor", "security", "revisor")]}
        self.assertEqual(engine.review_outcome(task, ctx.team), "FAIL")
        p = engine.GUARDS["reviews_satisfy_class"](ctx, "deleg", dict(engine.latest_deleg(task)), {})
        self.assertTrue(any("FAIL de reviewer" in x and "FAIL vence" in x for x in p), p)

    def test_ponta_a_ponta_sonda_do_revisor_accept_continua_recusando(self):
        _scripts_no_path()
        from upgrade import core
        self.assertEqual(self.gates(), ["reviewer", "security", "revisor"])
        self.reviews()
        self.accept_recusa()
        sp = os.path.dirname(hcore.zpath(self.root, "team.json5"))
        while os.path.basename(sp) != ".swarm":
            sp = os.path.dirname(sp)
        rec = {}
        core._migra_agente(sp, self.root, rec)            # camada 1: com `revisor` já declarado, não renomeia
        self.assertEqual(self.gates(), ["reviewer", "security", "revisor"], "o upgrade gerou nome duplicado")
        self.accept_recusa()
        # camada 2: roster editado À MÃO com a duplicata (o que o upgrade do ciclo 2 produzia)
        p = hcore.zpath(self.root, "team.json5")
        with open(p, encoding="utf-8") as fh:
            txt = fh.read()
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(re.sub(r'"reviewer"', '"revisor"', txt))
        self.assertEqual(self.gates(), ["revisor", "security", "revisor"])
        self.accept_recusa()
        with open(hcore.state_paths(self.root)["events"], encoding="utf-8") as fh:
            ev = fh.read()
        self.assertIn('"by":"reviewer"', ev.replace(" ", ""), "o evento histórico foi reescrito")


if __name__ == "__main__":
    unittest.main()
