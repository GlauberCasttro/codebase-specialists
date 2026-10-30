"""iter28 CA-05: as transições da ÁRVORE (start, close, park, drop, reopen, move, plan × epic, sprint, feature, story,
task) estão declaradas em `machines.json5` (`tree_transitions`) e a declaração é conferida nos dois sentidos:

  * cobertura: todo par (comando, nível) que o `tree.py` executa está declarado, com zona de origem, destino e guardas;
    todo par recusado por desenho está declarado `refused` (sem from/to); nada além dos 7 comandos e 5 níveis;
  * sonda: em alvo temporário, construído só pela CLI, cada par roda em cada zona — zona em `from` ⇒ sai 0 e termina
    em `to`; zona fora de `from` ⇒ recusa (RC 1) sem gravar; par `refused` ⇒ recusa sem gravar;
  * guardas: a tabela DECLARA, o código GUARDA. Critério de nome: cada guarda declarada tem um MARCADOR estável no
    `engine/tree.py` (nome de função ou trecho fixo da recusa) mapeado em GUARD_MARKERS; guarda sem marcador, marcador
    que sumiu do código ou marcador órfão (sem uso na tabela) reprovam.
"""
import ast
import io
import os
import re
import shutil
import tokenize
import unittest

import fixture
import hcore
import j5
import tree
from test_iter23_arvore import AG, C1, VERIFY, cs, cs_ok, new_id

ZONES = ("backlog", "state", "archive")
LEVELS = ("epic", "sprint", "feature", "story", "task")
CMDS = ("start", "close", "park", "drop", "reopen", "move", "plan")
TOKENS = ("=", "origin", "parent")
GUARD_RX = re.compile(r"^[a-z][a-z0-9_]*$")
WHY = "motivo da Ana"
SUMMARY = "fechado pela Ana"
ACEITE = "python3 -c \"import os,sys; sys.exit(0 if os.path.isfile('aceite.ok') else 1)\""

EXECUTED = [("start", "epic"), ("start", "sprint"), ("start", "feature"), ("start", "task"),
            ("close", "task"), ("close", "story"), ("close", "feature"), ("close", "sprint"), ("close", "epic"),
            ("park", "feature"),
            ("drop", "task"), ("drop", "sprint"), ("drop", "feature"),
            ("reopen", "task"), ("reopen", "story"), ("reopen", "feature"), ("reopen", "sprint"), ("reopen", "epic"),
            ("move", "sprint"), ("move", "feature"), ("move", "story"), ("move", "task"),
            ("plan", "task"), ("plan", "story")]
REFUSED = [("start", "story"), ("move", "epic"), ("park", "epic"), ("park", "sprint"), ("park", "story"),
           ("park", "task"), ("drop", "epic"), ("drop", "story"), ("plan", "epic"), ("plan", "sprint"),
           ("plan", "feature")]

