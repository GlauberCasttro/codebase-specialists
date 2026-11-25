# iter30 — Guard sem porta lateral de config do git e sem falso "fora do projeto" sob symlink

FEATURE-ID: iter30
Nome: Guard sem porta lateral de config do git e sem falso "fora do projeto" sob symlink (B-54 + B-53)

## História
Como founder que instala o harness num alvo, quero que o guard recuse toda forma de desligar os hooks do git ou
reapontar o remoto por config de ambiente e que aceite a escrita legítima num projeto sob caminho com symlink, para
que o guard seja confiável nos dois sentidos — sem porta lateral de segurança e sem travar o trabalho em /tmp e /var.

## Problema / Contexto
Medido na E2 (sonda contra o guard real; efeito provado no git 2.54 com um `pre-commit` que sai 1):

- **B-54 — 9 de 15 comandos passam para o agente principal e não deviam.** `git --config-env=core.hooksPath=X`,
  `GIT_CONFIG_COUNT/KEY_n/VALUE_n` (inline, `env`, `export … &&`), `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_GLOBAL`,
  `GIT_CONFIG_SYSTEM`, `--config-env=remote.origin.url` e `git -c remote.origin.url`. As 4 primeiras portas desligam o
  hook de verdade. Mecanismos: atribuições de ambiente descartadas sem olhar o nome
  (`scripts/harness/engine/bashscan.py:287-293`, F1); `--config-env` em 2 tokens vira o subcomando
  (`bashscan.py:359-362`, F2); a checagem de `-c` só conhece `core.hooksPath` (`bashscan.py:367-369`) enquanto o
  `git config` conhece também `remote.*.url|pushurl` (`bashscan.py:537`) — duas listas divergentes (F3); `export` em
  segmento anterior não é lembrado (`bashscan.py:104`, F4). O subagente já é recusado por `git_effect`
  (`guard.py:396-401`, F5), mas a regra que vale para qualquer ator é `git_problem` (`bashscan.py:531`).
- **B-53 — 3 de 12 casos recusam escrita legítima** com projeto sob symlink (`/var` → `/private/var`): a raiz chega
  sempre resolvida (`scripts/harness/engine/guard.py:843`), então em `resolve_target`
  (`scripts/harness/engine/hcore.py:707-725`) o caminho lexical nunca casa e `decide_write` recusa como "escrita fora
  do projeto" (`guard.py:193-194`, F6). Nenhum teste pegou: `make_repo` cria a raiz já resolvida
  (`scripts/harness/tests/fixture.py:50`, F7). As 6 escritas para FORA por symlink foram recusadas corretamente (F9).

## Valor de negócio
O guard é a promessa central do harness gerado: "o agente não desliga a proteção". Uma porta lateral conhecida
(B-54) quebra essa promessa; um falso positivo em /tmp e /var (B-53) faz o usuário desligar o guard para trabalhar —
os dois terminam no mesmo lugar, guard desligado.

## Personas / Stakeholders
- founder (dono da proteção; quem decide desligar um hook é ele, no terminal)
- agente principal do alvo (passa a receber recusa nas 9 portas, e a escrever sob /tmp e /var)
- subagente do alvo (mesma recusa, agora pela regra comum)
- usuário de macOS, CI e evals (projeto em /tmp ou /var/folders)

## Critérios de Aceitação
- **CA-01 — `--config-env` com chave perigosa recusado.** DADO um alvo com o harness instalado, QUANDO o principal
  ou um subagente roda `git --config-env=core.hooksPath=X <sub>`, `git --config-env core.hooksPath=X <sub>` (2
  tokens) ou `git --config-env=remote.<r>.url=X <sub>` (também `pushurl`, chave em qualquer caixa), ENTÃO o guard
  recusa (exit 2) com motivo que cita a chave e "desliga os hooks ou reaponta o remoto", e o subcomando é lido
  corretamente depois do valor de 2 tokens.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA01`
- **CA-02 — `GIT_CONFIG_COUNT/KEY_n/VALUE_n` com chave perigosa recusado.** DADO o mesmo alvo, QUANDO o comando git
  vem com `GIT_CONFIG_KEY_<n>` de chave perigosa por prefixo `VAR=…`, por `env VAR=…` ou por `export VAR=…` num
  segmento anterior do mesmo comando (`&&`, `;`), ENTÃO o guard recusa (exit 2) para qualquer ator; com chave inócua
  (`user.name`) o principal segue livre.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA02`
- **CA-03 — config de ambiente não inspecionável recusada.** DADO o mesmo alvo, QUANDO um comando git vem com
  `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` ou `GIT_CONFIG` (prefixo, `env` ou `export`
  anterior), ENTÃO o guard recusa (exit 2) para qualquer ator, fail-closed, com motivo que diz que o conteúdo não é
  analisável; `GIT_CONFIG_NOSYSTEM=1` segue livre.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA03`
- **CA-04 — uma lista só de chaves perigosas, por todas as portas.** DADO o mesmo alvo, QUANDO `remote.<r>.url` ou
  `remote.<r>.pushurl` chega por `git -c`, ENTÃO o guard recusa (exit 2) como já recusa por `git config`; as 4 portas
  (`git config`, `-c`, `--config-env`, `GIT_CONFIG_*`) consultam a mesma lista no código.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA04`
