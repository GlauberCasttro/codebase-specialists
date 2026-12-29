"""Lógica do `cs.py upgrade`: plano (não escreve nada) e aplicação (backup → ações → verificação → restauração).

Separa "atualizar o mecanismo" de "refazer o conhecimento": só as ações das migrações no intervalo
(versão do alvo, versão da skill] rodam, e cada ação CHAMA o comando existente da skill (subprocesso do cs.py):
  harness       → cs.py harness install [--platforms <advisory do run>] [--git-hook se já ligado] [--include-emitted]
  emit          → cs.py emit [--include-emitted]
  scan          → cs.py scan --layers <união das camadas> [--no-exec]
  facts-refresh → cs.py facts check --layers X; se falhar → cs.py scan --layers X
  schema        → python3 <script> --target <alvo>  (conversor idempotente de team.json5/board)
  cards|probes  → cs.py <argv>  (sempre com aviso de reexame)
  mover-para-fabrica → leva o RASTRO da fábrica (regeneracao/ menos inventário, grafo e roteiros; trabalho/temporario,
                  trabalho/copias, fonte/, docs/, LEIA-ME.md, sanitize.json5) para a pasta da fábrica do alvo, FORA do
                  repositório (`cslib.fabrica`), com sha conferido e o backup do upgrade já feito; inventário e grafo
                  (e os roteiros por agente, que são de USO) vão para projeto/conhecimento/. Idempotente; alvo já
                  podado: nada a mover e nada recriado. Entra no plano sozinha quando há rastro no alvo.
  rename-dir    → move o legado DESTA skill (paths.LEGACY_STATE_DIR → paths.STATE_DIR) e reescreve os caminhos no
                  mecanismo (.swarm/bin, .swarm/harness, hooks, settings, Makefile, emitidos, .git/hooks/pre-commit);
                  dados/histórico dentro da pasta (ledgers append-only, memória, board) são movidos SEM reescrita.
                  Qualquer outra pasta (from/to diferentes) é recusada (exit 2). Pasta nova já ocupada → exit 3.
  state-tree    → python3 <skill>/scripts/harness/engine/state.py --root <alvo> migrate state-tree (o motor converte
                  o board plano legado em árvore de pastas, idempotente, com backup do board/events); sem board legado
                  nem árvore (alvo pausado antes do harness) → nada a migrar.
  state-format  → python3 <skill>/scripts/harness/engine/state.py --root <alvo> --actor lead migrate state-format (o
                  motor converte todo estado .json5 em .json num ÚNICO evento encadeado `arvore.format` que só ANEXA
                  a .swarm/events.jsonl; idempotente; recusa se o validate não passa). O apply roda `harness validate
                  --strict` ANTES (reprovou → recusa sem escrever) e o VERIFY roda de novo DEPOIS; o plano usa o
                  --dry-run do motor e lista os pares antigo → novo sem escrever.
  item-status   → python3 <skill>/scripts/harness/engine/state.py --root <alvo> --actor lead migrate item-status (o motor
                  grava em cada item .json o `status` canônico derivado, D-37; NÃO anexa evento nem muda outro campo;
                  idempotente; roda depois do state-format). O plano usa o --dry-run do motor e diz quantos itens mudam.
Nunca refeito (salvo migração explícita): entrevista, roster aprovado, cartões aprovados, memória/lições, board/eventos.

Ordem canônica das ações consolidadas (cada uma roda UMA vez mesmo que várias migrações a peçam):
rename-dir → schema → scan → facts-refresh → harness → state-tree → state-format → item-status → emit → cards → probes.

Backup (U-2): `<pasta>/tmp/` (clones de exame) e todo `.git` aninhado ficam FORA do backup e são listados em
`manifest.json5` (`excluded`); `.git/hooks/pre-commit` (raiz de fora) é guardado sob outro nome (`stored_as`).
Alvo pausado antes da etapa que instala o harness (U-1, validate.5 pendente): a verificação não exige o pre-commit
que a etapa ainda não instalou; o run.json5 (etapa corrente, status) é preservado e o alvo retoma de onde parou.
"""

import json
import os
import re
import shutil
import subprocess
import sys

from cslib import CsError, fabrica, log, paths, zonas
from stage import engine as stage_engine
from . import version as V

CS_PY = os.path.join(V.HERE, "cs.py")
ORDER = ("rename-dir", "mover-para-zonas", "mover-para-fabrica", "schema", "scan", "facts-refresh", "harness", "state-tree", "state-format", "item-status", "emit", "cards", "probes")
ADVISORY = ("cursor", "copilot", "codex")
LEGACY = paths.LEGACY_STATE_DIR
NEW = paths.STATE_DIR
_LEGACY_RE = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(LEGACY) + r"(?![A-Za-z0-9_])")
# raízes (além de OUTSIDE_ROOTS e do manifesto do emit) onde o rename-dir reescreve o caminho legado
RENAME_ROOTS = (".gitignore", ".claude", ".cursor", ".codex", ".github")
# dentro da pasta, só o MECANISMO é reescrito; dados/histórico (ledgers com cadeia de hash, memória) não
RENAME_INSIDE = ("bin", "harness")
# raízes fora da pasta gerada que o harness/emit gerenciam (backup integral de cada uma que existir)
OUTSIDE_ROOTS = (".claude", ".cursor", ".codex", ".github", "AGENTS.md", "CLAUDE.md", "Makefile", "specialists.mk",
                 os.path.join(".git", "hooks", "pre-commit"))
VERIFY = (("harness", "selftest"), ("harness", "validate", "--strict", "--allow-empty"), ("emit", "validate"))
FAB_PREFIXO = "fabrica:"                       # rótulo portável da pasta da fábrica (como nas evidências)


def _onde(rel):
    """Rótulo de onde mora HOJE o item (nome lógico `rel`): `.swarm/<zona>/...` ou `fabrica:<subpasta>/...`."""
    z = zonas.pasta(rel)
    d = zonas.destino_fabrica(z)
    return (FAB_PREFIXO + d) if d is not None else "%s/%s" % (NEW, z)


PRESERVED = ("entrevista (%s)" % _onde("interview.jsonl"),
             "roster aprovado (%s)" % zonas.pasta("team-approvals.jsonl"),
             "cartões aprovados (%s card, %s, %s)" % (zonas.pasta("team.json5"), _onde("cards/status.json5"),
                                                     zonas.pasta("approvals.jsonl")),
             "memória e lições (%s/%s/)" % (NEW, zonas.pasta("memory")),
             "board e eventos (%s/%s; log em %s/%s)" % (NEW, zonas.pasta("state/board.json5"), NEW,
                                                       zonas.pasta("events.jsonl")))
CMD_TIMEOUT = 1800
# conferidos byte a byte antes/depois: mudança sem ação explícita (schema|cards|probes|rename-dir) = falha
PRESERVED_PATHS = ("interview.jsonl", "team-approvals.jsonl", "approvals.jsonl", os.path.join("cards", "status.json5"),
                   os.path.join("state", "board.json5"), os.path.join("state", "events.jsonl"), "memory")
EXPLICIT_KINDS = ("schema", "cards", "probes", "rename-dir", "state-tree", "state-format", "mover-para-zonas",
                  "mover-para-fabrica")
STATE_PY = os.path.join(V.HERE, "harness", "engine", "state.py")     # motor DA SKILL (nunca um script do alvo)
# U-1: subetapa que instala o harness (e o pre-commit) no alvo; antes dela feita, o pre-commit não é exigido
HARNESS_SUBSTAGE = "validate.5"
PRECOMMIT_PROBE = "pre-commit"
# mover-para-fabrica (0.19.x/0.20.0 → árvore canônica): inventário, grafo e roteiros por agente moravam em `regeneracao/` e
# são de USO (o destino vem do mapa único, pelo nome lógico); o resto da zona e as saídas da árvore vão para a fábrica
CONHECIMENTO_EM_REGENERACAO = (("inventario.json5", "facts/inventory.json5"), ("grafo.json5", "facts/graph.json5"),
                               ("roteiros", "playbooks"))
RASTRO_FORA_DAS_ZONAS = ("fonte", "docs", "LEIA-ME.md", "sanitize.json5")
KIND_FABRICA = "mover-para-fabrica"
_FAB_SIM = {}                                  # alvo-simulação → raiz temporária da fábrica (dry-runs do plano)
# U-2: fora do backup — clones de exame (com .git) e repositórios aninhados; listados em manifest.json5 `excluded`
BACKUP_EXCLUDE_TOP = ("tmp",)
BACKUP_EXCLUDE_ANY = (".git",)
# pastas das zonas (mapa único) que o upgrade conhece: trabalho/copias/ (backups de upgrades anteriores à pasta da
# fábrica; o backup novo mora em `fabrica:`, FAB_BK) e trabalho/temporario/ (tmp); nomes antigos `backups`/`tmp` só em
# alvo ainda no layout antigo
BK = zonas.pasta("backups")
# o backup do upgrade mora na pasta da fábrica (fora do repositório): rótulo portável `fabrica:copias/upgrade-…`
FAB_BK = FAB_PREFIXO + (zonas.destino_fabrica(BK) or BK)
TMPZ = zonas.pasta("tmp")
BK_KEEP = ("backups", BK)                    # nunca copiados para o backup nem apagados na restauração
TMP_EXCLUDE = ("tmp", TMPZ)                  # fora do backup, listados em `excluded`
# mover-para-zonas: o MECANISMO do layout antigo (bin/ e harness/, exceto o config.json5) não é movido — o `harness`
# reinstala em motor/; os dados vão pelo mapa `pastas` (cslib.zonas)
MECANISMO_ANTIGO = ("bin", "harness")
MECANISMO_DADO = "harness/config.json5"
# listas do config.json5 em que cada caminho `.swarm/<antigo>` ganha o equivalente das zonas (os antigos ficam: fail-closed)
CONFIG_LISTAS = ("protected", "frozen_paths", "lead_write_allow")
# dados por agente cujo arquivo leva o nome do agente (pasta lógica → `reviewer.*` vira `revisor.*`)
POR_AGENTE = ("knowledge/invariants", "playbooks", "state/memory/agents", "memory/agents")
AGENTE_ANTIGO, AGENTE_NOVO = "reviewer", "revisor"
_SWARM_REF = re.compile(r"(?<![A-Za-z0-9_./\-])((?:\./)?)\.swarm/([A-Za-z0-9_.\-/]*[A-Za-z0-9_])(/?)")
# U-5: DADOS preservados que alimentam o emit (dentro da pasta). O rename-dir traduz neles SÓ o prefixo de caminho da
# pasta legada desta skill (`.specialists/…` → `.swarm/…`) ANTES do emit; o original fica no backup do upgrade e o
# que foi traduzido vai para o upgrade_history (`translated`).
EMIT_DATA = ("team.json5", "team.json", os.path.join("knowledge", "deps.json5"), os.path.join("knowledge", "deps.json"),
             os.path.join("knowledge", "collision.json5"), os.path.join("knowledge", "collision.json"))
_LEGACY_PREFIX_RE = re.compile(r"(?<![A-Za-z0-9_./\-])((?:\./)?)" + re.escape(LEGACY) + r"/")
# U-4: resíduo PRÓPRIO da skill numa pasta nova junto do legado (gravado por um comando rodado no alvo ainda legado):
# descartável; qualquer outro conteúdo em .swarm/ continua recusado por rename_conflict.
OWN_RESIDUE = (os.path.join("state", "selftest.json5"), os.path.join(".engine", "selftest.json5"),
               os.path.join("state", "selftest.json"), os.path.join(".engine", "selftest.json"))
# U-3: quantas linhas do comando que falhou o progresso mostra (cabeça + cauda; nunca só a cauda)
FAIL_HEAD, FAIL_TAIL = 40, 20


# ------------------------------------------------------------------ layout (pasta nova × legado)

def legacy_root(target):
    return os.path.join(target, LEGACY)


def zp(sp, rel):
    """Caminho de `rel` (nome LÓGICO, relativo à pasta `sp`) onde ele está HOJE: nas zonas se lá existe; senão no
    layout antigo; nenhum dos dois existe → o das zonas (onde seria gravado)."""
    novo, antigo = os.path.join(sp, *zonas.pasta(rel).split("/")), os.path.join(sp, *rel.split("/"))
    return antigo if (os.path.lexists(antigo) and not os.path.lexists(novo)) else novo


def is_legacy(target):
    """True se o estado do alvo ainda está no diretório legado (pasta nova sem run.json5, antigo ou das zonas)."""
    lg = legacy_root(target)
    sd = paths.specialists_dir(target)
    return (os.path.isdir(lg) and not os.path.islink(lg)
            and not os.path.isfile(os.path.join(sd, "run.json5"))
            and not os.path.isfile(os.path.join(sd, *zonas.pasta("run.json5").split("/"))))


def state_root(target):
    """Pasta de estado VIGENTE do alvo: o legado enquanto o rename-dir não rodou; senão paths.STATE_DIR."""
    return legacy_root(target) if is_legacy(target) else paths.specialists_dir(target)


def _at(target, rel):
    """Caminho absoluto de um rel escrito com o nome NOVO, onde ele está HOJE (no legado antes do rename-dir)."""
    parts = os.path.normpath(rel).split(os.sep)
    if parts and parts[0] == NEW and is_legacy(target):
        parts[0] = LEGACY
    return os.path.join(target, *parts)


def read_run(target):
    from cslib import json5io
    p = zp(state_root(target), "run.json5")
    return json5io.read(p) if os.path.isfile(p) else None


def check_rename_action(a):
    """rename-dir só move o legado DESTA skill (LEGACY → NEW). Qualquer outra pasta → CsError (exit 2)."""
    extra = sorted(k for k in a if k not in ("kind", "from", "to"))
    src, dst = a.get("from", LEGACY), a.get("to", NEW)
    if extra or src != LEGACY or dst != NEW:
        raise CsError("rename-dir recusado: só renomeia %s/ → %s/ (pedido: from=%r to=%r%s)"
                      % (LEGACY, NEW, a.get("from"), a.get("to"), (", chaves extras %s" % extra) if extra else ""),
                      "rename-dir não aceita outra pasta; corrija references/migrations.json5")
    return {"kind": "rename-dir"}


def own_residue(target):
    """→ [rel] se a pasta nova (junto do legado) contém SÓ resíduo próprio da skill (OWN_RESIDUE, ex.: o
    selftest.json5 de um `cs.py harness selftest` rodado no alvo legado); None se tem qualquer outra coisa."""
    new = paths.specialists_dir(target)
    if os.path.islink(new) or not os.path.isdir(new):
        return None
    found = []
    for d, dirs, files in os.walk(new):
        if any(os.path.islink(os.path.join(d, x)) for x in dirs):
            return None
        for f in files:
            rel = os.path.relpath(os.path.join(d, f), new)
            if rel not in OWN_RESIDUE or os.path.islink(os.path.join(d, f)):
                return None
            found.append(rel)
    return sorted(found)


def _drop_own_residue(target):
    """Remove a pasta nova quando ela só tem resíduo próprio (conferido de novo aqui). → [rel] removidos."""
    found = own_residue(target)
    if found is None or not is_legacy(target):
        return []
    shutil.rmtree(paths.specialists_dir(target))
    return found


def rename_conflict(target):
    """→ motivo (str) se o rename-dir não pode mover o legado sem mesclar às cegas; None se pode."""
    lg, new = legacy_root(target), paths.specialists_dir(target)
    if os.path.islink(lg):
        return "%s/ é symlink; mova à mão" % LEGACY
    if not os.path.lexists(new):
        return None
    if own_residue(target) is not None:
        return None                                      # só resíduo próprio: o rename-dir o descarta
    if os.path.islink(new) or not os.path.isdir(new):
        return "%s existe e não é diretório" % NEW
    if os.path.lexists(os.path.join(new, "instance.json")):
        return ("%s/instance.json de OUTRO harness junto do legado %s/: o upgrade não mescla dois harness "
                "(veja `cs.py init --replace-harness`)" % (NEW, LEGACY))
    if os.listdir(new):
        return "%s/ já existe com conteúdo junto do legado %s/: o upgrade não mescla às cegas" % (NEW, LEGACY)
    return None


# ------------------------------------------------------------------ trava de escrita do upgrade (CA-07)
# Toda escrita do upgrade na pasta gerada passa por `paths.ensure_inside_specialists` (a trava dos estágios) e, na pasta
# da fábrica, pela trava da fábrica — conferidas ANTES de mover qualquer coisa (o plano devolve a recusa como conflito:
# exit 3, nada escrito) e de novo no ponto da escrita. Fora da pasta gerada (raízes que o plano lista e o
# --include-emitted libera) o pai resolvido tem de ficar dentro do alvo.

TRAVA = "trava de escrita"
TRAVA_HINT = ("o upgrade só escreve em <alvo>/%s/ e na pasta da fábrica DESTE alvo (sem symlink para fora nem `..`); "
              "desfaça o symlink e rode de novo" % NEW)


def _rot(base, path, prefixo=""):
    """Rótulo portável de `path`: relativo a `base` (com `prefixo`) se está lexicalmente sob ela; senão o caminho."""
    b, p = os.path.abspath(base), os.path.abspath(path)
    if p == b or p.startswith(b.rstrip(os.sep) + os.sep):
        return prefixo + os.path.relpath(p, b).replace(os.sep, "/")
    return path


