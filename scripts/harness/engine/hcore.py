"""hcore — primitivas do harness (copiado para <alvo>/<STATE_DIR>/harness/).

Fonte única de: carga das máquinas (machines.json5), enum de veredito, cadeia de hashes, escrita
atômica, raiz, globs, operações de evento (create/set/append/inc) e checagem de legalidade das mudanças
de estado. engine/state/validate/guard importam daqui. Python 3.9+ stdlib.
"""
import contextlib
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone

import j5
import nomes

HERE = os.path.dirname(os.path.abspath(__file__))
# Espelho de cslib.paths.STATE_DIR/LEGACY_STATE_DIR (o motor é copiado ao alvo sem o cslib).
STATE_DIR = ".swarm"
# Nome legado MONTADO (o motor copiado ao alvo não carrega o literal): só detecção (sonda de harness único) e
# migração; nunca escrito.
LEGACY_STATE_DIR = "." + "specialists"
SCHEMA_VERSION = 2
GENESIS = "0" * 64
KINDS = ("session", "epic", "feature", "sprint", "story", "task", "deleg", "consult", "mandato")
BOARD_LISTS = {"session": "sessions", "epic": "epics", "feature": "features", "sprint": "sprints",
               "story": "stories", "task": "tasks", "consult": "consults", "mandato": "mandatos"}
KIND_MACHINE = {"session": "session", "epic": "epic", "feature": "feature", "sprint": "sprint",
                "story": "story", "task": "task", "deleg": "delegation", "consult": "consult", "mandato": "mandato"}
# listas acrescentadas depois do schema 2: board antigo sem elas é lido como lista vazia (compatível).
OPTIONAL_LISTS = ("consults", "mandatos")

# Nunca entram em território de produto; casamento por PREFIXO de path relativo (lição §8).
RESERVED_PREFIXES = (STATE_DIR + "/", LEGACY_STATE_DIR + "/", ".claude/", ".git/", ".cursor/", ".codex/",
                     ".github/agents/",
                     ".github/instructions/", "scripts/harness/")


class StateError(Exception):
    """Estado ausente/ilegível/incoerente. Sempre fail-closed."""

# DEC-1 (iter21): o caderno do agente (Claude Code, memory: project) fica sob .claude/ — que continua RESERVADO para
# allowed_paths (is_reserved) — e tem regra própria no guard/pre-commit: só o dono escreve, e só fora do bloco gerado.
# IGNORECASE: em FS sem distinção de caixa (macOS/Windows) `.Claude/Agent-Memory/x/memory.md` é o MESMO arquivo e
# realpath não normaliza a caixa — sem isso o caminho escaparia da regra do caderno. `\` vira `/` em norm_rel.
NOTEBOOK_RE = re.compile(r"^\.claude/agent-memory/([A-Za-z0-9][A-Za-z0-9._-]*)/MEMORY\.md$", re.IGNORECASE)


def notebook_owner(rel):
    """Agente dono do caderno `.claude/agent-memory/<agente>/MEMORY.md`, ou None se `rel` não é um caderno."""
    m = NOTEBOOK_RE.match(norm_rel(rel or "")) if rel else None
    return m.group(1) if m else None


class Refused(Exception):
    """Transição recusada por guarda. .problems = lista de mensagens acionáveis."""

    def __init__(self, problems, hint=None):
        if isinstance(problems, str):
            problems = [problems]
        self.problems = list(problems)
        self.hint = hint
        Exception.__init__(self, "; ".join(self.problems))

    def render(self):
        s = "RECUSADO:\n" + "\n".join("  - " + p for p in self.problems)
        if self.hint:
            s += "\n  → " + self.hint
        return s


# ---------------------------------------------------------------- máquinas
_MACHINES = None


def machines_path():
    for cand in (os.path.join(HERE, "machines.json5"), os.path.join(os.path.dirname(HERE), "machines.json5")):
        if os.path.isfile(cand):
            return cand
    raise StateError("machines.json5 ausente ao lado do motor (fail-closed)")


def machines():
    global _MACHINES
    if _MACHINES is None:
        _MACHINES = j5.load(machines_path())
    return _MACHINES


def verdicts():
    return tuple(machines()["verdict_enum"])


def legal_pairs(machine_name):
    m = machines()["machines"][machine_name]
    pairs = set(tuple(p) for p in m.get("pairs") or [])
    into = {}  # "^" (volta à origem): destinos = estados que entram na origem por transição comum
    for t in (m.get("transitions") or {}).values():
        if t["to"] not in ("=", "^"):
            for f in t["from"]:
                into.setdefault(t["to"], set()).add(f)
    for t in (m.get("transitions") or {}).values():
        tos = [t["to"]] + list(t.get("alt_to") or [])
        for f in t["from"]:
            for to in tos:
                if to == "^":
                    for prev in into.get(f, ()):
                        pairs.add((f, prev))
                    continue
                pairs.add((f, f if to == "=" else to))
    for p in m.get("extra_pairs") or []:
        pairs.add(tuple(p))
    return pairs


def state_field(kind):
    return machines()["machines"][KIND_MACHINE[kind]].get("field", "state")


# ---------------------------------------------------------------- raiz e paths
def resolve_root(arg=None):
    """Raiz = argumento explícito ou CLAUDE_PROJECT_DIR (ou CS_ROOT). NUNCA o diretório do script."""
    root = arg or os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("CS_ROOT")
    if not root:
        raise StateError("raiz do projeto indefinida: passe --root ou defina CLAUDE_PROJECT_DIR")
    root = os.path.realpath(os.path.abspath(root))
    if not os.path.isdir(root):
        raise StateError("raiz inexistente: %s" % root)
    return root


TREE_ZONES = ("backlog", "state", "archive")
TREE_RUNTIME = ".engine"  # projeção do motor (o antigo board), lock, ledgers e evidências no modo árvore


# ---------------------------------------------------------------- zonas da .swarm/ (iter31 fase 2)
# UMA fonte: a seção `pastas` de nomes.json5 (relativo a <STATE_DIR>/). O dado grava o caminho LÓGICO (nomes antigos:
# state/ backlog/ archive/ ... — D-65/D-67); o disco usa SEMPRE o físico das zonas (em português). Layout único.
def zones_new(root):
    """O motor 0.19 tem UM layout só: o das zonas (motor/ projeto/ trabalho/ regeneracao/). Sempre True — não há sinal
    de layout nem leitura do antigo no motor; quem lê o layout antigo é SÓ o upgrade, que move tudo no mesmo passo.
    Mantida (com `root`) para os chamadores; nenhum ramo do motor depende de um layout antigo."""
    return True


