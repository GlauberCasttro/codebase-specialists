# Oráculo iter28 (0.16.0) — ciclo de vida de story/feature/épico no modo árvore (B-79 + B-83 c)

Exercita a skill num alvo REAL em modo árvore: fixture do emit + `cs.py init --platforms claude-code` +
`harness install --include-emitted` + `emit --include-emitted` + `cs-state init`. Comandos pelo bin do PRÓPRIO alvo
(`.swarm/harness/state.py --root <alvo>` = cs-state) e pelo `scripts/cs.py` da skill sob teste (`upgrade`). O que se
mede é o que a CLI imprime e o que fica no ARQUIVO `.json` do item (`status`, zona pela pasta); nenhum nome interno
do produto é importado no processo do teste.

Skill sob teste: `$CS_SKILL_DIR`, senão a raiz deste projeto. Skill 0.15.0 REAL: `$CS_OLD_SKILL_DIR` ou
`git archive 362f3c7` (iter27 entregue; o produto não mudou até 3c67a3b) extraído num temporário, VERSION conferida
= 0.15.0. Temporários: `$CS_ORACLE_TMP`, senão o TMPDIR do sistema (apagados no fim; `CS_ORACLE_KEEP=1` os mantém).
Env dos subprocessos limpo de `CS_*`, `CLAUDE_PROJECT_DIR`, `GIT_DIR/WORK_TREE/INDEX_FILE`;
`PYTHONDONTWRITEBYTECODE=1`. Sem rede, sem sleep, sem data absoluta. Versão sempre RELATIVA (> 0.15.0).
Python 3.9+ (só stdlib). Rodar: `cd campanhas/iter28/oraculo && python3 -m unittest -v test_iter28` (≈ 90 s).

D = defeito (falha no HEAD por ASSERÇÃO, nunca ERROR, pelo motivo do CA). R = controle (passa no HEAD; trava o que
não pode mudar e prova que a sonda mede — anti-vácuo). Todo D tem pelo menos um R na mesma classe.

## Fixtures (pessoa = Ana; flags en)

