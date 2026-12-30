# 09 — `upgrade`: versão da skill e migrações

Um repositório que já tem time gerado recebe uma versão nova da skill **sem refazer o conhecimento**: o
`upgrade` atualiza o *mecanismo* (motor do harness, guards, artefatos emitidos, camadas de fatos pedidas) e
nunca reabre entrevista, roster aprovado, cartões aprovados, memória/lições nem board/eventos — salvo migração
explícita.

## Peças

| Peça | Onde | O que é |
|---|---|---|
| `VERSION` | raiz da skill | semver da skill (começou em `0.5.0`; hoje `0.7.0`) |
| `references/migrations.json5` | skill | catálogo `{version, migrations: [{to, why, actions: [{kind, ...}]}]}` |
| `skill_version`, `upgrade_history[]` | `<alvo>/.swarm/run.json5` | versão em que o alvo está e o histórico de upgrades |
| `scripts/upgrade/` | skill | `cs.py upgrade` (plano/aplicação) e a leitura de VERSION/catálogo |

`cs.py init` grava `skill_version` (= VERSION) e `upgrade_history: []` ao **criar** o `run.json5` (também com
`--force`). O merge do `init` num `run.json5` já existente **não** grava a versão: um alvo sem `skill_version`
continua legado, e quem cuida dele é o `upgrade`.

## Alvo legado

Alvo gerado antes do versionamento (sem `skill_version` no `run.json5`) é tratado como `0.0.0-legado`: o upgrade
aplica todas as migrações desde a primeira e o plano diz "partindo de repositório legado". A primeira entrada do
catálogo (`to: "0.5.0"`) documenta o estado atual: reinstala o harness e reemite os artefatos.

## Migração 0.6.0: pasta legada `.specialists/` → `.swarm/`

A entrada `to: "0.6.0"` do catálogo traz `{kind: "rename-dir", from: ".specialists", to: ".swarm"}`. Num alvo
legado, o plano cita `rename-dir` e `.swarm/` (os `--dry-run` de harness/emit rodam numa simulação já renomeada);
o `--apply` faz o backup (nasce em `backups/` da pasta legada e o rename-dir o leva para `.swarm/backups/`), move a pasta e grava em `.swarm/run.json5`
`skill_version: "0.6.0"` e `upgrade_history[-1].actions` com `rename-dir`. Um segundo `upgrade` diz
`nada a fazer`. O `init` num alvo legado recusa (exit 3) e aponta este caminho: é o mesmo harness, não um
harness estranho (esse é o caso de `cs.py init --replace-harness`, ver `02-harness.md`).

## Uso

```
python3 scripts/cs.py --target <repo> upgrade                          # PLANO: não escreve nada
python3 scripts/cs.py --target <repo> upgrade --apply --include-emitted  # aplica
```

Pela skill: `/codebase-specialists upgrade` mostra o plano e pede OK antes do `--apply`.

**Plano** (sem flags): versão do alvo × da skill, migrações no intervalo `(alvo, skill]`, ações consolidadas,
o que muda dentro de `.swarm/` (dos `--dry-run` do `harness install` e do `emit`), o que fica **fora**
de `.swarm/` (exige `--include-emitted`), o que é preservado, onde fica o backup e o comando seguinte.

**`--apply`**:
1. recusa sem escrever nada (exit 3) se há escrita fora de `.swarm/` sem `--include-emitted`, ou se o
   `emit --dry-run` acusa conflito com conteúdo humano;
2. backup em `.swarm/backups/upgrade-<de>-<para>/`: cópia de `.swarm/` (menos `backups/`) e das raízes
   fora que o harness/emit gerenciam (`.claude/`, `.cursor/`, `.codex/`, `.github/`, `AGENTS.md`, `CLAUDE.md`,
   `Makefile`, `specialists.mk`, `.git/hooks/pre-commit`, e todo caminho do manifesto do emit), com
   `manifest.json5` dizendo o que existia antes;
3. roda as ações (cada uma uma vez) chamando os comandos existentes da skill;
4. verifica: `cs.py harness selftest`, `cs.py harness validate --strict --allow-empty`, `cs.py emit validate` e,
   sem migração explícita (`schema|cards|probes`), que entrevista, aprovações, `cards/status.json5`, board,
   eventos e memória ficaram byte a byte iguais;
5. falhou qualquer passo → restaura o backup (inclusive remove o que não existia antes) e sai com **exit 1**;
   sucesso → grava `skill_version` e uma entrada em `upgrade_history` (`from`, `to`, `at`, `legacy`, `migrations`,
   `actions`, `backup`, `reexam_required`) e um evento `upgrade` no ledger.

Exit: 0 ok (ou nada a fazer) · 1 falhou e restaurou · 2 entrada inválida (catálogo, alvo mais novo que a skill,
ação reservada) · 3 recusado sem escrever.

## Ações (`kind`)

Ordem canônica de execução: `rename-dir → mover-para-zonas → mover-para-fabrica → schema → scan → facts-refresh → harness → state-tree → state-format → item-status → emit → cards → probes`.

| kind | Parâmetros | Chama |
|---|---|---|
| `harness` | — | `cs.py harness install` com as plataformas advisory do run (`cursor,copilot,codex`), `--git-hook` se o pre-commit já está ligado |
| `mover-para-fabrica` | — | entra **sozinha** no plano quando há rastro (0.19.x/0.20.0), depois do `mover-para-zonas`; leva o rastro da fábrica para a pasta da fábrica e o inventário, grafo e roteiros para `projeto/conhecimento/` (ver § Migração 0.21.0). Listá-la no catálogo é opcional |
| `emit` | — | `cs.py emit` (plataformas do run) |
| `scan` | `layers: ["L2", ...]`, `no_exec?` | `cs.py scan --layers ...` (só essas camadas; as outras ficam byte a byte) |
| `facts-refresh` | `layers?` (default todas) | `cs.py facts check --layers ...`; se velho, `cs.py scan --layers ...` |
| `schema` | `script` (relativo à skill) | `python3 <script> --target <alvo>` — conversor **idempotente** de team.json5/board |
| `cards` / `probes` | `argv?` (args do cs.py) | só quando a migração exige; **sempre** avisam que haverá reexame |
| `rename-dir` | `from: ".specialists"`, `to: ".swarm"` (únicos aceitos) | move a pasta legada desta skill para `.swarm/` (sem mesclar), reescreve os caminhos do mecanismo (hooks, settings, `Makefile`, `specialists.mk`, emitidos, `.git/hooks`, `.swarm/bin`, `.swarm/harness`); dados e ledgers vão intactos. Outra pasta → exit 2; legado junto de um `.swarm/` de outro harness → exit 3 |
| `mover-para-zonas` | — | leva o layout antigo da `.swarm/` para as zonas (`motor/`, `projeto/`, `trabalho/`, `regeneracao/`) pelo mapa `pastas` de `nomes.json5`: bytes conferidos por sha, mecanismo antigo removido (o `harness` reinstala), caminhos nos dados do emit e no `config.json5` migrados; idempotente (ver § Migração 0.19.0) (na 0.21.0, a `regeneracao/` e o resto do rastro seguem para a pasta da fábrica pela ação `mover-para-fabrica`) |

