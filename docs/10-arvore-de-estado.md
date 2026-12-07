# Estado como árvore de pastas (0.7.0)

Resumo para humanos do que a campanha iter10 entregou; o passo a passo de uso está no `MODO-DE-USO.md`.

- **Árvore**: épico → sprint → feature → task, em `.swarm/trabalho/backlog/` (não começou), `.swarm/trabalho/estado/` (em execução) e
  `.swarm/trabalho/arquivo/` (fechado, mesma árvore). `.swarm/trabalho/eventos.jsonl` e `.swarm/trabalho/INDICE.md` (gerado) ficam em `trabalho/`; os ids de zona gravados nos itens (`backlog`, `state`, `archive`) não mudaram. Só o `cs-estado`
  escreve nas zonas; o guard bloqueia o modelo e `cs-estado validar` pega edição à mão e órfãos.
- **Stories**: 1 agente = task tipada; 2 ou mais = story composta (pasta + uma task por agente); `promote` converte.
- **Status da story composta**: o `status` gravado em `state/` vem das tasks dela: `TODO` ("a fazer") enquanto nenhuma
  task foi iniciada nem fechada; `ACTIVE` ("ativo") assim que uma task inicia (M2) ou fecha. Em `backlog/` segue
  `BACKLOG`; em `archive/`, `DONE` ou `DROPPED`. Feature, sprint e épico seguem `ACTIVE` em `state/` (não têm rollup).
  A story simples (um agente) é uma task.
- **Fechar o que está pronto**: `cs-estado proximo` sugere `cs-estado fechar <id> --resumo "entregue"` para story, feature,
  sprint ou épico sem filho aberto (contêiner vazio não é sugerido).
- **Planejar uma story**: `cs-estado planejar <story> --sprint SPR-nnn` vincula por referência e não move a story. Com a feature no backlog, o passo real é `cs-estado mover FEA-nnn --to SPR-nnn` e depois `cs-estado iniciar FEA-nnn` (se a sprint ainda está no backlog, antes `cs-estado iniciar SPR-nnn`); se a feature já está em outra sprint, o motor aponta o conflito: replanejar a story ou mover a feature. O `start` de uma task
  dessa story recusa e cita o mesmo passo.
- **Tipos e DoR** (`cs-estado conferir <id>`): US (como/quero/para + critério), BUG (teste de reprodução que falha),
  FIX (`--corrige` + `--teste`), CHORE (`--motivo` + `--verificacao`). `criar historia --tipo US` sem critério ou sem
  `--como`/`--quero`/`--para` recusa (exit 1, nada é criado) com as linhas `US sem …`. O test-id de `--reproducao`/`--teste`
  tem de executar: pytest `tests/test_x.py::test_total`, unittest pontilhado, .NET pontilhado (só em alvo .NET) `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` ou `cmd:<comando>`.
- **Board plano num alvo em árvore**: `epic|feature|story|sprint <transição>` recusam (exit 1) e apontam o comando da
  árvore. As transições da árvore (7 comandos × 5 níveis, com `from`, `to` e `guards`) estão declaradas em
  `scripts/harness/machines.json5`, na chave `tree_transitions`; as guardas seguem no código.
- **Regras**: uma feature ativa por vez; tasks que colidem em arquivo ficam em ondas (`wave`) diferentes.
- **Subcomandos**: criar, iniciar, planejar, mover, pausar, promover, fechar, reabrir, feature descartar, buscar, arvore, quadro, validar,
  conferir, migrar state-tree. `--dry-run` nos que mudam estado; `--json` em `arvore` e `quadro`.
- **Sessão**: `cs-sessao salvar` grava o carimbo de 8 blocos; `salvar --check` o valida. Na árvore, `--feito`/`--proximo`/`--bloqueado`/`--decisao` ficam no carimbo (fora dos 8 blocos) e o `cs-sessao carregar` os mostra antes dos blocos.
- **Skills (14)**: `/quadro-de-trabalho` e `/criar-*` o modelo chama sozinho; `/fechar-*`, `/reabrir-item`, `/pausar-feature`, `/mover-item-do-quadro` só o humano.
- **Upgrade**: migração `state-tree` automática; correções U-1 (alvo pausado) e U-2 (backup sem `.git`/`tmp`).

## Formato do estado em JSON (0.11.0)

Desde a 0.11.0 o estado de entidade é **JSON padrão** (`.json`), não mais JSON5 (`.json5`):

- **O que muda de formato**: os itens da árvore (`epico.json`, `sprint.json`, `feature.json`, `story.json` e as
  tasks), os carimbos de sessão (`.swarm/trabalho/sessao/*.json`) e a projeção/visões do motor em
  `.swarm/.engine/` (`projection.json`, `autonomy.json`, `selftest.json`, `autonomy-report.json`).
- **Bytes determinísticos**: `indent=2`, um item de lista por linha, sem comentários; o `_generated_by` é um campo
  do próprio JSON. Só o `cs-estado` (e o `cs-sessao salvar`) escreve; edição à mão continua barrada pelo guard e
  pelo `cs-estado validar`.