- **base vazia**: alvo gerado pela skill sob teste, árvore iniciada. Cada cenário trabalha num clone (copytree).
- **composta em state/** (CA-01/02/04): EPC (iniciado) › SPR (iniciada, `--epic`) › FEA (`--sprint`, aceite
  `accept.test_ac_1`, vermelho até `src/billing/discount.py` ter `OK`) › US composta (`--agents dev-billing
  --agents dev-web`, história e critério completos), criada no backlog e levada a state/ pelo `start FEA`.
  As 2 tasks nascem com o território inteiro; quando o teste precisa iniciar uma, estreita antes
  (`cs-state amend <task> --field allowed_paths --after '["src/billing/coupons.py"]' --reason …`).
- **story planejada** (CA-03, F3): SPR iniciada; FEA no backlog SEM sprint (aceite `tests.test_red`); US composta na
  FEA; `cs-state plan US --sprint SPR`.
- **board plano** (CA-04 controle): fixture dos testes do harness da skill 0.15.0 (`make_repo(with_state=True)`),
  clonada duas vezes; a mesma `FLAT_SEQ` roda com o `scripts/harness/engine/state.py` de cada skill.
- **alvo 0.15.0** (CA-07): alvo gerado e trabalhado pela skill 0.15.0 REAL (composta em state/, 0 task iniciada),
  commitado; depois `cs.py upgrade --apply --include-emitted` pela skill sob teste, e de novo (idempotência).

## CA-01 — status da story pelo rollup das tasks (`TestCA01`)

- D `test_ca01_story_sem_task_iniciada_e_TODO_a_fazer`: composta em state/ com 0 de 2 tasks iniciadas → arquivo
  `status: "TODO"`, `cs-state tree --json` = `"a fazer"`, `validate --strict` RC 0. HEAD: `'ACTIVE' != 'TODO'`
  (`tree.py:1425-1426`, F1).
- R `…com_task_iniciada_e_ACTIVE_sem_evento_da_story`: estreita e inicia a task 01 → story `ACTIVE`/"ativo";
  nenhum evento novo com `entity` = id da story (a regravação é só do arquivo); `validate --strict` RC 0.
- R `…com_task_fechada_e_ACTIVE`: uma task descartada (`drop`, nunca iniciada), a outra TODO → story `ACTIVE`.
- R `…backlog_e_archive`: story no backlog = `BACKLOG`; fechada = `DONE` em archive/.
- R `…feature_sprint_epico_seguem_ACTIVE` (decisão 4; oráculo iter25 `:406-408`): EPC/SPR/FEA `ACTIVE` sem task
  iniciada; vocabulário gravado só com os 5 códigos (+ `<M2>/<despacho>`).

## CA-02 — o `next` sugere fechar o que está pronto (`TestCA02`)

Sonda: linha do `cs-state next` com `cs-state close <id> --summary …` (dentro ou fora de crase). "Seguir" = rodar o
comando sugerido como está; se o resumo for placeholder (`<…>`, `…`, `...`), roda com um resumo real.
Escada: composta em state/ → `drop` das 2 tasks → close US → (aceite verde) close FEA → close SPR → close EPC.

- D `test_ca02_story_pronta_sugere_close`: story sem task aberta → linha de close da US e ela sai 0 (archive/).
  HEAD: nenhuma sugestão (`session.py:351-352`, F4).
- D `test_ca02_sprint_pronta_sugere_close`: sprint sem filho aberto → close da SPR sugerido e sai 0. HEAD: `{}`.
- D `test_ca02_epico_pronto_sugere_close`: épico sem sprint aberta → close do EPC sugerido e sai 0. HEAD: `{}`.
- R `…controle_feature_pronta_ja_sugere_close` (anti-vácuo da sonda): a feature sem filho aberto JÁ tem a linha
  hoje (`session.py:364-365`) e ela sai 0; calibração do parser: saída vazia → `{}`; linha boa conhecida → id.
- R `…controle_nada_sugerido_com_filho_aberto`: com task aberta, nenhum close de US/FEA/SPR/EPC; sprint com story
  planejada aberta não é sugerida (edge case).

## CA-03 — sem beco sem saída no plan de story (`TestCA03`)

- D `test_ca03_next_nomeia_move_e_start_da_feature`: o `next` contém `cs-state move FEA-001 --to SPR-001` e
  `cs-state start FEA-001`. HEAD: só "planejada … inicie cada task da story" (`tree.py:1993-2002`).
- D `test_ca03_next_nao_manda_iniciar_task_recusada`: nenhuma linha que cita a US manda "inicie cada task" ou
  `cs-state start US-001/…`; todo `cs-state start <task da US>` sugerido não recusa por zona no `--dry-run`
  (`backlog|planeje`). O `start FEA` não entra nessa conferência: antes do `move` ele recusa por desenho.
- D `test_ca03_recusa_do_start_da_task_cita_o_passo`: `start US-001/01` sai 1, não grava, e cita os dois comandos.
  HEAD: cita `plan US-001/01 --sprint` (`tree.py:889`), que já foi feito.
- D `test_ca03_seguir_a_dica_inicia_a_task`: pega o `move` e o `start` da saída do `next`, roda-os e inicia a task
  (estreitada antes): RC 0, ou recusa só por DoR (`DoR` na mensagem, sem `backlog|planeje`). HEAD: o `next` não
  traz os comandos.
- R `…controle_caminho_real_funciona_hoje`: `move FEA --to SPR` + `start FEA` + `start` da task (estreitada) saem 0
  no HEAD; calibração das regex (texto bom casa; vazio e `start FEA-001/01` não casam).

## CA-04 — comando do board plano num alvo em árvore aponta o da árvore (`TestCA04`)

Num alvo em árvore com EPC/SPR/FEA/US em state/, cada transição roda com `--id <id que existe>` (e `--reason`
quando o board plano exige). Por transição: RC 1, sem "inexistente", cita o comando da árvore, nada gravado
(snapshot do alvo inteiro fora de `.git`).

Comando da árvore exigido (o CA não nomeia o par; o oráculo fixa o mínimo):

| transição do board plano | a recusa cita |
|---|---|
| `epic activate`, `feature start`, `story start`, `sprint start` | `cs-state start` |
| `epic done`, `feature done`, `story done`, `sprint close` | `cs-state close` |
| `epic drop`, `feature ready`, `story ready|review|reject|requeue`, `sprint review` | qualquer um de `cs-state new|start|close|park|drop|reopen|move|plan|check|show|feature drop` |

- D `test_ca04_epic_…`, `…feature_ready_start_done…`, `…story_6_transicoes…`, `…sprint_start_review_close…`.
  HEAD: RC 1 com "X inexistente" (`state.py:107-118` → `cmds.level_transition`, F5).
- R `…controle_sprint_plan_ja_desvia` (anti-vácuo): `sprint plan` em árvore já recusa citando `new sprint` e
  `plan`, sem gravar (`state.py:516-519`).
- R `…controle_feature_drop_segue_comando_da_arvore`: `feature drop --id FEA --reason …` em árvore sai 0 e leva a
  feature a archive/ como DROPPED (D-0-12; oráculo iter10 `test_estado_arvore.py:1083`).
- R `…controle_board_plano_segue_como_hoje`: no board plano, a `FLAT_SEQ` (as 16 transições + `sprint plan`) dá o
  MESMO RC e a mesma saída (timestamps, hex e caminhos normalizados) na skill sob teste e na 0.15.0; na 0.15.0, 12
  delas saem 0 (as outras 4 recusam por guarda), e nenhuma saída cita a árvore.

**Divergência medida com a FEATURE.md (para o tech-lead):** a lista do CA-04 inclui `feature drop`, mas num alvo em
árvore ele JÁ é o comando da árvore (`state.py:510`, D-0-12) e sai 0 — não responde "inexistente". As que respondem
"inexistente" são **15**, não 16 (métrica "16 → 0" = 15 → 0). Recusar `feature drop` quebraria o oráculo iter10. O
oráculo trata `feature drop` como controle R.

## CA-05 — transições da árvore declaradas numa fonte só (`TestCA05`)

### Formato mínimo exigido (o corretor declara assim)

Na `scripts/harness/machines.json5`, chave de TOPO `tree_transitions` (irmã de `machines`):

```json5
tree_transitions: {
  <comando>: {                       // start | close | park | drop | reopen | move | plan (nada além)
    <nível>: {                       // epic | sprint | feature | story | task (nada além)
      from: ["backlog", "state"],    // lista NÃO vazia de zonas de origem em que o par executa
      to: "archive",                 // zona de destino: "backlog" | "state" | "archive" | "=" | "origin" | "parent"
      guards: ["nome_da_guarda"],    // lista NÃO vazia de nomes [a-z][a-z0-9_]* (as guardas seguem no código)
    },
    <nível recusado>: {refused: "<motivo>"},   // opcional; sem from/to
  },
}
```

Tokens de `to`: `"="` = a mesma zona de origem; `"origin"` = a zona de onde o item foi fechado (`closed.origin`,
reopen); `"parent"` = a zona do destino (`--to`/`--sprint`, move/plan). `drop × feature` é o comando
`cs-state feature drop --id <FEA> --reason …` (o `cs-state drop` aceita só task e sprint).

### Pares e sonda

- **Executados (24)**: start × epic/sprint/feature/task; close × task/story/feature/sprint/epic; park × feature;
  drop × task/sprint/feature; reopen × os 5; move × sprint/feature/story/task; plan × task/story.
- **Recusados por desenho (11)**: start × story; move × epic; park × epic/sprint/story/task; drop × epic/story;
  plan × epic/sprint/feature.
- Sonda: para cada par executado e cada zona, um item do nível naquela zona (construído só pela CLI), preparo
  tolerante (close × task: start → escalate → drop da M2; close × story: drop das tasks; close × feature: aceite
  verde; move/plan: destino novo) e o comando padrão. Registra RC, zona depois, zona do destino, origem, e o que
  gravou (snapshot depois do preparo).

Matriz medida no HEAD (`EXPECTED_FROM`; zona de origem → destino quando sai 0):

| par | sai 0 de | vai para |
|---|---|---|
| start × epic / sprint / feature | backlog | state |
| start × task | state | state |
| close × task | state | archive |
| close × story / feature / sprint / epic | backlog, state | archive |
| park × feature | state | backlog |
| drop × task, drop × feature | backlog, state | archive |
| drop × sprint | backlog | archive |
| reopen × os 5 | archive | origin (task do backlog → backlog; os outros → state) |
| move × sprint / feature | backlog, state | = |
| move × story / task | backlog, state | parent (destino no backlog → backlog) |
| plan × task | backlog, state, archive (ver Achados) | parent (state) |
| plan × story | backlog, state | = (vínculo por referência) |

- D `test_ca05_tabela_existe_com_formato`: a tabela existe; só os 7 comandos e os 5 níveis; cada par executável com
  `from`/`to`/`guards` no formato acima; recusa declarada = `refused: "<motivo>"` sem `from`/`to`.
- D `test_ca05_todo_par_executado_esta_declarado`: os 24 pares têm declaração executável.
- D `test_ca05_par_recusado_nao_e_declarado_executavel`: nenhum dos 11 recusados declarado com `from`/`to`.
- D `test_ca05_from_declarado_bate_com_a_sonda`: zona em `from` ⇒ a sonda sai 0; zona fora de `from` ⇒ a sonda
  recusa sem gravar.
- D `test_ca05_to_declarado_bate_com_a_sonda`: para cada zona em que sai 0, a zona depois = `to` resolvido.
- D `test_ca05_recusa_declarada_recusa_sem_gravar`: cada par declarado `refused` é um dos 11 e recusa (RC 1) sem
  gravar em backlog/ e state/.
  HEAD (os 6): `machines.json5 sem a tabela tree_transitions` (F6).
- R `…controle_matriz_medida_no_head` (anti-vácuo): a sonda reproduz `EXPECTED_FROM` (a declaração não muda
  comportamento) e nenhuma recusa grava. A célula `plan × task × archive` é LIVRE (não travada), ver Achados.
- R `…controle_recusados_recusam_hoje`: os 11 recusam (RC 1) sem gravar.

## CA-06 — `new story` com o DoR da história (`TestCA06`)

"Mesma mensagem do `task_dor`" = as linhas `- US sem …` que o `cs-state new task --type US` dá para os MESMOS
campos faltando (referência medida no próprio alvo); todas têm de aparecer na recusa do `new story`.

- D `test_ca06_us_sem_criterio_um_agente`, `…us_sem_historia_varios_agentes`,
  `…us_sem_criterio_nem_historia_dry_run`, `…us_sem_criterio_varios_agentes_dry_run`: RC 1, as linhas da
  referência, nada gravado. HEAD: RC 0 e cria (`tree.py:575-609` não roda o DoR; F7).
- R `…controle_referencia_do_task_dor` (anti-vácuo): o `new task` recusa com 4 linhas (sem critério nem história)
  e 3 (sem história), sem gravar.
- R `…controle_us_completa_segue_criada`: US completa com 1 agente (vira task) e com 2 (story + 2 tasks) sai 0.
- R `…controle_fixes_nao_validado`: `new story --type FIX --fixes BUG-999 --proving-test …` sai 0, com e sem
  `--dry-run` (o `--fixes` não é conferido contra BUG existente).

## CA-07 — a versão nova chega aos alvos sem regressão (`TestCA07`)

O upgrade roda com `--include-emitted`: com a ação `emit` o plano escreve fora de `.swarm/` e, sem a flag, o
`apply` recusa (RC 3, `scripts/upgrade/core.py:1239-1243`) — o mesmo caminho do CA-09 da iter27.

- D `test_ca07_story_passa_a_TODO`: depois do `upgrade --apply`, a story composta sem task iniciada grava `TODO`.
  HEAD: `'ACTIVE' != 'TODO'` (não há versão nova; o upgrade não tem o que aplicar).
- D `test_ca07_versao_e_uma_entrada_nova_no_catalogo`: `VERSION` da skill > 0.15.0; `references/migrations.json5`
  com EXATAMENTE UMA entrada `to` > 0.15.0, `to` = VERSION, `version` do catálogo = VERSION, ações com `harness`,
  `item-status` e `emit`; `run.json5` do alvo com `skill_version` = VERSION. HEAD: `(0, 15, 0) not greater`.
- R `…controle_events_jsonl_intacto`: `events.jsonl` byte a byte igual depois do upgrade.
- R `…controle_validate_strict_e_reaplicar_nao_muda`: `validate --strict` RC 0; o 2º `upgrade --apply` sai 0 e não
  muda nenhum arquivo (snapshot fora de `.git`).
- R `…controle_feature_sprint_epico_seguem_ACTIVE`: EPC/SPR/FEA seguem `ACTIVE` (decisão 4).
- R `…controle_alvo_0150_tem_story_ACTIVE_sem_task_iniciada` (anti-vácuo): na 0.15.0 a story grava `ACTIVE`, as
  tasks `TODO`, e o alvo valida.

## CA-08 — os textos ensinam o fluxo real (`TestCA08`)

Textos varridos (Escopo de escrita): `assets/templates/orchestrator.md`, `assets/templates/state/close-{epic,
feature,sprint,story,task}.md`, `assets/templates/state/move.md`, `references/harness.md`,
`references/ARCHITECTURE.md`, `docs/02-harness.md`, `docs/06-referencia-cli.md`, `docs/09-upgrade.md`,
`docs/10-arvore-de-estado.md`, `README.md`.

- D `test_ca08_rollup_da_story_descrito`: em `docs/10-arvore-de-estado.md`, `references/harness.md`,
  `assets/templates/orchestrator.md` e `assets/templates/state/close-story.md` há um parágrafo (bloco entre linhas
  em branco; item de lista abre bloco) com `story` + (`TODO` | `a fazer`) + (`ACTIVE` | `ativo/ativa`) + `task` +
  (`inici…` | `start`). HEAD: nenhum dos 4.
- D `test_ca08_caminho_move_e_start_da_feature`: `orchestrator.md`, `move.md`, `references/harness.md`,
  `docs/10-arvore-de-estado.md` e todo texto que cita o plan de story (`plan <story…`, `plan <id> --sprint`,
  `plan US-…`) trazem `move FEA… --to SPR…` (aceita `FEA-nnn`, `<FEA-n>`, crase) e `start FEA…`. HEAD: 7 textos
  sem o caminho (orchestrator, move, harness.md, ARCHITECTURE.md, docs/02, docs/06, docs/10).
- D `test_ca08_sem_contradicao_com_o_fluxo`: nenhuma linha diz que o plan da story a MOVE para a sprint (o vínculo
  é por referência, `tree.py:1359-1380`), nem "inicie cada task da story". HEAD: `references/harness.md:110`
  ("plan <story|task> … (move para a sprint …)") e `docs/06-referencia-cli.md:1169` ("Move uma story ou task para a
  sprint").
- R `…controle_doctest_de_comandos`: `scripts/doctests/tests/test_commands_parse.py` da skill sob teste verde
  (todo comando citado parseia na CLI real).
- R `…controle_textos_existem_e_sonda_reconhece` (calibração): os 14 textos existem; texto bom conhecido casa o
  rollup e o caminho; texto vazio não casa.

## Achados medidos fora do escopo (PRÉ-EXISTENTE; nenhum D os exige)

- `cs-state plan <task FECHADA> --sprint SPR` sai 0 e devolve a task (DROPPED, em archive/) a state/ dentro da
  sprint: `plan` (`tree.py:1348-1352`) não confere archive/, ao contrário de move/start/close. Reprodução: task
  `--backlog` → `drop --reason` → `plan <task> --sprint <SPR iniciada>` → RC 0, task em state/. A célula fica LIVRE
  no controle da matriz; a declaração do CA-05 continua conferida contra o que o motor fizer.
- `cs-state reopen` de feature descartada do backlog (sem pasta pai) ou de sprint avulsa fechada (`state/sprints/`)
  recusa com "o pai de X está fechado: reabra o pai antes" (`tree.py:1258`), embora não haja pai fechado. O oráculo
  mede o reopen onde ele funciona (feature dentro de sprint aberta; sprint dentro de épico aberto).
- O `next` já sugere o close da FEATURE da frente sem filho aberto (`session.py:364-365`); a E2/F4 diz "só task".
  O CA-02 usa isso como controle da sonda.
- `feature drop` já é comando da árvore (ver CA-04): 15, não 16, transições respondem "inexistente".

## Medição no HEAD (base.txt)

48 testes nos dois Pythons (`python3` 3.13 e `/usr/bin/python3` 3.9): 27 D FAIL, 21 R ok, 0 ERROR; a mesma
classificação teste a teste. Comando, data e o motivo de cada D em `base.txt`.