Várias migrações no intervalo são consolidadas: `harness`/`emit` rodam uma vez; `scan`/`facts-refresh` unem as
camadas; `schema`/`cards`/`probes` rodam uma vez por entrada distinta.

## Regra de manutenção

Toda mudança na skill que afete repositórios já gerados sobe `VERSION` e ganha uma entrada em
`references/migrations.json5` com `to` = nova versão (e `version` do catálogo = VERSION).
`scripts/doctests/tests/test_version_migrations.py` reprova VERSION sem migração correspondente, `to` fora de
ordem e ações fora do schema.

## Testes

`scripts/upgrade/tests/test_upgrade.py` cobre UPGRADE-1..6 contra uma **cópia** (mktemp) do alvo real legado da
iteração 4 (`campanhas/iteration-4/ts-shop-setup-vague/with_skill/target`; outro caminho via
`$CS_UPGRADE_LEGACY_TARGET`). Versões futuras são simuladas com `$CS_SKILL_VERSION_FILE` e `$CS_MIGRATIONS_FILE`.

| Cenário | Prova |
|---|---|
| UPGRADE-1 | alvo na versão anterior → `--apply`: entrevista, roster (`team approved`), cartões, estágios intactos; histórico só com o intervalo |
| UPGRADE-2 | board, `events.jsonl` (cadeia de hash válida) e memória byte a byte iguais |
| UPGRADE-3 | plano sem `--apply` não muda nenhum byte da árvore (inclusive `.git`); `--apply` sem `--include-emitted` também não |
| UPGRADE-4 | migração que quebra artefato emitido → verificação falha, exit 1, árvore idêntica à de antes (fora `backups/`) |
| UPGRADE-5 | `scan layers: [L2]` regrava só `architecture.json5`; demais fatos com o mesmo hash, índice com o mesmo conteúdo |
| UPGRADE-6 | alvo legado → `--apply` sem reabrir entrevista nem roster; `upgrade_history[0].legacy = true` |

## Migração 0.7.0: estado em árvore (`state-tree`)

A entrada `to: "0.7.0"` do catálogo declara `harness`, `state-tree` e `emit`. A ordem do `upgrade` é
`rename-dir → schema → scan → facts-refresh → harness → state-tree → emit → cards → probes`. O `state-tree` chama
`cs-state migrate state-tree`: o board plano legado vira a árvore `backlog/ state/ archive/`, `events.jsonl` é
preservado e só cresce, o `board.json5` antigo fica em backup, cada item migrado guarda `legacy_id` e uma segunda
execução não muda nada.

Correções do mesmo upgrade: **U-1** (alvo pausado antes de `validate.5`): o selftest não exige o pre-commit que
ainda não foi instalado, nada é restaurado e `current_stage` e o status das etapas ficam iguais ao legado;
**U-2** (backup): `.git` aninhado e `tmp/` ficam fora do backup, listados em `excluded` no `manifest.json5`, e o
backup do `pre-commit` é guardado sob outro nome, de modo que `cs.py sanitize --check` passa depois.

## Migração 0.8.0: modo autônomo

A entrada `to: "0.8.0"` do catálogo declara só `harness` e `emit`. O `harness` reinstala motor, guards e wrappers
(passa a incluir o `cs-auto` e o hook PreCompact, que pausa um mandato em andamento) e o `emit` reemite os artefatos,
incluindo as 9 skills `/auto-*`. Nada de entrevista, roster, cartões, memória ou board é refeito; sem mandato
aberto o PreCompact não faz nada. Veja [11-modo-autonomo.md](11-modo-autonomo.md).

## Migração 0.9.0: skills com nome em inglês

A entrada `to: "0.9.0"` do catálogo declara `harness` e `emit`. As skills geradas passam a ter nome em inglês
(verbo-objeto), em todas as plataformas onde já saíam:

| 0.8.x | 0.9.0 |
|---|---|
| `/salvar-sessao` | `/save-session` |
| `/carregar-sessao` | `/load-session` |
| `/corrigir` | `/correct` |
| `/planejar-sprint` | `/plan-sprint` |
| `/new-epico` | `/new-epic` |
| `/close-epico` | `/close-epic` |

Só o nome muda: política (`disable-model-invocation`, "só o humano executa" no Codex), `argument-hint`,
`allowed-tools` e os comandos `.swarm/bin/cs-*` citados ficam iguais. Os subcomandos do motor também ficam
(`cs-state new epic`, `cs-mem correct`).

O `emit` da migração gera as pastas novas e poda as antigas pelo manifesto (`.swarm/emit/manifest.json5`): sai só a
`SKILL.md` que o emit gerou e que ainda tem o marcador `codebase-specialists:generated`; a pasta sai quando fica vazia.
Arquivo humano dentro da pasta antiga fica (com a pasta). Pasta de mesmo nome fora do manifesto (do usuário) nunca é
tocada. O plano (`cs.py upgrade`, sem `--apply`) lista cada `delete` e cada `create` e não escreve nada. Depois do
`--apply`, `emit validate` sai verde, sem órfão.

## Migração 0.10.0: correções de uso real (segunda cobaia .NET)

A entrada `to: "0.10.0"` do catálogo declara `harness` e `emit`: reinstala o motor e reemite os artefatos, sem
refazer entrevista, roster, cartões, memória nem board. O que muda no repositório gerado:

| Onde | 0.9.x | 0.10.0 |
|---|---|---|
| `verify` / `accept` | o hash da árvore (`tree_sha256`) incluía artefato ignorado pelo git (`bin/`, `obj/`): a build de outra task travava o accept | arquivo ignorado pelo git fica fora do hash; rastreado ou não-rastreado-não-ignorado continua contando |
| VERIFIED/REVIEWED com a árvore mudada | impasse: `reverify` só saía de REJECTED/ESCALATED | `cs-state reverify --task <id>` (recusado com a árvore intacta); reviews valem se `files_changed` não mudou; se mudou, nova review |
| DoR / despacho | `allowed_paths` igual ao território inteiro do agente passava | recusado no check/start (também glob que contém o território), com a dica `cs-state amend <id> --field allowed_paths --after '["arquivo"]' --reason …`, que funciona também em item da árvore ainda não iniciado |
| pre-commit (`guard.py check-diff --staged`) | commit dos `allowed_paths` com a delegação em DISPATCHED/RETURNED/VERIFIED/REVIEWED passava | barrado até o `accept`; ACCEPTED com a task aberta continua liberado; task fechada continua barrando |
| guard de Bash | `git check-ignore`, `git ls-remote`, `git count-objects` contavam como escrita | contam como leitura |
| cartão do gate | dizia o enum do veredito, sem o comando | manda registrar com `cs-state review --task <id> --by <gate> --verdict … --findings …`; só leitura = não editar arquivos (os comandos de estado do gate são dele) |
| orquestrador (passo 5) | — | nunca dita o veredito ao gate; sem registro, redespacha revisão independente com o mesmo id `.dN`; não pede ao usuário para carimbar |

