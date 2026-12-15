"""ORÁCULO campanha-iter35 (0.21.0) — árvore canônica do harness no alvo: o rastro da fábrica sai do repositório
(D-92, B-112, B-123) + conferência do instalado alinhada ao pacote (B-130, D-101).

Mapa CA → teste e critérios em ESPEC.md (mesma pasta). Tudo pela CLI REAL da skill sob teste (`scripts/cs.py
--target <alvo> init|harness|emit|probes|panel|interview|team|sanitize|report|upgrade|verify`) e pelos comandos
INSTALADOS no alvo (`.swarm/motor/comandos/cs-*`). CA-09 pelos tools do harness de desenvolvimento
(`.claude/tools/instalar.sh --check`, `package_validar.py --json`, `publicar_regras.py`) sobre árvores sintéticas.
Nenhum módulo do produto é importado no processo do teste (a fixture do alvo roda num subprocesso).

Pasta da fábrica: todo subprocesso recebe `CS_FABRICA_DIR=<tmp>/fabrica` e `HOME=<tmp>/home` (o HOME real nunca é
tocado). A pasta de um alvo é `<CS_FABRICA_DIR>/<basename do caminho real do alvo>-<hash>`; o oráculo NÃO fixa o
algoritmo do hash: localiza por `<basename>-*` (sufixo sem `-`). Os alvos têm basenames únicos (menos no CA-08,
que testa justamente o mesmo nome em caminhos diferentes).

D = defeito (falha no HEAD por ASSERÇÃO, nunca ERROR; passa com a entrega). R = controle (passa no HEAD e depois;
nome com `controle`). Skill sob teste: $CS_SKILL_DIR, senão a raiz deste projeto (`../../..`). Alvo ANTIGO (layout
0.19.x): skill de $CS_OLD_SKILL_DIR, senão `git archive c438bc0` (0.19.1) com cwd = RAIZ do projeto. Temporários:
$CS_ORACLE_TMP, senão o TMPDIR (apagados no fim; CS_ORACLE_KEEP=1 mantém). Pessoa nos fixtures: Ana. Python 3.9+,
unittest, só stdlib. Rodar (desta pasta): python3 -m unittest -v test_iter35
"""
import hashlib
import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.realpath(os.path.join(HERE, "..", "..", ".."))
SKILL = os.path.realpath(os.environ.get("CS_SKILL_DIR") or PROJECT)
OLD_COMMIT = "c438bc0"            # skill 0.19.1 real (iter33 entregue): layout 0.19.x = layout 0.20.0
OLD_VERSION = (0, 19)
SD = ".swarm"
GIT_ENV = {"GIT_AUTHOR_NAME": "Ana", "GIT_AUTHOR_EMAIL": "ana@x", "GIT_COMMITTER_NAME": "Ana",
           "GIT_COMMITTER_EMAIL": "ana@x"}
AG = "dev-billing"

# árvore canônica D-92 (relativo a .swarm/); `.gitignore` interno tolerado (não é zona; sanitize/upgrade o gravam)
TOP_OK = ("motor", ".engine", "projeto", "trabalho", ".gitignore")
PROJETO_OK = ("time.json5", "execucao.json5", "fatos", "conhecimento", "aprovacoes")
TRABALHO_OK = ("backlog", "estado", "arquivo", "memoria", "sessao", "eventos.jsonl", "INDICE.md")
REQUIRED = ("motor", "projeto/time.json5", "projeto/execucao.json5", "projeto/fatos", "trabalho/eventos.jsonl")
# o que sai do alvo (CA-01/CA-02/CA-04)
GONE = ("regeneracao", "fonte", "docs", "trabalho/temporario", "trabalho/copias", "sanitize.json5", "LEIA-ME.md")
# gates que passam no HEAD num alvo sintético completo (medido: verify em alvo claude-code da fixture + épico):
# G1 G2 G4 G5 G8 G16 reprovam por fábrica incompleta (sem scan/sondas/etapas) — antes e depois da entrega.
VERIFY_PASS_BASE = ("G3", "G6", "G7", "G9", "G10", "G11", "G12", "G13", "G14", "G15")
QUERIES = ("zebrainventario", "zebragrafo", "src billing money", "python produto", "Nenhum float")
INV_FACT = {"id": "inv.zebrainventario", "claim": "Zebrainventario: oito arquivos python de produto em src",
            "evidence": [{"file": "src/billing/total.py", "line": 1}]}
GRAPH_FACT = {"id": "graph.zebragrafo", "claim": "Zebragrafo: src/billing/money.py é o nó mais central",
              "evidence": [{"file": "src/billing/money.py", "line": 1}]}
EMPTY_REVIEW = {"afirmacoes_sem_evidencia": [], "conflitos_com_meu_territorio": [], "regras_cross_cutting_faltando": []}
DATE_RX = re.compile(r"\d{4}-\d{2}-\d{2}")

_TMP = {}
_N = [0]


# ================================================================================================ infraestrutura
def _base_tmp():
    if "base" not in _TMP:
        _TMP["base"] = os.path.realpath(tempfile.mkdtemp(prefix="oraculo-iter35-",
                                                         dir=os.environ.get("CS_ORACLE_TMP") or None))
        os.makedirs(os.path.join(_TMP["base"], "home"))
        os.makedirs(os.path.join(_TMP["base"], "fabrica"))
    return _TMP["base"]


def FAB():
    return os.path.join(_base_tmp(), "fabrica")


def HOME_T():
    return os.path.join(_base_tmp(), "home")


def tearDownModule():
    if "base" in _TMP and not os.environ.get("CS_ORACLE_KEEP"):
        for dp, dns, fns in os.walk(_TMP["base"]):
            for n in dns:
                try:
                    os.chmod(os.path.join(dp, n), 0o755)
                except OSError:
                    pass
        shutil.rmtree(_TMP["base"], ignore_errors=True)


def _env(extra=None):
    e = dict(os.environ)
    for k in list(e):
        if k.startswith("CS_") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR":
            e.pop(k, None)
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e.update(GIT_ENV)
    e.update({"GIT_CONFIG_COUNT": "2", "GIT_CONFIG_KEY_0": "gc.auto", "GIT_CONFIG_VALUE_0": "0",
              "GIT_CONFIG_KEY_1": "maintenance.auto", "GIT_CONFIG_VALUE_1": "false",
              "CS_FABRICA_DIR": FAB(), "HOME": HOME_T()})
    for k, v in (extra or {}).items():
        if v is None:
            e.pop(k, None)
        else:
            e[k] = v
    return e


def run(argv, cwd, timeout=900, extra=None):
    try:
        p = subprocess.run(argv, cwd=cwd, env=_env(extra), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=timeout)
    except OSError as ex:
        return 127, "", "não executou %s: %s" % (argv[0], ex)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def git(root, *args):
    code, out, err = run(["git", "-C", root] + list(args), root)
    if code != 0:
        raise AssertionError("git %s: %s%s" % (" ".join(args), out, err))
    return out


def commit(root, msg):
    git(root, "add", "-A")
    git(root, "commit", "-q", "--no-verify", "--allow-empty", "-m", msg)


def cs(skill, target, *args, extra=None):
    return run([sys.executable, os.path.join(skill, "scripts", "cs.py"), "--target", target] + list(args), target,
               extra=extra)


