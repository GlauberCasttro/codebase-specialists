# 03-TASK-CONFIG-AMBIENTE — Config do git e variáveis de ambiente que mudam ou executam o git

id: 03-TASK-CONFIG-AMBIENTE
feature: iter32
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-04, CA-05, CA-06, CA-10
depends: 02-TASK-ENV-WRAPPER-LINK (mesmo arquivo, bashscan.py: em série)
status: DONE
gate: PASS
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
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclos 2 a 6 opus, instâncias novas. Os ciclos 4, 5 e 6 passaram do teto de 3, cada um com autorização do founder em 2026-12-29.
- **Onde:** `local/work/iter32/codebase-specialists`, versão unida das tasks 02 a 07.
- **Arquivos:**
  - `scripts/harness/engine/bashscan.py`: variáveis de ambiente do git (`ENV_GIT_RUN`, `_env_grava`, `_env_persiste`), opções globais (`_git_sub`), `git config` por zona e chave (`_config_*`, `DANGER_KEY_RE`); continuação de linha juntada como o shell faz (`_junta_linhas`); aspa de comentário inerte (`_comentarios_inertes`, B-138); script com trecho incerto analisado em duas leituras (`_leituras_do_script`): o ato visto em qualquer uma recusa.
  - `scripts/harness/engine/guard.py`: `decide_bash` julga o ato humano do `cs-autonomo` no texto cru e no texto com as linhas juntas (decisão do founder, 2026-12-29).
  - `scripts/harness/tests/test_iter32_config.py` (novo, 60 testes).
- **CA-04, CA-05, CA-06, CA-10:** oráculo iter32 inteiro, 589 testes, RC 0 em `python3` e em `/usr/bin/python3`; iter30 35, iter31 82 e iter34 23 verdes (tech-lead).
- **Régua (tech-lead, versão final):** harness 938 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons.
- **Medição da E2:** 50 das 57 formas passavam no HEAD; 0 passam na cópia, nos 2 atores.
- **Escopo por snapshot:** só os arquivos acima; privacidade 0; nenhum `def` do HEAD removido.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclos 1 a 5 CHANGES_REQUESTED (no 3, um de dois revisores aprovou), ciclo 6 APPROVED. Pareceres em `REVIEWS/03-TASK-CONFIG-AMBIENTE.attempt-{1..6}.md`.
- **Ressalvas (MENOR), para o aceite do founder:** continuação de linha depois de `$'..'`, `IFS=$'\n'` ou `m["x"]=1` é recusada, e passava no HEAD; no comando direto, comentário com apóstrofo dentro de `( )` ou de array também. A mensagem ensina a saída nos dois casos. Texto patológico de 1 MB passa do timeout do hook. Falta um teste para a dúvida que recusa na última leitura.
- **B-138:** fechado aqui, no comando direto e em script.
- **Fora do alcance (B-142):** portas do git medidas e não cobertas, todas já no HEAD.