def _dentro_real(base, path, link=False):
    """→ None se `path`, com o PAI resolvido (symlinks), fica sob o `base` REAL e não é symlink; senão o motivo. `link`:
    a operação é sobre o PRÓPRIO link (movê-lo/apagá-lo, nunca escrever por ele), então o item pode ser symlink."""
    real = os.path.realpath(base)
    pai = os.path.realpath(os.path.dirname(os.path.abspath(path)))
    full = os.path.join(pai, os.path.basename(path))
    if not link and os.path.islink(full):
        return "recusa escrever por symlink"
    if not (full == real or full.startswith(real.rstrip(os.sep) + os.sep)):
        return "resolve fora de %s (%s)" % (os.path.basename(base.rstrip("/\\")) or base, full)
    return None


def _recusa_swarm(target, path, link=False, sp=None):
    """Pré-checagem PURA (não cria nada) da trava da pasta gerada → motivo (str) | None. `sp`: a pasta vigente (padrão
    `state_root`). Na `.swarm/` a decisão é de `paths.ensure_inside_specialists`, a mesma trava dos estágios."""
    sp = sp or state_root(target)
    base = os.path.dirname(os.path.abspath(sp)) if target is None else target
    why = _dentro_real(sp, path, link)
    if why is None and not link and target is not None \
            and os.path.abspath(sp) == os.path.abspath(paths.specialists_dir(target)):
        if fabrica.aponta_para_fabrica(target, path):
            why = "aponta para a pasta da fábrica, não para %s/" % NEW
        else:
            try:
                paths.ensure_inside_specialists(target, path)
            except CsError as exc:
                why = exc.message
    return None if why is None else "%s: %s — %s" % (TRAVA, _rot(base, path), why)


def _recusa_fab(target, path, fab_raiz=None):
    """Pré-checagem PURA da trava da fábrica: o mesmo que `fabrica.ensure_inside_fabrica`, sem o `garantir` (não cria a
    pasta da fábrica — nem a real, nem a da simulação do plano em `fab_raiz`). → motivo (str) | None."""
    nome = fabrica.nome_da_pasta(target)
    if fab_raiz:
        fab, real_fab = os.path.join(fab_raiz, nome), os.path.join(os.path.realpath(fab_raiz), nome)
    else:
        fab, real_fab = fabrica.pasta_fabrica(target), fabrica.pasta_fabrica_real(target)
    rot = _rot(fab, path, FAB_PREFIXO)
    if os.path.islink(fab):
        return "%s: %s — a pasta da fábrica é um symlink (%s)" % (TRAVA, rot, fab)
    if os.path.lexists(fab) and not os.path.isdir(fab):
        return "%s: %s — a pasta da fábrica não é uma pasta (%s)" % (TRAVA, rot, fab)
    pai = os.path.realpath(os.path.dirname(os.path.abspath(path)))
    full = os.path.join(pai, os.path.basename(path))
    if os.path.islink(full):
        return "%s: %s — recusa escrever por symlink" % (TRAVA, rot)
    if not (full == real_fab or full.startswith(real_fab + os.sep)):
        return "%s: %s — resolve fora da pasta da fábrica deste alvo (%s)" % (TRAVA, rot, full)
    return None


def _recusa_alvo(target, path, link=False):
    """Escrita FORA da pasta gerada (raízes que o plano lista; --include-emitted): o pai resolvido fica no alvo."""
    why = _dentro_real(target, path, link)
    return None if why is None else "%s: %s — %s" % (TRAVA, _rot(target, path), why)


def _trava(*motivos):
    """Ponto da escrita: algum motivo de recusa → CsError (nada escrito por esta chamada)."""
    ruins = [m for m in motivos if m]
    if ruins:
        raise CsError("upgrade recusado: %s" % "; ".join(ruins[:4]), TRAVA_HINT)


def _trava_escrita(target, path, sp=None, link=False):
    """Trava no ponto da escrita de um item `path` (e do temporário ao lado, se houver): sob a pasta gerada → a trava
    da pasta gerada; senão → dentro do alvo. Recusa → CsError."""
    sp = sp or state_root(target)
    if _rot(sp, path) != path:
        _trava(_recusa_swarm(target, path, link=link, sp=sp))
    else:
        _trava(_recusa_alvo(target, path, link=link))


def _walk_items(base, rel_base):
    """[(abs, rel)] de arquivos e symlinks sob base (sem seguir symlinks; sem __pycache__)."""
    if not os.path.isdir(base) or os.path.islink(base):
        return [(base, rel_base)]
    out = []
    for d, dirs, files in os.walk(base):
        links = [x for x in dirs if os.path.islink(os.path.join(d, x))]
        dirs[:] = [x for x in dirs if x != "__pycache__" and x not in links]
        for f in files + links:
            p = os.path.join(d, f)
            out.append((p, rel_base + "/" + os.path.relpath(p, base).replace(os.sep, "/")))
    return out


