# 02 — Pontos críticos (onde um esquecimento abre porta ou quebra o alvo)

Ordenados por risco. Cada um vira CA com teste na feature. Âncoras conferidas contra o arquivo real (60/61 batem).

## A. Segurança — o guard decide por NOME (fase 1)

**A1. Cinco pontes reconhecem comando pelo nome, cada uma com sua lista.** Trocar o nome em uma e esquecer outra
fura o guard:
| Ponte | Onde | O que decide |
|---|---|---|
| binário do harness (1) | `scripts/harness/engine/bashscan.py:317-318` | `cs-state/cs-mem/cs-session/cs-route` viram chamada do harness |
| binário do harness (2) | `scripts/harness/engine/guard.py:63-73` (`harness_paths`) | realpath dos bins e do motor |
| ato humano | `scripts/harness/engine/auto.py:3045-3069` (`human_act_in_command`, só `cs-auto`/`auto.py`) e `auto.py:53` (`HUMAN_CMDS`) | bloqueia `approve/amend/resolve/stop/abort/senha/conferir` |
| subcomando | `scripts/harness/engine/guard.py:280-285,331-380` (`STATE_SUB`, comparações `sub == "waive-verify"`…) | quem pode rodar o quê |
| passos da sessão | `scripts/harness/engine/session.py:293` (`STEP_TOOLS`) | carimbo aceito |
Cenário de falha: `cs-autonomo aprovar` não é reconhecido como ato humano → **o modelo aprova o próprio mandato**;
`cs-estado dispensar-verificacao` não casa `waive-verify` → subagente se dispensa do verify.
**Exigência:** uma tabela única de nomes e sinônimos (pt ↔ en, binário e subcomando) num módulo do motor, consultada
pelas 5 pontes; teste por ponte × nome antigo × nome novo × ator.

**A2. O `config.json5` já gravado no alvo sobrepõe os caminhos protegidos.** `hcore.py:944-950` (`DEFAULT_CONFIG`:
`protected`, `lead_write_allow`) + `hcore.py:973` (`cfg.update(user)`). Alvo existente mantém `.swarm/state/`,
`.swarm/bin/`… depois do upgrade → **as pastas novas ficam desprotegidas**. O upgrade precisa reescrever o config (ou o
`load_config` mesclar com o mapa de zonas).

**A3. Listas paralelas de "área protegida".** `hcore.py:136-137` (`TREE_PROTECTED`), `hcore.py:908-909`
(`HUMAN_RECORDS`), `attest.py:31-43`, `session.py:24`, `guard.py:792-800` (`check_diff`). Todas montam caminho à mão; uma
esquecida = escrita direta no estado ou em registro humano. Inclui `attest.py:43` (`rel.endswith('/AGENTS.md')`): o
contexto aninhado que vira `projeto/contexto/*.md` deixa de ser atestável.

**A4. `bashscan.py:187-199` (`_harness_script`)**: regex `\.swarm/((?:harness|bin)/.*)$` e `base = dirname(dirname(...))`
assumem a profundidade atual. Com `motor/harness/` a base fica errada → script do harness chamado por caminho não é
reconhecido.

**A5. `replace.py:61` (`_swarm_is_foreign`)** reconhece "esta skill" por `run.json5, harness, bin, state/board.json5`.
Um `.swarm/` no layout novo com `instance.json` (v8) seria classificado como "só do outro harness" e **apagado inteiro**
(`replace.py:91`).

## B. Hooks e binários instalados (fase 1 + 2)

**B1. O hook do git fica pendurado e o commit passa sem trava.** `install.py:384`: o symlink `.git/hooks/pre-commit`
só é criado se `not os.path.lexists(gh)`; o antigo aponta para `.swarm/bin/cs-precommit`. Depois de mover, o hook
quebra em silêncio. O upgrade tem de recriar o symlink e o selftest tem de reprovar hook pendurado.

**B2. Hooks do Claude duplicados.** `install.py:241` (`merge_settings`) só remove hooks que contêm `cs-guard.sh`. Com
`cs-guarda.sh`, ficam os dois; o antigo aponta para o motor que mudou de lugar e o fail-closed (`templates/cs-guard.sh`)
**bloqueia toda escrita** (exit 2 em `pre-*`). Reconhecer os dois nomes em `install.py:241`, `replace.py:114,144,480` e
`hcore.py:490`.

**B3. A raiz calculada pelos binários.** `templates/bin/cs-*`: `ROOT=$HERE/../..` (de `.swarm/bin`). Em
`.swarm/motor/comandos` precisa ser `../../..`; senão, sem `CLAUDE_PROJECT_DIR` (terminal, Makefile, hook do git), o motor
lê e grava o estado dentro de `.swarm/`. `cs-precommit` fixa `HERE="$ROOT/.swarm/bin"` (linha 5).

