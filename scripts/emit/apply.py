"""Plano + aplicação: decide o que fazer com cada artefato e escreve atomicamente.

Garantias:
- idempotente: mesma entrada -> mesmos bytes (sem timestamp, ordem estável, LF);
- conteúdo humano fora dos blocos gerenciados nunca é alterado;
- arquivo humano (sem marcador) em caminho de arquivo gerado = conflito (proposta + diff em
  <pasta da fábrica do alvo>/regeneracao/emit/conflicts/), nada é escrito; `--force` faz backup + diff e sobrescreve;
- arquivo com conteúdo humano que recebe bloco pela 1ª vez ganha backup + diff;
- destino symlink ou fora da raiz = recusado (nem com --force);
- manifesto, backups e conflitos (pasta da fábrica) e o que vai para a `.swarm/` passam pela trava de escrita
  (`cslib.paths.ensure_inside_specialists`, CA-07): symlink, `..` ou outro alvo = `CsError` ANTES de gravar qualquer
  coisa (nem os artefatos no alvo).
"""
import difflib
from pathlib import Path
from cslib import fabrica, paths, zonas
from cslib.paths import STATE_DIR

from emit import j5
from emit.common import ALL_PLATFORMS, GEN_TOKEN, atomic_write, find_block, merge_block, read_text, safe_dest, sha256_bytes
from emit.platforms import OWNED

# manifesto pelo mapa de zonas (regeneracao/manifesto-emit.json5); cópias e conflitos numa subpasta `emit/` ao lado.
# MANIFEST/EMIT_DIR são os nomes RELATIVOS à `.swarm/`; onde gravar de fato (pasta da fábrica do alvo, D-91) vem de
# `manifest_path(root)` / `emit_dir(root)` — o resolvedor `zonas.swarm_path`.
MANIFEST = Path(STATE_DIR) / zonas.pasta("emit/manifest.json5")
EMIT_DIR = MANIFEST.parent / "emit"


def manifest_path(root):
    """Caminho FINAL do manifesto do emit para o alvo `root` (na pasta da fábrica, fora do repositório)."""
    return Path(zonas.swarm_path(str(root), "emit/manifest.json5"))


def emit_dir(root):
    """Pasta `emit/` (backups/ e conflicts/) do alvo `root`, ao lado do manifesto."""
    return manifest_path(root).parent / "emit"


class Step(object):
    __slots__ = ("art", "path", "action", "reason", "old", "new")

    def __init__(self, art, path, action, reason, old, new):
        self.art, self.path, self.action, self.reason, self.old, self.new = art, path, action, reason, old, new

    def to_dict(self):
        return {"path": self.path, "action": self.action, "reason": self.reason,
                "platform": self.art.platform if self.art else None,
                "kind": self.art.kind if self.art else None}


def _diff(old, new, path):
    return "".join(difflib.unified_diff((old or "").splitlines(True), new.splitlines(True),
                                        "a/" + path, "b/" + path))


def plan(root, artifacts, platforms, force=False, platforms_in_use=None):
    steps = []
    for art in artifacts:
        dest, unsafe = safe_dest(root, art.path)
        if unsafe:
            steps.append(Step(art, art.path, "conflict", unsafe, None, None))
            continue
        old = read_text(dest) if dest.is_file() else None
        if art.mode == OWNED:
            new = art.content
            if old is None:
                steps.append(Step(art, art.path, "create", "novo", None, new))
            elif GEN_TOKEN not in old:
                if force:
                    steps.append(Step(art, art.path, "overwrite", "arquivo humano; --force com backup", old, new))
                else:
                    steps.append(Step(art, art.path, "conflict",
                                      "arquivo existe sem marcador de gerado (conteúdo humano)", old, new))
            elif old == new:
                steps.append(Step(art, art.path, "unchanged", "", old, new))
            else:
                steps.append(Step(art, art.path, "update", "", old, new))
        else:
            try:
                had_block = old is not None and find_block(old) is not None
            except ValueError as exc:
                steps.append(Step(art, art.path, "conflict", str(exc), old, None))
                continue
            new = merge_block(old, art.content)
            if old is None:
                steps.append(Step(art, art.path, "create", "novo (só bloco)", None, new))
            elif not had_block:
                steps.append(Step(art, art.path, "append-block",
                                  "arquivo humano sem marcadores; bloco acrescentado ao fim (backup)", old, new))
            elif old == new:
                steps.append(Step(art, art.path, "unchanged", "", old, new))
            else:
                steps.append(Step(art, art.path, "update", "só o bloco gerenciado", old, new))
    steps.extend(_prune_steps(root, artifacts, platforms, platforms_in_use))
    return steps