def zrel(root, rel):
    """Caminho LÓGICO (relativo a <STATE_DIR>/, nomes antigos) -> caminho FÍSICO (relativo a <STATE_DIR>/, zonas).
    Aceita também o caminho já novo (passa intacto); o que está fora do mapa (`.engine`, `instance.json`) também."""
    rel = (rel or "").replace("\\", "/").strip("/")
    if not rel:
        return rel
    return nomes.pasta_pt(rel) or rel


def fabrica_raiz():
    """Pai das pastas da fábrica: $CS_FABRICA_DIR ou `~/.codebase-specialists` (espelho de `cslib.fabrica`). Caminho
    não absoluto é recusado (fail-closed), como na cslib: resolvê-lo contra o cwd gravaria dentro do alvo."""
    env = os.environ.get("CS_FABRICA_DIR")
    base = os.path.expanduser(env) if env else os.path.join(os.path.expanduser("~"), ".codebase-specialists")
    if not os.path.isabs(base):
        raise StateError("raiz da pasta da fábrica não é absoluta: %s (defina CS_FABRICA_DIR com um caminho absoluto, "
                         "ou o HOME do usuário)" % base)
    return os.path.abspath(base)


def pasta_fabrica(root):
    """`<raiz>/<basename do caminho real>-<sha256[:12] do caminho real>` — MESMA fórmula de `cslib.fabrica` (o teste
    test_iter35_fabrica confere as duas)."""
    real = os.path.realpath(root)
    nome = os.path.basename(real.rstrip("/\\")) or "raiz"
    return os.path.join(fabrica_raiz(), "%s-%s" % (nome, hashlib.sha256(real.encode("utf-8")).hexdigest()[:12]))


def _fabrica_sub(r):
    """Caminho físico de zona (relativo a <STATE_DIR>/) -> relativo à pasta da fábrica, se a zona é dela; senão None."""
    partes = [p for p in r.split("/") if p]
    for zona, sub in (nomes.tabela().get("fabrica") or {}).items():
        zp = zona.split("/")
        if partes[:len(zp)] == zp:
            return "/".join([sub] + partes[len(zp):])
    return None


def zpath(root, rel=""):
    """Caminho ABSOLUTO físico de `rel` (lógico) sob <STATE_DIR>/ — ou, se a zona é da fábrica, sob a pasta da fábrica
    do alvo (fora dele)."""
    r = zrel(root, rel)
    f = _fabrica_sub(r)
    if f is not None:
        return os.path.join(pasta_fabrica(root), *f.split("/"))
    return os.path.join(root, STATE_DIR, *r.split("/")) if r else os.path.join(root, STATE_DIR)


def zlogic(rel):
    """Caminho (relativo a <STATE_DIR>/) no nome LÓGICO: `trabalho/estado/x` -> `state/x`; o que já é lógico passa."""
    rel = (rel or "").replace("\\", "/").strip("/")
    return nomes.pasta_en(rel) or rel


def zboth(rel, dir_=False):
    """Formas absolutas-no-alvo (`<STATE_DIR>/...`) antiga E nova de `rel`: as proteções valem nas duas (fail-closed)."""
    out = [STATE_DIR + "/" + rel]
    novo = nomes.pasta_pt(rel)
    if novo and novo != rel:
        out.append(STATE_DIR + "/" + novo)
    return tuple(x + "/" if dir_ else x for x in out)


# Modo árvore: só o motor escreve nas zonas, na cadeia e na projeção (guard bloqueia Write/Edit/Bash do modelo).
# A sessão (trabalho/sessao/: carimbos do `cs-sessao salvar` e o resume.json5) também é do motor: antes morava em
# `.swarm/state/sessoes/` (protegida pelo prefixo de state/); a zona nova saiu de baixo dele e volta aqui (F1, ciclo 3).
SESSION_PROTECTED = zboth("session", True)
TREE_PROTECTED = tuple(x for z in TREE_ZONES for x in zboth(z, True)) + zboth("events.jsonl") + zboth("INDEX.md") + (
    "%s/%s/" % (STATE_DIR, TREE_RUNTIME),) + SESSION_PROTECTED


def tree_mode(root):
    """Estado em árvore de pastas (trabalho/backlog/ trabalho/estado/ trabalho/arquivo/ + trabalho/eventos.jsonl)."""
    return os.path.isfile(zpath(root, "events.jsonl"))


def tree_paths(root):
    sp = os.path.join(root, STATE_DIR)
    rt = os.path.join(sp, TREE_RUNTIME)
    return {
        "specialists": sp, "state_dir": rt, "zones": sp,
        "board": pick_state_file(os.path.join(rt, "projection")),
        "events": zpath(root, "events.jsonl"),
        "index": zpath(root, "INDEX.md"),
        "ledger": os.path.join(rt, "harness-ledger.jsonl"),
        "autonomy": pick_state_file(os.path.join(rt, "autonomy")),
        "lock": os.path.join(rt, ".lock"),
        "evidence": os.path.join(rt, "evidence"),
        "selftest": pick_state_file(os.path.join(rt, "selftest")),
        "config": zpath(root, "harness/config.json5"),
        "team": zpath(root, "team.json5"),
        "facts_dir": zpath(root, "facts"),
        "knowledge_dir": zpath(root, "knowledge"),
        "session_dir": zpath(root, "session"),
        "run": zpath(root, "run.json5"),
        "tree": True,
    }


def state_paths(root):
    if tree_mode(root):
        return tree_paths(root)
    sp = os.path.join(root, STATE_DIR)
    sd = zpath(root, "state")
    return {
        "specialists": sp, "state_dir": sd,
        "board": os.path.join(sd, "board.json5"),
        "events": os.path.join(sd, "events.jsonl"),
        "ledger": os.path.join(sd, "harness-ledger.jsonl"),  # encadeado; ledger.jsonl é o log do cs.py (cslib.log)
        "autonomy": pick_state_file(os.path.join(sd, "autonomy")),
        "lock": os.path.join(sd, ".lock"),
        "evidence": os.path.join(sd, "evidence"),
        "selftest": pick_state_file(os.path.join(sd, "selftest")),
        "config": zpath(root, "harness/config.json5"),
        "team": zpath(root, "team.json5"),
        "facts_dir": zpath(root, "facts"),
        "knowledge_dir": zpath(root, "knowledge"),
        "session_dir": zpath(root, "session"),
        "run": zpath(root, "run.json5"),
    }


def now_dt():
    """Relógio do motor: CS_NOW=<ISO-8601 UTC> (testes: "8 h de pausa não contam") ou o relógio real."""
    v = (os.environ.get("CS_NOW") or "").strip()
    if v:
        try:
            s = v[:-1] + "+00:00" if v.endswith("Z") else v
            d = datetime.fromisoformat(s)
            if d.tzinfo is None:
                d = d.replace(tzinfo=timezone.utc)
            return d.astimezone(timezone.utc)
        except ValueError:
            pass
    return datetime.now(timezone.utc)