def rename_targets(target, inside_root=None, include_emitted=True):
    """[(abs, rel)] que o rename-dir reescreve (citam o legado em texto ou no destino do symlink): o MECANISMO
    dentro da pasta (bin/, harness/) e as raízes fora dela (harness/emit/plataformas). Produto não é tocado;
    dados/histórico dentro da pasta (ledgers com cadeia de hash, memória, board) também não.
    include_emitted=False: pula os arquivos do manifesto do emit (gerados; o emit é quem os reescreve)."""
    root_in = inside_root or state_root(target)
    cands = [(os.path.join(root_in, sub), "%s/%s" % (NEW, sub)) for sub in RENAME_INSIDE]
    for r in _dedupe_roots(list(OUTSIDE_ROOTS) + list(RENAME_ROOTS) + _emit_manifest_paths(target)):
        cands.append((os.path.join(target, r), r.replace(os.sep, "/")))
    emitted = set() if include_emitted else set(
        os.path.normpath(x).replace(os.sep, "/") for x in _emit_manifest_paths(target))
    out = {}
    for base, rel_base in cands:
        if not os.path.lexists(base):
            continue
        for p, rel in _walk_items(base, rel_base):
            if rel in emitted:
                continue
            if os.path.islink(p):
                if _LEGACY_RE.search(os.readlink(p)):
                    out[rel] = p
                continue
            try:
                with open(p, "rb") as fh:
                    txt = fh.read().decode("utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            if _LEGACY_RE.search(txt):
                out[rel] = p
    return [(out[k], k) for k in sorted(out)]


def _rewrite(p, target=None):
    """Reescreve o caminho legado em `p` (texto ou destino do symlink). `target`: trava no ponto da escrita — sob a
    pasta gerada, a trava dela (o item e o temporário); fora, o pai resolvido fica no alvo."""
    if target is not None:
        _trava_escrita(target, p, link=os.path.islink(p))
        if not os.path.islink(p):
            _trava_escrita(target, p + ".cs-rename.tmp")
    if os.path.islink(p):
        dst = _LEGACY_RE.sub(NEW, os.readlink(p))
        os.unlink(p)
        os.symlink(dst, p)
        return
    mode = os.stat(p).st_mode & 0o7777
    with open(p, "rb") as fh:
        txt = fh.read().decode("utf-8")
    tmp = p + ".cs-rename.tmp"
    with open(tmp, "wb") as fh:
        fh.write(_LEGACY_RE.sub(NEW, txt).encode("utf-8"))
    os.chmod(tmp, mode)
    os.replace(tmp, p)


def rewrite_legacy_refs(target, include_emitted=True):
    """Reescreve o caminho legado no mecanismo e fora da pasta (idempotente). → [rel reescritos].
    include_emitted=False: não toca os emitidos do manifesto (reemita em vez de editar: G7 compara o hash)."""
    done = []
    for p, rel in rename_targets(target, paths.specialists_dir(target), include_emitted=include_emitted):
        _rewrite(p, target)
        done.append(rel)
    return done


def emit_data_with_legacy(sp):
    """[rel] dos dados que alimentam o emit (EMIT_DATA, sob a pasta `sp`) que citam o prefixo legado."""
    out = []
    for rel in EMIT_DATA:
        p = zp(sp, rel)
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        try:
            with open(p, "rb") as fh:
                txt = fh.read().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if _LEGACY_PREFIX_RE.search(txt):
            out.append(rel)
    return out


def translate_emit_data(sp):
    """U-5: traduz `.specialists/…` → `.swarm/…` (só o prefixo de caminho da pasta legada desta skill) nos dados que
    alimentam o emit, sob a pasta `sp` (já renomeada). → [{path, n}] traduzidos (rel ao alvo, com o nome novo)."""
    done = []
    for rel in emit_data_with_legacy(sp):
        p = zp(sp, rel)
        _trava(_recusa_swarm(None, p, sp=sp), _recusa_swarm(None, p + ".cs-rename.tmp", sp=sp))
        mode = os.stat(p).st_mode & 0o7777
        with open(p, "rb") as fh:
            txt = fh.read().decode("utf-8")
        new_txt, n = _LEGACY_PREFIX_RE.subn(lambda m: m.group(1) + NEW + "/", txt)
        tmp = p + ".cs-rename.tmp"
        with open(tmp, "wb") as fh:
            fh.write(new_txt.encode("utf-8"))
        os.chmod(tmp, mode)
        os.replace(tmp, p)
        done.append({"path": "%s/%s" % (NEW, rel.replace(os.sep, "/")), "n": n})
    return done


def do_rename(target, say, record=None):
    """Move LEGACY → NEW (sem mesclar) e reescreve os caminhos do mecanismo. Dados/histórico vão intactos, exceto
    o prefixo do caminho legado nos dados que alimentam o emit (EMIT_DATA): traduzido ANTES do emit e registrado em
    `record["translated"]` (o original fica no backup do upgrade)."""
    lg, new = legacy_root(target), paths.specialists_dir(target)
    if not os.path.isdir(lg) or os.path.islink(lg) or not is_legacy(target):
        say("    rename-dir: nada a renomear (o alvo já está em %s/)" % NEW)
        return True, ""
    why = rename_conflict(target)
    if why:
        return False, "rename-dir: " + why
    dropped = _drop_own_residue(target)
    if dropped:
        say("    rename-dir: resíduo próprio descartado em %s/: %s" % (NEW, ", ".join(dropped)))
    if os.path.isdir(new):
        os.rmdir(new)                                    # vazio (conferido em rename_conflict)
    os.rename(lg, new)
    done = rewrite_legacy_refs(target)
    say("    rename-dir: %s/ → %s/ (%d caminho(s) reescrito(s) no mecanismo)" % (LEGACY, NEW, len(done)))
    tr = translate_emit_data(new)
    if tr:
        say("    rename-dir: caminho legado %s/ → %s/ traduzido nos dados do emit: %s"
            % (LEGACY, NEW, ", ".join("%s (%d)" % (t["path"], t["n"]) for t in tr)))
    if record is not None:
        record["translated"] = tr
        if dropped:
            record["dropped_residue"] = ["%s/%s" % (NEW, r.replace(os.sep, "/")) for r in dropped]
    return True, ""


def _simulate_rename(target):
    """Cópia descartável do alvo (sem .git, vendor, backups e tmp) com o rename-dir, o mover-para-zonas e o
    mover-para-fabrica (numa fábrica temporária) aplicados (quando o alvo precisa deles): os --dry-run de harness/emit rodam nela, porque no alvo real o layout antigo faria o
    install recusar. → (tmp, sim)."""
    import tempfile
    tmp = tempfile.mkdtemp(prefix="cs-upgrade-plan-")
    sim = os.path.join(tmp, "t")

    def ignore(d, names):
        rel = os.path.relpath(d, target)
        skip = set(n for n in names if n in paths.VENDOR_DIRS or n == "__pycache__")
        if rel == ".":
            skip.add(".git")
        elif rel in (LEGACY, NEW):
            skip |= set(["backups", "tmp"])
        elif rel == os.path.join(NEW, "trabalho"):
            skip |= set([os.path.basename(BK), os.path.basename(TMPZ)])
        return skip & set(names)
    try:
        shutil.copytree(target, sim, symlinks=True, ignore=ignore)
        gh = os.path.join(target, ".git", "hooks", "pre-commit")
        if os.path.lexists(gh):
            _copy(gh, os.path.join(sim, ".git", "hooks", "pre-commit"))
        if is_legacy(sim):
            _drop_own_residue(sim)
            os.rename(os.path.join(sim, LEGACY), os.path.join(sim, NEW))
            rewrite_legacy_refs(sim)
            translate_emit_data(os.path.join(sim, NEW))
        if layout_antigo(sim):
            do_mover(sim, lambda _s: None)
        fab_sim = os.path.join(tmp, "fabrica")     # a fábrica da cópia é descartável: o alvo real não é tocado
        os.makedirs(fab_sim)
        _FAB_SIM[sim] = fab_sim
        if _tem_rastro(state_root(sim)):
            ok, why = do_fabrica(sim, lambda _s: None, fab_raiz=fab_sim)
            if not ok:
                raise CsError(why)
    except Exception:
        _FAB_SIM.pop(os.path.join(tmp, "t"), None)
        shutil.rmtree(tmp, ignore_errors=True)
        raise
    return tmp, sim


# ------------------------------------------------------------------ mover-para-zonas

def _entradas_antigas(sp):
    """[nome] das entradas de topo de `sp` que o mapa de zonas leva para outro lugar (o layout de antes da 0.19.0).
    Pasta já nova, fixa (`.engine`, `instance.json`) ou fora do mapa fica."""
    if not os.path.isdir(sp) or os.path.islink(sp):
        return []
    pais = set(k.split("/")[0] for k in zonas.mapa() if "/" in k)   # `emit/manifest.json5`: o topo `emit` tem filho mapeado
    out = []
    for n in sorted(os.listdir(sp)):
        if zonas.pasta(n) != n:
            out.append(n)
        elif n in pais and os.path.isdir(os.path.join(sp, n)) and not os.path.islink(os.path.join(sp, n)):
            if any(zonas.pasta(rel) != rel for _, rel in _walk_items(os.path.join(sp, n), n)):
                out.append(n)
    return out


def layout_antigo(target):
    """True se a pasta de estado vigente do alvo ainda tem entradas no layout anterior às zonas."""
    return bool(_entradas_antigas(state_root(target)))


def _sha(p):
    import hashlib
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _mecanismo(rel):
    return rel.split("/")[0] in MECANISMO_ANTIGO and rel != MECANISMO_DADO


def _nomes_do_manifesto(texto):
    """Texto do MANIFEST.json5 do motor antigo → set dos nomes em `files` (ilegível/ausente: vazio)."""
    from cslib import json5io
    try:
        m = json5io.loads(texto) if texto is not None else {}
    except Exception:  # manifesto ilegível: fica só com as listas da skill (o resto vira arquivo do usuário)
        return set()
    return set(str(k) for k in ((m.get("files") or {}) if isinstance(m, dict) else {}))


def _manifesto_antigo(sp, target=None):
    """→ (nomes que o motor antigo instalou, aviso | None, suspeitos). Alvo git (finding A, revisão c2): vale o
    manifesto do HEAD; se o da árvore difere (editado sem commit), o que SÓ a versão editada lista e está commitado
    no HEAD é arquivo do usuário (`suspeitos`, rel sob harness/) — nunca é apagado nem tem a remoção atestada. Sem
    git (ou sem `target`): o manifesto da árvore, como antes."""
    p = os.path.join(sp, "harness", "MANIFEST.json5")
    try:
        with open(p, "rb") as fh:
            raw = fh.read()
    except OSError:
        raw = None
    arvore = _nomes_do_manifesto(raw.decode("utf-8", "replace") if raw is not None else None)
    if target is None:
        return arvore, None, set()
    _engine()
    import attest
    if attest.git_dir(target) is None:
        return arvore, None, set()
    rel_m = os.path.relpath(p, target).replace(os.sep, "/")
    head = attest.head_blob(target, rel_m)
    if raw == head:
        return arvore, None, set()
    do_head = _nomes_do_manifesto(head.decode("utf-8", "replace") if head is not None else None)
    rel_h = rel_m[:-len("MANIFEST.json5")]
    suspeitos = set("harness/" + n for n in sorted(arvore - do_head)
                    if "/" not in n and attest.head_blob(target, rel_h + n) is not None)
    # o que só a versão editada lista e NÃO está no HEAD segue do motor (não é arquivo commitado da Ana)
    nomes = do_head | set(n for n in arvore - do_head if "harness/" + n not in suspeitos)
    aviso = None
    if suspeitos:
        aviso = ("%s difere do HEAD (editado sem commit): vale o do HEAD; o que só a versão editada lista é "
                 "arquivo do usuário: %s" % (rel_m, ", ".join("%s/%s" % (NEW, r) for r in sorted(suspeitos))))
    return nomes, aviso, suspeitos


def _listas_da_skill():
    """→ (nomes em harness/, nomes em bin/) que a skill ATUAL instala (listas do install e binários novos de
    nomes.json5). Não é prova do que o motor ANTIGO instalou — ver `_suspeitos_das_listas`."""
    harness, bins = set(), set()
    try:
        from harness import install as hinstall
        harness.update(hinstall.ENGINE_FILES)
        harness.update(n for _, n in hinstall.DATA_FILES)
        bins.update(hinstall.BINS)
    except ImportError:
        pass
    bins.update(_nomes().novos("binarios"))
    return harness, bins


def _suspeitos_das_listas(sp, target=None):
    """→ set de rel (sob harness/ ou bin/) que SÓ as listas da skill atual chamam de "do motor" e que estão
    commitados no HEAD de um alvo git cujo motor antigo tem MANIFEST (no HEAD ou na árvore) — finding 1, revisão c3:
    arquivo da Ana com nome do motor NOVO não é do motor antigo. Sem git, sem `target` ou sem manifesto antigo: vazio
    (as listas valem, como antes)."""
    if target is None:
        return set()
    _engine()
    import attest
    if attest.git_dir(target) is None:
        return set()
    p = os.path.join(sp, "harness", "MANIFEST.json5")
    rel_m = os.path.relpath(p, target).replace(os.sep, "/")
    if not os.path.isfile(p) and attest.head_blob(target, rel_m) is None:
        return set()
    antigo_h = {"MANIFEST.json5", ".gitignore"} | _manifesto_antigo(sp, target)[0]
    antigo_b = set(_nomes().antigos("binarios"))
    novo_h, novo_b = _listas_da_skill()
    base = rel_m[:-len("harness/MANIFEST.json5")]
    out = set()
    for top, nomes in (("harness", novo_h - antigo_h), ("bin", novo_b - antigo_b)):
        for n in sorted(nomes):
            if attest.head_blob(target, "%s%s/%s" % (base, top, n)) is not None:
                out.add("%s/%s" % (top, n))
    return out


def _instalados_pelo_motor(sp, target=None):
    """→ (nomes em harness/, nomes em bin/) que o MOTOR (antigo ou atual) instala: o manifesto do motor antigo
    (`harness/MANIFEST.json5`; alvo git: o do HEAD — `_manifesto_antigo`), os binários antigos e as listas do install
    da skill atual (`_listas_da_skill`) — menos o que, no alvo git com manifesto antigo, só essas listas cobrem e está
    commitado no HEAD (`_suspeitos_das_listas`: arquivo do usuário). O resto de bin/ e harness/ é do usuário."""
    harness = {"MANIFEST.json5", ".gitignore"}
    harness.update(_manifesto_antigo(sp, target)[0])
    bins = set(_nomes().antigos("binarios"))
    novo_h, novo_b = _listas_da_skill()
    susp = _suspeitos_das_listas(sp, target)
    harness.update(n for n in novo_h if "harness/" + n not in susp)
    bins.update(n for n in novo_b if "bin/" + n not in susp)
    return harness, bins


def _do_motor(rel, instalados):
    """True se `rel` (sob bin/ ou harness/, exceto o config.json5) foi instalado pelo motor."""
    if not _mecanismo(rel):
        return False
    harness, bins = instalados
    partes = rel.split("/")
    if partes[0] == "bin":
        return len(partes) == 2 and partes[1] in bins
    if len(partes) == 2:
        return partes[1] in harness
    if partes[1] == "__pycache__":
        return True
    return (len(partes) == 3 and partes[1] == "adapters" and partes[2].endswith(".md")
            and partes[2][:-3] in ADVISORY)


def mover_plano(sp, target=None):
    """→ {moves: [(rel antigo, rel novo)], dirs: [(top, destino)] (diretório inteiro, sem conflito possível),
    mecanismo: n arquivos que o `harness` reinstala, removidos: [rel] desses, usuario: [rel] de arquivo do usuário em
    bin/ ou harness/ (vai para a zona), restos: [rel] sem entrada no mapa, conflitos: [texto], manifesto: aviso | None
    e suspeitos: [rel] (manifesto antigo editado sem commit — `_manifesto_antigo`), suspeitos_listas: [rel] (nome que
    só o motor atual instala, commitado no HEAD — `_suspeitos_das_listas`: o destino na zona é o que o `harness`
    reinstala, então vira conflito e o upgrade recusa sem escrever)}. Só leitura."""
    mapa = zonas.mapa()
    plano = {"moves": [], "dirs": [], "mecanismo": 0, "removidos": [], "usuario": [], "restos": [], "conflitos": [],
             "manifesto": None, "suspeitos": [], "suspeitos_listas": []}
    instalados = None
    for top in _entradas_antigas(sp):
        base = os.path.join(sp, top)
        if top in MECANISMO_ANTIGO:
            if instalados is None:
                instalados = _instalados_pelo_motor(sp, target)
                _, plano["manifesto"], susp = _manifesto_antigo(sp, target)
                plano["suspeitos"] = sorted(susp)
                plano["suspeitos_listas"] = sorted(_suspeitos_das_listas(sp, target))
            for p, rel in _walk_items(base, top):
                if _do_motor(rel, instalados):
                    plano["mecanismo"] += 1
                    plano["removidos"].append(rel)
                elif rel in plano["suspeitos_listas"]:
                    # finding 1 (revisão c3): arquivo commitado da Ana com nome do motor NOVO — não é do motor antigo
                    # (nunca apagado) e não cabe na zona: o `harness` reinstala exatamente esse caminho
                    plano["conflitos"].append(
                        "%s/%s é arquivo commitado do usuário (fora do MANIFEST.json5 do HEAD e dos binários antigos) "
                        "com o nome que o motor atual instala em %s/%s" % (NEW, rel, NEW, zonas.pasta(rel)))
                else:
                    if rel != MECANISMO_DADO:
                        plano["usuario"].append(rel)
                    _plano_item(sp, plano, rel)
            continue
        dest = zonas.pasta(top)
        if (os.path.isdir(base) and not os.path.islink(base) and not os.path.lexists(os.path.join(sp, dest))
                and not any(k.startswith(top + "/") for k in mapa)):
            why = _recusa_swarm(target, os.path.join(sp, *dest.split("/")), sp=sp)
            if why:
                plano["conflitos"].append(why)
            plano["dirs"].append((top, dest))
            continue
        for p, rel in _walk_items(base, top):
            _plano_item(sp, plano, rel)
    return plano


def _plano_item(sp, plano, rel):
    dest = zonas.pasta(rel)
    if dest == rel:
        plano["restos"].append(rel)
        return
    d = os.path.join(sp, *dest.split("/"))
    s = os.path.join(sp, *rel.split("/"))
    # trava (CA-07): origem e destino resolvem dentro da pasta gerada; zona da fábrica inteira por symlink não vira
    # symlink na zona (o upgrade grava nela depois: backup, stash da restauração)
    for why in (_recusa_swarm(None, s, link=True, sp=sp), _recusa_swarm(None, d, sp=sp)):
        if why:
            plano["conflitos"].append(why)
    if os.path.islink(s) and dest in zonas.fabrica_zonas():
        plano["conflitos"].append("%s: %s/%s é symlink e iria para a zona %s/%s inteira: o upgrade não move por "
                                  "symlink" % (TRAVA, NEW, rel, NEW, dest))
    if os.path.lexists(d):
        s = os.path.join(sp, *rel.split("/"))
        if (os.path.isfile(s) and os.path.isfile(d) and not os.path.islink(s) and not os.path.islink(d)
                and _sha(s) == _sha(d)):
            plano["moves"].append((rel, dest))           # idêntico: a cópia antiga é descartada
        else:
            plano["conflitos"].append("%s/%s e %s/%s existem e diferem" % (NEW, rel, NEW, dest))
        return
    plano["moves"].append((rel, dest))


def mover_conflito(target):
    """→ motivo (str) se o mover-para-zonas não pode mover sem sobrescrever dado; None se pode."""
    sp = state_root(target)
    if not _entradas_antigas(sp):
        return None
    why = agente_conflito(sp)
    if why:
        return "mover-para-zonas: " + why
    c = mover_plano(sp, target)["conflitos"]
    if c:
        return "mover-para-zonas: %s (o upgrade não sobrescreve dado; resolva à mão)" % "; ".join(c[:4])
    return None


def mover_linhas(target):
    """Linhas do plano (dentro da pasta gerada) para o mover-para-zonas, pelo mapa."""
    sp = state_root(target)
    plano = mover_plano(sp, target)
    out, vistos = [], set()
    for rel, dest in list(plano["dirs"]) + plano["moves"]:
        top = rel.split("/")[0]
        if top in MECANISMO_ANTIGO:
            continue
        partes = rel.split("/")
        # um item por pasta lógica (2 níveis nas pastas que o mapa divide); o resto vai pelo mesmo mapa. Item cujo
        # destino real não fica sob o destino da pasta (ex.: emit/manifest.json5, facts/inventory.json5) sai sozinho,
        # com o destino real.
        chave = "/".join(partes[:2]) if len(partes) > 2 and top in ("state", "facts") else top
        zc = zonas.pasta(chave)
        if zc == chave or not (dest == zc or dest.startswith(zc + "/")):
            chave, zc = rel, dest
        if chave in vistos:
            continue
        vistos.add(chave)
        out.append("%s/%s → %s/%s (move; bytes intactos)" % (NEW, chave, NEW, zc))
    if plano["mecanismo"]:
        out.append("%s/{%s}/ (mecanismo antigo, %d arquivo(s) instalados pelo motor): removido — o `harness` "
                   "reinstala em %s/motor/ (cópia no backup)" % (NEW, ",".join(MECANISMO_ANTIGO), plano["mecanismo"],
                                                                 NEW))
    for r in plano["usuario"]:
        out.append("%s/%s → %s/%s (arquivo do usuário, não instalado pelo motor: vai para a zona, bytes intactos)"
                   % (NEW, r, NEW, zonas.pasta(r)))
    if plano["manifesto"]:
        out.append("AVISO: %s (a remoção do caminho antigo não é atestada)" % plano["manifesto"])
    if _roster_com_agente_antigo(sp):
        out.append("%s/%s: agente `%s` → `%s` — AVISO: o roster muda e precisa de `cs.py team approve` de novo "
                   "(o registro humano antigo fica byte a byte)" % (NEW, zonas.pasta("team.json5"), AGENTE_ANTIGO,
                                                                   AGENTE_NOVO))
    for r in plano["restos"]:
        out.append("%s/%s (sem entrada no mapa de zonas: fica onde está)" % (NEW, r))
    if os.path.isfile(zp(sp, MECANISMO_DADO)):
        out.append("%s/%s → %s/%s (acrescenta os caminhos das zonas ao lado dos antigos e o protegido do motor atual "
                   "que faltar; atestado só se o de antes era o do HEAD)" % (NEW, MECANISMO_DADO, NEW,
                                                                            zonas.pasta(MECANISMO_DADO)))
    return out


_ROSTER_RX = re.compile(r"""(?m)^(\s*["']?name["']?\s*:\s*)(["'])%s\2""" % AGENTE_ANTIGO)


def _roster_com_agente_antigo(sp):
    """True se o roster (team.json5|team.json, zonas ou layout antigo) ainda tem o agente `reviewer`."""
    for rel in ("team.json5", "team.json"):
        p = zp(sp, rel)
        if os.path.isfile(p) and not os.path.islink(p):
            try:
                with open(p, "rb") as fh:
                    if _ROSTER_RX.search(fh.read().decode("utf-8")):
                        return True
            except (OSError, UnicodeDecodeError):
                continue
    return False


_NOME_RX = re.compile(r"""["']?name["']?\s*:\s*(["'])([^"'\n]+)\1""")


def agente_conflito(sp):
    """→ motivo (str) se o roster (team.json5|team.json, zonas ou layout antigo) declara o nome ANTIGO e o NOVO de um
    mesmo agente da tabela `agentes` de nomes.json5 (ex.: `reviewer` e `revisor`, dois gates distintos); None se não.
    Renomear daria um roster com nome duplicado, e o veredito histórico do antigo passaria a valer como o do novo
    (RNF-02: o FAIL de um seria apagado pelo PASS do outro). O upgrade não decide qual dos dois é qual: recusa."""
    pares = dict(_nomes()._en_pt("agentes")) or {AGENTE_ANTIGO: AGENTE_NOVO}
    for rel in ("team.json5", "team.json"):
        p = zp(sp, rel)
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        try:
            with open(p, "rb") as fh:
                nomes_ = set(m.group(2) for m in _NOME_RX.finditer(fh.read().decode("utf-8")))
        except (OSError, UnicodeDecodeError):
            continue
        for antigo, novo in sorted(pares.items()):
            if antigo in nomes_ and novo in nomes_:
                return ("o roster %s/%s declara os agentes `%s` e `%s`: renomear `%s` → `%s` deixaria dois `%s` "
                        "(e o veredito histórico de `%s` valeria como o do outro gate); renomeie um deles no roster "
                        "(ex.: `%s` → outro nome, e os registros desse agente) e rode o upgrade de novo"
                        % (NEW, os.path.relpath(p, sp).replace(os.sep, "/"), antigo, novo, antigo, novo, novo,
                           antigo, novo))
    return None


def _agente_files(sp):
    """[(abs antigo, abs novo)] dos arquivos por agente do `reviewer` (já nas zonas ou ainda no layout antigo)."""
    out = []
    for logical in POR_AGENTE:
        d = zp(sp, logical)
        if not os.path.isdir(d):
            continue
        for n in sorted(os.listdir(d)):
            if n.split(".")[0] == AGENTE_ANTIGO:
                novo = os.path.join(d, AGENTE_NOVO + n[len(AGENTE_ANTIGO):])
                if not os.path.lexists(novo):
                    out.append((os.path.join(d, n), novo))
    return out


def _nomes():
    eng = os.path.join(V.HERE, "harness", "engine")
    if eng not in sys.path:
        sys.path.insert(0, eng)
    import nomes
    return nomes


def _nome_antigo(rel):
    """True se o emitido `rel` (manifesto antigo) leva um nome que a 0.19.0 trocou: skill (inclusive a por agente e as
    removidas), arquivo fixo ou agente — tudo pela tabela única `nomes.json5`."""
    nm = _nomes()
    partes = rel.replace("\\", "/").split("/")
    if len(partes) >= 3 and partes[-1] == "SKILL.md" and partes[-3] == "skills":
        n = partes[-2]
        return nm.skill_removida(n) or nm.skill_pt(n) not in (None, n)
    if nm.arquivo_pt(rel) not in (None, rel):
        return True
    if len(partes) >= 2 and partes[-2] == "agents":
        return nm.agente_pt(partes[-1].split(".")[0]) is not None
    return False


def antigos_do_manifesto(target):
    """→ (apagar, editados): emitidos do manifesto antigo com nome antigo — `apagar` (gerados e intactos: o sha bate) e
    `editados` (mudados à mão: ficam, e o emit os acusa como órfãos para o humano decidir)."""
    apagar, editados = [], []
    for f in _emit_manifest_files(target):
        rel = f["path"]
        if not _nome_antigo(rel):
            continue
        p = os.path.join(target, rel)
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        if f.get("mode") == "owned" and f.get("sha256") == _sha(p):
            apagar.append(rel)
        else:
            editados.append(rel)
    return apagar, editados


def _apaga_antigos(target, say):
    apagar, editados = antigos_do_manifesto(target)
    _trava(*[_recusa_alvo(target, os.path.join(target, rel)) for rel in apagar])
    for rel in apagar:
        p = os.path.join(target, rel)
        os.unlink(p)
        d = os.path.dirname(p)
        while d != target and os.path.isdir(d) and not os.listdir(d):
            os.rmdir(d)
            d = os.path.dirname(d)
    if apagar:
        say("    mover-para-zonas: %d emitido(s) com nome antigo apagado(s) pelo manifesto antigo (skills, kernel, "
            "agente); o emit gera os novos" % len(apagar))
    for rel in editados:
        say("    AVISO: %s tem nome antigo mas foi editado à mão: ficou (o emit o acusa; apague ou migre à mão)" % rel)
    return apagar


def agente_outside(target):
    """[rel] fora da pasta gerada que o mover renomeia (caderno do agente `reviewer` → `revisor`)."""
    old = os.path.join(target, ".claude", "agent-memory", AGENTE_ANTIGO)
    new = os.path.join(target, ".claude", "agent-memory", AGENTE_NOVO)
    return [".claude/agent-memory/%s" % AGENTE_ANTIGO] if os.path.isdir(old) and not os.path.lexists(new) else []


def _prune_empty(base):
    if not os.path.isdir(base) or os.path.islink(base):
        return
    for d, dirs, files in os.walk(base, topdown=False):
        if not os.listdir(d):
            os.rmdir(d)


def _refs_para_zonas(txt):
    """Troca `.swarm/<caminho antigo>` pelo das zonas (mapa único; o mais longo vence). → (texto, n)."""
    n = [0]

    def sub(m):
        rel = m.group(2)
        novo = zonas.pasta(rel)
        if novo == rel:
            return m.group(0)
        n[0] += 1
        return "%s%s/%s%s" % (m.group(1), NEW, novo, m.group(3))
    return _SWARM_REF.sub(sub, txt), n[0]


def _escreve_texto(p, txt, sp=None):
    """Regrava o texto de `p` (temporário + replace). `sp`: a pasta gerada — trava no ponto da escrita (item e tmp)."""
    tmp = p + ".cs-zonas.tmp"
    if sp is not None:
        _trava(_recusa_swarm(None, p, sp=sp), _recusa_swarm(None, tmp, sp=sp))
    mode = os.stat(p).st_mode & 0o7777
    with open(tmp, "wb") as fh:
        fh.write(txt.encode("utf-8"))
    os.chmod(tmp, mode)
    os.replace(tmp, p)


def _sanitize():
    from sanitize import core as sanitize_core
    return sanitize_core


def gitignore_zonas(sp):
    """O `.gitignore` interno da pasta gerada (o que o sanitize grava) acompanha as zonas. → dict {path, texto (atual |
    None), novo (texto final | None = nada muda), trocadas [(antiga, nova)], faltam [entrada], pula (link/dir: não
    mexe)}. Uma linha é trocada só se o mapa único a leva para uma entrada de `sanitize.core.GITIGNORE_ENTRIES`
    (`tmp/` → `trabalho/temporario/`, `memory/index/` → ..., `backups/` → ...) — sem tabela própria de caminhos; toda
    outra linha (do usuário, comentário, negação) fica byte a byte e na ordem. Só leitura."""
    S = _sanitize()
    entradas = tuple(S.GITIGNORE_ENTRIES)
    p = os.path.join(sp, ".gitignore")
    info = {"path": p, "texto": None, "novo": None, "trocadas": [], "faltam": [], "pula": False}
    if os.path.islink(p) or (os.path.lexists(p) and not os.path.isfile(p)):
        info["pula"] = True
        return info
    if not os.path.isfile(p):
        info["faltam"] = list(entradas)
        return info
    with open(p, "rb") as fh:
        texto = fh.read().decode("utf-8", "surrogateescape")     # bytes do usuário voltam idênticos
    info["texto"] = texto
    linhas = texto.splitlines(True)

    def chave(s):
        return s.strip().strip("/")
    presentes = set(chave(l) for l in linhas if chave(l) and not l.strip().startswith(("#", "!")))
    out = []
    for l in linhas:
        s = l.strip()
        if not s or s.startswith(("#", "!")) or "*" in s:
            out.append(l)
            continue
        velho = s.strip("/")
        novo = zonas.pasta(velho)
        if novo == velho or novo + "/" not in entradas:
            out.append(l)
            continue
        info["trocadas"].append((s, novo + "/"))
        if novo in presentes:                     # a nova já está no arquivo: a antiga só sai (sem duplicar)
            continue
        presentes.add(novo)
        eol = l[len(l.rstrip("\r\n")):]
        out.append(("/" if s.startswith("/") else "") + novo + "/" + (eol or "\n"))
    corpo = "".join(out)
    info["faltam"] = [e for e in entradas if e.rstrip("/") not in presentes]
    if info["faltam"]:
        if corpo and not corpo.endswith("\n"):
            corpo += "\n"
        corpo += "".join(e + "\n" for e in info["faltam"])
    if corpo != texto:
        info["novo"] = corpo
    return info


def gitignore_linhas(sp):
    """Linha do plano ("muda dentro de .swarm/") para o `.gitignore` interno; [] se nada muda."""
    g = gitignore_zonas(sp)
    rel = "%s/.gitignore" % NEW
    if g["pula"]:
        return ["%s: não é arquivo comum (link/pasta): fica como está — AVISO: confira que %s/ e %s/ ficam fora do "
                "commit" % (rel, BK, TMPZ)]
    if g["texto"] is None:
        return ["%s: criado com as entradas locais das zonas (%s) — o backup do upgrade e o rascunho não entram no "
                "commit" % (rel, ", ".join(g["faltam"]))]
    if g["novo"] is None:
        return []
    partes = ["%s → %s" % (a, n) for a, n in g["trocadas"]] + ["+ %s" % e for e in g["faltam"]]
    return ["%s: acompanha as zonas (%s); as outras linhas ficam byte a byte" % (rel, "; ".join(partes))]


def aplica_gitignore_zonas(target, sp, say):
    """Grava o `.gitignore` interno nas zonas (idempotente). → True se escreveu."""
    g = gitignore_zonas(sp)
    rel = "%s/.gitignore" % NEW
    if g["pula"]:
        say("    AVISO: %s não é arquivo comum (link/pasta): não foi tocado; confira que %s/ e %s/ ficam fora do "
            "commit" % (rel, BK, TMPZ))
        return False
    if g["texto"] is None:
        _sanitize()._write_gitignore(target, g["path"], None, g["faltam"])
    elif g["novo"] is not None:
        from cslib import jsonio
        mode = os.stat(g["path"]).st_mode & 0o7777
        jsonio.write_bytes_atomic(g["path"], g["novo"].encode("utf-8", "surrogateescape"), target=target)
        os.chmod(g["path"], mode)
    else:
        return False
    say("    mover-para-zonas: %s %s (%s)" % (rel, "criado" if g["texto"] is None else "acompanha as zonas",
                                          ", ".join(["%s → %s" % t for t in g["trocadas"]]
                                                    + ["+ %s" % e for e in g["faltam"]])))
    return True


def _engine():
    eng = os.path.join(V.HERE, "harness", "engine")
    if eng not in sys.path:
        sys.path.insert(0, eng)


def _default_protected():
    _engine()
    import hcore
    return [x for x in hcore.DEFAULT_CONFIG.get("protected") or [] if isinstance(x, str)]


def _migra_config(sp, target):
    """config.json5 do harness: cada caminho `.swarm/<antigo>` das listas ganha o equivalente das zonas (os antigos
    ficam: o que o alvo protegia segue protegido). → n de caminhos acrescentados."""
    from cslib import json5io
    p = os.path.join(sp, *zonas.pasta(MECANISMO_DADO).split("/"))
    if not os.path.isfile(p) or os.path.islink(p):
        return 0
    cfg = json5io.read(p)
    if not isinstance(cfg, dict):
        return 0
    add = 0
    pref = NEW + "/"
    for chave in CONFIG_LISTAS:
        lst = cfg.get(chave)
        if not isinstance(lst, list):
            continue
        novo = []
        for it in lst:
            novo.append(it)
            if isinstance(it, str) and it.startswith(pref) and it != pref:
                eq = pref + zonas.pasta(it[len(pref):].rstrip("/")) + ("/" if it.endswith("/") else "")
                if eq != it and eq not in lst and eq not in novo:
                    novo.append(eq)
                    add += 1
        cfg[chave] = novo
    # o protegido do motor ATUAL que faltar (ex.: projeto/aprovacoes/, motor/): lido do DEFAULT_CONFIG do motor da
    # skill, só na lista que RESTRINGE (protected) — nunca nas que dão permissão
    if isinstance(cfg.get("protected"), list):
        for it in _default_protected():
            if it not in cfg["protected"]:
                cfg["protected"].append(it)
                add += 1
    if add:
        json5io.dump(cfg, p, "config.json5 do harness (protegido: só reinstalação ou edição humana fora do agente)",
                     target=target)
    return add


def _migra_agente(sp, target, record):
    """`reviewer` → `revisor`: o nome do agente no roster e os arquivos por agente. O registro humano do roster NÃO
    é reescrito: com o nome novo ele só vale de novo depois de `cs.py team approve`."""
    done = []
    if agente_conflito(sp):                 # roster já declara `revisor`: nunca produz nome duplicado (RNF-02)
        return done
    rx = _ROSTER_RX
    for rel in ("team.json5", "team.json"):
        p = zp(sp, rel)
        if os.path.isfile(p) and not os.path.islink(p):
            with open(p, "rb") as fh:
                txt = fh.read().decode("utf-8")
            new, n = rx.subn(lambda m: "%s%s%s%s" % (m.group(1), m.group(2), AGENTE_NOVO, m.group(2)), txt)
            if n:
                _escreve_texto(p, new, sp=sp)
                done.append("%s/%s (%d)" % (NEW, os.path.relpath(p, sp).replace(os.sep, "/"), n))
    pares = _agente_files(sp)
    fora = [(os.path.join(target, rel), os.path.join(target, ".claude", "agent-memory", AGENTE_NOVO))
            for rel in agente_outside(target)]
    _trava(*([_recusa_swarm(None, s, link=True, sp=sp) for s, _ in pares]
             + [_recusa_swarm(None, d, sp=sp) for _, d in pares]
             + [_recusa_alvo(target, s, link=True) for s, _ in fora] + [_recusa_alvo(target, d) for _, d in fora]))
    for src, dst in pares:
        os.rename(src, dst)
        done.append("%s/%s" % (NEW, os.path.relpath(dst, sp).replace(os.sep, "/")))
    for rel in agente_outside(target):
        os.rename(os.path.join(target, rel), os.path.join(target, ".claude", "agent-memory", AGENTE_NOVO))
        done.append(rel)
    if done:
        record["agente"] = done
    return done


def do_mover(target, say, record=None):
    """Ação mover-para-zonas: leva o layout antigo da pasta gerada para as zonas pelo mapa único (`cslib.zonas`).
    Dados vão por rename (bytes intactos, conferidos por sha depois); o mecanismo antigo (bin/, harness/) sai e o
    `harness` reinstala; refs de caminho nos dados do emit e o config.json5 são migrados; `reviewer` → `revisor`.
    Idempotente: sem entrada antiga, não faz nada."""
    sp = state_root(target)
    if not _entradas_antigas(sp):
        say("    mover-para-zonas: nada a mover (a pasta já segue as zonas)")
        aplica_gitignore_zonas(target, sp, say)
        return True, ""
    why = mover_conflito(target)
    if why:
        return False, why
    plano = mover_plano(sp, target)
    tops_antigos = _entradas_antigas(sp)
    antes = {}
    for rel, dest in plano["moves"]:
        p = os.path.join(sp, *rel.split("/"))
        if os.path.isfile(p) and not os.path.islink(p):
            antes[dest] = _sha(p)
    # atestado (finding 1): só o que veio de origem INTACTA contra o HEAD do alvo; lido ANTES de mover
    pares = [(NEW + "/" + rel, NEW + "/" + dest) for rel, dest in plano["moves"]]
    for top, dest in plano["dirs"]:
        for _, rel in _walk_items(os.path.join(sp, top), top):
            pares.append((NEW + "/" + rel, NEW + "/" + dest + rel[len(top):]))
    for rel in agente_outside(target):
        base = os.path.join(target, *rel.split("/"))
        novo = rel[:-len(AGENTE_ANTIGO)] + AGENTE_NOVO
        for _, r in _walk_items(base, rel):
            pares.append((r, novo + r[len(rel):]))
    atest = _origens_intactas(target, pares)
    # finding A (revisão c2): arquivo commitado que só o manifesto editado chama de "do motor" vai para a zona e a
    # remoção dele NÃO é atestada (o pre-commit segue recusando sem revisão humana)
    susp = set(NEW + "/" + r for r in plano["suspeitos"])
    atest["suspeitos"] = [(o, d) for o, d in atest["ok"] + atest["nao"] if o in susp]
    atest["ok"] = [(o, d) for o, d in atest["ok"] if o not in susp]
    atest["nao"] = [(o, d) for o, d in atest["nao"] if o not in susp]
    n = 0
    for top, dest in plano["dirs"]:
        os.makedirs(os.path.dirname(os.path.join(sp, *dest.split("/"))), exist_ok=True)
        os.rename(os.path.join(sp, top), os.path.join(sp, *dest.split("/")))
        n += 1
    for rel, dest in plano["moves"]:
        s, d = os.path.join(sp, *rel.split("/")), os.path.join(sp, *dest.split("/"))
        if os.path.lexists(d):
            os.unlink(s)                                  # idêntico (conferido no plano)
        else:
            os.makedirs(os.path.dirname(d), exist_ok=True)
            os.rename(s, d)
        n += 1
    # mecanismo: só o que o motor instalou sai (finding 4); arquivo do usuário já foi para a zona acima
    for rel in plano["removidos"]:
        p = os.path.join(sp, *rel.split("/"))
        if os.path.lexists(p):
            _remove(p)
    for top in MECANISMO_ANTIGO:
        b = os.path.join(sp, top)
        if os.path.isdir(b) and not os.path.islink(b):
            for d, dirs, _ in os.walk(b):
                for x in [x for x in dirs if x == "__pycache__"]:
                    shutil.rmtree(os.path.join(d, x), ignore_errors=True)
                dirs[:] = [x for x in dirs if x != "__pycache__"]
    for top in tops_antigos:
        if not os.path.lexists(os.path.join(sp, top)):
            continue
        _prune_empty(os.path.join(sp, top))
        if os.path.isdir(os.path.join(sp, top)) and not os.listdir(os.path.join(sp, top)):
            os.rmdir(os.path.join(sp, top))
    ruins = [d for d, h in antes.items() if not os.path.isfile(os.path.join(sp, *d.split("/")))
             or _sha(os.path.join(sp, *d.split("/"))) != h]
    if ruins:
        return False, "mover-para-zonas: conteúdo mudou ao mover: %s" % ", ".join(ruins[:5])
    for r in plano["restos"]:
        say("    mover-para-zonas: sem entrada no mapa, ficou: %s/%s" % (NEW, r))
    for r in plano["usuario"]:
        say("    AVISO: %s/%s não foi instalado pelo motor (arquivo do usuário): movido para %s/%s, bytes intactos"
            % (NEW, r, NEW, zonas.pasta(r)))
    say("    mover-para-zonas: %d item(ns) movido(s) para as zonas (bytes conferidos); mecanismo antigo removido "
        "(%d arquivo(s) instalados pelo motor; o harness reinstala)" % (n, plano["mecanismo"]))
    refs = []
    for rel in EMIT_DATA:
        p = zp(sp, rel)
        if os.path.isfile(p) and not os.path.islink(p):
            try:
                with open(p, "rb") as fh:
                    txt = fh.read().decode("utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            new, k = _refs_para_zonas(txt)
            if k:
                _escreve_texto(p, new, sp=sp)
                refs.append({"path": "%s/%s" % (NEW, os.path.relpath(p, sp).replace(os.sep, "/")), "n": k})
    if refs:
        say("    mover-para-zonas: caminhos antigos traduzidos nos dados do emit: %s"
            % ", ".join("%s (%d)" % (r["path"], r["n"]) for r in refs))
    # o .gitignore interno acompanha as zonas: o backup deste upgrade (trabalho/copias/), o rascunho e o índice da
    # memória continuam fora do `git add` do usuário (D-66); a restauração do backup devolve o de antes
    aplica_gitignore_zonas(target, sp, say)
    cfg = _migra_config(sp, target)
    if cfg:
        say("    mover-para-zonas: config.json5 ganhou %d caminho(s) (equivalentes das zonas e protegido do motor "
            "atual; os antigos ficam)" % cfg)
    rec = record if record is not None else {}
    apagados = _apaga_antigos(target, say)
    if apagados:
        rec["apagados"] = len(apagados)
    roster = _roster_com_agente_antigo(sp)
    ag = _migra_agente(sp, target, rec)
    if ag:
        say("    mover-para-zonas: %s → %s nos dados por agente: %s" % (AGENTE_ANTIGO, AGENTE_NOVO, ", ".join(ag)))
    if roster:
        say("    AVISO: o roster (%s/%s) trocou o agente `%s` por `%s`: rode `cs.py team approve` de novo (o registro "
            "humano antigo ficou byte a byte e não vale para o roster novo)" % (NEW, zonas.pasta("team.json5"),
                                                                             AGENTE_ANTIGO, AGENTE_NOVO))
    if refs:
        rec["refs"] = refs
    if record is not None:
        # remoções e escritas que o pre-commit precisa ver atestadas (finding 3); origem editada à mão: nada
        record["mover_removidos"] = ([NEW + "/" + r for r in plano["removidos"]] + list(apagados)
                                     + [o for o, _ in atest["ok"]])
        record["mover_escritos"] = [d for _, d in atest["ok"]]
        record["mover_nao_atestados"] = atest["nao"] + atest["suspeitos"]
    if plano["manifesto"]:
        say("    AVISO: %s" % plano["manifesto"])
    for o, d in atest["suspeitos"]:
        say("    AVISO: %s não atestado — commitado no HEAD e listado só pelo MANIFEST.json5 antigo editado sem commit: "
            "movido para %s com bytes intactos; o pre-commit não libera a remoção até um humano revisar" % (o, d))
    for o, d in atest["nao"]:
        say("    AVISO: %s não atestado — difere do HEAD (editado à mão e não commitado): o pre-commit não o "
            "libera por atestado (%s) até um humano revisar e commitar" % (o, d))
    return True, ""


# ------------------------------------------------------------------ mover-para-fabrica

def _pasta_fab(target, fab_raiz=None):
    """Pasta da fábrica do alvo (sem criar). `fab_raiz`: raiz temporária da simulação do plano (nunca a real)."""
    if fab_raiz:
        return os.path.join(fab_raiz, fabrica.nome_da_pasta(target))
    return fabrica.pasta_fabrica(target)


def _rotulo_fab(*partes):
    return FAB_PREFIXO + "/".join(p for p in partes if p)


def _tem_rastro(sp):
    """True se a pasta gerada ainda tem alguma entrada que a árvore canônica tira do alvo (rastro da fábrica)."""
    if not os.path.isdir(sp) or os.path.islink(sp):
        return False
    tops = list(zonas.fabrica_zonas()) + list(RASTRO_FORA_DAS_ZONAS)
    return any(os.path.lexists(os.path.join(sp, *t.split("/"))) for t in tops)


def rastro_no_alvo(target):
    """True se o upgrade precisa do mover-para-fabrica: rastro na pasta gerada (0.19.x/0.20.0) ou layout ainda
    anterior às zonas (o mover-para-zonas vai produzir `regeneracao/` e `trabalho/{temporario,copias}`)."""
    sp = state_root(target)
    return is_legacy(target) or layout_antigo(target) or _tem_rastro(sp)


def _mesmo_conteudo(a, b):
    if os.path.islink(a) or os.path.islink(b):
        return os.path.islink(a) and os.path.islink(b) and os.readlink(a) == os.readlink(b)
    return os.path.isfile(a) and os.path.isfile(b) and _sha(a) == _sha(b)


def _desce(base, rel_base):
    """[(abs, rel)] dos itens sob `base` que existem (arquivo/symlink); [] se `base` não existe."""
    if not os.path.lexists(base):
        return []
    return _walk_items(base, rel_base)


def fabrica_plano(target, fab_raiz=None):
    """→ {fab, conhecimento: [(rel, dest rel a .swarm/)], rastro: [(abs, dest abs, rótulo)], tops: [rel], conflitos}.
    Só leitura. `conhecimento` é o inventário/grafo/roteiros de `regeneracao/` (vão para projeto/conhecimento/); `rastro`
    é o resto das zonas da fábrica (nomes.json5 `fabrica`) e as saídas da árvore (fonte, docs, LEIA-ME.md,
    sanitize.json5). Destino que já existe com outro conteúdo → conflito (o upgrade não sobrescreve dado)."""
    sp = state_root(target)
    fab = _pasta_fab(target, fab_raiz)
    plano = {"fab": fab, "conhecimento": [], "rastro": [], "tops": [], "conflitos": [], "travas": []}
    if not os.path.isdir(sp) or os.path.islink(sp):
        return plano

    def trava(why):
        if why and why not in plano["travas"]:
            plano["travas"].append(why)
    saem = set()
    for nome, logico in CONHECIMENTO_EM_REGENERACAO:
        base_rel = "regeneracao/" + nome
        dest_base = zonas.pasta(logico)
        for p, rel in _desce(os.path.join(sp, *base_rel.split("/")), base_rel):
            dest = dest_base + rel[len(base_rel):]
            plano["conhecimento"].append((rel, dest))
            saem.add(rel)
            d = os.path.join(sp, *dest.split("/"))
            trava(_recusa_swarm(target, p, link=True, sp=sp))      # a origem sai: o pai é desta .swarm/
            trava(_recusa_swarm(target, d, sp=sp))                 # destino: paths.ensure_inside_specialists
            if os.path.lexists(d) and not _mesmo_conteudo(p, d):
                plano["conflitos"].append("%s/%s e %s/%s existem e diferem" % (NEW, rel, NEW, dest))
    tops = [(z, zonas.destino_fabrica(z)) for z in zonas.fabrica_zonas()] + [(x, x) for x in RASTRO_FORA_DAS_ZONAS]
    for top, dest_top in tops:
        itens = [(p, rel) for p, rel in _desce(os.path.join(sp, *top.split("/")), top) if rel not in saem]
        tp = os.path.join(sp, *top.split("/"))
        if not os.path.lexists(tp):
            continue
        plano["tops"].append(top)
        trava(_recusa_swarm(target, tp, link=True, sp=sp))         # a limpeza das pastas vazias também é escrita
        if os.path.islink(tp) and (top in zonas.fabrica_zonas() or os.path.isdir(tp)):
            trava("%s: %s/%s é symlink (a pasta inteira aponta para %s): o upgrade não move por symlink"
                  % (TRAVA, NEW, top, os.readlink(tp)))
        for p, rel in itens:
            dest_rel = dest_top + rel[len(top):]
            d = os.path.join(fab, *dest_rel.split("/"))
            trava(_recusa_swarm(target, p, link=True, sp=sp))
            trava(_recusa_fab(target, d, fab_raiz))
            if os.path.lexists(d) and not _mesmo_conteudo(p, d):
                plano["conflitos"].append("%s/%s e %s existem e diferem" % (NEW, rel, _rotulo_fab(dest_rel)))
            plano["rastro"].append((p, d, "%s/%s" % (NEW, rel)))
    plano["conflitos"] = plano["travas"] + plano["conflitos"]     # recusa da trava = conflito do plano (exit 3)
    return plano


def fabrica_conflito(target):
    """→ motivo (str) se o mover-para-fabrica não pode mover sem sobrescrever dado; None se pode."""
    c = fabrica_plano(target)["conflitos"]
    if c:
        return "mover-para-fabrica: %s (o upgrade não sobrescreve dado; resolva à mão)" % "; ".join(c[:4])
    return None


def fabrica_linhas(target):
    """→ (linhas dentro da pasta gerada, linhas na pasta da fábrica) do plano do mover-para-fabrica. Só leitura."""
    plano = fabrica_plano(target)
    dentro, fora = [], []
    for rel, dest in plano["conhecimento"]:
        dentro.append("%s/%s → %s/%s (move; bytes intactos)" % (NEW, rel, NEW, dest))
    cont = {}
    for _, _, rot in plano["rastro"]:
        rel = rot[len(NEW) + 1:]
        top = next((t for t in plano["tops"] if rel == t or rel.startswith(t + "/")), rel)
        cont[top] = cont.get(top, 0) + 1
    for top in plano["tops"]:
        dest = zonas.destino_fabrica(top) or top
        fora.append("%s/%s (%d arquivo(s)) → %s (move; sha conferido; o backup do upgrade já tem a cópia)"
                    % (NEW, top, cont.get(top, 0), _rotulo_fab(dest)))
    return dentro, fora


def _leva(src, dst):
    """Move UM arquivo/symlink para `dst`: cópia com sha conferido e só então remove a origem. Destino que já existe
    é idêntico (conferido no plano): a origem é descartada."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.lexists(dst):
        os.unlink(src)
        return
    if os.path.islink(src):
        os.symlink(os.readlink(src), dst)
    else:
        shutil.copy2(src, dst, follow_symlinks=False)
        if _sha(src) != _sha(dst):
            os.unlink(dst)
            raise OSError("conteúdo mudou ao mover %s" % src)
    os.unlink(src)


def _limpa_vazias(base):
    """Remove `__pycache__` (bytecode, não é dado) e as pastas que ficaram vazias sob `base`, inclusive `base`."""
    if not os.path.isdir(base) or os.path.islink(base):
        return
    for d, dirs, _ in os.walk(base):
        for x in [x for x in dirs if x == "__pycache__" and not os.path.islink(os.path.join(d, x))]:
            shutil.rmtree(os.path.join(d, x), ignore_errors=True)
    _prune_empty(base)
    if os.path.isdir(base) and not os.listdir(base):
        os.rmdir(base)


def do_fabrica(target, say, record=None, fab_raiz=None):
    """Ação mover-para-fabrica: leva o rastro da fábrica para a pasta da fábrica do alvo (fora do repositório) e o
    inventário/grafo/roteiros para projeto/conhecimento/. Cada arquivo é copiado, tem o sha conferido e só então a
    origem sai (o backup do upgrade já guarda tudo, menos `trabalho/temporario/` e os backups antigos, que MOVEM sem
    cópia). Escrita fora do alvo só dentro da pasta da fábrica DELE (`fabrica.ensure_inside_fabrica`). Idempotente:
    sem rastro (alvo novo ou podado à mão) não escreve nada e não recria nada. `fab_raiz` é só da simulação do plano."""
    sp = state_root(target)
    plano = fabrica_plano(target, fab_raiz)
    if plano["travas"]:          # pré-checagem: nenhum destino/origem fora da trava → nada movido nem apagado
        raise CsError("mover-para-fabrica recusado (nada movido): %s" % "; ".join(plano["travas"][:4]), TRAVA_HINT)
    if plano["conflitos"]:
        return False, "mover-para-fabrica: %s" % "; ".join(plano["conflitos"][:4])
    if not plano["conhecimento"] and not plano["rastro"] and not plano["tops"]:
        say("    mover-para-fabrica: nada a mover (a pasta %s/ já segue a árvore canônica)" % NEW)
        return True, ""
    if plano["rastro"] and not fab_raiz:
        fabrica.garantir(target)
    for rel, dest in plano["conhecimento"]:
        dst = os.path.join(sp, *dest.split("/"))
        _trava(_recusa_swarm(target, dst, sp=sp))
        if os.path.abspath(sp) == os.path.abspath(paths.specialists_dir(target)):
            dst = paths.ensure_inside_specialists(target, dst)
        _leva(os.path.join(sp, *rel.split("/")), dst)
    for src, dst, _ in plano["rastro"]:
        if fab_raiz:
            _trava(_recusa_fab(target, dst, fab_raiz))
        _leva(src, fabrica.ensure_inside_fabrica(target, dst) if not fab_raiz else dst)
    for top in sorted(plano["tops"], key=lambda x: -len(x)):
        _limpa_vazias(os.path.join(sp, *top.split("/")))
    if plano["conhecimento"]:
        say("    mover-para-fabrica: %d arquivo(s) de uso (inventário, grafo, roteiros) → %s/%s (bytes conferidos)"
            % (len(plano["conhecimento"]), NEW, zonas.pasta("knowledge")))
    if plano["rastro"] or plano["tops"]:
        say("    mover-para-fabrica: %d arquivo(s) do rastro da fábrica → pasta da fábrica fora do repositório "
            "(%s; sha conferido; cópia no backup do upgrade)"
            % (len(plano["rastro"]), ", ".join(sorted(plano["tops"]))))
    if record is not None:
        record["fabrica"] = {"rastro": len(plano["rastro"]), "conhecimento": len(plano["conhecimento"])}
    return True, ""


def _origens_intactas(target, pares):
    """[(rel antigo, rel novo)] (relativos ao alvo) → {ok: [pares cuja origem é a do HEAD], nao: [pares atestáveis
    com origem editada à mão]}. Sem git no alvo: nada a atestar (o pre-commit não existe)."""
    out = {"ok": [], "nao": []}
    _engine()
    import attest
    if not attest.attest_path(target):
        return out
    for o, d in pares:
        if not (attest.attestable(o) or attest.attestable(d)):
            continue
        p = os.path.join(target, *o.split("/"))
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        with open(p, "rb") as fh:
            data = fh.read()
        if attest.pristine(target, o, data):
            out["ok"].append((o, d))
        else:
            out["nao"].append((o, d))
    return out


# ------------------------------------------------------------------ utilitários

def run_cs(target, argv, timeout=CMD_TIMEOUT):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=target)
    if target in _FAB_SIM:                      # simulação do plano: a fábrica do alvo-cópia é temporária
        env[fabrica.ENV_DIR] = _FAB_SIM[target]
    cmd = [sys.executable, CS_PY, "--target", target] + list(argv)
    try:
        p = subprocess.run(cmd, cwd=target, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return 124, "", "timeout (%ds): %s" % (timeout, " ".join(argv))
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def _tail(text, n=8):
    lines = [l for l in (text or "").splitlines() if l.strip()]
    return "\n".join("      " + l for l in lines[-n:])


def _excerpt(text, head=FAIL_HEAD, tail=FAIL_TAIL):
    """Saída de um comando que falhou, sem perder a linha do motivo: cabeça + cauda (não só as últimas N)."""
    lines = [l for l in (text or "").splitlines() if l.strip()]
    if len(lines) > head + tail:
        lines = lines[:head] + ["... (%d linha(s) omitida(s))" % (len(lines) - head - tail)] + lines[-tail:]
    return "\n".join("      " + l for l in lines)


def _outside_block(text):
    """→ (n, [(ação, path)]) do bloco `outside:` que harness install/emit imprimem no --dry-run."""
    n, items, inside = 0, [], False
    for line in (text or "").splitlines():
        m = re.match(r"^outside: (\d+) escrita", line)
        if m:
            n, inside = int(m.group(1)), True
            continue
        if line.startswith("outside:"):
            inside = False
            continue
        if inside:
            if not line.startswith("  "):
                inside = False
                continue
            parts = line.split()
            if len(parts) >= 2:
                items.append((parts[0], parts[1]))
    return n, items


def _inside_changes(text):
    out = []
    for line in (text or "").splitlines():
        parts = line.split()
        if not parts or line.startswith("outside:"):
            continue
        if len(parts) == 1 and parts[0].startswith(NEW + "/"):
            out.append(parts[0])                       # harness install --dry-run: "  <path>"
        elif len(parts) >= 2 and parts[0] in ("create", "update", "delete", "remove") \
                and parts[1].startswith(NEW + "/") and not line.startswith("  "):
            out.append(parts[1])                       # emit --dry-run: "<ação> <path>"
    return out


def _remove(p):
    if os.path.islink(p) or os.path.isfile(p):
        os.unlink(p)
    elif os.path.isdir(p):
        shutil.rmtree(p)


def _copy(src, dst, ignore=None):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.islink(src):
        os.symlink(os.readlink(src), dst)
    elif os.path.isdir(src):
        shutil.copytree(src, dst, symlinks=True, ignore=ignore, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst, follow_symlinks=False)


def _wipe(sp, d=None):
    """Apaga o conteúdo de `sp`, menos os backups (BK_KEEP: `backups/` antigo e `trabalho/copias/`)."""
    d = d or sp
    for name in os.listdir(d):
        full = os.path.join(d, name)
        rsp = os.path.relpath(full, sp).replace(os.sep, "/")
        if rsp in BK_KEEP:
            continue
        if any(k.startswith(rsp + "/") for k in BK_KEEP) and os.path.isdir(full) and not os.path.islink(full):
            _wipe(sp, full)
        else:
            _remove(full)


def _devolve_backups(sp, atual):
    """Layout antigo restaurado: os backups de antes que o mover levou para trabalho/copias/ voltam para backups/."""
    bk = os.path.join(sp, *BK.split("/"))
    dst = os.path.join(sp, "backups")
    if (not os.path.isdir(bk) or os.path.islink(bk) or _recusa_swarm(None, bk, link=True, sp=sp)
            or _recusa_swarm(None, dst, sp=sp)):
        return                   # trava: nada de trazer de fora (nem gravar fora) por symlink
    for name in os.listdir(bk):
        if name == atual or name.startswith(".restore-stash-"):
            continue
        os.makedirs(dst, exist_ok=True)
        if not os.path.lexists(os.path.join(dst, name)):
            os.rename(os.path.join(bk, name), os.path.join(dst, name))


def _dedupe_roots(rels):
    out = []
    for r in sorted(set(os.path.normpath(x) for x in rels if x)):
        if r.startswith("..") or os.path.isabs(r) or r.split(os.sep)[0] in (paths.SPECIALISTS_DIRNAME, LEGACY):
            continue
        if any(r == o or r.startswith(o + os.sep) for o in out):
            continue
        out.append(r)
    return out


def _emit_manifest_files(target):
    from cslib import json5io
    na_fabrica = zonas.swarm_path(target, "emit/manifest.json5")      # onde o emit novo o grava (D-103)
    p = na_fabrica if os.path.isfile(na_fabrica) else zp(state_root(target), "emit/manifest.json5")
    m = json5io.read(p, required=False) or {}
    return [f for f in m.get("files") or [] if isinstance(f, dict) and f.get("path")]


def _emit_manifest_paths(target):
    return [f.get("path") for f in _emit_manifest_files(target)]


# ------------------------------------------------------------------ plano

def consolidate(migrations):
    """Ações das migrações no intervalo, consolidadas (cada uma roda uma vez) na ordem canônica."""
    acts = {}
    for m in migrations:
        for a in m.get("actions") or []:
            k = a["kind"]
            if k in ("harness", "emit"):
                acts.setdefault(k, {"kind": k})
            elif k == "scan":
                cur = acts.setdefault(k, {"kind": k, "layers": [], "no_exec": True})
                cur["layers"] = sorted(set(cur["layers"]) | set(a["layers"]), key=lambda x: int(x[1:]))
                cur["no_exec"] = cur["no_exec"] and bool(a.get("no_exec"))
            elif k == "facts-refresh":
                cur = acts.setdefault(k, {"kind": k, "layers": []})
                lay = a.get("layers") or ["L%d" % i for i in range(11)]
                cur["layers"] = sorted(set(cur["layers"]) | set(lay), key=lambda x: int(x[1:]))
            elif k == "mover-para-zonas":   # UM só, sem parâmetros (validado em version.py)
                acts.setdefault(k, {"kind": k})
            elif k == "rename-dir":   # só existe UM rename (LEGACY → NEW): parâmetros validados antes
                acts.setdefault(k, check_rename_action(a))
            else:   # schema, cards, probes: uma por entrada distinta
                lst = acts.setdefault(k, [])
                if a not in lst:
                    lst.append(dict(a))
    out = []
    for k in ORDER:
        v = acts.get(k)
        if v is None:
            continue
        out.extend(v if isinstance(v, list) else [v])
    return out


def _harness_argv(target, run, allow_outside=False, dry=False):
    argv = ["harness", "install"]
    adv = [p for p in run.get("platforms") or [] if p in ADVISORY]
    if adv:
        argv += ["--platforms", ",".join(adv)]
    if os.path.islink(os.path.join(target, ".git", "hooks", "pre-commit")):
        argv.append("--git-hook")          # preserva a escolha já feita (no-op se o link existe)
    if dry:
        argv.append("--dry-run")
    elif allow_outside:
        argv.append("--include-emitted")
    return argv


def _script_path(script):
    if os.path.isabs(script):
        return script
    for base in (V.SKILL_ROOT, os.path.dirname(os.path.abspath(V.migrations_file()))):
        p = os.path.join(base, script)
        if os.path.isfile(p):
            return p
    return os.path.join(V.SKILL_ROOT, script)


def describe(a):
    k = a["kind"]
    if k == "harness":
        return "harness: reinstala motor/guards/wrappers (`cs.py harness install`)"
    if k == "emit":
        return "emit: reemite os artefatos por plataforma (`cs.py emit`)"
    if k == "scan":
        return "scan: refaz SÓ as camadas %s (`cs.py scan --layers %s`)" % (",".join(a["layers"]),
                                                                          ",".join(a["layers"]))
    if k == "facts-refresh":
        return "facts-refresh: confere frescor de %s e refaz só as velhas" % ",".join(a["layers"])
    if k == "schema":
        return "schema: conversor idempotente %s" % a["script"]
    if k in V.REEXAM_KINDS:
        return "%s: %s — AVISO: haverá reexame (sonda de maestria)" % (k, " ".join(a.get("argv") or []) or "(sem comando)")
    if k == "mover-para-zonas":
        return ("mover-para-zonas: leva a pasta %s/ do layout antigo para as zonas (motor/ projeto/ trabalho/ "
                "regeneracao/) pelo mapa único de nomes.json5; dados vão intactos (sha conferido), eventos.jsonl e "
                "registros humanos byte a byte; o mecanismo antigo sai e o `harness` reinstala (hook do git, include "
                "do Makefile, skills e agente com nome antigo saem pelo manifesto antigo no `emit`); config.json5 "
                "migrado; `reviewer` → `revisor`" % NEW)
    if k == KIND_FABRICA:
        return ("mover-para-fabrica: leva o rastro da fábrica (sondas, painel, entrevista, relatório, manifesto do emit, "
                "rascunho, cópias, fonte/, docs/, LEIA-ME.md, sanitize.json5) para a pasta da fábrica do alvo, fora do "
                "repositório (sha conferido; o backup do upgrade guarda a cópia), e o inventário, o grafo e os roteiros "
                "para %s/%s; memória, arquivo, sessão, fatos e aprovações não mudam; nada é recriado" % (NEW, zonas.pasta("knowledge")))
    if k == "rename-dir":
        return ("rename-dir: move %s/ → %s/ e reescreve os caminhos do mecanismo (hooks, settings, Makefile, "
                "emitidos, %s/bin, %s/harness); dados e histórico vão intactos" % (LEGACY, NEW, NEW, NEW))
    if k == "state-format":
        return ("state-format: converte todo estado .json5 (backlog, state, archive, .engine) em .json num único "
                "evento encadeado (`cs-state migrate state-format`; só anexa a %s/events.jsonl; idempotente; "
                "`harness validate --strict` roda antes e depois)" % NEW)
    if k == "item-status":
        return ("item-status: grava o `status` canônico (TODO, BACKLOG, ACTIVE, DONE, DROPPED, par M2) em cada item "
                "do estado (`cs-state migrate item-status`; não anexa evento nem muda outro campo; idempotente)")
    if k == "state-tree":
        return ("state-tree: converte o board plano legado (%s/state/board.json5) em árvore de pastas "
                "(`cs-state migrate state-tree`; idempotente, backup do board/events em %s/backups/)" % (NEW, NEW))
    return "%s: reservado (ainda sem implementação)" % k


KIND_ZONAS = "mover-para-zonas"


def _gitignore_conflito(target):
    """CA-11: alvo git cujo .gitignore (ou exclude) esconderia algo da .swarm/ → texto da recusa (cita a regra e o
    caminho); None se não esconde ou se o alvo não tem git. Usa a MESMA checagem do `harness install`."""
    try:
        from harness import install as hinstall
    except ImportError:
        return None
    try:
        hinstall.checar_gitignore(target)
    except hinstall.GitignoreRefused as e:
        return str(e)
    return None


def _dry_runs(plan, root, run, kinds):
    """--dry-run de harness/emit em `root` (o alvo, ou a simulação do rename-dir)."""
    target = plan["target"]
    if "harness" in kinds:
        rc, out, err = run_cs(root, _harness_argv(target, run, dry=True))
        plan["dry"]["harness"] = (rc, out, err)
        if rc != 0:
            plan["conflict"] = "harness install --dry-run falhou (exit %d):\n%s" % (rc, _tail(err or out))
        plan["inside"] += _inside_changes(out)
        plan["outside"] += [("harness", act, p) for act, p in _outside_block(out)[1]]
    if "emit" in kinds:
        rc, out, err = run_cs(root, ["emit", "--dry-run"])
        plan["dry"]["emit"] = (rc, out, err)
        if rc != 0:
            plan["conflict"] = "emit --dry-run: conflito com conteúdo humano ou erro (exit %d):\n%s" % (
                rc, _tail(err or out))
        plan["inside"] += _inside_changes(out)
        plan["outside"] += [("emit", act, p) for act, p in _outside_block(out)[1]]


def _com_mover_se_layout_antigo(cat, migs, to_v, target):
    """D-85 (F2): a pasta gerada no layout anterior às zonas precisa do mover-para-zonas MESMO que a versão gravada no
    run já seja a da skill (run editado à mão, ou o run das zonas criado por um comando cego ao layout antigo): sem
    isso o plano diria "nada a fazer" e o alvo ficaria num beco (install/emit recusam e mandam rodar o upgrade).
    Se o intervalo não traz o mover e o alvo tem entradas antigas, entra a migração MAIS RECENTE do catálogo (≤ a
    versão da skill) que o traz — com as ações dela (harness/emit), que o mover exige. → (migs, forçado?)."""
    if any(a.get("kind") == KIND_ZONAS for m in migs for a in (m.get("actions") or [])):
        return migs, False
    if not layout_antigo(target):
        return migs, False
    hi = V.parse(to_v)
    com = [m for m in cat.get("migrations") or [] if V.parse(m["to"]) <= hi
           and any(a.get("kind") == KIND_ZONAS for a in (m.get("actions") or []))]
    if not com:
        return migs, False
    extra = max(com, key=lambda m: V.parse(m["to"]))
    return sorted(list(migs) + [extra], key=lambda m: V.parse(m["to"])), True


def _com_fabrica(actions, target):
    """O mover-para-fabrica entra sozinho (D-103) quando o upgrade vai rodar e o alvo tem rastro da fábrica na `.swarm/`
    (ou layout antigo que vai produzi-lo): na posição canônica da ORDER, uma vez. Sem rastro (alvo novo, podado à mão ou
    já migrado): a lista volta igual — nada é recriado."""
    if not actions or any(a["kind"] == KIND_FABRICA for a in actions) or not rastro_no_alvo(target):
        return actions
    pos = ORDER.index(KIND_FABRICA)
    out, posto = [], False
    for a in actions:
        if not posto and ORDER.index(a["kind"]) > pos:
            out.append({"kind": KIND_FABRICA})
            posto = True
        out.append(a)
    if not posto:
        out.append({"kind": KIND_FABRICA})
    return out


def build_plan(target):
    run = read_run(target)
    if run is None:
        raise CsError("alvo sem %s/run.json5 (nem %s/run.json5): não é um repositório gerado pela skill"
                      % (NEW, LEGACY),
                      "gere o time primeiro (`cs.py init` e as etapas) — upgrade só atualiza alvos existentes")
    cat = V.load_catalog()
    to_v = V.current_version()
    from_v, legacy = V.target_version(run)
    if V.parse(from_v) > V.parse(to_v):
        raise CsError("alvo na versão %s, mais nova que a skill (%s)" % (from_v, to_v),
                      "atualize a skill antes; upgrade não faz downgrade")
    migs = V.pending(cat, from_v, to_v)
    migs, zonas_forcado = _com_mover_se_layout_antigo(cat, migs, to_v, target)
    for m in migs:                       # rename-dir com outra pasta: recusa ANTES de qualquer escrita (exit 2)
        for a in m.get("actions") or []:
            if a.get("kind") == "rename-dir":
                check_rename_action(a)
    layout_legacy = is_legacy(target)
    layout_old = layout_antigo(target)
    plan = {"target": target, "from": from_v, "to": to_v, "legacy": legacy, "migrations": migs,
            "actions": _com_fabrica(consolidate(migs), target), "run": run, "inside": [], "outside": [], "conflict": None,
            "reexam": False, "dry": {}, "layout_legacy": layout_legacy, "renaming": False,
            "layout_old": layout_old, "zonas_forcado": zonas_forcado}
    for a in plan["actions"]:
        if a["kind"] in V.RESERVED_KINDS:
            raise CsError("ação %s ainda não implementada (migração %s)" % (a["kind"], to_v),
                          "cadastre a migração junto com a implementação")
        if a["kind"] in V.REEXAM_KINDS:
            plan["reexam"] = True
    kinds = set(a["kind"] for a in plan["actions"])
    plan["backup"] = backup_rel(target, from_v, to_v)
    if not migs:
        return plan
    if layout_legacy and "rename-dir" not in kinds:
        plan["conflict"] = ("o alvo está no diretório legado %s/ e nenhuma migração no intervalo tem rename-dir "
                            "(o mecanismo atual só opera em %s/)" % (LEGACY, NEW))
        return plan
    if layout_old and KIND_ZONAS not in kinds:
        plan["conflict"] = ("a pasta %s/ está no layout anterior às zonas e nenhuma migração no intervalo tem %s "
                            "(o mecanismo atual só opera nas zonas)" % (NEW, KIND_ZONAS))
        return plan
    if "harness" in kinds or KIND_ZONAS in kinds:
        why = _gitignore_conflito(target)
        if why:
            plan["conflict"] = why
            return plan
    if KIND_ZONAS in kinds and (layout_old or layout_legacy):
        why = agente_conflito(state_root(target))
        if why:
            plan["conflict"] = "mover-para-zonas: " + why
            plan["recusa"] = True           # o plano (sem --apply) também sai com rc 3
            return plan
    stuck_na_sim = False
    if any(str(m.get("to")) == "0.13.0" for m in migs):
        if layout_legacy:
            plan["stuck_deferred"] = True
        elif layout_old and KIND_ZONAS in kinds:
            stuck_na_sim = True      # o motor novo só lê as zonas: levanta sobre a simulação já movida (abaixo)
        else:
            plan["stuck"] = stuck_items(target)
    sim_tmp, root = None, target
    if KIND_ZONAS in kinds and layout_old and not layout_legacy:
        why = mover_conflito(target)
        if why:
            plan["conflict"] = why
            return plan
    if KIND_FABRICA in kinds and not layout_old and not layout_legacy:
        why = fabrica_conflito(target)
        if why:
            plan["conflict"] = why
            return plan
    if layout_legacy:
        plan["renaming"] = True
        why = rename_conflict(target)
        if why:
            plan["conflict"] = "rename-dir: " + why
            return plan
        plan["inside"].append("%s/ → %s/ (move; board, eventos, memória, ledgers e aprovações intactos)"
                              % (LEGACY, NEW))
        for r in own_residue(target) or []:
            plan["inside"].append("%s/%s (resíduo próprio da skill junto do legado: descartado)"
                                  % (NEW, r.replace(os.sep, "/")))
        for r in emit_data_with_legacy(legacy_root(target)):
            plan["inside"].append("%s/%s (traduz o prefixo %s/ → %s/ antes do emit; original no backup)"
                                  % (NEW, r.replace(os.sep, "/"), LEGACY, NEW))
        plan["outside"] += [("rename-dir", "update", rel) for _, rel in rename_targets(target)
                            if not rel.startswith(NEW + "/")]
        sim_tmp, root = _simulate_rename(target)
    elif (KIND_ZONAS in kinds and layout_old) or KIND_FABRICA in kinds:
        try:
            sim_tmp, root = _simulate_rename(target)
        except CsError as exc:
            plan["conflict"] = str(exc)
            return plan
    if KIND_ZONAS in kinds and layout_old:
        plan["inside"] += mover_linhas(target) if not layout_legacy else ["(layout antigo movido para as zonas logo "
                                                                          "depois do rename-dir)"]
        plan["outside"] += [(KIND_ZONAS, "rename", r) for r in agente_outside(target)]
        if not layout_legacy:
            plan["outside"] += [(KIND_ZONAS, "delete", r) for r in antigos_do_manifesto(target)[0]]
    if KIND_ZONAS in kinds:
        plan["inside"] += gitignore_linhas(state_root(target))
    if KIND_FABRICA in kinds and not layout_old and not layout_legacy:
        plan["inside"], plan["fabrica"] = plan["inside"] + fabrica_linhas(target)[0], fabrica_linhas(target)[1]
    elif KIND_FABRICA in kinds:
        plan["fabrica"] = ["(rastro do layout antigo: levado para a pasta da fábrica logo depois do mover-para-zonas)"]
    try:
        if stuck_na_sim:
            plan["stuck"] = stuck_items(root)    # root = cópia descartável com o mover aplicado (só leitura)
        _dry_runs(plan, root, run, kinds)
        sf_lines = _plan_state_format(plan, root, kinds) if "state-format" in kinds else []
        is_lines = _plan_item_status(plan, root, kinds) if "item-status" in kinds else []
    finally:
        if sim_tmp:
            _FAB_SIM.pop(root, None)
            shutil.rmtree(sim_tmp, ignore_errors=True)
    for a in plan["actions"]:
        if a["kind"] == "state-format":
            plan["inside"] += sf_lines
        elif a["kind"] == "item-status":
            plan["inside"] += is_lines
        elif a["kind"] == "scan":
            plan["inside"] += ["%s/%s/<camadas %s>.json5 + index.json5" % (NEW, zonas.pasta("facts"), ",".join(a["layers"]))]
        elif a["kind"] == "schema":
            plan["inside"] += ["%s/%s / state (conversor %s)" % (NEW, zonas.pasta("team.json5"), a["script"])]
        elif a["kind"] == "state-tree":
            plan["inside"] += ["%s/state/board.json5 → %s/{backlog,state,archive}/ + %s/events.jsonl "
                               "(migrate state-tree; legado em %s/backups/)" % (NEW, NEW, NEW, NEW)]
    return plan


# O snippet lê o item da árvore na forma interna do motor (chaves en: type/epic/goal — iter27); a chave de SAÍDA
# `tipo` é contrato com render_stuck.
_STUCK_SNIPPET = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import tree
if not tree.hcore.tree_mode(sys.argv[2]):
    try:
        tree.need_tree(sys.argv[2])
        why = "estado em árvore ausente"
    except Exception as exc:
        why = str(exc)
    print(json.dumps({"absent": why}, ensure_ascii=False))
    sys.exit(0)
tv = tree.load_view(sys.argv[2])
out = []
open_spr = {}
for it in sorted(tv.items.values(), key=lambda x: x["id"]):
    z = tree.zone_of(it["path"])
    if z == "archive":
        continue
    if it["kind"] == "task":
        if tv.m2(it) is not None:
            continue
        try:
            probs = tree.task_dor(tv, it, run=False)
        except Exception as exc:
            probs = ["DoR não avaliável: %s: %s" % (type(exc).__name__, exc)]
        if probs:
            out.append({"id": it["id"], "kind": "task", "tipo": it.get("type"), "title": it.get("title"),
                        "problems": probs})
    elif it["kind"] == "sprint" and it.get("epic"):
        open_spr.setdefault(it["epic"], []).append(it)
for ep, rows in sorted(open_spr.items()):
    for it in rows[1:]:
        out.append({"id": it["id"], "kind": "sprint", "title": it.get("title") or it.get("goal"),
                    "problems": ["o épico %s já tem a sprint aberta %s (UMA sprint aberta por épico)"
                                 % (ep, rows[0]["id"])]})
print(json.dumps(out, ensure_ascii=False))
"""


def stuck_items(target):
    """0.13.0: tasks/sprints NÃO iniciadas que não passam no DoR do motor novo (e sprints além da primeira aberta de um
    épico). Só leitura: roda o motor DA SKILL sobre o estado do alvo, sem executar testes e sem escrever.
    Devolve a lista (vazia = nada preso), {"absent": motivo} (o alvo não tem estado em árvore) ou {"error": motivo}
    (não foi possível listar — nunca confundido com "nada preso")."""
    def tail(b):
        t = b.decode("utf-8", "replace").strip()
        return (" | " + t.splitlines()[-1][:200]) if t else ""
    try:
        p = subprocess.run([sys.executable, "-I", "-c", _STUCK_SNIPPET, os.path.dirname(STATE_PY), target],
                           cwd=target, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CMD_TIMEOUT,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=target, PYTHONDONTWRITEBYTECODE="1"))
    except subprocess.TimeoutExpired:
        return {"error": "o motor não respondeu em %ss" % CMD_TIMEOUT}
    except Exception as exc:
        return {"error": "%s: %s" % (type(exc).__name__, exc)}
    if p.returncode != 0:
        return {"error": "o motor saiu %d%s" % (p.returncode, tail(p.stderr))}
    lines = p.stdout.decode("utf-8", "replace").strip().splitlines()
    if not lines:
        return {"error": "o motor não devolveu nada%s" % tail(p.stderr)}
    try:
        out = json.loads(lines[-1])
    except ValueError as exc:
        return {"error": "saída inválida do motor (%s)" % exc}
    if isinstance(out, list) or (isinstance(out, dict) and ("absent" in out or "error" in out)):
        return out
    return {"error": "saída inesperada do motor"}


def render_stuck(stuck):
    if isinstance(stuck, dict):
        if "error" in stuck:
            return ["  não foi possível listar itens presos: %s — confira com `cs-state check` / `cs-state board`"
                    % stuck["error"]]
        return ["  itens presos: não verificados (%s)" % stuck.get("absent")]
    if not stuck:
        return ["  itens presos: nenhum (todas as tasks/sprints não iniciadas passam no DoR do motor novo)"]
    L = ["  itens presos (não iniciados, fora do DoR do motor novo; o upgrade NÃO altera nenhum — "
         "você decide item a item):"]
    for x in stuck:
        L.append("    %s (%s) %s" % (x["id"], x.get("tipo") or x["kind"], x.get("title") or ""))
        if x["kind"] == "sprint":
            L.append("      descartar: cs-estado descartar %s --motivo '<motivo>'" % x["id"])
        else:
            L.append("      descartar: cs-estado descartar %s --motivo '<motivo>'  |  emendar: cs-estado emendar %s "
                     "--campo <campo> --depois '<valor>' --motivo '<motivo>'" % (x["id"], x["id"]))
        for pr in x["problems"]:
            L.append("      - %s" % pr)
    return L


def render_plan(plan):
    here = (LEGACY if plan.get("layout_legacy") else NEW) + "/"
    L = ["upgrade: %s" % plan["target"],
         "  versão do alvo:  %s%s" % (plan["from"], "  (partindo de repositório legado: run.json5 sem skill_version)"
                                      if plan["legacy"] else ""),
         "  versão da skill: %s" % plan["to"]]
    if not plan["migrations"]:
        L.append("  nada a fazer: o alvo já está na versão da skill")
        return "\n".join(L)
    if plan.get("zonas_forcado"):
        L.append("  layout: a pasta %s/ ainda está no layout anterior às zonas, embora a versão gravada já seja a da "
                 "skill — o mover-para-zonas (e o que ele exige) entra no plano" % NEW)
    L.append("  migrações no intervalo (%d):" % len(plan["migrations"]))
    for m in plan["migrations"]:
        L.append("    %s — %s" % (m["to"], m["why"]))
    L.append("  ações (cada uma roda uma vez, nesta ordem):")
    for a in plan["actions"]:
        L.append("    - " + describe(a))
    if plan["reexam"]:
        L.append("  AVISO: esta migração mexe em cartões/sondas — haverá reexame")
    if plan.get("renaming"):
        L.append("  pasta gerada: %s/ → %s/ (rename-dir; o restante do plano já vale para %s/)" % (LEGACY, NEW, NEW))
    # itens presos (exigem ação do dono) vêm antes da regravação automática
    if plan.get("stuck_deferred"):
        L.append("  itens presos serão listados depois do rename (rode `cs.py upgrade` de novo após o apply)")
    elif "stuck" in plan:
        L += render_stuck(plan["stuck"])
    L.append("  muda dentro de %s (%d):" % (here, len(plan["inside"])))
    for p in plan["inside"] or ["(nada)"]:
        L.append("    " + p)
    if plan.get("fabrica"):
        L.append("  vai para a pasta da fábrica do alvo, fora do repositório e fora do git (%d):" % len(plan["fabrica"]))
        for p in plan["fabrica"]:
            L.append("    " + p)
    L.append("  fora de %s (%d; exige --include-emitted):" % (here, len(plan["outside"])))
    for src, act, p in plan["outside"] or [("", "", "(nada)")]:
        L.append("    %-8s %s%s" % (act, p, ("  [%s]" % src) if src else ""))
    L.append("  preservado (nunca refeito): " + "; ".join(PRESERVED))
    L.append("  backup: %s" % plan["backup"])
    L.append("  verificação: cs.py harness selftest; cs.py harness validate --strict --allow-empty; "
             "cs.py emit validate (falhou → restaura o backup, exit 1)")
    if plan["conflict"]:
        L.append("  BLOQUEIO: " + plan["conflict"])
    L.append("  próximo: cs.py upgrade --apply%s" % (" --include-emitted" if plan["outside"] else ""))
    return "\n".join(L)


# ------------------------------------------------------------------ backup / restauração

def backup_abs(target, rel):
    """Caminho absoluto do backup `rel`: rótulo `fabrica:copias/upgrade-…` → pasta da fábrica do alvo (fora do
    repositório); caminho relativo ao alvo (backup de um upgrade antigo) → `_at`."""
    if rel.startswith(FAB_PREFIXO):
        return os.path.join(fabrica.pasta_fabrica(target), *rel[len(FAB_PREFIXO):].split("/"))
    return _at(target, rel)


def backup_rel(target, from_v, to_v):
    """Rótulo do backup: mora na pasta da fábrica do alvo (`fabrica:copias/upgrade-<de>-<para>`), nunca no repositório
    (D-103). Nome já ocupado ganha sufixo -2, -3…"""
    base = "%s/upgrade-%s-%s" % (FAB_BK, from_v, to_v)
    rel, i = base, 2
    while os.path.lexists(backup_abs(target, rel)):
        rel, i = "%s-%d" % (base, i), i + 1
    return rel


def stored_name(r):
    """Nome de `r` (raiz de fora) DENTRO do backup: nenhum segmento `.git` (U-2: `sanitize --check` reprova `.git`
    aninhado) — `.git/hooks/pre-commit` vira `dot-git/hooks/pre-commit`."""
    return "/".join("dot-git" if x == ".git" else x for x in os.path.normpath(r).split(os.sep))


def _nested_git(base, rel_base):
    """[rel] de todo `.git` (dir ou arquivo) sob base, sem descer neles."""
    out = []
    for d, dirs, files in os.walk(base):
        for n in [x for x in dirs + files if x in BACKUP_EXCLUDE_ANY]:
            out.append(rel_base + "/" + os.path.relpath(os.path.join(d, n), base).replace(os.sep, "/"))
        dirs[:] = [x for x in dirs if x not in BACKUP_EXCLUDE_ANY and not os.path.islink(os.path.join(d, x))]
    return sorted(out)


def _excluding(base, rel_base, excluded, sp=None):
    """ignore do copytree: pula `.git` aninhado e registra em `excluded` (rel ao alvo). Com `sp` (a pasta gerada):
    pula em silêncio os backups (BK_KEEP) e exclui o tmp das zonas (TMP_EXCLUDE), listando-o em `excluded`."""
    def ignore(d, names):
        skip = [n for n in names if n in BACKUP_EXCLUDE_ANY]
        for n in skip:
            excluded.append(rel_base + "/" + os.path.relpath(os.path.join(d, n), base).replace(os.sep, "/"))
        if sp:
            for n in names:
                full = os.path.join(d, n)
                rsp = os.path.relpath(full, sp).replace(os.sep, "/")
                if rsp in BK_KEEP:
                    skip.append(n)
                elif rsp in TMP_EXCLUDE:
                    skip.append(n)
                    rb = rel_base + "/" + os.path.relpath(full, base).replace(os.sep, "/")
                    excluded.append(rb)
                    if os.path.isdir(full) and not os.path.islink(full):
                        excluded.extend(_nested_git(full, rb))
        return set(skip)
    return ignore


def make_backup(target, rel, outside_paths):
    """Backup integral do mecanismo/estado, MENOS `<pasta>/tmp/` e `.git` aninhado (U-2): o que ficou de fora vai
    para manifest.json5 `excluded` (caminhos relativos ao alvo; os `.git` de dentro do tmp/ também são listados).
    → manifest das raízes de fora ({rel: existia})."""
    dest = backup_abs(target, rel)
    if rel.startswith(FAB_PREFIXO):
        dest = fabrica.ensure_inside_fabrica(target, dest)      # só a pasta da fábrica DESTE alvo (sem symlink/..)
    sp = state_root(target)
    legacy_layout = is_legacy(target)
    sp_name = os.path.basename(sp)
    os.makedirs(os.path.join(dest, "specialists"))
    excluded = []
    for name in sorted(os.listdir(sp)):
        if name == "backups":
            continue
        src, rb = os.path.join(sp, name), "%s/%s" % (sp_name, name)
        if name in BACKUP_EXCLUDE_TOP or name in BACKUP_EXCLUDE_ANY:
            excluded.append(rb)
            if os.path.isdir(src) and not os.path.islink(src):
                excluded += _nested_git(src, rb)
            continue
        _copy(src, os.path.join(dest, "specialists", name), ignore=_excluding(src, rb, excluded, sp=sp))
    roots = _dedupe_roots(list(OUTSIDE_ROOTS) + list(RENAME_ROOTS) + list(outside_paths)
                          + _emit_manifest_paths(target))
    manifest, stored = {}, {}
    for r in roots:
        src = os.path.join(target, r)
        existed = os.path.lexists(src)
        manifest[r] = existed
        if existed:
            name = stored_name(r)
            if name != r.replace(os.sep, "/"):
                stored[r] = "outside/" + name
            _copy(src, os.path.join(dest, "outside", *name.split("/")),
                  ignore=_excluding(src, r.replace(os.sep, "/"), excluded))
    from cslib import json5io
    # no legado o guard de escrita (só <alvo>/STATE_DIR/ e a fábrica) recusaria o caminho: grava sem ele (dest é do upgrade)
    json5io.dump({"outside": manifest, "layout": LEGACY if legacy_layout else NEW, "excluded": excluded,
                  "stored_as": stored},
                 os.path.join(dest, "manifest.json5"),
                 "backup do cs.py upgrade: raízes fora da pasta gerada (true = existia antes); excluded = fora do "
                 "backup (tmp/ e .git aninhado; preservados no alvo numa restauração); stored_as = nome no backup",
                 target=None if legacy_layout else target)
    return manifest


def _excluded_roots(excluded):
    """Só os excluídos de topo (um `.git` dentro de um tmp/ excluído já vai junto com ele)."""
    ex = sorted(set(excluded))
    return [e for e in ex if not any(e != o and e.startswith(o + "/") for o in ex)]


_STASH_CRIADAS = []


def _stash_excluded(target, sp, excluded):
    """Move para fora do caminho da restauração o que o backup não tem (tmp/, .git aninhado). → [(stash, dest)]."""
    import tempfile
    sp_name, moved = os.path.basename(sp), []
    stash_root = None
    _criadas = _STASH_CRIADAS[:] = []     # pastas que o stash criou (o backup mora na fábrica): saem vazias no fim
    for e in _excluded_roots(excluded):
        parts = e.split("/")
        if parts[0] in (sp_name, LEGACY, NEW):
            cur = os.path.join(sp, *parts[1:])
            # o mover-para-zonas pode ter levado o excluído (tmp/, .git aninhado) para a zona: acha lá e devolve ao
            # caminho de antes (o que o backup restaura é o layout de antes)
            na_zona = os.path.join(sp, *zonas.pasta("/".join(parts[1:])).split("/")) if len(parts) > 1 else cur
        else:
            cur = na_zona = os.path.join(target, *parts)
        if not os.path.lexists(cur):
            if na_zona == cur or not os.path.lexists(na_zona):
                continue
            src = na_zona
        else:
            src = cur
        _trava_escrita(target, src, sp=sp, link=True)
        if stash_root is None:
            bkd = os.path.join(sp, *BK.split("/"))
            _trava(_recusa_swarm(None, bkd, sp=sp))
            _criadas.extend(d for d in (bkd, os.path.dirname(bkd)) if not os.path.lexists(d))
            os.makedirs(bkd, exist_ok=True)
            stash_root = tempfile.mkdtemp(prefix=".restore-stash-", dir=bkd)
        st = os.path.join(stash_root, str(len(moved)))
        os.rename(src, st)
        moved.append((st, cur))
    return stash_root, moved


def _unstash(stash_root, moved):
    for st, cur in moved:
        if os.path.lexists(cur):
            _remove(cur)
        os.makedirs(os.path.dirname(cur), exist_ok=True)
        os.rename(st, cur)
    if stash_root:
        shutil.rmtree(stash_root, ignore_errors=True)
    for d in _STASH_CRIADAS:                      # só as que o stash criou e ficaram vazias (a mais funda primeiro)
        try:
            os.rmdir(d)
        except OSError:
            pass
    del _STASH_CRIADAS[:]


def restore_backup(target, rel, manifest, layout_legacy=False):
    """Restaura o backup. layout_legacy: o alvo estava no legado — desfaz o rename-dir (se já rodou) antes."""
    new = paths.specialists_dir(target)
    sp = legacy_root(target) if layout_legacy else new
    if layout_legacy and os.path.lexists(new) and new != sp:
        if not os.path.lexists(sp):
            os.rename(new, sp)
        else:
            nb, ob = os.path.join(new, *BK.split("/")), os.path.join(sp, *BK.split("/"))
            if os.path.isdir(nb):
                os.makedirs(ob, exist_ok=True)
                for name in os.listdir(nb):
                    if not os.path.lexists(os.path.join(ob, name)):
                        os.rename(os.path.join(nb, name), os.path.join(ob, name))
            _remove(new)
    src = backup_abs(target, rel) if rel.startswith(FAB_PREFIXO) else os.path.join(
        sp, *os.path.normpath(rel).split(os.sep)[1:])
    from cslib import json5io
    meta = json5io.read(os.path.join(src, "manifest.json5"), required=False) or {}
    stored = meta.get("stored_as") or {}
    stash_root, moved = _stash_excluded(target, sp, meta.get("excluded") or [])
    try:
        _wipe(sp)
        for name in sorted(os.listdir(os.path.join(src, "specialists"))):
            _copy(os.path.join(src, "specialists", name), os.path.join(sp, name))
        if [n for n in _entradas_antigas(sp) if n != "backups"]:
            _devolve_backups(sp, os.path.basename(rel))
        for r, existed in sorted(manifest.items()):
            cur = os.path.join(target, r)
            if os.path.lexists(cur):
                _remove(cur)
            if existed:
                b = os.path.join(src, *stored.get(r, "outside/" + r.replace(os.sep, "/")).split("/"))
                if not os.path.lexists(b):                        # backup antigo (sem stored_as)
                    b = os.path.join(src, "outside", r)
                _copy(b, cur)
    finally:
        _unstash(stash_root, moved)


# ------------------------------------------------------------------ preservação

def preserved_snapshot(target):
    """{relpath: sha256} de entrevista, aprovações, cartões, board/eventos e memória (o que o upgrade não refaz).
    Lê a pasta VIGENTE (o legado enquanto o rename-dir não rodou); relpaths relativos a ela (comparáveis)."""
    import hashlib
    sp = state_root(target)
    out = {}
    for rel in PRESERVED_PATHS:
        p = zp(sp, rel)                      # onde está hoje (zonas ou layout antigo); a chave é o nome LÓGICO
        files = [p] if os.path.isfile(p) else []
        if os.path.isdir(p):
            for d, _, fs in os.walk(p):
                files += [os.path.join(d, f) for f in fs]
        for f in files:
            with open(f, "rb") as fh:
                key = os.path.join(rel, os.path.relpath(f, p)) if os.path.isdir(p) else rel
                out[key] = hashlib.sha256(fh.read()).hexdigest()
    return out


def preserved_violations(before, after):
    return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))


