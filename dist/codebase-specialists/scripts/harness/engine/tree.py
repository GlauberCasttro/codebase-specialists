"""tree — estado do harness como ÁRVORE DE PASTAS: épico → sprint → feature → (story) → task.

Layout (relativo a <STATE_DIR>/): backlog/ (esperando) · state/ (executando) · archive/ (fechado, mesma árvore) ·
events.jsonl (cadeia append-only na RAIZ) · INDEX.md (gerado) · state/sessoes/ (carimbos de cs-sessao).
O motor continua o ÚNICO escritor: todo item nasce/move/fecha por evento encadeado (ops tput/tdel/tmeta aplicadas à
projeção <STATE_DIR>/.engine/projection.json, que é o antigo board) e as pastas são MATERIALIZADAS a partir da
projeção depois do commit. Edição à mão, órfão e fechado fora de archive/ são acusados por `cs-estado validar`.
M2 (dispatch/submit/verify/review/accept/escalate) roda sobre a task M2 criada no `start` com o id da árvore.
"""
import copy
import json
import os
import posixpath
import re
import shutil
import time
import unicodedata

import hcore
import j5
import nomes
import engine
from hcore import Refused, StateError

HEADER = "gerado por cs-state (motor único) — não editar à mão: cs-state validate acusa a edição"
ITEM_FILE = {"epic": "epico.json", "sprint": "sprint.json", "feature": "feature.json", "story": "story.json"}
ITEM_FILES = tuple(ITEM_FILE.values()) + tuple(v + "5" for v in ITEM_FILE.values())  # .json5 = formato anterior
TIPOS = ("US", "BUG", "FIX", "CHORE")
STORY_TIPOS = ("US", "BUG", "FIX")
M2_DONE = ("ACCEPTED", "DROPPED")
M2_FLIGHT = ("DISPATCHED", "RETURNED", "VERIFIED", "REVIEWED")
AVULSA, BKL = "AVULSA", "BKL"
ZONES = hcore.TREE_ZONES
SESSOES = "state/sessoes"


# ================================================================ util
def sd_rel(path, root=None):
    """caminho relativo ao alvo (o que `criado ... em <path>` imprime): FÍSICO no layout do alvo quando `root` é dado
    (o dado guarda o caminho lógico — `state/...` —, o disco e as mensagens usam a zona do alvo)."""
    return "%s/%s" % (hcore.STATE_DIR, hcore.zrel(root, path) if root else path)


def _flag_pt(flag):
    """Nome em português da flag canônica (as mensagens citam só o nome novo)."""
    return nomes.flag_pt(flag) or flag


def zone_of(path):
    return path.split("/", 1)[0]


def rest_of(path):
    return path.split("/", 1)[1] if "/" in path else ""


def slugify(text):
    t = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii").lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t[:48].rstrip("-") or "item"


def today():
    return time.strftime("%Y-%m-%d")


def render(item):
    """Texto do arquivo do item: JSON padrão, chaves em inglês na ordem de leitura, `_generated_by` como campo."""
    return hcore.json_text(hcore.with_generated_by(hcore.order_item(hcore.item_to_en(item)), HEADER))


def tree_root(root):
    return os.path.join(root, hcore.STATE_DIR)


def is_item_file(relpath):
    """Arquivo de ITEM dentro de uma zona (relativo a <STATE_DIR>/)."""
    if relpath.startswith(SESSOES + "/") or not (relpath.endswith(".json") or relpath.endswith(".json5")):
        return False
    parts = relpath.split("/")
    return parts[-1] in ITEM_FILES or "tasks" in parts[1:-1]


def disk_items(root):
    """{relpath LÓGICO (rel a <STATE_DIR>, zona primeiro): abspath} dos arquivos de item nas três zonas."""
    out = {}
    for z in ZONES:
        zb = hcore.zpath(root, z)
        for dp, dns, fs in os.walk(zb):
            dns.sort()
            for f in sorted(fs):
                p = os.path.join(dp, f)
                r = z + "/" + os.path.relpath(p, zb).replace(os.sep, "/")
                if is_item_file(r):
                    out[r] = p
    return out


def run_test(root, cfg, test_id, timeout=600, ambiguous_ok=False):
    """Roda o teste pelo runner da stack. Id que nenhum runner resolve NUNCA roda cru como shell (iter29): devolve
    exit_code None + `unresolved` com o motivo. O DoR (padrão) recusa o id ambíguo (Python e .NET) pedindo `cmd:`;
    fora do DoR (`ambiguous_ok=True`, ex.: close do FIX) roda o comando de hoje, como na 0.16.0."""
    cmd, why = engine.resolve_test_why(cfg, test_id, root)
    if not cmd and ambiguous_ok:
        cmd = engine.resolve_test(cfg, test_id, root)
    if not cmd:
        return {"cmd": None, "exit_code": None, "unresolved": why, "tail": "", "timed_out": False}
    res = engine.run_cmd(root, cmd, timeout)
    res["resolved_cmd"] = cmd
    return res


def run_shell(root, cmd, timeout=900):
    return engine.run_cmd(root, cmd, timeout)


# ================================================================ visão de trabalho sobre a projeção
class T(object):
    """Cópia de trabalho da árvore dentro de um build (nunca muta ctx.board: o commit aplica as ops)."""

    def __init__(self, ctx, dry=False):
        self.ctx = ctx
        self.root = ctx.root
        self.items = copy.deepcopy(ctx.board.get("tree") or {})
        self.meta = copy.deepcopy(ctx.board.get("tree_meta") or {})
        self.ops = []
        self.board_ops = []
        self.dry = dry
        self.actor = ctx.actor

    # ---- leitura
    def get(self, ident):
        if not ident:
            return None
        if ident in self.items:
            return self.items[ident]
        for it in self.items.values():
            if ident in (it.get("aliases") or []):
                return it
        rp = path_ident(ident)
        if rp:
            for it in self.items.values():
                if it["path"] == rp:
                    return it
        return None

    def need(self, ident, kinds=None, what=None):
        it = self.get(ident)
        if it is None:
            raise Refused("%s %s inexistente (cs-estado buscar %s)" % (what or "item", ident, ident))
        if kinds and it["kind"] not in kinds:
            raise Refused("%s é %s; esperado %s" % (ident, it["kind"], "|".join(kinds)))
        return it

    def by_kind(self, kind, zone=None):
        return sorted([it for it in self.items.values() if it["kind"] == kind and (zone is None or zone_of(it["path"]) == zone)],
                      key=lambda x: x["path"])

    def folder(self, it):
        return posixpath.dirname(it["path"])

    def descendants(self, it):
        """Itens dentro da pasta do item (mesma zona), sem o próprio; task não tem descendentes."""
        if it["kind"] not in ITEM_FILE:
            return []
        pre = self.folder(it) + "/"
        return sorted([x for x in self.items.values() if x["id"] != it["id"] and x["path"].startswith(pre)],
                      key=lambda x: x["path"])

    def same_rest(self, it, kind=None):
        """Itens (qualquer zona) cuja parte depois da zona começa pela pasta do item (fechados em archive/ inclusive)."""
        pre = rest_of(self.folder(it)) + "/"
        return [x for x in self.items.values() if rest_of(x["path"]).startswith(pre) and x["id"] != it["id"]
                and (kind is None or x["kind"] == kind)]

    def container_of(self, it):
        """Item-pai pelo caminho (pasta acima de tasks/, stories/, features/, sprints/)."""
        d = posixpath.dirname(it["path"])
        if it["kind"] in ITEM_FILE:
            d = posixpath.dirname(d)
        if posixpath.basename(d) in ("tasks", "stories", "features", "sprints"):
            d = posixpath.dirname(d)
        for x in self.items.values():
            if x["kind"] in ITEM_FILE and self.folder(x) == d:
                return x
        return None

    def m2(self, it):
        return self.ctx.find("task", it.get("m2") or "") if it.get("m2") else None

    def m2_status(self, it):
        t = self.m2(it)
        if not t:
            return None, None
        d = engine.latest_deleg(t)
        return t["status"], (d or {}).get("state")

    def in_progress(self, it):
        """task iniciada e ainda não fechada pelo M2 (D-0-12: "em andamento")."""
        if it["kind"] != "task" or zone_of(it["path"]) == "archive":
            return False
        st, _ = self.m2_status(it)
        return st is not None and st not in M2_DONE

    # ---- escrita (ops)
    def put(self, it):
        self.items[it["id"]] = it
        self.ops.append(["tput", it["id"], None, copy.deepcopy(it)])

    def delete(self, ident):
        del self.items[ident]
        self.ops.append(["tdel", ident, None, None])

    def counter(self, key):
        n = int(self.meta.get(key) or 0) + 1
        self.meta[key] = n
        self.ops.append(["tmeta", key, None, n])
        return n

    def note(self, it, action, reason=None, **kw):
        h = {"at": hcore.now_iso(), "action": action, "by": self.actor}
        if reason:
            h["reason"] = reason
        h.update(kw)
        it.setdefault("history", []).append(h)

    def event(self, acao, entity, data=None):
        ev = engine.Event("arvore.%s" % acao, entity, self.board_ops + self.ops, data or {})
        self.ops, self.board_ops = [], []
        return ev

    # ---- caminhos
    def move_subtree(self, it, new_folder):
        old = self.folder(it)
        moved = [it] + self.descendants(it)
        for x in moved:
            x = self.items[x["id"]]
            x["path"] = new_folder + x["path"][len(old):]
            self.put(x)

    def archive_path(self, path, it):
        if it["kind"] == "task" and it.get("parent") == AVULSA:
            ident = it["id"]
            return "archive/tasks/%s/%s/%s" % (ident[:4], ident[5:7], posixpath.basename(path))
        return "archive/" + rest_of(path)


def new_item(kind, ident, title, path, actor, **kw):
    it = {"id": ident, "kind": kind, "title": title, "path": path, "created_at": hcore.now_iso(), "created_by": actor,
          "aliases": [], "history": []}
    it.update({k: v for k, v in kw.items() if v not in (None, [], "")})
    return it


# ================================================================ plano (saída de --dry-run e de `new`)
def make_plan(before, after, events, root=None):
    ids, criar, mover = [], [], []
    seen = set()
    for ev in events:
        for op in ev.ops:
            if op[0] != "tput" or op[1] in seen:
                continue
            seen.add(op[1])
            iid = op[1]
            it = after.get(iid)
            if it is None:
                continue
            if iid in before:
                if before[iid]["path"] != it["path"]:
                    mover.append({"id": iid, "de": sd_rel(before[iid]["path"], root), "para": sd_rel(it["path"], root)})
                continue
            old = [a for a in it.get("aliases") or [] if a in before and a not in after]
            if old:
                mover.append({"id": iid, "de": sd_rel(before[old[-1]]["path"], root), "para": sd_rel(it["path"], root),
                              "id_anterior": old[-1]})
                continue
            ids.append(iid)
            criar.append(sd_rel(it["path"], root))
    return {"ids": ids, "criar": criar, "mover": mover,
            "eventos": ["%s %s" % (ev.type, ev.entity or "") for ev in events]}


def path_ident(text):
    """Caminho de item citado por texto (com ou sem `<STATE_DIR>/`; `.json5` de eventos antigos vale como `.json`),
    relativo a <STATE_DIR>/. Vazio se não parece caminho de estado."""
    t = (text or "").strip().replace("\\", "/")
    if t.startswith(hcore.STATE_DIR + "/"):
        t = t[len(hcore.STATE_DIR) + 1:]
    t = hcore.zlogic(t)  # `trabalho/estado/x` (layout novo) cita o mesmo item que `state/x` (o dado guarda o lógico)
    if "/" not in t or not (t.endswith(".json") or t.endswith(".json5")):
        return ""
    return hcore.json_twin(t)


def need_tree(root):
    if not hcore.tree_mode(root):
        if os.path.isfile(os.path.join(hcore.zpath(root, "state"), "board.json5")):
            raise StateError("estado em board plano (legado): rode cs-estado migrar state-tree")
        raise StateError("estado em árvore ausente: rode cs-estado inicializar")


def run_build(root, actor, build, dry_run=False):
    """Executa build(T) → [Event]. dry_run: nada é escrito (devolve o plano); senão commit encadeado + materialização."""
    need_tree(root)
    holder = {}

    def wrapped(ctx):
        holder["before"] = copy.deepcopy(ctx.board.get("tree") or {})
        tv = T(ctx, dry=dry_run)
        evs = build(tv) or []
        holder["evs"] = evs
        holder["tv"] = tv
        return evs
    if dry_run:
        board = hcore.load_board(root)
        ctx = engine.Ctx(root, board, actor)
        evs = wrapped(ctx)
        trial = copy.deepcopy(board)
        for ev in evs:
            hcore.apply_ops(trial, ev.ops)
        after = trial.get("tree") or {}
        plan = make_plan(holder["before"], after, evs, root)
        # o item que seria gravado (forma do arquivo, sem `_generated_by` nem `status`); nada é escrito
        plan["itens"] = [hcore.order_item(hcore.item_to_en(after[i])) for i in plan["ids"] if i in after]
        return plan, holder.get("tv")
    ctx, written = engine.commit(root, actor, wrapped)
    return make_plan(holder["before"], ctx.board.get("tree") or {}, holder.get("evs") or [], root), holder.get("tv")