def now_iso():
    return now_dt().strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def atomic_write_bytes(path, data):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=d)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def write_json5(path, obj, header):
    atomic_write_bytes(path, j5.dumps(obj, header=header).encode("utf-8"))


def read_any(path):
    """Lê .json5 (j5) ou .json (json estrito). Nunca json.load em .json5."""
    if path.endswith(".json5"):
        return j5.load(path)
    with open(path, "rb") as f:
        return json.loads(f.read().decode("utf-8"))


# ---------------------------------------------------------------- estado em JSON padrão (B-14)
# Estado de entidade e projeção: `.json` (json.dumps indent=2, um item de lista por linha), chaves em inglês na
# ordem de leitura, `_generated_by` como campo, bytes determinísticos. Em memória o motor guarda as MESMAS chaves
# en do arquivo (e `kind: "epic"`); o mapa abaixo é POR CAMINHO (`para` da story = so_that; `para` do history = to) e
# traduz pt → en só na ENTRADA (disco legado .json5/pt e replay dos `tput` antigos). A leitura aceita os dois idiomas
# e os dois formatos (.json5 antigo).
GENERATED_BY = "_generated_by"


def _node(pairs, kids=None):
    return {"en": dict(pairs), "pt": dict((v, k) for k, v in pairs), "kids": kids or {}}


def _kid(node, key, *names):
    for n in names:
        node["kids"][n] = key


_CLOSED_METRICS = _node([("tentativas", "attempts"), ("status_m2", "m2_status")])
_CLOSED = _node([("entregue", "delivered"), ("devolvido", "returned"), ("metricas", "metrics"), ("origem", "origin")],
                {"metricas": _CLOSED_METRICS, "metrics": _CLOSED_METRICS})
_CRITERIA = _node([("teste", "test")])
_HISTORY = _node([("acao", "action"), ("de", "from"), ("para", "to")])
_REOPENING = _node([], {"closed": _CLOSED})
ITEM_SCHEMA = _node(
    [("tipo", "type"), ("como", "as_a"), ("quero", "i_want"), ("para", "so_that"), ("criterios", "acceptance_criteria"),
     ("teste", "proving_test"), ("reproducao", "failing_test"), ("motivo", "reason"), ("aceite", "acceptance_cmd"),
     ("epico", "epic"), ("objetivo", "objective"), ("metrica", "metric"), ("meta", "goal"), ("reaberta", "reopened"),
     ("reaberturas", "reopenings"), ("historico", "history")],
    {"criterios": _CRITERIA, "acceptance_criteria": _CRITERIA, "historico": _HISTORY, "history": _HISTORY,
     "closed": _CLOSED, "reaberturas": _REOPENING, "reopenings": _REOPENING})
_BLOCK = _node([("titulo", "title"), ("linhas", "lines")])
SESSION_SCHEMA = _node([("blocos", "blocks")], {"blocos": _BLOCK, "blocks": _BLOCK})
PLAIN_SCHEMA = _node([])

# Ordem de leitura do item (o resto em ordem alfabética; history por último).
READ_ORDER = ("id", "kind", "type", "title", "agent", "allowed_paths", "protected_paths", "as_a", "i_want", "so_that",
              "acceptance_criteria", "verify_cmd", "status", "wave", "route", "created_at", "created_by", "started_at",
              "closed", "m2", "aliases", "path", "parent")
_READ_ORDER_PT = ("id", "kind", "tipo", "title", "agent", "allowed_paths", "protected_paths", "como", "quero", "para",
                  "criterios")


def _translate(obj, node, to):
    """to='en'|'pt': traduz as chaves de `obj` (dict ou lista de dicts) pelo nó do caminho. Chaves já no idioma
    de destino passam como estão."""
    if isinstance(obj, list):
        return [_translate(x, node, to) for x in obj]
    if not isinstance(obj, dict):
        return obj
    out = {}
    for k, v in obj.items():
        kid = node["kids"].get(k)
        out[node[to].get(k, k)] = _translate(v, kid, to) if kid is not None else v
    return out


KIND_EN = {"epico": "epic"}          # `kind: "epico"` (disco legado, tput antigo) → `epic`, a forma interna e a do disco
KIND_PT = {"epic": "epico"}          # só para item_to_pt (compatibilidade)


def item_to_en(item):
    it = _translate(item, ITEM_SCHEMA, "en")
    if isinstance(it, dict) and it.get("kind") in KIND_EN:
        it["kind"] = KIND_EN[it["kind"]]
    return it


def item_in(item):
    """ENTRADA do motor: item lido (pt ou en, disco legado ou tput antigo) → forma interna (chaves en, `kind: "epic"`);
    `_generated_by` sai e o caminho de estado vira `.json`. Sobre item en é a identidade."""
    it = item_to_en(item)
    if isinstance(it, dict):
        it.pop(GENERATED_BY, None)
        if isinstance(it.get("path"), str) and it["path"].endswith(".json5"):
            it["path"] = it["path"][:-1]
    return it


def item_to_pt(item):
    """Compatibilidade (RNF-03): o item na forma histórica (chaves pt, `kind: "epico"`); o motor não a usa mais."""
    it = _translate(item, ITEM_SCHEMA, "pt")
    if isinstance(it, dict):
        it.pop(GENERATED_BY, None)
        if it.get("kind") in KIND_PT:
            it["kind"] = KIND_PT[it["kind"]]
        if isinstance(it.get("path"), str) and it["path"].endswith(".json5"):
            it["path"] = it["path"][:-1]
    return it


def session_to_en(rec):
    return _translate(rec, SESSION_SCHEMA, "en")


def session_in(rec):
    """ENTRADA do motor: carimbo de sessão (pt ou en) → forma interna (chaves en)."""
    r = session_to_en(rec)
    if isinstance(r, dict):
        r.pop(GENERATED_BY, None)
    return r


def session_to_pt(rec):
    """Compatibilidade (RNF-03): carimbo na forma histórica (chaves pt)."""
    r = _translate(rec, SESSION_SCHEMA, "pt")
    if isinstance(r, dict):
        r.pop(GENERATED_BY, None)
    return r


def _sorted_deep(obj, first=("id",)):
    if isinstance(obj, dict):
        keys = sorted(obj, key=lambda k: (0 if k in first else 1, k))
        return {k: _sorted_deep(obj[k], first) for k in keys}
    if isinstance(obj, list):
        return [_sorted_deep(x, first) for x in obj]
    return obj


