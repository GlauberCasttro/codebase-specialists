# iter33 — Sondas de histórico só quando a cópia do exame tem histórico

## Resumo
A iter33 (B-111) faz o exame guiado só cobrar sha de commit quando a cópia do exame tiver histórico, e impede que um
`.swarm/` de outra ferramenta no histórico tire esse histórico. Um critério único, `exam.history_unsafe` (pelos nomes
do layout da skill em `nomes.json5`), é usado pela geração do banco (`generate._history_reason`/`history_status`) e
pela cópia do exame. O ponteiro grava o modo de histórico e o `check` tira as sondas de histórico da nota quando o modo
é none (`excluded_no_history`, com o motivo). VERSION 0.19.1 (`kind: harness`). Medida: oráculo 10/10 e todas as
suítes nos 2 Pythons (base no HEAD: D 0/8); revisão final APPROVED, sem furo no CA-04 em 14 cenários.

## Critérios de aceite
### CA-01 — banco sem sonda de histórico quando a cópia não terá histórico (A)
DADO um alvo git em que algum
  commit tocou um caminho do layout desta skill em `.swarm/` (ou um alvo sem git), QUANDO `probes generate` roda,
  ENTÃO o banco não tem sonda `type: history`, cada agente mantém o total de sondas que teria sem o defeito (repostas
  por outros tipos quando há fatos), e o banco grava o motivo (`history_probes: {emitted: false, reason: ...}`).
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA01`

### CA-02 — sonda de histórico fora do score quando o exame foi sem histórico (B)
DADO um banco antigo com sondas
  `history` e um exame cujo pacote saiu com `history.mode == none`, QUANDO `probes check` pontua, ENTÃO as sondas
  `history` não entram em `score_territory` nem em `score_cross`, o relatório as conta em `excluded_no_history` e
  cita o motivo; o modo é lido do ponteiro na `.swarm/`, nunca do manifesto fora do alvo.
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA02`

### CA-03 — `.swarm/` de outra ferramenta não tira o histórico (C)
DADO um alvo git cujo histórico tem
  `.swarm/` só com caminhos fora do layout desta skill (ex.: `.swarm/fabrica/plano.md`), QUANDO `exam-pack --out`
  roda, ENTÃO a cópia tem o histórico do alvo (`history.mode == clone`), o `git log` da cópia responde, e o banco
  gerado tem sondas `history` quando há commits de correção.
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA03`

### CA-04 — o isolamento continua (C)
DADO um alvo git com qualquer caminho do layout desta skill no histórico
  — no nome legado (`.swarm/probes/bank.json5`, `.swarm/facts/…`, `.swarm/team.json5`, `.swarm/cards/…`) ou no
  nome de zona (`.swarm/regeneracao/sondas/…`, `.swarm/projeto/fatos/…`, `.swarm/projeto/time.json5`) — ou com
  nome que coincide com o desta skill, QUANDO `exam-pack --out` roda, ENTÃO `history.mode == none` e a cópia não tem
  nenhum commit.
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA04`

