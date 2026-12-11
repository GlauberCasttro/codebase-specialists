# iter34 — O pacote instalado fecha o próprio ciclo sem furar o guard

## Resumo
O pacote instalado num alvo passa a fechar o próprio ciclo sem furar o guard (B-113, B-115, B-116, B-118..B-122):
o pacote leva e mede `scripts/*/tests` e `evals/reference` (sem eles, NOT_RUN — nunca PASS); o pre-agent libera
baseline/exame do validate (`validate.2|3`) com registro; o primeiro commit pós-init passa por atestado das
aprovações, sem kill-switch, e o guard recusa git de escrita com `CS_GUARD_OFF` no ambiente do comando; `git restore
--staged` liberado (o restore do worktree segue barrado); a task `--rapida` nasce com item de árvore e fecha/commita;
revisão recusada aparece no relatório; orientação aceitar → commit → fechar; o architect sempre tem `docs/adr/**`
(semente aceita pela sonda de existência sem arquivo). VERSION 0.20.0.

## Critérios de aceite
### CA-01 — verify do pacote mede
DADO o pacote gerado por `package.sh` instalado num alvo sintético, QUANDO roda o
  verify, ENTÃO G3, G9–G12 e G14–G16 executam suítes reais (nenhum "no tests"/ausente) e o pacote leva
  `scripts/*/tests/` e `evals/reference/`.
  Prova: `python3 -m unittest test_iter34.TestCA01`

### CA-02 — baseline/exame do validate despacha sem furar o guard
DADO um alvo com o guard instalado em validate,
  QUANDO o principal despacha o baseline/exame pela faixa da fábrica, ENTÃO o pre-agent libera com registro próprio no
  ledger; despacho de agente do time sem BRIEFED segue barrado.
  Prova: `python3 -m unittest test_iter34.TestCA02`

### CA-03 — primeiro commit pós-init passa sem kill-switch
DADO um alvo recém-instalado, QUANDO o commit leva só o
  harness emitido + aprovações + docs semeados atestados, ENTÃO o `check-diff --staged` passa; commit que mistura
  produto segue barrado; `CS_GUARD_OFF=1` no `check-diff` libera e registra no ledger (fora do modo autônomo).
  Prova: `python3 -m unittest test_iter34.TestCA03`

### CA-04 — task `--rapida` fecha e commita
DADO uma sessão trivial com task `--rapida` aceita, QUANDO commita o
  allowed_path e depois fecha, ENTÃO o commit passa e o `fechar` encontra o item.
  Prova: `python3 -m unittest test_iter34.TestCA04`

### CA-05 — revisão recusada aparece
DADO uma sessão em que `sessao revisar` foi recusado, QUANDO gera o relatório,
  ENTÃO a recusa consta no ledger e o relatório alerta "revisão tentada e recusada"; classe com `final_review` segue
  exigindo PASS.
  Prova: `python3 -m unittest test_iter34.TestCA05`

### CA-06 — `restore --staged` liberado só no índice
DADO o principal, QUANDO roda `git restore --staged X`, ENTÃO
  o pre-bash libera; `git restore X` ou `--staged --worktree` segue barrado; subagente segue sem git.
  Prova: `python3 -m unittest test_iter34.TestCA06`

### CA-07 — orientação na ordem certa
DADO uma task aceita, QUANDO o `aceitar` e o `fechar` imprimem orientação,
  ENTÃO o aceitar diz "commite o produto agora, depois feche" e cita `--resumo` obrigatório; o fechar diz que o commit
  seguinte leva só o estado movido; nenhuma das duas manda commitar o produto depois do fechar.
  Prova: `python3 -m unittest test_iter34.TestCA07`

### CA-08 — architect sempre escreve ADRs
DADO um repo sem `docs/`, QUANDO o time é derivado, ENTÃO o architect tem
  território `docs/adr/**` e tools de escrita (Write, Edit).
  Prova: `python3 -m unittest test_iter34.TestCA08`