def cs_ok(skill, target, *args, extra=None):
    code, out, err = cs(skill, target, *args, extra=extra)
    if code != 0:
        raise AssertionError("cs.py %s → %d\n%s\n%s" % (" ".join(args), code, out[-2500:], err[-2500:]))
    return out


def cmd(root, name, *args):
    p = os.path.join(root, SD, "motor", "comandos", name)
    if not os.path.isfile(p):
        return 127, "", "%s ausente" % p
    return run(["sh", p] + list(args), root)


def read_text(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write(root, rel, txt, mode="w"):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, mode, encoding="utf-8") as f:
        f.write(txt)
    return p


def vtuple(v):
    return tuple(int(x) for x in str(v).strip().split("."))


def j5(txt):
    """JSON5 do produto (comentários, chaves sem aspas, vírgula final) → objeto."""
    out, i, n, s = [], 0, len(txt), None
    while i < n:
        c = txt[i]
        if s:
            out.append(c)
            if c == "\\":
                out.append(txt[i + 1])
                i += 2
                continue
            if c == s:
                s = None
        elif c in "\"'":
            s = c
            out.append(c)
        elif txt.startswith("//", i):
            while i < n and txt[i] != "\n":
                i += 1
            continue
        elif txt.startswith("/*", i):
            i = txt.index("*/", i) + 2
            continue
        else:
            out.append(c)
        i += 1
    t = "".join(out)
    t = re.sub(r"([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:", r'\1"\2":', t)
    t = re.sub(r",(\s*[}\]])", r"\1", t)
    return json.loads(t)


def j5_file(path):
    return j5(read_text(path))


def snapshot(root, skip=(".git",)):
    got = {}
    for dp, dns, fns in os.walk(root):
        rel_dp = os.path.relpath(dp, root)
        dns[:] = [d for d in dns if not (rel_dp == "." and d in skip) and d != "__pycache__"]
        for d in list(dns):
            if os.path.islink(os.path.join(dp, d)):
                got[os.path.relpath(os.path.join(dp, d), root)] = "link:" + os.readlink(os.path.join(dp, d))
        for fn in fns:
            p = os.path.join(dp, fn)
            r = os.path.relpath(p, root)
            if os.path.islink(p):
                got[r] = "link:" + os.readlink(p)
            else:
                got[r] = hashlib.sha256(read_bytes(p)).hexdigest()
    return got


def snap_diff(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def clone(src, tag):
    _N[0] += 1
    dst = os.path.join(_base_tmp(), "t%d-%s" % (_N[0], tag))
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, symlinks=True)
    return dst


def all_files(root):
    out = []
    if not os.path.isdir(root):
        return out
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in (".git", "__pycache__")]
        for fn in fns:
            out.append(os.path.join(dp, fn))
    return sorted(out)


def shas_under(root):
    got = set()
    for p in all_files(root):
        if not os.path.islink(p):
            got.add(hashlib.sha256(read_bytes(p)).hexdigest())
    return got


# ---------------------------------------------------------------- árvore canônica e pasta da fábrica
def swarm_entries(root):
    sp = os.path.join(root, SD)
    out = []
    for dp, dns, fns in os.walk(sp):
        dns[:] = [d for d in dns if d != "__pycache__"]
        for n in dns + fns:
            out.append(os.path.relpath(os.path.join(dp, n), sp).replace(os.sep, "/"))
    return sorted(out)


def canon_problems(root, codex=False):
    """Caminhos sob .swarm/ fora da árvore D-92 (agrupados nos 2 primeiros segmentos) + obrigatórios ausentes."""
    probs = set()
    sp = os.path.join(root, SD)
    if not os.path.isdir(sp):
        return ["%s/ ausente" % SD]
    for rel in swarm_entries(root):
        parts = rel.split("/")
        if parts[0] not in TOP_OK:
            probs.add("fora da árvore: %s/%s" % (SD, parts[0]))
        elif parts[0] == "projeto" and len(parts) > 1 and parts[1] not in PROJETO_OK + (("contexto",) if codex
                                                                                        else ()):
            probs.add("fora da árvore: %s/projeto/%s" % (SD, parts[1]))
        elif parts[0] == "trabalho" and len(parts) > 1 and parts[1] not in TRABALHO_OK:
            probs.add("fora da árvore: %s/trabalho/%s" % (SD, parts[1]))
    for r in REQUIRED:
        if not os.path.exists(os.path.join(sp, r)):
            probs.add("obrigatório ausente: %s/%s" % (SD, r))
    return sorted(probs)


def gone_present(root):
    return [g for g in GONE if os.path.lexists(os.path.join(root, SD, g))]


def fab_dirs(root, fab=None):
    """Pastas da fábrica de `root` em `fab` (default CS_FABRICA_DIR do oráculo): `<basename real>-<sufixo sem ->`."""
    fab = fab or FAB()
    base = os.path.basename(os.path.realpath(root))
    if not os.path.isdir(fab):
        return []
    return sorted(os.path.join(fab, d) for d in os.listdir(fab)
                  if d.startswith(base + "-") and d[len(base) + 1:] and "-" not in d[len(base) + 1:])


def fab_dir(test, root, fab=None):
    got = fab_dirs(root, fab)
    test.assertEqual(len(got), 1, "pasta da fábrica de %s: esperada 1 em %s/%s-*, achadas %r (conteúdo de %s: %r)"
                     % (os.path.basename(root), fab or FAB(), os.path.basename(os.path.realpath(root)),
                        [os.path.basename(g) for g in got], fab or FAB(),
                        sorted(os.listdir(fab or FAB()))[:20] if os.path.isdir(fab or FAB()) else None))
    return got[0]


def find_named(root, name):
    return [p for p in all_files(root) if os.path.basename(p) == name]


def find_text(root, *needles):
    got = []
    for p in all_files(root):
        if os.path.islink(p):
            continue
        t = read_text(p)
        if all(n in t for n in needles):
            got.append(p)
    return got


# ---------------------------------------------------------------- alvos
def old_skill():
    if "old" in _TMP:
        return _TMP["old"]
    d = os.environ.get("CS_OLD_SKILL_DIR")
    if not d:
        d = os.path.join(_base_tmp(), "skill-antiga")
        p = subprocess.run(["git", "archive", "--format=tar", OLD_COMMIT], cwd=PROJECT, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300)
        if p.returncode != 0 or not p.stdout:
            raise AssertionError("git archive %s falhou: %s — defina $CS_OLD_SKILL_DIR"
                                 % (OLD_COMMIT, p.stderr.decode("utf-8", "replace")))
        os.makedirs(d)
        with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tf:
            if hasattr(tarfile, "data_filter"):
                tf.extractall(d, filter="data")
            else:
                tf.extractall(d)
    v = vtuple(read_text(os.path.join(d, "VERSION")))
    if v[:2] != OLD_VERSION:
        raise AssertionError("skill antiga em %s tem VERSION %s; esperado 0.19.x" % (d, ".".join(map(str, v))))
    _TMP["old"] = os.path.realpath(d)
    return _TMP["old"]


