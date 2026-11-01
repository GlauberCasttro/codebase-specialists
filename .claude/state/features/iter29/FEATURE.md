# iter29 — O harness da árvore não perde o que recebe nem aceita prova falsa

FEATURE-ID: iter29
Nome: Sessão e lições sem perda no modo árvore, consolidate da árvore e teste .NET de verdade no DoR (B-50 + B-81(a) + B-48)

## História
Como dono de um alvo em modo árvore, quero que o harness guarde a sessão e as lições que eu e os agentes registramos,
promova lições a partir do log da árvore e só aceite como prova um teste que de fato roda, para que um `ok` do harness
signifique que o trabalho foi guardado e provado.

## Problema / Contexto
No modo árvore (padrão desde a 0.11.0) o harness responde `ok` e não faz o que diz (E2, provas em
`local/criar-iter29/`):
- Sessão: `cs-session save --did/--next/--blocked/--decision` desvia para `tree_save` sem os argumentos
  (`scripts/harness/engine/session.py:585-589`, F1): RC 0 e as 4 marcas somem do carimbo e do `load`; o episódio
  "sessão salva" e o `--commit` também. O checkpoint do M5 grava no `resume.json5` do board plano, que a árvore não lê
  (`scripts/harness/engine/autonomy.py:289`, F2).
- Lições: arquivo de lições ilegível é lido como vazio e a próxima escrita apaga as outras (`scripts/memory/mem.py:209-216`
  e `:798-802`, F4): 5 lições → 1, `ok: true`. Mesmo mecanismo em `promotions.json5` (`mem.py:888-890`, F5).
- Consolidate: lê `.swarm/state/board.json5` e `.swarm/state/events.jsonl` (`mem.py:181-182`, F6), que não existem na
  árvore: `{episodes_backfilled 0, lessons_added 0, promoted 0}` com eventos no log.
- Teste no DoR: id sem runner roda cru como shell e exit 127 conta como vermelho (`scripts/harness/engine/tree.py:92-94`,
  `:637-640`, F7); id pontilhado roda `python3 -m unittest` num alvo .NET (`scripts/harness/engine/hcore.py:957`, F8); o
  FIX nunca roda o `proving_test` (`tree.py:657-658`, F9); os runners do `config.json5` só mudam em alvo novo
  (`scripts/harness/install.py:197-199`, F10). Prova: BUG com teste inventado → `start` RC 0, BRIEFED.
- Restrição (F3): o carimbo da árvore tem 8 blocos e cada linha do bloco 5 exige comando (`session.py:483-499`),
  travado pelos oráculos iter10 e iter19 — os campos novos não podem entrar como bloco nem no bloco 5.

## Valor de negócio
O harness gerado promete memória entre sessões e prova executável antes de corrigir. Hoje, no modo padrão, as duas
promessas falham em silêncio: o dono perde trabalho registrado e o DoR aceita BUG sem reprodução. Esta feature faz o
`ok` voltar a significar "guardado" e "provado" — a base para o B-80 (consolidar antes de arquivar).

## Personas / Stakeholders
- dono do alvo (founder; usa a cobaia .NET e o repositório-piloto em modo árvore)
- agente orquestrador do alvo (chama `cs-session save`, `cs-mem correct`, cria BUG/FIX)
- agentes especialistas (as lições deles são as que se perdem)

## Critérios de Aceitação
- **CA-01 — save da árvore guarda e mostra a sessão.** DADO um alvo em árvore, QUANDO `cs-session save --did D --next N
  --blocked B --decision X` roda, ENTÃO o carimbo gravado em `.swarm/state/sessoes/` contém os 4 valores, o `load` (e o
  `load --brief` do SessionStart) os mostra ANTES dos 8 blocos, os 8 blocos e o `save --check` seguem como hoje, a
  memória ganha o episódio "sessão salva: fez D; próximo N", e um valor com quebra de linha recusa como no board plano.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA01`
- **CA-02 — commit e checkpoint da árvore não se perdem.** DADO um alvo em árvore, QUANDO `cs-session save --did D --next N
  --commit` roda, ENTÃO o carimbo novo é commitado (só ele); e QUANDO o checkpoint do M5 dispara (delegação ACCEPTED com
  mandato ativo), ENTÃO grava um carimbo da árvore com o did/next do checkpoint e não grava `.swarm/session/resume.json5`.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA02`