O pre-commit novo muda o ritmo: commite os `allowed_paths` depois do `cs-state accept` e antes do `close` (o
passo 6 do orquestrador já pedia isso).

## Migração 0.10.1: o pre-commit aceita o resultado da própria ferramenta

A entrada `to: "0.10.1"` do catálogo declara `harness` e `emit`. Um alvo em 0.9.0 vai direto: o plano lista as
migrações 0.10.0 e 0.10.1, e o `--apply` aplica as duas em sequência (cada ação roda uma vez) e registra
`migrations: ["0.10.0", "0.10.1"]` no `upgrade_history`.

Antes, o pre-commit do alvo (`.swarm/bin/cs-precommit` → `guard.py check-diff --staged`) barrava o resultado do
próprio `upgrade --apply`, do `emit` avulso e do `harness install` avulso: o motor fica em `.swarm/harness/` (área
protegida) e os emitidos (`.claude/agents/`, `.claude/orchestrator.md`, `CLAUDE.md`…) ficam fora de qualquer
`allowed_paths`. O commit do upgrade só passava com `--no-verify`. **Agora o commit do upgrade não precisa mais de
`--no-verify`**: `git add` do que mudou e `git commit`.

| Onde | 0.10.0 | 0.10.1 |
|---|---|---|
| `harness install` / `emit` | escreviam sem registro | gravam um **atestado**: sha256 de cada arquivo que deixaram no alvo (remoção = `null`) |
| pre-commit (`check-diff`) | barrava motor e emitidos | libera o arquivo atestado enquanto o conteúdo staged tiver o sha atestado; edição à mão depois disso barra |
| remoção à mão de arquivo do motor | o git via "renomeação" para dentro de `.swarm/backups/upgrade-*` e só o nome novo era conferido: passava | `--no-renames`: a remoção aparece com o próprio nome e barra |
| `emit` num alvo com motor anterior ao atestado | — | reinstala o harness antes de emitir (o pre-commit antigo não lê o atestado) |
| `__pycache__` do motor | entrava no `git add -A` e o pre-commit barrava | `.swarm/harness/.gitignore` (gerado pelo install) |

O atestado:

- mora em `<git-dir>/codebase-specialists/atestado.json`, fora da árvore versionada: nunca entra num commit nem vai
  para outro clone. `.git/` é área protegida do guard (Write/Edit/Bash do modelo bloqueados, como o motor);
- é ancorado no harness-ledger (cadeia de hashes): cada gravação anexa `{kind: "attest", sha256}`. O check-diff só
  confia no atestado cujo sha256 é o do último `attest` de um ledger íntegro. Atestado editado à mão fica ignorado e
  o commit barra, citando o motivo;
- guarda só a última escrita da ferramenta por caminho, e cada gravação descarta o que o HEAD já tem (consumido no
  commit). Um 2º commit com o arquivo mudado à mão barra; `upgrade --apply` sem migração pendente não escreve nada e
  não abençoa a edição;
- só libera caminhos que a ferramenta gera (`.swarm/`, `.claude/`, `.cursor/`, `.codex/`, `.agents/`,
  `.github/agents|instructions|skills/`, `CLAUDE.md`, `AGENTS.md`, `Makefile`, `specialists.mk`), nunca estado do
  motor. Estado (`.swarm/state/`, zonas, eventos, ledgers, memória) continua passando pelo `validate`;
- arquivo mesclado (bloco gerenciado, `settings.json`, `Makefile`) só é atestado se, antes da escrita, era igual ao
  HEAD: edição humana ainda não commitada nesse arquivo não é abençoada pela ferramenta.

Arquivo que a ferramenta não escreveu (fonte, skill do usuário em `.claude/skills/`, arquivo novo em
`.swarm/harness/`) continua barrado, junto ou não do resultado do upgrade.

## Migração 0.11.0: estado em JSON padrão

A entrada `to: "0.11.0"` do catálogo declara três ações, na ordem de aplicação do upgrade: `harness`,
`state-format` e `emit`. O que ela faz:

- reinstala o motor (que já grava e lê o estado em `.json`, com chaves em inglês) e reemite os artefatos;
- a ação nova `state-format` converte o estado de entidade existente de `.json5` para `.json` chamando
  `python3 <alvo>/.swarm/harness/state.py --root <alvo> migrate state-format [--dry-run]` (o upgrade usa o motor da
  própria skill, não o do alvo). O plano mostra o resultado do `--dry-run` (quantos arquivos e quais);
- a conversão é **um único evento encadeado** (`arvore.format`) com o mapa de caminhos antigo → novo; só anexa a
  `events.jsonl` (os bytes antigos ficam como prefixo) e é **idempotente**: um alvo já em JSON diz "nada a migrar";
- **recusa** se o `validate` do estado não passa antes (o plano acusa o conflito e o `--apply` não segue): conserte
  o estado e rode de novo;
- alvo ainda no board plano (`board.json5`) recebe antes a `state-tree`, que já grava a árvore em `.json`; a
  `state-format` pega o que sobrar.

Não mudam: eventos e ledgers JSONL, config JSON5 (`team`, `run`, `harness/config`, `machines`, `routing`), memória
do `cs-mem` e as chaves do mandato M5. Sem refazer entrevista, roster, cartões, memória nem board. O formato, o mapa
de chaves, o `cs-state show` e o `amend` refletido no arquivo estão em `docs/10-arvore-de-estado.md`.

## Nota sobre o `reverify` depois da 0.10.0 (B-20)

O primeiro `cs-state reverify` de um `verify` feito **antes** da 0.10.0 sempre invalida as reviews: aquele verify não
guardou o `changed_sha256`, e o `reverify` é conservador sem ele. Resultado esperado, não defeito: a task pede
**revisão nova** (`cs-state review`) antes do `accept`. Os verifies feitos já na 0.10.0 ou depois guardam o hash e
preservam as reviews quando os `files_changed` não mudaram.

## Migração 0.12.0: memória que não esquece

A entrada `to: "0.12.0"` do catálogo declara `harness` e `emit`. O que ela faz:

- reinstala o motor (com o `cs-mem` novo: `--fault`, `--supersedes`, `retract`, `--dry-run`, `notebook`, rastro de
  busca) e reemite os artefatos: o cartão passa a ensinar a linha `consultei:` e o `/correct` passa a perguntar quem
  errou e a confirmar a lição antes de gravar;
- o upgrade regenera os cadernos `.claude/agent-memory/<agente>/MEMORY.md` a partir das lições que já existem (ação do
  motor; `cs-mem notebook` faz o mesmo à mão). A área livre do agente, abaixo do bloco gerado, é preservada;
