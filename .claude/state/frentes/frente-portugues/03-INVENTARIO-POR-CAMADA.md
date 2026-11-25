# 03 — Inventário por camada (o que muda, onde)

Contagens por script (grep/regex, 2026-11-24, HEAD 8fcc3d2). Universo mecânico: **454 arquivos** citam algum nome ou
caminho antigo (`dados/universo-454-arquivos.txt`); dele, `campanhas/*/.auto-correcao/**` e `campanhas/historico/**` são
história e não se reescrevem. Os itens com `arquivo:linha`, `claim` e cenário de falha estão em `dados/` (emit: 143
itens; testes: 114 arquivos) e resumidos abaixo.

## 1. Motor copiado para o alvo — `scripts/harness/engine/` (19 arquivos)

| O quê | Ocorrências | Onde concentra |
|---|---|---|
| `cs-state` | 263 em 14 arq. | tree 51, state 48, views 37, engine 25, guard 22, session 22 |
| `cs-auto` | 81 em 4 | auto 66, senha 5 |
| `cs-mem` / `cs-session` / `cs-route` / `cs-precommit` | 33 / 24 / 12 / 4 | guard 19 (`cs-mem`) |
| `STATE_DIR` montando caminho | 86 em 10 | hcore 23, tree 18 |
| Zona literal (`state/`, `backlog/`, `archive/`) | ~130 em tree.py + 15 fora | ver 02-C2 |
| `orchestrator.md` | 2 | `guard.py:678` (lido em runtime no SessionStart; tentar `orquestrador.md` e cair no antigo) |
| nomes de skill em inglês | 0 | — |
| `reviewer` como nome de agente | 0 | só como dado (`verified_by`, ids de guarda) |

Pontos de entrada da mudança: `hcore.py:20` (raiz), `hcore.py:125-190` (`TREE_ZONES`, `TREE_PROTECTED`, `tree_mode`,
`tree_paths`, `state_paths`), `hcore.py:908` (`HUMAN_RECORDS`), `hcore.py:944` (`DEFAULT_CONFIG`), `guard.py:63`,
`bashscan.py:187-199,317`, `auto.py:53,116-125,3042-3069,3142-3270`, `state.py:46-293,501,866-884` (parser e aliases
— o mecanismo `_deprecated_aliases` + `hcore.rewrite_pt_flags` é o precedente, hoje no sentido inverso pt→en),
`session.py:162,293`, `selftest.py:137-245` (sondas negativas com caminhos antigos — o G6 testaria o caminho errado),
`attest.py:31-43`, `views.py` (37 dicas `cs-state …` mostradas ao modelo), `brief.py:115-267` (texto injetado no
subagente).

## 2. Instalador — `scripts/harness/{install,cli,replace}.py`, `templates/`, `machines.json5`, `routing.json5`

| Artefato no alvo | Gravado em | Novo |
|---|---|---|
| 6 bins `.swarm/bin/cs-*` | `install.py:34,217-220` (templates `templates/bin/*`) | `motor/comandos/cs-estado…` + `ROOT` em `../../..` |
| 19 módulos + machines/routing/mem.py/MANIFEST/.gitignore em `.swarm/harness/` | `install.py:29-33,144-159` | `motor/harness/` |
| `config.json5` | `install.py:191-213` | `motor/harness/config.json5` + migração do conteúdo (02-A2) |
| adaptadores `.swarm/harness/adapters/<plat>.md` | `install.py:326-346` (texto cita `.swarm/bin/cs-state`, `cs-precommit`) | `motor/harness/adaptadores/` |
| `.claude/hooks/cs-guard.sh` | `install.py:221` (`ENGINE=…/.swarm/harness/guard.py`, `templates/cs-guard.sh:5`) | `cs-guarda.sh` → `…/motor/harness/guard.py` |
| `.claude/settings.json` (10 hooks, `env.PATH` opcional com `.swarm/bin`) | `install.py:35-47,226-267` | comando `cs-guarda.sh`; PATH `motor/comandos` |
| `specialists.mk` (raiz) + bloco no `Makefile` | `install.py:48-77,286-313` | `motor/atalhos.mk`; Makefile opt-in (`--makefile`) |
| `.git/hooks/pre-commit` | `install.py:382-389` | `motor/comandos/cs-pre-commit` + recriar no upgrade (02-B1) |
| estado inicial | `install.py:350-379` | `trabalho/…`, `trabalho/eventos.jsonl` |
| checagem `git check-ignore` (nova) | entrar em `install.py:421-427` (antes de `plan()`), exit 3 por `cli.py:45-49` | — |