# ================================================================ init
def init(root):
    """Cria o estado em árvore. False se já existe (idempotente)."""
    sp = tree_root(root)
    legacy = os.path.join(hcore.zpath(root, "state"), "board.json5")
    if hcore.tree_mode(root):
        return False
    if os.path.isfile(legacy):
        try:
            b = hcore.load_board(root)
        except StateError:
            return None
        if any(b.get(lst) for lst in hcore.BOARD_LISTS.values()):
            return None  # board plano COM histórico: migração explícita (cs-state migrate state-tree), com backup
        migrate(root, "install")  # board plano recém-instalado (vazio): vira árvore sem perder a cadeia (backup feito)
        return True
    p = hcore.tree_paths(root)
    os.makedirs(p["state_dir"], exist_ok=True)
    for z in ZONES:
        os.makedirs(hcore.zpath(root, z), exist_ok=True)
    with hcore.file_lock(p["lock"]):
        board = hcore.new_board()
        board["tree"], board["tree_meta"] = {}, {}
        h, seq = hcore.append_chained(p["events"], {"at": hcore.now_iso(), "actor": "install", "type": "init", "entity": None,
                                                    "ops": [], "data": {"schema_version": hcore.SCHEMA_VERSION,
                                                                        "layout": "tree"}})
        board["event_count"], board["last_event_hash"] = seq + 1, h
        hcore.save_board(root, board)
        write_index(root, board)
    return True


# ================================================================ materialização (só o motor chama, sob o lock)
def materialize(root, before, board, before_status=None):
    after = board.get("tree") or {}
    codes = status_codes(root, board) if after else {}
    base = tree_root(root)
    removed_dirs = set()
    for iid, it in before.items():
        if iid not in after or after[iid]["path"] != it["path"]:
            p = hcore.zpath(root, it["path"])
            for q in (p, p + "5"):  # `.json5` = arquivo do formato anterior ainda não regravado
                if os.path.isfile(q):
                    os.remove(q)
            removed_dirs.add(os.path.dirname(p))
    unchanged = [iid for iid, it in after.items() if iid in before and before[iid] == it
                 and (before_status is None or before_status.get(iid) == codes.get(iid))]
    # alvo não migrado (D-37): se UM item intocado não tem `status`, regrava todos — o motor nunca deixa o alvo
    # pela metade. Indício barato: lê só o primeiro arquivo intocado; a varredura completa só no alvo não migrado.
    complete = bool(unchanged) and _lacks_status(hcore.zpath(root, after[unchanged[0]]["path"]))
    for iid, it in after.items():
        if iid in before and before[iid] == it and (before_status is None or before_status.get(iid) == codes.get(iid)):
            p = hcore.zpath(root, it["path"])
            if not (complete and os.path.isfile(p) and _lacks_status(p, codes.get(iid))):
                continue  # nem o item nem o status derivado (M2 muda o board, não o item) mudaram
        p = hcore.zpath(root, it["path"])
        os.makedirs(os.path.dirname(p), exist_ok=True)
        hcore.write_item_json(p, it, HEADER, codes.get(iid))
    stops = {hcore.zpath(root, z) for z in ZONES}
    for d in sorted(removed_dirs, key=len, reverse=True):
        cur = d
        while cur not in stops and cur.startswith(base + os.sep) and os.path.isdir(cur) and not os.listdir(cur):
            os.rmdir(cur)
            cur = os.path.dirname(cur)
    for z in ZONES:
        os.makedirs(hcore.zpath(root, z), exist_ok=True)
    write_index(root, board)


def _lacks_status(p, want=None):
    """True se o `.json` do item não tem `status` (ou, com `want`, tem outro). `.json5` legado: False (state-format)."""
    if not p.endswith(".json") or not os.path.isfile(p):
        return False
    try:
        got = hcore.read_any(p).get("status")
    except (OSError, ValueError, AttributeError):
        return False
    return got is None or (want is not None and got != want)


def write_index(root, board):
    items = board.get("tree") or {}
    L = ["# INDEX — gerado por cs-state (não editar; visão: cs-state board | tree)", ""]
    for z, title in (("state", "Em execução (state/)"), ("backlog", "Backlog (backlog/)")):
        L.append("## " + title)
        rows = sorted([it for it in items.values() if zone_of(it["path"]) == z], key=lambda x: x["path"])
        L += ["- %s %s — %s — %s" % (it["id"], it["kind"], it.get("title") or it.get("goal") or "", sd_rel(it["path"], root))
              for it in rows] or ["- nenhum"]
        L.append("")
    L.append("## Fechados recentes (archive/)")
    closed = sorted([it for it in items.values() if zone_of(it["path"]) == "archive"],
                    key=lambda x: (x.get("closed") or {}).get("at") or "", reverse=True)[:15]
    L += ["- %s %s — %s — %s" % (it["id"], it["kind"], it.get("title") or it.get("goal") or "", sd_rel(it["path"], root))
          for it in closed] or ["- nenhum"]
    hcore.atomic_write_bytes(hcore.tree_paths(root)["index"], ("\n".join(L) + "\n").encode("utf-8"))


# ================================================================ new
def _parent_folder(tv, pid, kinds):
    p = tv.need(pid, kinds)
    if zone_of(p["path"]) == "archive":
        raise Refused("%s está fechado (archive/): reabra antes (cs-estado reabrir %s --motivo ...)" % (p["id"], p["id"]))
    return p


def new_epico(tv, title, objective, metric=None):
    n = tv.counter("seq.EPC")
    eid = "EPC-%03d" % n
    it = new_item("epic", eid, title, "backlog/epicos/%s-%s/epico.json" % (eid, slugify(title)), tv.actor,
                  objective=objective, metric=metric)
    tv.note(it, "criado")
    tv.put(it)
    return [tv.event("new", eid, {"kind": "epico"})]


def _open_sprints_of(tv, epico_id, skip=None):
    """Sprints do épico ainda não fechadas (backlog ou state): no máximo UMA por épico."""
    return [x for x in tv.by_kind("sprint") if x.get("epic") == epico_id and zone_of(x["path"]) != "archive"
            and x["id"] != skip]


def _one_open_sprint(tv, epico_id, skip=None):
    abertas = _open_sprints_of(tv, epico_id, skip)
    if abertas:
        a = abertas[0]
        raise Refused("o épico %s já tem a sprint aberta %s (UMA sprint aberta por épico): feche (cs-estado fechar %s "
                      "--resumo ...) ou descarte (cs-estado descartar %s --motivo ...) antes" % (epico_id, a["id"], a["id"], a["id"]))


def new_sprint(tv, goal, epic=None):
    if epic:
        _parent_folder(tv, epic, ("epic",))
        epic = tv.get(epic)["id"]
        _one_open_sprint(tv, epic)
    n = tv.counter("seq.SPR")
    sid = "SPR-%03d" % n
    it = new_item("sprint", sid, goal, "backlog/sprints/%s/sprint.json" % sid, tv.actor, goal=goal, epic=epic)
    tv.note(it, "criado")
    tv.put(it)
    return [tv.event("new", sid, {"kind": "sprint"})]


def new_feature(tv, title, accept_cmd, sprint=None):
    if sprint:
        _parent_folder(tv, sprint, ("sprint",))
        sprint = tv.get(sprint)["id"]
    n = tv.counter("seq.FEA")
    fid = "FEA-%03d" % n
    it = new_item("feature", fid, title, "backlog/features/%s-%s/feature.json" % (fid, slugify(title)), tv.actor,
                  acceptance_cmd=accept_cmd, sprint=sprint)
    tv.note(it, "criado")
    tv.put(it)
    return [tv.event("new", fid, {"kind": "feature"})]


def _criterios(items):
    out = []
    for i, it in enumerate(items or []):
        parts = [p.strip() for p in it.split("|")]
        if len(parts) == 2:
            parts = ["AC-%d" % (i + 1)] + parts
        if len(parts) == 1:
            parts = ["AC-%d" % (i + 1), parts[0], ""]
        if len(parts) != 3 or not parts[1]:
            raise Refused("--criterio deve ser 'AC-n|Dado … Quando … Então …|<test-id>'")
        out.append({"id": parts[0], "gherkin": parts[1], "test": parts[2] or None})
    return out


def task_fields(spec):
    """Campos tipados da task (spec: dict do CLI)."""
    tipo = (spec.get("type") or "US").upper()
    if tipo not in TIPOS:
        raise Refused("--tipo deve ser %s" % "|".join(TIPOS))
    f = {"type": tipo, "agent": spec.get("agent"), "allowed_paths": [hcore.norm_rel(p) for p in spec.get("allowed_paths") or []],
         "verify_cmd": (spec.get("verify_cmd") or "").strip() or None}
    if tipo == "CHORE":
        if any(spec.get(k) for k in ("as_a", "i_want", "so_that")):
            raise Refused("CHORE é manutenção técnica sem valor de usuário: sem --como/--quero/--para (use --motivo)")
        f["reason"] = (spec.get("reason") or "").strip() or None
    else:
        for k in ("as_a", "i_want", "so_that"):
            if spec.get(k):
                f[k] = spec[k]
        crit = _criterios(spec.get("criterion"))
        if crit:
            f["acceptance_criteria"] = crit
        ft = spec.get("failing_test")
        if ft:
            f["failing_test"] = ft
        if spec.get("repro_steps"):
            f["repro_steps"] = spec["repro_steps"]
        if spec.get("fixes"):
            f["fixes"] = spec["fixes"]
        if spec.get("proving_test"):
            f["proving_test"] = spec["proving_test"]
        if spec.get("reason"):
            f["reason"] = spec["reason"]
    return {k: v for k, v in f.items() if v not in (None, [], "")}


def _task_slot(tv, parent_kind, parent_id, tipo, title):
    """(id, path, parent) da próxima task no pai (nn nunca reaproveitado)."""
    slug = slugify(title)
    if parent_kind == "avulsa":
        d = today()
        n = tv.counter("nn." + d)
        tid = "%s-%02d" % (d, n)
        return tid, "state/tasks/%s-%s-%s.json" % (tid, tipo, slug), AVULSA
    if parent_kind == "backlog":
        n = tv.counter("nn." + BKL)
        return "%s/%02d" % (BKL, n), "backlog/tasks/%02d-%s-%s.json" % (n, tipo, slug), BKL
    p = _parent_folder(tv, parent_id, (parent_kind,))
    n = tv.counter("nn." + p["id"])
    return "%s/%02d" % (p["id"], n), "%s/tasks/%02d-%s-%s.json" % (tv.folder(p), n, tipo, slug), p["id"]


def _parent_args(spec):
    got = [(k, spec.get(k)) for k in ("feature", "sprint", "story") if spec.get(k)]
    if spec.get("avulsa"):
        got.append(("avulsa", True))
    if spec.get("backlog"):
        got.append(("backlog", True))
    if len(got) != 1:
        raise Refused("task tem exatamente UM pai: --feature F | --sprint S | --historia US-nnn | --avulsa | --backlog "
                      "(veio: %s)" % (", ".join(_flag_pt("--" + {"avulsa": "standalone"}.get(k, k)) for k, _ in got) or "nenhum"))
    return got[0]


def add_task_item(tv, spec, title, parent_kind, parent_id, extra=None):
    fields = task_fields(spec)
    if not fields.get("agent"):
        raise Refused("--agent obrigatório")
    tid, path, parent = _task_slot(tv, parent_kind, parent_id, fields["type"], title)
    it = new_item("task", tid, title, path, tv.actor, parent=parent, **fields)
    if extra:
        it.update(extra)
    tv.note(it, "criado")
    tv.put(it)
    return it


def new_task(tv, spec):
    pk, pv = _parent_args(spec)
    title = spec.get("title") or ""
    if not title.strip():
        raise Refused("--titulo obrigatório")
    it = add_task_item(tv, spec, title, pk, pv if pk not in ("avulsa", "backlog") else None)
    P = task_dor(tv, it, run=False, territorio=False)  # DoR ESTÁTICO na criação; a parte dinâmica fica no start
    if P:
        raise Refused(["task não criada — DoR estático incompleto:"] + P,
                      hint="complete os campos no cs-estado criar tarefa (nada foi criado)")
    return [tv.event("new", it["id"], {"kind": "task", "tipo": it["type"]})]


def territory_paths(tv, agent):
    terr = tv.ctx.territory(agent)
    if not terr:
        raise Refused("agente %s sem território em team.json5 (passe --caminho-permitido)" % agent)
    return terr