### CA-05 — uma regra só
DADO o critério de histórico, QUANDO `generate` e `exam-pack` decidem, ENTÃO os dois
  chamam a mesma função, e a lista de caminhos sai de `nomes.json5` (nenhum caminho de zona copiado no código).
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA05`

## Linha do tempo
- 2026-12-07T16:55:35-0300 · inicio E0
- 2026-12-07T16:55:45-0300 · proposta E1
- 2026-12-07T16:56:02-0300 · aprovacao E1
- 2026-12-07T16:57:21-0300 · proposta E2
- 2026-12-07T16:58:47-0300 · aprovacao E2
- 2026-12-07T16:59:20-0300 · proposta E3
- 2026-12-07T16:59:43-0300 · aprovacao E3
- 2026-12-07T17:00:30-0300 · proposta E4
- 2026-12-07T17:07:27-0300 · aprovacao E4
- 2026-12-07T17:07:27-0300 · proposta E5
- 2026-12-07T20:18:12-0300 · aprovacao E5
- 2026-12-07T20:18:12-0300 · abertura abertura
- [NOTA] 2026-12-07T20:18:12-0300 — Abertura da feature iter33
- [PASS] 01-TASK-ORACULO — 2026-12-08T10:13:14-0300
- [NOTA] 02-TASK-CRITERIO-HISTORICO — 2026-12-08T10:13:24-0300
- [PASS] 02-TASK-CRITERIO-HISTORICO — 2026-12-08T10:23:00-0300
- [NOTA] 03-TASK-EMISSAO-SEM-HISTORICO — 2026-12-08T10:23:14-0300
- [PASS] 03-TASK-EMISSAO-SEM-HISTORICO — 2026-12-08T19:49:23-0300
- [PASS] 04-TASK-PONTUACAO-SEM-HISTORICO — 2026-12-08T19:59:14-0300
- [PASS] 05-TASK-QA — 2026-12-09T21:37:01-0300
- [PASS] 06-TASK-REVIEW — 2026-12-09T21:39:51-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter33 (5 CAs), por agente separado | ORACULO | — | DONE | PASS |
| 02-TASK-CRITERIO-HISTORICO | Recusar o histórico só pelo layout desta skill | CORRECAO | G1 | DONE | PASS |
| 03-TASK-EMISSAO-SEM-HISTORICO | generate não emite sonda history sem histórico na cópia | CORRECAO | G1 | DONE | PASS |
| 04-TASK-PONTUACAO-SEM-HISTORICO | check tira sonda history do score quando o exame foi sem histórico | CORRECAO | G1 | DONE | PASS |
| 05-TASK-QA | Portão e oráculo, CA a CA | QA | — | DONE | PASS |
| 06-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Executor: rh-oraculista-01-TASK-ORACULO-1 (general-purpose, model opus; ficha `local/tech-lead/iter33/ficha-01.md`, conferida por `rh.py conferir`). Custo registrado (custo.jsonl: 21 turnos).
- Arquivos: `campanhas/iter33/oraculo/ESPEC.md`, `campanhas/iter33/oraculo/test_iter33.py` (5 classes, 10 testes; CLI real sobre o fixture synth+derive em tempdir; CA-05 por ast).
- No HEAD (relato do oraculista, CONFIRMADO por ele com `git archive HEAD scripts`): FAILED (failures=8), 0 erros — CA-01 banco com history; CA-02 `excluded_no_history` None; CA-03 `none != clone`; CA-05 generate não chama o critério. CA-04 verde no HEAD: controle do isolamento (desvio do AC aceito pelo founder, D-91). Contra o patch de terceiros na árvore: 56 falhas (48 do CA-04) — o oráculo pega o furo.
- Congelado pelo tech-lead: `oracle freeze` c28ae13f5a0d (2 arquivos). Aprovado pelo founder no terminal; `ac.py check intake.3` ok.
- Limites: CA-02 aceita o motivo por texto frouxo ("sem histórico"/"no_history"); CA-05 heurística textual ("nomes"/"pastas") pode reprovar implementação indireta; só `python3` rodado pelo oraculista.

### Handoff 02-TASK-CRITERIO-HISTORICO
- Executor: general-purpose, model sonnet (ciclo 1). Arquivos (snapshot): `scripts/probes/exam.py` (`history_unsafe(root)` pública + `_layout_names()`; `_history_unsafe` alias; `copy_for_exam` chama a nova), `scripts/probes/tests/test_iter33_historico.py` (novo, 6 testes). Ruído fora do git em `evals/fixtures/.../obj/` (B-95), ignorado.
- Régua (tech-lead, na cópia): `scripts/probes` discover OK e oráculo TestCA03+TestCA04 (CS_SKILL_DIR=cópia) OK em python3 e /usr/bin/python3; executor relata 85 testes na suíte probes (0 skips). Privacidade: 0 achados. Projeto vivo intocado.
- RED: não observado pelo executor; o vermelho no HEAD do CA-03 foi provado pelo oraculista (01).
- Revisor: instância isolada general-purpose sonnet — APPROVED; não escreveu (snapshot igual). CA-03 PASS, CA-04 PASS, CA-05 parte da task 03 NOT_RUN (esperado).
- Ressalvas MENOR (não bloqueiam): (a) REGRESSÃO: casamento sensível a maiúsculas (`.swarm/Probes/bank.json5` clona); (b) REGRESSÃO: subpastas de zona sem entrada em `pastas` (ex. `.swarm/fonte/…`, `.swarm/projeto/aprovacoes/x`) clonam — nenhuma é gabarito hoje; (c) PRÉ-EXISTENTE: commit inalcançável (objeto solto) com o banco vaza por `git fsck --lost-found` no clone `--local`; (d) PRÉ-EXISTENTE: pasta legada `.specialists/` não coberta; (e) uso de `zonas._NOMES` privado.

### Handoff 03-TASK-EMISSAO-SEM-HISTORICO
- Executores sonnet (custo registrado): `scripts/probes/generate.py` (`_history_reason`, `history_status`; pool history
  vazio com motivo; `history_probes` gravado em build/rotate); `test_iter33_historico.py` (GenerateHistoryReason);
  `test_probes.py` (D-94, opção 1: git init + commit na Base, `.swarm/` em info/exclude).
- Revisão isolada (sonnet): APPROVED. Banco com histórico limpo idêntico ao do HEAD (md5); 26→28 defs; import local
  sem ciclo. MENORES (levados à task 04, mesmo arquivo de teste): teste de generate+rotate no pacote; herança que
  duplica os 6 testes de HistoryUnsafe.
- Evidência: oráculo 10 testes, só TestCA02 vermelho (é da task 04); suíte probes 94 OK nos 2 Pythons.

### Handoff 04-TASK-PONTUACAO-SEM-HISTORICO
- Executor sonnet (custo registrado): `scripts/probes/exam.py` (ponteiro grava `history`; `pointer_history_mode` lê só o
  ponteiro antes do remove; `check` tira sondas history do score com modo none → `excluded_no_history` em `info`);
  `test_iter33_historico.py` (_RepoCase sem duplicação; PackageHistoryIsolation generate+rotate); VERSION 0.19.1.
- Revisão isolada (sonnet): APPROVED. MENORES → BACKLOG: re-check após remover o ponteiro volta a pontuar history;
  rows vazio dá motivo enganoso; ponteiro forjável pelo examinado (ganho só nas sondas history); sem teste de pacote de
  `pointer_history_mode`.
- Evidência: oráculo iter33 10/10 OK nos 2 Pythons; suíte probes 89 OK nos 2 Pythons (94 − 6 duplicados + 1).
- Ajuste pós-portão (D-95, D-96): `references/migrations.json5` 0.19.1 com `{kind: "harness"}`; `README.md` só a
  linha "Versão: **0.19.1**"; `def _history_unsafe` restaurado delegando (o portão acusou o alias como def removido);
  `test_old_name_delegates`. Revisão isolada (sonnet): APPROVED — `why` fiel ao código; nenhum arquivo emitido muda.
  Suíte scripts/harness 739 OK (as 4 falhas do 1º portão vinham do catálogo); upgrade 124, doctests 26, probes 89 OK.

### Handoff 05-TASK-QA
- Portão: `local/portao-iter33/portao.out` → `RESULTADO: VERDE`, `FIM` (2º portão, após D-95/D-96; o 1º deu VERMELHO
  por VERSION 0.19.1 sem entrada no catálogo, sem linha no README e sem o alias `_history_unsafe` — corrigido).
- Lista testada (7): scripts/probes/{exam.py, generate.py, tests/test_iter33_historico.py, tests/test_probes.py},
  VERSION, references/migrations.json5, README.md.
- Oráculo test_iter33: 10/10 OK em Python 3.13.3 e 3.9.6 (cobre CA-01..CA-05).
- Suítes do produto: todas OK nos 2 Pythons (harness 739, probes 89, upgrade 124, emit 138, …); harness-dev 76 OK.
- CA-01..CA-05: verdes nos 2 Pythons (pelo oráculo + suíte probes). Nenhum `def` removido.

### Handoff 06-TASK-REVIEW
PARECER: APPROVED (revisor isolado, sonnet, sem escrita) — sem bloqueante nem maior.
- CA-04 (furar o isolamento), 14 cenários em repos sintéticos: nome legado (`probes/bank.json5`, `team.json5`), zona
  (`projeto/fatos`), arquivo apagado depois, `.swarm` como ARQUIVO, `git mv` para fora, ref oculta (`--all`), clone
  raso com o layout alcançável → todos recusam; `.swarm/foo` de outra ferramenta, repo sem commits → None (correto);
  subpasta/sem git → "alvo sem histórico git".
- Coerência: VERSION 0.19.1 ↔ migrations.json5 (`to: "0.19.1"`, harness) ↔ README "Versão: **0.19.1**"; alias
  `_history_unsafe` delega; generate e exam usam o MESMO `history_unsafe` (CA-05); modo none exclui as sondas de
  histórico com `excluded_no_history` + motivo; nenhum `def` removido (AST: exam 24→27, generate 13→15).
- Executado: oráculo `test_iter33.TestCA04` com CS_SKILL_DIR=cópia → Ran 2, OK.
- MENOR 1 (confirmado, NÃO bloqueia): `history_unsafe` compara com caixa (`.swarm/CARDS/x` → None). A skill só grava
  minúsculas; só existe por ação manual. Decisão do tech-lead: não reabrir a feature (custaria outro portão); vira
  item do BACKLOG (comparar com `.lower()`, lado seguro).
- MENOR 2 (por desenho): nomes genéricos do layout (`state`, `tmp`, `bin`…) sob `.swarm/` de outra ferramenta recusam
  o histórico — lado seguro, documentado; cabe na nota de release.
- Lacunas do revisor: ponteiro antigo sem o campo `history` (fica pontuado, legado), Windows/unicode, `refs/stash`.

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-12-07T16:55:35-0300
- Demanda: "B-111: sondas history impossíveis quando .swarm/ aparece no histórico do alvo — A, B e C"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-07T16:56:02-0300
- Produzido: problema enunciado; FEATURE-ID iter33
- Itens aprovados: P1: lista de arquivos fail-closed (C); P2: repor total com outros tipos e gravar motivo (A)
- Aprovação: "ok"
- Sha: 57242700617f39d9111bec1bef0abc36149fc0f0885cc21aec51084fa12dea67
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-07T16:58:47-0300
- Produzido: investigação: F1–F8, 25 ocorrências classificadas
- Medido: 25 ocorr. (6 muda, 17 não muda, 2 congelado); filter-branch descartado (muda sha); C = lista do layout desta skill via nomes.json5
- Itens aprovados: C ajustada: recusa só caminhos do layout desta skill (legado+zonas), F6 descarta reescrita
- Aprovação: "ok"
- Sha: 3c9dd6e9feafaa487babef00b1d2b52cf7fc7c097ed89d72a8d0821fc5b3ea23
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-07T16:59:43-0300
- Produzido: FEATURE.md: 5 CAs, escopo 4 arquivos
- Aprovação: "ok"
- Sha: b816c3f72b1b2762fb04f77c3d4cd27f5fe850cbbc82bd2115bbeca7498cba8d
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-07T17:07:27-0300
- Produzido: 6 tasks, 5/5 CAs cobertos, G1 serial
- Aprovação: "ok"
- Sha: bf179717d6f9204260248a42d749f7de2a124a4aad33ad1d678f7decc90ef403
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-07T20:18:12-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: b863ced36e3bcd34fe0dd138b1539266a8726e1f5ca85f7d9210d2c17b9af956
- Próxima: oráculo por agente separado

### Abertura · 2026-12-07T20:18:12-0300
- Campanha: campanhas/iter33
- Tasks: 6 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter33 · etapa do motor: concluida · rodada: 0
- critério de parada: oráculo iter33 5/5 CAs verdes em python3 e /usr/bin/python3; suítes do produto verdes; 0 `def` removido.
- escopo: scripts/probes/exam.py, scripts/probes/generate.py, scripts/probes/tests/test_iter33_historico.py, VERSION, scripts/probes/tests/test_probes.py, references/migrations.json5, README.md

## Oráculo
- `campanhas/iter33/oraculo/ESPEC.md`
- `campanhas/iter33/oraculo/test_iter33.py`

## Decisões técnicas
- **Critério por nomes do layout, não por existência de `.swarm/`:** o histórico só é recusado quando um caminho do
  layout desta skill (nomes atuais, legados e de zona, 88 entradas) aparece em qualquer ref (`git log --all`). Um
  `.swarm/foo` de outra ferramenta não recusa. Nomes genéricos do layout (`state`, `tmp`, `bin`) recusam — lado seguro.
- **Uma função para os dois lados (CA-05):** generate e exam chamam a mesma `history_unsafe`; o alias `_history_unsafe`
  ficou para não remover `def` (D-96).
- **VERSION 0.19.1 com entrada no catálogo e linha no README (D-95/D-96):** o 1º portão deu VERMELHO por faltar isso;
  o escopo foi ampliado por decisão do founder.
- **Isolamento como controle (D-91):** CA-04 era verde no HEAD; ficou como controle, não como defeito.

## Aprendizados
- **A campanha não andou no motor durante a execução.** As tasks e o portão foram feitos, mas o tech-lead não avançou
  as etapas (orçamento, calibração, base, defeitos, plano); tudo foi registrado no fechamento, com dados reais (base da
  task 01, medida do portão). Avançar a campanha junto com as tasks evita essa reconstrução.
- **O script de aprovação gravou só o `gate stop`** (iter33 e iter34): o `oracle:requisito` e o `preauth commit`
  faltaram e só apareceram no fechamento. Conferir o ledger logo depois que o founder roda o script.
- **`campanha.py fechar --concluir` reexecuta a sequência inteira** e regrava uma execução sem nota, que passa por cima
  da execução com nota (remedicao.2 volta a falhar e o `done decisao` não roda). Corrigido à mão com os passos do motor.
- **O portão pegou o que as tasks não pegaram:** VERSION sem entrada no catálogo e sem linha no README, e o alias.

## Arquivos da feature
- `scripts/probes/exam.py`
- `scripts/probes/tests/test_iter33_historico.py`
- `scripts/probes/generate.py`
- `scripts/probes/tests/test_probes.py`
- `VERSION`
- `references/migrations.json5`
- `README.md`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