def order_item(en_item):
    """Item (chaves en) na ordem de leitura: READ_ORDER, o resto alfabético, history por último."""
    it = _sorted_deep(en_item)
    out = {}
    for k in READ_ORDER:
        if k in it:
            out[k] = it[k]
    for k in sorted(it):
        if k not in out and k != "history":
            out[k] = it[k]
    if "history" in it:
        out["history"] = it["history"]
    return out


def json_text(obj):
    """Texto canônico do estado em JSON: indent 2, um item de lista por linha, \n final."""
    return json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def with_generated_by(obj, header):
    out = {GENERATED_BY: " ".join(str(header).split())}
    out.update((k, v) for k, v in obj.items() if k != GENERATED_BY)
    return out


def json_twin(path):
    """`.json5` -> `.json` (o resto do caminho igual)."""
    return path[:-1] if path.endswith(".json5") else path


def write_json(path, obj, header, plain_sorted=True):
    """Grava `obj` como estado JSON em `path` (força `.json`); remove o gêmeo `.json5` de um formato anterior."""
    path = json_twin(path)
    if plain_sorted:
        obj = _sorted_deep(obj)
    atomic_write_bytes(path, json_text(with_generated_by(obj, header)).encode("utf-8"))
    with contextlib.suppress(OSError):
        os.unlink(path + "5")
    return path


def item_file_text(item, header, status=None, kind=None):
    """Texto do arquivo `.json` do item; `status` (código canônico, D-37) é DERIVADO e não faz parte da projeção.
    `kind`: preserva o valor que o arquivo já tinha (migração que só regrava status/formato não renomeia o kind)."""
    en = item_to_en(item)
    if status is not None:
        en = dict(en)
        en["status"] = status
    if kind and en.get("kind") != kind:
        en = dict(en)
        en["kind"] = kind
    return json_text(with_generated_by(order_item(en), header))


def write_item_json(path, item, header, status=None, kind=None):
    """Grava um item (forma interna) em `.json`, chaves em inglês e ordem de leitura."""
    path = json_twin(path)
    atomic_write_bytes(path, item_file_text(item, header, status, kind).encode("utf-8"))
    with contextlib.suppress(OSError):
        os.unlink(path + "5")
    return path


def disk_kind(path):
    """`kind` que o arquivo do item tem hoje (None se ilegível)."""
    try:
        d = read_any(path)
        return d.get("kind") if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


def read_state(path):
    """Estado gravado pelo motor (.json ou .json5 antigo) sem o campo `_generated_by`."""
    d = read_any(path)
    if isinstance(d, dict):
        d = {k: v for k, v in d.items() if k != GENERATED_BY}
    return d


def pick_state_file(base):
    """`base` sem extensão: o `.json` se existir, senão o `.json5` antigo, senão o `.json` (a gravar)."""
    for ext in (".json", ".json5"):
        if os.path.isfile(base + ext):
            return base + ext
    return base + ".json"


def foreign_harness_signals(root):
    """Sinais de OUTRO harness (ou do diretório legado desta skill) no alvo: [(rel, motivo)].

    Harness único: o harness desta skill vive só em <alvo>/<STATE_DIR>/ + .claude/hooks/cs-guarda.sh. Cada sinal
    sozinho basta: placa v8 (<STATE_DIR>/instance.json), scripts/harness/, .claude/kernel/, hook do
    .claude/settings.json que roda um script de .claude/hooks/ que não é cs-guarda.sh (nem o
    antigo cs-guard.sh: tolerado aqui para o install/replace atualizarem um alvo da versão anterior; o selftest o
    acusa como resíduo), e o diretório legado
    (LEGACY_STATE_DIR). Um comando avulso do usuário (ex.: `mine.sh`, preservado pelo merge do install) não é
    harness."""
    out = []
    if os.path.isfile(os.path.join(root, STATE_DIR, "instance.json")):
        out.append((STATE_DIR + "/instance.json", "placa de outro harness (v8)"))
    if os.path.isdir(os.path.join(root, "scripts", "harness")):
        out.append(("scripts/harness/", "motor de outro harness"))
    if os.path.isdir(os.path.join(root, ".claude", "kernel")):
        out.append((".claude/kernel/", "kernel de outro harness"))
    sp = os.path.join(root, ".claude", "settings.json")
    if os.path.isfile(sp):
        try:
            with open(sp, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            data = {}
        hooks = data.get("hooks") if isinstance(data, dict) else None
        for ev, groups in (hooks or {}).items() if isinstance(hooks, dict) else ():
            for g in groups or []:
                for h in (g.get("hooks") or []) if isinstance(g, dict) else []:
                    cmd = (h.get("command") or "") if isinstance(h, dict) else ""
                    if ".claude/hooks/" in cmd and "cs-guard.sh" not in cmd and "cs-guarda.sh" not in cmd:
                        out.append((".claude/settings.json", "hook %s de terceiros: %s" % (ev, cmd[:80])))
    if os.path.lexists(os.path.join(root, LEGACY_STATE_DIR)):
        out.append((LEGACY_STATE_DIR + "/", "diretório legado desta skill (rode `cs.py upgrade`)"))
    return out


def first_existing(*paths):
    for p in paths:
        if os.path.isfile(p):
            return p
    return None


_HELD = {}


@contextlib.contextmanager
def file_lock(lock_path):
    """flock exclusivo, REENTRANTE no mesmo processo (guardas que gravam ledger dentro de um commit)."""
    key = os.path.realpath(lock_path)
    if _HELD.get(key):
        _HELD[key] += 1
        try:
            yield
        finally:
            _HELD[key] -= 1
        return
    os.makedirs(os.path.dirname(lock_path), exist_ok=True)
    f = open(lock_path, "a+")
    try:
        try:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        except ImportError:  # Windows: sem flock; passos que escrevem rodam em série
            pass
        _HELD[key] = 1
        yield
    finally:
        _HELD.pop(key, None)
        f.close()


# ---------------------------------------------------------------- cadeia de hashes (JSONL estrito)
def _read_lines(path):
    if not os.path.exists(path):
        return []
    with open(path, "rb") as f:
        data = f.read()
    return [ln for ln in data.split(b"\n") if ln.strip()]


def last_hash(path):
    lines = _read_lines(path)
    return sha256_bytes(lines[-1]) if lines else GENESIS


def append_chained(path, record):
    """Anexa record com prev = sha256(bytes da linha anterior). Retorna (hash_da_linha, seq). Chamador segura o lock."""
    lines = _read_lines(path)
    rec = dict(record)
    rec["seq"] = len(lines)
    rec["prev"] = sha256_bytes(lines[-1]) if lines else GENESIS
    line = canonical(rec).encode("utf-8")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "ab") as f:
        f.write(line + b"\n")
        f.flush()
        os.fsync(f.fileno())
    return sha256_bytes(line), rec["seq"]