def new_story(tv, spec):
    tipo = (spec.get("type") or "US").upper()
    if tipo not in STORY_TIPOS:
        raise Refused("story é US|BUG|FIX (CHORE só como task)")
    agents = []
    for a in spec.get("agents") or []:
        agents += [x.strip() for x in a.split(",") if x.strip()]
    if not agents:
        raise Refused("--agents a[,b] obrigatório")
    for a in agents:
        if not hcore.team_agent(tv.ctx.team, a):
            raise Refused("agente %r não existe em team.json" % a)
    feat = _parent_folder(tv, spec.get("feature"), ("feature",))
    title = spec.get("title") or ""
    if tipo == "US":  # DoR da história (B-83 c): recusa antes de criar qualquer coisa
        P = dor_us(task_fields(dict(spec, type=tipo, agent=agents[0])))
        if P:
            raise Refused(["story não criada — DoR da história incompleto:"] + P,
                          hint="complete os campos no cs-estado criar historia (nada foi criado)")
    if len(agents) == 1:
        s = dict(spec)
        s["agent"] = agents[0]
        s["allowed_paths"] = spec.get("allowed_paths") or territory_paths(tv, agents[0])
        it = add_task_item(tv, s, title, "feature", feat["id"])
        return [tv.event("new", it["id"], {"kind": "story-simples", "tipo": tipo})]
    n = tv.counter("seq." + tipo)
    stid = "%s-%03d" % (tipo, n)
    fields = task_fields(dict(spec, type=tipo, agent=agents[0]))
    st = new_item("story", stid, title, "%s/stories/%s-%s/story.json" % (tv.folder(feat), stid, slugify(title)), tv.actor,
                  type=tipo, agents=agents, as_a=fields.get("as_a"), i_want=fields.get("i_want"), so_that=fields.get("so_that"),
                  acceptance_criteria=fields.get("acceptance_criteria"), verify_cmd=fields.get("verify_cmd"),
                  failing_test=fields.get("failing_test"), repro_steps=fields.get("repro_steps"), fixes=fields.get("fixes"),
                  proving_test=fields.get("proving_test"))
    tv.note(st, "criado")
    tv.put(st)
    for a in agents:
        s = dict(spec, type=tipo, agent=a, allowed_paths=territory_paths(tv, a))
        add_task_item(tv, s, "%s (%s)" % (title, a), "story", stid)
    return [tv.event("new", stid, {"kind": "story", "tipo": tipo, "agents": agents})]


# ================================================================ DoR (check e start usam a MESMA regra)
def dor_us(it):
    """Parte US do DoR (critério de aceite + história); usada pelo task_dor e pelo `new story`."""
    P = []
    if not it.get("acceptance_criteria"):
        P.append("US sem critério de aceite: --criterio 'AC-n|Dado … Quando … Então …|<test-id>'")
    for k, flag in (("as_a", "--como"), ("i_want", "--quero"), ("so_that", "--para")):
        if not it.get(k):
            P.append("US sem %s (história: como/quero/para)" % flag)
    return P


def task_dor(tv, it, run=True, territorio=True):
    P = []
    tipo = it.get("type")
    if tipo == "US":
        P += dor_us(it)
        for c in it.get("acceptance_criteria") or []:  # AC `test:<id>` ambíguo: pede `cmd:`, nunca rebaixa em silêncio
            amb = c.get("test") and engine.ambiguous_test_problem(tv.ctx.cfg, c["test"], tv.root)
            if amb:
                P.append("critério %s: %s" % (c.get("id"), amb))
    elif tipo == "BUG":
        r = it.get("failing_test")
        if not r:
            P.append("BUG sem --reproducao <test-id> (reproducao): o teste de reprodução precisa FALHAR hoje")
        elif run:
            res = run_test(tv.root, tv.ctx.cfg, r)
            if res.get("unresolved"):
                P.append("--reproducao %s: %s" % (r, res["unresolved"]))
            elif engine.not_executed_problem(res["resolved_cmd"], res):
                P.append("o teste de reprodução %s não executou: %s" % (r, engine.not_executed_problem(res["resolved_cmd"], res)))
            elif res["exit_code"] == 0:
                P.append("o teste de reprodução %s já passa hoje: o BUG não reproduz (exige teste vermelho)" % r)
    elif tipo == "FIX":
        fx = it.get("fixes")
        if not fx:
            P.append("FIX sem --corrige <id do BUG> (o que esta correção conserta)")
        elif it.get("mandato") and str(fx) == "%s:regressao" % it["mandato"]:
            pass  # M5: nó FIX de replano de regressão — o motor preenche `fixes` com a regressão do mandato (decisão 17)
        else:
            bug = tv.get(fx)
            if bug is None or bug.get("kind") != "task" or bug.get("type") != "BUG":
                P.append("fixes %s não é um BUG da árvore (cs-estado buscar %s)" % (fx, fx))
        pt = it.get("proving_test")
        if not pt:
            P.append("FIX sem --teste <test-id> (o teste que prova a correção)")
        elif run:
            res = run_test(tv.root, tv.ctx.cfg, pt)
            if res.get("unresolved"):
                P.append("--teste %s: %s" % (pt, res["unresolved"]))
            elif engine.not_executed_problem(res["resolved_cmd"], res):
                P.append("o teste que prova o FIX %s não executou: %s" % (pt, engine.not_executed_problem(res["resolved_cmd"], res)))
    elif tipo == "CHORE":
        if not it.get("reason"):
            P.append("CHORE sem motivo: --motivo '<por que a manutenção técnica é necessária>'")
        if not it.get("verify_cmd"):
            P.append("CHORE sem verify-cmd: --verificacao '<prova executável da manutenção>'")
    if tipo != "CHORE" and not it.get("verify_cmd"):
        P.append("task sem --verificacao (prova executável)")
    if not it.get("allowed_paths"):
        P.append("task sem --caminho-permitido (território da escrita)")
    for p in it.get("allowed_paths") or []:
        if hcore.is_reserved(p):
            P.append("allowed_path %s está em área reservada do harness (.claude/, .swarm/, .git/, ...): o subagente "
                     "não escreve ali — use um caminho do produto (cs-estado emendar %s --campo allowed_paths ...)"
                     % (p, it["id"]))
    terr = tv.ctx.territory(it["agent"]) if territorio and it.get("agent") and tv.ctx.team else []
    for p in it.get("allowed_paths") or []:
        if terr and engine.whole_territory(p, terr):  # R7: escopo = território inteiro não inicia
            P.append(engine.whole_territory_problem(it["id"], p, it["agent"], terr))
    return P


DOR_FIELDS = ("motivo", "reproducao", "repro_steps", "como", "quero", "para", "verify_cmd", "fixes", "teste")
# nome do campo no `--field`/histórico (vocabulário de hoje, estável) → chave do item (en)
DOR_KEY = {"motivo": "reason", "reproducao": "failing_test", "como": "as_a", "quero": "i_want", "para": "so_that",
           "teste": "proving_test"}
TREE_AMENDABLE = ("allowed_paths", "acceptance_criteria") + DOR_FIELDS


def ac_view(criterios):
    """Critérios do item (id, gherkin, test) no formato da M2: [{id, criterion, verified_by}]."""
    return [{"id": c.get("id"), "criterion": c.get("gherkin") or "",
             "verified_by": ("test:%s" % c["test"]) if c.get("test") else "verification_command"}
            for c in criterios or []]


def criterios_of_ac(acs):
    """Inverso de ac_view: `test:X` → teste X; `verification_command`/`reviewer`/outro → sem teste."""
    out = []
    for a in acs or []:
        vb = a.get("verified_by") or ""
        out.append({"id": a["id"], "gherkin": a.get("criterion") or "",
                    "test": vb[len("test:"):] if vb.startswith("test:") and vb[len("test:"):] else None})
    return out


# campo emendado na M2 -> chave do item da árvore (campos espelháveis do amend de task iniciada)
AMEND_MIRROR = {"acceptance_criteria": "acceptance_criteria", "allowed_paths": "allowed_paths",
                "verification_command": "verify_cmd", "title": "title"}


def mirror_amend(board, ev, m2_id, actor, field, new_t, reason):
    """`cs-estado emendar` na task M2 iniciada: o MESMO evento regrava o arquivo da task (op tput, motor = escritor
    único) com o campo espelhável emendado e registra no histórico do item before/after/reason. Campo não
    espelhável ou task sem item: o evento fica como está. Devolve o evento."""
    top = field.split(".")[0]
    it = item_of_m2(board, m2_id)
    if it is None or top not in AMEND_MIRROR:
        return ev
    key = AMEND_MIRROR[top]
    new = copy.deepcopy(it)
    if top == "acceptance_criteria":
        new[key] = criterios_of_ac(new_t.get(top))
        before_v, after_v = ac_view(it.get("acceptance_criteria")), ac_view(new[key])
    else:
        new[key] = copy.deepcopy(new_t.get(top))
        before_v, after_v = copy.deepcopy(it.get(key)), copy.deepcopy(new_t.get(top))
    if new == it:
        return ev
    h = {"at": hcore.now_iso(), "action": "amend", "by": actor, "reason": reason, "field": top,
         "before": before_v, "after": after_v}
    new.setdefault("history", []).append(h)
    ev.ops.append(["tput", it["id"], None, new])
    return ev


def amend(tv, ident, field, after, reason):
    """Emenda de task da árvore AINDA NÃO INICIADA (sem M2 em curso): allowed_paths, critérios e os campos do DoR.
    Iniciada → a emenda vale na task M2 (cs-estado emendar <id> ... sobre a M2)."""
    field = {"failing_test": "reproducao"}.get(field, field)    # nome do campo no histórico (estável); a chave do item é DOR_KEY
    it = tv.need(ident, ("task",))
    if zone_of(it["path"]) == "archive":
        raise Refused("%s está fechada: cs-estado reabrir %s --motivo ..." % (it["id"], it["id"]))
    st, _ = tv.m2_status(it)
    if st is not None and not (st in M2_DONE and it.get("reopened")):
        raise Refused("%s já iniciada (M2 %s): a emenda vale na task M2" % (it["id"], st))
    if field not in TREE_AMENDABLE:
        raise Refused("campo não emendável em task da árvore não iniciada: %s (permitidos: %s)"
                      % (field, ", ".join(TREE_AMENDABLE)))
    if field in DOR_FIELDS:
        if not isinstance(after, str) or not after.strip():
            raise Refused("--depois de %s: texto não vazio" % field)
        if field in ("como", "quero", "para") and it.get("type") == "CHORE":
            raise Refused("CHORE é manutenção técnica sem valor de usuário: sem %s (use motivo)" % field)
        new_v = after.strip()
        key = DOR_KEY.get(field, field)
        before = it.get(key)
        if new_v == before:
            return []
        it = tv.items[it["id"]]
        it[key] = new_v
        tv.note(it, "amend", reason, field=field, before=before, after=new_v)
        tv.put(it)
        return [tv.event("amend", it["id"], {"field": field, "before": before, "after": new_v, "reason": reason})]
    if field == "acceptance_criteria":
        if not isinstance(after, list) or not after or not all(
                isinstance(a, dict) and isinstance(a.get("id"), str) and a["id"].strip()
                and isinstance(a.get("criterion"), str) and a["criterion"].strip() for a in after):
            raise Refused("--depois de acceptance_criteria: lista JSON [{id, criterion, verified_by}] "
                          "(ex.: '[{\"id\":\"AC-1\",\"criterion\":\"Dado ... Quando ... Então ...\","
                          "\"verified_by\":\"test:tests.t\"}]')")
        if len(set(a["id"] for a in after)) != len(after):
            raise Refused("--depois de acceptance_criteria: ids repetidos")
        before = ac_view(it.get("acceptance_criteria"))
        it = tv.items[it["id"]]
        new_crit = criterios_of_ac(after)
        shown = ac_view(new_crit)  # o que FICOU gravado (o próximo `before` é igual)
        if new_crit == (it.get("acceptance_criteria") or []):
            return []  # emenda que não muda nada não vira evento nem história
        it["acceptance_criteria"] = new_crit
        tv.note(it, "amend", reason, field=field, before=before, after=shown)
        tv.put(it)
        return [tv.event("amend", it["id"], {"field": field, "before": before, "after": shown, "reason": reason})]
    vals = after if isinstance(after, list) else [after]
    if not vals or not all(isinstance(v, str) and v.strip() for v in vals):
        raise Refused("--depois de allowed_paths: lista JSON de caminhos (ex.: '[\"src/x.py\"]')")
    new = [hcore.norm_rel(v) for v in vals]
    before = list(it.get("allowed_paths") or [])
    if new == before:
        return []
    it = tv.items[it["id"]]
    it["allowed_paths"] = new
    tv.note(it, "amend", reason, field=field, before=before, after=new)
    tv.put(it)
    return [tv.event("amend", it["id"], {"field": field, "before": before, "after": new, "reason": reason})]


def feature_dor(tv, it, run=True):
    P = []
    if not it.get("acceptance_cmd"):
        P.append("feature sem --aceite <cmd> (teste de aceite)")
    elif run:
        res = run_shell(tv.root, it["acceptance_cmd"])
        if res["exit_code"] == 0:
            P.append("o teste de aceite já passa hoje (%s exit 0): feature sem aceite vermelho não tem o que entregar"
                     % it["acceptance_cmd"])
    return P


# ================================================================ sincronia M2 → arquivo da task (reroute/retry/ready)
SYNC_FIELDS = ("agent", "route")


def _route_view(r):
    return {"model": r.get("model"), "band": r.get("band")} if isinstance(r, dict) else None


def item_of_m2(board, m2_id):
    """Item de task da árvore cuja task M2 é `m2_id` (None fora do modo árvore ou task sem item)."""
    for it in (board.get("tree") or {}).values():
        if it.get("kind") == "task" and it.get("m2") == m2_id:
            return it
    return None