def fixture_repo(skill, dest):
    """repositório da Ana: fixture do emit da `skill` (team + facts + knowledge + produto), num subprocesso."""
    code = ("import sys; sys.dont_write_bytecode=True; sys.path.insert(0, %r); sys.path.insert(0, %r);"
            "import fixture; print(fixture.make_repo())"
            % (os.path.join(skill, "scripts"), os.path.join(skill, "scripts", "emit", "tests")))
    rc, out, err = run([sys.executable, "-c", code], _base_tmp())
    if rc != 0 or not out.strip():
        raise AssertionError("fixture do emit (%s): %s%s" % (skill, out[-1500:], err[-1500:]))
    shutil.rmtree(dest, ignore_errors=True)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.move(out.strip().splitlines()[-1], dest)
    return os.path.realpath(dest)


def build(skill, key, platforms="claude-code", dest=None):
    """alvo da Ana: fixture + git + `init` + `harness install --include-emitted --git-hook` + `emit` + commit."""
    if key in _TMP:
        return _TMP[key]
    dest = fixture_repo(skill, dest or os.path.join(_base_tmp(), "alvo-" + key))
    git(dest, "init", "-q")
    commit(dest, "produto da Ana")
    cs_ok(skill, dest, "init", "--platforms", platforms)
    adapters = ",".join(p for p in platforms.split(",") if p != "claude-code")
    cs_ok(skill, dest, "harness", "install", "--include-emitted", "--git-hook",
          *(["--platforms", adapters] if adapters else []))
    cs_ok(skill, dest, "emit", "--include-emitted", "--platforms", platforms)
    commit(dest, "gerado pela skill")
    _TMP[key] = dest
    return dest


def base_claude():
    return build(SKILL, "claude")


def factory_trace(skill, root):
    """Rastro da fábrica pela CLI: sondas, entrevista, painel, validação do time, sanitize, relatório."""
    r = {}
    cs_ok(skill, root, "probes", "generate")
    cs_ok(skill, root, "interview", "ask", "--id", "q1", "--question", "Qual-o-prazo-do-boleto")
    cs_ok(skill, root, "interview", "record", "--id", "q1", "--answer", "tres-dias-uteis", "--by", "Ana")
    cs_ok(skill, root, "panel", "plan")
    r["team_validate"] = cs(skill, root, "team", "validate")   # exit 1 esperado (fixture): grava a validação
    cs_ok(skill, root, "sanitize", "--apply")
    cs_ok(skill, root, "report")
    return r


def find_plan(test, *roots):
    for root in roots:
        for p in find_named(root, "plan.json5"):
            try:
                d = j5_file(p)
            except ValueError:
                continue
            if isinstance(d, dict) and isinstance(d.get("agents"), dict):
                return d
    test.fail("plan.json5 do painel não achado em %r" % (roots,))


def find_bank(test, *roots):
    for root in roots:
        got = find_named(root, "bank.json5")
        if got:
            return got[0]
    test.fail("bank.json5 (sondas) não achado em %r" % (roots,))


def fab_or_alvo(root):
    """Onde procurar rastro: pastas da fábrica do alvo + a .swarm/ (para o teste localizar no HEAD também)."""
    return fab_dirs(root) + [os.path.join(root, SD)]


def full_factory():
    """CA-02: alvo claude-code + fábrica completa pela CLI (sondas, exame, painel, entrevista, validação do time,
    sanitize, relatório, backup do settings). Rodado UMA vez; os testes só leem."""
    if "full" in _TMP:
        return _TMP["full"]
    root = clone(base_claude(), "fabrica")
    commit(root, "clone")
    t = unittest.TestCase()
    r = {"root": root, "aprov_before": snapshot(os.path.join(root, SD, "projeto", "aprovacoes"))}
    # o clone é outro caminho real (outra pasta da fábrica): o emit roda de novo aqui para gravar o manifesto
    cs_ok(SKILL, root, "emit", "--include-emitted", "--platforms", "claude-code")
    r.update(factory_trace(SKILL, root))
    # exame: --out no local que HOJE é o recomendado (dentro do alvo) e --out fora do alvo
    r["exam_in"] = cs(SKILL, root, "probes", "exam-pack", AG, "--out",
                      os.path.join(root, SD, "trabalho", "temporario", "exam", AG))
    r["exam_in_tmp"] = os.path.lexists(os.path.join(root, SD, "trabalho", "temporario"))
    bank = find_bank(t, *fab_or_alvo(root))
    probes = [p for p in j5_file(bank)["probes"] if p["agent"] == AG]
    os.makedirs(os.path.join(os.path.dirname(bank), "exams"), exist_ok=True)
    with open(os.path.join(os.path.dirname(bank), "exams", "%s.answers.json5" % AG), "w") as fh:
        json.dump([{"id": p["id"], "answer": "não sei", "evidence": []} for p in probes], fh)
    r["check"] = cs(SKILL, root, "probes", "check", AG)
    plan = find_plan(t, *fab_or_alvo(root))
    revdir = os.path.join(_base_tmp(), "revisoes-fabrica")
    os.makedirs(revdir, exist_ok=True)
    for agent, v in sorted(plan["agents"].items()):
        for rv in v["reviewers"]:
            p = os.path.join(revdir, "%s-%s.json5" % (agent, rv["name"]))
            with open(p, "w") as fh:
                json.dump(EMPTY_REVIEW, fh)
            cs_ok(SKILL, root, "panel", "record", agent, "--revisor", rv["name"], "--file", p)
    cs_ok(SKILL, root, "panel", "consolidate")
    # backup do runtime: o install refaz os hooks que a Ana tirou do settings.json
    sp = os.path.join(root, ".claude", "settings.json")
    d = json.loads(read_text(sp))
    d.pop("hooks", None)
    d["ana"] = "configuracao da Ana"
    with open(sp, "w") as fh:
        json.dump(d, fh)
    cs_ok(SKILL, root, "harness", "install", "--include-emitted")
    cs_ok(SKILL, root, "stage", "load", "init")
    _TMP["full"] = r
    return r


def old_target():
    """alvo no layout 0.19.x gerado pela skill ANTIGA com o rastro da fábrica dentro + trabalho da Ana (épico,
    lição, sessão, aprovação do roster) + fatos no inventário e no grafo (para a busca da memória); commitado."""
    if "old-target" in _TMP:
        return _TMP["old-target"]
    old = old_skill()
    root = build(old, "antigo")
    factory_trace(old, root)
    for rel, fact in (("regeneracao/inventario.json5", INV_FACT), ("regeneracao/grafo.json5", GRAPH_FACT)):
        p = os.path.join(root, SD, rel)
        d = j5_file(p)
        d.setdefault("facts", []).append(fact)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("// fixture + fato da Ana\n" + json.dumps(d, ensure_ascii=False))
    for argv in (["cs-estado", "criar", "epico", "--titulo", "Epico da Ana", "--objetivo", "cobrar certo"],
                 ["cs-memoria", "registrar-licao", "--agent", AG, "--errado", "usou float zebrafrete",
                  "--certo", "centavos int", "--porque", "a Ana achou o arredondamento"],
                 ["cs-sessao", "salvar", "--feito", "rastro da fabrica", "--proximo", "upgrade"]):
        rc, out, err = cmd(root, *argv)
        if rc != 0:
            raise AssertionError("alvo antigo: %s → %d %s%s" % (" ".join(argv), rc, out[-800:], err[-800:]))
    write(root, SD + "/projeto/aprovacoes/team-approvals.jsonl", json.dumps(
        {"ts": "2026-01-01T00:00:00Z", "by": "Ana", "note": "roster da Ana", "roster_sha256": "0" * 64,
         "agents": ["dev-billing", "dev-web", "qa", "revisor"], "approval": "human"}, ensure_ascii=False) + "\n")
    commit(root, "trabalho da Ana")
    _TMP["old-target"] = root
    return root


