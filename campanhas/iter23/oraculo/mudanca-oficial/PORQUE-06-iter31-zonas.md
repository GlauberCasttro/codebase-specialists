# PORQUÊ — mudança oficial 06 do oráculo iter23: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

O alvo LEGADO (`base-legado`, instalado pela skill 0.12.x) é a ENTRADA do upgrade e continua no layout antigo. O
oráculo marca, por raiz, quem ainda está no layout antigo (`_OLD_ROOTS`): a raiz instalada pela skill antiga e os
clones dela; o `upgrade --apply` tira a raiz atualizada da marca. Nenhum ramo aceita os dois layouts para a mesma raiz.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 51 (+52-70) | — | `HD`, `OLD_HD`, `ZONE_DIRS`/`OLD_ZONE_DIRS`, `EVENTS`/`OLD_EVENTS`, `_OLD_ROOTS`, `_hd`, `_zone_dirs` | `harness`, `backlog`, `state`, `archive`, `events.jsonl` |
| 107 | `st`: `.swarm/harness/state.py` | `_hd(root)/state.py` | `harness` → `motor/harness` |
| 132 | `hook`: `.swarm/harness/guard.py` | `_hd(root)/guard.py` | `harness` |
| 195-202 | `item_files`: `.swarm/<zona>/…`, `.swarm/events.jsonl`; chave = caminho a partir da raiz | pasta da zona pelo layout da raiz; chave = `<zona>/<caminho dentro da zona>` (o MESMO lugar na árvore antes e depois das zonas) | `backlog`→`trabalho/backlog`, `state`→`trabalho/estado`, `archive`→`trabalho/arquivo`, `events.jsonl`→`trabalho/eventos.jsonl` |
| 213 | `find_item`: `.swarm/<zona>` | `_zone_dirs(root)[zona]` (o rótulo da zona devolvido segue `backlog/state/archive`) | idem |
| 311 (+332-335) | — | `make_target` marca a raiz da skill antiga como layout antigo | — |
| 318-319 | `.swarm/events.jsonl` (modo árvore) | `EVENTS` ou `OLD_EVENTS` pelo layout da raiz | `events.jsonl` |
| 328 (+354-357) | — | `clone` propaga a marca do layout | — |
| 416 (+446) | — | depois do `upgrade --apply` a raiz sai da marca (mover-para-zonas) | — |
| 747 | `specialists.mk` (raiz) | `.swarm/motor/atalhos.mk` (o `Makefile` segue na lista; opt-in) | `specialists.mk` → `motor/atalhos.mk` |
| 1009 | `.swarm/knowledge/notas-da-ana.md` | `.swarm/projeto/conhecimento/notas-da-ana.md` | `knowledge` → `projeto/conhecimento` |
| 1015 | `.swarm/harness/MANIFEST.json5` | `HD/MANIFEST.json5` | `harness` |
| 1019 | `.swarm/run.json5` | `.swarm/projeto/execucao.json5` | `run.json5` → `projeto/execucao.json5` |

Linhas trocadas: 13 removidas / 43 acrescentadas.

## Testes afetados (falhas na entrega: 31 FAIL + 2 ERROR = 33)

| Teste | Classe | Evidência |
|---|---|---|
| TestCA01 (4), TestCA02 (4), TestCA03 (3), TestCA04 (4), TestCA05 (3), TestCA06 (4), TestCA07 (3), TestCA10 controle/cs_state_version_alvo_instalado/manifest_alvo_instalado (3), setUpClass TestCA09 (1) | CAMINHO | fixture `make_target(SKILL)`: can't open `.swarm/harness/state.py` (l.317/113), ou `leg-*`/`base-legado-atualizado` idem; `item ... esperado 1 arquivo, achei []` (find_item em `.swarm/state`) — CONFIRMADO |
| TestCA10.test_ca10_cs_state_version_alvo_atualizado | CAMINHO | can't open `base-legado-atualizado/.swarm/harness/state.py` — CONFIRMADO |
| TestCA10.test_ca10_manifest_version_alvo_atualizado | CAMINHO | FileNotFound `.swarm/harness/MANIFEST.json5` (l.1015) — CONFIRMADO |
| TestCA08.test_ca08_plano_lista_itens_presos_com_comando | OUTRA (não patcheado) | l.882: o plano (`out+err`, código 0) não lista NENHUM dos 9 itens presos; a asserção lê só a saída do comando — não é caminho — CONFIRMADO |
| TestCA08.test_ca08_apply_relata_itens_presos_sem_alterar | OUTRA (não patcheado) | l.893: `apply` saiu 0 (l.889 passou) e a saída não lista os itens presos; `upgrade-report.md` não existe no produto — CONFIRMADO |

Os dois OUTRA não são alvo deste patch. A normalização da chave de `item_files` (helper comum ao CA-01) é necessária
para o CA-01 e faz a segunda metade do teste do apply (o item preso no MESMO lugar da árvore) poder medir depois das
zonas; o motivo da falha atual dele (itens presos não listados) continua.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (88 → 88 `assert`); nenhum `def` removido ou renomeado; nenhum skip novo.
- Os rótulos de zona devolvidos (`backlog`, `state`, `archive`) e as asserções sobre eles ficam iguais (os ids de zona
  gravados nos itens não mudaram, D-65/D-67).
- O alvo legado segue construído e conferido no layout antigo (entrada do upgrade).
