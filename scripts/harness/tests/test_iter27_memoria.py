"""iter27 (0.15.0, task 03) — forma interna EM INGLÊS: o item da árvore e o carimbo de sessão ficam em memória com as
chaves en do arquivo (`ITEM_SCHEMA`/`SESSION_SCHEMA`) e `kind: "epic"`. A tradução pt → en acontece só na ENTRADA
(arquivo legado e replay dos `tput` antigos); o arquivo gravado não muda um byte. Pessoa = "Ana"."""
import copy
import json
import os
import subprocess
import sys
import unittest

import fixture
import hcore
import session
import tree
from test_iter23_arvore import C1, cs_ok, item, new_id, task_args, us_args

SESSION_CLI = os.path.join(fixture.ENGINE, "session.py")

# chaves pt PROIBIDAS em memória, por caminho (as de ITEM_SCHEMA/SESSION_SCHEMA da 0.14.0)
PT_ITEM = {"tipo", "como", "quero", "para", "criterios", "teste", "reproducao", "motivo", "aceite", "epico",
           "objetivo", "metrica", "meta", "reaberta", "reaberturas", "historico"}
PT_CRIT = {"teste"}
PT_HIST = {"acao", "de", "para"}
PT_CLOSED = {"entregue", "devolvido", "metricas", "origem"}
PT_METRICS = {"tentativas", "status_m2"}
PT_SESSION = {"blocos"}
PT_BLOCK = {"titulo", "linhas"}


def _closed_bad(c, where):
    out = ["%s.%s" % (where, k) for k in c if k in PT_CLOSED]
    m = c.get("metrics") if isinstance(c.get("metrics"), dict) else c.get("metricas")
    if isinstance(m, dict):
        out += ["%s.metrics.%s" % (where, k) for k in m if k in PT_METRICS]
    return out


def pt_item_paths(it, where="item"):
    """caminhos com chave pt (ou kind epico) num item em memória; vazio = forma en."""
    out = ["%s.%s" % (where, k) for k in it if k in PT_ITEM]
    if it.get("kind") == "epico":
        out.append("%s.kind=epico" % where)
    for c in it.get("acceptance_criteria") or []:
        out += ["%s.acceptance_criteria[].%s" % (where, k) for k in c if k in PT_CRIT]
    for h in it.get("history") or []:
        out += ["%s.history[].%s" % (where, k) for k in h if k in PT_HIST]
    if isinstance(it.get("closed"), dict):
        out += _closed_bad(it["closed"], where + ".closed")
    for r in it.get("reopenings") or []:
        if isinstance(r.get("closed"), dict):
            out += _closed_bad(r["closed"], where + ".reopenings[].closed")
    return out


def pt_session_paths(rec, where="stamp"):
    out = ["%s.%s" % (where, k) for k in rec if k in PT_SESSION]
    for b in rec.get("blocks") or []:
        out += ["%s.blocks[].%s" % (where, k) for k in b if k in PT_BLOCK]
    return out


def tree_of(board):
    return board.get("tree") or {}