# nome da guarda -> marcador estável no engine/tree.py (nome de função ou trecho fixo da recusa)
GUARD_MARKERS = {
    "only_from_backlog": "nada a iniciar",
    "epic_objective_dor": "DoR do épico",
    "sprint_goal_dor": "DoR da sprint",
    "parent_epic_in_state": "pertence ao épico",
    "one_open_sprint_per_epic": "_one_open_sprint(",
    "one_feature_active": "UMA feature por vez",
    "feature_has_sprint": "sem sprint: toda feature executa",
    "sprint_in_state": "da feature %s não está em execução",
    "feature_dor": "P = feature_dor(",
    "task_not_closed": "está fechada: cs-state reopen",
    "task_planned_first": "está no backlog: planeje antes",
    "task_not_started_in_m2": "já iniciada (M2 %s)",
    "task_dor": "P = task_dor(",
    "dag_collision": "auto.dag_collision",
    "not_already_closed": "já está fechado (archive/)",
    "no_open_sprints_under_epic": "tem sprints abertas",
    "return_needs_reason": "--return exige --reason",
    "no_open_items_under_sprint": "sprint %s tem itens abertos:",
    "no_open_items_under_feature": "feature %s tem itens abertos",
    "acceptance_green": "teste de aceite vermelho",
    "no_open_tasks_under_story": "tem tasks pendentes",
    "m2_accepted_or_dropped": "close só depois de ACCEPTED",
    "fix_test_green": "o teste do BUG segue vermelho",
    "chore_verify_green": "verify-cmd vermelho agora",
    "feature_in_state": "nada a estacionar",
    "no_task_in_progress": "tem tasks em andamento (feche, escale ou drope antes)",
    "reason_required": "drop exige --reason",
    "sprint_never_started": "já foi iniciada: feche com",
    "no_open_items_under_sprint_drop": "tem itens abertos — descarte",
    "no_task_in_progress_drop": "D-0-12",
    "task_never_started_in_m2": "o descarte segue o fluxo da M2",
    "only_from_archive": "nada a reabrir",
    "parent_not_closed": "o pai de %s está fechado",
    "not_closed_move": "está fechado: reabra antes",
    "move_target_given": "informe --to",
    "move_target_not_closed": "\"%s está fechado\" % tgt[\"id\"]",
    "sprint_goes_in_epic": "sprint só vai dentro de épico",
    "epic_in_state_for_running_sprint": "épico %s não está em execução",
    "feature_goes_in_sprint": "feature só vai dentro de sprint",
    "no_task_in_progress_move": "tem tasks em andamento:",
    "standalone_only_task": "--standalone só vale para task",
    "sprint_in_state_for_running_feature": "sprint %s não está em execução\"",
    "story_goes_in_feature": "story só vai dentro de feature",
    "task_goes_in_feature_sprint_or_story": "task vai dentro de feature, sprint ou story",
    "task_not_in_progress": "_not_started(tv, it)",
    "story_not_closed_plan": "nada a planejar",
    "plan_target_is_sprint": "_parent_folder(tv, sprint, (\"sprint\",))",
}

# o marcador de uma guarda pode mudar por par (a mesma guarda tem outro texto na função de outro comando/nível)
PAIR_MARKERS = {
    ("drop", "feature", "not_already_closed"): "já está fechada",
    ("move", "feature", "no_task_in_progress_move"): "feature %s tem tasks em andamento:",
    ("move", "story", "no_task_in_progress_move"): "story %s tem tasks em andamento:",
}
# (comando, nível) -> funções do tree.py que executam o par: a guarda é procurada SÓ nelas (e, quando a função ramifica
# por `k == "<nível>"`, só no ramo daquele nível), sem docstring nem comentário, nunca na `def` do auxiliar
OWNERS = {
    ("start", "epic"): ["start"], ("start", "sprint"): ["start"], ("start", "feature"): ["start"],
    ("start", "task"): ["start_task"],
    ("close", "task"): ["close"], ("close", "story"): ["close"], ("close", "feature"): ["close"],
    ("close", "sprint"): ["close"], ("close", "epic"): ["close"],
    ("park", "feature"): ["park"],
    ("drop", "task"): ["drop"], ("drop", "sprint"): ["drop"], ("drop", "feature"): ["feature_drop"],
    ("reopen", "task"): ["reopen"], ("reopen", "story"): ["reopen"], ("reopen", "feature"): ["reopen"],
    ("reopen", "sprint"): ["reopen"], ("reopen", "epic"): ["reopen"],
    ("move", "sprint"): ["move"], ("move", "feature"): ["move"], ("move", "story"): ["move"], ("move", "task"): ["move"],
    ("plan", "task"): ["plan"], ("plan", "story"): ["_plan_story"],
}

_CACHE = {}
_SRC = {}


def _kind_level(test):
    if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq) \
            and isinstance(test.comparators[0], ast.Constant) and isinstance(test.comparators[0].value, str) \
            and ast.unparse(test.left).replace('"', "'") in ("k", "it['kind']"):
        return test.comparators[0].value
    return None