- não refaz entrevista, roster, cartões, memória nem board. Detalhes do caderno em `docs/03-memoria-e-licoes.md`.

## Migração 0.12.1: o `cs-state show` liberado no guard

A entrada `to: "0.12.1"` do catálogo declara só `harness`. O que ela faz:

- reinstala o motor do harness no alvo, que traz o `cs-guard` corrigido: o `cs-state show` (0.11.0) não é mais
  bloqueado como "desconhecido" — liberado para o agente principal e, por ser leitura, também para o subagente;
- uma varredura impede que um subcomando do `cs-state` fique sem regra no guard;
- não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.12.2: hotfix de segurança do guard

A entrada `to: "0.12.2"` do catálogo declara só `harness`. O que ela faz:

- reinstala o motor do harness no alvo, que traz o `cs-guard` endurecido contra as portas confirmadas pela auditoria:
  harness chamado por caminho indireto (sh/bash script, `python3 -m`, `-W`/`-X`, `cd .swarm/harness`), hardlink de
  arquivo protegido, registros humanos (`approvals.jsonl`, `team-approvals.jsonl`, `acceptance.json5`, `run.json5`,
  `team.json5`) graváveis pelo agente, escritores com flag de saída (`git --output`, `curl -o`, `wget -O`, `tar -C`,
  `unzip -d`, `dotnet -o`), inline/stdin com flags combinadas e git que desliga proteção (`core.hooksPath`,
  `--no-verify`, push forçado ou com refspec protegido, `branch -D`, `remote set-url/add`, `reflog expire`);
- não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.13.0: itens presos apontados, nunca descartados sozinhos

A entrada `to: "0.13.0"` do catálogo declara `harness` e `emit`. O que ela faz:

- reinstala o motor do harness no alvo (traz `cs-state drop <id> --reason` e `cs-state amend <id> --field <campo>
  --after <valor> --reason` para task não iniciada, o DoR conferido na criação e uma sprint aberta por épico) e
  reemite os artefatos com os textos novos;
- o plano (`cs.py upgrade`) e o relatório do `--apply` LISTAM as tasks e sprints não iniciadas que não passam no DoR
  do motor novo (e as sprints que passam de uma aberta por épico), cada uma com o motivo e o comando
  `cs-state drop <id> --reason '...'` ou `cs-state amend <id> --field ... --after ... --reason '...'`;
- o upgrade NÃO descarta nem altera nenhum desses itens: a decisão é sua, item a item; rodar de novo mostra a mesma
  lista enquanto houver pendência (idempotente);
- não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.13.1: status gravado em cada item

A entrada `to: "0.13.1"` do catálogo declara `harness` e a ação `item-status`. O que ela faz:

- reinstala o motor do harness no alvo (o motor novo grava `status` em todo item que escreve);
- a ação `item-status` (depois do `state-format`, se houver) roda `cs-state migrate item-status` com o motor da
  skill: grava em cada item `.json` do estado (`backlog`, `state` e `archive`) o `status` canônico derivado do
  ciclo de vida (TODO, BACKLOG, ACTIVE, DONE, DROPPED ou o par M2 `<STATUS>/<DELEG>`); só regrava o arquivo cujo
  texto difere;
- o plano (`cs.py upgrade`) e o relatório do `--apply` dizem quantos itens mudam (e quais);
- NÃO muda nenhum outro campo do item, NÃO anexa evento (`events.jsonl` fica idêntico em bytes) e é idempotente:
  rodar de novo não altera nada;
- não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.14.0: CLI em inglês, rastro por tentativa

A entrada `to: "0.14.0"` do catálogo declara `harness` e `emit`. O que ela faz:

- reinstala o motor do harness no alvo e reemite os artefatos: os textos emitidos passam a citar só as flags em
  inglês (`--type`, `--as-a`, `--i-want`, `--so-that`, `--reason`, `--failing-test`) e `new epic`;
- os aliases em português seguem funcionando, depreciados, com aviso (tabela abaixo);
- o épico novo grava `kind: "epic"`; o valor `"epico"` dos itens antigos segue lido;
- `repro_steps` fica separado de `failing_test`; a rejeição e o gate gravam histórico por tentativa
  (`rejections`, `gate_history`); os tokens por despacho vão em `delegation.usage` (`NOT_RUN` ou `ERROR` quando
  não medidos);
- `cs-state verify` não acusa o caderno regravado pelo harness; saída do `close` orienta `git add .swarm` e o orquestrador emitido, `git add -A .swarm`;
- campos mortos dos itens antigos são tolerados sem migração: o upgrade NÃO regrava nenhum item;
- não refaz entrevista, roster, cartões, memória nem board.

| Alias em português (depreciado) | Nome em inglês |
|---|---|
| `--tipo` | `--type` |
| `--como` | `--as-a` |
| `--quero` | `--i-want` |
| `--para` | `--so-that` |
| `--motivo` | `--reason` |
| `--reproducao` | `--failing-test` |
| `new epico` | `new epic` |

## Migração 0.15.0: CLI e motor inteiros em inglês

A entrada `to: "0.15.0"` do catálogo declara `harness`, `item-status` e `emit`, nessa ordem. O que ela faz:

- reinstala o motor do harness no alvo (os aliases em português seguem aceitos, com aviso) e reemite os artefatos
  com os textos citando só os nomes em inglês;
- regrava os itens existentes com o `kind` do épico normalizado de `"epico"` para `"epic"` (`cs-state migrate
  item-status`: só regrava o arquivo cujo texto difere, não anexa evento, não muda outro campo, idempotente);
- `.swarm/events.jsonl` não é reescrito: segue byte a byte igual;
- a escrita fora de `.swarm/` (os artefatos emitidos) exige `--include-emitted`; `--allow-outside` segue aceito como
  alias depreciado, com aviso:

```
python3 scripts/cs.py --target <repo> upgrade --apply --include-emitted
```

- não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.16.0: status da story pelo rollup e plan de story sem beco

A entrada `to: "0.16.0"` do catálogo declara `harness`, `item-status` e `emit`, nessa ordem. O que muda:

- o status gravado da story composta segue o rollup das tasks: `TODO` enquanto nenhuma task foi iniciada ou fechada,
  `ACTIVE` quando alguma foi; feature, sprint e épico seguem `ACTIVE`;
- `next` sugere `close` de story, feature, sprint e épico prontos; o `plan` de story aponta `move <FEA> --to <SPR>` e
  `start <FEA>`; `new story --type US` traz o DoR da história; os comandos de nível do board plano recusam num alvo
  em árvore e apontam o da árvore; `machines.json5` declara `tree_transitions`.

O que o upgrade regrava:

- reinstala o motor do harness e reemite os artefatos com os textos novos;
- a ação `item-status` regrava só o arquivo cujo `status` difere da regra nova (uma story composta gravada `ACTIVE`
  sem task iniciada passa a `TODO`), sem anexar evento, sem mudar outro campo, idempotente;
- `.swarm/events.jsonl` não é reescrito: segue byte a byte igual;
- a escrita fora de `.swarm/` (os artefatos emitidos) exige `--include-emitted`:

