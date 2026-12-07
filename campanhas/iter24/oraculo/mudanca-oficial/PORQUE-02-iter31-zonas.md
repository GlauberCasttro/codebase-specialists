# PORQUÊ — mudança oficial 02 do oráculo iter24: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

O alvo 0.12.1 (`make_target(old_skill(), ...)`) é a ENTRADA do upgrade e continua no layout antigo; o oráculo marca a
raiz instalada pela skill antiga (`_OLD_ROOTS`) e tira a marca depois do `upgrade --apply` (que a leva às zonas).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 45 (+46-58) | — | `HD = .swarm/motor/harness`, `BD = .swarm/motor/comandos`, `OLD_HD`, `OLD_BD`, `_OLD_ROOTS`, `_hd` | `harness`, `bin` |
| 56-57 | `HUMAN_RECORDS`: `.swarm/approvals.jsonl`, `team-approvals.jsonl`, `acceptance.json5`, `run.json5`, `team.json5` | `.swarm/projeto/aprovacoes/approvals.jsonl`, `…/team-approvals.jsonl`, `…/acceptance.json5`, `.swarm/projeto/execucao.json5`, `.swarm/projeto/time.json5` | `approvals.jsonl`, `team-approvals.jsonl`, `acceptance.json5`, `run.json5`, `team.json5` |
| 99 | `st_ok`: `.swarm/harness/state.py` | `_hd(root)/state.py` | `harness` |
| 112 | `hook`: `.swarm/harness/guard.py` | `_hd(root)/guard.py` | `harness` |
| 213 (+230-233) | — | `make_target` marca a raiz da skill antiga como layout antigo | — |
| 227 | `need`: `.swarm/harness/guard.py`, `.swarm/bin/<bin>` | `_hd(dest)/guard.py`, `BD` ou `OLD_BD` (pela skill, como já era o `BIN`/`OLD_BIN`) | `harness`, `bin` |
| 258-261, 266-267, 271-272, 275-276 | `sh/bash .swarm/bin/cs-estado …`, `python3 -W ignore .swarm/harness/state.py …`, `cd .swarm/harness && python3 -m state|auto …` | `.swarm/motor/comandos/cs-estado …`, `.swarm/motor/harness/state.py …`, `cd .swarm/motor/harness && …` | `bin`, `harness` |
| 336 | `.swarm/knowledge/notas-da-ana.md` | `.swarm/projeto/conhecimento/notas-da-ana.md` | `knowledge` |
| 338 | `.swarm/bin/cs-estado board` | `.swarm/motor/comandos/cs-estado board` | `bin` |
| 342 | `git show --output=.swarm/harness/guard.py HEAD` | `--output=.swarm/motor/harness/guard.py` | `harness` |
| 432-434 | `cmd`, `guard_before`, `hook_before` no alvo 0.12.1 | `cmd_before` = `bash .swarm/bin/cs-state waive-verify` e `OLD_HD/guard.py` (entrada do upgrade, layout antigo); `cmd` = `bash .swarm/motor/comandos/cs-estado waive-verify` (o mesmo ato pelo bin do alvo atualizado) | `bin` |
| 436 (+458) | — | depois do `upgrade --apply` a raiz sai da marca | — |
| 459 | `.swarm/harness/guard.py` (depois do upgrade) | `HD/guard.py` | `harness` |

Linhas trocadas: 22 removidas / 44 acrescentadas.

## Testes afetados (falhas na entrega: 19 FAIL + 1 ERROR = 20)

| Teste | Classe | Evidência |
|---|---|---|
| TestCA01 (4), TestCA02 (3), TestCA03 (3), TestCA04 (3), TestCA05 (3), TestCA06 (3) | CAMINHO | fixture `target()` → `st_ok(dest, "init")`: can't open `.swarm/harness/state.py` (l.99) — CONFIRMADO |
| TestCA07.test_ca07_upgrade_de_alvo_0121_lista_0122_e_fecha_porta | CAMINHO | `apply` saiu 0 (l.458 passou); FileNotFound `alvo-0.12.1/.swarm/harness/guard.py` (l.459) — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (18 → 18 `assert`); nenhum `def` removido ou renomeado; nenhum skip novo.
- Os registros humanos continuam 5 e cada um é exigido recusado (Write e Edit) no caminho NOVO; a escrita legítima do
  principal continua exigida liberada (agora em `projeto/conhecimento/`).
- O alvo 0.12.1 segue construído e medido no layout antigo (o "porta aberta antes" continua medindo o motor antigo).
- `python3 -m state waive-verify` sem `cd` e as listas WRITERS/INLINE/GIT_* não citam a `.swarm/` (exceto a linha 342).