def read_chain(path):
    """(records, errors, last_hash). Confere prev e seq de cada linha."""
    errors, records = [], []
    prev = GENESIS
    for i, raw in enumerate(_read_lines(path)):
        try:
            rec = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            errors.append("linha %d: JSON inválido (%s)" % (i, e))
            prev = sha256_bytes(raw)
            continue
        if not isinstance(rec, dict):
            errors.append("linha %d: não é objeto" % i)
        else:
            if rec.get("prev") != prev:
                errors.append("linha %d: cadeia quebrada (prev=%s esperado=%s)" % (i, str(rec.get("prev"))[:12], prev[:12]))
            if rec.get("seq") != i:
                errors.append("linha %d: seq=%r fora de ordem" % (i, rec.get("seq")))
            records.append(rec)
        prev = sha256_bytes(raw)
    return records, errors, prev


def ledger_append(root, entry):
    """Grava no ledger (bloqueios, kill-switch). Levanta exceção se não conseguir gravar."""
    p = state_paths(root)
    rec = {"at": now_iso()}
    rec.update(entry)
    with file_lock(p["lock"]):
        return append_chained(p["ledger"], rec)


# ---------------------------------------------------------------- paths / globs
def norm_rel(p):
    if not isinstance(p, str) or not p.strip():
        raise StateError("path vazio")
    p = p.strip().replace("\\", "/")
    if p.startswith("/") or re.match(r"^[A-Za-z]:", p):
        raise StateError("path absoluto não permitido: %s" % p)
    parts = [x for x in p.split("/") if x not in ("", ".")]
    if ".." in parts:
        raise StateError("'..' não permitido: %s" % p)
    out = "/".join(parts)
    if p.endswith("/") and out:
        out += "/"
    return out


_GLOB_CACHE = {}


def glob_to_re(pat):
    if pat in _GLOB_CACHE:
        return _GLOB_CACHE[pat]
    i, out = 0, []
    while i < len(pat):
        c = pat[i]
        if pat.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("**", i):
            out.append(".*")
            i += 2
        elif c == "*":
            out.append("[^/]*")
            i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    rx = re.compile("^" + "".join(out) + "$")
    _GLOB_CACHE[pat] = rx
    return rx


def has_wild(p):
    return any(ch in p for ch in "*?[")


def path_matches(rel, pattern):
    """rel casa com pattern? 'dir/' ou 'dir' sem curinga = prefixo de diretório; 'a/b.py' = arquivo."""
    pattern = norm_rel(pattern)
    if pattern in ("**", "**/"):
        return True
    if has_wild(pattern):
        return bool(glob_to_re(pattern.rstrip("/")).match(rel))
    pat = pattern.rstrip("/")
    return rel == pat or rel.startswith(pat + "/")


def matches_any(rel, patterns):
    """PERMISSÃO (território, lead_write_allow): caixa exata."""
    return any(path_matches(rel, p) for p in patterns or [])


def matches_protected(rel, patterns):
    """PROTEÇÃO (protegidos, congelados): ignora a caixa, porque num disco que não diferencia maiúsculas outra caixa é o
    mesmo arquivo. Soma-se à comparação exata (o casefold muda o tamanho de 'ß' e 'ﬁ', que um '?' casa), então só
    acrescenta recusas. Nunca use para permitir: alargaria o território."""
    return matches_any(rel, patterns) or matches_any(rel.casefold(), [p.casefold() for p in patterns or []])


def literal_prefix(pattern):
    """Prefixo literal de um glob até o último '/' antes do primeiro curinga ('' = raiz inteira)."""
    if pattern in ("", "**", "**/*", "*", "**/"):
        return ""
    pattern = norm_rel(pattern)
    if not has_wild(pattern):
        return pattern.rstrip("/") + "/"
    cut = min(pattern.index(ch) for ch in "*?[" if ch in pattern)
    head = pattern[:cut]
    return head[: head.rfind("/") + 1]


def scopes_overlap(scopes_a, scopes_b):
    """Conservador (super-inclui): dois conjuntos de globs se tocam se um prefixo literal contém o outro."""
    for a in scopes_a or []:
        pa = literal_prefix(a)
        for b in scopes_b or []:
            pb = literal_prefix(b)
            if pa.startswith(pb) or pb.startswith(pa):
                return True
    return False


def is_global_scope(scopes):
    return not scopes or any(literal_prefix(s) == "" for s in scopes)


def pattern_within(pattern, territory):
    """pattern ⊆ algum glob do território? Literal: casa por path_matches; glob: prefixo literal contido."""
    if not has_wild(pattern):
        rel = norm_rel(pattern).rstrip("/")
        return any(path_matches(rel, t) for t in territory or [])
    lp = literal_prefix(pattern)
    for t in territory or []:
        tl = literal_prefix(t)
        if lp.startswith(tl) and (not has_wild(t) or t.rstrip("/").endswith("**")):
            return True
        if lp.startswith(tl) and has_wild(t) and glob_to_re(norm_rel(t).rstrip("/")).match(pattern.rstrip("/")):
            return True
    return False


def is_reserved(rel_pattern):
    lp = literal_prefix(rel_pattern)
    if not has_wild(rel_pattern):
        lp = norm_rel(rel_pattern).rstrip("/") + "/"
    return any(lp.startswith(r) for r in RESERVED_PREFIXES)


def resolve_target(root, path, base=None):
    """(lexical_rel|None, real_rel|None). None = fora da raiz. realpath sempre (lição X-01)."""
    root_rp = os.path.realpath(root)
    raw_root = os.path.normpath(os.path.abspath(root))
    base = base or root_rp
    absp = path if os.path.isabs(path) else os.path.join(base, path)
    lex = os.path.normpath(absp)
    real = os.path.realpath(absp)

    def rel(p, r):
        if p == r:
            return ""
        if p.startswith(r + os.sep):
            return os.path.relpath(p, r).replace(os.sep, "/")
        return None
    lex_rel = rel(lex, root_rp)
    if lex_rel is None:
        lex_rel = rel(lex, raw_root)
    if lex_rel is None:
        # raiz resolvida + caminho lexical sob symlink: resolve o DIRETÓRIO (folha intacta) e compara de novo.
        head, leaf = os.path.split(lex)
        if leaf:
            lex_rel = rel(os.path.join(os.path.realpath(head), leaf), root_rp)
    return lex_rel, rel(real, root_rp)