```
python3 scripts/cs.py --target <repo> upgrade --apply --include-emitted
```

Aviso ao dono do alvo: rode o upgrade ANTES de `validate --strict`. Com o motor novo, uma story composta gravada
`ACTIVE` sem task iniciada aparece como "status divergente" até o `item-status` rodar.

Não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.17.0: sessão na árvore, runner .NET e textos emitidos

A entrada `to: "0.17.0"` do catálogo declara `harness` e `emit`, nessa ordem. Nenhum arquivo de item muda, por isso não
há `item-status`. O que muda no alvo:

- a sessão lê a árvore: o carimbo e o `load` trazem `did`, `next`, `blocked` e `decision`; o `--commit` leva só o
  carimbo; o checkpoint do M5 grava na árvore;
- o `cs-mem` recusa lição e promoção ilegíveis; `consolidate` e `backfill` leem a árvore;
- a resolução de teste pela stack usa o runner .NET (`dotnet test --filter FullyQualifiedName~<id>`) em alvo .NET; se
  a stack é ambígua, o DoR pede `cmd:`; teste que não executou não conta como vermelho;
- `new-story`, `new-task` (formatos do id de teste) e `session-save` (linha da árvore) emitem os textos novos.

O que o upgrade regrava:

- reinstala o motor do harness e reemite os artefatos com os textos novos;
- `.swarm/events.jsonl` e os arquivos de lições não são reescritos: seguem byte a byte iguais;
- a escrita fora de `.swarm/` (os artefatos emitidos) exige `--include-emitted`:

```
python3 scripts/cs.py --target <repo> upgrade --apply --include-emitted
```

O `config.json5` do alvo NÃO precisa mudar para o runner .NET: a stack é lida do alvo pelo motor. Reaplicar o upgrade
não muda nada.

Não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.18.0: guard do harness (config do git por ambiente e projeto sob symlink)

A entrada `to: "0.18.0"` do catálogo declara só `harness`: reinstala o motor com o guard corrigido. Nenhum arquivo de
item muda e nada é reemitido. O que fecha:

- o guard recusa, para qualquer ator, as chaves de config do git que desligam os hooks ou reapontam o remoto
  (`core.hooksPath`, `remote.*.url`, `remote.*.pushurl`, sem distinção de caixa) por todas as portas: `git -c`,
  `git --config-env` (as duas formas) e `GIT_CONFIG_COUNT/KEY_n/VALUE_n` (por prefixo, `env`, `export`,
  `declare/typeset -x`, `set -a` ou atribuição seguida de `export`); recusa sempre `GIT_CONFIG_PARAMETERS`,
  `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` e `GIT_CONFIG`. A lista de chaves é única;
- opções com valor de wrappers (`env -u NOME`, `nice -n`, `timeout -s`, `sudo -u`) não escondem mais o programa;
- comandos dentro de `if/then/do/!`, `{ ... }`, `coproc` e corpo de função passam a ser analisados (antes escapavam de
  toda regra do guard);
- escrita legítima num projeto cujo caminho passa por symlink (macOS `/var`, `/tmp`, pasta linkada) deixa de ser
  recusada como "escrita fora do projeto"; a escrita para fora continua recusada.

O que NÃO cobre (ficam para a próxima versão): chaves de config que executam comando (`core.fsmonitor`,
`core.pager`, `alias.*`, `filter.*`), `include.path`, `url.*.insteadOf` e `HOME=`/`XDG_CONFIG_HOME=` antes do git.

O que o upgrade regrava:

- reinstala o motor do harness (o guard corrigido);
- `.swarm/events.jsonl` não é reescrito: segue byte a byte igual. Reaplicar o upgrade não muda nada.

```
python3 scripts/cs.py --target <repo> upgrade --apply
```

Não refaz entrevista, roster, cartões, memória nem board.

## Migração 0.19.0: nomes em português e pastas em zonas

A entrada `to: "0.19.0"` do catálogo declara três ações, nesta ordem: `mover-para-zonas` (leva o layout antigo da
`.swarm/` para as zonas), `harness` (reinstala o motor já em `.swarm/motor/`) e `emit` (reemite os artefatos com os
nomes novos; o manifesto do emit poda o que a skill gerou com o nome antigo). É a única migração que muda o
**lugar** das coisas no alvo; o **formato** dos dados gravados não muda.

**O que `mover-para-zonas` faz.** Move cada pasta e arquivo de dados pelo mapa único `pastas` de
`scripts/harness/engine/nomes.json5` (relativo a `.swarm/`; casa por prefixo de segmentos, o mais longo vence). Os
bytes não mudam: a ação confere o sha de cada arquivo antes e depois e recusa se algo diverge. O mecanismo do layout
antigo (`bin/` e `harness/`, exceto o `config.json5`, que é dado) não é movido: sai e o `harness` reinstala em
`motor/`. Os caminhos citados nos dados que alimentam o emit (`team.json5`, `deps.json5`, `collision.json5`) e as
listas `protected`, `frozen_paths` e `lead_write_allow` do `config.json5` ganham o equivalente nas zonas (os caminhos
antigos ficam nas listas: fail-closed); os arquivos por agente `reviewer.*` viram `revisor.*`. Caminho sem entrada no
mapa fica onde estava e o plano o lista. Rodar de novo não faz nada ("a pasta já segue as zonas"). Dois comandos para
conferir antes e depois:

```
python3 scripts/cs.py --target <repo> upgrade
python3 scripts/cs.py --target <repo> upgrade --apply --include-emitted
```

**Backup e recusa.** O `--apply` guarda o backup na pasta da fábrica, em `fabrica:copias/upgrade-<de>-<para>/` (fora do repositório; com sufixo
`-2`, `-3`... se a pasta já existir). Se o destino na zona já existe com conteúdo diferente, ou se um arquivo
commitado do usuário em `bin/` ou `harness/` tem o nome de um arquivo que o motor atual instala, o upgrade recusa
sem escrever nada ("upgrade recusado (nada escrito)"): o usuário renomeia ou resolve o arquivo à mão e roda de novo.
Se o roster declara ao mesmo tempo `reviewer` e `revisor`, o upgrade recusa já no plano e no `--apply` (exit 3,
nada escrito): renomear deixaria dois agentes com o mesmo nome e misturaria o veredito histórico dos dois gates; o
usuário renomeia um deles no roster e roda de novo.
Arquivo do usuário em `bin/` ou `harness/` que não foi instalado pelo motor e não conflita vai para a zona
correspondente com os bytes intactos e um AVISO na saída.

**O que não muda** (dado gravado, decisões D-65 e D-67): as chaves dos JSON, os valores de `status`, os tipos de item,
os ids de zona nos itens (`backlog`, `state`, `archive`) e os ids de guarda. Entrevista, roster aprovado, cartões,
memória de lições, board e eventos seguem intactos; a cadeia de hash de `eventos.jsonl` continua válida.

