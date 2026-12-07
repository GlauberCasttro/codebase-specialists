# PORQUÊ — mudança oficial 03 do oráculo iter29: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

O alvo .NET 0.16.0 (`base-0160`) é a ENTRADA do upgrade e continua no layout antigo; o oráculo marca, por raiz, o
layout antigo (`_OLD_ROOTS`: raiz da skill antiga e clones dela) e tira a marca depois do `upgrade --apply`. O board
plano daqui vem da fixture de harness da skill SOB TESTE (já nas zonas).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 61 (+62-98) | — | `HD`, `OLD_HD`, `ZONE_DIRS`/`OLD_ZONE_DIRS`, `EVENTS`/`OLD_EVENTS`, `MEMORIA`, `SESSAO`, `_OLD_ROOTS`, `_hd`, `_zone_dirs`, `_events`, `_run_json5`, `_state_memory`, `_sessoes` | `harness`, `backlog`, `state`, `archive`, `events.jsonl`, `memory`, `state/memory`, `session`, `state/sessoes`, `run.json5` |
| 181 | `tool`: `.swarm/harness/<name>.py` | `_hd(root)/<name>.py` | `harness` → `motor/harness` |
| 300 (+338-341) | — | `clone` propaga a marca | — |
| 448 (+490-493) | — | `make_target` marca a raiz da skill antiga | — |
| 455-456 | `.swarm/events.jsonl` (modo árvore) | `_events(dest)` | `events.jsonl` → `trabalho/eventos.jsonl` |
| 536 | `set_old_runners`: `.swarm/harness/config.json5` | `_hd(root)/config.json5` | `harness` |
| 558 | `dor`: `.swarm/events.jsonl` | `_events(root)` | `events.jsonl` |
| 604 | board plano (fixture da skill sob teste) "não pode estar em modo árvore": `.swarm/events.jsonl` ausente | `EVENTS` ausente (trava invertida para o log da árvore nas zonas) | `events.jsonl` |
| 651 | `flat_story`: `.swarm/state/events.jsonl` | `.swarm/trabalho/estado/events.jsonl` | `state` → `trabalho/estado` (prefixo) |
| 673 | `stamps`: `.swarm/state/sessoes/*.json*` | `_sessoes(root)` | `state/sessoes` → `trabalho/sessao` |
| 761, 1154 | `.swarm/memory/episodes.jsonl` | `.swarm/trabalho/memoria/episodes.jsonl` | `memory` → `trabalho/memoria` |
| 891-892 | árvore: NÃO grava `.swarm/session/resume.json5` | NÃO grava `.swarm/trabalho/sessao/resume.json5` (mesma força, caminho novo) | `session` → `trabalho/sessao` |
| 923 | board plano: grava `.swarm/session/resume.json5` | grava `.swarm/trabalho/sessao/resume.json5` | `session` |
| 932 | `lessons_file`: `.swarm/state/memory/agents/<ag>.json5` | `_state_memory(root)/agents/<ag>.json5` | `state/memory` → `trabalho/memoria` |
| 1040 | `promotions_file`: `.swarm/state/memory/promotions.json5` | `_state_memory(root)/promotions.json5` | `state/memory` |
| 1164 | `.swarm/events.jsonl` | `EVENTS` | `events.jsonl` |
| 1166-1167 | árvore: NÃO existe `.swarm/state/board.json5` nem `.swarm/state/events.jsonl` | NÃO existe `.swarm/trabalho/estado/board.json5` nem `…/events.jsonl` | `state` (prefixo) |
| 1172 | `.swarm/events.jsonl` (log vazio) | `EVENTS` | `events.jsonl` |
| 1543-1546 | `events0`, `config0` (`.swarm/harness/config.json5`) antes do apply; (+ a raiz sai da marca) | `_events(root)`, `_hd(root)/config.json5` (antigos nesse momento) | `events.jsonl`, `harness` |
| 1561 | `ca09_work`: `.swarm/harness/config.json5` | `_hd(root)/config.json5` | `harness` |
| 1593 | `.swarm/run.json5` | `_run_json5(root)` | `run.json5` → `projeto/execucao.json5` |
| 1627 | `.swarm/events.jsonl` depois do apply | `EVENTS` | `events.jsonl` |

Linhas trocadas: 25 removidas / 71 acrescentadas.

## Testes afetados (falhas na entrega: 46 FAIL + 7 ERROR = 53)

| Teste | Classe | Evidência |
|---|---|---|
| 45 testes (fresh_python/base-python) de TestCA01..CA08 | CAMINHO | can't open `base-python/.swarm/harness/state.py` (l.181) — CONFIRMADO |
| TestCA06 board plano (3: plano, plano-ok, plano-fix) | CAMINHO | FileNotFound `t-ca06-plano*/.swarm/state/events.jsonl` (l.651) — CONFIRMADO |
| TestCA02.test_ca02_controle_board_plano_checkpoint_grava_resume | TRAVA | l.924: exige `resume.json5` em `.swarm/session/` — invertido para `.swarm/trabalho/sessao/` — CONFIRMADO |
| TestCA09.test_ca09_id_pontilhado_net_sem_mudar_o_config; test_ca09_sessao_da_arvore_no_alvo_atualizado | CAMINHO | FileNotFound `t-ca09-*/.swarm/harness/config.json5` (l.1561) — CONFIRMADO |
| TestCA09.test_ca09_controle_events_e_licoes_intactos | CAMINHO | FileNotFound `ca09-atualizado/.swarm/events.jsonl` (l.1627) — CONFIRMADO |
| TestCA09.test_ca09_versao_e_uma_entrada_nova_no_catalogo | CAMINHO | FileNotFound `ca09-atualizado/.swarm/run.json5` (l.1593) — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (134 → 134 `assert`); nenhum `def` removido ou renomeado; nenhum skip novo.
- As três travas negativas (árvore não grava `resume.json5`; árvore sem `board.json5`/`events.jsonl` do board plano;
  board plano sem o log da árvore) seguem negativas, agora no caminho que o mapa dá.
- O alvo 0.16.0 segue construído e medido no layout antigo (o controle "0.16.0 não roda dotnet" mede o motor antigo).
- `.engine/` (autonomy.json) e os caminhos da SKILL (`scripts/...`) não mudam.
