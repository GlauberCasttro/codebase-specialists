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


def fabrica_zonas():
    """{zona (relativa a .swarm/): subpasta na pasta da fábrica} da seção `fabrica` do mapa (cópia)."""
    m = _CACHE.get("fabrica")
    if m is None:
        tab = json5io.read(_NOMES)
        m = {str(k): str(v) for k, v in (tab.get("fabrica") or {}).items()}
        _CACHE["fabrica"] = m
    return dict(m)


def destino_fabrica(rel_zona):
    """Caminho (já nas zonas, relativo a `.swarm/`) → caminho relativo à PASTA DA FÁBRICA se a zona é da fábrica;
    senão None. Ex.: `regeneracao/sondas/x` → `regeneracao/sondas/x`; `trabalho/copias/y` → `copias/y`."""
    partes = [p for p in str(rel_zona).replace("\\", "/").split("/") if p and p != "."]
    for zona, sub in fabrica_zonas().items():
        zp = zona.split("/")
        if partes[:len(zp)] == zp:
            return "/".join([sub] + partes[len(zp):])
    return None


def eh_da_fabrica(rel):
    """True se o caminho do layout canônico (`rel`, relativo a `.swarm/`) mora na pasta da fábrica."""
    return destino_fabrica(pasta(rel)) is not None


def swarm_path(target, *parts):
    """Caminho de um item do layout canônico (`parts` podem trazer `/`): `<alvo>/.swarm/<zona>/...`, ou, se a zona é
    da fábrica, `<pasta da fábrica do alvo>/<subpasta>/...` (fora do alvo; `cslib.fabrica`)."""
    rel = pasta("/".join(p for p in parts if p))
    fab = destino_fabrica(rel) if rel else None
    if fab is not None:
        from . import fabrica  # tardio: só quem toca zona da fábrica precisa dela
        return os.path.join(fabrica.pasta_fabrica(target), *fab.split("/"))
    return os.path.join(target, STATE_DIR, *rel.split("/")) if rel else os.path.join(target, STATE_DIR)


def _abrevia_home(caminho):
    """`caminho` com o HOME (`os.path.expanduser("~")`) trocado por `~` quando o HOME é prefixo EXATO de segmento
    (`<HOME>/x` → `~/x`; `<HOME>2/x` fica). Sem HOME resolvível: inalterado."""
    home = os.path.expanduser("~")
    if not home or home == "~" or not os.path.isabs(home):
        return caminho
    home = home.rstrip("/\\") or home
    if caminho == home:
        return "~"
    for sep in {os.sep, "/"}:
        if caminho.startswith(home + sep):
            return "~" + os.sep + caminho[len(home) + 1:]
    return caminho


def rotulo(rel, target=None):
    """Caminho EXIBIDO ao usuário (mensagens, ajuda) de um caminho do layout canônico (`rel`, relativo a `.swarm/`).
    Só mensagem: nunca gravar o resultado em arquivo versionado do alvo (com `target` ele pode trazer o HOME).

    - zona do alvo: `.swarm/<zona>/...` (com ou sem `target`);
    - zona da fábrica (`destino_fabrica` não é None: `regeneracao/`, `trabalho/temporario`, `trabalho/copias`):
      - sem `target` (ajuda, docs, aviso): o rótulo `fabrica:<subpasta>/...`;
      - com `target` (erro que pede ao usuário para abrir/consertar o arquivo): o caminho REAL na pasta da fábrica
        do alvo (`swarm_path`), abreviado com `~` quando está sob o HOME.

    Ex.: `rotulo("team.json5")` → `.swarm/projeto/time.json5`; `rotulo("panel/x.json5")` →
    `fabrica:regeneracao/painel/x.json5`; `rotulo("panel/x.json5", alvo)` →
    `~/.codebase-specialists/<nome>-<hash12>/regeneracao/painel/x.json5`."""
    rel = pasta(rel)
    fab = destino_fabrica(rel) if rel else None
    if fab is None:
        return STATE_DIR + "/" + rel if rel else STATE_DIR
    if target is None:
        return "fabrica:" + fab
    return _abrevia_home(swarm_path(target, rel))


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


