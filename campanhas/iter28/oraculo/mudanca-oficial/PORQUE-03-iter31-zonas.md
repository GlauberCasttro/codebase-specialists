# PORQUÊ — mudança oficial 03 do oráculo iter28: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

O alvo 0.15.0 (`base-0150`) é a ENTRADA do upgrade e continua no layout antigo; o oráculo marca, por raiz, o layout
antigo (`_OLD_ROOTS`) e tira a marca depois do `upgrade --apply`. O board plano (`flat_base`, fixture de harness da
skill 0.15.0) é gravado pela fixture no layout antigo: o clone `a` (motor 0.15.0) fica como está; o clone `b` (motor
sob teste, que só lê as zonas) recebe a MESMA fixture movida pelo mapa (`_flat_to_zones`, bytes intactos).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 54 (+55-97) | — | `HD`, `OLD_HD`, `ZONE_DIRS`/`OLD_ZONE_DIRS`, `EVENTS`/`OLD_EVENTS`, `_OLD_ROOTS`, `_hd`, `_zone_dirs`, `_events`, `_run_json5`, `FLAT_TO_ZONES`, `_flat_to_zones` | `harness`, `backlog`, `state`, `archive`, `events.jsonl`, `run.json5`, `facts`, `knowledge`, `team.json5` |
| 115 | `st`: `.swarm/harness/state.py` | `_hd(root)/state.py` | `harness` → `motor/harness` |
| 194 | `all_items`: `.swarm/<zona>` | `_zone_dirs(root)[zona]` (rótulo inalterado) | `backlog`, `state`, `archive` |
| 243 | `events`: `.swarm/events.jsonl` | `_events(root)` | `events.jsonl` → `trabalho/eventos.jsonl` |
| 336 (+380-383) | — | `make_target` marca a raiz da skill antiga | — |
| 343-344 | `.swarm/events.jsonl` (modo árvore) | `_events(dest)` | `events.jsonl` |
| 353 (+401-404) | — | `clone` propaga a marca | — |
| 839 (+891) | clone `b` do board plano no layout antigo | `_flat_to_zones(b)`: `state`→`trabalho/estado`, `facts`→`projeto/fatos`, `knowledge`→`projeto/conhecimento`, `team.json5`→`projeto/time.json5` | `state`, `facts`, `knowledge`, `team.json5` |
| 1280 | `events0`: `.swarm/events.jsonl` (antes do apply) | `_events(root)` (antigo nesse momento) | `events.jsonl` |
| 1283 (+1336) | — | depois do `upgrade --apply` a raiz sai da marca | — |
| 1323 | `.swarm/run.json5` | `_run_json5(root)` | `run.json5` → `projeto/execucao.json5` |
| 1329 | `.swarm/events.jsonl` depois do apply | `EVENTS` | `events.jsonl` |

Linhas trocadas: 8 removidas / 61 acrescentadas.

## Testes afetados (falhas na entrega: 37 FAIL + 2 ERROR = 39)

| Teste | Classe | Evidência |
|---|---|---|
| 33 testes de TestCA01..CA06 (fresh/empty_base) | CAMINHO | fixture `make_target(SKILL, "base-vazia")` → can't open `base-vazia/.swarm/harness/state.py` (l.115) — CONFIRMADO |
| TestCA04.test_ca04_controle_board_plano_segue_como_hoje | CAMINHO (fixture grava estado no layout antigo) | l.847: o motor sob teste diz `estado ausente (<P>/.swarm/trabalho/estado)` / `board ausente: <P>/.swarm/trabalho/estado/board.json5` em todos os 20 passos; o board plano da fixture está em `.swarm/state/` — CONFIRMADO (causa); a suficiência do `_flat_to_zones` é SUSPEITA até rodar |
| TestCA07.test_ca07_controle_validate_strict_e_reaplicar_nao_muda | CAMINHO | can't open `ca07-atualizado/.swarm/harness/state.py` — CONFIRMADO |
| TestCA07.test_ca07_story_passa_a_TODO; test_ca07_controle_feature_sprint_epico_seguem_ACTIVE | CAMINHO | `item ... sem arquivo na árvore` (all_items em `.swarm/<zona>` depois do apply) — CONFIRMADO |
| TestCA07.test_ca07_controle_events_jsonl_intacto | CAMINHO | FileNotFound `ca07-atualizado/.swarm/events.jsonl` (l.1329) — CONFIRMADO |
| TestCA07.test_ca07_versao_e_uma_entrada_nova_no_catalogo | CAMINHO | FileNotFound `ca07-atualizado/.swarm/run.json5` (l.1323) — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (101 → 101 `assert`); nenhum `def` removido ou renomeado; nenhum skip novo.
- No board plano, o motor 0.15.0 continua rodando na fixture original (layout antigo) e a comparação segue exigindo o
  MESMO RC e a MESMA saída normalizada nos 20 passos, e nenhuma citação de "árvore".
- A conferência "o board plano não pode estar em modo árvore" da fixture 0.15.0 (l.758) fica no caminho antigo: é a
  saída da fixture antiga.
