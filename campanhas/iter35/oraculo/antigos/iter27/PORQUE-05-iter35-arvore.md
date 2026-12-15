# PORQUÊ — mudança oficial 05 do oráculo iter27: só a pasta da fábrica isolada (iter35)

Decisões: **D-92** (o rastro da fábrica sai do alvo para `$CS_FABRICA_DIR/<nome>-<hash>`, padrão no HOME — RNF-03),
**D-102**. CA da iter35: CA-02.

Arquivo: `campanhas/iter27/oraculo/test_iter27.py`.

## Troca

| Linha | Antigo | Novo |
|---|---|---|
| antes de `tearDownModule` (l.386) | — | `setUpModule` aponta `CS_FABRICA_DIR` para um temporário; `tearDownModule` chama `_fabrica_fim()` (apaga e restaura o ambiente) |

Nenhuma asserção muda (150 antes e depois; 206 `def`/classes + 2 novos; nenhum removido; mesmos skips).

## Por quê

O oráculo instala e emite com a skill sob teste e roda `upgrade --apply` sobre alvos de skills antigas (0.13.1, 0.14.0).
Na 0.21.0 o emit e o upgrade gravam o rastro (manifesto, cópias) na pasta da fábrica, que por padrão fica no HOME. Sem o
isolamento, cada rodada do oráculo (no portão, nos dois Pythons) criaria pastas `~/.codebase-specialists/<alvo>-<hash>/`
no HOME real. É proteção, não troca de asserção: o founder pode preferir pôr `CS_FABRICA_DIR` no `portao.sh` (fora do
escopo de escrita da feature) e recusar este patch.

## O que NÃO muda (analisado, sem efeito)

- l.142 e l.146: regex/lista de NOMES de comando da CLI (`facts spotcheck`, `probes`), não caminho.
- l.790-797 (`emitted_text_lines`): anda em `.swarm/emit` — pasta que não existe desde a iter31 (o manifesto foi para
  `regeneracao/`) e continua não existindo; a lista de textos emitidos não muda.
- l.1605: "fonte dos textos emitidos" é prosa sobre `assets/templates/` da skill.

`git apply --check` deste patch: RC 0.
