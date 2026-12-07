# PORQUÊ — mudança oficial 04 do oráculo iter25: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

O alvo legado 0.13.0 (`base-legado`) é a ENTRADA do upgrade e continua no layout antigo. O oráculo marca, por raiz,
quem está no layout antigo (`_OLD_ROOTS`: a raiz da skill antiga e os clones dela) e tira a marca da raiz atualizada
depois do `upgrade --apply`.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 43 (+44-66) | — | `HD`, `OLD_HD`, `ZONE_DIRS`/`OLD_ZONE_DIRS`, `EVENTS`/`OLD_EVENTS`, `_OLD_ROOTS`, `_hd`, `_zone_dirs`, `_events` | `harness`, `backlog`, `state`, `archive`, `events.jsonl` |
| 92 | `st`: `.swarm/harness/state.py` | `_hd(root)/state.py` | `harness` → `motor/harness` |
| 164 | `all_items`: `.swarm/<zona>` | `_zone_dirs(root)[zona]` (rótulo da zona inalterado) | `backlog`→`trabalho/backlog`, `state`→`trabalho/estado`, `archive`→`trabalho/arquivo` |
| 192, 198 | `DERIVE`: `sys.path` = `<alvo>/.swarm/harness` | o diretório do motor do alvo vai como `argv[2]` = `_hd(root)` | `harness` |
| 239-245 | `snap`: `.swarm/<zona>/…`, chave = caminho a partir da raiz | pasta pela zona; chave = `<zona>/<caminho dentro da zona>` | idem zonas |
| 250 | `events_bytes`: `.swarm/events.jsonl` | `_events(root)` | `events.jsonl` → `trabalho/eventos.jsonl` |
| 313 (+338-341) | — | `make_target` marca a raiz da skill antiga | — |
| 320-321 | `.swarm/events.jsonl` (modo árvore) | `_events(dest)` | `events.jsonl` |
| 330 (+359-362) | — | `clone` propaga a marca | — |
| 586 (+619) | — | depois do `upgrade --apply` a raiz sai da marca | — |
| 640 | "mudou de lugar": `relpath(p, raiz)` antes × depois | mesma zona e mesmo caminho DENTRO da zona (pasta da zona antiga antes, nova depois) | zonas |

Linhas trocadas: 11 removidas / 46 acrescentadas.

## Testes afetados (falhas na entrega: 10 FAIL + 6 ERROR = 16)

| Teste | Classe | Evidência |
|---|---|---|
| setUpClass TestCA01, TestCA02 (3), TestCA03 (4), TestCA04 (3) | CAMINHO | fixture `make_target(SKILL, "base-nova")` → can't open `.swarm/harness/state.py` (l.92) — CONFIRMADO |
| TestCA05.test_ca05_plano_lista_0131, test_ca05_apply_grava_status_em_todos_os_itens, test_ca05_apply_outros_campos_e_eventos_intacta, test_ca05_validate_strict_continua_depois_do_upgrade, test_ca05_segundo_apply_continua_idempotente | CAMINHO | `upgraded()`: FileNotFound `base-legado-atualizado/.swarm/events.jsonl` lido DEPOIS do apply (l.588/250) — o apply levou o log às zonas — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (52 → 52 `assert`); nenhum `def` removido ou renomeado; nenhum skip novo.
- `events.jsonl` continua exigido idêntico em bytes antes × depois (só o lugar segue o mapa); "não cria nem remove
  item", "status == CANON(derivado)", o 2º apply idempotente e o item no mesmo lugar da árvore seguem iguais.
- O alvo legado segue construído e conferido no layout antigo (entrada do upgrade).
