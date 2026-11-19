# iter29 — Sessão e lições sem perda no modo árvore, consolidate da árvore e teste .NET de verdade no DoR (B-50 + B-81(a) + B-48)

## Resumo
A iter29 (0.17.0; B-50 + B-81(a) + B-48) fecha três lugares onde o harness em modo árvore respondia `ok` sem fazer o
que dizia:

- **Sessão (CA-01, CA-02):** `cs-session save --did/--next/--blocked/--decision` na árvore grava os 4 valores no carimbo
  (fora dos 8 blocos, mostrados antes deles pelo `load`), registra o episódio "sessão salva", o `--commit` leva só o
  carimbo novo e o checkpoint do M5 grava o carimbo da árvore em vez do `resume.json5` do board plano.
- **Lições e consolidate (CA-03, CA-04, CA-05):** arquivo de lições ou de promoções ilegível (truncado ou com 0 bytes)
  faz o `cs-mem` recusar com exit 1 nomeando o arquivo, sem escrever — antes era lido como vazio e a próxima escrita
  apagava as outras lições. `consolidate` e `backfill` leem o log e as tasks da árvore.
- **Teste no DoR (CA-06, CA-07):** teste que não executou (id sem runner, exit 126/127, nenhum caso) nunca conta como
  vermelho; alvo .NET roda id pontilhado por `dotnet test --filter FullyQualifiedName~<id>` (stack detectada pelo
  motor, sem mudar o `config.json5`); stack ambígua pede `cmd:` no DoR; o FIX roda o `proving_test`.
- **Textos e versão (CA-08, CA-09):** templates e docs ensinam os formatos do test-id e o save da árvore; 0.17.0 com
  migração `harness` + `emit`.

Prova: oráculo congelado iter29 62/62 nos 2 Pythons; portão VERDE (17 suítes + 14 oráculos × 2 Pythons, 0 `def`
removido); D-35 sem regressão. 9 tasks; a 05 levou 3 ciclos.

## Critérios de aceite
### CA-01 — save da árvore guarda e mostra a sessão
DADO um alvo em árvore, QUANDO `cs-session save --did D --next N
  --blocked B --decision X` roda, ENTÃO o carimbo gravado em `.swarm/state/sessoes/` contém os 4 valores, o `load` (e o
  `load --brief` do SessionStart) os mostra ANTES dos 8 blocos, os 8 blocos e o `save --check` seguem como hoje, a
  memória ganha o episódio "sessão salva: fez D; próximo N", e um valor com quebra de linha recusa como no board plano.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA01`

### CA-02 — commit e checkpoint da árvore não se perdem
DADO um alvo em árvore, QUANDO `cs-session save --did D --next N
  --commit` roda, ENTÃO o carimbo novo é commitado (só ele); e QUANDO o checkpoint do M5 dispara (delegação ACCEPTED com
  mandato ativo), ENTÃO grava um carimbo da árvore com o did/next do checkpoint e não grava `.swarm/session/resume.json5`.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA02`

### CA-03 — lição ilegível nunca vira lista vazia
DADO um arquivo de lições de agente que não faz parse (truncado ou
  vazio), QUANDO qualquer comando do `cs-mem` que lê ou escreve as lições desse agente roda (correct, add, retract,
  archive, check, revalidate, inject), ENTÃO sai com exit 1 nomeando o arquivo e o erro de parse, e o arquivo fica byte a
  byte igual; arquivo AUSENTE segue sendo lista vazia (agente sem lição).
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA03`

### CA-04 — promoções ilegíveis também recusam
DADO um `promotions.json5` que não faz parse, QUANDO um comando que
  registra, aplica ou descarta promoção roda, ENTÃO sai com exit 1 nomeando o arquivo, sem regravar.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA04`

### CA-05 — consolidate lê a árvore
DADO um alvo em árvore com eventos em `.swarm/events.jsonl` e uma task fechada
  depois de rejeição, QUANDO `cs-mem consolidate` roda, ENTÃO o backfill lê o log da árvore (episódios > 0 quando faltam)
  e a lição da task rejeitada entra no conhecimento (`lessons_added` ≥ 1); no board plano o resultado é o mesmo de hoje.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA05`

### CA-06 — teste que não roda nunca conta como vermelho
DADO um BUG (árvore e board plano) cujo `--failing-test`
  não resolve para um runner, ou resolve para um programa ausente (exit 127/126), ou não executa nenhum caso de teste,
  QUANDO o DoR roda, ENTÃO recusa dizendo o motivo e os formatos aceitos (pytest `arq.py::nome`, unittest id pontilhado,
  .NET id pontilhado em alvo .NET, `cmd:<comando>`); e o DoR do FIX roda o `--proving-test` e recusa nos mesmos casos.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA06`

### CA-07 — id pontilhado num alvo .NET roda o dotnet
DADO um alvo com `.sln` ou `.csproj` (e sem marcador Python),
  QUANDO um id pontilhado é resolvido (DoR, verify, `test:<id>`), ENTÃO o comando é `dotnet test --filter
  FullyQualifiedName~<id>`, inclusive em alvo instalado com o `config.json5` antigo; num alvo Python o comando é o de hoje;
  num alvo com as duas stacks o id pontilhado é ambíguo e o DoR pede `cmd:`; `cmd:` explícito vence sempre.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA07`

### CA-08 — os textos ensinam o formato que funciona
DADO os textos emitidos e as docs que mostram `--failing-test`/
  `--proving-test`, QUANDO lidos, ENTÃO dizem os formatos aceitos, com o exemplo .NET e o `cmd:`; e a referência do
  `cs-session save` diz que, na árvore, did/next/blocked/decision aparecem no `load`.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA08`

