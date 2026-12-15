# PORQUÊ — mudança oficial 06 do oráculo iter19: o mapa `PASTAS` na árvore canônica (iter35)

Decisões: **D-92** (árvore canônica; inventário e grafo → `projeto/conhecimento/`, B-123; o rastro da fábrica sai do
alvo), **D-85** (rodada 4: `mover_para_zonas` leva um alvo antigo ao layout atual PELO MAPA, sem `upgrade`), **D-102**.
CA da iter35: CA-01, CA-02, CA-04.

Arquivo: `campanhas/iter19/oraculo/test_iter19.py`.

## Trocas (linha do congelado → antigo → novo)

| Linha | Antigo | Novo |
|---|---|---|
| 60 | — | `FORA = "<fabrica>/"`: prefixo das chaves cujo destino SAIU do alvo |
| 63 | `facts/inventory.json5`/`facts/graph.json5` → `regeneracao/{inventario,grafo}.json5` | → `projeto/conhecimento/{inventario,grafo}.json5` |
| 70-76 | `emit/manifest.json5`, `playbooks`, `probes`, `panel`, `cards`, `stages`, `evidence`, `interview.jsonl`, `team-derivation.json5`, `team-validation.json5`, `spotcheck.jsonl`, `ledger.jsonl`, `report.md` → `regeneracao/…`; `tmp` → `trabalho/temporario`; `backups` → `trabalho/copias` | → `FORA + <mesmo nome de zona>` (rastro da fábrica) |
| 76 | `brief-schema.json5` → `docs/brief-schema.json5` | → `motor/harness/brief-schema.json5` |
| 126-128 (`mover_para_zonas`) | todo arquivo vai para `.swarm/<destino>` | destino com `FORA` vai para `<alvo>.fabrica/` (fora do alvo, dentro do temporário do oráculo) |
| 131-133 | pasta antiga vazia faz nascer a nova | não faz nascer pasta de zona da fábrica no alvo |
| antes de `tearDownModule` (l.265) | — | `setUpModule` (CS_FABRICA_DIR num temporário) + `_fabrica_fim()` no `tearDownModule` |

## Por quê

- O `PASTAS` é a cópia, neste oráculo, do mapa `pastas` do produto. Na 0.21.0 o mapa não manda mais o rastro para dentro
  do alvo. O alvo 0.10.1 real (CONFIRMADO: construí o `template("old")` com a skill 0.10.1 do commit 97a1718) tem
  `.swarm/emit/manifest.json5`, `.swarm/facts/inventory.json5` e `.swarm/facts/graph.json5`. Hoje `mover_para_zonas`
  (TestCA02, 2 testes: `test_ca02_le_chaves_pt_e_grava_em_ingles`, `test_ca02_le_chaves_pt_brief_continua`) os põe em
  `regeneracao/` — um alvo que a 0.21.0 não produz. Com a troca, o alvo da rodada 4 fica na árvore D-92.
- Sem `CS_FABRICA_DIR`, o `upgrade --apply` da 0.21.0 sobre o alvo 0.10.1 (`applied()`, l.599) moveria o manifesto do
  emit para `~/.codebase-specialists/` do HOME real (CA-04 + RNF-03).

## Necessidade

SUSPEITA (não reproduzida): os 2 testes de TestCA02 só quebram se a 0.21.0 (`harness install`, `cs-estado start/brief`)
recusar ou ler errado um alvo com `regeneracao/` sobrando ou com o inventário fora de `projeto/conhecimento/`. A task 06
promete que o `mem.py` "ainda acha no lugar antigo durante a migração". A troca é de consistência do mapa; o founder pode
recusar este patch sem perder a proteção do HOME (separável: só o bloco `setUpModule`).

## O que NÃO muda (analisado, sem efeito)

- l.593 e l.1028: o filtro `not k.startswith(".swarm/backups/")` — as cópias saem do alvo na 0.21.0; o filtro fica sem
  objeto, não quebra.
- l.1131-1138 (`test_ca06_upgrade_logs_jsonl_continuam_iguais`): os `.jsonl` do alvo 0.10.1 (CONFIRMADO no template:
  `events.jsonl`, `memory/episodes.jsonl`, `state/ledger.jsonl`, `.engine/*.jsonl`) ficam todos no alvo
  (`trabalho/…`, `.engine/`); nenhum é rastro da fábrica.
- `sd_rel`/`sd_path` nunca são chamados com chave da fábrica (grep das chamadas: `events.jsonl`, `state/…`, `team.json5`,
  `run.json5`, `harness/…`).

## O que o teste continua provando

As mesmas 184 asserções, os mesmos 111 `def`/classes (+2 novos, nenhum removido), os mesmos skips. CA02: o motor novo lê
as chaves pt e grava em inglês num alvo antigo levado ao layout atual sem `upgrade`.

`git apply --check` deste patch: RC 0. Conferido por simulação (alvo sintético com `emit/manifest.json5`,
`facts/{inventory,graph,rules}.json5`, `probes/bank.json5`, `tmp/`): manifesto e banco vão para `alvo.fabrica/`,
inventário/grafo para `.swarm/projeto/conhecimento/`, nenhuma pasta `<fabrica>` nasce no alvo, `tmp/` sai.