def owner_source(fname, level):
    """Código da função `fname` do tree.py para o `level`: sem docstring, sem comentário e sem os ramos
    `if k == "<outro nível>"` (o else só fica para os níveis que nenhum ramo listou)."""
    key = (fname, level)
    if key in _SRC:
        return _SRC[key]
    if "mod" not in _SRC:
        with open(os.path.join(fixture.ENGINE, "tree.py"), encoding="utf-8") as f:
            text = f.read()
        _SRC["mod"] = (text, ast.parse(text))
    text, mod = _SRC["mod"]
    fns = [n for n in mod.body if isinstance(n, ast.FunctionDef) and n.name == fname]
    if len(fns) != 1:
        raise AssertionError("tree.%s: função dona não encontrada" % fname)
    fn = fns[0]
    lines = text.splitlines()
    blank = set()
    if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(fn.body[0].value, ast.Constant) \
            and isinstance(fn.body[0].value.value, str):
        blank.update(range(fn.body[0].lineno, fn.body[0].end_lineno + 1))

    def drop_body(body):
        blank.update(range(body[0].lineno, body[-1].end_lineno + 1))

    def chain(node):
        segs, cur, els = [], node, []
        while True:
            lv = _kind_level(cur.test)
            if lv is None:
                return
            segs.append((lv, cur.body))
            if len(cur.orelse) == 1 and isinstance(cur.orelse[0], ast.If) and _kind_level(cur.orelse[0].test):
                cur = cur.orelse[0]
                continue
            els = cur.orelse
            break
        for lv, body in segs:
            if lv != level:
                drop_body(body)
        if els and level in [lv for lv, _ in segs]:
            drop_body(els)

    for st in fn.body:
        if isinstance(st, ast.If):
            chain(st)
    seg = lines[fn.lineno - 1:fn.end_lineno]
    base_ln = fn.lineno
    for tok in tokenize.generate_tokens(io.StringIO("\n".join(seg) + "\n").readline):
        if tok.type == tokenize.COMMENT:
            i = tok.start[0] - 1
            seg[i] = seg[i][:tok.start[1]]
    out = "\n".join(seg[i] for i in range(len(seg)) if (base_ln + i) not in blank)
    _SRC[key] = out
    return out


def table():
    m = j5.load(os.path.join(fixture.HARNESS, "machines.json5"))
    t = m.get("tree_transitions")
    if not isinstance(t, dict):
        raise AssertionError("machines.json5 sem a tabela tree_transitions (chaves de topo: %s)" % sorted(m))
    return t


def decl(t, cmd, level):
    return (t.get(cmd) or {}).get(level)


# ---------------------------------------------------------------- alvo temporário (só pela CLI)
def snap(root):
    got = {}
    for dp, _, fns in os.walk(os.path.join(root, ".swarm")):
        for fn in fns:
            p = os.path.join(dp, fn)
            with open(p, "rb") as f:
                got[p] = f.read()
    return got


def where(root, ident):
    """(zona, item) do id (ou de um alias dele)."""
    for k, v in hcore.load_board(root)["tree"].items():
        if k == ident or ident in (v.get("aliases") or []):
            return tree.zone_of(v["path"]), v
    raise AssertionError("%s sem item na árvore" % ident)


def zone(root, ident):
    return where(root, ident)[0]


def story_tasks(root, sid):
    return sorted(i for i, x in hcore.load_board(root)["tree"].items()
                  if x["kind"] == "task" and i.startswith(sid + "/"))


def base():
    if "base" not in _CACHE:
        _CACHE["base"] = fixture.make_repo(with_state=False)
        cs_ok(_CACHE["base"], "init")
    return _CACHE["base"]


def clone(src):
    _CACHE["n"] = _CACHE.get("n", 0) + 1
    dst = "%s-c%d" % (src, _CACHE["n"])
    shutil.copytree(src, dst, symlinks=True)
    _CACHE.setdefault("clones", []).append(dst)
    return dst


def tearDownModule():
    for d in _CACHE.get("clones", []):
        fixture.rm(d)
    if "base" in _CACHE:
        fixture.rm(_CACHE["base"])


def n_epic(r):
    return new_id(r, "epic", "--title", "Pagamentos da Ana", "--objective", "pix")


def n_sprint(r, *extra):
    return new_id(r, "sprint", "--meta", "meta da Ana", *extra)


def n_feature(r, *extra, **kw):
    return new_id(r, "feature", "--title", kw.get("title", "Desconto da Ana"), "--aceite", ACEITE, *extra)


def n_story(r, fea):
    return new_id(r, "story", "--tipo", "US", "--title", "Cupom da Ana", "--feature", fea, "--agents", AG,
                  "--agents", "dev-users", "--verify-cmd", VERIFY, "--como", "cliente", "--quero", "cupom",
                  "--para", "pagar menos", "--criterio", C1)


def n_task(r, *where_):
    return new_id(r, "task", "--tipo", "US", "--agent", AG, "--title", "Tarefa da Ana", "--allowed-path",
                  "src/billing/total.py", "--verify-cmd", VERIFY, "--como", "cliente", "--quero", "cupom",
                  "--para", "pagar menos", "--criterio", C1, *where_)