def events_snapshot(target):
    """(tamanho, sha256) dos bytes de events.jsonl da árvore (pasta VIGENTE); None se não existe."""
    import hashlib
    p = zp(state_root(target), "events.jsonl")
    if not os.path.isfile(p):
        return None
    with open(p, "rb") as fh:
        data = fh.read()
    return len(data), hashlib.sha256(data).hexdigest()


def events_append_violation(before, target):
    """state-format ANEXA 1 evento: os bytes antigos de events.jsonl têm de continuar como prefixo. → texto do
    problema ou None. Reescrita, truncamento ou remoção de evento antigo são violação."""
    import hashlib
    if before is None:
        return None
    p = zp(state_root(target), "events.jsonl")
    if not os.path.isfile(p):
        return "%s/%s sumiu" % (os.path.basename(state_root(target)), zonas.pasta("events.jsonl"))
    with open(p, "rb") as fh:
        data = fh.read()
    if len(data) < before[0] or hashlib.sha256(data[:before[0]]).hexdigest() != before[1]:
        return "%s/%s: eventos antigos reescritos (a migração só pode ANEXAR)" % (
            os.path.basename(state_root(target)), zonas.pasta("events.jsonl"))
    return None


# ------------------------------------------------------------------ aplicação

def do_state_tree(target, say):
    """Ação state-tree: orquestra `cs-state migrate state-tree` do motor (o motor converte, faz backup e é
    idempotente). Sem board legado e sem árvore (alvo pausado antes do harness, nada para converter) → nada a fazer."""
    sd = paths.specialists_dir(target)
    has_board = os.path.isfile(zp(sd, "state/board.json5"))
    has_tree = os.path.isfile(zp(sd, "events.jsonl"))
    if not has_board and not has_tree:
        say("    state-tree: nada a migrar (sem %s/%s)" % (NEW, zonas.pasta("state/board.json5")))
        return True, ""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=target)
    env.pop("CS_GUARD_OFF", None)
    cmd = [sys.executable, STATE_PY, "--root", target, "--actor", "lead", "migrate", "state-tree"]
    try:
        p = subprocess.run(cmd, cwd=target, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=CMD_TIMEOUT)
    except subprocess.TimeoutExpired:
        return False, "cs-state migrate state-tree: timeout (%ds)" % CMD_TIMEOUT
    out, err = p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")
    if p.returncode != 0:
        return False, "cs-state migrate state-tree → exit %d\n%s" % (p.returncode, _tail(err or out))
    say("    cs-state migrate state-tree: ok%s" % ((" — " + out.strip().splitlines()[-1]) if out.strip() else ""))
    return True, ""


