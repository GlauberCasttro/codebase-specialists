# iter28 — Ciclo de vida de story/feature/épico no modo árvore (B-79 + B-83)

## Resumo
A iter28 (B-79 + B-83) fechou o ciclo de vida de story, feature, sprint e épico no modo árvore, na versão 0.16.0.
- A story composta mostra o status pelo trabalho das tasks: TODO ("a fazer") até a primeira task iniciar, ACTIVE
  depois. Feature, sprint e épico seguem ACTIVE (D-56 (4)); nenhum código de status novo (D-56 (5)).
- O `next` sugere `cs-state close <id> --summary "entregue"` para story, feature, sprint e épico prontos
  (`ready_to_close`, com as mesmas guardas de "aberto" do `close`; contêiner vazio não é sugerido).
- Sem beco no `plan` de story numa sprint: o `next` e a recusa do `start` citam o passo real (`planned_step`):
  `start SPR` se a sprint está no backlog, `move FEA --to SPR` + `start FEA`, ou o conflito quando a feature está em
  outra sprint. Nada de `move`/`start` implícito (D-56 (6)).
- Os 15 comandos de nível do board plano num alvo em árvore recusam (RC 1, antes de qualquer escrita) apontando o
  comando da árvore equivalente, ou dizendo que não há equivalente e qual é o caminho real.
- As transições da árvore estão declaradas em `machines.json5` (`tree_transitions`: 24 executadas + 11 recusadas), com
  um teste que confere cada par e cada guarda dentro da função dona.
- `new story` de US sem critério ou sem história recusa antes do contador, do item e do evento (`dor_us`).
- A migração 0.16.0 (harness, item-status, emit) regrava o status das stories nos alvos sem tocar no events.jsonl.

Medida: oráculo iter28 48/48 nos 2 Pythons (base 21/48: D 0/27). Portão VERDE com 13 oráculos e 17 suítes × 2
Pythons. D-35 sem regressão. QA ACCEPT, REVIEW APPROVED (3 MENOR). Aceite do founder em 2026-10-29.

## Critérios de aceite
### CA-01 — status da story pelo rollup das tasks
DADO uma story composta em `state/`, QUANDO nenhuma task dela foi
  iniciada nem fechada, ENTÃO o `status` gravado no arquivo é TODO e a exibição é "a fazer"; QUANDO ao menos uma task
  foi iniciada (M2) ou fechada, ENTÃO o status é ACTIVE ("ativo"). Em `backlog/` segue BACKLOG; em `archive/`,
  DONE/DROPPED. O arquivo é regravado sem evento novo, e o `validate --strict` passa.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA01`

### CA-02 — o `next` sugere fechar o que está pronto
DADO uma story composta sem task aberta, uma feature sem
  story/task aberta, uma sprint ou um épico sem filho aberto, QUANDO roda `cs-state next`, ENTÃO há uma linha
  `cs-state close <id> --summary …` para cada um, e o `close` sugerido não recusa por filho aberto.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA02`

### CA-03 — sem beco sem saída no plan de story
DADO uma story composta planejada numa sprint ativa com a feature
  ainda no backlog, QUANDO roda o `next` e o `start` de uma task dela, ENTÃO o `next` não sugere `start` de task que
  recusa por zona e nomeia o passo real (`cs-state move FEA-nnn --to SPR-nnn` + `cs-state start FEA-nnn`), e a recusa
  do `start` da task cita o mesmo passo. Seguindo a dica, a task inicia ou só recusa por DoR.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA03`

### CA-04 — comando do board plano num alvo em árvore aponta o da árvore
DADO um alvo em árvore, QUANDO roda
  qualquer das 15 transições de nível do board plano (`epic activate|done|drop`, `feature ready|start|done`,
  `story ready|start|review|done|reject|requeue`, `sprint start|review|close`), ENTÃO recusa (RC 1) citando o comando
  da árvore equivalente, sem "inexistente", e nada é gravado (events.jsonl e arquivos iguais). Num alvo de board plano,
  os 15 seguem como hoje; o `feature drop`, que já é o comando da árvore, segue igual.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA04`

### CA-05 — transições da árvore declaradas numa fonte só
DADO a `scripts/harness/machines.json5`, QUANDO o teste de
  cobertura roda, ENTÃO cada par (comando, nível) que o `tree.py` executa (start, close, park, drop, reopen, move,
  plan × épico/sprint/feature/story/task) está declarado com zona de origem e de destino e guardas nomeadas, e cada par
  declarado é executado ou recusado como a declaração diz.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA05`

### CA-06 — `new story` com o DoR da história (B-83 c)
DADO um `new story --type US` sem critério de aceite ou sem
  `--as-a/--i-want/--so-that`, QUANDO roda (com um agente, com vários, ou com `--dry-run`), ENTÃO recusa (RC 1) com a
  mesma mensagem do `task_dor` e nada é criado. `--fixes` não é validado contra BUG existente. US completa segue sendo
  criada como hoje.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA06`