def auto_memory_dir(root):
    """`<HOME>/.claude/projects/<slug>/memory` do PRÓPRIO projeto (auto-memória do Claude Code). slug = realpath da raiz
    com todo caractere fora de [A-Za-z0-9] trocado por '-'. Não resolve a memory/ em si (quem usa confere symlink)."""
    slug = re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(root))
    return os.path.join(os.path.realpath(os.path.expanduser("~")), ".claude", "projects", slug, "memory")


def in_auto_memory(root, path, base=None):
    """True só se `path` (lexical E real) cai dentro da memory/ do próprio projeto e a própria memory/ é diretório de
    verdade (não symlink). `..` e symlink saindo da memory/ → False. Nada além da memory/ é liberado."""
    try:
        mem = auto_memory_dir(root)
        if os.path.islink(mem) or os.path.realpath(mem) != mem:
            return False
        raw_home = os.path.abspath(os.path.expanduser("~"))
        absp = path if os.path.isabs(path) else os.path.join(base or root, path)
        lex = os.path.normpath(absp)
        if lex == raw_home or lex.startswith(raw_home + os.sep):
            lex = os.path.realpath(raw_home) + lex[len(raw_home):]
        real = os.path.realpath(absp)
        return all(p.startswith(mem + os.sep) for p in (lex, real))
    except (OSError, ValueError):
        return False


# ---------------------------------------------------------------- board e operações
def new_board():
    b = {"schema_version": SCHEMA_VERSION, "event_count": 0, "last_event_hash": GENESIS}
    for lst in BOARD_LISTS.values():
        b[lst] = []
    return b


def load_board(root):
    p = state_paths(root)["board"]
    if not os.path.isfile(p):
        raise StateError("board ausente: %s (estado ausente = bloqueio; rode cs-estado inicializar)" % p)
    try:
        b = read_state(p)
    except (OSError, ValueError) as e:
        raise StateError("board ilegível: %s" % e)
    if not isinstance(b, dict) or b.get("schema_version") != SCHEMA_VERSION:
        raise StateError("board com schema inválido (schema_version != %d)" % SCHEMA_VERSION)
    if isinstance(b.get("tree"), dict):
        b["tree"] = dict((k, item_in(v)) for k, v in b["tree"].items())
    for lst in OPTIONAL_LISTS:
        if lst not in b:
            b[lst] = []
    for lst in BOARD_LISTS.values():
        if not isinstance(b.get(lst), list):
            raise StateError("board sem lista %s" % lst)
    return b


def save_board(root, board):
    p = state_paths(root)
    if not p.get("tree"):  # board plano (legado): continua JSON5
        write_json5(p["board"], board, "board.json5 — estado do harness; escrito SÓ por cs-state (cadeia em events.jsonl)")
        return
    write_tree_board(p["board"], board)


def write_tree_board(path, board):
    """Projeção do modo árvore: JSON padrão, chaves em inglês, itens na ordem de leitura."""
    out = {}
    for k in sorted(board):
        if k == "tree" and isinstance(board[k], dict):
            out[k] = dict((i, order_item(item_to_en(v))) for i, v in sorted(board[k].items()))
        else:
            out[k] = _sorted_deep(board[k])
    write_json(path, out, "projeção do motor (antigo board) — escrita SÓ por cs-state (cadeia em events.jsonl)",
               plain_sorted=False)


def find(board, kind, eid):
    if kind == "deleg":
        for t in board["tasks"]:
            for d in t.get("delegations") or []:
                if d.get("id") == eid:
                    return d
        return None
    for e in board[BOARD_LISTS[kind]]:
        if e.get("id") == eid:
            return e
    return None


def task_of_deleg(board, did):
    for t in board["tasks"]:
        for d in t.get("delegations") or []:
            if d.get("id") == did:
                return t
    return None


def kind_of(board, eid):
    for k in ("task", "story", "feature", "epic", "sprint", "session", "deleg", "consult"):
        if find(board, k, eid) is not None:
            return k
    return None


def apply_ops(board, ops, check_legal=True, legacy=None, on_illegal=None):
    """Aplica operações de um evento. Mudança no campo de estado é checada contra machines.json5.
    legacy: {(ref, de, para)} reconhecidos por um evento harness.legacy_ack (histórico de motor antigo/hotfix).
    on_illegal(ref, de, para): em vez de abortar, registra e segue (usado só para LISTAR o histórico ilegal)."""
    for op in ops:
        kind = op[0]
        if kind in ("tput", "tdel", "tmeta"):
            # modo árvore: itens (épico/sprint/feature/story/task) por id; tmeta = contadores (ids nunca reaproveitados)
            if kind == "tput":
                board.setdefault("tree", {})[op[1]] = item_in(json.loads(json.dumps(op[3])))
            elif kind == "tdel":
                if op[1] not in board.setdefault("tree", {}):
                    raise StateError("tdel: item inexistente %s" % op[1])
                del board["tree"][op[1]]
            else:
                board.setdefault("tree_meta", {})[op[1]] = json.loads(json.dumps(op[3]))
            continue
        if kind == "create":
            _, ek, parent, obj = op
            if ek == "deleg":
                t = find(board, "task", parent)
                if t is None:
                    raise StateError("create deleg: task %s inexistente" % parent)
                if find(board, "deleg", obj["id"]):
                    raise StateError("deleg já existe: %s" % obj["id"])
                t.setdefault("delegations", []).append(json.loads(json.dumps(obj)))
            else:
                if find(board, ek, obj["id"]):
                    raise StateError("%s já existe: %s" % (ek, obj["id"]))
                board[BOARD_LISTS[ek]].append(json.loads(json.dumps(obj)))
            continue
        _, ref, field, value = op
        ek, eid = ref.split(":", 1)
        ent = find(board, ek, eid)
        if ent is None:
            raise StateError("%s: entidade inexistente %s" % (kind, ref))
        if kind == "set":
            if check_legal and field == state_field(ek):
                old = ent.get(field)
                if (old, value) not in legal_pairs(KIND_MACHINE[ek]) and (ref, old, value) not in (legacy or ()):
                    if on_illegal is None:
                        raise StateError("transição ilegal em %s: %s→%s" % (ref, old, value))
                    on_illegal(ref, old, value)
            ent[field] = json.loads(json.dumps(value))
        elif kind == "append":
            ent.setdefault(field, []).append(json.loads(json.dumps(value)))
        elif kind == "inc":
            ent[field] = int(ent.get(field) or 0) + int(value)
        else:
            raise StateError("op desconhecida: %r" % kind)


# ---------------------------------------------------------------- team, config, fatos
def load_team(root):
    p = state_paths(root)
    path = first_existing(p["team"], os.path.join(p["specialists"], "team.json"))
    if not path:
        return None
    try:
        t = read_any(path)
        return t if isinstance(t, dict) else None
    except (OSError, ValueError):
        return None


