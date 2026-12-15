# PORQUÊ — mudança oficial 06 do oráculo iter10: a árvore canônica no alvo (iter35)

Decisões: **D-92** (árvore canônica no alvo: inventário e grafo saem de `regeneracao/` para `projeto/conhecimento/`,
B-123; o rastro da fábrica sai do alvo), **D-102** (todas as mudanças oficiais dos oráculos antigos numa decisão só),
**D-35** (iter10 fora do portão: comparação teste a teste contra o HEAD). CA da iter35: CA-01, CA-02, CA-03.

Arquivo: `campanhas/iter10/oraculo/test_estado_arvore.py`. `test_upgrade_u1_u2.py` não muda (ver INVENTARIO).

## Trocas (linha do congelado → antigo → novo → por quê)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 80-81 | `PASTAS["facts/inventory.json5"] = "regeneracao/inventario.json5"`, `["facts/graph.json5"] = "regeneracao/grafo.json5"` | `projeto/conhecimento/inventario.json5`, `projeto/conhecimento/grafo.json5` | D-92/B-123, CA-03 |
| antes de `sd()` (l.185) | — | `setUpModule` aponta `CS_FABRICA_DIR` para um temporário; `tearDownModule` o apaga e restaura o ambiente | CA-02 + RNF-03 (pasta da fábrica no HOME por padrão) |

O `emit_target()` (l.1565-1577, setUpClass da classe das skills emitidas, 8 testes) grava o inventário e o grafo do
fixture pelo `PASTAS`: com a troca, eles vão para onde a 0.21.0 os lê. O `emit` grava o manifesto na pasta da fábrica:
sem `CS_FABRICA_DIR`, cada execução do oráculo criaria `~/.codebase-specialists/cs-arvore-emit-*-<hash>/` no HOME real.

## O que o teste continua provando

As mesmas 299 asserções (`self.assert*`/`self.fail`), os mesmos 155 `def`/classes (+3 novos: `setUpModule`,
`_fabrica_fim`, `tearDownModule`; nenhum removido), o mesmo skip. Só o LUGAR do fixture de inventário/grafo muda.

## Necessidade

SUSPEITA (não reproduzida): só quebra se o `emit` da 0.21.0 deixar de ler o lugar antigo (`scripts/emit/knowledge.py:111`
hoje lê "a pasta de fatos + inventário e grafo (zona de regeneração)"). A proteção do HOME é CONFIRMADA como necessária
pelo desenho (CA-02: o manifesto do emit vai para a pasta da fábrica; RNF-03: padrão no HOME).

`git apply --check` deste patch: RC 0 (no HEAD 027af0b + árvore de trabalho atual).
