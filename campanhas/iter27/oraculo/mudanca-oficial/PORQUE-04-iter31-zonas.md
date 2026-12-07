# PORQUÊ — mudança oficial 04 do oráculo iter27: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

Os alvos das skills antigas (0.13.1 `base-0131`, 0.14.0 `base-0140-legada` e `base-0140-nova`) são a ENTRADA do
upgrade ou a referência byte a byte e continuam no layout antigo. O oráculo marca, por raiz, o layout antigo
(`_OLD_ROOTS`: raiz instalada por skill antiga e os clones dela) e tira a marca depois do `upgrade --apply` da skill
sob teste (`ca08_state`, `ca09_state`).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 54 (+55-90) | — | `HD`, `OLD_HD`, `ZONE_DIRS`/`OLD_ZONE_DIRS`, `EVENTS`/`OLD_EVENTS`, `_OLD_ROOTS`, `_hd`, `_zone_dirs`, `_events`, `_run_json5`, `_sessoes`, `_item_rel` | `harness`, `backlog`, `state`, `archive`, `events.jsonl`, `run.json5`, `state/sessoes` |
| 167 | `tool`: `.swarm/harness/<name>.py` | `_hd(root)/<name>.py` | `harness` → `motor/harness` |
| 257 | `all_items`: `.swarm/<zona>` | `_zone_dirs(root)[zona]` (rótulo inalterado) | `backlog`, `state`, `archive` |
| 417 (+454-457) | — | `make_target` marca a raiz da skill antiga | — |
| 424-425 | `.swarm/events.jsonl` (modo árvore) | `_events(dest)` | `events.jsonl` → `trabalho/eventos.jsonl` |
| 434 (+475-478) | — | `clone` propaga a marca | — |
| 567 | `approve`: `.swarm/harness/auto.py` | `_hd(root)/auto.py` | `harness` |
| 572, 668 | `.swarm/state/mandatos/<id>` | `_zone_dirs(root)["state"]/mandatos/<id>` | `state` → `trabalho/estado` (prefixo) |
| 709 | `.swarm/run.json5` (alvo 0.14.0 antigo) | `_run_json5(root)` (antigo nesse alvo) | `run.json5` → `projeto/execucao.json5` |
| 748 | `specialists.mk` (raiz) | `.swarm/motor/atalhos.mk` no alvo nas zonas; `specialists.mk` no alvo antigo | `specialists.mk` → `motor/atalhos.mk` |
| 1822, 1831, 1859 | `MEASURE`: `sys.path` = `<alvo>/.swarm/harness`; `.swarm/events.jsonl` | `argv[3]` = `_hd(root)`, `argv[4]` = `_events(root)` | `harness`, `events.jsonl` |
| 1891 | `tput_items`: `.swarm/events.jsonl` | `_events(root)` | `events.jsonl` |
| 1907 | `.swarm/harness/hcore.py` depois do upgrade (+ a raiz sai da marca) | `HD/hcore.py` | `harness` |
| 1954 | `.swarm/events.jsonl` | `_events(root)` | `events.jsonl` |
| 1977 | `.swarm/state/sessoes` (alvo 0.14.0) | `_sessoes(src)` (antigo nesse alvo) | `state/sessoes` → `trabalho/sessao` |
| 2019 | chave = `relpath(p, raiz)` comparando 0.14.0 (layout antigo) × skill sob teste (zonas) | chave = `<zona>/<caminho dentro da zona>` (`_item_rel`) | zonas |
| 2033, 2035 | `events0` em `.swarm/events.jsonl`; (+ a raiz sai da marca depois do apply) | `_events(root)` (antigo antes do apply) | `events.jsonl` |
| 2062 | `.swarm/events.jsonl` depois do apply | `EVENTS` | `events.jsonl` |
| 2078 | `.swarm/run.json5` depois do apply | `_run_json5(root)` | `run.json5` |

Linhas trocadas: 20 removidas / 68 acrescentadas.

## Testes afetados (falhas na entrega: 54 FAIL + 7 ERROR = 61)

| Teste | Classe | Evidência |
|---|---|---|
| TestCA01 (12), TestCA02 (14), TestCA03 (7), TestCA04 (7 que usam `fresh`/`fresh_base`), TestCA05 (2), TestCA07 (8), TestCA08 controle_arquivo_do_item e controle_criterio (2) | CAMINHO | fixture `make_target(SKILL, "base-nova")` → can't open `base-nova/.swarm/harness/state.py` — CONFIRMADO |
| TestCA08 arvore/sessao/estado/eventos/replay (5 ERROR) | CAMINHO | `ca08_state`: apply ok; FileNotFound `ca08-atualizado/.swarm/harness/hcore.py` (l.1907) — CONFIRMADO |
| TestCA09.test_ca09_apply_sai_0_e_validate_strict_passa | CAMINHO | can't open `ca09-atualizado/.swarm/harness/state.py` — CONFIRMADO |
| TestCA09.test_ca09_disco_passa_a_kind_epic | CAMINHO | `{}`: `all_items` varre `.swarm/<zona>` depois do apply (l.2057) — CONFIRMADO |
| TestCA09.test_ca09_events_jsonl_intacto | CAMINHO | FileNotFound `ca09-atualizado/.swarm/events.jsonl` (l.2062) — CONFIRMADO |
| TestCA09.test_ca09_version_0150 | CAMINHO | FileNotFound `ca09-atualizado/.swarm/run.json5` (l.2078) — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (152 → 152 `assert`); nenhum `def` removido ou renomeado; nenhum skip
  novo (17 → 17 ocorrências de `skip`, todas pré-existentes).
- `events_path_problems` (o plano cita `.swarm/events.jsonl`) NÃO foi tocado: esses testes passam na entrega.
- `--no-settings`/`--no-makefile` no controle do CA-03 ficam (não é caminho; ver LACUNA).
- A comparação byte a byte com a 0.14.0 segue exigindo o MESMO conjunto de itens e o MESMO texto; só a chave deixa de
  carregar o nome da pasta da zona.
