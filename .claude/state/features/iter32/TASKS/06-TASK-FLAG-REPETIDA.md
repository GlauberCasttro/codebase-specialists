# 06-TASK-FLAG-REPETIDA — Flag repetida com valores diferentes é recusada

id: 06-TASK-FLAG-REPETIDA
feature: iter32
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-08, CA-10
depends: 05-TASK-CAIXA-DO-CAMINHO (mesmo arquivo, guard.py: em série)
status: DONE
gate: PASS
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
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclo 2 opus, instância nova.
- **Onde:** cópia do G2, `local/work/iter32-g2/codebase-specialists`, sobre a task 05.
- **Arquivos:**
  - `scripts/harness/engine/guard.py`: `repeated_flag_problem` recusa a mesma flag (nomes en e pt) com valores diferentes, antes de qualquer `_opt`; tabelas fechadas `LIST_FLAGS`, `BOOL_FLAGS`, `BOOL_ONLY_IN` e `KNOWN_FLAGS`; `_is_flag` segue a regra do argparse; `--` antes do subcomando é ignorado; `_argv_do_motor` faz o guard julgar também a linha que o motor lê depois de `hcore.rewrite_pt_flags`.
  - `scripts/harness/tests/test_iter32_flag.py` (novo, 15 testes; `TestTabelaIgualAosParsers` prende as tabelas aos parsers reais).
- **CA-08 e CA-10:** TestCalibracao + TestCA08 + TestCA09 + TestCA10 → RC 0, 300 testes em `python3` e em `/usr/bin/python3` (tech-lead).
- **Régua (tech-lead, versão final):** harness 832 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons (base 803 + 14 da 05 + 15).
- **Escopo por snapshot:** só os 2 arquivos; privacidade 0; nenhum `def` removido.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclo 1 CHANGES_REQUESTED (`--` antes do subcomando; texto livre `--algo=` lido como flag), ciclo 2 APPROVED. Pareceres em `REVIEWS/06-TASK-FLAG-REPETIDA.attempt-{1,2}.md`.
- **Exceção aceita pelo tech-lead:** o mesmo valor repetido é recusado quando o descarte da flag pt pelo motor muda o que ele executa (caso de ato do humano).
- **Ressalva (MENOR):** flag nova sem entrada na tabela faz o teste falhar com diff truncado, sem dizer qual tabela atualizar.
- **Pré-existente (decisão do founder):** id posicional confundido com o valor de uma flag (`entregar --risk T-1 T-2`).
- **Para a 07 (docs):** flag de valor único repetida com valores diferentes é recusada, também com `--` antes do subcomando; flag de lista repetida e mesmo valor seguem como antes; quem criar flag no parser atualiza as tabelas do `guard.py`.
- **Ciclo 3 (2026-12-29, executor novo em opus):** as quatro tabelas do `guard.py` passaram de string com `.split()` para tuplas, um nome por string, porque o oráculo antigo iter27 (`TestCA05`) reprova string de código que cite flag em inglês. Conteúdo idêntico, conferido pelo tech-lead por script; `test_iter32_flag.py` acompanhou. iter27 84 PASS e CA-08 PASS nos 2 Pythons; harness 938 PASS na versão unida. O revisor do ciclo 5 da 03 também conferiu o conteúdo idêntico das tabelas.