class Memoria(unittest.TestCase):
    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.epc = new_id(self.root, "epic", "--title", "Fiscal da Ana", "--objective", "nota")
        self.spr = new_id(self.root, "sprint", "--goal", "meta da Ana", "--epic", self.epc)
        cs_ok(self.root, "start", self.epc)
        cs_ok(self.root, "start", self.spr)
        self.us = new_id(self.root, *us_args("us a", "src/billing/total.py", "--sprint", self.spr))
        self.ch = new_id(self.root, *task_args("CHORE", "c", "src/billing/tax.py", "--motivo", "m", "--sprint", self.spr))
        cs_ok(self.root, "amend", self.us, "--field", "como", "--after", "gerente", "--reason", "Ana pediu")
        cs_ok(self.root, "start", self.us)

    def tearDown(self):
        fixture.rm(self.root)

    def events(self):
        recs, errs, _ = hcore.read_chain(os.path.join(self.root, ".swarm", "events.jsonl"))
        self.assertEqual(errs, [])
        return [r for r in recs if r.get("type") != "init"]

    def test_arvore_carregada_sem_chave_pt(self):
        t = tree_of(hcore.load_board(self.root))
        self.assertGreaterEqual(len(t), 4)
        bad = []
        for iid, it in sorted(t.items()):
            bad += pt_item_paths(it, iid)
        self.assertEqual(bad, [])
        self.assertEqual(t[self.epc]["kind"], "epic")
        self.assertEqual(t[self.us]["as_a"], "gerente")
        self.assertEqual(t[self.us]["acceptance_criteria"][0]["test"], "tests.test_billing")
        self.assertEqual(t[self.ch]["reason"], "m")
        self.assertEqual(t[self.spr]["goal"], "meta da Ana")
        self.assertEqual(t[self.spr]["epic"], self.epc)

    def test_fechado_e_reaberto_sem_chave_pt(self):
        s = new_id(self.root, *task_args("CHORE", "avulsa da Ana", "src/billing/avulsa.py", "--motivo", "m", "--standalone"))
        cs_ok(self.root, "drop", s, "--reason", "Ana desistiu")
        cs_ok(self.root, "reopen", s, "--reason", "Ana voltou")
        it = item(self.root, s)
        self.assertEqual(pt_item_paths(it, s), [])
        self.assertEqual(it["reopened"], 1)
        self.assertEqual(it["reopenings"][0]["closed"]["origin"], "state")
        self.assertIn("metrics", it["reopenings"][0]["closed"])

    def test_tput_novo_grava_item_en(self):
        bad = []
        for ev in self.events():
            for op in ev.get("ops") or []:
                if op and op[0] == "tput":
                    bad += pt_item_paths(op[3], op[1])
        self.assertEqual(bad, [])

    def test_arquivo_gravado_e_o_mesmo_de_antes(self):
        """o arquivo é a projeção en do item; a forma pt de hoje (item_to_pt) leva ao MESMO texto."""
        for iid, it in tree_of(hcore.load_board(self.root)).items():
            with open(os.path.join(tree.tree_root(self.root), it["path"]), encoding="utf-8") as f:
                txt = f.read()
            disk = json.loads(txt)
            status = disk.pop("status", None)
            old_way = hcore.item_file_text(hcore.item_to_pt(it), tree.HEADER, status)
            self.assertEqual(txt, old_way, iid)
            self.assertEqual(txt, hcore.item_file_text(it, tree.HEADER, status), iid)

    def test_replay_misto_pt_en_igual_a_projecao(self):
        evs = self.events()
        base = hcore.new_board()
        mixed = hcore.new_board()
        n = 0
        for ev in evs:
            ops = ev.get("ops") or []
            hcore.apply_ops(base, copy.deepcopy(ops))
            ops_pt = copy.deepcopy(ops)
            for op in ops_pt:
                if op and op[0] == "tput":
                    n += 1
                    if n % 2:                       # metade dos tput na forma histórica (pt, kind epico)
                        op[3] = hcore.item_to_pt(op[3])
            hcore.apply_ops(mixed, ops_pt)
        self.assertGreater(n, 4)
        self.assertEqual(tree_of(mixed), tree_of(base))
        self.assertEqual(tree_of(base), tree_of(hcore.load_board(self.root)))
        for iid, it in tree_of(mixed).items():
            self.assertEqual(pt_item_paths(it, iid), [])

    def test_item_in_e_identidade_sobre_en_e_traduz_pt(self):
        en = copy.deepcopy(tree_of(hcore.load_board(self.root))[self.us])
        self.assertEqual(hcore.item_in(copy.deepcopy(en)), en)
        self.assertEqual(hcore.item_to_en(copy.deepcopy(en)), en)
        pt = hcore.item_to_pt(en)
        self.assertIn("tipo", pt)
        self.assertEqual(hcore.item_in(pt), en)
        self.assertEqual(hcore.item_in({"kind": "epico", "path": "backlog/epicos/E/epico.json5"}),
                         {"kind": "epic", "path": "backlog/epicos/E/epico.json"})

    def test_carimbo_de_sessao_em_memoria_sem_chave_pt(self):
        p = subprocess.run([sys.executable, SESSION_CLI, "--root", self.root, "save"], cwd=self.root,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(p.returncode, 0, p.stdout.decode() + p.stderr.decode())
        path, rec = session.last_stamp(self.root)
        self.assertIsInstance(rec, dict)
        self.assertEqual(pt_session_paths(rec), [])
        self.assertEqual(len(rec["blocks"]), 8)
        self.assertEqual(set(rec["blocks"][0]), {"title", "lines"})
        with open(path, encoding="utf-8") as f:
            disk = json.load(f)
        disk.pop(hcore.GENERATED_BY, None)
        self.assertEqual(rec, disk)                       # o arquivo tem as mesmas chaves da memória
        legacy = hcore.session_to_pt(disk)
        self.assertEqual(hcore.session_in(legacy), rec)   # carimbo pt antigo entra como en
        self.assertEqual(pt_session_paths(hcore.session_in(legacy)), [])

    def test_item_status_normaliza_kind_epico_do_disco(self):
        it = item(self.root, self.epc)
        p = os.path.join(tree.tree_root(self.root), it["path"])
        with open(p, encoding="utf-8") as f:
            txt = f.read()
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt.replace('"kind": "epic"', '"kind": "epico"'))
        cs_ok(self.root, "validate", "--strict")                       # o disco antigo segue valendo
        self.assertEqual(item(self.root, self.epc)["kind"], "epic")    # e entra como epic
        cs_ok(self.root, "migrate", "item-status")
        with open(p, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["kind"], "epic")
        cs_ok(self.root, "validate", "--strict")