- **Chaves em inglês, na ordem de leitura**: `id, kind, type, title, agent, allowed_paths, protected_paths, as_a,
  i_want, so_that, acceptance_criteria, verify_cmd, status, wave, route, created_at, created_by, started_at, closed,
  m2, aliases, path, parent`; o resto em ordem alfabética e o `history` por último.
- **O campo `status`** (0.13.1): todo item grava o próprio estado canônico (vocabulário D-37): `TODO`, `BACKLOG`,
  `ACTIVE`, `DONE`, `DROPPED` e, para o par M2, `<STATUS>/<DELEG>`. É derivado do ciclo de vida (zona, início,
  fechamento, descarte) e regravado pelo `cs-estado` a cada mudança; um item antigo ganha o campo pelo
  `cs-estado migrar item-status` (o upgrade da 0.13.1 roda). A exibição (`cs-estado arvore`, `show`, board) segue em
  português.
- **O mapa de chaves** (antigo → novo), por caminho — a mesma palavra pode ter outro destino em outro nível:

| Onde | Antes (pt) | Agora (en) |
|---|---|---|
| item | `tipo`, `como`, `quero`, `para` | `type`, `as_a`, `i_want`, `so_that` |
| item | `criterios` (`teste` dentro) | `acceptance_criteria` (`test` dentro) |
| item | `teste`, `reproducao`, `motivo`, `aceite` | `proving_test`, `failing_test`, `reason`, `acceptance_cmd` |
| item | `epico`, `objetivo`, `metrica`, `meta` | `epic`, `objective`, `metric`, `goal` |
| item | `reaberta`, `reaberturas` | `reopened`, `reopenings` |
| item | `historico` (`acao`, `de`, `para` dentro) | `history` (`action`, `from`, `to` dentro) |
| item `closed` | `entregue`, `devolvido`, `metricas`, `origem` | `delivered`, `returned`, `metrics`, `origin` |
| `closed.metricas` | `tentativas`, `status_m2` | `attempts`, `m2_status` |
| carimbo de sessão | `blocos` (`titulo`, `linhas` dentro) | `blocks` (`title`, `lines` dentro) |

  `para` é `so_that` na story e `to` no `history`: por isso o mapa é por caminho, não por palavra. A leitura aceita
  os dois idiomas e os dois formatos; um `.json` com chave em português é edição à mão e o `validate` o aponta, e um
  `.json5` ao lado do `.json` do mesmo item é órfão do formato anterior.
- **Não mudam** (continuam como estavam): os logs JSONL canônicos (`.swarm/trabalho/eventos.jsonl`, harness-ledger, aprovações,
  `model-router.jsonl`), a config JSON5 (`team`, `run`, `harness/config`, `machines`, `routing`, `migrations`), a
  memória do `cs-memoria` e as chaves do mandato M5 (em português).

### `kind: epic` e `repro_steps` (0.14.0)

- O épico novo grava `kind: "epic"` (era `"epico"`); a leitura aceita os dois, sem migração dos itens antigos.
- `repro_steps` (passos para reproduzir) é um campo próprio do bug, separado de `failing_test` (o teste que falha);
  `cs-estado mostrar` imprime os dois.
- O histórico por tentativa fica em `rejections` e `gate_history`; os tokens do despacho, em `delegation.usage`.

### `cs-estado mostrar` e o `amend` refletido

- `cs-estado mostrar <id>` (o id ou um id anterior) imprime a task em Markdown, **só leitura**: tipo, estado e zona,
  agente, pai, arquivo, `allowed_paths`, verificação, aceite, como/quero/para, critérios e histórico.
- `cs-estado emendar` numa task **já iniciada** regrava, no MESMO evento, o arquivo da task (campos `acceptance_criteria`,
  `allowed_paths`, `verify_cmd`, `title`) e acrescenta ao `history` do item `action: "amend"` com `before`, `after` e
  `reason`. Campo que não é espelhável, ou emenda que não muda nada, deixa o arquivo como está. Em task ainda não
  iniciada a emenda (`allowed_paths` e `acceptance_criteria`) já valia no item da árvore.

### Migrar um alvo existente

`python3 <alvo>/.swarm/motor/harness/state.py --root <alvo> migrate state-format [--dry-run]` (ou `cs-estado migrar
state-format`; o `upgrade --apply` chama o motor da skill):

- converte todo `.json5` de estado (itens, carimbos de sessão, `.engine`) em `.json` por **UM evento encadeado**
  novo (`arvore.format`), com o mapa de caminhos antigo → novo; os eventos antigos não são reescritos;
- **recusa** (exit 1) se `cs-estado validar` não passa antes: conserte o estado e rode de novo;
- **idempotente**: sem `.json5` de estado, diz "nada a migrar" e não grava evento;
- `--dry-run` lista os arquivos e não escreve nada.