### CA-07 — 0.16.0 chega aos alvos sem regressão
DADO um alvo na 0.15.0 com story composta ACTIVE sem task
  iniciada, QUANDO roda `cs.py upgrade --apply`, ENTÃO o arquivo da story passa a TODO (ação `item-status`), o
  `events.jsonl` fica byte a byte igual, o `validate --strict` passa e reaplicar não muda nada; VERSION 0.16.0 com UMA
  entrada nova em `references/migrations.json5`.
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA07`

### CA-08 — os textos ensinam o fluxo real
DADO os textos emitidos (orquestrador, `close-*`, `move`) e as docs da
  árvore, QUANDO citam start/plan/close de story/feature, ENTÃO descrevem o rollup da story e o caminho
  `move FEA --to SPR` + `start FEA`, e todo comando citado parseia (doctest).
  Prova: `cd campanhas/iter28/oraculo && python3 -m unittest test_iter28.TestCA08`

## Linha do tempo
- 2026-10-27T20:32:29-0300 · inicio E0
- 2026-10-27T20:32:54-0300 · proposta E1
- 2026-10-27T20:33:38-0300 · aprovacao E1
- 2026-10-27T20:37:15-0300 · proposta E2
- 2026-10-27T20:37:43-0300 · rejeicao E2
- 2026-10-27T20:37:43-0300 · proposta E2
- 2026-10-27T20:38:13-0300 · aprovacao E2
- 2026-10-27T20:40:17-0300 · proposta E3
- 2026-10-27T20:51:43-0300 · aprovacao E3
- 2026-10-27T20:53:41-0300 · proposta E4
- 2026-10-27T20:55:16-0300 · aprovacao E4
- 2026-10-27T20:55:29-0300 · proposta E5
- 2026-10-27T20:56:51-0300 · aprovacao E5
- 2026-10-27T20:56:55-0300 · abertura abertura
- [NOTA] 2026-10-27T20:56:55-0300 — Abertura da feature iter28
- [NOTA] 01-TASK-ORACULO — 2026-10-27T20:58:12-0300
- [PASS] 01-TASK-ORACULO — 2026-10-27T21:30:42-0300
- [NOTA] 02-TASK-ROLLUP-STORY — 2026-10-27T23:01:18-0300
- [NOTA] 05-TASK-NIVEL-LEGADO — 2026-10-27T23:01:18-0300
- [REJECT] 05-TASK-NIVEL-LEGADO — 2026-10-27T23:37:06-0300
- [PASS] 02-TASK-ROLLUP-STORY — 2026-10-28T20:35:50-0300
- [NOTA] 03-TASK-PLAN-SEM-BECO — 2026-10-28T20:36:03-0300
- [PASS] 03-TASK-PLAN-SEM-BECO — 2026-10-28T22:07:38-0300
- [PASS] 05-TASK-NIVEL-LEGADO — 2026-10-28T22:07:38-0300
- [NOTA] 04-TASK-DOR-STORY — 2026-10-28T22:07:48-0300
- [PASS] 04-TASK-DOR-STORY — 2026-10-28T23:06:06-0300
- [NOTA] 06-TASK-TRANSICOES — 2026-10-28T23:06:15-0300
- [PASS] 06-TASK-TRANSICOES — 2026-10-29T00:49:19-0300
- [NOTA] 07-TASK-TEXTOS — 2026-10-29T00:49:23-0300
- [PASS] 07-TASK-TEXTOS — 2026-10-29T01:41:59-0300
- [NOTA] 08-TASK-VERSAO — 2026-10-29T01:41:59-0300
- [PASS] 08-TASK-VERSAO — 2026-10-29T01:51:41-0300
- [NOTA] 09-TASK-QA — 2026-10-29T01:51:50-0300
- [PASS] 09-TASK-QA — 2026-10-29T02:58:18-0300
- [NOTA] 10-TASK-REVIEW — 2026-10-29T02:58:23-0300
- [PASS] 10-TASK-REVIEW — 2026-10-29T03:06:21-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter28 (CA-01..CA-08), escrito por agente separado | ORACULO | — | DONE | PASS |
| 02-TASK-ROLLUP-STORY | Status da story pelo rollup e o next sugerindo fechar o que está pronto | CORRECAO | G1 | DONE | PASS |
| 03-TASK-PLAN-SEM-BECO | O next e o start nomeiam o passo real da story planejada | CORRECAO | G1 | DONE | PASS |
| 04-TASK-DOR-STORY | new story US com o DoR da história (B-83 c) | CORRECAO | G1 | DONE | PASS |
| 05-TASK-NIVEL-LEGADO | Comandos de nível do board plano num alvo em árvore apontam o comando da árvore | CORRECAO | G2 | DONE | PASS |
| 06-TASK-TRANSICOES | Transições da árvore declaradas na machines.json5, com teste de cobertura | CORRECAO | G3 | DONE | PASS |
| 07-TASK-TEXTOS | Textos emitidos e docs ensinam o rollup e o caminho real | CORRECAO | G3 | DONE | PASS |
| 08-TASK-VERSAO | 0.16.0: VERSION, migração (harness + item-status + emit) e docs do upgrade | CORRECAO | G2 | DONE | PASS |
| 09-TASK-QA | QA da iter28: portão completo e matriz CA a CA | QA | — | DONE | PASS |
| 10-TASK-REVIEW | Revisão isolada da iter28 | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Oraculista: Claude Code `general-purpose` · opus, contratado pelo /rh (ficha `local/tech-lead/iter28/ficha-oraculista.txt`,
  conferida), 2026-10-27; agente separado de qualquer corretor. Escreveu só os 3 arquivos permitidos (snapshot de
  `scripts/` e do projeto: nada mais mudou).
- Arquivos:
  - `campanhas/iter28/oraculo/ESPEC.md`: cenário e motivo por CA; formato mínimo da tabela `tree_transitions` do CA-05;
    mapa do comando da árvore do CA-04; achados pré-existentes.
  - `test_iter28.py`: TestCA01..TestCA08, 48 testes; CLI do alvo + arquivo do item; skill antiga por
    `$CS_OLD_SKILL_DIR` ou `git archive 362f3c7`.
  - `base.txt`.
- Medida no HEAD (rodada própria do tech-lead): `python3` 3.13 → Ran 48, failures=27; `/usr/bin/python3` 3.9 → Ran 48,
  failures=27; 0 ERROR. O base.txt tem 27 D FAIL + 21 R ok por Python, igual teste a teste.
- Congelado pelo tech-lead com os 3 arquivos → `e72dedcf2476`; `oracle verify` intacto.
- Achados do oraculista (CONFIRMADOS por ele):
  1. O CA-04 tem 15 transições, não 16: o `feature drop` já é o comando da árvore (`state.py:510`, travado pelo oráculo
     iter10) e virou controle R. FEATURE.md e 05 corrigidas (16 → 15).
  2. PRÉ-EXISTENTE: o `plan` de task FECHADA sai 0 e a devolve de archive/ para state/ (`tree.py:1348-1352`).
  3. PRÉ-EXISTENTE: o `reopen` recusa com "o pai de X está fechado" sem haver pai fechado (feature descartada do
     backlog, sprint avulsa fechada; `tree.py:1258`).
  4. A F4 da E2 era parcial: o `next` já sugere close da feature da frente (`session.py:364-365`).
  Os achados 2 e 3 são candidatos ao BACKLOG (decisão do founder).
- Limites e lacunas declarados:
  - que os D passem com a entrega é desenho, não medida;
  - o CA-07 roda o upgrade com `--include-emitted`;
  - a sonda do CA-05 não distingue `to: parent` de `backlog` em move de story/task;
  - não foi conferido se `docs/06-referencia-cli.md` é gerado.

### Handoff 02-TASK-ROLLUP-STORY
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-27, na cópia `local/work/iter28/`,
  em paralelo com a 05 (arquivos disjuntos). Ajuste dos MENOR 3 e 4 da revisão: instância NOVA `general-purpose` ·
  sonnet, só no teste.
- Arquivos (snapshot conferido: só os permitidos): `scripts/harness/engine/tree.py` (`status_code` com o rollup da story
  composta via `tv.same_rest(it, "task")`; função nova `ready_to_close(tv, it)` com as guardas de "aberto" do `close`,
  sem devolver, exigindo trabalho/filho), `scripts/harness/engine/session.py` (`_steps` do `next`: `cs-state close <id>
  --summary "entregue"` para story/feature/sprint/épico prontos, sem duplicar a linha da feature da frente),
  `scripts/harness/tests/test_iter28_rollup.py` (novo, 5 testes; confere events.jsonl e não pula no `reopen`).
- Resultado por CA: CA-01 PASS (TestCA01 5/5), CA-02 PASS (TestCA02 5/5), python3 3.13 e /usr/bin/python3 3.9.
  Oráculo iter28 na cópia 02+05: 27 → 19 FAIL (os 8 D de CA-01/02/04 verdes; restam CA-03, CA-05..CA-08).
- Régua seletiva (tech-lead, cópia 02+05): harness 469 OK (16 skip) e upgrade 61 OK (7 skip) nos 2 Pythons (base HEAD
  461/61); `test_iter28_rollup` depois do ajuste 5/5, 0 skip, nos 2. Privacidade 0 achado; nenhum `def` removido.
- D-35 antecipado (13 oráculos, HEAD × cópia): iguais ao HEAD, exceto iter26 (2 controles travavam a story ACTIVE) →
  mudança oficial 02 do iter26 (D-57, escolha do founder), recongelado `2f3edd5eb35b`, 51/51 HEAD e cópia nos 2.
- RED: não observado pelo executor (a edição concorrente da 05 quebrava o state.py); o vermelho do HEAD é o do base.txt
  da 01 (`'ACTIVE' != 'TODO'`, nenhuma sugestão de close de US/SPR/EPC).
- Revisor: Claude Code `general-purpose` · opus (área sensível), instância isolada que não executou → APPROVED.
  MENOR: (1) PRÉ-EXISTENTE o `next` corta em 6 linhas (`session.py:381-382`); (2) PRÉ-EXISTENTE `same_rest` ignora
  story planejada por referência — sprint pronta com story planejada fechada não é sugerida (`tree.py:1175`) → levado à
  03; (3)/(4) teste com nome sem conferência e `skipTest` → CORRIGIDOS no ajuste.
- Decisão do tech-lead: contêiner vazio (sprint/feature/épico sem nenhum filho) não é sugerido para fechar — mesma
  regra da story sem task da FEATURE ("nada foi feito").
- Limites: o `close` sugerido da feature pode recusar por aceite vermelho (já era assim na linha da frente); alvo 0.15.0
  com story ACTIVE em state/ acusa "status divergente" no `validate --strict` até o upgrade `item-status` → task 08.

### Handoff 03-TASK-PLAN-SEM-BECO
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-28, na cópia `local/work/iter28/`,
  em paralelo com o ciclo 2 da 05 (arquivos disjuntos). Ajuste dos MENOR 1 e 2 da revisão: instância NOVA
  `general-purpose` · sonnet (junto com o MENOR da 05; custo registrado nesta task).
- Arquivos (snapshot conferido: só os permitidos; `session.py` não mudou nesta task): `scripts/harness/engine/tree.py`
  (função nova `planned_step(tv, it)`, ponto único do texto e sem efeito colateral; `start_task` e `planned_lines` a
  citam; `ready_to_close` da sprint conta a story planejada por referência — MENOR 2 da revisão da 02),
  `scripts/harness/tests/test_iter28_plan.py` (novo, 9 testes).
- `planned_step` por estado: SPR-alvo no backlog → começa por `cs-state start SPR`; feature já na sprint → sem `move`;
  feature em OUTRA sprint → não redireciona: aponta o conflito e as duas saídas (`plan US --sprint SPR-a` ou
  `move FEA --to SPR-b`); caso normal → `move FEA --to SPR` + `start FEA`.
- Resultado por CA: CA-03 PASS (TestCA03 5/5), CA-02 segue PASS, nos 2 Pythons. RED observado: TestCA03 4 de 5 FAIL
  antes; os 3 testes do ajuste falham com o `planned_step` antigo.
- Régua (tech-lead, cópia 02+03+05): harness 480 OK (16 skip), upgrade 61 OK (7 skip) nos 2 Pythons; oráculo iter28
  CA-01..CA-04 verdes (15 FAIL restantes = CA-05..CA-08); D-35: 14 oráculos antigos iguais ao HEAD (iter26 com a
  mudança oficial 02). Depois do ajuste: CA-01..04 22/22 e `test_iter28_*` 22/22 nos 2 + suíte harness/upgrade
  (`local/tech-lead/iter28/regua-menores/`). Privacidade 0; nenhum `def` removido.
- Revisor: Claude Code `general-purpose` · opus (área sensível), instância isolada → APPROVED; o revisor provou o RED
  do teste da sprint. MENOR 1 e 2 corrigidos no ajuste (conferido pelo tech-lead: testes + escopo + privacidade, sem
  nova revisão isolada). MENOR 3 PRÉ-EXISTENTE: `start US-001` (story inteira) leva em 2 saltos ao passo certo (fora
  do escopo). MENOR 4: sprint sugerida para fechar quando a única story planejada foi devolvida (cumpre a letra do
  CA-02; ressalva).
- Limites: story reaberta com a sprint dela já fechada não traçada; o `next` corta `_steps` em 6 (pré-existente).

### Handoff 04-TASK-DOR-STORY
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-28, na cópia `local/work/iter28/`.
- Arquivos (snapshot conferido: só os permitidos; projeto vivo intacto): `scripts/harness/engine/tree.py` (função nova
  `dor_us(it)` — critério + história — usada por `task_dor`, mesmo texto, e por `new_story`, que recusa com
  `Refused`/RC 1 ANTES de contador, item, arquivo e evento, com 1 agente, vários e `--dry-run`),
  `scripts/harness/tests/test_iter28_dor_story.py` (novo, 4 testes).
- Resultado por CA: CA-06 PASS (TestCA06 7/7 nos 2 Pythons); CA-01..04 seguem PASS. RED: TestCA06 contra o HEAD vivo
  4 D FAIL (não capturado na cópia antes da edição; o revisor provou por mutação).
- Régua (tech-lead, cópia 02+03+04+05): harness 487 OK (16 skip), emit 78, doctests 19, upgrade 61 OK (7 skip) nos 2
  Pythons; oráculo iter28 11 FAIL restantes (CA-05, CA-07, CA-08); D-35: 14 oráculos antigos iguais ao HEAD.
  Privacidade 0; nenhum `def` removido.
- Revisor: Claude Code `general-purpose` · opus (área sensível), instância isolada → APPROVED. Diferencial HEAD×cópia:
  `new task --dry-run` (US/BUG/FIX/CHORE) byte a byte igual; a recusa não consome id (no HEAD o US incompleto criava e
  consumia US-001..003); FIX/BUG da story e US completa iguais ao HEAD; mutação sem o bloco derruba 3/4 testes novos e
  os 4 D. MENOR (ressalva): a docstring do teste novo cita FIX com `--fixes` inexistente sem teste próprio (o oráculo
  cobre: `controle_fixes_nao_validado`). Observação: o DoR roda antes do território (ambos RC 1, nada criado).
- Limites: o DoR do `start` com US incompleta só por leitura (a criação já recusa).

### Handoff 05-TASK-NIVEL-LEGADO
- Ciclo 1: Claude Code `general-purpose` · sonnet, 2026-10-27 → tabela `LEGACY_LEVEL_TO_TREE` (15 pares) + desvio em
  `run()` no modo árvore (`hcore.Refused`, RC 1, antes de qualquer escrita). Revisão isolada opus → CHANGES_REQUESTED:
  F1 BLOQUEANTE (5 apontamentos levavam a comando que recusa: `epic drop`→`drop <EPC>`, `story reject|requeue`→
  `reopen`, `story|sprint review`→`check`), F2/F3 MENOR (`close` sem `--summary`; placeholder `<US-nnn>`). `[REJECT]`.
- Ciclo 2: instância NOVA `general-purpose` · opus (roteamento ciclo 2), 2026-10-28 (retomada depois da queda da
  sessão): só a tabela muda — comandos em crase com as flags obrigatórias, placeholders neutros; onde a árvore não tem
  equivalente a mensagem diz isso e aponta o caminho real (épico: drop/close das sprints e `close EPC --summary`;
  revisão: M2 da task `review/accept/close`; reject: M2 `reject`+`retry|drop`; requeue: `move`/`park`/`close --return`).
  Ajuste do MENOR da revisão do ciclo 2 (instância nova sonnet): o requeue de task iniciada cita `escalate` → `retry
  --decision|drop` antes do submit e `return` se despachada.
- Arquivos (snapshot conferido: só os permitidos): `scripts/harness/engine/state.py`,
  `scripts/harness/tests/test_iter28_nivel_legado.py` (parse de toda crase por `build_parser`, `close` com
  `--summary`, as 5 corrigidas não apontam `drop <EPC`/`check`/`reopen`, sem `<US-nnn>`, epic drop de ponta a ponta).
- Resultado por CA: CA-04 PASS (TestCA04 7/7 nos 2 Pythons); `feature drop` e board plano iguais (controles do
  oráculo + `test_cobertura_maquinas`/`test_workflow_e2e`/`test_legacy_hierarquia`). RED: ciclo 1 não observou; ciclo
  2 observou 33 falhas dos testes novos contra a tabela do ciclo 1.
- Régua: igual à da 03 (harness 480 / upgrade 61 nos 2; D-35 sem regressão) + suíte depois do ajuste
  (`local/tech-lead/iter28/regua-menores/`). Privacidade 0; nenhum `def` removido.
- Revisor do ciclo 2: instância NOVA `general-purpose` · opus → APPROVED; executou ele mesmo os apontamentos em alvo
  temporário e 7 mutações da tabela (todas derrubam algum teste). MENOR (requeue antes do submit) corrigido no ajuste,
  conferido pelo tech-lead sem nova revisão isolada.
- Limites: requeue de story planejada por referência não coberto; épico "descartado" vai a archive como fechado (a
  árvore não tem DROPPED de épico; o motivo fica no summary); na suíte só o epic drop roda de ponta a ponta (as 15
  provadas em alvo temporário pelo executor e pelo revisor).

### Handoff 06-TASK-TRANSICOES
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-28, na cópia `local/work/iter28/`.
  Ajuste dos MENOR 1–3 da revisão: instância NOVA `general-purpose` · sonnet, 2026-10-29.
- Arquivos (snapshot conferido: só os permitidos; `tree.py` e máquinas legadas intactos): `scripts/harness/machines.json5`
  (chave de topo `tree_transitions`: 24 pares executados com `from`/`to`/`guards` + 11 `refused`; `move × task` com
  `variants.standalone` (→ `state/tasks`); `plan × task` declara `archive` em `from` com comentário: é o defeito
  PRÉ-EXISTENTE do `plan` que não confere archive/, não desenho — sai da lista quando corrigido),
  `scripts/harness/tests/test_iter28_transicoes.py` (novo, 11 testes).
- Critério de nome das guardas: `[a-z][a-z0-9_]*`, cada uma com marcador (texto da CHAMADA ou da recusa) procurado
  DENTRO da função dona do par (`OWNERS`), sem docstring/comentário e só no ramo do nível (`ast`/`tokenize`); reprova
  guarda sem marcador, marcador fora da função do par e marcador órfão.
- Resultado por CA: CA-05 PASS (TestCA05 8/8 nos 2 Pythons). RED não rodado pelo executor antes de editar (no HEAD
  os 6 D falham com "machines.json5 sem a tabela tree_transitions", base.txt da 01).
- Régua (tech-lead): antes do ajuste harness 493, emit 78, doctests 19, upgrade 61 nos 2 Pythons; oráculo iter28 com
  5 FAIL restantes (CA-07, CA-08); D-35 sem diferença. Depois do ajuste: `local/tech-lead/iter28/regua-06b/`.
  Privacidade 0; nenhum `def` removido (só json5 e teste).
- Revisor: Claude Code `general-purpose` · opus (área sensível), instância isolada → APPROVED (from = EXPECTED_FROM
  nos 24; mutações da tabela derrubam os testes; leitores do produto não leem `tree_transitions`; o `install` copia a
  `machines.json5` inteira com o motor). MENOR corrigidos no ajuste: (1) o teste das guardas passava por vácuo
  (marcador no arquivo inteiro) — agora os 2 mutantes do revisor (sem a recusa D-0-12 do `feature_drop`; sem a
  chamada `_not_started` do `plan`) FALHAM; (2) guardas faltando (`return_needs_reason` em close × epic/story/task;
  `standalone_only_task` em move × sprint/feature/story; variante `--standalone`); (3) close × task × backlog sondado
  sem o preparo (recusa pela guarda M2). Conferido pelo tech-lead (testes, escopo, privacidade), sem nova revisão.
- Limites: o marcador prova que a guarda está na função do par, não que o caminho é alcançável; `variants` é chave
  extra que o oráculo tolera hoje.

### Handoff 07-TASK-TEXTOS
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-29, na cópia `local/work/iter28/`.
- Mudou (snapshot conferido: só estes 8): `assets/templates/orchestrator.md` (3 frases no parágrafo "Processo",
  linha 63, sem linha nova: o kernel renderizado ficou em 80 linhas = teto), `assets/templates/state/close-story.md`
  (rollup + `next` sugere o close), `assets/templates/state/move.md` (caminho `move FEA --to SPR` + `start FEA` e o
  conflito de sprint), `references/harness.md` (linha do `plan` corrigida: vínculo por referência; board plano recusa;
  caminho + `next`/close + DoR; rollup), `references/ARCHITECTURE.md`, `docs/02-harness.md` (§6),
  `docs/06-referencia-cli.md` (prosa de plan/new story/next, nota do board plano, caixas de `--help` de new story,
  plan, epic, feature, story, sprint e next regeradas do `--help` real por script avulso — não há gerador, B-84),
  `docs/10-arvore-de-estado.md`. Conferidos sem mudança: `close-epic/feature/sprint/task.md` (fora da lista acima).
- Resultado por CA: CA-08 PASS (TestCA08 5/5 nos 2 Pythons); RED observado (3 D FAIL antes). Emit 78 e doctests 19
  nos 2 Pythons (executor). Privacidade 0.
- Régua completa (tech-lead, 17 suítes nos 2 Pythons + oráculo iter28 + D-35): `local/tech-lead/iter28/regua-07/`.
- Revisor: Claude Code `general-purpose` · sonnet (texto; área não sensível), instância isolada → APPROVED; conferiu
  por CLI cada afirmação nova e as 7 caixas de `--help`. MENOR (ressalva): `orchestrator.md:63` densa (117 → 660
  caracteres; sem folga no teto de 80 linhas). PRÉ-EXISTENTE: `close-feature/sprint/epic` não citam o `next` que
  sugere o close (o CA não exige); 39 caixas de `--help` de comandos NÃO tocados divergem do real (B-84).
- Limites: README.md e `docs/09-upgrade.md` (da 08) já passavam a sonda do CA-08.

### Handoff 08-TASK-VERSAO
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-29, na cópia `local/work/iter28/`.
- Arquivos (snapshot conferido: só os 5 permitidos; projeto vivo intacto): `VERSION` (0.16.0), `README.md` (versão),
  `references/migrations.json5` (só a linha `version` muda; UMA entrada nova `to: "0.16.0"` anexada no fim, mesmo
  formato da 0.15.0: harness, item-status, emit; histórico intacto pelo diff), `docs/09-upgrade.md` (seção "Migração
  0.16.0": rollup da story, o que o upgrade regrava, `--include-emitted`, rodar o upgrade antes do `validate --strict`),
  `scripts/upgrade/tests/test_iter28_upgrade.py` (novo, 7 testes, versão relativa à VERSION).
- Resultado por CA: CA-07 PASS (TestCA07 6/6). Oráculo iter28 INTEIRO 48/48 em python3 3.13 e /usr/bin/python3 3.9
  (tech-lead, `local/tech-lead/iter28/regua-08/`). RED não observado pelo executor (no HEAD: 2 D FAIL, base.txt).
- Régua seletiva (tech-lead): upgrade 68 (7 skip), doctests 19, emit 78 nos 2 Pythons. Privacidade 0.
- Revisor: Claude Code `general-purpose` · sonnet, instância isolada → APPROVED; rodou o upgrade num alvo 0.15.0
  temporário: plano com 1 migração (item-status "1 a regravar, 5 em dia"; 3 arquivos fora de `.swarm/` exigem
  `--include-emitted`), apply com selftest/validate/emit validate OK, events.jsonl com o mesmo md5, reaplicar "nada a
  fazer". MENOR (ressalva): `test_entradas_antigas_intactas` confere só as ações da 0.15.0, não o texto das antigas (o
  invariante é garantido pelo diff).
- Limites: o "status divergente" antes do `item-status` é aviso do revisor da 02, não reproduzido aqui.

### Handoff 09-TASK-QA
- Portão (tech-lead, background com `caffeinate`, B-70): `bash .claude/tools/portao.sh iter28 --lista
  local/tech-lead/iter28/09-TASK-QA/lista.txt` + 13 oráculos (`iter28:test_iter28`, `iter13:test_menores`,
  `iter16:test_uso_real`, `iter18..iter27:test_iterNN`), 2026-10-29 01:51, HEAD 3c67a3b + 22 arquivos da feature (a
  lista = os Arquivos permitidos das CORRECAO que mudaram; a 07 retirou 4 `close-*` não alterados) →
  `local/portao-iter28/portao.out`: RESULTADO: VERDE · FIM. 17 suítes × 2 Pythons (harness 498/16 skip, scan 90/1,
  upgrade 68/7 — só skips pré-existentes; harness-dev 76); 13 oráculos inteiros × 2 Pythons (iter28 48, iter13 20,
  iter16 48, iter18 38, iter19 39, iter20 24, iter21 64, iter22 9, iter23 41, iter24 22, iter25 21, iter26 51 com a
  mudança oficial 02/D-57, iter27 84); nenhuma linha de `def` removido.
- D-35 (tech-lead, `local/tech-lead/iter28/09-TASK-QA/d35.out`): iter10 `test_estado_arvore` (20 F, 1 E, 1 skip) e
  `test_upgrade_u1_u2` (OK, 3 skip), iter15 `test_iter15` (4 F) iguais ao HEAD nos 2 Pythons — NOVAS 0.
- `oracle verify`: iter28 e iter26 intactos. VERSION 0.16.0.
- QA: Claude Code `general-purpose` · sonnet (roteamento), instância isolada que não executou → ACCEPT. Matriz:
  CA-01 TestCA01 5 · CA-02 5 · CA-03 5 · CA-04 7 · CA-05 8 · CA-06 7 · CA-07 6 · CA-08 5 = 48, PASS nos 2 Pythons
  (portão) e reproduzidos pelo QA contra a cópia. Critério de parada item a item PASS. Lista = `arquivos.txt` do portão.
  Snapshot pós-QA: nada escrito. iter13/iter16 = `test_menores`/`test_uso_real` (únicos módulos de teste das pastas,
  conferido pelo tech-lead).
- Limites: a régua e o portão não medem qualidade de uso real; a causa das falhas antigas do iter10/iter15 (iguais ao
  HEAD) não foi investigada.

### Handoff 10-TASK-REVIEW
- Revisor: Claude Code `general-purpose` · opus (roteamento `review`), instância NOVA que nunca executou nada na
  feature, 2026-10-29; nada escrito (snapshot da cópia igual). Parecer bruto em `local/tech-lead/iter28/10-TASK-REVIEW/`.
- Base: HEAD 3c67a3b + cópia; `diff -rq` = os 22 arquivos do portão (16 alterados, 6 testes novos; nenhum teste
  existente tocado). Oráculo iter28 reexecutado: 48/48 em python3 e /usr/bin/python3; reproduções próprias (cadeia
  US→FEA→SPR→EPC pelo `next`, caminho do plan e o conflito de sprint, `migrate item-status` com events.jsonl igual).
- Matriz: CA-01..CA-08 PASS; RNF-01..05 PASS; decisões 1–6 OK (tree.py:1488-1494, :589-593, :896-927, :1475;
  machines.json5:234-289; session.py:366-369; state.py:569-571).
- VEREDITO: APPROVED. MENOR (ressalvas; nenhum BLOQUEANTE, nenhuma task reaberta): (1) REGRESSÃO CONFIRMADO
  tree.py:2066-2074 × session.py:366-369 — story planejada na própria sprint com todas as tasks descartadas: o `next`
  mostra o close sugerido e "inicie cada task da story" ao mesmo tempo; (2) REGRESSÃO CONFIRMADO tree.py:896-918 — CA-03
  com outra feature ativa: a dica omite o close/park dela e o `start FEA` recusa por "UMA feature por vez" (a recusa
  nomeia o passo); (3) PRÉ-EXISTENTE CONFIRMADO tree.py:1763 — alvo 0.15.0 com o motor novo antes do `item-status`: o
  `validate --strict` diz "edição à mão?" em vez de apontar `migrate item-status`. As MENOR acumuladas dos Handoffs
  (corte do `next` em 6, close de feature com aceite vermelho, sprint sugerida após devolução, `plan × task × archive`,
  orchestrator.md:63 densa, docstring de `--fixes`) não somam BLOQUEANTE: nada grava errado, afrouxa guarda, reescreve
  events/archive ou deixa beco.
- Limites: sem portão/régua inteira (B-70; confiou no portao.out e no d35.out); desempenho do rollup em alvo grande não
  medido; os 15 do CA-04 não refeitos à mão; findings 1–2 reproduzidos só em python3.

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-10-27T20:32:29-0300
- Demanda: "iter28: ciclo de vida de story/feature/épico no modo árvore (B-79) + DoR na criação da story (B-83) — founder: 'pode seguir' (2026-10-27)"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-10-27T20:33:38-0300
- Produzido: problema enunciado; FEATURE-ID iter28
- Itens aprovados: 3: B-83 opção (c): new story US recusa sem critério ou história, mesma regra do task_dor
- Aprovação: "ok"
- Sha: 0db3ce67f9da8936ffd332aabf7d9fe5ec40e42cb089399e61b82792ce6a04ca
- Próxima: E2 — investigação medida

### E2 — REJEITADA 2026-10-27T20:37:43-0300 · motivo: autocorreção antes de apresentar: Classificação dos testes literais contava 6 em vez de 7 (faltava test_legacy_hierarquia)
- Sha rejeitado: d5b9e8da35b17f50ed77a4b62ee69e4d0a915d71a5fa96c57a3338548b336554

### E2 — Investigação medida · CONCLUÍDA 2026-10-27T20:38:13-0300
- Produzido: investigação medida: F1–F8 confirmados, F9 descartado
- Medido: status por pasta (tree.py:1416-1431); 7 comandos/52 recusas da árvore sem declaração; 16 comandos de nível 'inexistente' em árvore; next só fecha task; new story sem DoR (1 agente vira task sem task_dor); oráculo iter25 :406-408 trava ACTIVE de nível
- Aprovação: "ok"
- Sha: 70a6c8e76fb66f3d2bef92474909f2613ea9d3b81d2c65e04e8b56e790f5e2ff
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-10-27T20:51:43-0300
- Produzido: FEATURE.md: CA-01..CA-08, decisões 1–6
- Itens aprovados: 6: beco resolvido pela dica, sem move/start implícitos
- Aprovação: "ok"
- Sha: e4340a588bcfc61cbd17c805e369a07767387711425029f1de70f192b1ae73f3
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-10-27T20:55:16-0300
- Produzido: 10 tasks: ORACULO, 7 CORRECAO em G1/G2/G3, QA, REVIEW; contrato completo PASS; sonda OK
- Aprovação: "ok"
- Sha: aa73876af5c232b38f7051b2d7ac63541727979f8a6789771c1e3a79759c8e47
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-10-27T20:56:51-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: da46822932bfece76550a0594ba400cc6d4b1ce311f642d5fcab01084b0c781d
- Próxima: oráculo por agente separado

### Abertura · 2026-10-27T20:56:55-0300
- Campanha: campanhas/iter28
- Tasks: 10 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter28 · etapa do motor: concluida · rodada: 0
- critério de parada: Oráculo iter28 100% verde (CA-01..CA-08) em python3 e /usr/bin/python3; oráculos iter13, iter16, iter18..iter27 inteiros verdes; iter10/iter15 sem regressão contra o HEAD (D-35); suítes do produto e harness-dev verdes; 0 `def` removido; VERSION 0.16.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/harness/engine/tree.py, scripts/harness/engine/session.py, scripts/harness/engine/state.py, scripts/harness/machines.json5, scripts/harness/tests/test_iter28_*.py, scripts/upgrade/tests/test_iter28_*.py, VERSION, README.md, references/migrations.json5, references/harness.md, references/ARCHITECTURE.md, docs/02-harness.md, docs/06-referencia-cli.md, docs/09-upgrade.md, docs/10-arvore-de-estado.md, assets/templates/orchestrator.md, assets/templates/state/close-*.md, assets/templates/state/move.md

## Oráculo
- `campanhas/iter28/oraculo/ESPEC.md`
- `campanhas/iter28/oraculo/test_iter28.py`
- `campanhas/iter28/oraculo/base.txt`

## Decisões técnicas
- **Rollup só na story composta** (`status_code` via `tv.same_rest(it, "task")`), com o `materialize` regravando o
  item quando o status derivado muda — o mecanismo já existia (E2 F2), não houve gravação nova.
- **`ready_to_close` e `planned_step` são pontos únicos**: o `next` e as recusas citam a mesma função, sem efeito
  colateral. A sprint pronta conta a story planejada por referência (MENOR da revisão da 02, levado à 03).
- **`LEGACY_LEVEL_TO_TREE`** em `state.py`: 15 pares; o desvio em `run()` levanta `hcore.Refused`. O ciclo 2 trocou 5
  apontamentos que levavam a comando que também recusa; o teste faz parse de toda crase pelo `build_parser`.
- **`tree_transitions` no topo da `machines.json5`**, separada das máquinas do board plano (que seguem intactas).
  `plan × task` declara `archive` em `from` com comentário: é o defeito PRÉ-EXISTENTE do `plan` de task fechada, não
  desenho, e sai da lista quando corrigido.
- **D-57**: mudança oficial 02 no oráculo iter26 — 2 controles travavam a story ACTIVE e passam a aceitar o rollup
  (recongelado `2f3edd5eb35b`, 51/51 no HEAD e na cópia). Escolha do founder entre mudar o oráculo, tirar o rollup ou
  pausar.
- **Ressalvas mantidas, sem reabrir** (decisão do founder no aceite): `next` com close e "inicie cada task" juntos
  (story planejada na própria sprint com todas as tasks descartadas); a dica do `plan` omite o close/park da feature
  ativa (a recusa do `start` nomeia); `validate --strict` de alvo 0.15.0 antes do `item-status` diz "edição à mão?"
  (pré-existente).
- **No fechamento**, a 07 tirou dos Arquivos permitidos os 4 `close-epic/feature/sprint/task.md` conferidos e não
  alterados (lição B-86b aplicada antes do portão).

## Aprendizados
- **O D-35 antecipado na 02 achou o conflito com o iter26 cedo**, antes das outras tasks. Rodar os oráculos antigos
  na primeira task que muda comportamento visível custou uma decisão do founder, não um portão perdido.
- **A 05 precisou de um ciclo 2 (opus)**: 5 dos 15 apontamentos levavam a comando que também recusava. Lição: mensagem
  que aponta comando precisa de teste que EXECUTA o comando apontado (o teste do ciclo 2 faz o parse de cada crase).
- **Três testes passavam por vácuo** (guardas da 06 procuradas no arquivo inteiro; nome sem conferência e `skipTest`
  na 02). Os revisores acharam com mutantes. Lição: teste de guarda/marcador só vale com mutante que o derruba.
- **`git archive` rodado de subdiretório gera tar vazio**: a prova do D-57 deu 10 ERROR até extrair a skill antiga
  para `local/` e passar `CS_OLD_SKILL_DIR`.
- **A sessão caiu no meio do ciclo 2 da 05**; o mesmo agente foi retomado por mensagem e terminou, sem refazer.
- **A campanha chegou ao fechamento parada no `intake`** (4ª ocorrência do B-17): o `/tech-lead` não percorre
  intake → plano. O registro foi montado no fechamento só a partir de fontes medidas (E2, Arquivos permitidos,
  base.txt, portao.out) por `local/fechar-iter28/montar.py` e `etapas.py`; e o `campanha.py fechar` de novo regravou o
  `run record` sem nota (B-86a), resolvido direto no motor como na iter27.

## Arquivos da feature
- `scripts/harness/engine/tree.py`
- `scripts/harness/engine/session.py`
- `scripts/harness/tests/test_iter28_rollup.py`
- `scripts/harness/tests/test_iter28_plan.py`
- `scripts/harness/tests/test_iter28_dor_story.py`
- `scripts/harness/engine/state.py`
- `scripts/harness/tests/test_iter28_nivel_legado.py`
- `scripts/harness/machines.json5`
- `scripts/harness/tests/test_iter28_transicoes.py`
- `assets/templates/orchestrator.md`
- `assets/templates/state/close-story.md`
- `assets/templates/state/move.md`
- `references/ARCHITECTURE.md`
- `references/harness.md`
- `docs/02-harness.md`
- `docs/06-referencia-cli.md`
- `docs/10-arvore-de-estado.md`
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter28_upgrade.py`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