**B4. `include specialists.mk` no Makefile do usuário.** `install.py:299-313`. Mover o arquivo sem reescrever o bloco
quebra o `make` do projeto do usuário ("No such file").

## C. Detecção de estado e dados (fase 2)

**C1. O modo árvore é detectado pelo caminho do `events.jsonl`.** `hcore.py:140-142` (`tree_mode`). Sem atualizar,
o motor acha que o alvo é "board plano legado".

**C2. As zonas internas estão gravadas no dado.** `tree.py` usa o 1º componente do caminho do item (`state/`,
`backlog/`, `archive/`) em ~130 pontos + 9 em `auto.py`, 6 em `session.py`, `guard.py:735`. Recomendação: renomear só a
pasta física por um mapa e manter o id lógico de zona no dado (D-65: dado interno não muda).

**C3. Fatos separados em duas zonas.** `inventory`/`graph` vão para `regeneracao/`, o resto fica em `projeto/fatos/`;
mas `scan/cli.py:83-108`, `facts/store.py:93`, `team/_shared_tmp/factsio.py:33`, `facts/freshness.py:29`,
`emit/maps.py` leem tudo de UMA pasta. Precisa de um resolvedor camada→pasta.

**C4. Três resolvedores de caminho paralelos, nenhuma constante de subpasta.** `cslib/paths.py:16` (só a raiz),
`facts/store.py:19` (`sp`, ~45 usos), `team/_shared_tmp/common.py:57` (`sp_path`, ~44 usos), `hcore.py:145-190` no motor
(copiado ao alvo). Começar a fase 2 criando o **mapa de zonas** único e fazendo os três consumirem.

**C5. O manifesto do emit muda de lugar.** `emit/apply.py:19-20`. Se o upgrade não ler o manifesto antigo, o emit não
apaga as skills em inglês (ficam ao lado das novas). Mover antes do emit; apagar e criar no MESMO emit para o atestado
(`apply.py:154-185`) aceitar o commit.

**C6. Índice da memória (BM25).** `mem.py:372,464` usam os caminhos `.swarm/state/memory/agents/` e `.swarm/facts/`
como chave; subir `INDEX_VERSION`.

**C7. Marcador do caderno de memória.** `<!-- cs-mem:inicio/fim -->` (`mem.py:1598,1769`) é lido pelo guard
(`guard.py:121,123,174`). Se mudar, os dois lados mudam juntos e o antigo continua aceito, senão o guard bloqueia todo
agente (fail-closed).

## D. Conflitos com o que já está travado

**D1. O oráculo da iter15 proíbe os nomes escolhidos.** `campanhas/iter15/oraculo/test_iter15.py:62-66`
(`OLD_NAME_RE`: `salvar-sessao|carregar-sessao|planejar-sprint`…) e `:55` (`RENAMES` pt→en). Mudança oficial inverte.

**D2. `.gitignore` interno × trava nova.** `scripts/sanitize/core.py:23,146` grava `.swarm/.gitignore` com `tmp/`,
`memory/index/`, `backups/`, de propósito. A trava `git check-ignore` precisa isentar o que a própria skill ignora.

**D3. Flags em português são proibidas.** iter27 (`test_iter27.py:81-94`) e `scripts/emit/tests/test_iter27_textos.py:20-23`.

## E. Bugs pré-existentes achados no caminho (entram na feature)

- **B-100** (as 5 skills humanas) — `platforms.py:180-189`, `assets/templates/state/auto-{approve,amend,resolve,stop,abort}.md`,
  `assets/templates/feature-autonoma.md:9`; o `allowed-tools` `Bash(.swarm/bin/cs-auto <ato> *)` (`platforms.py:225`)
  hoje **autoriza** o que o guard recusa.
- **13 links `/skill` não adaptados** para Cursor/Copilot/Codex em 10 templates `state/*.md` (recebem `/auto-tick`
  literal).
- **Plataforma removida não é podada** (`emit/apply.py:92` só poda as plataformas pedidas) — impede "só plataformas em uso".
- `AGENTS.md`/kernel apontam `brief-schema.json5` "da skill", ausente no alvo (`assets/templates/orchestrator.md:65`).
- `assets/templates/playbooks-skill.md:3` cita `.swarm/team.json` (o arquivo é `team.json5`).
- `docs/06-referencia-cli.md` (~1.140 linhas de `--help`) não tem gerador no repositório e não tem seção do `cs-auto`.