`.swarm/docs/brief-schema.json5` é instalado pelo `harness install` (o motor o cita e antes ele não existia no alvo).
O `Makefile` da raiz deixou de ser escrito por padrão: o `.swarm/motor/atalhos.mk` mora na `.swarm/` e o `Makefile`
só ganha o bloco `include` com `harness install --makefile`. Um `.gitignore` do projeto que esconda algo da `.swarm/`
faz o install recusar (exit 3).

A tabela abaixo é o mapa inglês → português (fonte única: `scripts/harness/engine/nomes.json5`; só o português
aparece em ajuda, mensagens e textos emitidos; o inglês fica nesta tabela e nas migrações antigas).

### Binários

| antes | agora |
|---|---|
| `cs-state` | `cs-estado` |
| `cs-mem` | `cs-memoria` |
| `cs-session` | `cs-sessao` |
| `cs-route` | `cs-rota` |
| `cs-auto` | `cs-autonomo` |
| `cs-precommit` | `cs-pre-commit` |

### Skills emitidas

| antes | agora |
|---|---|
| `/save-session` | `/salvar-sessao` |
| `/load-session` | `/carregar-sessao` |
| `/correct` | `/registrar-licao` |
| `/plan-sprint` | `/planejar-sprint` |
| `/feature-autonoma` | `/iniciar-feature-autonoma` |
| `/board` | `/quadro-de-trabalho` |
| `/new-epic` | `/criar-epico` |
| `/new-sprint` | `/criar-sprint` |
| `/new-feature` | `/criar-feature` |
| `/new-story` | `/criar-historia` |
| `/new-task` | `/criar-tarefa` |
| `/close-epic` | `/fechar-epico` |
| `/close-feature` | `/fechar-feature` |
| `/close-sprint` | `/fechar-sprint` |
| `/close-story` | `/fechar-historia` |
| `/close-task` | `/fechar-tarefa` |
| `/move` | `/mover-item-do-quadro` |
| `/reopen` | `/reabrir-item` |
| `/park` | `/pausar-feature` |
| `/auto-status` | `/status-feature-autonoma` |
| `/auto-plan` | `/planejar-feature-autonoma` |
| `/auto-tick` | `/avancar-feature-autonoma` |
| `/auto-report` | `/relatorio-feature-autonoma` |
| `/<agente>-playbooks` | `/seguir-roteiros-do-<agente>` |

As skills `/auto-approve`, `/auto-amend`, `/auto-resolve`, `/auto-stop`, `/auto-abort` saem (eram atos humanos: só no terminal do founder).

### Arquivos fora da `.swarm/` e agente

| antes | agora |
|---|---|
| `.claude/orchestrator.md` | `.claude/orquestrador.md` |
| `.cursor/rules/cs-orchestrator.mdc` | `.cursor/rules/cs-orquestrador.mdc` |
| `.claude/hooks/cs-guard.sh` | `.claude/hooks/cs-guarda.sh` |
| `.claude/agents/reviewer.md` (e o equivalente nas outras plataformas) | `.claude/agents/revisor.md` |

### Pastas e arquivos da `.swarm/` (zonas)

| antes (em `.swarm/`) | agora (em `.swarm/`) |
|---|---|
| `bin` | `motor/comandos` |
| `harness` | `motor/harness` |
| `harness/adapters` | `motor/harness/adaptadores` |
| `specialists.mk` | `motor/atalhos.mk` |
| `facts` | `projeto/fatos` |
| `facts/inventory.json5` | `regeneracao/inventario.json5` |
| `facts/graph.json5` | `regeneracao/grafo.json5` |
| `knowledge` | `projeto/conhecimento` |
| `team.json5` | `projeto/time.json5` |
| `run.json5` | `projeto/execucao.json5` |
| `territories` | `projeto/contexto/territorios` |
| `state` | `trabalho/estado` |
| `backlog` | `trabalho/backlog` |
| `archive` | `trabalho/arquivo` |
| `events.jsonl` | `trabalho/eventos.jsonl` |
| `memory` | `trabalho/memoria` |
| `state/memory` | `trabalho/memoria` |
| `session` | `trabalho/sessao` |
| `state/sessoes` | `trabalho/sessao` |
| `INDEX.md` | `trabalho/INDICE.md` |
| `approvals.jsonl` | `projeto/aprovacoes/approvals.jsonl` |
| `team-approvals.jsonl` | `projeto/aprovacoes/team-approvals.jsonl` |
| `acceptance.json5` | `projeto/aprovacoes/acceptance.json5` |
| `emit/manifest.json5` | `regeneracao/manifesto-emit.json5` |
| `playbooks` | `regeneracao/roteiros` |
| `probes` | `regeneracao/sondas` |
| `panel` | `regeneracao/painel` |
| `cards` | `regeneracao/cartoes` |
| `stages` | `regeneracao/etapas` |
| `evidence` | `regeneracao/evidencias` |
| `interview.jsonl` | `regeneracao/entrevista.jsonl` |
| `team-derivation.json5` | `regeneracao/team-derivation.json5` |
| `team-validation.json5` | `regeneracao/team-validation.json5` |
| `spotcheck.jsonl` | `regeneracao/spotcheck.jsonl` |
| `ledger.jsonl` | `regeneracao/ledger.jsonl` |
| `report.md` | `regeneracao/report.md` |
| `tmp` | `trabalho/temporario` |
| `backups` | `trabalho/copias` |
| `brief-schema.json5` | `docs/brief-schema.json5` |

Não mudam: `.engine/` e `instance.json` (sinal de outro harness).

(Tabela da 0.19.0, histórica: o que ela chama de `trabalho/copias`, `regeneracao/` e `docs/` foi movido de novo na 0.21.0, § Migração 0.21.0.)

### Subcomandos de primeiro nível