class LicaoCandidata(unittest.TestCase):
    """`cs-auto status`: a reflexão de um nó aceito depois de retry vira lição candidata — lida do item EM MEMÓRIA
    (`history[].action`), venha a nota do motor novo (`tv.note`) ou do disco/replay antigo (`historico[].acao`)."""

    def setUp(self):
        self.root = fixture.make_repo(with_state=False)
        cs_ok(self.root, "init")
        self.ch = new_id(self.root, *task_args("CHORE", "c", "src/billing/tax.py", "--motivo", "m", "--standalone"))

    def tearDown(self):
        fixture.rm(self.root)

    @staticmethod
    def info(it, attempts=2):
        return {"N1": {"cls": "aceito", "it": it, "t": {"attempts": attempts}, "n": {"task": it["id"]}}}

    def test_reflexao_gravada_pelo_motor_vira_licao(self):
        import auto
        auto.tree_note(self.root, "lead", self.ch, "reflexao", texto="falhou o total; muda: arredondar",
                       evidencia="src/billing/tax.py:1", tentativa=2, mandato=None)
        tv = tree.load_view(self.root)
        it = tv.items[self.ch]
        self.assertEqual(pt_item_paths(it, self.ch), [])
        self.assertEqual(auto.candidate_lessons(tv, {}, self.info(it)),
                         [{"task": self.ch, "no": "N1", "texto": "falhou o total; muda: arredondar",
                           "sinal": "src/billing/tax.py:1"}])
        self.assertEqual(auto.candidate_lessons(tv, {}, self.info(it, attempts=1)), [])

    def test_reflexao_do_historico_pt_antigo_vira_licao(self):
        import auto
        old = {"id": "2026-01-01-01", "kind": "task", "tipo": "CHORE",
               "historico": [{"acao": "criado", "por": "lead"},
                             {"acao": "reflexao", "texto": "Ana: faltou o caso zero", "evidencia": "tests/x.py:3"}]}
        it = hcore.item_in(old)
        self.assertEqual(auto.candidate_lessons(None, {}, self.info(it)),
                         [{"task": "2026-01-01-01", "no": "N1", "texto": "Ana: faltou o caso zero",
                           "sinal": "tests/x.py:3"}])


if __name__ == "__main__":
    unittest.main()