def _load_manifest(root):
    path = manifest_path(root)
    if not path.is_file():
        return []
    try:
        return j5.loads(read_text(path)).get("files", [])
    except ValueError:
        return []


def _why_pruned(entry, in_use):
    if in_use is not None and entry.get("platform") in ALL_PLATFORMS and entry.get("platform") not in in_use:
        return "plataforma %s fora de uso" % entry.get("platform")
    return "não está mais em team.json5"


def _prune_steps(root, artifacts, platforms, platforms_in_use=None):
    wanted = {a.path for a in artifacts}
    steps = []
    for entry in _load_manifest(root):
        if entry.get("platform") not in platforms or entry["path"] in wanted:
            continue
        dest, unsafe = safe_dest(root, entry["path"])
        if unsafe or not dest.is_file():
            continue
        old = read_text(dest)
        if entry.get("mode") == OWNED:
            if GEN_TOKEN in old:
                steps.append(Step(None, entry["path"], "delete", _why_pruned(entry, platforms_in_use), old, None))
        else:
            try:
                span = find_block(old)
            except ValueError:
                continue
            if span is None:
                continue
            b, e = span
            rest = (old[:b] + old[e:]).strip("\n")
            if rest.strip():
                steps.append(Step(None, entry["path"], "remove-block", _why_pruned(entry, platforms_in_use), old,
                                  rest + "\n"))
            else:
                steps.append(Step(None, entry["path"], "delete", "só continha o bloco", old, None))
    return steps


def has_conflict(steps):
    return any(s.action == "conflict" for s in steps)


def apply(root, steps, artifacts, platforms):
    """Escreve. Pré-condição: sem conflitos. Retorna caminhos de backup criados."""
    root = Path(root)
    travados = _trava_apply(root, steps)  # CA-07: recusa (CsError) antes de gravar qualquer coisa
    backups = []
    for s in steps:
        if s.action in ("unchanged",):
            continue
        dest = travados.get(s.path, root / s.path)
        if s.action in ("overwrite", "append-block"):
            backups.append(_backup(root, s))
        if s.action == "delete":
            dest.unlink()
            _rmdir_if_empty(root, dest.parent)
            continue
        atomic_write(dest, s.new)
    _write_manifest(root, artifacts, platforms)
    attest_written(root, steps)
    return backups


ATTEST_PROBLEM = []  # B-13: aviso do último atestado (o cli mostra)
MERGED_ACTIONS = ("append-block", "remove-block")


def _engine_dir():
    return str(Path(__file__).resolve().parent.parent / "harness" / "engine")


def attest_written(root, steps):
    """B-13: atesta (sha256) o que esta emissão deixou no alvo — escrito, removido ou já igual — para o pre-commit
    liberar o commit do resultado do emit. Arquivo de bloco gerenciado (conteúdo humano junto) só entra se o de
    antes era o do HEAD (attest.pristine). Sem git na raiz: nada a atestar."""
    import sys
    eng = _engine_dir()
    if eng not in sys.path:
        sys.path.insert(0, eng)
    import attest
    del ATTEST_PROBLEM[:]
    root = str(root)
    written = {}
    for s in steps:
        if s.action == "conflict":
            continue
        merged = s.action in MERGED_ACTIONS or (s.art is not None and s.art.mode != OWNED)
        old = s.old.encode("utf-8") if s.old is not None else None
        if merged and not attest.pristine(root, s.path, old):
            continue
        if s.action == "delete":
            written[s.path] = None
        else:
            dest = Path(root) / s.path
            written[s.path] = dest.read_bytes() if dest.is_file() else None
    try:
        _, prob = attest.record(root, written, "emit", _skill_version())
    except Exception as exc:  # sem atestado o pre-commit barra (fail-closed); o emit em si deu certo
        prob = "atestado não gravado (%s: %s)" % (type(exc).__name__, exc)
    if prob:
        ATTEST_PROBLEM.append(prob)


def _skill_version():
    p = Path(__file__).resolve().parent.parent.parent / "VERSION"
    try:
        return p.read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def _rmdir_if_empty(root, d):
    """Pasta de arquivo gerado que ficou vazia depois da poda sai (ex.: `.claude/skills/<antiga>/`, e as pastas de
    plataforma que esvaziaram, como `.cursor/`); com qualquer arquivo dentro (humano), fica. Sobe até a raiz do
    alvo (nunca a remove) e para na `.swarm/`."""
    try:
        while (d != root and root in d.parents and d.name != STATE_DIR and d.is_dir() and not d.is_symlink()
               and not any(d.iterdir())):
            d.rmdir()
            d = d.parent
    except OSError:
        pass


