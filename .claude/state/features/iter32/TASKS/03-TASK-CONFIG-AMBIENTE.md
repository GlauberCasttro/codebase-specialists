# 03-TASK-CONFIG-AMBIENTE — Config do git e variáveis de ambiente que mudam ou executam o git

id: 03-TASK-CONFIG-AMBIENTE
feature: iter32
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-04, CA-05, CA-06, CA-10
depends: 02-TASK-ENV-WRAPPER-LINK (mesmo arquivo, bashscan.py: em série)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
`git config --rename-section`/`--edit`/`edit` vira ato humano para o principal; `_env_problem` passa a recusar as 14
variáveis do CA-05 (prefixo, `env`, `export`) antes do git; a lista única ganha as 8 chaves do CA-06 por todas as
portas; `--config-env` separa no ÚLTIMO `=`; `--exec-path=` recusado. NÃO mexer em `env`/wrapper/`link` (task 02)
além do necessário para ler o ambiente; NÃO mudar a lista existente (só acrescentar).

## Contexto
CA-04, CA-05, CA-06, CA-10. Âncoras: `scripts/harness/engine/bashscan.py:822` e `:995` (`config` edit/rename),
`:1015`/`:1021` (`_env_problem` só `GIT_CONFIG_*`), `:966`/`:980` (lista única), `:687` (`--config-env`). E2: F4,
F5, F6, F7.

## Subtasks
1. Rodar TestCA04..06 e TestCA10 do oráculo na cópia e ver os D falharem (RED).
2. Acrescentar as variáveis, as chaves, o separador no último `=`, o `--exec-path` e o ato humano do `config`.
3. Escrever `test_iter32_config.py` (por ator, com git real numa sandbox para o efeito) e rodar oráculo + suíte
   `harness` + oráculos iter30/iter31 nos 2 Pythons.

## Invariants
- `GIT_AUTHOR_NAME=…`, `git -c user.name=…`, `git config user.name …` mantêm o veredito do HEAD (CA-10).
- Oráculos iter30 e iter31 seguem verdes. Nenhum `def` existente some.

## Scope IN / OUT
IN: portas de config e ambiente do git no `bashscan.py`. OUT: caixa de caminho, flag repetida, variável no caminho.

## Arquivos permitidos
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter32_config.py`

## AC
- TestCA04, TestCA05, TestCA06 e TestCA10 verdes nos 2 Pythons; suíte `harness` e oráculos iter30/iter31 verdes.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists && (cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter32.TestCA04 test_iter32.TestCA05 test_iter32.TestCA06 test_iter32.TestCA10) && (cd scripts/harness/tests && python3 -m unittest test_iter32_config test_iter30_git)
```

## Handoff