- **CA-03 — lição ilegível nunca vira lista vazia.** DADO um arquivo de lições de agente que não faz parse (truncado ou
  vazio), QUANDO qualquer comando do `cs-mem` que lê ou escreve as lições desse agente roda (correct, add, retract,
  archive, check, revalidate, inject), ENTÃO sai com exit 1 nomeando o arquivo e o erro de parse, e o arquivo fica byte a
  byte igual; arquivo AUSENTE segue sendo lista vazia (agente sem lição).
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA03`
- **CA-04 — promoções ilegíveis também recusam.** DADO um `promotions.json5` que não faz parse, QUANDO um comando que
  registra, aplica ou descarta promoção roda, ENTÃO sai com exit 1 nomeando o arquivo, sem regravar.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA04`
- **CA-05 — consolidate lê a árvore.** DADO um alvo em árvore com eventos em `.swarm/events.jsonl` e uma task fechada
  depois de rejeição, QUANDO `cs-mem consolidate` roda, ENTÃO o backfill lê o log da árvore (episódios > 0 quando faltam)
  e a lição da task rejeitada entra no conhecimento (`lessons_added` ≥ 1); no board plano o resultado é o mesmo de hoje.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA05`
- **CA-06 — teste que não roda nunca conta como vermelho.** DADO um BUG (árvore e board plano) cujo `--failing-test`
  não resolve para um runner, ou resolve para um programa ausente (exit 127/126), ou não executa nenhum caso de teste,
  QUANDO o DoR roda, ENTÃO recusa dizendo o motivo e os formatos aceitos (pytest `arq.py::nome`, unittest id pontilhado,
  .NET id pontilhado em alvo .NET, `cmd:<comando>`); e o DoR do FIX roda o `--proving-test` e recusa nos mesmos casos.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA06`
- **CA-07 — id pontilhado num alvo .NET roda o dotnet.** DADO um alvo com `.sln` ou `.csproj` (e sem marcador Python),
  QUANDO um id pontilhado é resolvido (DoR, verify, `test:<id>`), ENTÃO o comando é `dotnet test --filter
  FullyQualifiedName~<id>`, inclusive em alvo instalado com o `config.json5` antigo; num alvo Python o comando é o de hoje;
  num alvo com as duas stacks o id pontilhado é ambíguo e o DoR pede `cmd:`; `cmd:` explícito vence sempre.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA07`
- **CA-08 — os textos ensinam o formato que funciona.** DADO os textos emitidos e as docs que mostram `--failing-test`/
  `--proving-test`, QUANDO lidos, ENTÃO dizem os formatos aceitos, com o exemplo .NET e o `cmd:`; e a referência do
  `cs-session save` diz que, na árvore, did/next/blocked/decision aparecem no `load`.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA08`