def sync_m2_event(board, ev, m2_id, actor, acao, **fields):
    """O comando M2 (reroute/retry/ready) mudou `agent`/`route` da delegação: o MESMO evento grava o arquivo da task
    (op tput, motor = escritor único) e registra `data.de`/`data.para` (convenção de `arvore.move`), em objetos.
    Sem item de árvore (board plano) não faz nada; sem mudança, só o de/para (o arquivo já está coerente).
    Devolve o evento."""
    it = item_of_m2(board, m2_id)
    if it is None:
        return ev
    new = copy.deepcopy(it)
    de, para = {}, {}
    for k in SYNC_FIELDS:
        if k not in fields:
            continue
        val = _route_view(fields[k]) if k == "route" else fields[k]
        de[k] = _route_view(it.get(k)) if k == "route" else it.get(k)
        para[k] = val
        if val is None:
            new.pop(k, None)
        else:
            new[k] = val
    if new != it:  # sem mudança (ex.: retomada no mesmo tier) o arquivo fica; o evento registra de/para assim mesmo
        h = {"at": hcore.now_iso(), "action": acao, "by": actor}
        h.update({"from": de, "to": para})
        new.setdefault("history", []).append(h)
        ev.ops.append(["tput", it["id"], None, new])
    ev.data = dict(ev.data or {})
    ev.data.update({"arvore": it["id"], "m2": m2_id, "de": de, "para": para})
    return ev


# ================================================================ start
def _m2_task(tv, it, wave):
    ctx = tv.ctx
    ap = list(it.get("allowed_paths") or [])
    acs = []
    for c in it.get("acceptance_criteria") or []:
        t = c.get("test")
        vb = "test:%s" % t if t and engine.resolve_test(ctx.cfg, t) else "verification_command"
        acs.append({"id": c["id"], "criterion": c["gherkin"], "verified_by": vb})
    if not acs:
        acs = [{"id": "AC-1", "criterion": "%s %s — verification_command com exit 0" % (it["type"], it["title"]),
                "verified_by": "verification_command"}]
    n = int(it.get("reopened") or 0)
    mid = it["id"] if not n else "%s-r%d" % (it["id"], n)
    while ctx.find("task", mid):
        n += 1
        mid = "%s-r%d" % (it["id"], n)
    story_txt = ", ".join("%s %s" % (lab, it[k]) for k, lab in (("as_a", "como"), ("i_want", "quero"), ("so_that", "para"))
                          if it.get(k))
    goal = it["title"] + (" — " + story_txt if story_txt else "") + (" — motivo: " + it["reason"] if it.get("reason") else "")
    now = hcore.now_iso()
    t = {"id": mid, "tree": True, "tree_id": it["id"], "story": it.get("parent") or AVULSA, "sprint": None, "session": None,
         "agent": it["agent"], "title": it["title"], "goal": goal, "class": "pequena", "wave": wave, "depends_on": [],
         "flags": {"hot_path": False, "security_gate": False}, "readonly": False, "allowed_paths": ap,
         "protected_paths": [], "work_type": it["type"],
         "briefing": {"references": [], "scope": {"out": []},
                      "invariants": engine.required_invariants(ctx, ap) if ap else []},
         "acceptance_criteria": acs, "verification_command": it.get("verify_cmd") or "",
         "status": "DRAFT", "attempts": 0, "amendments": [], "submission": None,
         "reviews": [], "gate_report": {"build": None, "verdict": None, "by": None, "at": None},
         "created_at": now, "updated_at": now}
    d = {"id": "%s.d1" % mid, "agent": it["agent"], "state": "PLANNED", "retries": 0, "created_at": now}
    return t, d


def _wave(tv, it):
    ctx = tv.ctx
    w = 0
    for x in tv.items.values():
        if x["id"] == it["id"] or x["kind"] != "task" or not tv.in_progress(x) or not x.get("wave"):
            continue
        clash = hcore.scopes_overlap(x.get("allowed_paths") or [], it.get("allowed_paths") or [])
        if not clash and x.get("agent") != it.get("agent"):
            clash = bool(engine.collision_reason(ctx, x.get("agent"), it.get("agent")))
        if clash:
            w = max(w, int(x["wave"]))
    return w + 1


def planned_step(tv, it):
    """Task/story no backlog cuja story foi planejada em sprint por referência, com a feature ainda no backlog: o passo
    real é mover a feature para a sprint e iniciá-la (a task vem junto). '' quando não se aplica."""
    st = it if it["kind"] == "story" else tv.container_of(it)
    if not st or st["kind"] != "story" or not st.get("sprint") or zone_of(st["path"]) != "backlog":
        return ""
    fea = tv.container_of(st)
    if not fea or fea["kind"] != "feature" or zone_of(fea["path"]) != "backlog":
        return ""
    spr, fsp = st["sprint"], fea.get("sprint")
    if fsp and fsp != spr:  # a feature já está noutra sprint: não redireciona, aponta o conflito e as duas saídas
        return ("conflito: a feature %s está na %s e a story %s foi planejada na %s: replaneje a story (`cs-estado planejar %s --sprint %s`) "
                "ou mova a feature (`cs-estado mover %s --to %s`)" % (fea["id"], fsp, st["id"], spr, st["id"], fsp,
                                                                      fea["id"], spr))
    sp = tv.items.get(spr)
    passos = []
    if sp and zone_of(sp["path"]) == "backlog":
        passos.append("`cs-estado iniciar %s`" % spr)
    if fsp != spr:
        passos.append("`cs-estado mover %s --to %s`" % (fea["id"], spr))
    passos.append("`cs-estado iniciar %s`" % fea["id"])
    return "falta " + " e ".join(passos)


def start_task(tv, it):
    z = zone_of(it["path"])
    if z == "archive":
        raise Refused("%s está fechada: cs-estado reabrir %s --motivo ..." % (it["id"], it["id"]))
    if z == "backlog":
        hint = planned_step(tv, it)
        if hint:
            raise Refused("%s está no backlog: a story dela já está planejada; %s" % (it["id"], hint))
        raise Refused("%s está no backlog: planeje antes (cs-estado planejar %s --sprint SPR-nnn | cs-estado mover %s --avulsa)"
                      % (it["id"], it["id"], it["id"]))
    st, _ = tv.m2_status(it)
    if st is not None and not (st in M2_DONE and it.get("reopened")):
        raise Refused("%s já iniciada (M2 %s): siga o pipeline (cs-estado quadro)" % (it["id"], st))
    if not it.get("mandato") and tv.ctx.board.get("mandatos"):
        import auto  # M5: task fora do mandato cujo allowed_path colide com o DAG ativo não inicia
        clash = auto.dag_collision(tv, it)
        if clash:
            raise Refused("%s: %s" % (it["id"], clash))
    P = task_dor(tv, it, run=True)
    if P:
        raise Refused(["DoR de %s (%s) não atendido:" % (it["id"], it.get("type"))] + P,
                      hint="corrija criando a task de novo com os campos (cs-estado criar tarefa ... --dry-run mostra antes)")
    import router
    wave = _wave(tv, it)
    t, d = _m2_task(tv, it, wave)
    ops = [["create", "task", None, t], ["create", "deleg", t["id"], d]]
    ctx2 = engine.Ctx(tv.root, copy.deepcopy(tv.ctx.board), tv.actor)
    hcore.apply_ops(ctx2.board, ops)
    rec = {}

    def extra(to, probs):
        rec.update(router.recommend(ctx2, t, d, act="dev", log=not tv.dry))
        return [["set", engine.ref("deleg", d["id"]), "route", rec]]
    ev = engine.transition(ctx2, "deleg", d["id"], "ready", {}, extra)
    tv.board_ops += ops + ev.ops
    it = tv.items[it["id"]]
    it["m2"], it["wave"], it["started_at"] = t["id"], wave, hcore.now_iso()
    it["route"] = {"model": rec.get("model"), "band": rec.get("band")}
    tv.note(it, "start", wave=wave)
    tv.put(it)
    return [tv.event("start", it["id"], {"kind": "task", "m2": t["id"], "wave": wave, "delegacao": d["id"]})]


def start(tv, ident):
    it = tv.need(ident)
    k = it["kind"]
    if k == "task":
        return start_task(tv, it)
    if k == "story":
        raise Refused("story composta não inicia sozinha: inicie cada task (cs-estado iniciar %s/01 ...)" % it["id"])
    if zone_of(it["path"]) != "backlog":
        raise Refused("%s não está no backlog (%s): nada a iniciar" % (it["id"], zone_of(it["path"])))
    if k == "epic":
        if not it.get("objective"):
            raise Refused("DoR do épico: --objetivo ausente")
        tv.move_subtree(it, "state/epicos/" + posixpath.basename(tv.folder(it)))
    elif k == "sprint":
        if not it.get("goal"):
            raise Refused("DoR da sprint: --meta ausente")
        dest = "state/sprints/" + it["id"]
        if it.get("epic"):
            ep = tv.need(it["epic"], ("epic",))
            if zone_of(ep["path"]) != "state":
                raise Refused("sprint %s pertence ao épico %s, que não está em execução: cs-estado iniciar %s" % (
                    it["id"], ep["id"], ep["id"]))
            dest = "%s/sprints/%s" % (tv.folder(ep), it["id"])
            _one_open_sprint(tv, ep["id"], skip=it["id"])
        tv.move_subtree(it, dest)
    elif k == "feature":
        act = [f for f in tv.by_kind("feature", "state") if f["id"] != it["id"]]
        if act:
            a = act[0]
            raise Refused("feature %s já está ativa em state/ (UMA feature por vez): feche (cs-estado fechar %s --resumo ...) "
                          "ou estacione (cs-estado pausar %s --motivo ...) antes de iniciar %s" % (a["id"], a["id"], a["id"], it["id"]))
        if not it.get("sprint"):
            raise Refused("feature %s sem sprint: toda feature executa dentro de uma sprint "
                          "(cs-estado mover %s --to SPR-nnn)" % (it["id"], it["id"]))
        sp = tv.need(it["sprint"], ("sprint",))
        if zone_of(sp["path"]) != "state":
            raise Refused("sprint %s da feature %s não está em execução: cs-estado iniciar %s" % (sp["id"], it["id"], sp["id"]))
        P = feature_dor(tv, it, run=True)
        if P:
            raise Refused(["DoR da feature %s não atendido:" % it["id"]] + P)
        tv.move_subtree(it, "%s/features/%s" % (tv.folder(sp), posixpath.basename(tv.folder(it))))
    it = tv.items[it["id"]]
    tv.note(it, "start")
    tv.put(it)
    return [tv.event("start", it["id"], {"kind": k})]


# ================================================================ check (SÓ LEITURA)
def check(root, ident):
    need_tree(root)
    board = hcore.load_board(root)
    ctx = engine.Ctx(root, board)
    tv = T(ctx, dry=True)
    it = tv.need(ident)
    started = it["kind"] == "task" and tv.m2(it) is not None and not it.get("reopened")
    if it["kind"] == "task" and (started or zone_of(it["path"]) != "state"):
        P = task_dor(tv, it, run=not started)
    elif it["kind"] == "feature" and zone_of(it["path"]) != "backlog":
        P = feature_dor(tv, it, run=False)
    elif it["kind"] in ("story",) or zone_of(it["path"]) == "archive":
        P = []
    else:
        try:
            start(tv, ident)
            P = []
        except Refused as e:
            P = [p for p in e.problems if not p.endswith("não atendido:")]
    return it, P


# ================================================================ close / park / drop / reopen
def _closed(tv, summary, delivered=None, returned=None, metrics=None, origin=None):
    c = {"at": hcore.now_iso(), "by": tv.actor, "summary": summary, "delivered": delivered or [],
         "returned": returned or [], "metrics": metrics or {}}
    if origin:
        c["origin"] = origin
    return c


def _to_archive(tv, it, closed):
    """Move o item (e a subárvore ainda fora de archive/) para archive/ no mesmo caminho."""
    it = tv.items[it["id"]]
    origin = zone_of(it["path"])
    closed["origin"] = origin
    if it["kind"] == "task":
        it["path"] = tv.archive_path(it["path"], it)
        it["closed"] = closed
        tv.put(it)
        return
    old = tv.folder(it)
    new = "archive/" + rest_of(old)
    for x in [it] + tv.descendants(it):
        x = tv.items[x["id"]]
        x["path"] = new + x["path"][len(old):]
        if x["id"] == it["id"]:
            x["closed"] = closed
        elif not x.get("closed"):
            x["closed"] = _closed(tv, "fechado junto com %s" % it["id"], origin=origin)
        tv.put(x)


def _open_tasks_under(tv, it):
    return [x for x in tv.descendants(it) if x["kind"] == "task" and not x.get("closed")]


