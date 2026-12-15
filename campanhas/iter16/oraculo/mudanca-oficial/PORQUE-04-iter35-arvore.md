# PORQUÊ — mudança oficial 04 do oráculo iter16: grafo em projeto/conhecimento, painel e exame na fábrica (iter35)

Decisões: **D-92** (inventário e grafo em `projeto/conhecimento/`, B-123; sondas e painel são rastro da fábrica, fora do
alvo), **D-102**. CA da iter35: CA-01, CA-02, CA-03.

Arquivo: `campanhas/iter16/oraculo/test_uso_real.py`.

## Trocas (linha do congelado → antigo → novo)

| Linha | Antigo | Novo | Testes |
|---|---|---|---|
| 35 | — | `import glob` | — |
| antes de "U1 — BOM" (l.100) | — | `setUpModule`/`tearDownModule` (CS_FABRICA_DIR num temporário), `fabricas_de`, `na_fabrica` | todos (o HOME real fica intocado) |
| 147 | `.swarm/regeneracao/grafo.json5` | `.swarm/projeto/conhecimento/grafo.json5` | TestU1BomGrafoDoScan (9, pelo setUpClass) |
| 897 | `.swarm/regeneracao/grafo.json5` | `.swarm/projeto/conhecimento/grafo.json5` | TestU12NamespaceEmStringCSharp (2, pelo setUpClass) |
| 382 | `assertIn(".swarm/regeneracao/painel/<agente>.json5", e)` | `assertRegex(e, "<nome do alvo>-[^/\s]+/(…/)?painel/<agente>\.json5")` — a mensagem aponta o arquivo do painel NA PASTA DA FÁBRICA do alvo | TestU3RefinoNoFastSemPainel (5 que usam `assert_refused_panel`) |
| 652 | relatório em `.swarm/regeneracao/sondas/reports/<agente>.json5` | `na_fabrica(root, "sondas", "reports", "<agente>.json5")` | TestU11CopiaDoExameComPainelPendente (1) |

Total afetado: 17 testes. CONFIRMADO por leitura: os quatro pontos abrem/citam o caminho literal antigo dentro do
alvo, que a iter35 esvazia (CA-01: não existe `regeneracao/`). A quebra em si não foi reproduzida (a entrega não
existe ainda).

## O que o teste continua provando

U1/U12: o grafo do scan tem as arestas exatas (BOM, linha do `using`, namespace em string). U3: a revisão recusada sem
painel diz "não consolidado" E aponta o arquivo do painel do agente — agora com o caminho exato da pasta da fábrica do
alvo (o regex exige o prefixo `<nome>-<hash>/` e o sufixo `painel/<agente>.json5`; não aceita `.swarm/regeneracao/`).
U11: a cópia do exame fica enquanto houver `why` pendente e sai depois. As mesmas 126 asserções (`assertIn` → um
`assertRegex`), os mesmos 109 `def`/classes (+5 novos, nenhum removido).

## O que NÃO muda (analisado, sem efeito)

- l.342-343, 376, 419, 444, 446, 455: o teste grava os cartões de entrada em `.swarm/trabalho/temporario/*.json5` e
  passa por `--file`. `team card set|revise --file` lê de qualquer caminho (`scripts/team/cards.py:275-280`, sem trava
  de lugar): continua valendo. Se o corretor passar a recusar `--file` dentro do alvo fora da árvore, isto vira quebra
  (SUSPEITA, não prevista no CA).
- l.353, 364, 371: `sp_path` do produto (`team/_shared_tmp/common.py:57`) segue o resolvedor de zonas — vai para onde o
  produto mandar.
- l.11, 26, 139, 335: docstrings (prosa).

## Suposições

Pasta da fábrica `<basename do caminho real>-<hash>`; dentro dela, `sondas/reports/<agente>.json5` e `painel/` conservam
os nomes das zonas (em qualquer subpasta); a mensagem do painel cita o caminho (absoluto ou com `~`) da pasta da fábrica.

`git apply --check` deste patch: RC 0.