def team_agent(team, name):
    for a in (team or {}).get("agents") or []:
        if isinstance(a, dict) and a.get("name") == name:
            return a
    return None


def gate_agents(team):
    return {a.get("name") for a in (team or {}).get("agents") or [] if isinstance(a, dict) and a.get("kind") == "gate"}


def agente_atual(nome, team=None):
    """Nome de agente do dado HISTÓRICO -> nome atual, pela tabela única (`agentes` de nomes.json5: reviewer ->
    revisor). O upgrade traduz o roster, mas eventos/board são append-only e guardam o nome antigo (D-65/D-67): quem
    COMPARA agente de review/autor/gate usa esta identidade. Só renomeia o que está na tabela; o resto volta igual
    (fail-closed: nunca faz um agente valer como gate que o roster não declara). Não reescreve dado.
    CONDICIONADA AO ROSTER (RNF-02): se o `team` declara o nome antigo como agente PRÓPRIO (ex.: gates `reviewer` e
    `revisor` distintos), não há tradução — são duas identidades, nome cru (senão o PASS de um apagaria o FAIL do
    outro). Quem compara agente passa o team atual; sem team (None) não há roster que declare o nome antigo.
    Também NÃO traduz se o nome novo aparece mais de uma vez no roster (duplicata editada à mão, ou roster com os dois
    nomes que um upgrade antigo renomeou): não há como saber qual dos dois é o histórico — nome cru (fail-closed)."""
    if team_agent(team, nome) is not None:
        return nome
    novo = nomes.agente_pt(nome)
    if not novo:
        return nome
    if _conta_agente(team, novo) > 1:
        return nome
    return novo


def _conta_agente(team, name):
    """Quantas entradas do roster declaram `name` (duplicata = mais de uma)."""
    return sum(1 for a in (team or {}).get("agents") or [] if isinstance(a, dict) and a.get("name") == name)


def gate_agents_atuais(team):
    """Gates do roster pela identidade atual (agente_atual condicionada ao mesmo team): para comparar com
    `by`/autor normalizados."""
    return {agente_atual(g, team) for g in gate_agents(team)}


# Registros do HUMANO (aprovação, aceite, corrida, time): só o motor/comandos humanos gravam; Write/Edit/redirect do
# agente (principal ou subagente) são recusados pelo guard, mesmo em alvos cuja config antiga não os lista.
HUMAN_RECORDS = tuple(x for n in ("approvals.jsonl", "team-approvals.jsonl", "acceptance.json5", "run.json5",
                                  "team.json5") for x in zboth(n))


def hardlink_of_protected(root, rel, protected):
    """Caminho protegido (relativo) que compartilha o inode de `rel` (arquivo com nlink>1), ou None."""
    full = os.path.join(root, rel)
    try:
        st = os.lstat(full)
    except OSError:
        return None
    if st.st_nlink < 2 or not os.path.isfile(full):
        return None
    key = (st.st_dev, st.st_ino)
    for pat in protected or []:
        pre = literal_prefix(pat).rstrip("/")
        start = os.path.join(root, pre) if pre else root
        if os.path.isfile(start):
            walk = [(os.path.dirname(start), [], [os.path.basename(start)])]
        else:
            walk = os.walk(start)
        for d, dirs, files in walk:
            if pre.startswith(".git") or os.path.relpath(d, root).startswith(".git"):
                dirs[:] = [x for x in dirs if x != "objects"]
            for f in files:
                fp = os.path.join(d, f)
                try:
                    s2 = os.lstat(fp)
                except OSError:
                    continue
                if (s2.st_dev, s2.st_ino) == key and os.path.abspath(fp) != os.path.abspath(full):
                    return os.path.relpath(fp, root).replace(os.sep, "/")
    return None


DEFAULT_CONFIG = {
    "schema_version": 1,
    "lead_write_allow": [STATE_DIR + "/", "docs/state/"],
    "protected": list(TREE_PROTECTED) + list(zboth("harness", True)) + list(zboth("bin", True)) + list(
        zboth("memory", True)) + [STATE_DIR + "/motor/", STATE_DIR + "/projeto/aprovacoes/", ".claude/hooks/", ".claude/settings.json",
                                  ".claude/settings.local.json", ".git/"],
    "frozen_paths": [],
    "protected_branches": ["main", "master"],
    "readonly_agents": ["Explore", "Plan", "claude-code-guide", "statusline-setup"],
    "verify_timeout_s": 900,
    "post_edit_checks": [],
    "test_runners": [
        {"match": r"^(?P<file>[^:]+\.py)::(?P<name>.+)$", "argv": ["python3", "-m", "pytest", "-q", "{test}"]},
        {"match": r"^(?P<mod>[A-Za-z_][\w]*(\.[A-Za-z_][\w]*)+)$", "argv": ["python3", "-m", "unittest", "{test}"]},
        {"match": r"^cmd:(?P<cmd>.+)$", "shell": True},
    ],
    "regression_command": None,
    "context_budget_chars": 10000,
    "require_git_diff_check": True,
}


def load_config(root):
    p = state_paths(root)["config"]
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if os.path.isfile(p):
        user = j5.load(p)  # ilegível ⇒ exceção ⇒ chamador bloqueia
        if not isinstance(user, dict):
            raise StateError("config.json5 não é objeto")
        cfg.update(user)
        # A2 (iter31): o config gravado num alvo antigo traz a lista `protected` de antes das zonas; só ACRESCENTA o que o
        # motor protege hoje (nunca tira: o que o alvo protegia segue protegido).
        cfg["protected"] = list(user.get("protected") or []) + [
            x for x in DEFAULT_CONFIG["protected"] if x not in (user.get("protected") or [])]
    cfg["_root"] = root  # iter29: o motor resolve o runner pela stack do alvo (engine.resolve_test), não pelo config.json5
    return cfg


def load_facts(root):
    """Fatos por id de facts/*.json5|*.json, tolerante ao formato. Cada fato ganha '_file'."""
    d = state_paths(root)["facts_dir"]
    facts = {}

    def take(obj, fname, depth=0):
        if depth > 3:
            return
        if isinstance(obj, list):
            for f in obj:
                if isinstance(f, dict) and isinstance(f.get("id"), str):
                    f = dict(f)
                    f["_file"] = fname
                    facts[f["id"]] = f
                elif isinstance(f, (list, dict)):
                    take(f, fname, depth + 1)
        elif isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, (list, dict)):
                    if isinstance(v, dict) and not isinstance(v.get("id"), str) and ("claim" in v or "scope" in v):
                        v = dict(v)
                        v["id"] = k
                        v["_file"] = fname
                        facts[k] = v
                    else:
                        take(v, fname, depth + 1)
    if os.path.isdir(d):
        for name in sorted(os.listdir(d)):
            if name.endswith(".json5") or name.endswith(".json"):
                try:
                    take(read_any(os.path.join(d, name)), name)
                except (OSError, ValueError):
                    continue
    return facts


