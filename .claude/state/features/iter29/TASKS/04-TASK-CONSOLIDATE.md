# 04-TASK-CONSOLIDATE — cs-mem consolidate e backfill leem o log e as tasks da árvore

id: 04-TASK-CONSOLIDATE
feature: iter29
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-05
depends: 03-TASK-LICOES (mesmo arquivo `scripts/memory/mem.py`: serializar)
status: DONE
gate: PASS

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
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-31, na cópia `local/work/iter29/`, em
  paralelo com o ciclo 2 da 05 (arquivos disjuntos), depois da 03 (mesmo `mem.py`).
- Arquivos (snapshot conferido: só os permitidos; produto vivo intacto): `scripts/memory/mem.py` (`import hcore`;
  `_episode_view` — espelho do `engine._episode_view`, tolerante a op malformada, para evitar import circular;
  `_board_tasks` — árvore pela `hcore.load_board`, plano pelo `_read_json` de hoje; `backfill_episodes` lê
  `hcore.state_paths(root)["events"]` e converte o evento cru antes do `record_episode`; `consolidate` usa
  `_board_tasks`), `scripts/memory/tests/test_iter29_consolidate.py` (novo, 7).
- Resultado por CA: CA-05 PASS (TestCA05 5/5) e TestCA03/04 seguem verdes, nos 2 Pythons. RED observado: os 2 D do CA-05
  ("0 not greater than 0", "0 not greater than or equal to 1").
- Régua (tech-lead, `local/tech-lead/iter29/regua-0405/`, cópia 02+03+04+05c2): harness 524 OK (16 skip) e memory 73 OK
  nos 2 Pythons; oráculo iter29 56/62 (restam só CA-08/09, das tasks 06/07); D-35: 15 oráculos antigos IGUAIS ao HEAD.
  Privacidade 0; nenhum `def` removido.
- Revisor: Claude Code `general-purpose` · sonnet, instância isolada → APPROVED, sem findings: board plano com os caminhos
  de hoje (RNF-02); o backfill de evento cru no plano é correção do bug PRÉ-EXISTENTE (sem `episodes.jsonl` reconstruía
  0), não regressão; `record_episode` idempotente por seq; `_episode_view` fiel campo a campo ao do motor; campos da task
  M2 lidos com `.get`. Snapshot pós-revisor: nada escrito.
- Observações (sem severidade): `_board_tasks` engole `StateError` na árvore (projeção corrompida = "sem tasks", sem
  aviso — o goal pede tolerância); `_episode_view` duplicado precisa acompanhar o do `engine.py`.