### CA-09 — a versão nova chega aos alvos
DADO um alvo 0.16.0, QUANDO `cs.py upgrade --apply` roda, ENTÃO o motor e os
  textos da 0.17.0 entram (migração 0.17.0: harness + emit), o `events.jsonl` e os arquivos de lições ficam iguais, e o
  `config.json5` do alvo não precisa mudar para o CA-07 valer.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA09`

## Linha do tempo
- 2026-10-29T23:01:00-0300 · inicio E0
- 2026-10-29T23:01:27-0300 · proposta E1
- 2026-10-29T23:02:49-0300 · aprovacao E1
- 2026-10-29T23:07:46-0300 · proposta E2
- 2026-10-29T23:12:57-0300 · aprovacao E2
- 2026-10-29T23:14:31-0300 · proposta E3
- 2026-10-29T23:18:21-0300 · aprovacao E3
- 2026-10-29T23:20:18-0300 · proposta E4
- 2026-10-30T13:05:28-0300 · aprovacao E4
- 2026-10-30T13:05:41-0300 · proposta E5
- 2026-10-30T13:06:48-0300 · aprovacao E5
- 2026-10-30T13:06:51-0300 · abertura abertura
- [NOTA] 2026-10-30T13:06:51-0300 — Abertura da feature iter29
- [PASS] 01-TASK-ORACULO — 2026-10-30T13:37:06-0300
- [NOTA] 02-TASK-SESSAO — 2026-10-30T21:03:53-0300
- [NOTA] 03-TASK-LICOES — 2026-10-30T21:03:53-0300
- [NOTA] 05-TASK-TESTE-DOR — 2026-10-30T21:03:53-0300
- [REJECT] 05-TASK-TESTE-DOR — 2026-10-30T21:43:28-0300
- [PASS] 02-TASK-SESSAO — 2026-10-31T14:02:15-0300
- [PASS] 03-TASK-LICOES — 2026-10-31T14:02:15-0300
- [NOTA] 04-TASK-CONSOLIDATE — 2026-10-31T14:02:24-0300
- [REJECT] 05-TASK-TESTE-DOR — 2026-10-31T14:33:20-0300
- [PASS] 04-TASK-CONSOLIDATE — 2026-10-31T15:05:17-0300
- [PASS] 05-TASK-TESTE-DOR — 2026-11-01T12:46:01-0300
- [NOTA] 06-TASK-TEXTOS — 2026-11-01T12:46:09-0300
- [PASS] 06-TASK-TEXTOS — 2026-11-01T15:56:20-0300
- [NOTA] 07-TASK-VERSAO — 2026-11-01T15:56:20-0300
- [PASS] 07-TASK-VERSAO — 2026-11-18T21:36:46-0300
- [NOTA] 08-TASK-QA — 2026-11-18T21:37:31-0300
- [PASS] 08-TASK-QA — 2026-11-19T19:43:45-0300
- [NOTA] 09-TASK-REVIEW — 2026-11-19T19:43:59-0300
- [PASS] 09-TASK-REVIEW — 2026-11-19T19:49:18-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter29: CA-01..CA-09 que falham no HEAD | ORACULO | — | DONE | PASS |
| 02-TASK-SESSAO | Save da árvore guarda did/next/blocked/decision; commit e checkpoint na árvore | CORRECAO | G1 | DONE | PASS |
| 03-TASK-LICOES | Lições e promoções ilegíveis recusam em vez de virar lista vazia | CORRECAO | G2 | DONE | PASS |
| 04-TASK-CONSOLIDATE | cs-mem consolidate e backfill leem o log e as tasks da árvore | CORRECAO | G2 | DONE | PASS |
| 05-TASK-TESTE-DOR | Teste que não roda nunca é vermelho; runner .NET pela stack; FIX roda o proving-test | CORRECAO | G3 | DONE | PASS |
| 06-TASK-TEXTOS | Textos e docs ensinam o formato do test-id e o save da árvore | CORRECAO | G3 | DONE | PASS |
| 07-TASK-VERSAO | 0.17.0: VERSION, migração (harness + emit) e docs do upgrade | CORRECAO | G1 | DONE | PASS |
| 08-TASK-QA | QA da iter29: portão completo e matriz CA a CA | QA | — | DONE | PASS |
| 09-TASK-REVIEW | Revisão isolada da iter29 | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Oraculista: Claude Code `general-purpose` · opus, contratado pelo /rh (ficha `local/tech-lead/iter29/ficha-oraculista.txt`,
  conferida), 2026-10-30; agente separado de qualquer corretor. Escreveu só os 3 arquivos permitidos (snapshot: `git
  status` só com `campanhas/iter29/` novo e a linha da abertura no `campanhas/README.md`; produto sem diff).
- Arquivos: `ESPEC.md` (cenário/motivo/classe por teste; formato do `dotnet` falso: vermelho exit 1, "No test matches"
  exit 0, verde exit 0), `test_iter29.py` (TestCA01..TestCA09, 62 testes; alvos emitidos em árvore + board plano pelo
  fixture; PATH sem nenhum `dotnet` real), `base.txt`.
- Medida no HEAD (reprodução do tech-lead, `local/tech-lead/iter29/01-TASK-ORACULO/verif-*.txt`): `python3` 3.13 → Ran 62,
  failures=40, 0 ERROR; `/usr/bin/python3` 3.9 → Ran 62, failures=40, 0 ERROR; os 40 FAIL são os mesmos nos 2 Pythons e
  iguais aos 40 D do base.txt; 22 R ok.
- Congelado pelo tech-lead com os 3 arquivos → `497b1ef2b8ec`; `oracle verify` intacto.
- Achados do oraculista (CONFIRMADOS por ele):
  1. CA-01 × medida: o board plano NÃO recusa quebra de linha — `_one_line` (`session.py:112-118`) junta as linhas; só
     recusa vazio/ausente e > 240 caracteres. O teste trava "mesmo RC do board plano, medido ao vivo" (a frase "recusa"
     do CA-01 vale como "igual ao board plano").
  2. CA-02 × medida: na árvore, `cs-state autonomy start --feature|--story` sai RC 1 "inexistente" (`autonomy.py:60`); o
     checkpoint (`engine.py:1659-1662`) só dispara com `.swarm/.engine/autonomy.json` ativo, que nenhuma CLI cria na
     árvore. O D do checkpoint usa o mandato escrito à mão na forma do `autonomy.start` (o F2 se reproduz pela CLI do
     accept). Candidato ao BACKLOG: o `autonomy start` da árvore.
  3. CA-04: nenhum código grava `applied: true` (só `applied: False`, `mem.py:884`); cobertas as 3 escritas da E2.
  4. PRÉ-EXISTENTE (CA-05): o `backfill_episodes` passa o evento cru ao `episode_from_event`, que só reconhece a forma de
     episódio — mesmo no board plano, sem `episodes.jsonl`, o backfill reconstrói 0. O D da árvore exige > 0 quando faltam
     (a correção precisa converter o evento como o `_episode_view`).
  5. Os textos emitidos `.claude/skills/new-task|new-story/SKILL.md` repetem a linha `--failing-test` dos templates.
  6. PRÉ-EXISTENTE fora do escopo: `guard-privacidade.sh` do projeto acusa 22 achados em
     `evals/fixtures/py-billing/repo/tests/fixtures/legacy-dotnet/obj/` (gitignored, não versionados).
- Limites e lacunas declarados: os D verdes com uma entrega correta são desenho, não medida; a saída do `dotnet test` real
  não foi medida (MTP pode sair 8 em "nenhum caso"); o CA-08 exige os formatos nos 7 textos do Escopo, inclusive o
  `docs/06` (dump do `--help`); o alvo .NET "sem marcador Python" apaga os `.py` fora de `.swarm/` e `.claude/`.
- Custo: `custo.py registrar` → 79 turnos (opus).

### Handoff 02-TASK-SESSAO
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-30, na cópia `local/work/iter29/`, em
  paralelo com a 03 e a 05 (arquivos disjuntos). Retorno em `local/tech-lead/iter29/agentes.txt` (ids) e no chat.
- Arquivos (snapshot conferido: só os permitidos; produto vivo intacto): `scripts/harness/engine/session.py`
  (`tree_save` recebe did/next/blocked/decision/commit/auto — helpers `_tree_fields`, `_tree_episode`; campos no
  carimbo FORA dos 8 blocos; episódio "sessão salva"; `--commit` só do carimbo novo; `tree_load` mostra
  fez/próximo/bloqueio/decisão antes dos blocos, também no `--brief`), `scripts/harness/engine/autonomy.py`
  (`checkpoint` na árvore chama `tree_save`, sem `resume.json5`), `scripts/harness/tests/test_iter29_sessao.py` (novo, 5).
- Resultado por CA: CA-01 PASS (TestCA01 6/6), CA-02 PASS (TestCA02 5/5), python3 3.13 e /usr/bin/python3 3.9. RED: não
  observado pelo executor; o vermelho do HEAD é o do base.txt (6+5 → 4+3 D FAIL).
- Régua (tech-lead, `local/tech-lead/iter29/regua-020305/`, cópia 02+03+05): harness 513 OK (16 skip) e memory 66 OK nos
  2 Pythons; oráculo iter29 54/62 (restam só CA-05/08/09, das tasks 04/06/07); D-35 antecipado: 15 oráculos antigos
  IGUAIS ao HEAD. Privacidade 0; nenhum `def` removido.
- Revisor: Claude Code `general-purpose` · opus (área sensível), instância isolada que não executou → APPROVED (testou
  à parte: save sem argumentos com as chaves de hoje; `--commit` com outro arquivo em stage leva só o carimbo; recusa
  sem gravar; `load --brief` JSON válido). Snapshot pós-revisor: nada escrito.
- MENOR (ressalvas): (1) na árvore, `save --commit` SEM did/next grava e commita carimbo sem campos (o board plano
  recusa) — desenho "sem argumentos = como hoje"; (2) RC do `git commit` ignorado (paridade com o board plano; sem aviso).
- Limites: o checkpoint na árvore só dispara com mandato escrito à mão (nenhuma CLI o cria — achado do oráculo); o
  `_tree_episode` não faz `makedirs` (alvo sem `.swarm/memory/` perde o episódio em silêncio, como o try do plano).

### Handoff 03-TASK-LICOES
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-30, na cópia `local/work/iter29/`, em
  paralelo com a 02 e a 05 (arquivos disjuntos).
- Arquivos (snapshot conferido: só os permitidos; produto vivo intacto): `scripts/memory/mem.py` (`_read_json_strict`:
  ausente = `{}`, ilegível/0 bytes/não-objeto = ValueError com caminho e motivo; `load_lessons` e `_load_promotions` o
  usam; pré-checagem das promoções em `retract` e no `--supersedes` antes de gravar; `inject_lessons(strict=False)` com
  `strict=True` só no CLI — o brief do motor segue tolerante, só leitura), `scripts/memory/tests/test_iter29_licoes.py`
  (novo, 4).
- Resultado por CA: CA-03 PASS (TestCA03 10/10), CA-04 PASS (TestCA04 4/4), nos 2 Pythons. RED: parcial (2 falhas
  observadas depois do 1º passo); o vermelho do HEAD é o do base.txt.
- Régua (tech-lead, `local/tech-lead/iter29/regua-020305/`): harness 513 OK e memory 66 OK nos 2 Pythons; oráculo 54/62
  (restam CA-05/08/09); D-35 antecipado IGUAL ao HEAD nos 15 oráculos. Privacidade 0; nenhum `def` removido.
- Revisor: Claude Code `general-purpose` · sonnet (memória; área não sensível), instância isolada → APPROVED: os 10
  pontos de escrita traçados (7 de lições, 3 de promoções) levantam antes de gravar; o laço multi-agente que aborta no
  1º ilegível só grava arquivos legíveis (não fere o RNF-04); o `except ValueError → RC 1` do `main` já existia.
  Snapshot pós-revisor: nada escrito.
- MENOR (ressalvas, PRÉ-EXISTENTES): (1) `retract` sem `--agent` com o arquivo ilegível diz "lição inexistente"
  (`_agent_of_lesson` engole o erro; RC 1, nada escrito); (2) `write_notebooks` pula em silêncio o caderno de agente
  ilegível (antes regenerava vazio — mais seguro agora, mas sem aviso).
- Para a 04 (mesmo `mem.py`): `load_lessons`/`_load_promotions` agora LEVANTAM em arquivo ilegível; use
  `_read_json_strict` se precisar da mesma semântica; mantenha a pré-validação das promoções antes do `save_lessons`.

### Handoff 04-TASK-CONSOLIDATE
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-10-31, na cópia `local/work/iter29/`, em
  paralelo com o ciclo 2 da 05 (arquivos disjuntos), depois da 03 (mesmo `mem.py`).
- Arquivos (snapshot conferido: só os permitidos; produto vivo intacto): `scripts/memory/mem.py` (`import hcore`;
  `_episode_view` — espelho do `engine._episode_view`, tolerante a op malformada, para evitar import circular;
  `_board_tasks` — árvore pela `hcore.load_board`, plano pelo `_read_json` de hoje; `backfill_episodes` lê
  `hcore.state_paths(root)["events"]` e converte o evento cru antes do `record_episode`; `consolidate` usa
  `_board_tasks`), `scripts/memory/tests/test_iter29_consolidate.py` (novo, 7).
- Resultado por CA: CA-05 PASS (TestCA05 5/5) e TestCA03/04 seguem verdes, nos 2 Pythons. RED observado: os 2 D do CA-05
  ("0 not greater than 0", "0 not greater than or equal to 1").
- Régua (tech-lead, `local/tech-lead/iter29/regua-0405/`, cópia 02+03+04+05c2): harness 524 OK (16 skip) e memory 73 OK
  nos 2 Pythons; oráculo iter29 56/62 (restam só CA-08/09, das tasks 06/07); D-35: 15 oráculos antigos IGUAIS ao HEAD.
  Privacidade 0; nenhum `def` removido.
- Revisor: Claude Code `general-purpose` · sonnet, instância isolada → APPROVED, sem findings: board plano com os caminhos
  de hoje (RNF-02); o backfill de evento cru no plano é correção do bug PRÉ-EXISTENTE (sem `episodes.jsonl` reconstruía
  0), não regressão; `record_episode` idempotente por seq; `_episode_view` fiel campo a campo ao do motor; campos da task
  M2 lidos com `.get`. Snapshot pós-revisor: nada escrito.
- Observações (sem severidade): `_board_tasks` engole `StateError` na árvore (projeção corrompida = "sem tasks", sem
  aviso — o goal pede tolerância); `_episode_view` duplicado precisa acompanhar o do `engine.py`.

### Handoff 05-TASK-TESTE-DOR
- Ciclo 1: Claude Code `general-purpose` · sonnet, 2026-10-30 → `TEST_FORMATS`, `detect_stack`, `resolve_test_why`,
  `not_executed_problem`, `cfg["_root"]` em `load_config`; `run_test` sem id cru; DoR do BUG/FIX classifica "executou?".
  Revisor opus → CHANGES_REQUESTED: F1 BLOQUEANTE (regex "nenhum caso" casando saída com teste executado: dotnet
  multi-projeto e "Subtotal: 0" Python), F2 BLOQUEANTE (ambíguo rebaixando o AC da US a `verification_command` em
  silêncio), F3/F4 MENOR (`auto.py` com id cru no ambíguo; `detect_stack` sem cache). `[REJECT]`.
- Ciclo 2: instância NOVA · opus, 2026-10-31 → decisão do tech-lead (`local/tech-lead/iter29/05-TASK-TESTE-DOR/
  findings-ciclo1.md`): fora do DoR o ambíguo devolve o comando de hoje (wrapper `resolve_test`; F3 sem tocar `auto.py`),
  no DoR pede `cmd:` (BUG, FIX, US da árvore, story do plano); `_EXECUTED_RX`; memo do `detect_stack`. RED observado
  (7 F + 1 E). Revisor opus (instância nova) → CHANGES_REQUESTED: R1 BLOQUEANTE (prova de execução só nos últimos 1500
  bytes: dotnet com 4+ projetos volta a "nenhum caso"), R2/R3 MENOR (pytest `-k` sem caso; `.csproj` de fixture deixava a
  fixture Python canônica `py-billing` ambígua). `[REJECT]`.
- Ciclo 3: instância NOVA · opus, 2026-10-31 → decisão do tech-lead (`findings-ciclo2.md`): classificação sobre a saída
  INTEIRA no `run_cmd` (chaves novas `cases_ran`/`no_case`; `tail` de 1500 bytes inalterado); pytest exit 5/"0 selected"
  = nenhum caso; a varredura de stack ignora fixtures/terceiros/exemplos e só aceita marcadores fortes de Python. RED
  observado (6 F + 3 E). 2 expectativas do teste do ciclo 1 invertidas pela decisão R3 (conferidas pelo revisor).
- Arquivos finais (snapshot conferido: só os permitidos; produto vivo intacto): `scripts/harness/engine/hcore.py`,
  `scripts/harness/engine/engine.py`, `scripts/harness/engine/tree.py`, `scripts/harness/tests/test_iter29_teste_dor.py`
  (33 testes).
- Resultado por CA: CA-06 PASS (TestCA06 11/11), CA-07 PASS (TestCA07 10/10), nos 2 Pythons.
- Régua (tech-lead, `local/tech-lead/iter29/regua-05c3/`): harness 536 OK (16 skip) nos 2 Pythons; oráculo iter29 56/62
  (restam só CA-08/09, das tasks 06/07); D-35: 15 oráculos antigos IGUAIS ao HEAD. Privacidade 0; nenhum `def` removido.
- Revisor do ciclo 3: Claude Code `general-purpose` · opus, instância nova → APPROVED: R1 medido com 3/10/50 assemblies e
  94 MB de saída; chaves novas não chegam a nenhuma evidência gravada (todos os consumidores fazem whitelist) e o
  `output_sha256` é o mesmo; F1–F4 não desfeitos. Snapshot pós-revisor: nada escrito.
- MENOR (ressalvas): (1) PRÉ-EXISTENTE — erro de build .NET ("1 Error(s)") ou de coleta pytest ("1 error") conta como
  execução e o BUG é aceito com vermelho falso (no HEAD qualquer exit ≠ 0 era aceito; mudar exige decisão de produto);
  (2) REGRESSÃO de custo — a classificação da saída inteira entra no `duration_s` gravado (~1 s por 10 MB de saída).
- Limites: sem `dotnet` real (RNF-03); alvo só com `.py` solto e um `.csproj` fora das pastas ignoradas vira "net" (desenho
  decidido, sem teste); `_STACK_CACHE` pode envelhecer dentro de um processo longo (a CLI é um processo por comando).
- Para a 06: mensagens de recusa terminam em `engine.TEST_FORMATS`; regra de stack: .NET = `.sln`/`.csproj`; Python =
  pyproject/setup.py/setup.cfg/requirements*.txt/Pipfile ou `__init__.py`/`test_*.py`/`*_test.py`; pastas de fixture,
  terceiros e exemplos ignoradas; as duas stacks = ambíguo ⇒ o DoR pede `cmd:`.

### Handoff 06-TASK-TEXTOS
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-11-01, na cópia `local/work/iter29/`.
  Ajuste do MENOR da revisão: instância NOVA `general-purpose` · sonnet, só `docs/02-harness.md`.
- Mudou (snapshot conferido: só estes 9; produto vivo intacto): `assets/templates/product-process.md` (linha com os 4
  formatos após o exemplo FIX), `assets/templates/state/new-story.md` e `new-task.md` (3 linhas de formatos sob o FIX),
  `assets/templates/session-save.md` (+1 linha: na árvore did/next/blocked/decision aparecem no `load`),
  `references/harness.md` (formatos de `<test>`), `docs/02-harness.md` (parágrafo de formatos, stack, ambíguo ⇒ `cmd:` e
  recusas, DEPOIS da tabela de DoR), `docs/05-sessao-e-retomada.md` (save da árvore), `docs/06-referencia-cli.md` (formatos
  em `new story`; parágrafo da árvore em `cs-session save`; caixas de `--help` intactas — a CLI não mudou),
  `docs/10-arvore-de-estado.md`. `orchestrator.md` não tocado.
- Resultado por CA: CA-08 PASS (TestCA08 4/4 nos 2 Pythons). RED observado (2 D FAIL: 20 problemas nos 7 textos; seção do
  save sem árvore/load).
- Régua completa (tech-lead, `local/tech-lead/iter29/regua-06/`): 17 suítes × 2 Pythons VERDE (harness 536, emit 78,
  doctests 19, upgrade 68, harness-dev 76, evals 10…); oráculo iter29 58/62 (restam só os 4 D do CA-09, da 07); D-35: 15
  oráculos antigos IGUAIS ao HEAD. Depois do ajuste: TestCA08 4/4 e doctests 19 nos 2 Pythons; diff do `docs/02` × HEAD =
  só a inserção do parágrafo depois da tabela. Privacidade 0.
- Revisor: Claude Code `general-purpose` · sonnet (texto; área não sensível), instância isolada → APPROVED; conferiu na CLI
  da cópia num alvo em árvore: save/load com fez/próximo antes dos 8 blocos (também no `--brief`); BUG com id não resolvido
  e com `cmd:` inexistente (127) recusando com os formatos; flags citadas existem. MENOR (CORRIGIDO no ajuste): o parágrafo
  do `docs/02` estava no meio da tabela de DoR. Snapshot pós-revisor: nada escrito.
- Observação do revisor (PRÉ-EXISTENTE, candidato ao BACKLOG): num alvo Python, teste inexistente em formato válido
  (`tests.test_nada.X.y`, `tests/test_nada.py::t`) é aceito como vermelho no DoR (o import/arquivo ausente executa e falha);
  nenhum texto promete recusar isso.
- Para a 07: a 0.17.0 troca os textos emitidos (`new-story`/`new-task` SKILL.md com os formatos; `session-save` com a linha
  da árvore) — a migração leva a ação `emit` (CA-09 `test_ca09_textos_emitidos_novos`).

### Handoff 07-TASK-VERSAO
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-11-01, na cópia `local/work/iter29/`.
  Ajuste D-60: instância NOVA `general-purpose` · sonnet, só `scripts/upgrade/tests/test_iter28_upgrade.py`.
- Mudou (snapshot conferido em 2026-11-18 contra `07-TASK-VERSAO/antes.json`: só os 6 Arquivos permitidos; produto vivo
  intacto): `VERSION` 0.16.0→0.17.0; `README.md` (linha da versão); `references/migrations.json5` (`version` do
  catálogo + UMA entrada `to: "0.17.0"` no fim com `harness` + `emit`, sem `item-status`; diff só acrescenta, histórico
  intacto); `docs/09-upgrade.md` (seção "Migração 0.17.0": o que muda no alvo; config do alvo não muda para o runner
  .NET); `scripts/upgrade/tests/test_iter29_upgrade.py` (7 testes, relativos à VERSION);
  `scripts/upgrade/tests/test_iter28_upgrade.py` (D-60: 2 testes ancorados na 0.16.0, sem mudar asserção).
  O snapshot também acusou 11 arquivos em `evals/fixtures/py-billing/repo/tests/fixtures/legacy-dotnet/obj/`: restore
  da extensão C# do VS Code (gerados 2026-11-18 20:07–20:13, antes da régua; `.gitignore` `**/obj/`) — não é da task.
- Resultado por CA: CA-09 PASS (oráculo iter29 INTEIRO 62/62 nos 2 Pythons — os 4 D do CA-09 que restavam na 06 passam).
- Régua completa (tech-lead, 2026-11-18, `local/tech-lead/iter29/regua-07/`; a de 2026-11-01 foi interrompida com a
  sessão e refeita): 17 suítes × 2 Pythons VERDE (harness 536, upgrade 75, emit 78, memory 73, probes 78, scan 90,
  team 61, stage 51, harness-dev 76, doctests 19, cslib 17, verify 13, panel 11, evals 10, interview 8, sanitize 8,
  facts 6). D-35 antecipado: 14 oráculos antigos IGUAIS ao HEAD (iter10 e iter15 com as falhas pré-existentes de
  sempre, B-61); iter28 DIFERENTE em 1 teste (`TestCA07.test_ca07_versao_e_uma_entrada_nova_no_catalogo`: `2 != 1`
  entradas acima da 0.15.0) → founder escolheu mudança oficial (D-62): patch + PORQUE em
  `campanhas/iter28/oraculo/mudanca-oficial/`, oráculo iter28 48/48 no HEAD e na cópia nos 2 Pythons
  (`local/tech-lead/iter29/mo-iter28/evidencia.txt`), sonda negativa reprova (`sonda.txt`), recongelado 13febe6a6497,
  `oracle verify` intacto. Privacidade: 0 achados fora de `obj/` (22 em `obj/`, ignorados pelo git).
- Revisor: Claude Code `general-purpose` · sonnet (versão/docs; área não sensível), instância isolada → APPROVED sem
  findings (2026-11-01); snapshot pós-revisor: nada de produto mudou desde então.
- Limites: o D-35 da iter28 só foi visto pela régua do tech-lead, não pelo executor nem pelo revisor (nenhum dos dois
  roda oráculos antigos). Achado de harness para o BACKLOG: `tech_lead.py snap --out X --comparar Y` ignora o
  `--comparar` em silêncio e sai 0 (a conferência só compara sem `--out`).
- Para a 08: o portão roda o oráculo da iter28 JÁ com a D-62; a lista da QA inclui só arquivos do produto (o oráculo é
  `campanhas/**`, fora da cópia limpa).

### Handoff 08-TASK-QA
- Executor: tech-lead (portão longo sob o tech-lead com `caffeinate -i`, nunca em subagente — B-70a); a medição é
  mecânica e a matriz sai do `unittest -v` do oráculo congelado, sem julgamento de agente.
- Lista (B-86b): `local/tech-lead/iter29/08-TASK-QA/lista.txt`, 25 caminhos = união exata dos Arquivos permitidos das
  CORRECAO 02–07, todos alterados na cópia × HEAD; nada mudou fora do escopo (o "26" do RESUME era estimativa). A lista
  testada (`local/portao-iter29/arquivos.txt`) é igual a ela.
- Portão: `local/portao-iter29/portao.out` — HEAD 2e7de6d, de 2026-11-18 21:37 a 2026-11-19 (a máquina dormiu sem
  carregador e o portão retomou ao acordar — B-70b; nenhum teste reprovou) → `RESULTADO: VERDE` + `FIM`. 17 suítes ×
  2 Pythons (3.13.3 e 3.9.6) OK (harness 536, upgrade 75, emit 78, memory 73, probes 78, scan 90, team 61, stage 51,
  harness-dev 76, doctests 19, cslib 17, verify 13, panel 11, evals 10, interview 8, sanitize 8, facts 6); 14 oráculos
  × 2 Pythons OK (iter29 62, iter13 20, iter16 48, iter18 38, iter19 39, iter20 24, iter21 64, iter22 9, iter23 41,
  iter24 22, iter25 21, iter26 51, iter27 84, iter28 48 — este já com a mudança oficial D-62); 0 `def` removido
  (nenhuma linha `REMOVIDA`). Skips só os de sempre (harness 16, upgrade 7, scan 1).
- D-35 (`08-TASK-QA/d35.txt`): iter10 e iter15 contra o HEAD × a cópia testada pelo portão, nos 2 Pythons: IGUAIS
  (iter10 failures=20 errors=1 skipped=4; iter15 failures=4 — as pré-existentes do B-61). Nenhum teste que passa no
  HEAD falha.
- Matriz CA a CA (`08-TASK-QA/matriz.txt`, oráculo iter29 contra a cópia testada, 2 Pythons):
  CA-01 6/6 · CA-02 5/5 · CA-03 10/10 · CA-04 4/4 · CA-05 5/5 · CA-06 11/11 · CA-07 10/10 · CA-08 4/4 · CA-09 7/7
  = 62/62 PASS. `oracle verify` da iter29: intacto. VERSION da cópia: 0.17.0.
- Veredito: **ACCEPT**.
- Limites: a régua não mede uso real num alvo; a privacidade acusou 22 achados só em `obj/` da fixture .NET (restore
  da extensão C# do VS Code, ignorado pelo git), 0 nos arquivos da feature.

### Handoff 09-TASK-REVIEW
- Revisor: Claude Code `general-purpose` · opus (roteamento `modelo --papel review`), instância NOVA que nunca executou
  nada na feature, 2026-11-19; 37 turnos (custo registrado em `logs/custo.jsonl`). Independência: revisão por instância
  isolada, não humana.
- Base: HEAD 2e7de6d + cópia `local/work/iter29/codebase-specialists`; 33 arquivos examinados (os 25 da lista, oráculo
  iter29, oráculo e mudança oficial da iter28 e, só para traçar chamadores, cmds.py, state.py, install.py, brief.py,
  selftest.py).
- Matriz: CA-01..CA-09 PASS (oráculo iter29 reexecutado pelo revisor: 62/62 nos 2 Pythons + leitura do código com
  arquivo:linha); RNF-01..RNF-05 PASS. RNF-03 medido com um `dotnet`-armadilha no PATH (esta máquina tem `dotnet` real):
  0 chamadas nas 4 suítes novas e no `test_iter28_upgrade`. D-62 conferida: troca "uma única entrada" por 4 exigências
  mais fortes; D-60 só ancora na 0.16.0, sem asserção mais fraca; nenhum skip novo.
- Findings (nenhum BLOQUEANTE):
  1. MENOR · REGRESSÃO · CONFIRMADO — `scripts/memory/mem.py:852-856` (efeito em `cmds.py:629-634`/`state.py:902-908`):
     com o arquivo de lições ilegível, `cs-state verify <task>` morre com traceback (exit 1) em vez de recusa limpa; no
     HEAD seguia sem checar. Falha fechada, de acordo com o CA-03; a mensagem é que é ruim. `cmds.py` está fora do
     escopo ⇒ BACKLOG.
  2. MENOR · REGRESSÃO · CONFIRMADO — `mem.py:722-730`: no board plano SEM `episodes.jsonl`, o backfill passa a converter
     eventos crus (antes 0). Diverge da letra "board plano igual a hoje" do CA-05, mas é a correção de um bug
     pré-existente (Handoff da 04) e, com os episódios gravados ao vivo, o resultado é idêntico. Só registro.
  3. MENOR · PRÉ-EXISTENTE · CONFIRMADO — `engine.py:174-175`: num alvo Python, id pontilhado inventado vira "Ran 1 test …
     FAILED (errors=1)" e o DoR do BUG aceita como vermelho (o HEAD já aceitava; a observação da 06 já apontava). BACKLOG.
- Veredito: **APPROVED**.
- Conferência do tech-lead: `tech_lead.py snap --comparar 09-TASK-REVIEW/pre-review.json` → nada mudou; `git status`
  igual exceto este arquivo (marcação IN_PROGRESS pelo tech-lead). O revisor só gravou fora do projeto (scratchpad e
  alvo `mktemp -d` apagado).
- Limites (do revisor): não rodou o portão inteiro (leu o `portao.out`); finding 1 traçado por leitura, sem rodar
  `cs-state verify` de ponta a ponta; .NET só com `dotnet` falso (RNF-03).

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-10-29T23:01:00-0300
- Demanda: "Sigo com sua recomendação: B-50 (perda de dados) + B-81(a) (consolidate no modo árvore) + B-48 (falso verde do teste .NET no DoR)"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-10-29T23:02:49-0300
- Produzido: problema enunciado; FEATURE-ID iter29
- Itens aprovados: 1: lições ilegíveis ⇒ recusa exit 1 sem escrever; 2: 127/runner inexistente nunca vermelho + dotnet test --filter em alvo .sln/.csproj + textos com o formato; 3: did/next/blocked/decision no carimbo da sessão da árvore, mostrados no load
- Aprovação: "ok"
- Sha: caa6cc50810b6eddc44e72126d4c7516efa3c33cc4847b1208daed24e62bcb6b
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-10-29T23:12:57-0300
- Produzido: investigação medida: F1–F11 (F12 descartado), 5 provas reproduzíveis
- Medido: sessão 5 pontos (muda 3); lições 7+3 escritas (muda 10); consolidate 3 leitores (muda 3); teste no DoR 7 pontos (muda 5); textos test-id 4 (muda 4); provas: 4 marcas perdidas, 5→1 lições, consolidate 0/0/0, BUG inventado BRIEFED
- Aprovação: "ok"
- Sha: d1fba3d8fe09f2d84077a940be4109aea31a80a2255975a8cb4c8c7f62124388
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-10-29T23:18:21-0300
- Produzido: FEATURE.md: 9 CAs, 5 RNFs, escopo 23 caminhos, versão 0.17.0
- Aprovação: "ok"
- Sha: 0d0d5788fa27620290859e92c895a9c8548bc441be95285d2b10a6eeaf94f6a4
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-10-30T13:05:28-0300
- Produzido: 9 tasks (1 ORACULO, 6 CORRECAO em G1..G3, QA, REVIEW); contrato completo PASS; sonda OK
- Aprovação: "ok"
- Sha: 8b90e8b1c434e4353a9e77c0bc553d5ece68ff9d94f49be9930d5cdd822a530c
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-10-30T13:06:48-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: 89e7f709df7f27e4b4a628e3c38b0ccf2a460ef70423754e536f7ea097fd67d5
- Próxima: oráculo por agente separado

### Abertura · 2026-10-30T13:06:51-0300
- Campanha: campanhas/iter29
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter29 · etapa do motor: decisao · rodada: 0
- critério de parada: Oráculo iter29 100% verde (CA-01..CA-09) em python3 e /usr/bin/python3; oráculos iter13, iter16, iter18..iter28 inteiros verdes; iter10/iter15 sem regressão contra o HEAD (D-35); suítes do produto e harness-dev verdes; 0 `def` removido; VERSION 0.17.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/harness/engine/session.py, scripts/harness/engine/autonomy.py, scripts/harness/engine/engine.py, scripts/harness/engine/tree.py, scripts/harness/engine/hcore.py, scripts/memory/mem.py, scripts/harness/tests/test_iter29_*.py, scripts/memory/tests/test_iter29_*.py, scripts/upgrade/tests/test_iter29_*.py, assets/templates/product-process.md, assets/templates/session-save.md, assets/templates/state/new-story.md, assets/templates/state/new-task.md, references/harness.md, references/migrations.json5, docs/02-harness.md, docs/05-sessao-e-retomada.md, docs/06-referencia-cli.md, docs/09-upgrade.md, docs/10-arvore-de-estado.md, VERSION, README.md, scripts/upgrade/tests/test_iter28_upgrade.py

## Oráculo
- `campanhas/iter29/oraculo/ESPEC.md`
- `campanhas/iter29/oraculo/test_iter29.py`
- `campanhas/iter29/oraculo/base.txt`

## Decisões técnicas
- **D-58/D-59 (desenho):** os campos da sessão ficam FORA dos 8 blocos do carimbo, porque os oráculos iter10/iter19
  travam os 8 blocos e o bloco 5 exige comando por linha; a detecção da stack .NET fica no motor, porque o `install`
  não regrava `test_runners` de alvo já instalado; arquivo de lições com 0 bytes é ilegível; o oráculo prova o .NET
  com um `dotnet` falso no PATH (o portão não pode depender do `dotnet` real).
- **05, ciclo 2:** fora do DoR, stack ambígua devolve o comando de hoje (wrapper `resolve_test`); no DoR, pede `cmd:`
  explícito — rebaixar em silêncio o AC a `verification_command` era o BLOQUEANTE do ciclo 1.
- **05, ciclo 3:** a classificação "executou?" olha a saída INTEIRA no `run_cmd` (chaves `cases_ran`/`no_case`), não os
  últimos 1500 bytes: com 4+ projetos .NET a prova de execução ficava fora da janela. A varredura de stack ignora
  fixtures, terceiros e exemplos e só aceita marcadores fortes de Python.
- **D-60:** `test_iter28_upgrade.py` entrou no escopo da 07 para ancorar na 0.16.0 os 2 testes que comparavam com a
  VERSION atual (sem mudar asserção).
- **D-62:** mudança oficial no oráculo congelado da iter28 pelo mesmo defeito: o teste da entrada de catálogo passa a
  ancorar na entrada `to: "0.16.0"` (a primeira acima da 0.15.0) e na cadeia que chega à VERSION.
- **D-61:** QA + REVIEW APPROVED valem como o aceite do founder; o tech-lead segue até o commit, parando em vermelho,
  BLOQUEANTE e na `frase conferir`.

## Aprendizados
- **Teste ancorado na "VERSION atual" quebra a cada versão.** Custou duas paradas nesta feature (D-60 no teste de
  upgrade, D-62 no oráculo da iter28). Regra para oráculos e testes de versão: ancorar na versão que a feature
  entrega, nunca em "a única/última entrada".
- **O D-35 antecipado pega o que executor e revisor não veem:** nenhum dos dois roda oráculos antigos; a quebra da
  iter28 só apareceu na régua do tech-lead. Mantê-lo na régua de toda task que mexe em versão/migração.
- **Janela de saída é armadilha de classificação:** decidir "rodou ou não rodou" pelos últimos N bytes falha com
  saída grande (05, ciclos 1 e 2). Os revisores opus pegaram os dois BLOQUEANTES, medindo com 3/10/50 assemblies.
- **Sessão interrompida no meio da régua:** a régua da 07 ficou com arquivos vazios; o RESUME dizia "rodando". O
  briefing deve conferir se a saída existe antes de mandar "ler".
- **Máquina dormindo:** o portão levou ~22 h porque o Mac dormiu sem carregador; `caffeinate -i` não impede o sono por
  bateria/tampa (B-70b).
- **IDE gera arquivos na fixture:** a extensão C# do VS Code fez restore em `evals/.../legacy-dotnet/obj/` (com o
  caminho da home) — o snapshot e o guard de privacidade acusam; fora do git.
- **`tech_lead.py snap --out X --comparar Y`** ignora o `--comparar` e sai 0: conferência que parece verde sem
  comparar (candidato ao BACKLOG).
- **Fechamento da campanha:** o motor exige um relatório por frente do PLANO (sessao, memoria, teste-dor) antes de
  `done correcao`, e o `campanha.py fechar` grava uma execução SEM nota que esconde a execução com nota (o motor usa a
  mais recente por alvo/config). Resolvido gerando as frentes dos Handoffs e registrando a execução final com
  `--grading` (62/62); o script poderia aceitar `--grading`.
- **Senha esquecida (D-63):** não há recuperação, e trocar a senha invalida as assinaturas antigas. A iter29 fechou
  com a conferência da campanha PENDENTE como exceção. Vale um aviso no `script-aprovacao.sh`: guardar a senha num
  gerenciador antes de aprovar.

## Arquivos da feature
- `scripts/harness/engine/session.py`
- `scripts/harness/engine/autonomy.py`
- `scripts/harness/tests/test_iter29_sessao.py`
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter29_licoes.py`
- `scripts/memory/tests/test_iter29_consolidate.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/tree.py`
- `scripts/harness/tests/test_iter29_teste_dor.py`
- `assets/templates/product-process.md`
- `assets/templates/session-save.md`
- `assets/templates/state/new-story.md`
- `assets/templates/state/new-task.md`
- `references/harness.md`
- `docs/02-harness.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/10-arvore-de-estado.md`
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter29_upgrade.py`
- `scripts/upgrade/tests/test_iter28_upgrade.py`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
