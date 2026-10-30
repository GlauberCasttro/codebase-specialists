# 02-TASK-SESSAO — Save da árvore guarda did/next/blocked/decision; commit e checkpoint na árvore

id: 02-TASK-SESSAO
feature: iter29
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-01, CA-02
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE

## Goal
No modo árvore, `cs-session save` passa os 4 campos ao carimbo (fora dos 8 blocos), grava o episódio "sessão salva",
faz o `--commit` só do carimbo novo; `load`/`load --brief` mostram os campos antes dos blocos; o checkpoint do M5 na
árvore grava o carimbo da árvore. NÃO mudar os 8 blocos, o `check_blocks`, o `save --check`, o board plano nem o
`resume.json5`; NÃO criar bloco novo.

## Contexto
CA-01, CA-02. Âncoras: `scripts/harness/engine/session.py:585-589` (desvio sem argumentos, F1), `:454-472`
(`tree_save`), `:536-553` (`tree_load`), `:132-135` (regra de 1 linha), `:149-165` (episódio e commit do board plano);
`scripts/harness/engine/autonomy.py:285-289` (checkpoint, F2); restrição F3 (`session.py:483-499`).

## Subtasks
1. Rodar TestCA01/TestCA02 do oráculo congelado contra a cópia e ver os D falharem (RED).
2. `tree_save` recebe did/next/blocked/decision/commit/auto (mesma validação de 1 linha), grava os campos no registro e
   o episódio; `tree_load` mostra os campos antes dos blocos; carimbo antigo sem campos segue lido.
3. `autonomy.checkpoint` no modo árvore chama o save da árvore; teste do produto `test_iter29_sessao.py`.
4. Oráculo TestCA01/02 e as suítes harness/memory nos 2 Pythons (GREEN).

## Invariants
- Save sem argumentos e board plano byte a byte com o comportamento de hoje.
- Nenhum `def` removido; nenhum oráculo antigo muda.

## Scope IN / OUT
IN: save/load/checkpoint da árvore e o teste deles. OUT: textos e docs (06), memória (03/04), versão (07).

## Arquivos permitidos
- `scripts/harness/engine/session.py`
- `scripts/harness/engine/autonomy.py`
- `scripts/harness/tests/test_iter29_sessao.py`

## AC
- TestCA01 e TestCA02 do oráculo passam nos 2 Pythons; controles R seguem verdes; nenhum teste existente enfraquecido.

## DoD
- Régua seletiva verde (`/e2e-loop`); diff só nos Arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../../local/work/iter29/codebase-specialists python3 -m unittest test_iter29.TestCA01 test_iter29.TestCA02
```

## Handoff
