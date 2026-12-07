"""Zonas da `.swarm/` — leitor fino da seção `pastas` de `scripts/harness/engine/nomes.json5`.

FONTE ÚNICA do mapa pasta-antiga → pasta-nova (relativo a `.swarm/`). Este módulo NÃO guarda valores: lê a tabela da
própria skill (caminho relativo a este arquivo) e responde. Consulta pura (não cria pasta, não decide permissão).

Regra de casamento: por PREFIXO DE SEGMENTOS, o mais longo vence. Caminho sem entrada (já novo, fixo ou fora do
mapa) volta INALTERADO — quem chama nunca precisa tratar "não achou".

Os nomes de entrada seguem o layout canônico (en) que o código conhece (`facts`, `state/memory`, `team.json5`...);
o resultado é o caminho nas zonas (`projeto/fatos`, `trabalho/memoria`, `projeto/time.json5`...).

Exemplos (relativos a `.swarm/`):

    >>> pasta("facts/glossary.json5")
    'projeto/fatos/glossary.json5'
    >>> pasta("facts/inventory.json5")          # a camada de inventário vai para a zona regeneracao
    'regeneracao/inventario.json5'
    >>> pasta("state/memory/agents/dev.json5")  # `state/memory` vence `state`
    'trabalho/memoria/agents/dev.json5'
    >>> pasta("state/board.json5")
    'trabalho/estado/board.json5'
    >>> pasta("projeto/time.json5")             # já novo: inalterado
    'projeto/time.json5'
    >>> swarm_path("/alvo", "probes", "bank.json5")
    '/alvo/.swarm/regeneracao/sondas/bank.json5'
    >>> redirecionados("facts")                 # arquivos de facts/ que NÃO vão para a pasta de facts/
    [('inventory.json5', 'regeneracao/inventario.json5'), ('graph.json5', 'regeneracao/grafo.json5')]
"""

import os

from . import json5io

STATE_DIR = ".swarm"  # espelho de cslib.paths.STATE_DIR (paths importa este módulo, não o inverso)

_NOMES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "harness", "engine", "nomes.json5")
_CACHE = {}


def mapa():
    """{antigo: novo} da seção `pastas` (cópia; carregada uma vez por processo)."""
    m = _CACHE.get("pastas")
    if m is None:
        tab = json5io.read(_NOMES)
        m = {str(k): str(v) for k, v in (tab.get("pastas") or {}).items()}
        _CACHE["pastas"] = m
    return dict(m)


def pasta(rel):
    """Caminho relativo a `.swarm/` (layout canônico) → caminho nas zonas. Sem entrada: devolve `rel` normalizado."""
    partes = [p for p in str(rel).replace("\\", "/").split("/") if p and p != "."]
    m = _CACHE.get("pastas") or (mapa() and _CACHE["pastas"])
    for n in range(len(partes), 0, -1):
        novo = m.get("/".join(partes[:n]))
        if novo is not None:
            return "/".join([novo] + partes[n:])
    return "/".join(partes)


def swarm_path(target, *parts):
    """`<alvo>/.swarm/<zona>/...` para um caminho do layout canônico (`parts` podem trazer `/`)."""
    rel = pasta("/".join(p for p in parts if p))
    return os.path.join(target, STATE_DIR, *rel.split("/")) if rel else os.path.join(target, STATE_DIR)


def rotulo(rel):
    """Caminho EXIBIDO ao usuário (mensagens, ajuda): `.swarm/<zona>/...` para um caminho do layout canônico."""
    rel = pasta(rel)
    return STATE_DIR + "/" + rel if rel else STATE_DIR


def redirecionados(pasta_en):
    """Entradas diretas de `pasta_en/` que o mapa leva para OUTRA pasta: [(nome, destino relativo a .swarm/)].
    Ex.: `redirecionados("facts")` → inventário e grafo (zona regeneracao). Ordem da tabela."""
    base = pasta(pasta_en)
    out = []
    for k, v in mapa().items():
        pai, _, nome = k.rpartition("/")
        if pai == pasta_en.strip("/") and "/" not in nome and os.path.dirname(v) != base:
            out.append((nome, v))
    return out


# ------------------------------------------------------------------ layout antigo (D-85: emit/install recusam)

UPGRADE_HINT = "rode `cs.py upgrade` (mostra o plano) e depois `cs.py upgrade --apply`"


def _tem_filho_mapeado(base, rel_base):
    """True se algum arquivo/symlink sob `base` (rel `rel_base`) tem entrada no mapa (sem seguir symlink)."""
    for d, dirs, files in os.walk(base):
        links = [x for x in dirs if os.path.islink(os.path.join(d, x))]
        dirs[:] = [x for x in dirs if x != "__pycache__" and x not in links]
        for f in files + links:
            rel = rel_base + "/" + os.path.relpath(os.path.join(d, f), base).replace(os.sep, "/")
            if pasta(rel) != rel:
                return True
    return False