def _trava(root, path):
    """CA-07: trava de escrita da fábrica (`cslib.paths.ensure_inside_specialists`): só `<alvo>/.swarm/**` e a pasta
    da fábrica DESTE alvo; symlink (no arquivo ou num pai), `..` e outro alvo recusam com `CsError`. → Path com o pai
    resolvido (é nele que se grava; o temporário do `atomic_write` nasce no mesmo pai, já conferido)."""
    return Path(paths.ensure_inside_specialists(str(root), str(path)))


def _backup_base(root, step):
    tag = sha256_bytes(step.old.encode("utf-8"))[:12]
    return emit_dir(root) / "backups" / ("%s.%s" % (step.path, tag))


def _trava_apply(root, steps):
    """Confere TODOS os destinos de `apply` na pasta da fábrica e na `.swarm/` antes da 1ª escrita: manifesto,
    backups (.bak/.diff) e artefatos sob `.swarm/`. Os de fora da `.swarm/` continuam com `safe_dest` (no plano).
    → {path relativo do artefato em `.swarm/`: Path travado}."""
    _trava(root, manifest_path(root))
    out = {}
    for s in steps:
        if s.action in ("overwrite", "append-block"):
            base = _backup_base(root, s)
            _trava(root, str(base) + ".bak")
            _trava(root, str(base) + ".diff")
        if s.action not in ("unchanged", "delete", "conflict") and s.path.startswith(STATE_DIR + "/"):
            out[s.path] = _trava(root, Path(root) / s.path)
    return out


def _backup(root, step):
    fabrica.garantir(str(root))
    base = _backup_base(root, step)
    bak, diff = _trava(root, str(base) + ".bak"), _trava(root, str(base) + ".diff")
    atomic_write(bak, step.old)
    atomic_write(diff, _diff(step.old, step.new, step.path))
    return str(base) + ".bak"


def write_conflicts(root, steps):
    alvos = []
    for s in steps:  # CA-07: todos os destinos travados antes da 1ª escrita
        if s.action != "conflict":
            continue
        fabrica.garantir(str(root))
        base = emit_dir(root) / "conflicts" / s.path
        if s.new is not None:
            alvos.append((s, _trava(root, str(base) + ".proposed"), _trava(root, str(base) + ".diff")))
        else:
            alvos.append((s, None, None))
    out = []
    for s, prop, diff in alvos:
        if prop is not None:
            atomic_write(prop, s.new)
            atomic_write(diff, _diff(s.old, s.new, s.path))
        out.append(str(emit_dir(root) / "conflicts" / s.path))
    return out


def _write_manifest(root, artifacts, platforms):
    keep = [e for e in _load_manifest(root) if e.get("platform") not in platforms]
    files = keep + [{"path": a.path, "platform": a.platform, "kind": a.kind, "mode": a.mode,
                     "sha256": sha256_bytes(a.content.encode("utf-8"))} for a in artifacts]
    files.sort(key=lambda e: e["path"])
    data = {"schema_version": 1, "generator": "codebase-specialists/emit", "files": files}
    fabrica.garantir(str(root))
    path = _trava(root, manifest_path(root))  # CA-07
    text = j5.dumps(data, "manifesto do que `cs.py emit` gerou (caminho, plataforma, sha256); gerado, não edite")
    if not path.is_file() or read_text(path) != text:
        atomic_write(path, text)


def render_plan(steps, show_diff=False):
    lines = []
    width = max([len(s.action) for s in steps] + [6])
    for s in steps:
        lines.append("%-*s  %s%s" % (width, s.action, s.path, ("  (%s)" % s.reason) if s.reason else ""))
        if show_diff and s.action not in ("unchanged",) and s.new is not None:
            d = _diff(s.old, s.new, s.path)
            if d:
                lines.append(d.rstrip("\n"))
    counts = {}
    for s in steps:
        counts[s.action] = counts.get(s.action, 0) + 1
    lines.append("resumo: " + ", ".join("%s=%d" % kv for kv in sorted(counts.items())))
    return "\n".join(lines)


WRITE_ACTIONS = ("create", "update", "overwrite", "append-block", "delete", "remove-block")


def outside(steps):
    """Escritas FORA de .swarm/ (contrato `emit_fora`): o usuário vê a lista antes de --include-emitted."""
    return [s for s in steps if s.action in WRITE_ACTIONS and not s.path.startswith(".swarm/")]


def render_outside(steps):
    if not steps:
        return "outside: nenhuma escrita fora de .swarm/"
    lines = ["outside: %d escrita(s) FORA de .swarm/ (exigem --include-emitted):" % len(steps)]
    for s in steps:
        lines.append("  %-12s %s%s" % (s.action, s.path, ("  (%s)" % s.reason) if s.reason else ""))
    return "\n".join(lines)