def _state_format_cmd(root, dry):
    """(rc, stdout, stderr) de `cs-state migrate state-format [--dry-run]` com o motor DA SKILL (o do alvo pode ser
    anterior e não conhecer o comando)."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    env.pop("CS_GUARD_OFF", None)
    cmd = [sys.executable, STATE_PY, "--root", root, "--actor", "lead", "migrate", "state-format"]
    if dry:
        cmd.append("--dry-run")
    try:
        p = subprocess.run(cmd, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=CMD_TIMEOUT)
    except subprocess.TimeoutExpired:
        return 124, "", "cs-state migrate state-format: timeout (%ds)" % CMD_TIMEOUT
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def _plan_state_format(plan, root, kinds):
    """Linhas do plano para a ação state-format, pelo --dry-run do motor (não escreve). Define plan['conflict']
    se o motor recusa (validate reprovado)."""
    if "state-tree" in kinds and not os.path.isfile(zp(paths.specialists_dir(root), "events.jsonl")):
        return ["state-format: depois do state-tree (que já grava o estado em .json) o que sobrar em .json5 vira "
                ".json; a lista exata sai na aplicação"]
    rc, out, err = _state_format_cmd(root, True)
    if rc != 0:
        plan["conflict"] = ("state-format --dry-run recusado (exit %d); corrija o estado e rode de novo:\n%s"
                            % (rc, _tail(err or out)))
        return []
    lines = [l for l in out.splitlines() if l.strip()]
    if not any("→" in l for l in lines):
        return ["state-format: " + (lines[-1].strip() if lines else "nada a migrar: estado já em JSON")]
    head = [l for l in lines if "→" not in l]
    pairs = [l.strip() for l in lines if "→" in l]
    return ["state-format: " + (head[0].strip() if head else "estado .json5 → .json")] + \
           ["%s/%s" % (NEW, l) for l in pairs]


def do_state_format(target, say):
    """Ação state-format: orquestra `cs-state migrate state-format` do motor DA SKILL (idempotente; UM evento
    encadeado que só anexa; recusa se o validate não passa). Falhou → False (o apply restaura o backup)."""
    rc, out, err = _state_format_cmd(target, False)
    if rc != 0:
        return False, "cs-state migrate state-format → exit %d\n%s" % (rc, _tail(err or out))
    say("    cs-state migrate state-format: ok%s" % ((" — " + out.strip().splitlines()[0]) if out.strip() else ""))
    return True, ""


def _item_status_cmd(root, dry):
    """(rc, stdout, stderr) de `cs-state migrate item-status [--dry-run]` com o motor DA SKILL."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    env.pop("CS_GUARD_OFF", None)
    cmd = [sys.executable, STATE_PY, "--root", root, "--actor", "lead", "migrate", "item-status"]
    if dry:
        cmd.append("--dry-run")
    try:
        p = subprocess.run(cmd, cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=CMD_TIMEOUT)
    except subprocess.TimeoutExpired:
        return 124, "", "cs-state migrate item-status: timeout (%ds)" % CMD_TIMEOUT
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def _plan_item_status(plan, root, kinds):
    """Linhas do plano para a ação item-status, pelo --dry-run do motor (não escreve)."""
    has_tree = os.path.isfile(zp(paths.specialists_dir(root), "events.jsonl"))
    if not has_tree:
        return ["item-status: sem estado em árvore ainda; nada a regravar (o que o state-tree/state-format criar já "
                "nasce com `status`)"]
    rc, out, err = _item_status_cmd(root, True)
    if rc != 0:
        return ["item-status: a contagem exata sai na aplicação (dry-run do motor: exit %d)" % rc]
    lines = [l.rstrip() for l in out.splitlines() if l.strip()]
    pend = "state-format" in kinds
    head = "item-status: " + (lines[0] if lines else "nada a regravar")
    if pend:
        head += " (estimativa antes do state-format; a contagem final sai na aplicação)"
    # só a contagem: os ids ficam fora do plano (o bloco de itens presos é o único que cita id, junto do comando)
    skipped = [l for l in lines[1:] if "pulados" in l]
    if skipped:
        n = len([x for x in skipped[0].split(":", 1)[-1].split(",") if x.strip()])
        head += "; %d item(ns) sem .json pulado(s) (o state-format converte antes)" % n
    return [head]