def entradas_antigas(swarm_dir):
    """[nome] das entradas de TOPO de `swarm_dir` (a `.swarm/`) que o mapa `pastas` leva para outro lugar — o layout
    de antes da 0.19.0. Mesma regra do `cs.py upgrade` (`_entradas_antigas`), derivada só do mapa (sem tabela nova):

    - a entrada é chave do mapa (`pasta(n) != n`): `state/`, `team.json5`, `harness/`, `facts/`, `bin/`, `events.jsonl`,
      `specialists.mk`, `report.md`... → ANTIGA;
    - a entrada é pai de uma chave composta (`emit` de `emit/manifest.json5`) e é pasta real com um arquivo mapeado
      dentro (`emit/manifest.json5`) → ANTIGA; a mesma pasta sem arquivo mapeado (só coisas do usuário) → fica;
    - o resto fica: zonas novas (`motor/`, `projeto/`, `trabalho/`, `regeneracao/`, `docs/`), nomes iguais nos dois
      layouts (`.gitignore`, `LEIA-ME.md`, `pastas_fixas`, `.engine`, `instance.json`) e arquivo solto do usuário fora
      do mapa (`notas.md`).

    `swarm_dir` inexistente, que não é pasta, ou symlink → [] (nada a migrar por aqui). Ordem alfabética.

    Ex.: `.swarm/{state/, team.json5, harness/, .gitignore}` → ['harness', 'state', 'team.json5'];
         `.swarm/{projeto/, trabalho/, motor/, .gitignore, notas.md}` → []."""
    if not os.path.isdir(swarm_dir) or os.path.islink(swarm_dir):
        return []
    pais = set(k.split("/")[0] for k in mapa() if "/" in k)
    out = []
    for n in sorted(os.listdir(swarm_dir)):
        p = os.path.join(swarm_dir, n)
        if pasta(n) != n:
            out.append(n)
        elif n in pais and os.path.isdir(p) and not os.path.islink(p) and _tem_filho_mapeado(p, n):
            out.append(n)
    return out


def achados_layout_antigo(target):
    """[caminho relativo ao alvo] do que é ANTIGO no alvo: o diretório legado (`paths.LEGACY_STATE_DIR`, se
    existir, mesmo symlink) e cada entrada antiga da `.swarm/` (`entradas_antigas`). Alvo sem `.swarm/` (instalação nova) ou já nas
    zonas → []."""
    from . import paths  # tardio: paths importa este módulo no topo
    out = []
    lg = os.path.join(target, paths.LEGACY_STATE_DIR)
    if os.path.lexists(lg):   # pasta real ganha a barra final; arquivo (ou symlink) sai sem ela
        out.append(paths.LEGACY_STATE_DIR + ("/" if os.path.isdir(lg) and not os.path.islink(lg) else ""))
    sd = os.path.join(target, STATE_DIR)
    for n in entradas_antigas(sd):
        out.append(STATE_DIR + "/" + n + ("/" if os.path.isdir(os.path.join(sd, n)) else ""))
    return out


def layout_antigo(target):
    """True se o alvo ainda está no layout de antes da 0.19.0 (ver `achados_layout_antigo`)."""
    return bool(achados_layout_antigo(target))


def _tem_run(base):
    """True se `base` tem o run do alvo, no layout antigo (`run.json5`) ou nas zonas (`projeto/execucao.json5`)."""
    return any(os.path.isfile(os.path.join(base, *r.split("/"))) for r in ("run.json5", pasta("run.json5")))


def residuo_legado(target):
    """F4 (D-85): rótulo do diretório legado (`paths.LEGACY_STATE_DIR`) quando ele é RESÍDUO que o `cs.py upgrade` não
    migra; None se não há legado ou se o upgrade o migra (ou se a `.swarm/` ainda tem entradas antigas: aí é o
    upgrade que resolve). O upgrade só migra o legado que é pasta real com o run dentro e sem run na `.swarm/` (a
    mesma condição de `upgrade.core.is_legacy` + `read_run`); arquivo, symlink, pasta vazia ou sem run, ou legado
    ao lado de uma `.swarm/` que já tem o run nas zonas → resíduo (remover/mover à mão)."""
    from . import paths  # tardio: paths importa este módulo no topo
    lg = os.path.join(target, paths.LEGACY_STATE_DIR)
    if not os.path.lexists(lg):
        return None
    sd = os.path.join(target, STATE_DIR)
    if entradas_antigas(sd):
        return None
    migravel = os.path.isdir(lg) and not os.path.islink(lg) and _tem_run(lg) and not _tem_run(sd)
    if migravel:
        return None
    return paths.LEGACY_STATE_DIR + ("/" if os.path.isdir(lg) and not os.path.islink(lg) else "")


def mensagem_layout_antigo(comando, achados, target=None):
    """Texto da recusa (exit 3) de `comando` num alvo no layout antigo: cita o que é antigo e o `cs.py upgrade`.
    Com `target`, se o único achado é RESÍDUO do diretório legado (`residuo_legado`), diz que o upgrade não tem o que
    migrar e manda remover/mover o resíduo à mão, citando o caminho (fail-closed: a recusa continua)."""
    res = residuo_legado(target) if target else None
    if res and list(achados) == [res]:
        return ("%s recusado: sobrou %s do diretório legado, e o `cs.py upgrade` não tem o que migrar dele (a %s/ já "
                "está nas zonas, ou o legado não tem o run.json5 do alvo); nada foi escrito — confira o conteúdo, "
                "remova ou mova %s para fora do repositório à mão e rode %s de novo"
                % (comando, res, STATE_DIR, res, comando))
    mostra = ", ".join(achados)  # todas: são no máximo as entradas de topo do mapa (dezenas), e o usuário vê tudo
    return ("%s recusado: o alvo está no layout anterior à 0.19.0 (%s); nada foi escrito — %s, e rode %s de novo"
            % (comando, mostra, UPGRADE_HINT, comando))
