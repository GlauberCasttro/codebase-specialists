# 04-TASK-GUARD-VALIDATE-RESTORE — Faixa da fábrica no pre-agent e restore --staged no pre-bash

id: 04-TASK-GUARD-VALIDATE-RESTORE
feature: iter34
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-02, CA-06
depends: 01-TASK-ORACULO (o oráculo congelado vem antes da correção)
status: DONE
gate: PASS

## Goal
pre-agent libera o despacho de baseline/exame do validate por uma faixa da fábrica com registro no ledger; `git restore --staged`
(sem `--worktree`) vira efeito de índice. NÃO afrouxar o despacho de agente do time nem o git do subagente.

## Contexto
CA-02, CA-06; F3, F7 (`guard.py:470–503`, `bashscan.py:30,34,567–576`).

## Subtasks
1. Rodar `TestCA02` `TestCA06` e ver vermelho.
2. Faixa do validate (identificada pelo estado do init, não por texto livre) + ledger.
3. `restore` com `--staged` e sem `--worktree`/`-W` ⇒ efeito de índice.

## Invariants
- Selftest G6 segue verde (sondas negativas).

## Scope IN / OUT
IN: guard.py, bashscan.py, teste. OUT: attest.py.

## Arquivos permitidos
- `scripts/harness/engine/guard.py`
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter34_guard.py`

## AC
- `TestCA02`, `TestCA06` verdes; suíte `harness` verde.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34.TestCA02 test_iter34.TestCA06 && cd -
```

## Handoff
- Executor sonnet, 2 ciclos (custo registrado): `bashscan.py` — `_restore_so_indice` em LISTA BRANCA (--staged/-S +
  --source=/-s REV, --, -p, -q, pathspecs; o resto é "tree"); `guard.py` — `_faixa_validate` (general-purpose +
  `validate.2|3 <agente>` + current_stage validate em projeto/execucao.json5) exige model, agente no elenco e ledger
  gravado (fail-closed); `tests/test_iter34_guard.py`.
- Revisão isolada (opus): ciclo 1 CHANGES_REQUESTED (BLOQUEANTE: `restore --staged --wor` reescrevia a árvore — provado
  em git real; MENORES: faixa sem model, ledger ignorado); ciclo 2 APPROVED — sondas --wor/--work/--worktree=/-SW/-WS
  barradas; `-S -s HEAD -W f` barrado; pre-bash nega escrita em execucao.json5 (4 formas). MENORES aceitos: `-S -s R`
  e `-S -` liberados mas falham no git sem tocar a árvore.
- Evidência: TestCA02 e TestCA06 PASS nos 2 Pythons; suíte harness 752 OK (skipped=16) nos 2 Pythons (executor, após a
  correção).