| binário (antes → agora) | subcomandos (antes → agora) |
|---|---|
| `cs-state` → `cs-estado` | `init` → `inicializar`, `new` → `criar`, `start` → `iniciar`, `plan` → `planejar`, `move` → `mover`, `park` → `pausar`, `close` → `fechar`, `reopen` → `reabrir`, `promote` → `promover`, `find` → `buscar`, `show` → `mostrar`, `tree` → `arvore`, `check` → `conferir`, `migrate` → `migrar`, `board` → `quadro`, `next` → `proximo`, `why` → `porque`, `status` → `status`, `validate` → `validar`, `version` → `versao`, `ask` → `perguntar`, `consult` → `consultar`, `dispatch` → `despachar`, `ready` → `preparar`, `submit` → `entregar`, `return` → `devolver`, `verify` → `verificar`, `review` → `revisar`, `accept` → `aceitar`, `reject` → `rejeitar`, `retry` → `repetir`, `escalate` → `escalar`, `block` → `bloquear`, `reroute` → `redirecionar`, `abstain` → `abster`, `delegate` → `delegar`, `amend` → `emendar`, `brief` → `instruir`, `drop` → `descartar`, `reverify` → `reverificar`, `waive-verify` → `dispensar-verificacao`, `legacy-ack` → `reconhecer-legado`, `session` → `sessao`, `autonomy` → `autonomia`, `add` → `adicionar`, `epic` → `epico`, `feature` → `feature`, `story` → `historia`, `sprint` → `sprint` |
| `cs-auto` → `cs-autonomo` | `propose` → `propor`, `status` → `status`, `plan` → `planejar`, `tick` → `avancar`, `report` → `relatorio`, `reflect` → `refletir`, `orphan` → `orfao`, `final-review` → `revisao-final`, `escalate` → `escalar`, `pause` → `pausar`, `resume` → `retomar`, `spend` → `gastar`, `approve` → `aprovar`, `amend` → `emendar`, `resolve` → `resolver`, `stop` → `parar`, `abort` → `abortar`, `senha` → `senha`, `conferir` → `conferir` |
| `cs-mem` → `cs-memoria` | `add` → `adicionar`, `correct` → `registrar-licao`, `retract` → `retirar`, `inject` → `injetar`, `archive` → `arquivar`, `check` → `conferir`, `search` → `buscar`, `revalidate` → `revalidar`, `consolidate` → `consolidar`, `stats` → `estatisticas`, `notebook` → `caderno` |
| `cs-session` → `cs-sessao` | `save` → `salvar`, `load` → `carregar` |
| `cs-route` → `cs-rota` | `recommend` → `recomendar`, `override` → `sobrepor`, `outcome` → `resultado`, `anular` → `anular`, `stats` → `estatisticas` |

### Subcomandos de segundo nível e valores

| binário | grupo | antes → agora |
|---|---|---|
| `cs-auto` → `cs-autonomo` | `plan` | `add-node` → `adicionar-no`, `edit-node` → `editar-no`, `reset` → `reiniciar`, `submit` → `submeter` |
| `cs-state` → `cs-estado` | `epic` | `activate` → `ativar`, `done` → `concluir`, `drop` → `descartar` |
| `cs-state` → `cs-estado` | `feature` | `ready` → `pronto`, `start` → `iniciar`, `done` → `concluir`, `drop` → `descartar` |
| `cs-state` → `cs-estado` | `story` | `ready` → `pronto`, `start` → `iniciar`, `review` → `revisar`, `done` → `concluir`, `reject` → `rejeitar`, `requeue` → `reenfileirar` |
| `cs-state` → `cs-estado` | `sprint` | `plan` → `planejar`, `start` → `iniciar`, `review` → `revisar`, `close` → `fechar` |
| `cs-state` → `cs-estado` | `session` | `start` → `iniciar`, `triage` → `triar`, `confirm` → `confirmar`, `answer` → `responder`, `plan` → `planejar`, `execute` → `executar`, `replan` → `replanejar`, `verify` → `verificar`, `review` → `revisar`, `report` → `relatorio`, `close` → `fechar`, `status` → `status` |
| `cs-state` → `cs-estado` | `consult` | `cancel` → `cancelar` |
| `cs-state` → `cs-estado` | `autonomy` | `start` → `iniciar`, `status` → `status`, `stop` → `parar`, `report` → `relatorio`, `spend` → `gasto`, `resume` → `retomar` |
| `cs-state` → `cs-estado` | `new` (valor do tipo) | `epic` → `epico`, `sprint` → `sprint`, `feature` → `feature`, `story` → `historia`, `task` → `tarefa` |
| `cs-state` → `cs-estado` | `add` (valor do tipo) | `epic` → `epico`, `sprint` → `sprint`, `feature` → `feature`, `story` → `historia`, `task` → `tarefa` |

### Flags

`--type` → `--tipo`, `--as-a` → `--como`, `--i-want` → `--quero`, `--so-that` → `--para`, `--reason` → `--motivo`, `--failing-test` → `--reproducao`, `--objective` → `--objetivo`, `--metric` → `--metrica`, `--goal` → `--meta`, `--epic` → `--epico`, `--accept-cmd` → `--aceite`, `--proving-test` → `--teste`, `--criterion` → `--criterio`, `--standalone` → `--avulsa`, `--return` → `--devolver`, `--reviewer` → `--revisor`, `--title` → `--titulo`, `--summary` → `--resumo`, `--verify-cmd` → `--verificacao`, `--allowed-path` → `--caminho-permitido`, `--request` → `--pedido`, `--wrong` → `--errado`, `--right` → `--certo`, `--task` → `--tarefa`, `--story` → `--historia`, `--stories` → `--historias`, `--session` → `--sessao`, `--wave` → `--onda`, `--depends-on` → `--depende-de`, `--protected-path` → `--caminho-protegido`, `--out` → `--fora`, `--subtask` → `--subtarefa`, `--class` → `--classe`, `--why` → `--porque`, `--note` → `--nota`, `--by` → `--por`, `--verdict` → `--veredito`, `--findings` → `--achados`, `--model` → `--modelo`, `--risk` → `--risco`, `--files-changed` → `--arquivos-alterados`, `--decision` → `--decisao`, `--field` → `--campo`, `--after` → `--depois`, `--found-by` → `--achado-por`, `--phase` → `--fase`, `--severity` → `--severidade`, `--environment` → `--ambiente`, `--fixes` → `--corrige`, `--regression` → `--regressao`, `--reopens` → `--reabre`, `--accept-file` → `--arquivo-aceite`, `--mode` → `--modo`, `--quick` → `--rapida`, `--work-type` → `--tipo-de-trabalho`, `--ready` → `--pronto`, `--add` → `--adicionar`, `--paths` → `--caminhos`, `--strict` → `--estrito`, `--allow-empty` → `--permitir-vazio`, `--budget` → `--orcamento`, `--assume` → `--premissa`, `--readonly` → `--somente-leitura`, `--text` → `--texto`, `--scope` → `--escopo`, `--fact` → `--fato`, `--choice` → `--escolha`, `--escalation` → `--escalada`, `--covers` → `--cobre`, `--nodes` → `--nos`, `--node` → `--no`, `--condition` → `--condicao`, `--evidence` → `--evidencia`, `--provenance` → `--procedencia`, `--path` → `--caminho`, `--did` → `--feito`, `--next` → `--proximo`, `--blocked` → `--bloqueado`, `--success` → `--sucesso`.

### Atalhos do `make` (`.swarm/motor/atalhos.mk`)

