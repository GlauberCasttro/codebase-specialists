# 02-TASK-GIT-CONFIG — Uma lista de chaves perigosas por todas as portas de config do git

id: 02-TASK-GIT-CONFIG
feature: iter30
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-01, CA-02, CA-03, CA-04, CA-05
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: IN_PROGRESS
gate: PENDENTE
complexidade: normal

## Goal
O guard passa a recusar, para qualquer ator, chave perigosa de config (`core.hooksPath`, `remote.*.url`,
`remote.*.pushurl`, sem caixa) que chegue por `git -c`, `git --config-env` (as 2 formas) ou `GIT_CONFIG_COUNT/KEY_n`
(prefixo `VAR=`, wrapper `env`, `export` em segmento anterior do mesmo comando), e a recusar sempre
`GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` e `GIT_CONFIG` num comando git. Uma lista única de
chaves no código, consultada pelas 4 portas. NÃO afrouxar nenhuma recusa existente, NÃO mexer na regra do subagente
(`git_effect`), NÃO tratar chaves que executam comando (`core.fsmonitor`, `core.pager`… — B-97, fora), NÃO ler
arquivo de config nem abrir subprocess no guard (RNF-03), NÃO mexer em `hcore.py` (é do G2).

## Contexto
CA-01..CA-05. Âncoras da E2: `scripts/harness/engine/bashscan.py:287-293` (ambiente descartado, F1), `:359-362`
(`--config-env` em 2 tokens vira subcomando, F2), `:367-369` × `:537` (duas listas divergentes, F3), `:104` (só
`cwd` atravessa segmentos, F4), `scripts/harness/engine/guard.py:396-401` (`git_problem` é a regra de qualquer ator,
F5). Controles que não podem mudar: `scripts/harness/tests/test_iter24_guard.py:151-158` e o oráculo da iter24
(`GIT_MAIN`/`GIT_SUB`).

## Subtasks
1. Rodar TestCA01..TestCA05 do oráculo congelado e ver os D falharem (RED).
2. Lista única de chaves perigosas em `bashscan.py`; `--config-env` nas 2 formas no laço das opções globais; usar a
   lista em `-c`, `--config-env` e `git config`.
3. Guardar as atribuições `GIT_CONFIG_*` do segmento (prefixo, `env`) e as exportadas antes no mesmo comando, e
   levá-las ao veredito do git (em `git_problem` ou junto do `s.git`, sem mudar o veredito dos casos existentes).
4. Testes do produto em `test_iter30_git.py`; oráculo, `test_iter24_guard.py` e suítes do harness nos 2 Pythons
   (GREEN).

## Invariants
- Fail-closed: o que não é analisável segue recusado; nenhuma recusa existente vira permissão.
- Nenhum `def` existente some; `git_problem` segue chamável com a assinatura de hoje pelos chamadores existentes.

## Scope IN / OUT
IN: a análise de config do git no `bashscan` e o ponto em que o `guard` a consulta. OUT: symlink (G2), versão e
docs (G3), chaves que executam comando (B-97), harness deste projeto.

## Arquivos permitidos
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter30_git.py`

## AC
- TestCA01..TestCA05 do oráculo passam nos 2 Pythons; `test_iter24_guard.py` e o oráculo iter24 seguem verdes.

## DoD
- Régua da task verde (e2e-loop seletivo); diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter30/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter30.TestCA01 test_iter30.TestCA02 test_iter30.TestCA03 test_iter30.TestCA04 test_iter30.TestCA05
```

## Handoff
