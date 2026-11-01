# HISTORICO — feature iter29

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-10-30T13:06:51-0300 — Abertura da feature iter29
- campanha: campanhas/iter29 (ac.py init; escopo: scripts/harness/engine/session.py, scripts/harness/engine/autonomy.py, scripts/harness/engine/engine.py, scripts/harness/engine/tree.py, scripts/harness/engine/hcore.py, scripts/memory/mem.py, scripts/harness/tests/test_iter29_*.py, scripts/memory/tests/test_iter29_*.py, scripts/upgrade/tests/test_iter29_*.py, assets/templates/product-process.md, assets/templates/session-save.md, assets/templates/state/new-story.md, assets/templates/state/new-task.md, references/harness.md, references/migrations.json5, docs/02-harness.md, docs/05-sessao-e-retomada.md, docs/06-referencia-cli.md, docs/09-upgrade.md, docs/10-arvore-de-estado.md, VERSION, README.md)
- tasks: 9 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    Base: HEAD a97ee91 (produto 0.16.0). Provas reproduzíveis em `local/criar-iter29/` (`prova_sessao.py`,
    `prova_checkpoint.py`, `prova_licoes.py`, `prova_consolidate.py`, `prova_teste_net.py`), cada uma num alvo temporário
    pelo `fixture.make_repo` dos testes do produto, rodadas em 2026-10-29 com `python3` 3.13.3.
    
    ## Inventário
    - Sessão: `grep -n "tree_save\|tree_load" scripts/` → 2 definições (`session.py:454`, `:536`) e 3 chamadas
      (`session.py:586`, `:590`, `auto.py:3136`); `session.save` (board plano) → 1 definição (`session.py:131`) e 2 chamadas
      (`session.py:602`, `autonomy.py:289`). Textos que ensinam `cs-session save --did` → 8 arquivos (1 cada:
      `assets/templates/session-save.md`, `references/ARCHITECTURE.md`, `references/harness.md`, `SKILL.md`,
      `docs/exemplos/walkthrough-py-billing.md`; 3: `docs/05-sessao-e-retomada.md`, `docs/06-referencia-cli.md`; 2:
      `docs/fases/06-approve.md`).
    - Lições: `load_lessons(` → 13 chamadas em `scripts/memory/mem.py`; `save_lessons(` → 7 escritas (`:1021`, `:1049`
      `_add_lesson_locked`; `:1220` `retract`; `:1241` `archive_all`; `:1314` `check`; `:1370` `revalidate_lessons`;
      `:2138` `main`), TODAS depois de um `load_lessons` que devolve `[]` para arquivo ilegível. Mesmo padrão em
      `promotions.json5`: `_load_promotions` (`:888-890`) → 3 escritas `_save_promotions` (`:885`, `:925`, `:938`).
    - Consolidate: `mem_paths` (`mem.py:181-182`) fixa `state/board.json5` e `state/events.jsonl`; leitores: 
      `backfill_episodes` (`:669`, `:672`) e `consolidate` (`:682`). Chamada: `cs-mem consolidate` (`mem.py:2131`).
    - Teste no DoR: runners em `hcore.DEFAULT_CONFIG.test_runners` (`hcore.py:955-959`: pytest `arq.py::nome`, unittest id
      pontilhado, `cmd:`); `engine.resolve_test` (`engine.py:154-163`); `tree.run_test` (`tree.py:92-94`); DoR da árvore
      (`tree.py:633-658`); DoR do board plano (`engine.py:1351-1358`, `:699-702`). O `install` grava `test_runners` no
      `config.json5` do alvo só se a chave faltar (`install.py:197-199`) — alvo existente fica com os 3 runners Python.
      Textos que mostram o formato do test-id: 4 (`assets/templates/product-process.md:5,7`,
      `assets/templates/state/new-story.md:7-8`, `assets/templates/state/new-task.md:6-7`, `references/harness.md:108`);
      nenhum mostra o formato .NET nem o `cmd:`.
    
    ## Classificação
    - Sessão (5 pontos de código): muda 3 (`session.py:585-589` desvio da árvore sem argumentos; `tree_save`/`tree_load`
      passam a guardar e mostrar; `autonomy.py:289` checkpoint no modo árvore) · não muda 2 (`auto.py:3136` pre-compact,
      sem argumentos; `session.save` do board plano). Soma 5.
    - Textos de `--did` (8): muda 0 (o formato ensinado já é o certo; passa a funcionar) · não muda 8.
    - Lições (7 escritas + 3 de promoções = 10): muda 10 (todas passam a recusar quando a leitura falha) · não muda 0.
    - Consolidate (3 leitores): muda 3 (`mem_paths` board/events e os 2 leitores, no modo árvore) · não muda 0.
    - Teste no DoR (7 pontos): muda 5 (`hcore.py:957` runner sem olhar a stack; `tree.py:92-94` id cru como shell;
      `tree.py:637-640` qualquer exit ≠ 0 é vermelho; `tree.py:657-658` FIX sem rodar o teste; `engine.py:1356-1358`
      board plano, mesmo exit ≠ 0) · não muda 2 (`engine.py:154-163` `resolve_test` — mecanismo; `engine.py:699-702` AC
      `test:<id>` do board plano, já recusa id não resolvível). Soma 7.
    - Textos do test-id (4): muda 4 · não muda 0.
    
    ## Exclusões
    - B-81(b) (`.swarm/bin/` e o `[Bb]in/` do `.gitignore` do alvo), B-80, B-76: fora (E1).
    - Outras stacks no runner (Go, JS, Java): só .NET entra (E1); o desenho não pode impedir acrescentar outras depois.
    - `knowledge.jsonl`, `episodes.jsonl` e `manifest.json` do índice BM25: leitura tolerante por linha (`mem.py:186-200`)
      é intencional para JSONL append-only — não varrido como perda de dados (nenhuma escrita substitui o arquivo inteiro
      a partir de uma leitura vazia, exceto o `write_jsonl` do consolidate, que lê com `read_jsonl` linha a linha).
    - `team.json5`, `run.json5`, `facts/`: lidos com default (`mem.py:541`, `:1561-1606`), mas o `cs-mem` não os regrava —
      sem perda; fora.
    - Docs fora de `docs/02`, `docs/06`, `docs/10` e dos templates: não varridas para o formato do test-id.
    - Não medido: `dotnet test` com filtro que não casa nenhum teste (exit 0 em versões antigas; MTP pode sair 8) — fica
      como edge case da E3, provado no oráculo com um `dotnet` falso no PATH (o `dotnet` 10.0.401 existe nesta máquina,
      mas o portão não pode depender dele).
    
    ## Achados
    - F1 — `scripts/harness/engine/session.py:585-589` — no modo árvore, `cs-session save` desvia para `tree_save(root)`
      sem `--did/--next/--blocked/--decision/--commit`. Prova (`prova_sessao.py`): save RC 0; as 4 marcas ausentes do
      arquivo `.swarm/state/sessoes/*.json` e do `load`. O mesmo desvio pula o episódio "sessão salva: fez …" da memória
      (`session.py:149-160`) e o `--commit` (`:161-165`).
    - F2 — `scripts/harness/engine/autonomy.py:289` — o checkpoint do M5 chama `session.save` (board plano) também no modo
      árvore: grava `.swarm/session/resume.json5`, que ninguém lê no modo árvore. Prova (`prova_checkpoint.py`): save ok,
      0 carimbos em `sessoes/`, `load` sem a marca.
    - F3 — `scripts/harness/engine/session.py:483-499` — restrição de desenho: o carimbo da árvore tem exatamente 8 blocos
      e cada linha do bloco 5 ("Próximos passos") exige comando `cs-state`/`cs-session`; os oráculos iter10
      (`test_estado_arvore.py:1115-1121`) e iter19 (`test_iter19.py:455`) travam os 8 blocos. O `--next` em texto livre
      não cabe no bloco 5 sem quebrar o `save --check`.
    - F4 — `scripts/memory/mem.py:209-216` + `:798-802` — `_read_json` engole `ValueError` e devolve o default;
      `load_lessons` trata como lista vazia; as 7 escritas regravam o arquivo só com o que foi lido. Prova
      (`prova_licoes.py`): 5 lições, arquivo truncado pela metade, `cs-mem correct` → RC 0, `"ok": true`, 1 lição.
    - F5 — `scripts/memory/mem.py:888-890` — mesmo mecanismo do F4 em `promotions.json5` (3 escritas). Medido por leitura
      do código, sem prova executada.
    - F6 — `scripts/memory/mem.py:181-182` + `:669-682` — o consolidate/backfill lê `.swarm/state/board.json5` e
      `.swarm/state/events.jsonl`; no modo árvore o motor usa `.swarm/.engine/projection.json` e `.swarm/events.jsonl`
      (`hcore.py:145-151`). Prova (`prova_consolidate.py`): os 2 caminhos do `cs-mem` não existem, os do `hcore` existem
      (3 eventos), `consolidate` → `{episodes_backfilled 0, lessons_added 0, promoted 0}`. No modo árvore, a task M2
      existe em `load_board()["tasks"]` (`tree.py:945` cria `task` + `deleg` no `start`); que os campos lidos por
      `lessons_from_task` (status, reject_reason, reviews, verifications…) são os mesmos do board plano é hipótese a
      provar no oráculo.
    - F7 — `scripts/harness/engine/tree.py:92-94` — id sem runner roda cru como comando de shell; `tree.py:637-640` só
      recusa exit 0. Prova (`prova_teste_net.py`, alvo com `Billing.csproj`): `TotalNuncaNegativo` → `/bin/sh: … command
      not found`, exit 127 = "vermelho"; `start` do BUG → RC 0, BRIEFED.
    - F8 — `scripts/harness/engine/hcore.py:957` — id pontilhado casa o unittest sem olhar a stack: no alvo .NET,
      `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` → `python3 -m unittest …` → `FAILED (errors=1)`
      (ModuleNotFoundError), exit 1 = "vermelho".
    - F9 — `scripts/harness/engine/tree.py:657-658` — o DoR do FIX só exige o campo `proving_test`; o teste nunca roda
      (nem para ver se resolve).
    - F10 — `scripts/harness/install.py:197-199` — `test_runners` só entra no `config.json5` do alvo quando a chave falta:
      mudar o `DEFAULT_CONFIG` não chega aos alvos instalados (a cobaia .NET tem os 3 runners Python no config dela). A
      correção precisa de migração ou de detecção no motor que não dependa do config.
    - F11 — textos: os 4 que mostram `--failing-test`/`--proving-test <test-id>` não dizem o formato aceito (pytest,
      unittest, `cmd:`) nem o de .NET.
    - F12 (DESCARTADO por medição) — suspeita de que o episódio ao vivo também se perde no modo árvore: o `after_commit`
      (`engine.py:1630-1643`) grava `record_episode` nos dois modos; o que falha é só a promoção do consolidate (F6).
    
    ## Enforcement existente
    - Sessão: oráculos iter10 (`test_estado_arvore.py:1115`) e iter19 (`test_iter19.py:455`) e testes
      `test_workflow_e2e.py`, `test_iter27_memoria.py`, `test_guards.py`, `test_swarm_dir.py` rodam `cs-session save` na
      árvore SEM argumentos; nenhum confere `--did/--next` no modo árvore.
    - Lições: nenhum teste com arquivo de lições ilegível (`grep -rn "corromp\|ilegív\|truncad"` nos testes de
      `scripts/memory/tests` e `scripts/harness/tests` → 0).
    - Consolidate: nenhum teste do produto chama `consolidate` (`grep -rln consolidate scripts/memory/tests
      scripts/harness/tests` → 0).
    - Teste no DoR: `test_iter26_modelo.py` e o oráculo iter26 (`test_iter26.py:688-694`) gravam `failing_test`
      `tests.test_red` (Python); `test_iter19_estado.py` e `test_machines.py` passam por `resolve_test` com ids Python. Nenhum
      cobre id não resolvível, exit 127 ou alvo .NET — e os controles Python precisam continuar iguais.