def _to_backlog_task(tv, x, reason):
    """task aberta (não iniciada) volta ao backlog/tasks com novo id BKL/nn (id antigo continua resolvendo)."""
    old_id = x["id"]
    nx = copy.deepcopy(tv.items[old_id])
    n = tv.counter("nn." + BKL)
    nid = "%s/%02d" % (BKL, n)
    base = re.sub(r"^(\d{4}-\d{2}-\d{2}-)?\d{2}-", "", posixpath.basename(nx["path"]))
    nx.update({"id": nid, "path": "backlog/tasks/%02d-%s" % (n, base), "parent": BKL})
    nx["aliases"] = list(nx.get("aliases") or []) + [old_id]
    for k in ("wave", "started_at", "route"):
        nx.pop(k, None)
    tv.note(nx, "devolvido", reason)
    tv.delete(old_id)
    tv.put(nx)
    return nid


def close(tv, ident, summary, devolver=False, reason=None):
    it = tv.need(ident)
    k = it["kind"]
    z = zone_of(it["path"])
    if z == "archive":
        raise Refused("%s já está fechado (archive/)" % it["id"])
    if devolver and not (reason or "").strip():
        raise Refused("--devolver exige --motivo (o motivo vai para o item devolvido)")
    if k == "task":
        st, ds = tv.m2_status(it)
        if st != "ACCEPTED" and st != "DROPPED":
            raise Refused("%s: M2 %s/%s — close só depois de ACCEPTED (dispatch → submit → verify → review → accept); "
                          "nenhum atalho para o aceite" % (it["id"], st or "não iniciada", ds or "-"))
        if it.get("type") == "FIX":
            tests = []
            bug = tv.get(it.get("fixes") or "")
            if bug and bug.get("failing_test"):
                tests.append(bug["failing_test"])
            if it.get("proving_test") and it["proving_test"] not in tests:
                tests.append(it["proving_test"])
            red = [(x, run_test(tv.root, tv.ctx.cfg, x, ambiguous_ok=True)["exit_code"]) for x in tests]
            red = [(x, c) for x, c in red if c != 0]
            if red:
                raise Refused(["FIX %s não fecha: o teste do BUG segue vermelho: %s" % (
                    it["id"], ", ".join("%s (exit %s)" % rc for rc in red))])
        if it.get("type") == "CHORE":
            r = run_shell(tv.root, it.get("verify_cmd") or "false")
            if r["exit_code"] != 0:
                raise Refused("CHORE %s não fecha: verify-cmd vermelho agora: %s (exit %s)" % (
                    it["id"], it.get("verify_cmd"), r["exit_code"]))
        t = tv.m2(it)
        b = (t.get("gate_report") or {}).get("build") or {}
        met = {"attempts": t.get("attempts"), "wave": it.get("wave"), "verify_exit": b.get("exit_code"),
               "reviews": len(t.get("reviews") or []), "m2": t["id"], "m2_status": st}
        entregue = list((t.get("submission") or {}).get("files_changed") or [])
        _to_archive(tv, it, _closed(tv, summary, delivered=entregue, metrics=met))
        return [tv.event("close", it["id"], {"kind": "task"})]
    if k == "story":
        pend = [x["id"] for x in _open_tasks_under(tv, it)]
        if pend:
            raise Refused(["story %s tem tasks pendentes:" % it["id"]] + pend,
                          hint="feche cada task (cs-estado fechar <task> --resumo ...) antes da story")
        _to_archive(tv, it, _closed(tv, summary, metrics={"tasks": len(tv.same_rest(it, "task"))}))
        return [tv.event("close", it["id"], {"kind": "story"})]
    if k == "feature":
        busy = [x["id"] for x in _open_tasks_under(tv, it) if tv.in_progress(x)]
        pend = [x["id"] for x in _open_tasks_under(tv, it)] + [x["id"] for x in tv.descendants(it)
                                                                 if x["kind"] == "story" and not x.get("closed")]
        if pend and (not devolver or busy):
            raise Refused(["feature %s tem itens abertos:" % it["id"]] + (busy or pend),
                          hint="feche-os ou use --devolver --motivo (só para o que não está em andamento)")
        devolvido = []
        if devolver:
            for x in _open_tasks_under(tv, it):
                devolvido.append({"id": x["id"], "novo_id": _to_backlog_task(tv, x, reason), "reason": reason})
            for x in tv.descendants(it):
                if x["kind"] == "story" and not x.get("closed"):
                    x = tv.items[x["id"]]
                    x["closed"] = _closed(tv, "devolvida: " + reason)
                    tv.put(x)
        elif z == "state":
            r = run_shell(tv.root, it.get("acceptance_cmd") or "false")
            if r["exit_code"] != 0:
                raise Refused("feature %s não fecha: teste de aceite vermelho: %s (exit %s)" % (
                    it["id"], it.get("acceptance_cmd"), r["exit_code"]))
        n = len(tv.same_rest(it, "task"))
        _to_archive(tv, it, _closed(tv, summary, returned=devolvido, metrics={"tasks": n}))
        return [tv.event("close", it["id"], {"kind": "feature", "devolvido": devolvido})]
    if k == "sprint":
        feats = [x for x in tv.descendants(it) if x["kind"] == "feature" and not x.get("closed")]
        bfeats = [x for x in tv.by_kind("feature", "backlog") if x.get("sprint") == it["id"]]
        tasks = [x for x in tv.descendants(it) if x["kind"] == "task" and not x.get("closed")
                 and tv.container_of(x) and tv.container_of(x)["id"] == it["id"]
                 and tv.m2_status(x)[0] != "DROPPED"]  # task DROPPED no M2 não conta como aberta
        stories = _planned_stories(tv, it)
        busy = [x["id"] for x in tv.descendants(it) if x["kind"] == "task" and tv.in_progress(x)]
        pend = [x["id"] for x in feats + bfeats + tasks + stories]
        if pend and (not devolver or busy):
            raise Refused(["sprint %s tem itens abertos:" % it["id"]] + (busy or pend),
                          hint="feche-os, ou cs-estado fechar %s --resumo ... --devolver --motivo ... (devolve ao backlog o "
                               "que não está em andamento)" % it["id"])
        devolvido = []
        for f in feats:
            f = tv.items[f["id"]]
            for x in [y for y in tv.descendants(f) if y["kind"] == "task" and not y.get("closed")]:
                devolvido.append({"id": x["id"], "novo_id": _to_backlog_task(tv, x, reason), "reason": reason})
            f = tv.items[f["id"]]
            tv.move_subtree(f, "backlog/features/" + posixpath.basename(tv.folder(f)))
            f = tv.items[f["id"]]
            f["sprint"] = None
            tv.note(f, "devolvido", reason)
            tv.put(f)
            devolvido.append({"id": f["id"], "reason": reason})
        for f in bfeats:
            f = tv.items[f["id"]]
            f["sprint"] = None
            tv.note(f, "devolvido", reason)
            tv.put(f)
            devolvido.append({"id": f["id"], "reason": reason})
        for x in tasks:
            devolvido.append({"id": x["id"], "novo_id": _to_backlog_task(tv, x, reason), "reason": reason})
        for x in stories:
            x = tv.items[x["id"]]
            x["sprint"] = None
            tv.note(x, "devolvido", reason)
            tv.put(x)
            devolvido.append({"id": x["id"], "reason": reason})
        n = len(tv.same_rest(it, "task"))
        _to_archive(tv, it, _closed(tv, summary, returned=devolvido, metrics={"tasks": n}))
        return [tv.event("close", it["id"], {"kind": "sprint", "devolvido": devolvido})]
    if k == "epic":
        sps = [x["id"] for x in tv.descendants(it) if x["kind"] == "sprint" and not x.get("closed")]
        sps += [x["id"] for x in tv.by_kind("sprint", "backlog") if x.get("epic") == it["id"]]
        if sps:
            raise Refused(["épico %s tem sprints abertas:" % it["id"]] + sps,
                          hint="feche as sprints (cs-estado fechar SPR-nnn --resumo ...) antes do épico")
        _to_archive(tv, it, _closed(tv, summary, metrics={"sprints": len(tv.same_rest(it, "sprint"))}))
        return [tv.event("close", it["id"], {"kind": "epico"})]
    raise Refused("close não se aplica a %s" % k)


def ready_to_close(tv, it):
    """Item de state/ que o `close` aceita sem devolver nada (mesmas guardas) e que já teve trabalho: story com task
    feita e nenhuma aberta; feature/sprint/épico com filho e nenhum aberto. Vazio (nada feito) não é pronto."""
    k = it["kind"]
    if zone_of(it["path"]) != "state" or k not in ("story", "feature", "sprint", "epic"):
        return False
    if k == "story":
        return not _open_tasks_under(tv, it) and any(
            zone_of(x["path"]) == "archive" or tv.m2_status(x)[0] is not None for x in tv.same_rest(it, "task"))
    if not tv.same_rest(it) and not (k == "sprint" and [x for x in tv.by_kind("story") if x.get("sprint") == it["id"]]):
        return False
    if k == "feature":
        return not _open_tasks_under(tv, it) and not [x for x in tv.descendants(it)
                                                      if x["kind"] == "story" and not x.get("closed")]
    if k == "sprint":
        opened = [x for x in tv.descendants(it) if x["kind"] == "feature" and not x.get("closed")]
        opened += [x for x in tv.by_kind("feature", "backlog") if x.get("sprint") == it["id"]]
        opened += [x for x in tv.descendants(it) if x["kind"] == "task" and not x.get("closed")
                   and tv.container_of(x) and tv.container_of(x)["id"] == it["id"] and tv.m2_status(x)[0] != "DROPPED"]
        return not opened and not _planned_stories(tv, it)
    return not [x for x in tv.descendants(it) if x["kind"] == "sprint" and not x.get("closed")] and not [
        x for x in tv.by_kind("sprint", "backlog") if x.get("epic") == it["id"]]


def _planned_stories(tv, sp):
    """Stories (fora da pasta da sprint) planejadas nela por `cs-estado planejar <story> --sprint` e ainda abertas."""
    return [x for x in tv.by_kind("story") if x.get("sprint") == sp["id"] and zone_of(x["path"]) != "archive"
            and not x.get("closed")]


def _busy_under(tv, it):
    out = []
    for x in tv.descendants(it):
        if x["kind"] == "task" and tv.in_progress(x):
            st = tv.container_of(x)
            out.append(x["id"] + (" (story %s)" % st["id"] if st and st["kind"] == "story" else ""))
    return out


def park(tv, ident, reason):
    it = tv.need(ident, ("feature",))
    if zone_of(it["path"]) != "state":
        raise Refused("%s não está ativa em state/: nada a estacionar" % it["id"])
    busy = _busy_under(tv, it)
    if busy:
        raise Refused(["feature %s tem tasks em andamento (feche, escale ou drope antes):" % it["id"]] + busy)
    tv.move_subtree(it, "backlog/features/" + posixpath.basename(tv.folder(it)))
    it = tv.items[it["id"]]
    tv.note(it, "park", reason)
    it["park"] = {"at": hcore.now_iso(), "reason": reason}
    tv.put(it)
    return [tv.event("park", it["id"], {"reason": reason})]


def feature_drop(tv, ident, reason):
    """D-0-12: descarta a feature; recusa (cita a task/story) se houver task/story em andamento."""
    it = tv.need(ident, ("feature",))
    if zone_of(it["path"]) == "archive":
        raise Refused("%s já está fechada" % it["id"])
    busy = _busy_under(tv, it)
    if busy:
        raise Refused(["D-0-12: feature %s tem story/task em andamento — não descarta:" % it["id"]] + busy,
                      hint="feche, escale ou drope (cs-estado descartar) cada task antes de descartar a feature")
    devolvido = [x["id"] for x in _open_tasks_under(tv, it)]
    _to_archive(tv, it, _closed(tv, "descartada: " + reason, returned=devolvido, metrics={"descartada": True}))
    it = tv.items[it["id"]]
    it["dropped"] = {"at": hcore.now_iso(), "by": tv.actor, "reason": reason}
    tv.note(it, "drop", reason)
    tv.put(it)
    return [tv.event("drop", it["id"], {"reason": reason})]


def drop(tv, ident, reason):
    """Descarta task ou sprint NUNCA iniciada (archive/ como DROPPED, motivo no histórico). Task iniciada segue o
    fluxo da M2 (cs-estado descartar sobre a delegação); feature segue `cs-estado feature descartar`."""
    if not (reason or "").strip():
        raise Refused("drop exige --motivo (o motivo do descarte vai para o histórico do item)")
    it = tv.need(ident, ("task", "sprint"))
    if zone_of(it["path"]) == "archive":
        raise Refused("%s já está fechado (archive/)" % it["id"])
    if it["kind"] == "task":
        if tv.m2(it) is not None:
            raise Refused("%s já foi iniciada (M2): o descarte segue o fluxo da M2 (escale, rejeite ou drope a delegação)"
                          % it["id"])
        _to_archive(tv, it, _closed(tv, "descartada: " + reason, metrics={"descartada": True}))
    else:
        if zone_of(it["path"]) != "backlog":
            raise Refused("%s já foi iniciada: feche com cs-estado fechar %s --resumo ..." % (it["id"], it["id"]))
        pend = [x["id"] for x in tv.descendants(it) if x["kind"] in ("task", "story", "feature") and not x.get("closed")]
        pend += [x["id"] for x in tv.by_kind("feature", "backlog") if x.get("sprint") == it["id"]]
        pend += [x["id"] for x in _planned_stories(tv, it)]
        if pend:
            raise Refused(["sprint %s tem itens abertos — descarte ou devolva antes:" % it["id"]] + pend)
        _to_archive(tv, it, _closed(tv, "descartada: " + reason, metrics={"descartada": True}))
    it = tv.items[it["id"]]
    it["closed"]["status"] = "DROPPED"
    it["dropped"] = {"at": hcore.now_iso(), "by": tv.actor, "reason": reason}
    tv.note(it, "drop", reason)
    tv.put(it)
    return [tv.event("drop", it["id"], {"reason": reason, "kind": it["kind"]})]


