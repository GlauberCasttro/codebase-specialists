# HISTORICO — feature iter31

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-11-26T21:42:34-0300 — Abertura da feature iter31
- campanha: campanhas/iter31 (ac.py init; escopo: scripts/harness/**, scripts/emit/**, scripts/upgrade/**, scripts/memory/**, scripts/cslib/**, scripts/stage/**, scripts/team/**, scripts/panel/**, scripts/probes/**, scripts/verify/**, scripts/sanitize/**, scripts/scan/**, scripts/facts/**, scripts/interview/**, scripts/doctests/**, scripts/cs.py, assets/**, docs/**, references/**, evals/harness_scenarios.json, SKILL.md, MODO-DE-USO.md, README.md, VERSION)
- tasks: 16 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    Base: inventário de 2026-11-24 por 6 exploradores em fatias disjuntas (motor, instalador, emissor+templates, demais
    scripts, docs, testes+oráculos), somente leitura; universo mecânico por script; 61 âncoras conferidas contra o arquivo
    real, 60 batem. Documento completo: `.claude/state/frentes/frente-portugues/` (01 mapa, 02 pontos críticos, 03 por
    camada, 04 oráculos, 05 decisões = D-67, 06 plano) + `dados/`.
    
    ## Inventário
    - Universo: **454 arquivos** citam nome ou caminho antigo (`grep -rlE` com os padrões de `.swarm/…`, `cs-*`, nomes de
      skill, `orchestrator.md`, `specialists.mk`, `reviewer`, partes de caminho entre aspas; `dados/universo-454-arquivos.txt`).
    - Motor (`scripts/harness/engine/`, 19 arq.): `cs-state` 263 em 14; `cs-auto` 81 em 4; `STATE_DIR` montando caminho 86
      em 10; zona literal ~145 pontos.
    - Instalador (`scripts/harness/` fora engine/tests, 12 arq.): 6 bins, hook, settings (10 hooks), `specialists.mk` (26
      alvos + help), pre-commit.
    - Emissor + templates (46 arq.): `.swarm/bin` 155 em 34; `cs-state` 131; 35 templates; 143 itens com `arquivo:linha`.
    - Demais scripts (85 `.py`): `.swarm` 162 em 40; resolvedores `sp_path`/`store.sp` 89 em 21; `team.json5` 70 em 20.
    - Docs (40 arq.): `.swarm` 478 em 37; `cs-state` 396; 35 seções a reescrever.
    - Testes: 114 arquivos (26 oráculos + 88 testes do produto).
    
    ## Classificação
    - Muda na fase 1 (nomes): skills (29 → 24 + 1 por agente), 6 bins, subcomandos e flags (com o inglês aceito por baixo),
      27 atalhos make, `orchestrator.md`, `cs-guard.sh`, agente `reviewer`, textos/mensagens/sugestões.
    - Muda na fase 2 (pastas): `.swarm/` em zonas (motor/ projeto/ trabalho/ regeneracao/ docs/ fonte/), raiz só com
      AGENTS.md/CLAUDE.md, contexto aninhado fora do produto, só plataformas em uso, `git check-ignore`.
    - Não muda (D-65/D-67): dados gravados (chaves JSON, status, tipos, ids de zona e de guarda, `verified_by: reviewer`),
      nome da pasta `.swarm/`, módulos `.py` do motor, pastas exigidas pelas ferramentas, `instance.json` (sinal do v8).
    - Congelado (mudança oficial, opção A): oráculos do portão iter13, 16, 18–30 e, fora do portão, iter10 e iter15 (D-35).
    - História (não se reescreve): entradas antigas de `references/migrations.json5`, `docs/ROADMAP-*`, `AUTONOMIA-DESENHO`,
      `PENDENTE`, `PONTOS-DO-FOUNDER`, ledgers e `campanhas/historico/`.
    
    - Entram também (D-68, "coloque tudo na sprint a evolução e os bugs encontrados"): **B-97** (chaves de config do git
      que executam comando, segurança — sonda da E2 da iter30: `git -c core.fsmonitor=/x/cmd status` e
      `git -c core.pager=/x/cmd log` saem 0 para principal e subagente) e **B-101** (`README.md` da raiz defasado), além
      dos bugs pré-existentes já listados (D-67 item 13).
    
    ## Exclusões
    - Oráculos fora do portão iter9, 11, 12, 14, 17, m5: vermelho conhecido (D-67 item 10 → B-102).
    - As portas de config do git que DESLIGAM hooks (`--config-env`, `GIT_CONFIG_*`, `env -u`, `set -a`, `declare -x`) são
      da iter30 (em correção); a iter31 parte da lista única de chaves que a iter30 entrega e acrescenta a família que
      EXECUTA comando (B-97).
    - Contagens por regex: palavras comuns (`board`, `move`, `reviewer`) inflam; nenhuma suíte foi rodada no inventário;
      80+ testes do produto classificados só por script (os oráculos do portão foram conferidos à mão).
    - Relatórios integrais de 4 exploradores (motor, instalador, scripts, docs) estão resumidos em 02/03; itens integrais
      do emit e dos testes em `dados/`.
    
    ## Achados
    - F1 — `scripts/harness/engine/auto.py:3055` — o ato humano é reconhecido só pelo nome `cs-auto`/`auto.py`; com
      `cs-autonomo aprovar` sem a tabela de sinônimos, o modelo aprova o próprio mandato. Mesma classe em
      `scripts/harness/engine/bashscan.py:317`, `scripts/harness/engine/guard.py:63-73,280-285,331-380`,
      `scripts/harness/engine/session.py:293` (5 pontes).
    - F2 — `scripts/harness/engine/hcore.py:944-950,973` — `DEFAULT_CONFIG` é sobrescrito pelo `config.json5` já gravado no
      alvo: sem migração, as pastas novas ficam desprotegidas.
    - F3 — `scripts/harness/install.py:384` — o hook `.git/hooks/pre-commit` só é criado se não existir; depois de mover,
      fica pendurado e o commit passa sem trava.
    - F4 — `scripts/harness/install.py:241` — `merge_settings` só remove hooks com `cs-guard.sh`; com `cs-guarda.sh` ficam
      os dois e o antigo (fail-closed) bloqueia toda escrita.
    - F5 — `scripts/harness/templates/bin/cs-state:5` — `ROOT=$HERE/../..` erra a raiz em `motor/comandos/` (precisa
      `../../..`); `templates/bin/cs-precommit:5` fixa `.swarm/bin`.
    - F6 — `scripts/harness/engine/hcore.py:140-142` — o modo árvore é detectado pelo caminho do `events.jsonl`.
    - F7 — `scripts/cslib/paths.py:16` — só a raiz é constante; subpastas montadas à mão em 3 resolvedores paralelos
      (`scripts/facts/store.py:19`, `scripts/team/_shared_tmp/common.py:57`, `scripts/harness/engine/hcore.py:145-190`).
    - F8 — `scripts/scan/cli.py:83-108` — fatos lidos de uma pasta só; separar `inventory`/`graph` exige resolvedor
      camada→pasta (também `scripts/facts/store.py:93`, `scripts/team/_shared_tmp/factsio.py:33`).
    - F9 — `scripts/emit/apply.py:19-20,92` — manifesto do emit muda de lugar; plataforma removida não é podada.
    - F10 — `scripts/harness/replace.py:61,91` — `.swarm/` no layout novo + `instance.json` seria apagada como "só do outro
      harness".
    - F11 — `scripts/emit/platforms.py:180-189,225` — B-100: as 5 skills humanas e o `allowed-tools` que autoriza o que o
      guard recusa; `assets/templates/feature-autonoma.md:9` manda usar `/auto-approve` "no terminal".
    - F12 — `campanhas/iter15/oraculo/test_iter15.py:62-66` — o oráculo PROÍBE `salvar-sessao`, `carregar-sessao`,
      `planejar-sprint` (os nomes escolhidos).
    - F13 — `scripts/sanitize/core.py:23,146` — o `.gitignore` interno da `.swarm/` conflita com a trava `git check-ignore`
      se ela não o isentar.
    - F14 — `campanhas/iter27/oraculo/test_iter27.py:81-94` e `scripts/emit/tests/test_iter27_textos.py:20-25` — flags em
      português proibidas; exemplos `cs-state new …` executados (`ran > 0`).
    - F15 — `scripts/memory/mem.py:372,464,1598` e `scripts/harness/engine/guard.py:121,174` — caminhos como chave do índice
      da memória e marcador `cs-mem` do caderno lido pelo guard.
    - F18 — `scripts/harness/engine/bashscan.py:367-369` — B-97: a checagem de `git -c` só conhece `core.hooksPath`; chaves
      que executam comando (`core.fsmonitor`, `core.pager`, `core.sshCommand`, `core.editor`, `diff.external`,
      `credential.helper`, `alias.*`, `filter.*`, `*.textconv`) passam para qualquer ator e por qualquer porta (`-c`,
      `--config-env`, `GIT_CONFIG_*`, `git config`). Sonda (2026-11-24): principal 0 / subagente 0.
    - F19 — `README.md:32-37` — B-101: o README da raiz ensina `/load-session`, `/new-front`, `/close-front`,
      `/save-session`, que não existem no harness de desenvolvimento (são `/carregar-sessao`, `/criar-feature`,
      `/fechar-feature`, `/salvar-sessao`).
    - F16 (DESCARTADO por medição) — suspeita de que os módulos `.py` do motor precisassem mudar de nome: o usuário digita o
      comando, não o módulo; 14 oráculos os chamam por caminho — manter o nome reduz a mudança oficial sem custo.
    - F17 (DESCARTADO por medição) — suspeita de nome de skill em inglês dentro do motor: 0 ocorrências em
      `scripts/harness/engine/*.py` (os nomes vivem no emissor e nos templates).
    
    ## Enforcement existente
    - Guard por nome: `scripts/harness/tests/test_iter24_guard.py`, `test_iter18_b_bashscan.py`, oráculos iter22 (varredura
      `--help` × guard) e iter24 — cobrem só os nomes em inglês.
    - Estrutura: `scripts/harness/tests/test_swarm_dir.py:336-454` (constante única; fixa `.swarm/bin`, `state_dir`,
      `facts_dir`); `scripts/doctests/tests/test_commands_parse.py:170` (todo comando citado nos docs parseia).
    - Nomes: oráculo iter15 (trava pt→en), iter13 (23 nomes), iter27 (flags); `scripts/emit/validate.py:178,360`
      (`name == dirname`, kernel).
    - Upgrade: `scripts/upgrade/tests/` + `test_version_migrations` (entrada para cada VERSION); molde `rename-dir`.
    - Nenhum teste cobre: hook do git pendurado, hooks duplicados, `config.json5` sobrescrevendo protegidos, `git check-ignore`,
      chaves de config que executam comando (B-97), comandos citados no README da raiz (B-101).

## [PASS] 01-TASK-ORACULO — 2026-11-26T21:45:25-0300
- status: DONE · gate: PASS
- oráculo 82 testes (57 D / 25 R) congelado 413497fb4f7d; igual nos 2 Pythons e na 0.17/0.18

## [NOTA] 02-TASK-TABELA-NOMES — 2026-11-26T21:48:12-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 05-TASK-SCRIPTS-PT — 2026-11-26T21:48:12-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 06-TASK-EMIT-PT — 2026-11-26T21:48:12-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 02-TASK-TABELA-NOMES — 2026-11-26T21:54:42-0300
- status: IN_PROGRESS · gate: FAIL
- ciclo 2: revisor opus CHANGES_REQUESTED (senha/conferir fora de atos_humanos → recusa viraria permissão); + 7 flags (D-73)

## [PASS] 02-TASK-TABELA-NOMES — 2026-11-26T23:14:54-0300
- status: DONE · gate: PASS
- 2 ciclos; revisor opus APPROVED; régua da cópia: harness 587 OK + 16 suítes nos 2 Pythons (doctests FAIL é da 05/07)

## [PASS] 06-TASK-EMIT-PT — 2026-11-26T23:14:54-0300
- status: DONE · gate: PASS
- 2 ciclos; revisor sonnet APPROVED; emit 96 OK nos 2 Pythons; oráculo CA01/02/06 14/15 (resto é da 03/04)

## [REJECT] 05-TASK-SCRIPTS-PT — 2026-11-26T23:14:55-0300
- status: IN_PROGRESS · gate: FAIL
- revisor APPROVED (MENOR: tabela local em mem.py); régua: doctests 3 FAIL (cs-mem nas docs, checador lê o parser) → 07 conserta docs/checador; ciclo 2 depois da 03 alinha mem.py à tabela única

## [NOTA] 03-TASK-MOTOR-PT — 2026-11-26T23:15:10-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 07-TASK-DOCS-PT — 2026-11-26T23:15:10-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 04-TASK-INSTALADOR-PT — 2026-11-27T20:03:38-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 03-TASK-MOTOR-PT — 2026-11-27T20:35:18-0300
- status: IN_PROGRESS · gate: FAIL
- ciclo 2: selftest.py:263 ainda procura cs-guard.sh (G6 vermelho no alvo instalado pela 04; 3 testes do harness)

## [REJECT] 04-TASK-INSTALADOR-PT — 2026-11-27T20:56:45-0300
- status: IN_PROGRESS · gate: FAIL
- ciclo 2: revisor opus CHANGES_REQUESTED — make validar-estado quebra (flags pt no validate.py); --no-settings apaga cs-guard.sh que o settings ainda chama (guards desligados); repontar pre-commit de elo do usuário

## [REJECT] 03-TASK-MOTOR-PT — 2026-11-27T21:00:38-0300
- status: IN_PROGRESS · gate: FAIL
- ciclo 3 (último): revisor opus CHANGES_REQUESTED — 9 métodos de teste renomeados (def removido ⇒ portão vermelho); --portao perdido; mensagens com nomes antigos

## [REJECT] 04-TASK-INSTALADOR-PT — 2026-11-27T22:27:48-0300
- status: IN_PROGRESS · gate: FAIL
- régua completa VERMELHA: upgrade test_commit_pelo_hook_sem_no_verify — _remove não ateta a remoção dos binários antigos (pre-commit barra o commit de upgrade); ciclo 3

## [REJECT] 06-TASK-EMIT-PT — 2026-11-27T22:27:48-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pela régua completa: textos emitidos com 2º nível antigo (sessao answer/triage, autonomia start) depois da D-74 na 03; test_iter23 (atalhos do make) e test_iter21 (marcador do caderno) esperam nomes antigos; ciclo 3

## [NOTA] 05-TASK-SCRIPTS-PT — 2026-11-27T22:27:48-0300
- status: IN_PROGRESS · gate: PENDENTE
- ciclo 2: mem.py na tabela única + teste de igualdade

## [NOTA] 07-TASK-DOCS-PT — 2026-11-27T22:27:48-0300
- status: IN_PROGRESS · gate: PENDENTE
- ciclo 2: regerar docs/06 pelo gerador depois da 03/04