def do_item_status(target, say):
    """Ação item-status: orquestra `cs-state migrate item-status` do motor DA SKILL (regrava só o que difere; sem
    evento; idempotente). Falhou → False (o apply restaura o backup)."""
    rc, out, err = _item_status_cmd(target, False)
    if rc != 0:
        return False, "cs-state migrate item-status → exit %d\n%s" % (rc, _tail(err or out))
    say("    cs-state migrate item-status: ok%s" % ((" — " + out.strip().splitlines()[0]) if out.strip() else ""))
    return True, ""


def _run_action(target, run, a, allow_outside, say, record=None):
    k = a["kind"]
    if k == "rename-dir":
        return do_rename(target, say, record)
    if k == KIND_ZONAS:
        return do_mover(target, say, record)
    if k == KIND_FABRICA:
        return do_fabrica(target, say, record)
    if k == "state-tree":
        return do_state_tree(target, say)
    if k == "state-format":
        return do_state_format(target, say)
    if k == "item-status":
        return do_item_status(target, say)
    if k == "harness":
        steps = [_harness_argv(target, run, allow_outside=allow_outside)]
    elif k == "emit":
        steps = [["emit"] + (["--include-emitted"] if allow_outside else [])]
    elif k == "scan":
        steps = [["scan", "--layers", ",".join(a["layers"])] + (["--no-exec"] if a.get("no_exec") else [])]
    elif k == "facts-refresh":
        rc, out, err = run_cs(target, ["facts", "check", "--layers", ",".join(a["layers"])])
        if rc == 0:
            say("    facts-refresh: fatos frescos; nada refeito")
            return True, ""
        steps = [["scan", "--layers", ",".join(a["layers"])]]
    elif k == "schema":
        script = _script_path(a["script"])
        if not os.path.isfile(script):
            return False, "conversor ausente: %s" % script
        env = dict(os.environ, CLAUDE_PROJECT_DIR=target)
        p = subprocess.run([sys.executable, script, "--target", target], cwd=target, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CMD_TIMEOUT)
        if p.returncode != 0:
            return False, "schema %s exit %d\n%s" % (a["script"], p.returncode,
                                                     _tail(p.stderr.decode("utf-8", "replace")))
        say("    schema %s: ok" % a["script"])
        return True, ""
    elif k in V.REEXAM_KINDS:
        say("    AVISO: %s — haverá reexame dos especialistas afetados" % k)
        if not a.get("argv"):
            return True, ""
        steps = [list(a["argv"])]
    else:
        return False, "ação %s não implementada" % k
    for argv in steps:
        rc, out, err = run_cs(target, argv)
        if rc != 0:
            say("    cs.py %s: FALHOU (exit %d)" % (" ".join(argv), rc))
            return False, "cs.py %s → exit %d\n%s" % (" ".join(argv), rc, _excerpt(out + "\n" + err))
        say("    cs.py %s: ok" % " ".join(argv))
    return True, ""