def fact_category(f):
    name = f.get("_file", "")
    if name.startswith("glossary"):
        return "term"
    if name.startswith("business_rules"):
        return "business_rule"
    if f.get("layer") in ("rules", "invariants") or name.startswith("rules"):
        return "rule"
    return "fact"


def fact_text(f):
    for k in ("claim", "text", "rule", "statement", "definition", "description", "term", "canonical", "name"):
        if isinstance(f.get(k), str) and f[k].strip():
            return f[k].strip()
    return f.get("id", "")


def fact_scope(f):
    for k in ("scope", "scope_paths", "paths"):
        v = f.get(k)
        if isinstance(v, list):
            return [x for x in v if isinstance(x, str)]
    return [e["file"] for e in f.get("evidence") or [] if isinstance(e, dict) and isinstance(e.get("file"), str)]


def rewrite_pt_flags(argv, table=None, prog=None, bools=(), extra=None):
    """Normaliza as flags de `argv` para o nome canônico (en) pela tabela ÚNICA (nomes.json5), em silêncio: o português é o
    nome oficial (ajuda e mensagens), o inglês segue aceito por baixo. `table` ({pt: en}, opcional) acrescenta pares
    locais; `prog` prefixa o aviso; `bools` e `extra` ficam só pela assinatura antiga. Se o nome en também veio na linha,
    o en vale, o pt (com o valor) é descartado e UMA linha de aviso no stderr lista os pares (o único caso que avisa).
    Só casa o nome inteiro (`--no` não pega `--no-settings`)."""
    argv = list(argv)
    pares = dict(nomes.flags_pt_en())
    pares.update(table or {})
    bools = set(bools or ()) | set(nomes.flags_booleanas_pt())
    present = set(t.split("=", 1)[0] for t in argv if t.startswith("--"))
    out, i, conflitos = [], 0, []
    while i < len(argv):
        tok = argv[i]
        name, eq, val = tok.partition("=")
        en = pares.get(name) if tok.startswith("--") else None
        if en is None:
            out.append(tok)
            i += 1
            continue
        if en in present:
            if (name, en) not in conflitos:
                conflitos.append((name, en))
            i += 1 if (eq or name in bools or i + 1 >= len(argv)) else 2
            continue
        out.append(en + eq + val)
        i += 1
    if conflitos:
        sys.stderr.write("%s: aviso: %s\n" % (prog or "cs", "; ".join(
            "%s e %s dados juntos; vale %s, %s ignorado" % (pt, en, en, pt) for pt, en in conflitos)))
    return out


class _Escolhas(list):
    """`choices` que MOSTRA os nomes em português (ajuda, uso, erro) e ACEITA os dois (o `type` já devolve o canônico)."""

    def __init__(self, en_names, para_pt):
        super().__init__(para_pt.get(n, n) for n in en_names)
        self._en = list(en_names)
        self._pt = dict(para_pt)

    def __contains__(self, v):
        return list.__contains__(self, v) or v in self._en


class _MapaVisivel(dict):
    """Subcomandos que MOSTRAM o nome em português e aceitam os dois (o parse usa `_name_parser_map`, com o canônico)."""

    def __init__(self, parsers, para_pt):
        super().__init__((para_pt.get(n, n), p) for n, p in parsers.items())
        self._en = set(parsers)

    def __contains__(self, v):
        return dict.__contains__(self, v) or v in self._en


def localizar(ap, binario, ctx=None):
    """Apresenta o parser `ap` em português sem mudar o que o motor recebe: flags e subcomandos em pt aparecem na ajuda/uso/
    erros e são aceitos; os nomes em inglês seguem aceitos por baixo; `dest` e o valor devolvido (cmd, what, transition…)
    ficam no canônico (en). Tudo vem da tabela ÚNICA (nomes.json5). Devolve `ap`."""
    import argparse
    b = nomes.binario_en(binario) or binario
    if ctx is None:
        ap.prog = nomes.binario_pt(b) or ap.prog
    fl = nomes.flags_en_pt()
    t = nomes.tabela()
    if ctx is None:
        nivel = (t.get("subcomandos") or {}).get(b) or {}
    else:
        nivel = dict(((t.get("aninhados") or {}).get(b) or {}).get(ctx) or {})
        nivel.update(((t.get("valores") or {}).get(b) or {}).get(ctx) or {})
    para_en = {pt: en for en, pt in nivel.items()}
    for act in ap._actions:
        if act.option_strings:
            novas = []
            for o in act.option_strings:
                pt = fl.get(o)
                if pt:
                    ap._option_string_actions[pt] = act
                novas.append(pt or o)
            act.option_strings = novas
        elif isinstance(act, argparse._SubParsersAction):
            mapa = act._name_parser_map
            # o nome digitado (pt ou en) vira o canônico SÓ no 1º valor (os demais são argumentos do subcomando)
            act.__class__ = type("_SubParsersPt", (type(act),), {
                "__call__": lambda self, parser, namespace, values, option_string=None, _m=para_en, _o=type(act).__call__:
                    _o(self, parser, namespace, [_m.get(values[0], values[0])] + list(values[1:]), option_string)})
            act.choices = _MapaVisivel(mapa, nivel)
            for ca in act._choices_actions:
                nome = nivel.get(ca.dest, ca.dest)
                ca.dest = ca.metavar = nome
            vistos = set()
            for en_name, sp in mapa.items():
                if id(sp) in vistos:
                    continue
                vistos.add(id(sp))
                sp.prog = "%s %s" % (ap.prog, nivel.get(en_name, en_name))
                localizar(sp, b, ctx=en_name)
        elif act.choices is not None and not isinstance(act.choices, _Escolhas):
            act.type = lambda v, _m=para_en: _m.get(v, v)
            act.choices = _Escolhas(list(act.choices), nivel)
    return ap


def en_metavars(parser):
    """O metavar de cada opção que recebe valor segue o nome en da flag (e não o `dest` interno, que ainda é pt)."""
    import argparse
    for act in parser._actions:
        if isinstance(act, argparse._SubParsersAction):
            for sp in act.choices.values():
                en_metavars(sp)
        elif act.option_strings and act.nargs != 0 and act.metavar is None and not act.choices:
            act.metavar = act.option_strings[0].lstrip("-").upper().replace("-", "_")
    return parser