## [PASS] 01-TASK-ORACULO — 2026-10-30T13:37:06-0300
- status: DONE · gate: PASS
- oráculo 62 testes (40 D FAIL / 22 R ok nos 2 Pythons, 0 ERROR), congelado 497b1ef2b8ec

## [NOTA] 02-TASK-SESSAO — 2026-10-30T21:03:53-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 03-TASK-LICOES — 2026-10-30T21:03:53-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 05-TASK-TESTE-DOR — 2026-10-30T21:03:53-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 05-TASK-TESTE-DOR — 2026-10-30T21:43:28-0300
- status: IN_PROGRESS · gate: FAIL
- revisor opus CHANGES_REQUESTED: F1 regex 'nenhum caso' casa saída com teste executado (dotnet multi-projeto; 'Subtotal: 0' Python); F2 ambíguo rebaixa AC da US a verification_command em silêncio; ciclo 2

## [PASS] 02-TASK-SESSAO — 2026-10-31T14:02:15-0300
- status: DONE · gate: PASS
- régua PASS 2 Pythons (harness 513, memory 66; D-35 igual); revisor opus APPROVED

## [PASS] 03-TASK-LICOES — 2026-10-31T14:02:15-0300
- status: DONE · gate: PASS
- régua PASS 2 Pythons (harness 513, memory 66; D-35 igual); revisor sonnet APPROVED

