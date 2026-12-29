# 06-TASK-FLAG-REPETIDA — Flag repetida com valores diferentes é recusada

id: 06-TASK-FLAG-REPETIDA
feature: iter32
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-08, CA-10
depends: 05-TASK-CAIXA-DO-CAMINHO (mesmo arquivo, guard.py: em série)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Antes de julgar uma chamada ao harness, o guard recusa (não analisável, com motivo) a mesma flag repetida com valores
diferentes, contando os nomes en e pt como a mesma flag (`--tarefa X --task Y`, `--task X --task=Y`). Mesmo valor
repetido segue como hoje. NÃO mudar o parser dos comandos do harness; NÃO mudar o veredito de chamada sem repetição.

## Contexto
CA-08, CA-10. Âncoras: `scripts/harness/engine/guard.py:333` (`_opt` devolve a 1ª ocorrência), `:347` e `:390`
(id da tarefa por `_opt(rest, "--task")`); o argparse fica com a última. E2: F9. Nome canônico: `nomes.argv_en`
(`guard.py:368`).

## Subtasks
1. Rodar TestCA08 e TestCA10 do oráculo na cópia e ver os D falharem (RED).
2. Detectar flag repetida com valor diferente no argv canônico e recusar antes de qualquer `_opt`.
3. Escrever `test_iter32_flag.py` (por ator, en/pt, `=` colado) e rodar oráculo + suíte `harness` nos 2 Pythons.

## Invariants
- Chamada sem repetição e repetição com o mesmo valor mantêm o veredito do HEAD. Nenhum `def` existente some.

## Scope IN / OUT
IN: flag repetida nas chamadas ao harness pelo guard. OUT: bashscan (G1), caixa (task 05), parser dos comandos.

## Arquivos permitidos
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter32_flag.py`

## AC
- TestCA08 e TestCA10 verdes nos 2 Pythons; suíte `harness` verde.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists && (cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter32.TestCA08 test_iter32.TestCA10) && (cd scripts/harness/tests && python3 -m unittest test_iter32_flag)
```

## Handoff