def _emitted_with_legacy(target):
    """[rel] dos emitidos (manifesto do emit) que ainda citam o caminho legado."""
    bad = []
    for rel in _emit_manifest_paths(target):
        p = os.path.join(target, rel)
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        try:
            with open(p, "rb") as fh:
                txt = fh.read().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if _LEGACY_RE.search(txt):
            bad.append(rel)
    return bad


def _reemit_if_legacy(target, plan, allow_outside, say):
    """Emitido citando o legado depois das ações: traduz os dados do emit e REEMITE (nunca edita o emitido)."""
    bad = _emitted_with_legacy(target)
    if not bad or not any(a["kind"] == "emit" for a in plan["actions"]):
        return True, ""
    translate_emit_data(paths.specialists_dir(target))
    argv = ["emit"] + (["--include-emitted"] if allow_outside else [])
    rc, out, err = run_cs(target, argv)
    if rc != 0:
        say("    cs.py %s (reemissão): FALHOU (exit %d)" % (" ".join(argv), rc))
        return False, "cs.py %s (reemissão) → exit %d\n%s" % (" ".join(argv), rc, _excerpt(out + "\n" + err))
    say("    cs.py %s: ok (reemitido: %d emitido(s) citavam %s/)" % (" ".join(argv), len(bad), LEGACY))
    return True, ""