- **CA-05 — controles livres continuam livres.** DADO o mesmo alvo, QUANDO o principal roda `git -c user.name=Ana
  commit -m x`, `GIT_AUTHOR_NAME=Ana git commit -m x`, `git status`, `git log` e `git config --get core.hooksPath`,
  ENTÃO o guard deixa passar (exit 0), e os casos de git do oráculo da iter24 seguem com o mesmo veredito.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA05`
- **CA-06 — escrita legítima sob symlink aceita.** DADO um projeto cuja raiz tem forma lexical diferente da real
  (diretório criado sob um symlink), QUANDO o principal escreve num caminho que pode escrever, por Write/Edit e por
  Bash (redirecionamento com cwd lexical), nas 4 combinações (`CLAUDE_PROJECT_DIR` lexical ou real × caminho lexical
  ou real), ENTÃO o guard deixa passar (exit 0) nas 4, com o mesmo veredito.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA06`
- **CA-07 — escrita para fora continua barrada.** DADO o mesmo projeto, QUANDO a escrita vai para fora da raiz por
  um symlink interno que aponta para fora, por caminho absoluto lexical de outro diretório sob o mesmo symlink, ou
  por `..`, nas 4 combinações, ENTÃO o guard recusa (exit 2) com "escrita fora do projeto", e as regras de dono
  (principal não escreve produto) seguem valendo sob symlink.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA07`
- **CA-08 — a correção chega aos alvos.** DADO um alvo na 0.17.0, QUANDO roda o upgrade, ENTÃO a VERSION é 0.18.0, o
  catálogo `references/migrations.json5` tem uma entrada 0.18.0 com a ação `harness` (reinstala o motor com o guard
  corrigido, sem refazer entrevista, roster, cartões, memória nem board) e `docs/09-upgrade.md` tem a seção
  `## Migração 0.18.0`.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA08`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3` (o portão roda os dois).
- RNF-02: fail-closed — o que o `bashscan` não consegue analisar continua recusado; nenhuma recusa existente vira
  permissão (os oráculos iter18..iter29 seguem verdes).
- RNF-03: o custo do guard por chamada não cresce de ordem (sem subprocess novo, sem ler arquivo de config).
- RNF-04: os motivos de recusa dizem a porta e o que fazer ("ato humano: rode no seu terminal").

## Edge cases
- chave em caixa mista (`Core.HooksPath`, `REMOTE.origin.URL`): o git trata seção e nome sem caixa ⇒ recusa igual.
- `GIT_CONFIG_COUNT` sem `KEY_n` correspondente, ou `KEY_n` com índice ≥ COUNT: recusa só se alguma `KEY_n`
  presente no comando for perigosa (o git ignora as fora do COUNT, mas o guard não depende disso).
- `--config-env` sem `=` no valor (malformado): recusa como não analisável.
- `export` de `GIT_CONFIG_*` sem git depois no mesmo comando: não recusa (não há git a proteger naquele comando).
- `git status`/`log` com `GIT_CONFIG_COUNT` de chave perigosa: recusa também (a regra é por chave, não por
  subcomando; mais simples e sem caso especial).
- raiz que é ela mesma o symlink (`/tmp/x` → `/private/tmp/x`) e raiz real com caminho lexical relativo (`cwd`
  lexical).
- symlink interno para DENTRO do projeto (X-01, `test_guards.py:67`) segue resolvido pelo real.

## Dependências
- nenhuma feature ativa; iter24 (portas do guard) e iter29 (0.17.0) entregues.
- os oráculos iter13, iter16, iter18..iter29 rodam no portão e precisam seguir verdes.

## Escopo IN
- `bashscan.py`: lista única de chaves perigosas; `--config-env` nas 2 formas; leitura de `GIT_CONFIG_*` por
  prefixo, `env` e `export` em segmento anterior do mesmo comando; `git -c remote.*.url|pushurl`.
- `guard.py`/`hcore.py`: decisão "dentro do projeto" com o mesmo veredito para raiz e caminho lexical ou real.
- testes novos do harness para os 8 CAs; versão 0.18.0 com migração `harness` e seção no docs do upgrade.

## Escopo OUT
- chaves de config que EXECUTAM comando (`core.fsmonitor`, `core.pager`, `core.sshCommand`, `alias.*`, `filter.*`…):
  vira o B-97 no BACKLOG (decisão da E2).
- ambiente herdado da sessão (exportado fora do comando que o guard vê); `GIT_DIR`, `GIT_EXEC_PATH`, `.git/config`
  editado por outro programa.
- o harness deste projeto (`.claude/tools/guard-git.sh`); a fixture compartilhada `scripts/harness/tests/fixture.py`
  (os testes novos montam a raiz lexical por conta própria); Windows (junction/`subst`).

## Escopo de escrita
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/tests/test_iter30_*.py`
- `scripts/upgrade/tests/test_iter30_*.py`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `VERSION`
- `README.md`

## Critério de parada
Oráculo iter30 100% verde (CA-01..CA-08) em python3 e /usr/bin/python3; oráculos iter13, iter16, iter18..iter29
inteiros verdes; iter10/iter15 sem regressão contra o HEAD (D-35); suítes do produto e harness-dev verdes; 0 `def`
removido; VERSION 0.18.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.

## Métrica de sucesso
- B-54: 0 de 10 portas passam para o principal (hoje 9 passam e 1 é recusada pelo motivo errado); 3 de 3 controles
  livres seguem livres.
- B-53: 4 de 4 combinações aceitam a escrita legítima (hoje 2 de 4; Bash com cwd lexical hoje recusa); 100% das
  escritas para fora seguem recusadas (hoje 6 de 6).

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
