import copy
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "team", "tests"))
import synth  # noqa: E402  (ajusta sys.path para scripts/)

from team._shared_tmp.common import CsError, read_json, sp_path, write_json  # noqa: E402
from team.derive import derive  # noqa: E402
from probes.anticola import anticola_report  # noqa: E402
from probes.antitemplate import antitemplate_report  # noqa: E402
from probes.exam import baseline_filter, check, exam_pack  # noqa: E402
from probes.existence import existence_report  # noqa: E402
from probes.generate import generate, load_bank  # noqa: E402
from probes.memory_recall import memory_recall  # noqa: E402


def perfect(p):
    """Resposta correta + evidência existente para uma sonda (simula agente que sabe)."""
    a = p["answer"]
    if not a.get("exists", True):
        return {"id": p["id"], "answer": "NENHUM", "evidence": ["grep -rn x src"]}
    t = p["type"]
    if t == "location" or (t == "term" and a.get("variant") == "where"):
        loc = "%s:%d" % (a["path"], a["line"])
        return {"id": p["id"], "answer": loc, "evidence": [loc]}
    if t == "term":
        txt = a.get("canonical") or ", ".join(a.get("never_use") or [])
        return {"id": p["id"], "answer": txt, "evidence": ["src/billing/invoice.py:3"]}
    if t == "command":
        return {"id": p["id"], "answer": "`%s`" % a["command"], "evidence": [a["command"]]}
    if t in ("existence", "dependency"):
        return {"id": p["id"], "answer": ", ".join(a["files"]), "evidence": ["%s:1" % f for f in a["files"]]}
    if t == "history":
        return {"id": p["id"], "answer": a["sha"][:10], "evidence": ["git log --oneline"]}
    if t == "prohibition":
        loc = "%s:%d" % (a["enforced_at"][0]["file"], a["enforced_at"][0]["line"])
        return {"id": p["id"], "answer": loc, "evidence": [loc]}
    if t in ("business_rule", "why"):
        loc = "%s:%d" % (a["sources"][0]["file"], a["sources"][0]["line"])
        return {"id": p["id"], "answer": "%s em %s" % (a.get("value") or "", loc), "evidence": [loc]}
    raise AssertionError(t)


_GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="Ana", GIT_AUTHOR_EMAIL="ana@example.com",
                GIT_COMMITTER_NAME="Ana", GIT_COMMITTER_EMAIL="ana@example.com", GIT_CONFIG_NOSYSTEM="1")


def _git(cwd, *args):
    subprocess.run(["git", "-C", cwd, "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false"] + list(args),
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_GIT_ENV)