def reopen(tv, ident, reason):
    it = tv.need(ident)
    if zone_of(it["path"]) != "archive":
        raise Refused("%s não está fechado (archive/): nada a reabrir" % it["id"])
    origem = (it.get("closed") or {}).get("origin") or "state"
    if it["kind"] == "task" and it.get("parent") == AVULSA:
        dest = "state/tasks/" + posixpath.basename(it["path"])
    else:
        dest = origem + "/" + rest_of(it["path"])
    probe = dict(it, path=dest)
    if it["kind"] != "epic" and it.get("parent") not in (AVULSA, BKL):
        par = tv.container_of(probe)
        if par is None or zone_of(par["path"]) == "archive":
            raise Refused("o pai de %s está fechado: reabra o pai antes" % it["id"])
    it = tv.items[it["id"]]
    it.setdefault("reopenings", []).append({"at": hcore.now_iso(), "by": tv.actor, "reason": reason,
                                              "closed": it.pop("closed", None)})
    it["reopened"] = int(it.get("reopened") or 0) + 1
    it["path"] = dest
    tv.note(it, "reopen", reason)
    tv.put(it)
    return [tv.event("reopen", it["id"], {"reason": reason})]


# ================================================================ move / plan / promote
def _not_started(tv, it):
    if it["kind"] == "task" and tv.m2(it) is not None and tv.in_progress(it):
        raise Refused("%s já iniciada (M2 em andamento): não muda de pai — termine, escale ou drope antes" % it["id"])


def _rehome_task(tv, it, parent_kind, parent_id, acao, reason=None):
    old = it["id"]
    nid, npath, parent = _task_slot(tv, parent_kind, parent_id, it["type"], it["title"])
    nx = copy.deepcopy(tv.items[old])
    nx.update({"id": nid, "path": npath, "parent": parent})
    nx["aliases"] = list(nx.get("aliases") or []) + [old]
    for k in ("wave", "started_at", "route", "m2"):
        nx.pop(k, None)
    tv.note(nx, acao, reason, **{"from": old})
    tv.delete(old)
    tv.put(nx)
    return nx


def move(tv, ident, to=None, avulsa=False):
    it = tv.need(ident)
    k = it["kind"]
    if zone_of(it["path"]) == "archive":
        raise Refused("%s está fechado: reabra antes" % it["id"])
    if k == "epic":
        raise Refused("épico é a raiz da árvore: não vai dentro de sprint, feature ou story")
    if avulsa:
        if k != "task":
            raise Refused("--avulsa só vale para task")
        _not_started(tv, it)
        nx = _rehome_task(tv, it, "avulsa", None, "move")
        return [tv.event("move", ident, {"para": nx["id"], "de": it["id"]})]
    if not to:
        raise Refused("informe --to <pai> ou --avulsa")
    tgt = tv.need(to)
    if zone_of(tgt["path"]) == "archive":
        raise Refused("%s está fechado" % tgt["id"])
    if k == "sprint":
        if tgt["kind"] != "epic":
            raise Refused("sprint só vai dentro de épico (não dentro de %s %s)" % (tgt["kind"], tgt["id"]))
        _one_open_sprint(tv, tgt["id"], skip=it["id"])
        if zone_of(it["path"]) == "state":
            if zone_of(tgt["path"]) != "state":
                raise Refused("épico %s não está em execução: cs-estado iniciar %s" % (tgt["id"], tgt["id"]))
            tv.move_subtree(it, "%s/sprints/%s" % (tv.folder(tgt), it["id"]))
        it = tv.items[it["id"]]
        it["epic"] = tgt["id"]
    elif k == "feature":
        if tgt["kind"] != "sprint":
            raise Refused("feature só vai dentro de sprint (não dentro de %s %s)" % (tgt["kind"], tgt["id"]))
        if zone_of(it["path"]) == "state":
            busy = _busy_under(tv, it)
            if busy:
                raise Refused(["feature %s tem tasks em andamento:" % it["id"]] + busy)
            if zone_of(tgt["path"]) != "state":
                raise Refused("sprint %s não está em execução" % tgt["id"])
            tv.move_subtree(it, "%s/features/%s" % (tv.folder(tgt), posixpath.basename(tv.folder(it))))
        it = tv.items[it["id"]]
        it["sprint"] = tgt["id"]
    elif k == "story":
        if tgt["kind"] != "feature":
            raise Refused("story só vai dentro de feature")
        busy = _busy_under(tv, it)
        if busy:
            raise Refused(["story %s tem tasks em andamento:" % it["id"]] + busy)
        tv.move_subtree(it, "%s/stories/%s" % (tv.folder(tgt), posixpath.basename(tv.folder(it))))
        it = tv.items[it["id"]]
    elif k == "task":
        if tgt["kind"] not in ("feature", "sprint", "story"):
            raise Refused("task vai dentro de feature, sprint ou story (não de %s)" % tgt["kind"])
        _not_started(tv, it)
        nx = _rehome_task(tv, it, tgt["kind"], tgt["id"], "move")
        return [tv.event("move", ident, {"para": nx["id"], "de": it["id"]})]
    tv.note(it, "move", to=tgt["id"])
    tv.put(it)
    return [tv.event("move", it["id"], {"para": tgt["id"]})]


def plan(tv, ident, sprint):
    it = tv.need(ident, ("task", "story"))
    if it["kind"] == "story":
        return _plan_story(tv, it, sprint)
    _not_started(tv, it)
    sp = _parent_folder(tv, sprint, ("sprint",))
    nx = _rehome_task(tv, it, "sprint", sp["id"], "plan")
    return [tv.event("plan", ident, {"para": nx["id"], "sprint": sp["id"]})]


def _plan_story(tv, st, sprint):
    """Story composta continua dentro da feature; o vínculo é por REFERÊNCIA (story.sprint + sprint.stories)."""
    if zone_of(st["path"]) == "archive":
        raise Refused("%s está fechada: nada a planejar" % st["id"])
    sp = _parent_folder(tv, sprint, ("sprint",))
    st = tv.items[st["id"]]
    if st.get("sprint") == sp["id"]:
        return []
    if st.get("sprint"):
        antiga = tv.get(st["sprint"])
        if antiga is not None and antiga["id"] != sp["id"]:
            antiga = tv.items[antiga["id"]]
            antiga["stories"] = [x for x in antiga.get("stories") or [] if x != st["id"]]
            tv.put(antiga)
    st["sprint"] = sp["id"]
    tv.note(st, "plan", sprint=sp["id"])
    tv.put(st)
    sp = tv.items[sp["id"]]
    sp["stories"] = [x for x in sp.get("stories") or [] if x != st["id"]] + [st["id"]]
    tv.put(sp)
    return [tv.event("plan", st["id"], {"sprint": sp["id"], "kind": "story"})]


def promote(tv, ident):
    it = tv.need(ident, ("task",))
    if it.get("type") not in STORY_TIPOS:
        raise Refused("promover vale para US|BUG|FIX (CHORE não vira story)")
    _not_started(tv, it)
    if zone_of(it["path"]) == "archive":
        raise Refused("%s está fechada" % it["id"])
    par = tv.container_of(it)
    if par is None or par["kind"] not in ("feature", "sprint"):
        raise Refused("promover exige task dentro de feature ou sprint (avulsa/backlog: cs-estado mover primeiro)")
    tipo = it["type"]
    n = tv.counter("seq." + tipo)
    stid = "%s-%03d" % (tipo, n)
    st = new_item("story", stid, it["title"], "%s/stories/%s-%s/story.json" % (tv.folder(par), stid, slugify(it["title"])),
                  tv.actor, type=tipo, agents=[it.get("agent")], as_a=it.get("as_a"), i_want=it.get("i_want"),
                  so_that=it.get("so_that"), acceptance_criteria=it.get("acceptance_criteria"), verify_cmd=it.get("verify_cmd"),
                  failing_test=it.get("failing_test"), repro_steps=it.get("repro_steps"), fixes=it.get("fixes"),
                  proving_test=it.get("proving_test"), promovida_de=it["id"])
    tv.note(st, "promote", **{"from": it["id"]})
    tv.put(st)
    nx = _rehome_task(tv, it, "story", stid, "promote")
    return [tv.event("promote", ident, {"story": stid, "para": nx["id"], "de": it["id"]})]


# ================================================================ leitura: find, tree, board
def load_view(root):
    need_tree(root)
    board = hcore.load_board(root)
    return T(engine.Ctx(root, board), dry=True)


STATUS_VOCAB = ("TODO", "BACKLOG", "ACTIVE", "DONE", "DROPPED")  # D-37: código canônico gravado no arquivo do item
_STATUS_PT = {"TODO": "a fazer", "BACKLOG": "backlog", "ACTIVE": "ativo"}


def status_code(tv, it):
    """Status CANÔNICO (en) do item — a ÚNICA fonte; `status_of` (exibição pt) deriva dele. Task com M2: `<M2>/<despacho>`."""
    z = zone_of(it["path"])
    if z == "archive":
        if (it.get("closed") or {}).get("status") == "DROPPED" or it.get("dropped"):
            return "DROPPED"
        return "DONE"
    if z == "backlog":
        return "BACKLOG"
    if it["kind"] == "story":  # rollup (CA-01): TODO até alguma task dela ser iniciada (M2) ou fechada (archive/)
        for x in tv.same_rest(it, "task"):
            if zone_of(x["path"]) == "archive" or tv.m2_status(x)[0] is not None:
                return "ACTIVE"
        return "TODO"
    if it["kind"] != "task":
        return "ACTIVE"
    st, ds = tv.m2_status(it)
    if st is None:
        return "TODO"
    return "%s/%s" % (st, ds)


def status_of(tv, it):
    """Exibição em português (board/next/show); o dado gravado é `status_code`."""
    code = status_code(tv, it)
    if code in _STATUS_PT:
        return _STATUS_PT[code]
    if code in ("DONE", "DROPPED"):
        fem = it["kind"] == "task"
        if code == "DROPPED":
            return "descartada" if fem else "descartado"
        return "fechada" if fem else "fechado"
    return code


def status_codes(root, board):
    """{id: status canônico} de toda a árvore de `board` (o que o arquivo de cada item deve ter)."""
    tv = T(engine.Ctx(root, board), dry=True)
    return {iid: status_code(tv, it) for iid, it in tv.items.items()}


def status_ok(code):
    return code in STATUS_VOCAB or (isinstance(code, str) and "/" in code)


def node(tv, it):
    n = {"id": it["id"], "kind": it["kind"], "title": it.get("title"), "path": sd_rel(it["path"], tv.root),
         "zona": zone_of(it["path"]), "status": status_of(tv, it)}
    for k, out in (("type", "tipo"), ("agent", "agent"), ("wave", "wave"), ("sprint", "sprint"), ("epic", "epico"),
                   ("legacy_id", "legacy_id")):     # saída `cs-state tree --json`: nomes de hoje
        if it.get(k) is not None:
            n[out] = it[k]
    if it.get("aliases"):
        n["aliases"] = it["aliases"]
    return n


def find(tv, text):
    t = (text or "").lower()
    rp = path_ident(text)
    out = []
    for it in sorted(tv.items.values(), key=lambda x: x["path"]):
        if rp and it["path"] == rp:
            out.append(it)
            continue
        keys = [it["id"]] + list(it.get("aliases") or []) + [it.get("legacy_id") or "", it.get("title") or "",
                                                             it.get("m2") or ""]
        if any(t == k.lower() for k in keys if k) or any(t in k.lower() for k in keys if k):
            out.append(it)
    return out