TRACE_FILES = ("regeneracao/sondas/bank.json5", "regeneracao/painel/plan.json5", "regeneracao/entrevista.jsonl",
               "regeneracao/report.md", "regeneracao/manifesto-emit.json5", "sanitize.json5")
PRESERVE_SKIP = ("motor/", ".engine/", "projeto/execucao.json5", "regeneracao/", "fonte/", "docs/", "LEIA-ME.md",
                 "sanitize.json5", "trabalho/temporario/", "trabalho/copias/", ".gitignore")


def preserved_subset(snap):
    out = {}
    for k, v in snap.items():
        if not k.startswith(SD + "/"):
            continue
        rel = k[len(SD) + 1:]
        if any(rel == s or rel.startswith(s) for s in PRESERVE_SKIP):
            continue
        out[rel] = v
    return out


def upgraded():
    """alvo antigo → `upgrade --apply --include-emitted` pela skill sob teste, e de novo (idempotência)."""
    if "upg" in _TMP:
        return _TMP["upg"]
    src = old_target()
    root = clone(src, "upgrade")
    r = {"src": src, "root": root, "snap0": snapshot(root)}
    r["apply"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
    r["snap1"] = snapshot(root)
    r["fab1"] = {d: snapshot(d) for d in fab_dirs(root)}
    r["apply2"] = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
    r["snap2"] = snapshot(root)
    r["fab2"] = {d: snapshot(d) for d in fab_dirs(root)}
    _TMP["upg"] = r
    return r


def memory_results(root, q):
    rc, out, err = cmd(root, "cs-memoria", "buscar", "--json", "-k", "8", q)
    if rc != 0:
        raise AssertionError("cs-memoria buscar %r → %d %s%s" % (q, rc, out[-600:], err[-600:]))
    i = out.find("{")
    return json.loads(out[i:])["results"]


def gates_of(out):
    return {m.group(1): m.group(2) == "ok" for m in re.finditer(r"^(G\d+)\s+(ok|FALHA)\b", out, re.M)}


def outside_files(root):
    """Arquivos fora de .swarm/ e .git/ que não são o produto da fixture (src/, tests/)."""
    out = set()
    for p in all_files(root):
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        if rel.split("/")[0] in (SD, "src", "tests"):
            continue
        out.add(rel)
    return out


class Base(unittest.TestCase):
    maxDiff = None

    def no_problems(self, probs, label):
        self.assertEqual(probs, [], "%s — %d problema(s):\n  %s" % (label, len(probs), "\n  ".join(probs[:40])))


# ================================================================================================ calibração (R)
class TestCalibracao(Base):
    """Os verificadores do oráculo reprovam a saída vazia/errada e aprovam a saída boa conhecida."""

    def test_controle_arvore_vazia_reprova(self):
        root = tempfile.mkdtemp(dir=_base_tmp())
        self.assertTrue(canon_problems(root), "alvo sem .swarm/ passou na árvore canônica (vácuo)")
        os.makedirs(os.path.join(root, SD))
        self.assertTrue(canon_problems(root), ".swarm/ vazia passou (obrigatórios não conferidos)")

    def test_controle_arvore_boa_conhecida_passa_e_lixo_reprova(self):
        root = tempfile.mkdtemp(dir=_base_tmp())
        for rel in ("motor/harness/guard.py", ".engine/projection.json", "projeto/time.json5",
                    "projeto/execucao.json5", "projeto/fatos/rules.json5", "projeto/conhecimento/inventario.json5",
                    "projeto/aprovacoes/acceptance.json5", "trabalho/eventos.jsonl", "trabalho/INDICE.md",
                    "trabalho/memoria/agents/x.json5", "trabalho/sessao/s.md", "trabalho/backlog/e.json",
                    "trabalho/estado/board.json5", "trabalho/arquivo/a.json", ".gitignore"):
            write(root, SD + "/" + rel, "x\n")
        self.no_problems(canon_problems(root), "árvore canônica sintética")
        for bad in ("regeneracao/sondas/bank.json5", "fonte/agentes/a.md", "LEIA-ME.md", "trabalho/temporario/x",
                    "projeto/contexto/a.md", "docs/brief-schema.json5", "sanitize.json5"):
            r2 = clone(root, "calib")
            write(r2, SD + "/" + bad, "x\n")
            self.assertTrue(canon_problems(r2), "lixo %s não reprovou" % bad)
            self.assertTrue(gone_present(r2) or bad.startswith("projeto/contexto"), bad)
        r3 = clone(root, "calib-codex")
        write(r3, SD + "/projeto/contexto/dev-billing.md", "x\n")
        self.no_problems(canon_problems(r3, codex=True), "projeto/contexto com Codex escolhido")

    def test_controle_pasta_da_fabrica_localizada_por_nome(self):
        fab = tempfile.mkdtemp(dir=_base_tmp())
        alvo = os.path.join(_base_tmp(), "calib-alvo")
        os.makedirs(alvo, exist_ok=True)
        self.assertEqual(fab_dirs(alvo, fab), [], "pasta vazia achou pasta da fábrica")
        for n in ("calib-alvo-1a2b3c", "calib-alvo-x-9f", "calib-alvox-77", "outro-alvo-55"):
            os.makedirs(os.path.join(fab, n))
        self.assertEqual([os.path.basename(d) for d in fab_dirs(alvo, fab)], ["calib-alvo-1a2b3c"])


# ================================================================================================ CA-01
class TestCA01(Base):
    def test_ca01_alvo_novo_so_com_a_arvore_canonica(self):
        self.no_problems(canon_problems(base_claude()), "alvo novo (init + harness install + emit, claude-code)")

    def test_ca01_zonas_que_saem_nao_existem(self):
        self.assertEqual(gone_present(base_claude()), [], "zonas fora da D-92 no alvo novo")

    def test_ca01_brief_schema_no_motor(self):
        root = base_claude()
        self.assertTrue(os.path.isfile(os.path.join(root, SD, "motor", "harness", "brief-schema.json5")),
                        "brief-schema.json5 não está em .swarm/motor/harness/ (F4)")

    def test_ca01_controle_obrigatorios_presentes(self):
        root = base_claude()
        miss = [r for r in REQUIRED if not os.path.exists(os.path.join(root, SD, r))]
        self.assertEqual(miss, [], "o alvo novo perdeu parte da árvore canônica")


# ================================================================================================ CA-02
def trace_missing(d):
    """O rastro da fábrica completa que falta em `d` (calibrado: no HEAD, `<alvo>/.swarm` não falta nada)."""
    miss = []
    for name in ("bank.json5", "plan.json5", "sanitize.json5", "report.md"):
        if not find_named(d, name):
            miss.append(name)
    if not [p for p in all_files(d) if os.path.basename(p).startswith("settings.json.bak-")]:
        miss.append("backup settings.json.bak-*")
    if not find_text(d, "Qual-o-prazo-do-boleto"):
        miss.append("entrevista (q1)")
    if not find_text(d, ".claude/agents/%s.md" % AG, "sha256"):
        miss.append("manifesto do emit")
    if len(find_named(d, "%s.json5" % AG)) < 2:
        miss.append("relatório do exame e consolidado do painel de %s" % AG)
    if not find_text(d, '"event"', '"init"'):
        miss.append("ledger das etapas")
    return miss


class TestCA02(Base):
    def test_ca02_nada_do_rastro_no_alvo(self):
        r = full_factory()
        self.assertEqual(gone_present(r["root"]), [], "rastro da fábrica dentro do alvo")
        self.no_problems(canon_problems(r["root"]), "alvo depois da fábrica completa")

    def test_ca02_rastro_na_pasta_da_fabrica(self):
        r = full_factory()
        fab = fab_dir(self, r["root"])
        self.assertEqual(trace_missing(fab), [], "faltam na pasta da fábrica %s" % fab)

    def test_ca02_copia_do_exame_nunca_no_alvo(self):
        r = full_factory()
        self.assertFalse(r["exam_in_tmp"], "exam-pack --out <alvo>/.swarm/trabalho/temporario/... gravou a cópia do "
                                           "exame dentro do alvo (rc %d)" % r["exam_in"][0])
        fab = fab_dir(self, r["root"])
        out = os.path.join(fab, "exame-oraculo", AG)
        rc, o, e = cs(SKILL, r["root"], "probes", "exam-pack", AG, "--out", out)
        self.assertEqual(rc, 0, "exam-pack --out na pasta da fábrica: %s%s" % (o[-800:], e[-800:]))
        self.assertTrue(os.path.isdir(os.path.join(out, "repo", "src")), "cópia do exame ausente em %s" % out)
        self.assertFalse(os.path.lexists(os.path.join(r["root"], SD, "trabalho", "temporario")))

    def test_ca02_veredito_curto_do_exame_e_do_painel_em_aprovacoes(self):
        r = full_factory()
        ad = os.path.join(r["root"], SD, "projeto", "aprovacoes")
        txt = "\n".join(read_text(p) for p in all_files(ad) if os.path.basename(p) != "acceptance.json5")
        self.assertIn(AG, txt, "projeto/aprovacoes/ sem veredito de %s (arquivos: %r)"
                      % (AG, [os.path.relpath(p, ad) for p in all_files(ad)]))
        self.assertRegex(txt, DATE_RX, "veredito sem data")
        self.assertRegex(txt.lower(), r"exam|sonda|probe", "veredito do exame ausente")
        self.assertRegex(txt.lower(), r"painel|panel", "veredito do painel ausente")

    def test_ca02_controle_fabrica_rodou(self):
        r = full_factory()
        self.assertIn(r["check"][0], (0, 1), "probes check: %s%s" % (r["check"][1][-800:], r["check"][2][-800:]))


# ================================================================================================ CA-03
def memory_before_after():
    if "mem" in _TMP:
        return _TMP["mem"]
    before_root = clone(old_target(), "mem-antes")
    before = {q: memory_results(before_root, q) for q in QUERIES}
    after_root = clone(upgraded()["root"], "mem-depois")
    after = {q: memory_results(after_root, q) for q in QUERIES}
    _TMP["mem"] = (before, after, after_root)
    return _TMP["mem"]


def _key(results):
    return [(x.get("id"), x.get("kind"), x.get("text")) for x in results]


class TestCA03(Base):
    def test_ca03_mesmos_resultados_na_mesma_ordem(self):
        before, after, _ = memory_before_after()
        self.assertEqual(upgraded()["apply"][0], 0, "upgrade: %s" % upgraded()["apply"][1][-1500:])
        for q in QUERIES:
            self.assertEqual(_key(after[q]), _key(before[q]), "cs-memoria buscar %r mudou depois do upgrade" % q)

    def test_ca03_inventario_e_grafo_lidos_de_projeto_conhecimento(self):
        _, after, _ = memory_before_after()
        src = {}
        for q in ("zebrainventario", "zebragrafo"):
            for x in after[q]:
                src[x["id"]] = x.get("src", "")
        for fid in (INV_FACT["id"], GRAPH_FACT["id"]):
            self.assertIn(fid, src, "fato %s sumiu da busca" % fid)
            self.assertTrue(src[fid].startswith(SD + "/projeto/conhecimento/"),
                            "%s lido de %r (esperado .swarm/projeto/conhecimento/)" % (fid, src[fid]))

    def test_ca03_controle_busca_antes_acha_inventario_e_grafo(self):
        before, _, _ = memory_before_after()
        self.assertIn(INV_FACT["id"], [x["id"] for x in before["zebrainventario"]])
        self.assertIn(GRAPH_FACT["id"], [x["id"] for x in before["zebragrafo"]])
        self.assertTrue(any(before[q] for q in QUERIES[2:]), "consultas sem resultado: comparação vazia")


# ================================================================================================ CA-04
class TestCA04(Base):
    def test_ca04_upgrade_exit_0_e_arvore_canonica(self):
        u = upgraded()
        self.assertEqual(u["apply"][0], 0, "upgrade --apply: %s%s" % (u["apply"][1][-2000:], u["apply"][2][-800:]))
        self.no_problems(canon_problems(u["root"]), "alvo 0.19.x depois do upgrade")

    def test_ca04_rastro_movido_para_a_fabrica_com_backup(self):
        u = upgraded()
        fab = fab_dir(self, u["root"])
        have = shas_under(fab)
        miss = [rel for rel in TRACE_FILES if u["snap0"].get(SD + "/" + rel) not in have]
        self.assertEqual(miss, [], "rastro não levado (byte a byte) para %s" % fab)
        for rel in ("projeto/time.json5", "regeneracao/inventario.json5"):
            self.assertIn(u["snap0"][SD + "/" + rel], have, "sem backup de .swarm/%s na pasta da fábrica" % rel)

    def test_ca04_inventario_e_grafo_em_projeto_conhecimento(self):
        u = upgraded()
        kd = os.path.join(u["root"], SD, "projeto", "conhecimento")
        layers = {}
        for p in all_files(kd):
            try:
                d = j5_file(p)
            except (ValueError, IndexError):
                continue
            if isinstance(d, dict) and d.get("layer") in ("inventory", "graph"):
                layers[d["layer"]] = d
        for layer, rel in (("inventory", "regeneracao/inventario.json5"), ("graph", "regeneracao/grafo.json5")):
            old = j5_file(os.path.join(u["src"], SD, rel))
            self.assertIn(layer, layers, "camada %s ausente em .swarm/projeto/conhecimento/" % layer)
            self.assertEqual(layers[layer], old, "camada %s mudou de conteúdo ao mudar de lugar" % layer)

    def test_ca04_controle_preservados_byte_a_byte(self):
        u = upgraded()
        a, b = preserved_subset(u["snap0"]), preserved_subset(u["snap1"])
        for pre in ("trabalho/memoria/", "trabalho/sessao/", "projeto/fatos/", "projeto/aprovacoes/",
                    "trabalho/backlog/", "projeto/time.json5"):
            self.assertTrue([k for k in a if k.startswith(pre)], "anti-vácuo: alvo antigo sem %s" % pre)
        changed = [k for k in a if a[k] != b.get(k)]
        self.assertEqual(changed, [], "o upgrade mudou o que é do dono (byte a byte)")

    def test_ca04_segundo_upgrade_nao_muda_nada(self):
        u = upgraded()
        self.assertEqual(u["apply2"][0], 0, u["apply2"][1][-1500:])
        self.assertEqual(snap_diff(u["snap1"], u["snap2"]), [], "segundo upgrade mudou o alvo")
        self.assertEqual(u["fab1"], u["fab2"], "segundo upgrade mudou a pasta da fábrica")
        self.assertTrue(u["fab1"], "nenhuma pasta da fábrica depois do upgrade")

    def test_ca04_alvo_podado_a_mao_nao_recria(self):
        root = clone(old_target(), "podado")
        for g in GONE:
            p = os.path.join(root, SD, g)
            if os.path.isdir(p) and not os.path.islink(p):
                shutil.rmtree(p)
            elif os.path.lexists(p):
                os.remove(p)
        commit(root, "Ana podou a .swarm à mão")
        rc, out, err = cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        self.assertEqual(rc, 0, "upgrade sobre alvo podado: %s%s" % (out[-2000:], err[-800:]))
        self.assertEqual(gone_present(root), [], "o upgrade recriou o que a Ana apagou")
        self.no_problems(canon_problems(root), "alvo podado depois do upgrade")

    def test_ca04_controle_swarm_de_outra_ferramenta_fica(self):
        root = clone(old_target(), "alheio")
        p = write(root, SD + "/outra-ferramenta/plano.md", "plano da outra ferramenta\n")
        commit(root, "outra ferramenta")
        before = read_bytes(p)
        cs(SKILL, root, "upgrade", "--apply", "--include-emitted")
        self.assertTrue(os.path.isfile(p), "o upgrade moveu/apagou .swarm/outra-ferramenta/ (não é desta skill)")
        self.assertEqual(read_bytes(p), before)


# ================================================================================================ CA-05
def runtime():
    if "rt" in _TMP:
        return _TMP["rt"]
    root = clone(base_claude(), "runtime")
    r = {"root": root, "start": canon_problems(root)}
    r["epico"] = cmd(root, "cs-estado", "criar", "epico", "--titulo", "Epico da Ana", "--objetivo", "cobrar certo")
    commit(root, "epico")
    r["selftest"] = cs(SKILL, root, "harness", "selftest")
    r["validar"] = cmd(root, "cs-estado", "validar", "--strict")
    r["salvar"] = cmd(root, "cs-sessao", "salvar", "--feito", "runtime", "--proximo", "verify")
    r["carregar"] = cmd(root, "cs-sessao", "carregar")
    r["mid"] = canon_problems(root)
    r["verify"] = cs(SKILL, root, "verify")
    r["end"] = canon_problems(root)
    _TMP["rt"] = r
    return r


class TestCA05(Base):
    def test_ca05_alvo_de_partida_so_com_a_arvore(self):
        self.no_problems(runtime()["start"], "alvo de partida do runtime")

    def test_ca05_nenhum_comando_recria_zona_fora_da_arvore(self):
        r = runtime()
        self.no_problems(r["mid"], "depois de selftest/validar/sessão")
        self.no_problems(r["end"], "depois do cs.py verify")

    def test_ca05_controle_runtime_passa(self):
        r = runtime()
        for k in ("epico", "selftest", "validar", "salvar", "carregar"):
            rc, out, err = r[k]
            self.assertEqual(rc, 0, "%s → %d %s%s" % (k, rc, out[-1200:], err[-600:]))

    def test_ca05_controle_verify_le_a_arvore_e_grava_em_aprovacoes(self):
        r = runtime()
        rc, out, err = r["verify"]
        self.assertIn(rc, (0, 1), "verify quebrou: %s%s" % (out[-1500:], err[-1500:]))
        g = gates_of(out)
        red = [x for x in VERIFY_PASS_BASE if not g.get(x)]
        self.assertEqual(red, [], "gates verdes no HEAD ficaram vermelhos: %s" % out[-2500:])
        self.assertTrue(os.path.isfile(os.path.join(r["root"], SD, "projeto", "aprovacoes", "acceptance.json5")))


# ================================================================================================ CA-06
def base4(skill, key):
    return build(skill, key, platforms="claude-code,cursor,copilot,codex")


class TestCA06(Base):
    def test_ca06_emit_nao_escreve_fonte(self):
        for root in (base4(SKILL, "quatro"), base_claude()):
            self.assertFalse(os.path.lexists(os.path.join(root, SD, "fonte")),
                             ".swarm/fonte/ escrita em %s" % os.path.basename(root))

    def test_ca06_g7_verde_nas_4_plataformas(self):
        root = base4(SKILL, "quatro")
        rc, out, err = cs(SKILL, root, "emit", "validate")
        self.assertEqual(rc, 0, "emit validate (G7): %s%s" % (out[-1500:], err[-800:]))
        rc, out, err = cs(SKILL, base_claude(), "emit", "validate")
        self.assertEqual(rc, 0, "emit validate claude-code: %s%s" % (out[-1500:], err[-800:]))

    def test_ca06_arvore_canonica_com_codex(self):
        self.no_problems(canon_problems(base4(SKILL, "quatro"), codex=True), "alvo 4 plataformas")

    def test_ca06_controle_pastas_nativas_como_hoje(self):
        new = outside_files(base4(SKILL, "quatro"))
        old = outside_files(base4(old_skill(), "quatro-antigo"))
        self.assertEqual(sorted(new ^ old), [], "artefatos nativos mudaram em relação à 0.19.x")
        for must in (".claude/agents/%s.md" % AG, ".cursor/agents/%s.md" % AG, ".github/agents/%s.agent.md" % AG,
                     ".codex/agents/%s.toml" % AG, "AGENTS.md"):
            self.assertIn(must, new)

    def test_ca06_controle_projeto_contexto_so_com_codex(self):
        self.assertTrue(os.path.isdir(os.path.join(base4(SKILL, "quatro"), SD, "projeto", "contexto")),
                        "Codex escolhido sem projeto/contexto/")
        self.assertFalse(os.path.lexists(os.path.join(base_claude(), SD, "projeto", "contexto")),
                         "projeto/contexto/ sem o Codex")


# ================================================================================================ CA-07
def generated(tag):
    root = clone(base_claude(), tag)
    cs_ok(SKILL, root, "probes", "generate")
    return root


class TestCA07(Base):
    def _swap(self, a, target):
        fa = fab_dir(self, a)
        shutil.rmtree(fa)
        os.symlink(target, fa)
        return fa

    def test_ca07_pasta_da_fabrica_symlink_para_outro_alvo_recusa(self):
        a, b = generated("c7a1"), generated("c7b1")
        self._swap(a, os.path.join(b, SD))
        before = snapshot(b)
        rc, out, err = cs(SKILL, a, "probes", "generate")
        self.assertNotEqual(rc, 0, "gravou pela pasta da fábrica que aponta para outro alvo: %s" % out[-800:])
        self.assertEqual(snap_diff(before, snapshot(b)), [], "o outro alvo foi alterado")

    def test_ca07_pasta_da_fabrica_de_outro_alvo_recusa(self):
        a, b = generated("c7a2"), generated("c7b2")
        fb = fab_dir(self, b)
        self._swap(a, fb)
        before = snapshot(fb)
        rc, out, err = cs(SKILL, a, "probes", "generate")
        self.assertNotEqual(rc, 0, "gravou na pasta da fábrica de outro alvo: %s" % out[-800:])
        self.assertEqual(snap_diff(before, snapshot(fb)), [], "a pasta da fábrica do outro alvo foi alterada")

    def test_ca07_symlink_relativo_com_ponto_ponto_recusa(self):
        a = generated("c7a3")
        fora = os.path.join(_base_tmp(), "fora-ca07")
        os.makedirs(fora, exist_ok=True)
        fa = fab_dir(self, a)
        shutil.rmtree(fa)
        os.symlink(os.path.join("..", "fora-ca07"), fa)
        rc, out, err = cs(SKILL, a, "probes", "generate")
        self.assertNotEqual(rc, 0, "gravou por symlink com `..`: %s" % out[-800:])
        self.assertEqual(os.listdir(fora), [], "escreveu fora da pasta da fábrica")

    def test_ca07_home_nao_gravavel_recusa_sem_cair_no_alvo(self):
        root = clone(base_claude(), "c7home")
        home = os.path.join(_base_tmp(), "home-ro")
        os.makedirs(home, exist_ok=True)
        os.chmod(home, stat.S_IRUSR | stat.S_IXUSR)
        try:
            rc, out, err = cs(SKILL, root, "probes", "generate", extra={"CS_FABRICA_DIR": None, "HOME": home})
        finally:
            os.chmod(home, 0o755)
        self.assertNotEqual(rc, 0, "HOME não gravável e a fábrica não recusou")
        self.assertTrue((out + err).strip(), "recusa sem mensagem")
        self.assertEqual(gone_present(root), [], "a fábrica caiu para dentro do alvo")

    def test_ca07_controle_symlink_dentro_da_swarm_recusa(self):
        a, b = clone(base_claude(), "c7ca"), clone(base_claude(), "c7cb")
        kd = os.path.join(a, SD, "projeto", "conhecimento")
        shutil.rmtree(kd)
        os.symlink(os.path.join(b, SD, "projeto", "conhecimento"), kd)
        before = snapshot(b)
        rc, out, err = cs(SKILL, a, "team", "maps")
        self.assertNotEqual(rc, 0, "team maps gravou por symlink para outro alvo")
        self.assertEqual(snap_diff(before, snapshot(b)), [])


# ================================================================================================ CA-08
def twins():
    """dois alvos `loja` em caminhos diferentes, com `probes generate` em cada um."""
    if "twins" in _TMP:
        return _TMP["twins"]
    fab = os.path.join(_base_tmp(), "fabrica-gemeos")
    os.makedirs(fab)
    roots = []
    for parent in ("gemeo-1", "gemeo-2"):
        root = fixture_repo(SKILL, os.path.join(_base_tmp(), parent, "loja"))
        git(root, "init", "-q")
        commit(root, "produto da Ana")
        cs_ok(SKILL, root, "init", "--platforms", "claude-code", extra={"CS_FABRICA_DIR": fab})
        cs_ok(SKILL, root, "probes", "generate", extra={"CS_FABRICA_DIR": fab})
        roots.append(root)
    _TMP["twins"] = (fab, roots)
    return _TMP["twins"]


class TestCA08(Base):
    def test_ca08_dois_alvos_mesmo_nome_pastas_distintas(self):
        fab, (r1, r2) = twins()
        got = fab_dirs(r1, fab)
        self.assertEqual(len(got), 2, "esperadas 2 pastas loja-* em %s: %r" % (fab, os.listdir(fab)))
        self.assertNotEqual(got[0], got[1])
        for d in got:
            self.assertEqual(len(find_named(d, "bank.json5")), 1, "cada pasta com o próprio banco: %s" % d)

    def test_ca08_um_nunca_le_o_rastro_do_outro(self):
        fab, (r1, r2) = twins()
        got = fab_dirs(r1, fab)
        self.assertEqual(len(got), 2, "pastas da fábrica dos gêmeos: %r" % os.listdir(fab))
        for r in (r1, r2):
            rc, out, err = cs(SKILL, r, "probes", "exam-pack", AG, extra={"CS_FABRICA_DIR": fab})
            self.assertEqual(rc, 0, "exam-pack com o banco presente: %s%s" % (out[-600:], err[-600:]))
        # o banco de UM gêmeo some: o outro não pode suprir (o exam-pack desse gêmeo recusa por falta de banco)
        os.remove(find_named(got[0], "bank.json5")[0])
        rcs = [cs(SKILL, r, "probes", "exam-pack", AG, extra={"CS_FABRICA_DIR": fab})[0] for r in (r1, r2)]
        self.assertEqual(sorted(rc != 0 for rc in rcs), [False, True],
                         "sem o banco de um gêmeo, exatamente um exam-pack tem de recusar (rcs %r)" % rcs)
        self.assertEqual(len(find_named(got[1], "bank.json5")), 1, "o banco do outro gêmeo foi tocado")

    def test_ca08_caminho_por_symlink_usa_a_pasta_do_caminho_real(self):
        root = generated("c8link")
        before = sorted(os.listdir(FAB()))
        link = os.path.join(_base_tmp(), "atalho-c8")
        os.symlink(root, link)
        rc, out, err = cs(SKILL, link, "probes", "generate")
        self.assertEqual(rc, 0, out[-800:] + err[-800:])
        self.assertEqual(sorted(os.listdir(FAB())), before, "alvo pelo symlink criou outra pasta da fábrica")
        self.assertEqual(len(fab_dirs(root)), 1, "alvo sem pasta da fábrica: %r" % before)

    def test_ca08_sem_cs_fabrica_dir_vai_para_o_home(self):
        root = clone(base_claude(), "c8home")
        home = os.path.join(_base_tmp(), "home-c8")
        os.makedirs(home)
        cs_ok(SKILL, root, "probes", "generate", extra={"CS_FABRICA_DIR": None, "HOME": home})
        d = fab_dir(self, root, os.path.join(home, ".codebase-specialists"))
        self.assertEqual(len(find_named(d, "bank.json5")), 1)
        self.assertEqual(gone_present(root), [])


# ================================================================================================ CA-09
def tools_dir():
    for base in (SKILL, PROJECT):
        d = os.path.join(base, ".claude", "tools")
        if os.path.isfile(os.path.join(d, "instalar.sh")):
            return d
    raise AssertionError(".claude/tools/instalar.sh não achado em %s nem %s" % (SKILL, PROJECT))


TRAVA = 'exec sh "$(git rev-parse --show-toplevel)/.claude/tools/pre-commit.sh" "$@"'
CASES_OK = {"limpo": [], "scripts/x/tests": [("scripts/x/tests/test_y.py", "x = 1\n")],
            "evals/reference": [("evals/reference/caso.json", "{}\n")]}
CASES_BAD = {".claude": [(".claude/x.md", "x\n")], "campanhas": [("campanhas/x.md", "x\n")],
             "local": [("local/x.md", "x\n")], "tests/ na raiz": [("tests/test_x.py", "x\n")],
             "evals/tests": [("evals/tests/t.py", "x\n")], "evals/ solto": [("evals/run.json", "{}\n")]}


def synthetic_install(files):
    """projeto sintético (git, travas) + pacote em dist/codebase-specialists com `files` + link no HOME temporário.
    → (veredito de `instalar.sh --check`, veredito de `package_validar.py --json`), True = aceita."""
    d = tempfile.mkdtemp(dir=_base_tmp(), prefix="ca09-")
    sk, home = os.path.join(d, "projeto"), os.path.join(d, "home")
    os.makedirs(sk)
    os.makedirs(os.path.join(home, ".claude", "skills"))
    write(sk, "VERSION", "9.9.9\n")
    write(sk, "SKILL.md", "# skill sintética\n")
    git(sk, "init", "-q")
    git(sk, "add", "VERSION", "SKILL.md")
    git(sk, "commit", "-q", "--no-verify", "-m", "skill sintética")
    sha = git(sk, "rev-parse", "HEAD").strip()
    for n in ("pre-commit", "commit-msg"):
        p = write(sk, ".git/hooks/" + n, "#!/bin/sh\n%s\n" % TRAVA)
        os.chmod(p, 0o755)
    pk = os.path.join(sk, "dist", "codebase-specialists")
    for rel, txt in [("SKILL.md", "# skill sintética\n"), ("VERSION", "9.9.9\n"), (".origem", sha + "\n"),
                     ("scripts/cs.py", "import sys\nsys.exit(0)\n")] + list(files):
        write(pk, rel, txt)
    os.symlink(pk, os.path.join(home, ".claude", "skills", "codebase-specialists"))
    t = tools_dir()
    rc, out, err = run(["bash", os.path.join(t, "instalar.sh"), "--check"], d,
                       extra={"HOME": home, "CS_DEV_SKILL_DIR": sk, "CS_FABRICA_DIR": None})
    rc2, out2, err2 = run([sys.executable, os.path.join(t, "package_validar.py"), pk, "--json"], d,
                          extra={"CS_FABRICA_DIR": None})
    i = out2.find("{")
    try:
        vaz = json.loads(out2[i:])["vazamentos"]
    except (ValueError, KeyError):
        raise AssertionError("package_validar --json ilegível (rc %d): %s%s" % (rc2, out2[-800:], err2[-800:]))
    return rc == 0, not vaz, (out + err).strip()[-400:], vaz


PKG_INTERNOS = re.compile(r"^docs/(PONTOS-DO-FOUNDER\.md|ROADMAP-[^/]*\.md|PENDENTE\.md|AUTONOMIA-DESENHO\.md|"
                          r"defeitos-abertos\.json5|12-rodada-[^/]*)$")


def _pkg_entra(f):
    """Lista de inclusão do `package.sh` (o que entra no pacote)."""
    if f in ("SKILL.md", "MODO-DE-USO.md", "VERSION", "LICENSE"):
        return True
    parts = f.split("/")
    if f.endswith(".pyc") or parts[-1] == ".DS_Store":
        return False
    if parts[0] in ("scripts", "assets", "references") and len(parts) > 1:
        return True
    if f.startswith("evals/reference/"):
        return True
    if parts[0] == "docs" and len(parts) > 1:
        if PKG_INTERNOS.match(f):
            return False
        return (len(parts) == 2 and f.endswith(".md")) or parts[1] in ("fases", "exemplos")
    return False


def packaged_tree(dest):
    """Árvore empacotada da skill sob teste (mesma lista de inclusão do package.sh + README do pacote)."""
    n = 0
    for dp, dns, fns in os.walk(SKILL):
        dns[:] = [x for x in dns if x not in (".git", "local", "dist", "__pycache__")]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dp, fn), SKILL).replace(os.sep, "/")
            if _pkg_entra(rel):
                p = os.path.join(dest, rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                shutil.copy2(os.path.join(SKILL, rel), p)
                n += 1
    rp = os.path.join(SKILL, ".claude", "package", "README.md")
    if os.path.isfile(rp):
        write(dest, "README.md", read_text(rp).replace("{{VERSION}}", read_text(os.path.join(SKILL, "VERSION"))
                                                       .strip()))
    return n


def internos(tree):
    vazio = write(_base_tmp(), "regras-vazias.json5", "{}\n")
    rc, out, err = run([sys.executable, os.path.join(tools_dir(), "publicar_regras.py"), "aplicar", tree,
                        "--pacote", "--json", "--regras", vazio], _base_tmp(), extra={"CS_FABRICA_DIR": None})
    i = out.find("{")
    try:
        rel = json.loads(out[i:])
    except ValueError:
        raise AssertionError("publicar_regras aplicar --pacote --json ilegível (rc %d): %s%s"
                             % (rc, out[-800:], err[-800:]))
    return [x for x in rel.get("privados", []) if x.startswith("INTERNO ")]


class TestCA09(Base):
    def test_ca09_aceitos_pelas_duas_conferencias(self):
        bad = []
        for k, files in CASES_OK.items():
            inst, pkg, msg, vaz = synthetic_install(files)
            if not (inst and pkg):
                bad.append("%s: instalar.sh --check=%s package_validar=%s (%s %r)"
                           % (k, inst, pkg, msg, vaz))
        self.assertEqual(bad, [], "árvore aceita pela regra do pacote recusada")

    def test_ca09_controle_recusados_pelas_duas_conferencias(self):
        bad = []
        for k, files in CASES_BAD.items():
            inst, pkg, msg, vaz = synthetic_install(files)
            if inst or pkg:
                bad.append("%s: instalar.sh --check=%s package_validar=%s" % (k, inst, pkg))
        self.assertEqual(bad, [], "árvore com pasta interna aceita")

    def test_ca09_controle_varredura_acusa_teste_empacotado_que_cita_interno(self):
        tree = tempfile.mkdtemp(dir=_base_tmp(), prefix="pk-sintetico-")
        write(tree, "SKILL.md", "# skill\n")
        write(tree, "scripts/x/tests/test_y.py", 'DOC = "docs/12-rodada-x.md"\n')
        write(tree, "scripts/x/ok.py", "x = 1\n")
        got = internos(tree)
        self.assertTrue([g for g in got if "scripts/x/tests/test_y.py" in g], "varredura não acusou: %r" % got)
        self.assertFalse([g for g in got if "scripts/x/ok.py" in g], got)

    def test_ca09_arvore_empacotada_real_sem_nome_interno(self):
        tree = tempfile.mkdtemp(dir=_base_tmp(), prefix="pk-real-")
        n = packaged_tree(tree)
        self.assertGreater(n, 100, "árvore empacotada pequena demais (%d arquivos): seleção quebrada" % n)
        self.assertTrue(os.path.isdir(os.path.join(tree, "scripts", "harness", "tests")), "scripts/<pkg>/tests fora")
        got = internos(tree)
        self.assertEqual(got, [], "a limpeza real do pacote (sem regras privadas) acusa nome interno")


if __name__ == "__main__":
    unittest.main()