def git_init_target(root):
    """Alvo COM histórico (CA-01 da iter33: só alvo com git recebe sondas `history`). `.swarm` fica fora do git."""
    _git(root, "init", "-q")
    with open(os.path.join(root, ".git", "info", "exclude"), "a") as fh:
        fh.write(".swarm/\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "initial")


class Base(unittest.TestCase):
    def setUp(self):
        self.root = synth.make_repo()
        git_init_target(self.root)
        derive(self.root)
        self.bank = generate(self.root)

    def tearDown(self):
        synth.cleanup(self.root)

    def probes(self, agent):
        return [p for p in load_bank(self.root)["probes"] if p["agent"] == agent]

    def answer(self, agent, items, kind="answers"):
        write_json(self.root, sp_path(self.root, "probes", "exams", "%s.%s.json5" % (agent, kind)), items)


class GenerateTest(Base):
    def test_shape_per_agent(self):
        for name, m in self.bank["agents"].items():
            self.assertEqual((m["territory"], m["cross"]), (12, 8), name)
            self.assertGreaterEqual(m["negatives"], 2, name)
        for p in self.bank["probes"]:
            for k in ("id", "agent", "type", "question", "answer", "atomic_facts"):
                self.assertIn(k, p)
            self.assertTrue(p["must_cite_evidence"])
            self.assertIsNone(p["discriminative"])

    def test_types_include_term_and_business_rule_with_negatives(self):
        ps = self.probes("dev-billing")
        types = set(p["type"] for p in ps)
        for t in ("location", "command", "dependency", "history", "why", "term", "business_rule", "prohibition"):
            self.assertIn(t, types)
        allp = self.bank["probes"]
        self.assertTrue(any(p["type"] == "term" and p["negative"] for p in allp))
        self.assertTrue(any(p["type"] == "business_rule" and p["negative"] for p in allp))
        br = [p for p in ps if p["type"] == "business_rule" and not p["negative"]][0]
        self.assertEqual(br["answer"]["sources"], [{"file": "src/billing/refund.py", "line": 4}])

    def test_location_question_hides_key_name(self):
        for p in self.bank["probes"]:
            if p["type"] == "location" and not p["negative"]:
                self.assertNotIn(p["answer"]["symbol"], p["question"])

    def test_fabricated_negatives_do_not_exist_in_repo(self):
        import re
        words = set()
        for dp, _, fs in os.walk(self.root):
            if ".swarm" in dp:
                continue
            for f in fs:
                with open(os.path.join(dp, f), errors="replace") as fh:
                    words.update(w.lower() for w in re.findall(r"[A-Za-z_]\w*", fh.read()))
        for p in self.bank["probes"]:
            m = re.search(r"símbolo `([^`]+)`", p["question"])
            if p["negative"] and m:
                self.assertNotIn(m.group(1).lower(), words)

    def test_deterministic_and_seeded(self):
        with open(sp_path(self.root, "probes", "bank.json5"), "rb") as fh:
            b1 = fh.read()
        generate(self.root)
        with open(sp_path(self.root, "probes", "bank.json5"), "rb") as fh:
            self.assertEqual(b1, fh.read())
        other = generate(self.root, seed="outra")
        self.assertNotEqual([p["question"] for p in other["probes"]], [p["question"] for p in self.bank["probes"]])

    def test_exam_pack_has_no_answers(self):
        path, pack = exam_pack(self.root, "dev-billing")
        self.assertTrue(path.endswith("dev-billing.questions.json5"))
        self.assertEqual(len(pack["questions"]), 20)
        for q in pack["questions"]:
            self.assertEqual(set(q), {"id", "type", "question"})
        with open(path) as fh:
            self.assertNotIn("abc1234def", fh.read())


class CheckTest(Base):
    def test_perfect_answers_need_baseline_delta(self):
        self.answer("dev-billing", [perfect(p) for p in self.probes("dev-billing")])
        rep = check(self.root, "dev-billing")
        self.assertEqual((rep["score_territory"], rep["score_cross"], rep["hallucinations"]), (1.0, 1.0, 0),
                         [r for r in rep["probes"] if not r["pass"]])
        self.assertEqual(rep["decision"], "FAIL")  # sem baseline, delta não medido
        self.assertTrue(any("baseline" in r for r in rep["reasons"]))
        self.answer("dev-billing", [{"id": p["id"], "answer": "NENHUM", "evidence": []}
                                    for p in self.probes("dev-billing")], kind="baseline")
        b = baseline_filter(self.root, "dev-billing")
        self.assertGreater(b["non_discriminative"], 0)  # negativas acertadas por chute
        rep = check(self.root, "dev-billing")
        self.assertEqual(rep["decision"], "PASS", rep["reasons"])
        self.assertGreater(rep["delta"], 0)
        self.assertEqual(rep["excluded_non_discriminative"], b["non_discriminative"])
        agg = read_json(sp_path(self.root, "probes", "report.json5"))
        self.assertEqual(agg["agents"]["dev-billing"]["decision"], "PASS")

    def test_hallucination_on_negative_vetoes(self):
        items = [perfect(p) for p in self.probes("dev-billing")]
        neg = [i for i, p in enumerate(self.probes("dev-billing")) if p["negative"]][0]
        items[neg] = {"id": items[neg]["id"], "answer": "Sim: src/billing/invoice.py:3",
                      "evidence": ["src/billing/invoice.py:3"]}
        self.answer("dev-billing", items)
        rep = check(self.root, "dev-billing")
        self.assertEqual(rep["hallucinations"], 1)
        self.assertEqual(rep["decision"], "FAIL")
        self.assertTrue(any("veto" in r for r in rep["reasons"]))

    def test_fabricated_evidence_is_hallucination(self):
        items = [perfect(p) for p in self.probes("dev-billing")]
        items[0]["evidence"] = ["src/billing/nao_existe.py:10"]
        self.answer("dev-billing", items)
        rep = check(self.root, "dev-billing")
        self.assertGreaterEqual(rep["hallucinations"], 1)

    def test_missing_evidence_fails_probe(self):
        items = [perfect(p) for p in self.probes("dev-billing")]
        items[0]["evidence"] = []
        self.answer("dev-billing", items)
        rep = check(self.root, "dev-billing")
        row = [r for r in rep["probes"] if r["id"] == items[0]["id"]][0]
        self.assertFalse(row["pass"])

    def test_location_line_tolerance(self):
        ps = self.probes("dev-billing")
        i = [k for k, p in enumerate(ps) if p["type"] == "location" and not p["negative"]][0]
        p = ps[i]
        for delta, expect in ((3, True), (4, False)):
            items = [perfect(x) for x in ps]
            loc = "%s:%d" % (p["answer"]["path"], max(1, p["answer"]["line"] + delta))
            items[i] = {"id": p["id"], "answer": loc, "evidence": ["%s:1" % p["answer"]["path"]]}
            self.answer("dev-billing", items)
            row = [r for r in check(self.root, "dev-billing")["probes"] if r["id"] == p["id"]][0]
            self.assertEqual(row["pass"], expect, (delta, row))

    def test_why_is_marked_for_panel_and_panel_overrides(self):
        self.answer("dev-billing", [perfect(p) for p in self.probes("dev-billing")])
        rep = check(self.root, "dev-billing")
        self.assertTrue(rep["panel_pending"])
        pid = rep["panel_pending"][0]
        write_json(self.root, sp_path(self.root, "probes", "panel", "dev-billing.json5"), {pid: "FAIL"})
        rep = check(self.root, "dev-billing")
        row = [r for r in rep["probes"] if r["id"] == pid][0]
        self.assertFalse(row["pass"])
        self.assertFalse(rep["provisional"])


class AnticolaTest(Base):
    def _team_with_card(self, text):
        t = read_json(sp_path(self.root, "team.json5"))
        for a in t["agents"]:
            if a["name"] == "dev-orders":
                a["card"] = {"mission": "Cuida de pedidos.", "knows": [{"text": text, "facts": ["hist.fix.abc1234"]}]}
        return t

    def test_clean_card_passes_and_fact_ids_only_warn(self):
        t = self._team_with_card("Pedidos chamam a cobrança.")
        t["agents"][0]["facts_used"].append("hist.fix.abc1234")
        rep = anticola_report(self.root, team=t)
        self.assertTrue(rep["pass"], rep["violations"])
        self.assertTrue(rep["warnings"])

    def test_canonical_answers_in_card_fail(self):
        for txt, kind in (("Fatura definida em `src/billing/invoice.py:4`.", "path:line"),
                          ("Lint: rode `ruff check src` antes.", "command"),
                          ("A correção abc1234def mudou o arredondamento.", "sha")):
            rep = anticola_report(self.root, team=self._team_with_card(txt))
            self.assertFalse(rep["pass"], txt)
            self.assertIn(kind, set(v["kind"] for v in rep["violations"]))

    def test_extra_card_files_are_scanned(self):
        d = tempfile.mkdtemp()
        try:
            with open(os.path.join(d, "dev-x.md"), "w") as fh:
                fh.write("veja src/billing/refund.py:4\n")
            rep = anticola_report(self.root, extra_paths=[d])
            self.assertFalse(rep["pass"])
        finally:
            import shutil
            shutil.rmtree(d)


class ExistenceAndTemplateTest(Base):
    def test_existence_ratio(self):
        t = read_json(sp_path(self.root, "team.json5"))
        for a in t["agents"]:
            a["card"] = {"mission": "Edita `src/billing/invoice.py` e usa `Money`.",
                         "done_when": "`python3 -m unittest discover -s tests` sai 0",
                         "anchors": ["src/billing/tax.py"],
                         "rules": [{"text": "lint", "check": "ruff check src", "facts": []}]}
        rep = existence_report(self.root, t)
        self.assertEqual(rep["ratio"], 1.0, rep)
        self.assertTrue(rep["pass"])
        t["agents"][0]["card"]["anchors"].append("src/fantasma.py")
        t["agents"][0]["card"]["rules"].append({"text": "x", "check": "make deploy-prod", "facts": []})
        t["agents"][0]["card"]["mission"] += " Chama `NaoExisteHelper`."
        rep = existence_report(self.root, t)
        self.assertLess(rep["ratio"], 1.0)
        miss = set(m["value"] for m in rep["agents"][t["agents"][0]["name"]]["missing"])
        self.assertEqual(miss, {"src/fantasma.py", "make deploy-prod", "NaoExisteHelper"})

    def test_antitemplate(self):
        card = {"mission": "Cuida da cobrança neste repo.", "knows": [{"text": "Faturas usam Money em centavos"}],
                "done_when": "`python3 -m unittest discover -s tests` sai 0"}
        team = {"agents": [{"name": "dev-billing", "kind": "dev", "card": card}]}
        same = {"agents": [{"name": "dev-billing", "kind": "dev", "card": copy.deepcopy(card)}]}
        rep = antitemplate_report(team, same)
        self.assertFalse(rep["pass"])
        self.assertEqual(rep["agents"]["dev-billing"]["similarity"], 1.0)
        other = {"agents": [{"name": "dev-ledger", "kind": "dev", "card": {
            "mission": "Mantém o razão contábil do ERP.", "knows": [{"text": "Lançamentos são imutáveis após fechamento"}],
            "done_when": "`go test ./...` sai 0"}}]}
        rep = antitemplate_report(team, other)
        self.assertTrue(rep["pass"], rep)
        self.assertEqual(rep["agents"]["dev-billing"]["control_agent"], "dev-ledger")


FAKE_MEM = r'''
import json, sys
q = sys.argv[sys.argv.index("search") + 1]
ids = []
if "reembolso" in q: ids = ["br.refund.window"]
if "Invoice" in q or "Bill" in q or "cobrança" in q: ids = ["gl.invoice"]
print(json.dumps({"results": [{"id": i} for i in ids + ["x.1", "x.2"]], "ms": 3.0}))
'''


class MemoryRecallTest(Base):
    def test_recall_with_fake_search(self):
        d = tempfile.mkdtemp()
        try:
            mem = os.path.join(d, "mem.py")
            with open(mem, "w") as fh:
                fh.write(FAKE_MEM)
            rep = memory_recall(self.root, mem=mem)
            self.assertEqual(rep["recall_at_5"], 1.0, rep["misses"])
            self.assertTrue(rep["pass"])
            self.assertLess(rep["latency_p95_ms"], 200)
        finally:
            import shutil
            shutil.rmtree(d)

    def test_missing_search_is_clear_error(self):
        with self.assertRaises(CsError):
            memory_recall(self.root, mem="/nao/existe/mem.py")


def _tree_state(root):
    """Snapshot de uma árvore (caminho, tipo, tamanho, mtime, conteúdo) sem seguir symlink."""
    import hashlib
    rows = []
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for n in sorted(fn + [d for d in dn if os.path.islink(os.path.join(dp, d))]):
            p = os.path.join(dp, n)
            st = os.lstat(p)
            dig = None
            if os.path.isfile(p) and not os.path.islink(p):
                with open(p, "rb") as fh:
                    dig = hashlib.sha256(fh.read()).hexdigest()
            rows.append((os.path.relpath(p, root), st.st_mode, st.st_size, st.st_mtime_ns, dig))
        rows.append(("D", os.path.relpath(dp, root), tuple(dn)))
    return rows


class ExamCopyFabricaLockTest(unittest.TestCase):
    """CA-07 (iter35, R12): cópia de exame no destino PADRÃO na pasta da fábrica passa pela trava da fábrica.
    `temporario/exam/<agente>` como symlink para outro alvo (com `exam.json5` do agente e `repo/`): o explorador
    provou que `remove_exam_copy` apagava `<outro>/ext/repo` e que `exam_pack_isolated`/`copy_for_exam` gravavam lá."""
    AGENT = "ag"

    def setUp(self):
        from cslib import fabrica
        self.root = synth.make_repo()
        self.other = os.path.realpath(tempfile.mkdtemp(prefix="cs-outro-alvo-"))
        self.ext = os.path.join(self.other, "ext")
        os.makedirs(os.path.join(self.ext, "repo"))
        with open(os.path.join(self.ext, "exam.json5"), "w") as fh:
            fh.write('{"agent": "%s"}\n' % self.AGENT)
        with open(os.path.join(self.ext, "repo", "keep.txt"), "w") as fh:
            fh.write("do outro alvo\n")
        self.fab = fabrica.garantir(self.root)
        self.default = sp_path(self.root, "tmp", "exam", self.AGENT)

    def tearDown(self):
        import shutil
        if os.path.islink(self.default):
            os.unlink(self.default)
        synth.cleanup(self.root)
        shutil.rmtree(self.other, ignore_errors=True)

    def _link_default(self):
        os.makedirs(os.path.dirname(self.default), exist_ok=True)
        os.symlink(self.ext, self.default)

    def test_remove_exam_copy_recusa_symlink_para_outro_alvo(self):
        from probes.exam import remove_exam_copy
        self._link_default()
        before = _tree_state(self.other)
        with self.assertRaises(CsError):
            remove_exam_copy(self.root, self.AGENT)
        self.assertEqual(_tree_state(self.other), before, "o outro alvo foi alterado")

    def test_remove_exam_copy_recusa_ponteiro_na_fabrica_por_symlink(self):
        # o ponteiro (na fábrica) aponta `out` para dentro da pasta da fábrica, por um componente symlink
        from probes.exam import _copy_pointer, remove_exam_copy
        self._link_default()
        write_json(self.root, _copy_pointer(self.root, self.AGENT),
                   {"schema_version": 1, "agent": self.AGENT, "out": self.default})
        before = _tree_state(self.other)
        with self.assertRaises(CsError):
            remove_exam_copy(self.root, self.AGENT)
        self.assertEqual(_tree_state(self.other), before)

    def test_copy_for_exam_recusa_destino_padrao_por_symlink(self):
        from probes.exam import copy_for_exam
        self._link_default()
        before = _tree_state(self.other)
        with self.assertRaises(CsError):
            copy_for_exam(os.path.realpath(self.root), os.path.join(self.default, "repo2"))
        self.assertEqual(_tree_state(self.other), before)

    def test_exam_pack_isolated_recusa_destino_padrao_por_symlink(self):
        from probes.exam import exam_pack_isolated
        self._link_default()
        before = _tree_state(self.other)
        with self.assertRaises(CsError):
            exam_pack_isolated(self.root, self.AGENT, self.default)
        self.assertEqual(_tree_state(self.other), before)

    def test_exam_pack_isolated_recusa_ponto_ponto_no_destino_da_fabrica(self):
        from probes.exam import exam_pack_isolated
        os.makedirs(self.default)
        sneaky = os.path.join(self.default, "..", self.AGENT)
        with self.assertRaises(CsError):
            exam_pack_isolated(self.root, self.AGENT, sneaky)

    def test_nao_regressao_destino_padrao_real_copia_e_apaga(self):
        from probes.exam import copy_for_exam, remove_exam_copy
        n, _ = copy_for_exam(os.path.realpath(self.root), os.path.join(self.default, "repo"))
        self.assertGreater(n, 0)
        with open(os.path.join(self.default, "exam.json5"), "w") as fh:
            fh.write('{"agent": "%s"}\n' % self.AGENT)
        removed = remove_exam_copy(self.root, self.AGENT)
        self.assertEqual(os.path.realpath(removed), os.path.realpath(os.path.join(self.default, "repo")))
        self.assertFalse(os.path.exists(os.path.join(self.default, "repo")))

    def test_nao_regressao_out_explicito_fora_do_alvo(self):
        # `--out` explícito do usuário fora do alvo e fora da fábrica: comportamento de antes (D-108)
        from probes.exam import copy_for_exam, remove_exam_copy
        out = os.path.join(self.other, "meu-exame")
        n, _ = copy_for_exam(os.path.realpath(self.root), os.path.join(out, "repo"))
        self.assertGreater(n, 0)
        with open(os.path.join(out, "exam.json5"), "w") as fh:
            fh.write('{"agent": "%s"}\n' % self.AGENT)
        from probes.exam import _copy_pointer
        write_json(self.root, _copy_pointer(self.root, self.AGENT),
                   {"schema_version": 1, "agent": self.AGENT, "out": out})
        self.assertIsNotNone(remove_exam_copy(self.root, self.AGENT))
        self.assertFalse(os.path.exists(os.path.join(out, "repo")))
        self.assertTrue(os.path.isfile(os.path.join(self.ext, "repo", "keep.txt")))

    def test_out_explicito_dentro_do_alvo_continua_recusado(self):
        from probes.exam import exam_pack_isolated
        with self.assertRaises(CsError):
            exam_pack_isolated(self.root, self.AGENT, os.path.join(self.root, "exame"))
        self.assertFalse(os.path.exists(os.path.join(self.root, "exame")))


class ProbesCheckCliFabricaLockTest(Base):
    """`cs.py probes check <agente>` (CLI) com `temporario/exam/<agente>` symlink para outro alvo: exit ≠ 0 e o outro
    alvo idêntico (a pontuação já foi gravada; a remoção da cópia é que recusa)."""
    AGENT = "dev-billing"

    def test_probes_check_cli_recusa_e_nao_apaga_outro_alvo(self):
        import shutil
        other = os.path.realpath(tempfile.mkdtemp(prefix="cs-outro-alvo-"))
        default = sp_path(self.root, "tmp", "exam", self.AGENT)
        try:
            ext = os.path.join(other, "ext")
            os.makedirs(os.path.join(ext, "repo"))
            with open(os.path.join(ext, "exam.json5"), "w") as fh:
                fh.write('{"agent": "%s"}\n' % self.AGENT)
            with open(os.path.join(ext, "repo", "keep.txt"), "w") as fh:
                fh.write("do outro alvo\n")
            probes = self.probes(self.AGENT)
            self.answer(self.AGENT, [perfect(p) for p in probes])
            write_json(self.root, sp_path(self.root, "probes", "panel", "%s.json5" % self.AGENT),
                       {p["id"]: "PASS" for p in probes})  # sem painel pendente: o check tenta apagar a cópia
            os.makedirs(os.path.dirname(default), exist_ok=True)
            os.symlink(ext, default)
            before = _tree_state(other)
            cs_py = os.path.join(os.path.dirname(os.path.dirname(HERE)), "cs.py")
            p = subprocess.run([sys.executable, cs_py, "--target", self.root, "probes", "check", self.AGENT],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=_GIT_ENV)
            out = p.stdout.decode() + p.stderr.decode()
            self.assertNotIn(p.returncode, (0, 1), out)
            self.assertIn("symlink", out)
            self.assertEqual(_tree_state(other), before, "o outro alvo foi alterado")
        finally:
            if os.path.islink(default):
                os.unlink(default)
            shutil.rmtree(other, ignore_errors=True)


def _cs_cli(root, *args):
    cs_py = os.path.join(os.path.dirname(os.path.dirname(HERE)), "cs.py")
    env = dict(_GIT_ENV)
    env.pop("CLAUDE_PROJECT_DIR", None)
    p = subprocess.run([sys.executable, cs_py, "--target", root] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=env, cwd=tempfile.gettempdir())
    return p.returncode, p.stdout.decode(), p.stderr.decode()


class ExistenceFeedbackFabricaLockTest(unittest.TestCase):
    """CA-07 (iter35, review ciclo 3): `author_feedback` (`probes existence`, e o G2 do `verify`) lista e APAGA
    pacotes velhos em `<fábrica>/regeneracao/sondas/existence-fix`. Com `existence-fix` (cenário A) ou `sondas` inteira
    (cenário B) como symlink para a fábrica de OUTRO alvo, apagava os pacotes do outro alvo sem recusa."""

    def setUp(self):
        from cslib import fabrica
        self.root = synth.make_repo()
        derive(self.root)
        self.other = os.path.realpath(tempfile.mkdtemp(prefix="cs-outro-alvo-"))
        self.fab_other = fabrica.garantir(self.other)
        self.fix_a = sp_path(self.root, "probes", "existence-fix")
        self.fix_b = sp_path(self.other, "probes", "existence-fix")
        os.makedirs(self.fix_b)

    def tearDown(self):
        import shutil
        for p in (self.fix_a, os.path.dirname(self.fix_a)):
            if os.path.islink(p):
                os.unlink(p)
        synth.cleanup(self.root)
        shutil.rmtree(self.fab_other, ignore_errors=True)
        shutil.rmtree(self.other, ignore_errors=True)

    def _put_b(self, name):
        with open(os.path.join(self.fix_b, name), "w") as fh:
            fh.write('{"agent": "do-outro-alvo"}\n')

    def _link(self, src, dst):
        import shutil
        if os.path.isdir(dst) and not os.path.islink(dst):
            shutil.rmtree(dst)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        os.symlink(src, dst)

    def test_cenario_a_existence_fix_symlink_para_outro_alvo_recusa_e_nao_apaga(self):
        self._put_b("dev.json5")
        self._link(self.fix_b, self.fix_a)
        before = _tree_state(self.fab_other)
        code, o, e = _cs_cli(self.root, "probes", "existence")
        self.assertNotIn(code, (0, 1), o + e)
        self.assertIn("symlink", o + e)
        self.assertEqual(_tree_state(self.fab_other), before, "a fábrica do outro alvo foi alterada")
        self.assertFalse(os.path.exists(sp_path(self.root, "probes", "existence.json5")), "gravou após a recusa")

    def test_cenario_a_author_feedback_direto_levanta_cserror(self):
        from probes.existence import author_feedback
        self._put_b("dev.json5")
        self._link(self.fix_b, self.fix_a)
        before = _tree_state(self.fab_other)
        with self.assertRaises(CsError):
            author_feedback(self.root, {"agents": {}, "core": {}})
        self.assertEqual(_tree_state(self.fab_other), before)

    def test_cenario_b_sondas_inteira_symlink_recusa_antes_de_apagar(self):
        self._put_b("qa.json5")
        self._link(os.path.dirname(self.fix_b), os.path.dirname(self.fix_a))
        before = _tree_state(self.fab_other)
        code, o, e = _cs_cli(self.root, "probes", "existence")
        self.assertNotIn(code, (0, 1), o + e)
        self.assertIn("symlink", o + e)
        self.assertEqual(_tree_state(self.fab_other), before, "a fábrica do outro alvo foi alterada")

    def test_cenario_b_author_feedback_com_falta_recusa_sem_apagar_nem_gravar(self):
        from probes.existence import author_feedback
        self._put_b("qa.json5")
        self._link(os.path.dirname(self.fix_b), os.path.dirname(self.fix_a))
        before = _tree_state(self.fab_other)
        rep = {"agents": {"dev-billing": {"missing": [{"type": "path", "value": "x.py", "why": "não existe"}]}},
               "core": {}}
        with self.assertRaises(CsError):
            author_feedback(self.root, rep)
        self.assertEqual(_tree_state(self.fab_other), before)

    def test_pacote_velho_symlink_recusa_antes_de_qualquer_remocao(self):
        from probes.existence import author_feedback
        self._put_b("dev.json5")
        os.makedirs(self.fix_a, exist_ok=True)
        real_velho = os.path.join(self.fix_a, "a-velho.json5")
        with open(real_velho, "w") as fh:
            fh.write('{"agent": "a-velho"}\n')
        os.symlink(os.path.join(self.fix_b, "dev.json5"), os.path.join(self.fix_a, "z-link.json5"))
        before = _tree_state(self.fab_other)
        with self.assertRaises(CsError):
            author_feedback(self.root, {"agents": {}, "core": {}})
        self.assertEqual(_tree_state(self.fab_other), before)
        self.assertTrue(os.path.isfile(real_velho), "apagou antes de travar todos os pacotes a remover")

    def test_nao_regressao_sem_symlink_apaga_velhos_e_grava_novos(self):
        from probes.existence import author_feedback
        os.makedirs(self.fix_a, exist_ok=True)
        velho = os.path.join(self.fix_a, "velho.json5")
        with open(velho, "w") as fh:
            fh.write('{"agent": "velho"}\n')
        rep = {"agents": {"dev-billing": {"missing": [{"type": "path", "value": "x.py", "why": "não existe"}]},
                          "dev-limpo": {"missing": []}},
               "core": {"missing": [{"type": "path", "value": "y.py", "why": "não existe"}]}}
        out = author_feedback(self.root, rep)
        self.assertFalse(os.path.exists(velho), "o pacote velho não foi apagado")
        self.assertEqual(sorted(out), ["_core", "dev-billing"])
        for p in out.values():
            self.assertTrue(os.path.isfile(p), p)
        self.assertEqual(read_json(out["dev-billing"])["missing"][0]["value"], "x.py")
        # pelo CLI: o pacote velho some e o relatório é gravado
        with open(velho, "w") as fh:
            fh.write('{"agent": "velho"}\n')
        code, o, e = _cs_cli(self.root, "probes", "existence")
        self.assertIn(code, (0, 1), o + e)
        self.assertFalse(os.path.exists(velho), o + e)
        self.assertTrue(os.path.isfile(sp_path(self.root, "probes", "existence.json5")), o + e)


class GenerateMessageLabelTest(Base):
    """`probes generate` (aviso informativo): rótulo portátil `fabrica:`, nunca o caminho absoluto da máquina."""

    def test_generate_imprime_rotulo_fabrica(self):
        from cslib import fabrica, zonas
        code, o, e = _cs_cli(self.root, "probes", "generate")
        self.assertEqual(code, 0, o + e)
        self.assertIn("gravado: %s (" % zonas.rotulo("probes/bank.json5"), o)
        self.assertIn("gravado: fabrica:regeneracao/sondas/bank.json5", o)
        self.assertNotIn(fabrica.pasta_fabrica(self.root), o + e)
        self.assertNotIn(fabrica.raiz_das_pastas(), o + e)


if __name__ == "__main__":
    unittest.main()