- **CA-09 — a versão nova chega aos alvos.** DADO um alvo 0.16.0, QUANDO `cs.py upgrade --apply` roda, ENTÃO o motor e os
  textos da 0.17.0 entram (migração 0.17.0: harness + emit), o `events.jsonl` e os arquivos de lições ficam iguais, e o
  `config.json5` do alvo não precisa mudar para o CA-07 valer.
  Prova: `cd campanhas/iter29/oraculo && python3 -m unittest test_iter29.TestCA09`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3` (o portão roda os dois).
- RNF-02: alvo Python e board plano com o comportamento de hoje — mesmos comandos de teste, mesmos 8 blocos, mesmo
  `resume.json5` no board plano (controles no oráculo).
- RNF-03: nenhuma suíte nem o oráculo dependem do `dotnet` instalado: o .NET é provado com um `dotnet` falso no PATH.
- RNF-04: recusa nunca escreve: arquivo de lições, de promoções e carimbo byte a byte iguais quando o comando recusa.
- RNF-05: mensagens e textos em pt; nomes de flag e de chave em en (D-07); nenhum `def` removido.

## Edge cases
- `--next` com quebra de linha ou vazio com `--did`: recusa como no board plano (`session.py:132-135`).
- save da árvore sem argumentos: igual a hoje (nenhum campo novo no carimbo).
- carimbo antigo (sem os campos) no `load`: mostra só os 8 blocos, sem erro.
- arquivo de lições com 0 bytes: ilegível (recusa); ausente: lista vazia.
- `dotnet` ausente no PATH num alvo .NET: exit 127 ⇒ recusa "programa dotnet não encontrado", nunca vermelho.
- `dotnet test` com filtro que não casa caso nenhum (saída "No test matches"): não executou teste ⇒ recusa.
- alvo com `.csproj` em subpasta e `pyproject.toml` na raiz: as duas stacks ⇒ id pontilhado ambíguo ⇒ pede `cmd:`.
- `consolidate` com o `.swarm/events.jsonl` vazio: zero, sem erro.

## Dependências
- iter28 (0.16.0) entregue em `53a1034`; nenhuma feature ativa (IDLE).
- Oráculos iter10/iter19 travam os 8 blocos do carimbo (F3) — a feature não muda isso.

## Escopo IN
- `cs-session save/load` no modo árvore (did/next/blocked/decision, episódio, `--commit`) e o checkpoint do M5 na árvore.
- Leitura estrita das lições de agente e das promoções no `cs-mem`.
- `cs-mem consolidate`/backfill no modo árvore.
- Resolução de teste (runner .NET por stack, sem shell cru para id não resolvido), DoR do BUG e do FIX nos dois modos.
- Textos emitidos e docs do formato do test-id e do save na árvore; VERSION 0.17.0 e migração.

## Escopo OUT
- B-81(b) (`.swarm/bin/` e `.gitignore` do alvo), B-80, B-76; outras stacks no runner (Go, JS, Java).
- Formato do arquivo de lições, do carimbo (8 blocos) e do `resume.json5` do board plano.
- `knowledge.jsonl`/`episodes.jsonl` (JSONL tolerante por linha, intencional) e o índice BM25.
- O motor embutido e o harness de desenvolvimento (`.claude/`).

## Escopo de escrita
- `scripts/harness/engine/session.py`
- `scripts/harness/engine/autonomy.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/tree.py`
- `scripts/harness/engine/hcore.py`
- `scripts/memory/mem.py`
- `scripts/harness/tests/test_iter29_*.py`
- `scripts/memory/tests/test_iter29_*.py`
- `scripts/upgrade/tests/test_iter29_*.py`
- `scripts/upgrade/tests/test_iter28_upgrade.py`
- `assets/templates/product-process.md`
- `assets/templates/session-save.md`
- `assets/templates/state/new-story.md`
- `assets/templates/state/new-task.md`
- `references/harness.md`
- `references/migrations.json5`
- `docs/02-harness.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/09-upgrade.md`
- `docs/10-arvore-de-estado.md`
- `VERSION`
- `README.md`

## Critério de parada
Oráculo iter29 100% verde (CA-01..CA-09) em python3 e /usr/bin/python3; oráculos iter13, iter16, iter18..iter28 inteiros
verdes; iter10/iter15 sem regressão contra o HEAD (D-35); suítes do produto e harness-dev verdes; 0 `def` removido;
VERSION 0.17.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.

## Métrica de sucesso
As 4 provas da E2 invertem: marcas da sessão no `load` 0/4 → 4/4; lições depois do `correct` com arquivo truncado
5 → 1 (`ok`) → recusa com 5 intactas; `consolidate` da árvore 0/0/0 → episódios e lição > 0; BUG com teste inventado no
alvo .NET BRIEFED → recusado.

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