def atesta_mover(target, record, say):
    """O pre-commit só libera mudança em área protegida que a FERRAMENTA atestou. O que o mover mexeu fora do `install`
    e do `emit` (mecanismo antigo removido, aprovações e config movidos/migrados) é atestado aqui, com o conteúdo que
    ficou no disco (remoção = None). Sem git no alvo: nada a atestar."""
    escritos, removidos = record.get("mover_escritos") or [], record.get("mover_removidos") or []
    if not escritos and not removidos:
        return True, ""
    eng = os.path.join(V.HERE, "harness", "engine")
    if eng not in sys.path:
        sys.path.insert(0, eng)
    import attest
    ws = {}
    for rel in escritos:
        p = os.path.join(target, rel)
        if os.path.isfile(p) and not os.path.islink(p) and attest.attestable(rel):
            with open(p, "rb") as fh:
                ws[rel] = fh.read()
    for rel in removidos:
        if not os.path.lexists(os.path.join(target, rel)) and attest.attestable(rel):
            ws[rel] = None
    _, prob = attest.record(target, ws, "upgrade", V.current_version())
    if prob:
        return False, "mover-para-zonas: " + prob
    say("    atestado do pre-commit: %d caminho(s) do mover-para-zonas" % len(ws))
    return True, ""


def sem_inventario(target):
    """True se o inventário que o emit lê (`facts/inventory`, json5|json, pelo mapa de zonas) não existe no alvo."""
    return not any(os.path.isfile(zonas.swarm_path(target, "facts/inventory" + ext)) for ext in (".json5", ".json"))


def harness_stage_pending(run):
    """U-1: o alvo parou ANTES da subetapa que instala o harness (validate.5 não feita e run não finalizado)?"""
    run = run or {}
    if run.get("current_stage") == "finished":
        return False
    for st in (run.get("stages") or {}).values():
        sub = ((st or {}).get("substages") or {}).get(HARNESS_SUBSTAGE)
        if sub is not None:
            return (sub or {}).get("status") != "done"
    return bool(run.get("stages"))          # tem etapas registradas, mas nunca chegou em validate.5


def _only_precommit_failed(out):
    fails = [l for l in (out or "").splitlines() if l.startswith("FALHA")]
    return bool(fails) and all(PRECOMMIT_PROBE in l for l in fails)


def verify(target, say, run=None, hook_before=None):
    """Verificação pós-ações. `run`/`hook_before` (U-1): alvo pausado antes de validate.5 e sem pre-commit antes do
    upgrade → a sonda do pre-commit (efeito de validate.5) não reprova; qualquer outra sonda reprova normalmente.
    Alvo que já passou de validate.5 (ou que já tinha o hook) continua exigindo o pre-commit."""
    lenient = run is not None and not hook_before and harness_stage_pending(run)
    for argv in VERIFY:
        if tuple(argv) == ("emit", "validate") and sem_inventario(target):
            say("    cs.py emit validate: pulado — sem inventário em %s/%s (alvo podado à mão ou ainda sem scan): não há "
                "o que conferir e o upgrade não recria nada; `cs.py scan` refaz o inventário" % (
                    NEW, zonas.pasta("facts/inventory.json5")))
            continue
        rc, out, err = run_cs(target, list(argv))
        if rc != 0 and lenient and tuple(argv) == ("harness", "selftest") and _only_precommit_failed(out):
            say("    cs.py harness selftest: ok — pre-commit não exigido: %s ainda não feita (o alvo instala ao "
                "retomar a etapa)" % HARNESS_SUBSTAGE)
            continue
        if rc != 0:
            say("    cs.py %s: FALHOU (exit %d)" % (" ".join(argv), rc))
            return False, "cs.py %s → exit %d\n%s" % (" ".join(argv), rc, _excerpt(out + "\n" + err))
        say("    cs.py %s: ok" % " ".join(argv))
    return True, ""


def regenerate_notebooks(target, say):
    """iter21 (0.12.0, DEC-1): depois de reinstalar o motor, gera/regenera os cadernos
    `.claude/agent-memory/<agente>/MEMORY.md` a partir das lições EXISTENTES pelo cs-mem instalado (`cs-mem notebook`):
    o bloco no topo é o do cs-mem (o pre-commit aceita), a área livre do agente é preservada byte a byte. Sem o cs-mem
    instalado (layout antigo) não há o que gerar. Idempotente: mesmo bloco ⇒ mesmos bytes."""
    mem = zp(state_root(target), "harness/mem.py")
    if not os.path.isfile(mem):
        return True, ""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=target)
    p = subprocess.run([sys.executable, mem, "--root", target, "notebook"], cwd=target, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CMD_TIMEOUT)
    if p.returncode != 0:
        return False, "cs-mem notebook exit %d\n%s" % (p.returncode, _tail(p.stderr.decode("utf-8", "replace")))
    say("    cadernos dos agentes regenerados a partir das lições (cs-mem notebook): ok")
    return True, ""


def apply(target, allow_outside=False, out=None):
    """→ exit code. 0 aplicado (ou nada a fazer) · 1 falhou e restaurou · 3 recusado sem escrever."""
    out = out or sys.stdout
    say = lambda s: out.write(s + "\n")  # noqa: E731
    plan = build_plan(target)
    say(render_plan(plan))
    if not plan["migrations"]:
        return 0
    if plan["conflict"]:
        sys.stderr.write("upgrade recusado (nada escrito): %s\n" % plan["conflict"].splitlines()[0])
        return 3
    if plan["outside"] and not allow_outside:
        sys.stderr.write("upgrade recusado (nada escrito): %d escrita(s) FORA de %s/ exigem "
                         "--include-emitted (mostre a lista acima ao usuário antes)\n"
                         % (len(plan["outside"]), LEGACY if plan["layout_legacy"] else NEW))
        return 3
    if "state-format" in [a["kind"] for a in plan["actions"]] and not plan["layout_legacy"]:
        if plan.get("layout_old"):
            # alvo ainda no layout antigo da .swarm: o motor novo só lê as zonas. A pré-condição roda sobre o estado
            # JÁ nas zonas — a mesma simulação descartável do plano (_simulate_rename); o alvo real não é tocado.
            tmp, sim = _simulate_rename(target)
            try:
                rc, vout, verr = run_cs(sim, ["harness", "validate", "--strict", "--allow-empty"])
            finally:
                _FAB_SIM.pop(sim, None)
                shutil.rmtree(tmp, ignore_errors=True)
        else:
            rc, vout, verr = run_cs(target, ["harness", "validate", "--strict", "--allow-empty"])
        if rc != 0:
            sys.stderr.write("upgrade recusado (nada escrito): o estado do alvo não passa em `harness validate "
                             "--strict` ANTES da migração de formato (state-format); corrija e rode de novo:\n%s\n"
                             % _excerpt(vout + "\n" + verr))
            return 3
        say("  harness validate --strict antes da migração: ok")
    rel = plan["backup"]
    hook_before = os.path.lexists(os.path.join(target, ".git", "hooks", "pre-commit"))
    manifest = make_backup(target, rel, [p for _, _, p in plan["outside"]])
    say("aplicando (backup em %s):" % rel)
    keep = preserved_snapshot(target)
    kinds_now = [a["kind"] for a in plan["actions"]]
    explicit = any(k in EXPLICIT_KINDS and k != "state-format" for k in kinds_now)
    ev_before = events_snapshot(target) if "state-format" in kinds_now else None
    ok, why = True, ""
    record = {}
    for a in plan["actions"]:
        try:
            ok, why = _run_action(target, plan["run"], a, allow_outside, say, record)
        except Exception as exc:  # qualquer falha de ação → restauração (nunca meio-aplicado)
            ok, why = False, "%s: %s" % (a["kind"], exc)
        if not ok:
            break
    if ok and plan["renaming"]:
        try:                         # resíduo do caminho legado deixado por ações posteriores (idempotente)
            # emitidos (manifesto do emit) NÃO são editados: G7 compara o hash; se ainda citam o legado, reemite
            left = rewrite_legacy_refs(target, include_emitted=False)
            if left:
                say("    rename-dir: %d caminho(s) legado(s) residual(is) reescrito(s)" % len(left))
            ok, why = _reemit_if_legacy(target, plan, allow_outside, say)
        except Exception as exc:
            ok, why = False, "rename-dir (resíduo): %s" % exc
    if ok and "harness" in kinds_now:
        ok, why = regenerate_notebooks(target, say)
    if ok and KIND_ZONAS in kinds_now:
        ok, why = atesta_mover(target, record, say)
    if ok:
        say("verificando:")
        ok, why = verify(target, say, run=plan["run"], hook_before=hook_before)
    if ok and plan["renaming"] and os.path.lexists(legacy_root(target)):
        ok, why = False, "rename-dir: %s/ reapareceu depois das ações" % LEGACY
    if ok and "state-format" in kinds_now:
        why_ev = events_append_violation(ev_before, target)
        if why_ev:
            ok, why = False, why_ev
    if ok and not explicit:
        bad = preserved_violations(keep, preserved_snapshot(target))
        if bad:
            ok, why = False, ("o upgrade alterou conhecimento preservado sem migração explícita: %s"
                              % ", ".join(NEW + "/" + b for b in bad[:8]))
        else:
            say("    preservados intactos (entrevista, aprovações, cartões, board/eventos, memória): ok")
    if not ok:
        say("upgrade FALHOU: %s" % why)
        restore_backup(target, rel, manifest, plan["layout_legacy"])
        sys.stderr.write("upgrade FALHOU: %s\nbackup restaurado (%s); alvo continua em %s\n"
                         % (why, rel, plan["from"]))
        return 1
    run = stage_engine.read_run(target)
    hist = list(run.get("upgrade_history") or [])
    entry = {"from": plan["from"], "to": plan["to"], "at": log.now_iso(), "legacy": plan["legacy"],
             "migrations": [m["to"] for m in plan["migrations"]],
             "actions": [a["kind"] for a in plan["actions"]], "backup": rel,
             "reexam_required": plan["reexam"]}
    if record.get("translated"):
        entry["translated"] = record["translated"]
    if record.get("refs"):
        entry["refs"] = record["refs"]
    if record.get("apagados"):
        entry["apagados"] = record["apagados"]
    if record.get("fabrica"):
        entry["fabrica"] = record["fabrica"]
    if record.get("agente"):
        entry["agente"] = record["agente"]
    if record.get("dropped_residue"):
        entry["dropped_residue"] = record["dropped_residue"]
    hist.append(entry)
    run["skill_version"] = plan["to"]
    run["upgrade_history"] = hist
    stage_engine.write_run(target, run)
    log.ledger(target, "upgrade", actor="cs.py upgrade", **{k: v for k, v in entry.items() if k != "at"})
    say("upgrade aplicado: %s → %s (run.json5 skill_version + upgrade_history)" % (plan["from"], plan["to"]))
    return 0
