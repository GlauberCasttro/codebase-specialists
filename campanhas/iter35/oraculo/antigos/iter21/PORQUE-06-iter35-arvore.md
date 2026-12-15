# PORQUÊ — mudança oficial 06 do oráculo iter21: inventário e grafo do fixture em projeto/conhecimento (iter35)

Decisões: **D-92** (inventário e grafo saem de `regeneracao/` para `projeto/conhecimento/`, B-123), **D-102**. CA da
iter35: CA-03 (o `cs-memoria buscar` lê inventário e grafo em `projeto/conhecimento/`, mesmos resultados).

Arquivo: `campanhas/iter21/oraculo/test_iter21.py`.

## Trocas (linha do congelado → antigo → novo)

| Linha | Antigo | Novo |
|---|---|---|
| 267 | `make_domain_repo(zonas=True)` grava `inventory.json5` em `/regeneracao/inventario.json5` e `graph.json5` em `/regeneracao/grafo.json5` | `/projeto/conhecimento/inventario.json5` e `/projeto/conhecimento/grafo.json5` |
| antes de `tearDownModule` (l.290) | — | `setUpModule` (CS_FABRICA_DIR num temporário) + `_fabrica_fim()` no `tearDownModule` |

## Por quê

O fixture do domínio (estufa) é a entrada de todos os alvos do oráculo no layout atual: a memória (`cs-mem search/inject`)
usa inventário e grafo como camadas de fatos (`scripts/memory/mem.py:64-75`, F3 da E2). Na 0.21.0 eles moram em
`projeto/conhecimento/`; o fixture tem de estar onde o produto os lê, senão a memória busca sem essas camadas.

## Necessidade

SUSPEITA (não reproduzida): quebra só se o `mem.py` da 0.21.0 deixar de achar o lugar antigo — a task 06 promete que ele
"ainda acha no lugar antigo durante a migração". Mesmo com o fallback, o fixture fica num layout que a 0.21.0 não produz;
a troca o põe na árvore D-92. A proteção do HOME é preventiva (os alvos rodam `harness install`/fluxos do motor; se algum
estágio da fábrica rodar, escreve em `$CS_FABRICA_DIR`).

## O que NÃO muda (analisado, sem efeito)

- `zonas=False` (alvo 0.10.1): continua no layout antigo (`/facts/…`), é a entrada.
- l.566 e l.1171: varrem texto e `.jsonl` sob `.swarm/` à procura do rastro do `cs-mem` (memória em `trabalho/memoria`,
  que fica no alvo).
- `painel`, `grafo de etapas`, `etapas`: são palavras do DOMÍNIO inventado (`src/painel/`, "grafo de etapas do
  cultivo"), não zonas.
- `prova_real.py`: só cita "fonte"/"grafo" como texto; roda fora do unittest (sem `setUpModule`) e depende de recurso
  privado — LACUNA, não analisado em execução.

## O que o teste continua provando

As mesmas 170 asserções, os mesmos 158 `def`/classes (+2 novos, nenhum removido).

`git apply --check` deste patch: RC 0.