## [NOTA] 04-TASK-CONSOLIDATE — 2026-10-31T14:02:24-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 05-TASK-TESTE-DOR — 2026-10-31T14:33:20-0300
- status: IN_PROGRESS · gate: FAIL
- ciclo 2: revisor opus CHANGES_REQUESTED: prova de execução só nos últimos 1500 bytes (dotnet 4+ projetos volta a 'nenhum caso'); MENOR pytest exit 5 '-k'; MENOR .csproj de fixture deixa alvo Python ambíguo; ciclo 3

## [PASS] 04-TASK-CONSOLIDATE — 2026-10-31T15:05:17-0300
- status: DONE · gate: PASS
- régua PASS 2 Pythons (harness 524, memory 73; D-35 igual); revisor sonnet APPROVED

## [PASS] 05-TASK-TESTE-DOR — 2026-11-01T12:46:01-0300
- status: DONE · gate: PASS
- ciclo 3: régua PASS 2 Pythons (harness 536; D-35 igual); revisor opus APPROVED

## [NOTA] 06-TASK-TEXTOS — 2026-11-01T12:46:09-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 06-TASK-TEXTOS — 2026-11-01T15:56:20-0300
- status: DONE · gate: PASS
- régua completa VERDE 2 Pythons; revisor sonnet APPROVED; MENOR do docs/02 corrigido

## [NOTA] 07-TASK-VERSAO — 2026-11-01T15:56:20-0300
- status: IN_PROGRESS · gate: PENDENTE