def build(level, z):
    """(raiz, ids) com um item do `level` na zona `z`."""
    key = ("b", level, z)
    if key in _CACHE:
        return _CACHE[key]
    r = clone(base())
    ids = {}
    if level == "epic":
        x = n_epic(r)
        if z != "backlog":
            cs_ok(r, "start", x)
        if z == "archive":
            cs_ok(r, "close", x, "--summary", SUMMARY)
    elif level == "sprint":
        if z == "archive":      # reopen exige o pai aberto
            ids["epc"] = n_epic(r)
            cs_ok(r, "start", ids["epc"])
            x = n_sprint(r, "--epic", ids["epc"])
        else:
            x = n_sprint(r)
        if z != "backlog":
            cs_ok(r, "start", x)
        if z == "archive":
            cs_ok(r, "close", x, "--summary", SUMMARY)
    elif level == "feature":
        ids["spr"] = n_sprint(r)
        cs_ok(r, "start", ids["spr"])
        x = n_feature(r, "--sprint", ids["spr"])
        if z != "backlog":
            cs_ok(r, "start", x)
        if z == "archive":
            cs_ok(r, "feature", "drop", "--id", x, "--reason", WHY)
    elif level == "story":
        if z == "backlog":
            ids["fea"] = n_feature(r, "--backlog")
        else:
            ids["spr"] = n_sprint(r)
            cs_ok(r, "start", ids["spr"])
            ids["fea"] = n_feature(r, "--sprint", ids["spr"])
            cs_ok(r, "start", ids["fea"])
        x = n_story(r, ids["fea"])
        if z == "archive":
            for t in story_tasks(r, x):
                cs_ok(r, "drop", t, "--reason", WHY)
            cs_ok(r, "close", x, "--summary", SUMMARY)
    elif level == "task":
        if z == "state":
            ids["spr"] = n_sprint(r)
            cs_ok(r, "start", ids["spr"])
            x = n_task(r, "--sprint", ids["spr"])
        else:
            x = n_task(r, "--backlog")
            if z == "archive":
                cs_ok(r, "drop", x, "--reason", WHY)
    else:
        raise AssertionError(level)
    if zone(r, x) != z:
        raise AssertionError("fixture: %s %s deveria estar em %s (está em %s)" % (level, x, z, zone(r, x)))
    ids["x"] = x
    _CACHE[key] = (r, ids)
    return _CACHE[key]


def argv_for(cmd, level, r, ids, z):
    """preparo tolerante (RC ignorado) + argv do comando padrão + id do destino (move/plan)."""
    x, dest = ids["x"], None
    if cmd == "close":
        if level == "task" and z != "backlog":      # backlog: sem preparo, a guarda é a do M2 (não "já está fechado")
            cs(r, "start", x)
            cs(r, "escalate", x, "--reason", WHY)
            cs(r, "drop", x, "--reason", WHY)
        elif level == "story":
            for t in story_tasks(r, x):
                if zone(r, t) != "archive":
                    cs(r, "drop", t, "--reason", WHY)
        elif level == "feature":
            with open(os.path.join(r, "aceite.ok"), "w") as f:
                f.write("ok\n")
        return ["close", x, "--summary", SUMMARY], dest
    if cmd == "start":
        return ["start", x], dest
    if cmd == "park":
        return ["park", x, "--reason", WHY], dest
    if cmd == "drop":
        if level == "feature":
            return ["feature", "drop", "--id", x, "--reason", WHY], dest
        return ["drop", x, "--reason", WHY], dest
    if cmd == "reopen":
        return ["reopen", x, "--reason", WHY], dest
    if cmd == "move":
        if level == "epic":
            dest = n_sprint(r)
        elif level == "sprint":
            dest = n_epic(r)
            if z == "state":
                cs(r, "start", dest)
        elif level == "feature":
            dest = n_sprint(r)
            cs(r, "start", dest)
        else:
            dest = n_feature(r, "--backlog", title="Outra da Ana")
        return ["move", x, "--to", dest], dest
    if cmd == "plan":
        dest = n_sprint(r)
        cs(r, "start", dest)
        return ["plan", x, "--sprint", dest], dest
    raise AssertionError(cmd)