def show_md(tv, ident):
    """`cs-estado mostrar <id|alias>`: Markdown do item (SÓ LEITURA). Id inexistente → Refused citando o id."""
    it = tv.need(ident)
    z = zone_of(it["path"])
    L = ["# %s — %s" % (it["id"], it.get("title") or ""), ""]
    L.append("- tipo: %s%s" % (it["kind"], (" (%s)" % it["type"]) if it.get("type") else ""))
    L.append("- estado: %s (zona %s)" % (status_of(tv, it), z))
    if z == "archive":
        L.append("- arquivo: archive/ (fechado; cs-estado reabrir %s --motivo ... para reabrir)" % it["id"])
    if it.get("aliases"):
        L.append("- ids anteriores: %s" % ", ".join(it["aliases"]))
    if it.get("agent"):
        L.append("- agente: %s" % it["agent"])
    if it.get("parent"):
        L.append("- pai: %s" % it["parent"])
    L.append("- arquivo da task: %s" % sd_rel(it["path"], tv.root))
    if it.get("allowed_paths"):
        L.append("- escopo (allowed_paths): %s" % ", ".join(it["allowed_paths"]))
    if it.get("verify_cmd"):
        L.append("- verificação: `%s`" % it["verify_cmd"])
    if it.get("acceptance_cmd"):
        L.append("- aceite: `%s`" % it["acceptance_cmd"])
    steps, ftest = it.get("repro_steps"), it.get("failing_test")
    if not steps and ftest and re.search(r"\s", str(ftest)):
        steps, ftest = ftest, None      # BUG antigo: os passos foram gravados em failing_test
    if steps:
        L.append("- passos de reprodução: %s" % ("; ".join(steps) if isinstance(steps, list) else steps))
    if ftest:
        L.append("- teste que falha (failing_test): %s" % ftest)
    for k, lab in (("as_a", "como"), ("i_want", "quero"), ("so_that", "para")):
        if it.get(k):
            L.append("- %s: %s" % (lab, it[k]))
    if it.get("acceptance_criteria"):
        L += ["", "## Critérios", ""]
        for c in it["acceptance_criteria"]:
            L.append("- %s: %s%s" % (c.get("id"), c.get("gherkin"), (" [teste: %s]" % c["test"]) if c.get("test") else ""))
    hist = it.get("history") or []
    if hist:
        L += ["", "## Histórico", ""]
        for h in hist:
            extra = " — %s" % h["reason"] if h.get("reason") else ""
            L.append("- %s %s por %s%s" % (h.get("at"), h.get("action"), h.get("by"), extra))
    return "\n".join(L)


def tree_json(tv):
    zones = {}
    for z in ZONES:
        rows = sorted([it for it in tv.items.values() if zone_of(it["path"]) == z],
                      key=lambda x: (x["path"].count("/"), x["path"]))
        folders, top = {}, []
        for it in rows:
            nd = node(tv, it)
            nd["children"] = []
            d = posixpath.dirname(it["path"])
            par = None
            while d and "/" in d:
                d = posixpath.dirname(d)
                if d in folders:
                    par = folders[d]
                    break
            (par["children"] if par else top).append(nd)
            if it["kind"] in ITEM_FILE:
                folders[tv.folder(it)] = nd
        zones[z] = top
    return {"raiz": hcore.STATE_DIR, "zonas": zones}


def tree_text(tv):
    L = []

    def walk(nodes, depth):
        for nd in nodes:
            L.append("%s%s [%s] %s — %s" % ("  " * depth, nd["id"], nd["status"], nd.get("title") or "", nd["path"]))
            walk(nd["children"], depth + 1)
    tj = tree_json(tv)
    for z in ZONES:
        L.append("%s/" % z)
        if not tj["zonas"][z]:
            L.append("  (vazio)")
        walk(tj["zonas"][z], 1)
    return "\n".join(L)


def front(tv):
    """(sprint, feature) da frente atual: a feature ativa em state/ (ou a sprint ativa)."""
    fs = tv.by_kind("feature", "state")
    if fs:
        f = fs[0]
        return tv.get(f.get("sprint") or "") or tv.container_of(f), f
    sps = tv.by_kind("sprint", "state")
    return (sps[0] if sps else None), None


def board_json(tv):
    sp, f = front(tv)
    act = [node(tv, it) for it in sorted(tv.items.values(), key=lambda x: x["path"]) if zone_of(it["path"]) == "state"]
    bl = [node(tv, it) for it in sorted(tv.items.values(), key=lambda x: x["path"]) if zone_of(it["path"]) == "backlog"]
    cl = sorted([it for it in tv.items.values() if zone_of(it["path"]) == "archive"],
                key=lambda x: (x.get("closed") or {}).get("at") or "", reverse=True)[:20]
    fr = None
    if f or sp:
        fr = {"id": (f or sp)["id"], "cadeia": chain(tv, f or sp)}
    return {"frente": fr, "state": act, "backlog": bl, "fechados": [node(tv, it) for it in cl]}


def chain(tv, it):
    parts = []
    cur = it
    while cur is not None:
        parts.insert(0, cur["id"])
        if cur["kind"] == "feature":
            cur = tv.get(cur.get("sprint") or "") or tv.container_of(cur)
        elif cur["kind"] == "sprint":
            cur = tv.get(cur.get("epic") or "") if cur.get("epic") else None
        else:
            cur = tv.container_of(cur)
    return " › ".join(parts)


def board_text(tv):
    bj = board_json(tv)
    L = []
    if bj["frente"]:
        L.append("frente: %s" % bj["frente"]["cadeia"])
    for key, title in (("state", "em execução (state/)"), ("backlog", "backlog/"), ("fechados", "fechados recentes (archive/)")):
        L.append("%s:" % title)
        rows = bj[key]
        L += ["  %s [%s] %s%s%s" % (n["id"], n["status"], n.get("title") or "",
                                    (" — %s" % n["agent"]) if n.get("agent") else "",
                                    (" → %s" % n["sprint"]) if n["kind"] == "story" and n.get("sprint") else "")
              for n in rows] or ["  nenhum"]
    return "\n".join(L)


# ================================================================ validate (árvore × eventos × disco)
def validate(root):
    """Problemas de integridade da árvore (lista vazia = íntegra). O validador do board roda à parte."""
    E = []
    p = hcore.tree_paths(root)
    events, cerr, _ = hcore.read_chain(p["events"])
    if cerr:
        return ["events.jsonl: " + x for x in cerr]
    try:
        board = hcore.load_board(root)
    except StateError as e:
        return [str(e)]
    replay = hcore.new_board()
    import validate as V
    legacy, _ = V.legacy_acks(events)
    for ev in events[1:] if events and events[0].get("type") == "init" else events:
        try:
            hcore.apply_ops(replay, ev.get("ops") or [], check_legal=True, legacy=legacy.get(ev.get("seq")))
        except (StateError, KeyError, ValueError, TypeError, AttributeError) as e:
            return ["replay seq %s (%s): %s" % (ev.get("seq"), ev.get("type"), e)]
    items = replay.get("tree") or {}
    if hcore.canonical(items) != hcore.canonical(board.get("tree") or {}):
        E.append("projeção × events.jsonl divergem na árvore (escrita fora do cs-estado)")
    if hcore.canonical(replay.get("tree_meta") or {}) != hcore.canonical(board.get("tree_meta") or {}):
        E.append("projeção × events.jsonl divergem nos contadores da árvore")
    disk = disk_items(root)
    try:
        codes = status_codes(root, board)
    except Exception as e:  # noqa: BLE001 — o status derivado não derruba o validate, mas não some em silêncio
        codes = {}
        E.append("status não verificável: %s: %s" % (type(e).__name__, e))
    # D-37: alvo migrado (ao menos um .json com `status`) exige o campo em todo .json; nenhum ⇒ upgrade pendente
    migrated = False
    for _it in items.values():
        _ap = hcore.zpath(root, _it["path"])
        if _ap.endswith(".json") and os.path.isfile(_ap):
            try:
                if "status" in dict(hcore.read_any(_ap)):
                    migrated = True
                    break
            except (OSError, ValueError, AttributeError, TypeError):
                pass
    known = {}
    for iid, it in sorted(items.items()):
        known[it["path"]] = iid
        ap = hcore.zpath(root, it["path"])
        if not os.path.isfile(ap) and os.path.isfile(ap + "5"):
            ap = ap + "5"  # formato anterior (.json5, chaves pt) ainda não regravado: lido como o novo
        if not os.path.isfile(ap):
            E.append("item %s sem arquivo: %s (removido à mão?)" % (iid, sd_rel(it["path"], root)))
            continue
        got_status = None
        try:
            raw = dict(hcore.read_any(ap))
            got_status = raw.pop("status", None)  # derivado (D-37): conferido à parte, não é projeção
            if ap.endswith(".json"):  # .json é só inglês: chave pt (ou en renomeada para pt) é edição à mão
                raw.pop(hcore.GENERATED_BY, None)
                if raw.get("kind") in hcore.KIND_EN:   # arquivo antigo (`kind: "epico"`) é lido como o canônico
                    raw["kind"] = hcore.KIND_EN[raw["kind"]]
                data = hcore.canonical(raw)
                want = hcore.canonical(hcore.item_to_en(it))
            else:  # .json5 legado: lido com a tradução
                data = hcore.canonical(hcore.item_in(raw))
                want = hcore.canonical(it)
        except (OSError, ValueError, AttributeError, TypeError):
            data, want = None, hcore.canonical(it)
        if data != want:
            E.append("edição à mão em %s (%s): o arquivo difere do que o motor gravou — desfaça e use cs-estado" % (
                sd_rel(it["path"], root), iid))
        if got_status is None and migrated and ap.endswith(".json") and iid in codes:
            E.append("status ausente em %s (%s) — %s esperado (alvo já migrado; edição à mão?)" % (
                sd_rel(it["path"], root), iid, codes.get(iid)))
        if got_status is not None and iid in codes:
            if not status_ok(got_status):
                E.append("status fora do vocabulário em %s (%s): %r — %s esperado" % (
                    sd_rel(it["path"], root), iid, got_status, codes.get(iid)))
            elif got_status != codes.get(iid):
                E.append("status divergente em %s (%s): %r no arquivo — %s esperado (derivado; edição à mão?)" % (
                    sd_rel(it["path"], root), iid, got_status, codes.get(iid)))
        z = zone_of(it["path"])
        if z != "archive" and it.get("closed"):
            E.append("item fechado fora de archive/: %s (%s)" % (iid, sd_rel(it["path"], root)))
        if z == "archive" and not it.get("closed"):
            E.append("item aberto dentro de archive/: %s (%s)" % (iid, sd_rel(it["path"], root)))
        if it["kind"] == "feature" and z == "state" and not re.search(r"(^|/)sprints/SPR-\d{3}/features/[^/]+/feature\.json5?$",
                                                                      it["path"]):
            E.append("feature %s em state/ fora de uma sprint: %s" % (iid, sd_rel(it["path"], root)))
    for rp, ap in sorted(disk.items()):
        if rp in known:
            continue
        if rp.endswith(".json5") and rp[:-1] in known and not os.path.isfile(hcore.zpath(root, rp[:-1])):
            continue  # formato anterior ainda não regravado (o item existe e só tem este arquivo)
        msg = "arquivo órfão (sem evento na cadeia): %s" % sd_rel(rp, root)
        if rp.endswith(".json5") and rp[:-1] in known:
            msg = "arquivo órfão (.json5 do formato anterior ao lado do .json do mesmo item): %s" % sd_rel(rp, root)
        try:
            d = hcore.read_any(ap)
        except (OSError, ValueError):
            d = None
        if isinstance(d, dict) and d.get("closed") and zone_of(rp) != "archive":
            msg += " — item fechado dentro de %s/" % zone_of(rp)
        E.append(msg)
    act = [it["id"] for it in items.values() if it["kind"] == "feature" and zone_of(it["path"]) == "state"]
    if len(act) > 1:
        E.append("mais de uma feature ativa em state/: %s" % ", ".join(sorted(act)))
    for leg in ("state/board.json5", "board.json5"):
        if os.path.isfile(hcore.zpath(root, leg)):
            E.append("%s existe no modo árvore (board plano legado): rode cs-estado migrar state-tree" % sd_rel(leg, root))
    return E


# ================================================================ migrate state-tree (board plano → árvore)
def _legacy_paths(root):
    sd = hcore.zpath(root, "state")
    return {"board": os.path.join(sd, "board.json5"), "events": os.path.join(sd, "events.jsonl"), "dir": sd}