`machines.json5`/`routing.json5`: só comentários com `cs-state`/`cs-route` (8 linhas); ids de guarda
`reviewer_is_gate`/`reviewer_not_author` são dado e não mudam.

## 3. Emissor e templates — `scripts/emit/` + `assets/` (46 arquivos lidos)

| O quê | Ocorrências |
|---|---|
| `.swarm/bin` | 155 em 34 (templates 125) |
| `cs-state` / `cs-auto` / `cs-mem` / `cs-session` / `cs-route` | 131 / 50 / 22 / 12 / 8 |
| `orchestrator` | 19 em 4 + o arquivo |
| `playbooks` | 29 em 5 |
| links `/skill` em crase | 23 em 13 (13 não adaptados às outras plataformas) |
| templates | 35 (12 raiz + 23 `state/`); 5 apagados (B-100) |

Pontos de entrada: `platforms.py:108-109` (orquestrador), `:111-196` (tabelas de skills, `STATE_SKILLS_HUMAN`,
`skills_catalog` que gera a tabela do MODO-DE-USO), `:217-264` (`allowed-tools` montado por partes com `.swarm/bin/%s`),
`:238-256` (pastas por plataforma; transformação `$ARGUMENTS`), `:275-286` (playbooks), `:391-469` (AGENTS.md aninhados),
`:478-505` (`build()`: ponto da fonte única e do "só em uso"); `render.py:211-273,314,395,439,497-508` (S0 em
CLAUDE.md/AGENTS.md, cartões, kernel); `validate.py:40-43,178,199,325,360,410`; `apply.py:19-20,92,154-185,258`;
`cli.py:49-72` (default = 4 plataformas), `:148-154`; `common.py:15-16` (`GEN_MARK` cita `.swarm/team.json5` — mudar
altera o sha de todo arquivo gerado); `maps.py:20` (`KNOW_DIR`); `guide.py:18-66`; `team.py:30,45`.

## 4. Demais scripts do produto — `scripts/**` exceto harness/emit/tests (85 `.py`)

| O quê | Ocorrências |
|---|---|
| `.swarm` literal | 162 em 40 |
| resolvedores `sp_path` / `store.sp` | 89 em 21 |
| `team.json5` / `run.json5` | 70 em 20 / 40 em 11 |
| `cs-*` | 76 em 11 |
| `reviewer` | 54 em 4 (só `team/derive.py:385,452` é nome de agente; `panel` usa como chave de dado + flag `--reviewer`) |

Pontos de entrada: `cslib/paths.py:16,90-112` (raiz e os 3 helpers de subpasta), `cs.py:155-157` (gate de install;
`DeprecatedAllowOutside` em `cs.py:64-76` é o precedente de "nome antigo aceito com aviso"), `stage/engine.py:25`
(`HARNESS_BINS` — check das etapas falha fail-closed com o nome novo), `:55-86,258,402`, `scan/cli.py:83-108,168`,
`facts/store.py:19,93`, `facts/freshness.py:29,43`, `team/_shared_tmp/common.py:28-29,57`, `factsio.py:12,33`,
`team/derive.py:385,452,552-572`, `team/cards.py:64`, `memory/mem.py:47,172-186,372,464,1598-1771,2004-2097`,
`verify/gates.py:83-352`, `verify/report.py:17-22,99-100`, `sanitize/core.py:21-31,146,180-196`,
`probes/exam.py:18,80`, `cslib/refs.py:35`, `interview/core.py:22`, `upgrade/core.py` e `upgrade/version.py` (ver §5).