## Linha do tempo
- 2026-12-08T15:27:02-0300 · inicio E0
- 2026-12-08T15:27:23-0300 · proposta E1
- 2026-12-08T15:31:27-0300 · aprovacao E1
- 2026-12-08T15:32:48-0300 · proposta E2
- 2026-12-08T15:35:01-0300 · aprovacao E2
- 2026-12-08T17:34:53-0300 · proposta E3
- 2026-12-08T17:35:16-0300 · aprovacao E3
- 2026-12-08T17:36:08-0300 · proposta E4
- 2026-12-08T17:38:08-0300 · aprovacao E4
- 2026-12-08T17:38:08-0300 · proposta E5
- 2026-12-08T17:42:30-0300 · aprovacao E5
- 2026-12-08T17:42:30-0300 · abertura abertura
- [NOTA] 2026-12-08T17:42:30-0300 — Abertura da feature iter34
- [PASS] 01-TASK-ORACULO — 2026-12-08T18:07:45-0300
- [PASS] 03-TASK-ARCHITECT-ADR — 2026-12-08T19:45:21-0300
- [PASS] 06-TASK-RAPIDA-ARVORE — 2026-12-08T19:47:59-0300
- [PASS] 07-TASK-SESSAO-ORIENTACAO — 2026-12-08T19:47:59-0300
- [PASS] 04-TASK-GUARD-VALIDATE-RESTORE — 2026-12-08T20:01:22-0300
- [PASS] 02-TASK-PACOTE-MEDE — 2026-12-09T20:43:36-0300
- [PASS] 05-TASK-COMMIT-BOOTSTRAP — 2026-12-09T22:39:18-0300
- [PASS] 08-TASK-QA — 2026-12-09T23:42:22-0300
- [PASS] 09-TASK-REVIEW — 2026-12-10T18:50:04-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter34 (8 CAs), por agente separado | ORACULO | — | DONE | PASS |
| 02-TASK-PACOTE-MEDE | Pacote leva tests/ e evals/reference; verify mede no alvo | CORRECAO | G2 | DONE | PASS |
| 03-TASK-ARCHITECT-ADR | Architect sempre com docs/adr/** e escrita | CORRECAO | G1 | DONE | PASS |
| 04-TASK-GUARD-VALIDATE-RESTORE | Faixa da fábrica no pre-agent e restore --staged no pre-bash | CORRECAO | G2 | DONE | PASS |
| 05-TASK-COMMIT-BOOTSTRAP | Primeiro commit pós-init por atestado; CS_GUARD_OFF registrado no check-diff | CORRECAO | G2 | DONE | PASS |
| 06-TASK-RAPIDA-ARVORE | Task --rapida nasce com item de árvore | CORRECAO | G3 | DONE | PASS |
| 07-TASK-SESSAO-ORIENTACAO | Revisão recusada com rastro; orientação aceitar → commit → fechar | CORRECAO | G3 | DONE | PASS |
| 08-TASK-QA | Portão e oráculo, CA a CA | QA | — | DONE | PASS |
| 09-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Entregue por oraculista separado (general-purpose, opus; 78 turnos, custo registrado): `campanhas/iter34/oraculo/ESPEC.md`
  + `test_iter34.py`, 8 classes, 23 testes (11 D = medem a entrega; 12 R = negativos/calibração).
- Conferência do tech-lead (2026-12-08): sem skip/expectedFailure; HEAD em python3 e /usr/bin/python3 → Ran 23,
  FAILED (failures=11), 0 ERROR — exatamente os 11 D, cada um pelo motivo do CA.
- Congelado: 845e536a299d.
- Lacunas declaradas: CA-01 por `package.sh --dry-run --worktree` + cópias da skill (não gera dist/); CA-02 marcador
  da faixa = general-purpose + `validate.2|3` na description + `current_stage == validate` (decisão do oráculo, no
  ESPEC); CA-03 sem docs semeados (nenhum semeador encontrado); G10 TestM2M3 errors=1 em 3.9 numa cópia (não investigado).

### Handoff 02-TASK-PACOTE-MEDE
- Executor sonnet, 4 ciclos (custo registrado): `package.sh` leva `scripts/*/tests/` e `evals/reference/` (sem
  __pycache__/.pyc) e o --help descreve a regra; `package_validar.py` `_proibido` aceita só `scripts/<pkg>/tests/**` e
  `evals/reference/**` e confere PROIBIDOS abaixo deles; `gates.py` dá NOT_RUN (rc 3, nunca PASS) para suíte ausente,
  "Ran 0" e todos os testes pulados, e para G3 sem controle; `test_harness_dev.py` (2 testes da regra nova, negativos
  ampliados — D-96); `tests/test_iter34_pacote.py` (5 testes).
- Revisão isolada (sonnet): APPROVED; 3 MENORES corrigidos no ciclo seguinte (brecha abaixo de tests/, suíte toda
  pulada, --help antigo). Sem termo privado nem caminho de usuário nos 175 arquivos novos do pacote; +~1,8 MB estimados.
- Evidência: TestCA01 PASS; test_iter34_pacote 5 OK; harness-dev 76 OK; scripts/verify 18 OK — nos 2 Pythons.

### Handoff 03-TASK-ARCHITECT-ADR
- Executor sonnet, 2 ciclos (custo registrado). `scripts/team/derive.py`: `docs/adr/**` acrescentado ao architect sempre
  que nenhum glob do território dele cobre `docs/adr` e nenhum outro agente o cobre; `scripts/team/tests/test_iter34_architect.py`
  (3 testes, incl. "sem docs e sem ops").
- Revisão isolada: ciclo 1 CHANGES_REQUESTED (MAIOR: README/pyproject ao architect sem ops ⇒ sem semente); ciclo 2
  APPROVED — teste novo falha com o derive.py do HEAD (2 falhas) e passa com a correção; roster idêntico ao HEAD em 4
  recortes com docs; sem dono duplo. MENOR (opcional): teste permanente do ramo "outro papel cobre docs/adr".
- Evidência: TestCA08 PASS nos 2 Pythons; suíte scripts/team 65 OK nos 2 Pythons.

### Handoff 04-TASK-GUARD-VALIDATE-RESTORE
- Executor sonnet, 2 ciclos (custo registrado): `bashscan.py` — `_restore_so_indice` em LISTA BRANCA (--staged/-S +
  --source=/-s REV, --, -p, -q, pathspecs; o resto é "tree"); `guard.py` — `_faixa_validate` (general-purpose +
  `validate.2|3 <agente>` + current_stage validate em projeto/execucao.json5) exige model, agente no elenco e ledger
  gravado (fail-closed); `tests/test_iter34_guard.py`.
- Revisão isolada (opus): ciclo 1 CHANGES_REQUESTED (BLOQUEANTE: `restore --staged --wor` reescrevia a árvore — provado
  em git real; MENORES: faixa sem model, ledger ignorado); ciclo 2 APPROVED — sondas --wor/--work/--worktree=/-SW/-WS
  barradas; `-S -s HEAD -W f` barrado; pre-bash nega escrita em execucao.json5 (4 formas). MENORES aceitos: `-S -s R`
  e `-S -` liberados mas falham no git sem tocar a árvore.
- Evidência: TestCA02 e TestCA06 PASS nos 2 Pythons; suíte harness 752 OK (skipped=16) nos 2 Pythons (executor, após a
  correção).

### Handoff 05-TASK-COMMIT-BOOTSTRAP
- Ciclos: 1 (sonnet) → revisão CHANGES (kill-switch pelo modelo, lavagem pelo approve) → 2 (sonnet, D-97) → revisão
  CHANGES (falso positivo `approve --check`, `python3 -m cs`) → 3 (opus) → revisão CHANGES (`-m cProfile cs.py
  approve` gravou; script criado no comando; `./x` sem `#!`; ofuscação) → 4 (opus; camada de terminal provada e
  RETIRADA porque o oráculo congelado CA-03 exige kill-switch sem terminal → B-127) → 4b → revisão APPROVED (opus).
- Arquivos: scripts/harness/engine/{bashscan.py, guard.py}, scripts/verify/gates.py (attest só de acceptance.json5),
  scripts/harness/tests/test_iter34_bootstrap.py (21 testes). attest.py sem mudança.
- Evidência (local/tech-lead/iter34/c4b-*.out): oráculo test_iter34 23 OK e suíte harness 774 OK (skipped=16) em
  python3 3.13 e /usr/bin/python3 3.9.6. Nenhum `def` removido (bashscan 28→38, guard 36→37, gates 24→26).
- Revisão final: 36 comandos no pre-bash. Nenhum furo direto de uma linha; sem falso positivo em make/npm/pytest/
  gradlew/configure/scripts rastreados (inclusive 1,6 MB).
- Limites → B-127: Python em arquivo; terminal humano; `bash x.sh` inexistente sozinho e `bash $X` no topo
  (test_iter24_guard exige rc=0); script não rastreado/alterado com expansão é barrado (custo do rigor por autoria);
  orçamento de tempo do `_git_igual_head` (2 git × 5 s por script).

### Handoff 06-TASK-RAPIDA-ARVORE
- Executor sonnet (custo registrado): `scripts/harness/engine/cmds.py` — `_quick_tree_ops` cria o item de árvore da
  `--rapida` (pai AVULSA, zona state/, m2=T-n, alias T-n); `tests/test_iter34_rapida.py` (2 testes).
- Revisão isolada (opus): APPROVED. MENOR (SUSPEITA): item nasce iniciado sem `tv.event("start")` — histórico da árvore
  sem o evento start do avulso; não quebra fechar. Vai para o BACKLOG.
- Evidência: TestCA04 PASS nos 2 Pythons; suíte harness 747 OK em /usr/bin/python3, RC 0 em python3.

### Handoff 07-TASK-SESSAO-ORIENTACAO
- Executor sonnet (custo registrado): só `scripts/harness/engine/state.py` (recusa de `sessao revisar` → ledger
  `revisao_recusada` + relança; alerta no `sessao relatorio`; textos do aceitar/fechar na ordem commit → fechar e
  `--resumo` obrigatório); `tests/test_iter34_sessao.py` (3 testes). engine.py e session.py não tocados.
- Revisão isolada (opus): APPROVED, sem defeito; exit 1 preservado; nenhum texto manda commitar produto depois do fechar.
- Evidência: TestCA05 e TestCA07 PASS nos 2 Pythons; suíte harness 750 OK (skipped=16) nos 2 Pythons.

### Handoff 08-TASK-QA
- Portão: `local/portao-iter34/portao.out` → `RESULTADO: VERDE`, `FIM` (cópia limpa = HEAD 441d56c + 15 arquivos de
  `local/portao-iter34.lista`; iter33 commitada no meio da execução, arquivos disjuntos).
- Oráculo test_iter34: 23/23 OK em Python 3.13.3 e 3.9.6 (CA-01..CA-08).
- Suítes: todas OK nos 2 Pythons (harness 774, team 65, verify 18, memory 95, probes 79, emit 138, upgrade 124…);
  harness-dev 76 OK. Nenhum `def` removido.
- Pendente para o fechamento: a lista final inclui `engine.py` e `session.py` (permitidos e não alterados) e a VERSION;
  o portão roda de novo sobre o HEAD novo.

### Handoff 09-TASK-REVIEW
Revisão isolada em 3 rodadas (opus). Rodada final: **APPROVED**.
- Rodada 1 (2026-12-10): CHANGES_REQUESTED — BLOQUEANTE CA-08: a semente `docs/adr/**` sem arquivo derrubava G2
  (Existence 25/26) e o `team validate --stage final` num alvo sem docs/ (HEAD: 1.0). MENOR: exit 5 do unittest
  (Py 3.12+) sem NOT_RUN no `gates.py`.
- Correção (D-98, opção A; executor sonnet, task 03): `seeded` no architect; `existence.py` `seeded_globs` pula a
  semente sem arquivo; `validate.py` sem o warn da regra 3 para a semente; `gates.py` code 5 / "Ran 0" → NOT_RUN;
  testes `SementeAdrNaoDerrubaG2`.
- Rodada 2: APPROVED. CLI real: sem docs 25/25 G2 PASS, com docs 26/26; regras 3 e 5 do final PASS; gates.py conferido
  em 3.13 e 3.9 (fail-closed). Suítes team 69, probes 79, verify 18, harness iter34 35, oráculo 23 — OK nos 2 Pythons.
- MENOR-1 corrigido pelo tech-lead: `seeded_globs` só vale `docs/adr/**` no architect (time editado à mão não esconde
  glob sem arquivo); teste novo no mesmo arquivo.
- MENOR-2 (`roster add/remove` recalcula o território e perde a semente, `scripts/team/roster.py:38-46`, inferido) e
  MENOR-3 (sem teste permanente dos ramos NOT_RUN do `gates.py:62-75`) → BACKLOG B-129 (fora do escopo).
- Atenção ao fechamento: a cópia partiu de 441d56c; a iter33 (c438bc0) mudou `scripts/probes/exam.py`,
  `generate.py` e testes — o `portar.sh` (3 vias) e o portão sobre o HEAD novo têm de preservá-los.

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-12-08T15:27:02-0300
- Demanda: "iter34: achados do uso real (B-113..B-123)"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-08T15:31:27-0300
- Produzido: problema enunciado; FEATURE-ID iter34
- Itens aprovados: 3: B-118 faixa do bootstrap por atestado + CS_GUARD_OFF com registro
- Aprovação: "ok"
- Sha: d9b69784fe8e4ffed68a201ca5d84f586bc2a6b18d4c420b577868e5ee050484
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-08T15:35:01-0300
- Produzido: 8 itens com mecanismo localizado (F1–F9; F6 descarte parcial)
- Medido: 9 gates sem suíte no pacote; 9 arquivos a mudar; B-123 colide (exam.py:3-5 + 9 módulos)
- Aprovação: "ok"
- Sha: 618c2c838a4090d25fbd3ccff5f60164088ac1cf7de0589af9a8550364c98c3b
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-08T17:35:16-0300
- Produzido: FEATURE.md com CA-01..CA-08; contrato PASS
- Aprovação: "ok"
- Sha: 4f262ebff30faba0eddda68ed8e5b44ad9db34bdcd4289751a0e4581e4ed3bda
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-08T17:38:08-0300
- Produzido: 9 tasks; 3 grupos disjuntos; contrato PASS
- Aprovação: "ok"
- Sha: ba69cae2db290368588fbc010d305d302cd702486085f6de15ae7661ffb1ec18
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-08T17:42:30-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: c71116f5c91013e7500cdecea578241eeba3a0dc490148fd9ddae43b8c32d6ab
- Próxima: oráculo por agente separado

### Abertura · 2026-12-08T17:42:30-0300
- Campanha: campanhas/iter34
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter34 · etapa do motor: concluida · rodada: 0
- critério de parada: oráculo 8/8 CAs verdes em python3 e /usr/bin/python3; suítes do produto e harness-dev verdes; 0 `def` removido.
- escopo: .claude/tools/package.sh, scripts/verify/gates.py, scripts/harness/engine/guard.py, scripts/harness/engine/attest.py, scripts/harness/engine/cmds.py, scripts/harness/engine/engine.py, scripts/harness/engine/bashscan.py, scripts/harness/engine/state.py, scripts/harness/engine/session.py, scripts/team/derive.py, scripts/harness/tests/test_iter34_*.py, scripts/team/tests/test_iter34_*.py, .claude/tools/package_validar.py, .claude/tools/tests/test_harness_dev.py, scripts/probes/existence.py, scripts/team/validate.py, VERSION, references/migrations.json5, README.md

## Oráculo
- `campanhas/iter34/oraculo/ESPEC.md`
- `campanhas/iter34/oraculo/test_iter34.py`

## Decisões técnicas
- Semente explícita (`seeded`) em vez de criar `docs/adr/README.md` no repo do dono (D-98): a skill não escreve no
  código do dono; a sonda só aceita a semente `docs/adr/**` no architect (time editado à mão não esconde glob vazio).
- Kill-switch: a camada "só com terminal humano" (`/dev/tty`) foi provada e retirada — o oráculo congelado (CA-03)
  exige rc=0 sem terminal; a garantia mecânica ficou como B-127 (P1). O filtro Bash declara os limites na docstring.
- O verify atesta só `acceptance.json5` (sha das aprovações) e a aprovação real é ato humano (D-97).
- 0.20.0 (não 0.19.2): muda comportamento do guard e do primeiro commit; migração `{kind: "harness"}` — times já
  derivados não mudam; o derive de novo semeia o ADR.

## Aprendizados
- A task 05 levou 4 ciclos de revisão: cada correção do filtro Bash abria uma porta nova (cProfile, script criado no
  mesmo comando, executável sem `#!`, `${V}OFF`). Filtro textual não é garantia; a defesa real é ato humano (B-127).
- A revisão final pegou o que nenhuma suíte via: a semente sem arquivo derrubava G2 justamente no alvo sem `docs/`
  (as fixtures tinham `docs/adr/`). O teste de regressão agora roda num alvo sem `docs/`.
- De novo a campanha não avançou junto com as tasks (B-128): etapas reconstruídas no fechamento com os dados reais
  (base = HEAD D 0/11, R 12/12; final = portão).
- A cópia de trabalho partiu de 441d56c; a iter33 entrou no HEAD no meio. O portão usa HEAD + só os arquivos da
  feature, e nenhum deles mudou no HEAD — o portar copiou sem merge.

## Arquivos da feature
- `.claude/tools/package.sh`
- `.claude/tools/package_validar.py`
- `.claude/tools/tests/test_harness_dev.py`
- `scripts/verify/gates.py`
- `scripts/harness/tests/test_iter34_pacote.py`
- `scripts/team/derive.py`
- `scripts/team/tests/test_iter34_architect.py`
- `scripts/probes/existence.py`
- `scripts/team/validate.py`
- `VERSION`
- `references/migrations.json5`
- `README.md`
- `scripts/harness/engine/guard.py`
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter34_guard.py`
- `scripts/harness/engine/attest.py`
- `scripts/harness/tests/test_iter34_bootstrap.py`
- `scripts/harness/engine/cmds.py`
- `scripts/harness/tests/test_iter34_rapida.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/state.py`
- `scripts/harness/engine/session.py`
- `scripts/harness/tests/test_iter34_sessao.py`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
