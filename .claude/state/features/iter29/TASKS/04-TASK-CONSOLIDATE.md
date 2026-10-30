# 04-TASK-CONSOLIDATE — cs-mem consolidate e backfill leem o log e as tasks da árvore

id: 04-TASK-CONSOLIDATE
feature: iter29
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-05
depends: 03-TASK-LICOES (mesmo arquivo `scripts/memory/mem.py`: serializar)
status: PENDENTE
gate: PENDENTE

## Goal
No modo árvore, `backfill_episodes` e `consolidate` leem os eventos de `hcore.state_paths(root)["events"]` e as tasks
de `hcore.load_board(root)["tasks"]`; no board plano, os mesmos caminhos de hoje. NÃO mudar o algoritmo de promoção
(Jaccard, `PROMOTE_MIN_TASKS`), NÃO mudar `knowledge.jsonl`, NÃO tocar o motor da árvore.

## Contexto
CA-05. Âncoras: `scripts/memory/mem.py:181-182` (`mem_paths` board/events, F6), `:667-675` (`backfill_episodes`),
`:678-692` (`consolidate`); `scripts/harness/engine/hcore.py:145-151` (`tree_paths`) e `:168-170` (`state_paths`);
`scripts/harness/engine/tree.py:945` (o `start` cria `task` + `deleg` M2 — a task fechada da árvore está em
`load_board()["tasks"]`); hipótese da E2 a provar: os campos que `lessons_from_task` lê são os mesmos nos dois modos.

## Subtasks
1. Rodar TestCA05 do oráculo congelado contra a cópia e ver os D falharem (RED).
2. Caminhos do board e dos eventos pelo modo do alvo (árvore × plano) nos 2 leitores; tasks pela projeção da árvore.
3. Teste do produto `scripts/memory/tests/test_iter29_consolidate.py` (árvore com task rejeitada e fechada; plano igual).
4. Oráculo TestCA05 e as suítes memory/harness nos 2 Pythons (GREEN).

## Invariants
- Board plano com o mesmo resultado de hoje; nenhum `def` removido; leitura estrita da 03 preservada.

## Scope IN / OUT
IN: consolidate/backfill no modo árvore. OUT: B-80 (consolidar antes de arquivar), sessão, textos.

## Arquivos permitidos
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter29_consolidate.py`

## AC
- TestCA05 do oráculo passa nos 2 Pythons; TestCA03/04 seguem verdes.

## DoD
- Régua seletiva verde; diff só nos Arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../../local/work/iter29/codebase-specialists python3 -m unittest test_iter29.TestCA05 test_iter29.TestCA03
```

## Handoff