## 5. Upgrade (como os alvos existentes migram)

Kinds existentes (`upgrade/version.py:27`): `harness, emit, scan, facts-refresh, schema, cards, probes, rename-dir,
state-tree, state-format, item-status`. O molde é o `rename-dir` (`.specialists`→`.swarm`, `upgrade/core.py:194-347`).
Kind novo proposto: **`mover-para-zonas`**, em 7 pontos: `version.py:27,99-131` (KINDS + validação), `core.py:49`
(`ORDER`, logo após `rename-dir`), `:69` (`EXPLICIT_KINDS`), `:445-473` (consolidate), `:500-528` (describe),
`:1094-1142` (`_run_action`), e os snapshots `:67-68` (`PRESERVED_PATHS`), `:925-970` (preservados e `events.jsonl`
por nome lógico), `:97-117` (`is_legacy`/`state_root`/`read_run` cientes dos dois layouts). Reescrita de referências:
adaptar `_rewrite` (`core.py:194-249`) para um mapa de prefixos (mais longo primeiro). Emitidos não se editam: reemitir
(`core.py:1144-1161`). Remoção das skills antigas: pelo manifesto do emit (`emit/apply.py:95-118`). `upgrade/core.py:1215`
chama `<state>/harness/mem.py` (caminho antigo; silencioso se faltar).

## 6. Documentação — `docs/`, `references/`, `SKILL.md`, `MODO-DE-USO.md` (40 arquivos)

| O quê | Ocorrências |
|---|---|
| qualquer `.swarm` | 478 em 37 |
| `cs-state` / `cs-mem` / `cs-auto` / `cs-session` / `cs-route` / `cs-precommit` | 396 / 125 / 79 / 73 / 43 / 20 |
| skills `/new-*` / `/close-*` / `/auto-*` humanas (saem) | 48 / 26 / 27 |
| `team.json5` / `run.json5` / `events.jsonl` / `tmp` / `backups` | 52 / 45 / 38 / 74 / 27 |

**Seções a reescrever** (35, lista com faixas em `dados/` e no relatório do inv-docs): `SKILL.md` 36-39, 122-129,
153-175, 177-213; `MODO-DE-USO.md` 7-15, 52-58, 83-97, 113-172, 174-221 (bloco 189-221 é **gerado** por
`cs.py skills-guide --write` — não editar à mão), 223-303; `docs/01` 139-170; `docs/02` 10-37, 413-486; `docs/03` 10-22,
125-143; `docs/05` 80-114; `docs/06` 1004-2147 (dump de `--help`: regenerar); `docs/09` nova seção 0.19.0 + tabela de
kinds; `docs/10` e `docs/11` inteiros; `docs/README` 48-167; `docs/fases/00,01,05,06`; `references/ARCHITECTURE.md`
52-73, 361-375; `references/platforms.md` 30-60, 88-107; `references/harness.md` 7-25, 100-152 (fonte dos nomes de
comando para templates); `references/migrations.json5` cabeçalho + entrada nova (entradas antigas NÃO se reescrevem:
são história). Duas cópias do "Modo autônomo" (`SKILL.md:177-213` e `MODO-DE-USO.md:233-269`) mudam juntas.
**Não reescrever (histórico/interno):** `docs/ROADMAP-*`, `AUTONOMIA-DESENHO`, `PENDENTE`, `PONTOS-DO-FOUNDER`,
`defeitos-abertos.json5`, `12-rodada…`, `references/premissas.json5`; `docs/exemplos/walkthrough-py-billing.md` é saída
real capturada — regenerar ou rotular "saída da 0.17.0".

## 7. Fora das 6 fatias, achado na consolidação
- `evals/harness_scenarios.json`: 28 referências a `.swarm/` e `cs-*` (contrato de cenários do eval).
- `references/stages.json5:41-70`: checks de etapa com `cs-session save --check` e `.swarm/tmp/…` (executados por
  `stage/engine.py`).
- `README.md` da raiz é do harness de DESENVOLVIMENTO e já está defasado (`/load-session`, `/new-front`): item à parte.
