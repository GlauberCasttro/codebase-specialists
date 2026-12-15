# PORQUÊ — mudança oficial 01 do oráculo iter33: sondas na pasta da fábrica (iter35)

Decisões: **D-92** (as sondas são rastro da fábrica, fora do alvo), **D-102**. CA da iter35: CA-01, CA-02.

Arquivo: `campanhas/iter33/oraculo/test_iter33.py`.

## Trocas (linha do congelado → antigo → novo)

| Linha | Antigo | Novo |
|---|---|---|
| 12 | — | `import glob` |
| antes de `run()` (l.54) | — | `setUpModule` (CS_FABRICA_DIR num temporário; também em `GIT_ENV`, o env de TODO subprocesso deste oráculo, calculado na importação), `_fabrica_fim` (apaga, restaura), `fabricas_de`, `na_fabrica`, `tearDownModule` |
| 87-91 | `probes_dir`: `.swarm/regeneracao/sondas` ou `.swarm/probes` no alvo, senão "pasta de sondas não achada" | `na_fabrica(root, "sondas")`: a pasta `sondas` da pasta da fábrica do alvo (exatamente uma; nunca no alvo) |

## Testes afetados (8)

`probes_dir` é chamado por `generate()` (l.94-98) e por `TestCA02._scenario` (respostas em `sondas/exams/`, relatório
em `sondas/reports/`). Com a entrega, nenhuma das duas pastas existe no alvo e `probes_dir` levanta AssertionError:

TestCA01 (3: `test_layout_path_in_history_no_history_probes_same_totals`, `test_zone_path_in_history_no_history_probes`,
`test_non_git_target_no_history_probes_reason`), TestCA02 (2: `test_exam_without_history_excludes_history_probes`,
`test_exam_with_history_counts_history_probes`), TestCA03 (1), TestCA04 (2).

CONFIRMADO o contrário (o patch depende da entrega): o oráculo patcheado, rodado no HEAD
(`CS_SKILL_DIR=<raiz> python3 -m unittest test_iter33.TestCA01.test_non_git_target_no_history_probes_reason` numa cópia
fora do repositório), FALHA com `rastro sondas do alvo …/cs-synth-… na pasta da fábrica (…/cs-iter33-fabrica-…/<nome>-*):
esperado 1, veio []` — o HEAD ainda grava as sondas no alvo; o `HOME/.codebase-specialists` não foi criado.

## O que NÃO muda (analisado, sem efeito)

- l.212, 223, 327-331 (`commit_swarm_path` de `.swarm/probes/…`, `.swarm/regeneracao/sondas/…`, `.swarm/regeneracao/
  cartoes/…`): são caminhos do layout DESTA skill (0.10–0.20) postos no HISTÓRICO git do alvo; o B-111 exige que a
  cópia do exame não leve histórico nesse caso. Isso continua verdade na 0.21.0 (um alvo pode ter versionado o gabarito
  de uma versão anterior): o corretor precisa manter esses caminhos legados na lista de isolamento. Sem troca.
- TestCA05 (2, inspeção ast): não depende do lugar das sondas.

## Riscos (SUSPEITA, sem troca proposta)

- `layout_paths()` (l.182-193) e `test_no_zone_path_literal_in_criterion` (l.383-386) leem a seção `pastas` de
  `nomes.json5` por regex (`"chave": "valor"` por linha), e TestCA04 exige (l.327-328) que o mapa ainda produza
  `.swarm/regeneracao/sondas/item-da-ana.md` e `.swarm/cards/item-da-ana.md`. Se a task 02 marcar as zonas da fábrica
  mudando o VALOR ou o FORMATO dessas entradas (ex.: objeto em vez de string, ou `probes: "<fabrica>/sondas"`), esses
  testes quebram. A troca certa depende do formato que o corretor escolher: se acontecer, é nova mudança oficial com o
  formato real, não suposição agora.

## O que o teste continua provando

As mesmas 36 asserções, os mesmos 39 `def`/classes (+5 novos, nenhum removido). Banco sem sonda history quando a cópia
não terá histórico; history fora do score quando o exame saiu sem histórico; `.swarm/` alheia não tira o histórico;
isolamento por caminho do layout — tudo lido da pasta da fábrica.

## Suposições

Pasta da fábrica `<basename do caminho real>-<hash>`; dentro dela, a pasta `sondas/` (com `bank.json5`, `exams/`,
`reports/`) conserva o nome (em qualquer subpasta).

`git apply --check` deste patch: RC 0.