# ------------------------------------------------------------------ rastro da fábrica na .swarm/ (0.19.x/0.20.0, D-103)

# Saídas da árvore que a árvore canônica (0.21.0) também tira do alvo, além das zonas da fábrica (`fabrica_zonas`).
# CÓPIA de `upgrade.core.RASTRO_FORA_DAS_ZONAS` (a fonte; este módulo não importa o upgrade): mudou lá, muda aqui — o
# teste `cslib/tests/test_iter35_fabrica.py::DetectorRastro.test_lista_igual_a_do_upgrade` confere as duas.
RASTRO_FORA_DAS_ZONAS = ("fonte", "docs", "LEIA-ME.md", "sanitize.json5")


def achados_rastro_fabrica(target):
    """[caminho relativo ao alvo] do rastro da fábrica que a `.swarm/` ainda guarda (layout 0.19.x/0.20.0): cada zona da
    fábrica (`regeneracao/`, `trabalho/temporario/`, `trabalho/copias/`) e cada saída que a árvore canônica tira do
    alvo (`fonte/`, `docs/`, `LEIA-ME.md`, `sanitize.json5`) que existe (mesmo symlink). MESMA regra de
    `upgrade.core._tem_rastro` (o que o `cs.py upgrade --apply` leva para a pasta da fábrica): `.swarm/` inexistente,
    que não é pasta, ou symlink → [] (o upgrade também não mexe). Pasta real ganha a barra final.

    Consulta pura: quem decide recusar é o porteiro do `cs.py` (`_layout_gate`), que só recusa quando o upgrade tem
    o que aplicar ao alvo (versão do alvo atrás da skill) — é aí que o rastro sai da `.swarm/`.

    Ex.: `.swarm/{projeto/, regeneracao/, sanitize.json5}` → ['.swarm/regeneracao/', '.swarm/sanitize.json5'];
         `.swarm/{projeto/, trabalho/, motor/}` → []."""
    sd = os.path.join(target, STATE_DIR)
    if not os.path.isdir(sd) or os.path.islink(sd):
        return []
    out = []
    for top in list(fabrica_zonas()) + list(RASTRO_FORA_DAS_ZONAS):
        p = os.path.join(sd, *top.split("/"))
        if os.path.lexists(p):
            out.append(STATE_DIR + "/" + top + ("/" if os.path.isdir(p) and not os.path.islink(p) else ""))
    return out


def mensagem_rastro_fabrica(comando, achados, target=None):
    """Texto da recusa (exit 3) de `comando` num alvo cuja `.swarm/` ainda guarda o rastro da fábrica: cita o que está
    fora do lugar, explica que o `cs.py upgrade --apply` leva esse rastro para a pasta da fábrica (com `target`, o
    caminho REAL abreviado com `~`) e manda rodar o upgrade."""
    onde = "a pasta da fábrica"
    if target:
        try:
            from . import fabrica  # tardio: zonas não depende da fábrica no topo
            onde = "a pasta da fábrica (%s)" % _abrevia_home(fabrica.pasta_fabrica(target))
        except Exception:   # raiz inválida etc.: a mensagem continua (fail-closed: a recusa vale do mesmo jeito)
            pass
    return ("%s recusado: a %s/ ainda guarda o rastro da fábrica do layout 0.19.x/0.20.0 (%s); nada foi escrito — "
            "o comando gravaria o rastro novo na pasta da fábrica e deixaria o antigo na %s/, e o upgrade pararia "
            "no conflito. O `cs.py upgrade --apply` leva esse rastro para %s, fora do repositório (inventário, grafo "
            "e roteiros vão para %s/projeto/conhecimento/): %s, e rode %s de novo"
            % (comando, STATE_DIR, ", ".join(achados), STATE_DIR, onde, STATE_DIR, UPGRADE_HINT, comando))