def migrate_plan(root, board, actor):
    """Itens da árvore equivalentes ao board plano (ids novos; legacy_id = id antigo)."""
    items, meta = {}, {}
    now = hcore.now_iso()

    def cnt(key):
        meta[key] = int(meta.get(key) or 0) + 1
        return meta[key]

    def mk(kind, iid, title, path, **kw):
        it = new_item(kind, iid, title, path, actor, **kw)
        it["history"] = [{"at": now, "action": "migrado", "by": actor}]
        items[iid] = it
        return it

    def closed(summary, origem="state"):
        return {"at": now, "by": actor, "summary": summary, "delivered": [], "returned": [], "metrics": {},
                "origin": origem}

    ep_map = {}
    for e in board.get("epics") or []:
        eid = "EPC-%03d" % cnt("seq.EPC")
        z = {"PROPOSED": "backlog", "ACTIVE": "state"}.get(e.get("state"), "archive")
        it = mk("epic", eid, e.get("title") or e["id"], "%s/epicos/%s-%s/epico.json" % (z, eid, slugify(e.get("title") or e["id"])),
                objective=e.get("objective"), metric=e.get("metric"), legacy_id=e["id"])
        if z == "archive":
            it["closed"] = closed("migrado em %s" % e.get("state"))
        ep_map[e["id"]] = it
    for s in board.get("sprints") or []:
        sid = "SPR-%03d" % cnt("seq.SPR")
        z = {"PLANNED": "backlog", "ACTIVE": "state", "REVIEW": "state"}.get(s.get("state"), "archive")
        it = mk("sprint", sid, s.get("goal") or s["id"], "%s/sprints/%s/sprint.json" % (z, sid), goal=s.get("goal") or s["id"],
                legacy_id=s["id"])
        if z == "archive":
            it["closed"] = closed("migrado em %s" % s.get("state"))
    feat_map = {}
    active_done = False
    for f in board.get("features") or []:
        fid = "FEA-%03d" % cnt("seq.FEA")
        title = f.get("title") or f["id"]
        folder = "%s-%s" % (fid, slugify(title))
        acc = " && ".join(f.get("acceptance") or []) or None
        st = f.get("state")
        ep = ep_map.get(f.get("epic"))
        kw = {"acceptance_cmd": acc, "legacy_id": f["id"]}
        if st == "IN_PROGRESS" and not active_done:
            active_done = True
            sid = "SPR-%03d" % cnt("seq.SPR")
            sbase = "%s/sprints/%s" % (posixpath.dirname(ep["path"]), sid) if ep and zone_of(ep["path"]) == "state" \
                else "state/sprints/%s" % sid
            if ep and zone_of(ep["path"]) == "state":
                kw_s = {"epic": ep["id"]}
            else:
                kw_s = {}
            mk("sprint", sid, "migração: %s" % title, sbase + "/sprint.json", goal="migração da feature %s (%s)" % (f["id"], title),
               **kw_s)
            it = mk("feature", fid, title, "%s/features/%s/feature.json" % (sbase, folder), sprint=sid, **kw)
        elif st in ("DONE", "DROPPED"):
            it = mk("feature", fid, title, "archive/features/%s/feature.json" % folder, **kw)
            it["closed"] = closed("migrado em %s" % st)
        else:
            it = mk("feature", fid, title, "backlog/features/%s/feature.json" % folder, **kw)
            if st == "IN_PROGRESS":
                it["park"] = {"at": now, "reason": "migração: uma feature ativa por vez"}
        feat_map[f["id"]] = it
    tasks_by_story = {}
    for t in board.get("tasks") or []:
        tasks_by_story.setdefault(t.get("story"), []).append(t["id"])
    for s in board.get("stories") or []:
        f = feat_map.get(s.get("feature"))
        tipo = (s.get("type") or "us").upper()
        if tipo not in STORY_TIPOS:
            tipo = "US"
        title = s.get("title") or s["id"]
        crit = [{"id": c.get("id") or "AC-%d" % (i + 1), "gherkin": c.get("gherkin") or c.get("criterion") or "",
                 "test": c.get("test")} for i, c in enumerate(s.get("criteria") or []) if isinstance(c, dict)]
        kw = {"type": tipo, "agent": None, "as_a": s.get("as_a"), "i_want": s.get("i_want"), "so_that": s.get("so_that"),
              "acceptance_criteria": crit, "failing_test": s.get("failing_test"), "repro_steps": s.get("repro"),
              "fixes": s.get("fixes"), "proving_test": s.get("proving_test"),
              "legacy_id": s["id"], "legacy_tasks": tasks_by_story.get(s["id"])}
        done = s.get("state") == "DONE"
        if f is not None:
            n = cnt("nn." + f["id"])
            tid = "%s/%02d" % (f["id"], n)
            path = "%s/tasks/%02d-%s-%s.json" % (posixpath.dirname(f["path"]), n, tipo, slugify(title))
            parent = f["id"]
        else:
            n = cnt("nn." + BKL)
            tid = "%s/%02d" % (BKL, n)
            path = "backlog/tasks/%02d-%s-%s.json" % (n, tipo, slugify(title))
            parent = BKL
        it = mk("task", tid, title, path, parent=parent, **kw)
        if done or zone_of(path) == "archive":
            it["path"] = "archive/" + rest_of(path)
            it["closed"] = closed("migrado em %s" % s.get("state"), origem=zone_of(path))
    return items, meta


def migrate(root, actor="lead"):
    """board plano legado → árvore. Idempotente; backup do board/events antigos em <STATE_DIR>/backups/."""
    lp = _legacy_paths(root)
    tp = hcore.tree_paths(root)
    has_legacy = os.path.isfile(lp["board"])
    if hcore.tree_mode(root):
        if has_legacy:
            raise StateError("estado incoerente: %s e %s coexistem (migração interrompida?): restaure do backup" % (
                sd_rel("events.jsonl", root), sd_rel("state/board.json5", root)))
        return "nada a migrar: estado já em árvore (idempotente)"
    if not has_legacy:
        raise StateError("sem estado para migrar (%s ausente): rode cs-estado inicializar" % sd_rel("state/board.json5", root))
    import validate as V
    ok, errs, _ = V.run(root, strict=False)
    if not ok:
        raise Refused(["board legado não valida — conserte antes de migrar:"] + errs[:10])
    board = hcore.load_board(root)
    with open(lp["events"], "rb") as f:
        legacy_bytes = f.read()
    items, meta = migrate_plan(root, board, actor)
    ops = [["tput", iid, None, it] for iid, it in sorted(items.items(), key=lambda kv: kv[1]["path"])]
    ops += [["tmeta", k, None, v] for k, v in sorted(meta.items())]
    stamp = time.strftime("%Y%m%dT%H%M%S")
    bdir = os.path.join(hcore.zpath(root, "backups"), "state-tree-%s" % stamp)
    os.makedirs(tp["state_dir"], exist_ok=True)
    with hcore.file_lock(tp["lock"]):
        os.makedirs(bdir, exist_ok=True)
        shutil.copy2(lp["board"], os.path.join(bdir, "board.json5"))
        shutil.copy2(lp["events"], os.path.join(bdir, "events.jsonl"))
        tmp = tp["events"] + ".tmp"
        with open(tmp, "wb") as f:
            f.write(legacy_bytes)
        rec = {"at": hcore.now_iso(), "actor": actor, "type": "arvore.migrate", "entity": None, "ops": ops,
               "data": {"de": "board plano", "backup": os.path.relpath(bdir, root).replace(os.sep, "/"),
                        "legado": {it["legacy_id"]: iid for iid, it in items.items() if it.get("legacy_id")}}}
        h, seq = hcore.append_chained(tmp, rec)
        nb = copy.deepcopy(board)
        nb.setdefault("tree", {})
        nb.setdefault("tree_meta", {})
        hcore.apply_ops(nb, ops)
        nb["event_count"], nb["last_event_hash"] = seq + 1, h
        hcore.write_tree_board(tp["board"], nb)
        for z in ZONES:
            os.makedirs(hcore.zpath(root, z), exist_ok=True)
        materialize(root, {}, nb)
        os.replace(tmp, tp["events"])
        os.remove(lp["board"])
        os.remove(lp["events"])
        for name in ("harness-ledger.jsonl", "autonomy.json", "autonomy.json5", "model-router.jsonl", "selftest.json",
                     "selftest.json5", "autonomy-report.json", "autonomy-report.json5"):
            src = os.path.join(lp["dir"], name)
            if os.path.isfile(src):
                shutil.move(src, os.path.join(tp["state_dir"], name))
        ev = os.path.join(lp["dir"], "evidence")
        if os.path.isdir(ev):
            shutil.move(ev, tp["evidence"])
    return "migrado: %d item(ns) na árvore (backup em %s)" % (len(items), os.path.relpath(bdir, root))


# ================================================================ migrate state-format (.json5 de estado → .json em inglês)
RUNTIME_STATE = ("projection", "autonomy", "selftest", "autonomy-report")  # estado do motor em <STATE_DIR>/.engine/


def format_plan(root, board):
    """[(antigo, novo)] relativos a <STATE_DIR>/: todo `.json5` de ESTADO (itens da árvore, carimbos de sessão, projeção e
    visões do motor). Fora: config/team (JSON5 por decisão), memória do cs-memoria, visões do mandato (M5) e logs."""
    base = tree_root(root)
    out = []
    for iid, it in sorted((board.get("tree") or {}).items(), key=lambda kv: kv[1]["path"]):
        if os.path.isfile(hcore.zpath(root, it["path"] + "5")):
            out.append((it["path"] + "5", it["path"]))
    sess = hcore.zpath(root, SESSOES)
    if os.path.isdir(sess):
        for f in sorted(os.listdir(sess)):
            if f.endswith(".json5"):
                out.append((SESSOES + "/" + f, SESSOES + "/" + f[:-1]))
    rt = hcore.TREE_RUNTIME
    for name in RUNTIME_STATE:
        if os.path.isfile(hcore.zpath(root, rt + "/" + name + ".json5")):
            out.append(("%s/%s.json5" % (rt, name), "%s/%s.json" % (rt, name)))
    return out


def migrate_format(root, actor="lead", dry_run=False):
    """Formato do estado: `.json5` (chaves pt) → `.json` (chaves en, ordem de leitura) por UM evento encadeado novo
    (`arvore.format`: tput de cada item + data.paths {antigo: novo}). Os eventos antigos não são tocados.
    Idempotente: sem `.json5` de estado → "nada a migrar" (nenhum evento). dry_run: lista e não escreve nada."""
    need_tree(root)
    import validate as V
    ok, errs, _ = V.run(root, strict=False)
    if not ok:
        raise Refused(["estado não valida — conserte antes de migrar o formato:"] + errs[:10])
    board = hcore.load_board(root)
    plan = format_plan(root, board)
    if not plan:
        return ["nada a migrar: estado já em JSON (idempotente)"]
    head = "%d arquivo(s) de estado .json5 → .json" % len(plan)
    if dry_run:
        return ["state-format (dry-run): %s em 1 evento encadeado (arvore.format); nada foi escrito" % head] + [
            "  %s → %s" % (a, b) for a, b in plan]
    paths = dict(plan)
    base = tree_root(root)

    def build(ctx):
        items = ctx.board.get("tree") or {}
        codes = status_codes(root, ctx.board)
        ops = [["tput", iid, None, copy.deepcopy(it)] for iid, it in sorted(items.items(), key=lambda kv: kv[1]["path"])]
        # arquivos: dentro do lock do commit (o evento é a prova do mapa; a projeção o commit regrava como .json)
        for old, new in plan:
            if old.startswith(hcore.TREE_RUNTIME + "/"):
                continue
            ap = hcore.zpath(root, old)
            if old.startswith(SESSOES + "/"):
                rec = hcore.session_in(hcore.read_any(ap))
                hcore.write_json(hcore.zpath(root, new), hcore.session_to_en(rec),
                                 "carimbo de sessão (cs-session save) — 8 blocks; não editar")
            else:
                it = items.get(next((i for i, x in items.items() if x["path"] == new), None))
                hcore.write_item_json(hcore.zpath(root, new), it, HEADER, codes.get(it["id"]),
                                      hcore.disk_kind(ap))
        for old, new in plan:
            if old.startswith(hcore.TREE_RUNTIME + "/") and not old.endswith("projection.json5"):
                d = hcore.read_state(hcore.zpath(root, old))
                hcore.write_json(hcore.zpath(root, new), d, "estado do motor — escrito SÓ por cs-state/cs-auto")
        return [engine.Event("arvore.format", None, ops, {"de": "json5", "para": "json", "paths": paths})]
    engine.commit(root, actor, build, post=False)
    return ["migrado: %s em 1 evento encadeado (arvore.format)" % head]


def migrate_item_status(root, dry_run=False):
    """Regrava em cada arquivo `.json` de item o `status` canônico derivado (D-37) — SEM evento (o `status` não é
    projeção; events.jsonl e board ficam intactos). Idempotente; `.json5` legado é pulado (rode state-format antes).
    dry_run: lista e não escreve."""
    need_tree(root)
    with hcore.file_lock(hcore.state_paths(root)["lock"]):
        board = hcore.load_board(root)
        codes = status_codes(root, board)
        base = tree_root(root)
        todo, skipped = [], []
        for iid, it in sorted((board.get("tree") or {}).items(), key=lambda kv: kv[1]["path"]):
            p = hcore.zpath(root, it["path"])
            if not os.path.isfile(p):
                skipped.append(iid)
                continue
            keep = None                     # item-status normaliza o kind: `epico` no disco vira `epic`
            want = hcore.item_file_text(it, HEADER, codes[iid], keep)
            with open(p, encoding="utf-8") as f:
                if f.read() != want:
                    todo.append((iid, p, it, keep))
        if not dry_run:
            for iid, p, it, keep in todo:
                hcore.write_item_json(p, it, HEADER, codes[iid], keep)
    out = ["item-status%s: %d item(ns) a regravar, %d ja em dia" % (
        " (dry-run)" if dry_run else "", len(todo), len(codes) - len(todo) - len(skipped))]
    out += ["  %s → %s" % (iid, codes[iid]) for iid, _, _, _ in todo]
    if skipped:
        out.append("  pulados (sem .json; rode migrate state-format antes): %s" % ", ".join(skipped))
    return out


def planned_lines(tv):
    """`cs-estado proximo`: stories planejadas em sprint (vínculo por referência) que ainda não têm passo próprio."""
    out = []
    for sp in tv.by_kind("sprint"):
        if zone_of(sp["path"]) == "archive":
            continue
        for st in _planned_stories(tv, sp):
            hint = planned_step(tv, st)
            if hint:
                out.append("planejada na %s: %s (%s) — a feature está no backlog: %s" % (
                    sp["id"], st["id"], st.get("title") or "", hint))
                continue
            out.append("planejada na %s: %s (%s) — inicie cada task da story (cs-estado mostrar %s)"
                       % (sp["id"], st["id"], st.get("title") or "", st["id"]))
    return out