def probe(cmd, level, z):
    key = ("p", cmd, level, z)
    if key in _CACHE:
        return _CACHE[key]
    src, ids0 = build(level, z)
    r = clone(src)
    ids = dict(ids0)
    origin = None
    if z == "archive":
        origin = (where(r, ids["x"])[1].get("closed") or {}).get("origin")
    argv, dest = argv_for(cmd, level, r, ids, z)
    before = snap(r)
    code, out, err = cs(r, *argv)
    after = snap(r)
    res = {"rc": code, "out": (out + err).strip()[:200], "origin": origin,
           "after": zone(r, ids["x"]) if code == 0 else z,
           "dest_zone": zone(r, dest) if dest else None,
           "wrote": sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))}
    _CACHE[key] = res
    return res


def resolve_to(to, z, res):
    if to == "=":
        return z
    if to == "origin":
        return res["origin"]
    if to == "parent":
        return res["dest_zone"]
    return to


# ================================================================ testes
class Cobertura(unittest.TestCase):
    def test_tabela_so_tem_os_7_comandos_e_5_niveis_com_formato(self):
        t = table()
        P = []
        for cmd, lv in t.items():
            if cmd not in CMDS or not isinstance(lv, dict):
                P.append("comando inesperado: %r" % cmd)
                continue
            for level, d in lv.items():
                pair = "%s x %s" % (cmd, level)
                if level not in LEVELS or not isinstance(d, dict):
                    P.append("%s: nível/objeto inesperado" % pair)
                elif "refused" in d:
                    if not (isinstance(d["refused"], str) and d["refused"].strip()) or "from" in d or "to" in d \
                            or "guards" in d:
                        P.append("%s: recusa = só `refused: \"<motivo>\"`" % pair)
                else:
                    fr, to, gs = d.get("from"), d.get("to"), d.get("guards")
                    if not (isinstance(fr, list) and fr and set(fr) <= set(ZONES)):
                        P.append("%s: from %r" % (pair, fr))
                    if to not in ZONES + TOKENS:
                        P.append("%s: to %r" % (pair, to))
                    if not (isinstance(gs, list) and gs and all(isinstance(g, str) and GUARD_RX.match(g) for g in gs)):
                        P.append("%s: guards %r" % (pair, gs))
        self.assertEqual(P, [], "\n".join(P))

    def test_todo_par_executado_esta_declarado_e_todo_recusado_esta_refused(self):
        t = table()
        miss = ["%s x %s" % p for p in EXECUTED
                if not isinstance(decl(t, *p), dict) or "refused" in decl(t, *p) or "from" not in decl(t, *p)]
        bad = ["%s x %s" % p for p in REFUSED if not (isinstance(decl(t, *p), dict) and "refused" in decl(t, *p))]
        self.assertEqual((miss, bad), ([], []))
        declared = {(c, l) for c, lv in t.items() for l in lv}
        self.assertEqual(sorted(declared ^ set(EXECUTED + REFUSED)), [], "par declarado fora dos 35 conhecidos")

    def test_todo_comando_da_cli_de_arvore_esta_na_tabela(self):
        # os 7 comandos existem como funções do motor (um comando novo sem declaração reprova aqui)
        for fn in ("start", "close", "park", "drop", "reopen", "move", "plan"):
            self.assertTrue(callable(getattr(tree, fn, None)), fn)


class Guardas(unittest.TestCase):
    def test_todo_par_executado_tem_dono(self):
        self.assertEqual(sorted(set(EXECUTED) ^ set(OWNERS)), [])

    def test_toda_guarda_declarada_tem_marcador_na_funcao_do_par(self):
        t = table()
        used = {g for lv in t.values() for d in lv.values() for g in d.get("guards", [])}
        sem_marcador = sorted(used - set(GUARD_MARKERS))
        orfao = sorted(set(GUARD_MARKERS) - used)
        pares = {(c, l, g) for (c, l) in EXECUTED for g in (decl(t, c, l) or {}).get("guards", [])}
        pair_orfao = sorted(set(PAIR_MARKERS) - pares)
        sumiu = []
        for c, l, g in sorted(pares):
            if g not in GUARD_MARKERS:
                continue
            m = PAIR_MARKERS.get((c, l, g), GUARD_MARKERS[g])
            if not any(m in owner_source(fn, l) for fn in OWNERS[(c, l)]):
                sumiu.append("%s x %s: %s (%r) não está em %s" % (c, l, g, m, "/".join(OWNERS[(c, l)])))
        self.assertEqual((sem_marcador, orfao, pair_orfao, sumiu), ([], [], [], []),
                         "guarda sem marcador / marcador sem uso / marcador fora da função dona do par")

    def test_variante_standalone_so_task_e_guardas_conhecidas(self):
        t = table()
        for cmd, lv in t.items():
            for level, d in lv.items():
                if "variants" in d:
                    self.assertEqual((cmd, level), ("move", "task"))
                    v = d["variants"]["standalone"]
                    self.assertEqual(v["flag"], "--standalone")
                    self.assertTrue(set(v["guards"]) <= set(d["guards"]), v["guards"])
                    self.assertTrue(set(v["from"]) <= set(d["from"]))