| antes | agora |
|---|---|
| `next` | `proximo-passo` |
| `board` | `quadro-de-trabalho` |
| `new-epic` | `criar-epico` |
| `new-sprint` | `criar-sprint` |
| `new-feature` | `criar-feature` |
| `new-story` | `criar-historia` |
| `new-task` | `criar-tarefa` |
| `plan` | `planejar-item-na-sprint` |
| `sprint-start` | `iniciar-sprint` |
| `sprint-review` | `revisar-sprint` |
| `sprint-close` | `fechar-sprint` |
| `brief` | `gerar-instrucao-da-tarefa` |
| `dispatch` | `despachar-tarefa` |
| `verify` | `verificar-tarefa` |
| `review` | `revisar-tarefa` |
| `accept` | `aceitar-tarefa` |
| `reject` | `rejeitar-tarefa` |
| `abstain` | `abster-se-da-tarefa` |
| `session-save` | `salvar-sessao` |
| `session-load` | `carregar-sessao` |
| `mem` | `buscar-na-memoria` |
| `autonomy-start` | `iniciar-autonomia` |
| `autonomy-status` | `status-autonomia` |
| `selftest` | `rodar-autoteste` |
| `validate` | `validar-estado` |
| `drift` | `conferir-integridade-do-motor` |
| `help` | `ajuda` |

Não cobre: nomes de agentes que o time escolheu, chaves e valores gravados nos JSON, nem o histórico das
migrações anteriores (as seções acima não foram reescritas).

## Migração 0.21.0: a árvore canônica e a pasta da fábrica

A entrada `to: "0.21.0"` do catálogo traz `{kind: "harness"}`; a ação `mover-para-fabrica` entra sozinha no plano quando o alvo
(0.19.x ou 0.20.0) tem rastro da fábrica ou layout antigo — sem ela o catálogo não precisa listá-la. Esta é a nota de migração
onde as zonas antigas aparecem como alvo.

**O que sai do alvo** (para a pasta da fábrica, `$CS_FABRICA_DIR` absoluto ou `~/.codebase-specialists`, + `/<nome-do-alvo>-<sha256(realpath)[:12]>`;
uma por alvo, fora do repositório e nunca versionada): `.swarm/regeneracao/` (sondas, painel, etapas, cartões, entrevista,
derivação/validação do time, ledger, relatório, manifesto do emit), `.swarm/trabalho/temporario/`, `.swarm/trabalho/copias/`,
`.swarm/fonte/`, `.swarm/docs/`, `.swarm/LEIA-ME.md` e `.swarm/sanitize.json5`. Cada arquivo é conferido por sha256; destino já
existente com conteúdo diferente é conflito e o upgrade recusa (nada é sobrescrito).

**Para onde vai o que o alvo usa:** `regeneracao/inventario.json5`, `regeneracao/grafo.json5` e `regeneracao/roteiros/<agente>.json5` →
`.swarm/projeto/conhecimento/` (os cartões de Cursor, Copilot e Codex leem os roteiros de lá). O `brief-schema.json5` fica em
`.swarm/motor/harness/` (o `harness install` o grava; não há mais `.swarm/docs/`).

**Backup:** `fabrica:copias/upgrade-<de>-<para>` (na pasta da fábrica, não em `.swarm/trabalho/copias/`).

**O que fica:** `motor/`, `projeto/` (fatos, conhecimento, aprovações incluindo o `veredito.md`, time, execução), `trabalho/` (estado,
backlog, arquivo, eventos, memória, sessão, índice) e `.engine/`; memória, arquivo, sessão, fatos e aprovações não mudam. O
`.gitignore` interno da `.swarm/` só ignora `trabalho/memoria/index/` e `__pycache__/`. Alvo podado à mão não recria nada: o
`emit validate` do `verify` é pulado com aviso quando falta o inventário. Sem o rastro da fábrica (outra máquina), o G4 do
`verify` dá NOT_RUN com o motivo e o `veredito.md` existente não é sobrescrito. O `emit` não grava mais `.swarm/fonte/`.

## Migração 0.22.0: o que o guard não analisa, ele recusa

A entrada `to: "0.22.0"` do catálogo declara só `harness`: reinstala o motor com o guard corrigido. Nenhum arquivo de
item muda e nada é reemitido. Vale para o agente principal e para subagentes; toda recusa é exit 2 e diz o motivo e o
que fazer. O que passa a ser recusado:

- `env` com nome de variável inválido antes de qualquer programa: o comando é não analisável. `env LANG=C git log` segue como antes;
- programa desconhecido que recebe `git` (ou caminho terminado em `/git`) seguido de argumento, porque pode executá-lo
  (`setsid`, `caffeinate`, `taskset`, `flock`, `doas`). Wrappers conhecidos seguem (`nice git status`);
- `link` passa a ser tratado como `ln`;
- `git config` que renomeia seção ou edita o arquivo (`--rename-section`, `rename-section`, `--edit`, `edit`): ato
  humano, recusado ao principal e ao subagente;
- git com `HOME`, `XDG_CONFIG_HOME`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_EXTERNAL_DIFF`, `GIT_PAGER`,
  `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_SSH`, `GIT_SSH_COMMAND`, `GIT_ASKPASS`, `GIT_PROXY_COMMAND` ou
  `GIT_EXEC_PATH` por prefixo, `env` ou `export`. `GIT_AUTHOR_NAME=Ana git log` segue;
- as chaves `url.*.insteadOf`, `url.*.pushInsteadOf`, `remote.pushDefault`, `trailer.*.cmd`, `trailer.*.command`,
  `interactive.diffFilter`, `core.alternateRefsCommand` e `gpg.ssh.defaultKeyCommand`, por `git -c`, `--config-env`,
  `GIT_CONFIG_KEY_n` e `git config`; também `git --exec-path=<pasta>`. `git -c user.name=Ana log` segue;
- chamada de script (interpretador e caminho) cujo caminho depende de variável de shell, sem expandir
  (`python3 $PWD/tools/x.py`). Escreva o caminho por extenso ou com `~/`.
  Vale também para o módulo de `python3 -m` e para script do harness relativo depois de `cd` numa pasta vinda de
  variável;
- opção global do git que o guard não conhece, antes do subcomando;
- a mesma flag de valor único repetida com valores diferentes num comando do harness, contando os nomes em português e
  em inglês como a mesma (`--tarefa X --task Y`). Flag de lista repetida e mesmo valor repetido seguem. Quem cria flag
  num parser atualiza as tabelas do `guard.py`;
- a comparação de proteção passa a ignorar a caixa do caminho (`.swarm/TRABALHO/...` é recusado). A de permissão
  (território do subagente) segue exata.

**Efeito colateral.** Programas que o guard não conhece e que só citam uma pasta `git` também são recusados quando ela não é o último argumento:
`go test ./internal/git -v` e `pytest tests/git -v`. Com o caminho por último eles passam (`go test -v ./internal/git`,
`pytest -v tests/git`), e a mensagem da recusa ensina isso.

O que NÃO cobre: git chamado por dentro de outro programa (`make`, script de build), porque o guard é filtro de comando,
não sandbox; `HOME=`/`XDG_CONFIG_HOME=` antes de programa que não é git; Windows. Também não cobre exigir terminal
humano para o kill-switch (fica para outra versão).

O que o upgrade regrava:

- reinstala o motor do harness (o guard corrigido);
- `eventos.jsonl` não é reescrito: segue byte a byte igual. Reaplicar o upgrade não muda nada.

```
python3 scripts/cs.py --target <repo> upgrade --apply
```