class Sonda(unittest.TestCase):
    def test_from_e_to_declarados_batem_com_a_sonda(self):
        t = table()
        P = []
        for cmd, level in EXECUTED:
            d = decl(t, cmd, level)
            for z in ZONES:
                r = probe(cmd, level, z)
                dentro = z in d["from"]
                if dentro and r["rc"] != 0:
                    P.append("%s x %s: from inclui %s, mas recusa: %s" % (cmd, level, z, r["out"]))
                elif dentro and r["after"] != resolve_to(d["to"], z, r):
                    P.append("%s x %s: de %s foi para %s, a declaração (to %r) diz %s"
                             % (cmd, level, z, r["after"], d["to"], resolve_to(d["to"], z, r)))
                elif not dentro and (r["rc"] == 0 or r["wrote"]):
                    P.append("%s x %s: from exclui %s, mas executa/grava (RC %d, %d arquivo(s))"
                             % (cmd, level, z, r["rc"], len(r["wrote"])))
        self.assertEqual(P, [], "\n".join(P))

    def test_par_refused_recusa_sem_gravar(self):
        t = table()
        P = []
        for cmd, level in REFUSED:
            self.assertIn("refused", decl(t, cmd, level) or {}, "%s x %s" % (cmd, level))
            for z in ZONES:
                r = probe(cmd, level, z)
                if r["rc"] != 1 or r["wrote"]:
                    P.append("%s x %s em %s: RC %d, gravou %d arquivo(s)" % (cmd, level, z, r["rc"], len(r["wrote"])))
        self.assertEqual(P, [], "\n".join(P))

    def test_close_task_do_backlog_sem_preparo_recusa_pela_guarda_do_m2(self):
        r = probe("close", "task", "backlog")
        self.assertEqual((r["rc"], r["wrote"]), (1, []), r["out"])
        self.assertIn("close só depois de ACCEPTED", r["out"])

    def test_return_sem_reason_recusa_em_todo_close_nao_arquivado(self):
        t = table()
        P = []
        for level in LEVELS:
            self.assertIn("return_needs_reason", decl(t, "close", level)["guards"], level)
            z = "state"
            src, ids = build(level, z)
            r = clone(src)
            before = snap(r)
            code, out, err = cs(r, "close", ids["x"], "--summary", SUMMARY, "--return")
            if code != 1 or "--return exige --reason" not in out + err or snap(r) != before:
                P.append("close x %s --return sem --reason: RC %d, %s" % (level, code, (out + err).strip()[:120]))
        self.assertEqual(P, [], "\n".join(P))

    def test_move_standalone_da_task_vai_para_state_e_so_task_aceita(self):
        t = table()
        v = decl(t, "move", "task")["variants"]["standalone"]
        for z in ZONES:
            src, ids = build("task", z)
            r = clone(src)
            code, out, err = cs(r, "move", ids["x"], "--standalone")
            if z in v["from"]:
                self.assertEqual(code, 0, "move task --standalone de %s: %s" % (z, out + err))
                nid = [i for i, x in hcore.load_board(r)["tree"].items() if ids["x"] in (x.get("aliases") or [])][0]
                self.assertEqual(zone(r, nid), v["to"])
            else:
                self.assertEqual(code, 1, out + err)
        for level in ("sprint", "feature", "story"):
            self.assertIn("standalone_only_task", decl(t, "move", level)["guards"])
            src, ids = build(level, "backlog")
            r = clone(src)
            before = snap(r)
            code, out, err = cs(r, "move", ids["x"], "--standalone")
            self.assertEqual((code, snap(r) == before, "--standalone só vale para task" in out + err),
                             (1, True, True), "%s: %s" % (level, out + err))


if __name__ == "__main__":
    unittest.main()
