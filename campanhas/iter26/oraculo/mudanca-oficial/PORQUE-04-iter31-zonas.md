# PORQUÊ — mudança oficial 04 do oráculo iter26: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` em zonas; o produto 0.19.0 tem UM layout só e só o `upgrade`
(ação `mover-para-zonas`) lê o antigo. Fonte única: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a
`.swarm/`; prefixo de segmentos, o mais longo vence). Só troca de caminho.

O alvo legado 0.13.1 (`base-legado`) é a ENTRADA do upgrade e continua no layout antigo; o oráculo marca, por raiz, o
layout antigo (`_OLD_ROOTS`: a raiz da skill antiga e os clones dela) e tira a marca da raiz atualizada depois do
`upgrade --apply`.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 52 (+53-75) | — | `HD`, `OLD_HD`, `ZONE_DIRS`/`OLD_ZONE_DIRS`, `EVENTS`/`OLD_EVENTS`, `_OLD_ROOTS`, `_hd`, `_zone_dirs`, `_events` | `harness`, `backlog`, `state`, `archive`, `events.jsonl` |
| 113, 127, 146 | `.swarm/harness/{state,mem,guard}.py` | `_hd(root)/{state,mem,guard}.py` | `harness` → `motor/harness` |
| 201 | `all_items`: `.swarm/<zona>` | `_zone_dirs(root)[zona]` (rótulo da zona inalterado) | `backlog`, `state`, `archive` |
| 344 (+368-371) | — | `make_target` marca a raiz da skill antiga | — |
| 351-352 | `.swarm/events.jsonl` (modo árvore) | `_events(dest)` | `events.jsonl` → `trabalho/eventos.jsonl` |
| 361 (+389-392) | — | `clone` propaga a marca | — |
| 466 (+498) | — | depois do `upgrade --apply` a raiz sai da marca | — |
| 483 | `specialists.mk` (raiz) | `.swarm/motor/atalhos.mk` no alvo nas zonas; `specialists.mk` no alvo antigo (o controle `pt_hits` do legado segue lendo o mesmo arquivo) | `specialists.mk` → `motor/atalhos.mk` |
| 521, 535, 542, 596 | `SPY`: `sys.path` = `<alvo>/.swarm/harness` | o diretório do motor do alvo vai como `argv[3]` = `_hd(root)`; argumentos do `state.main` passam a `argv[4:]` | `harness` |
| 629 (+629-636) | — | `_show_in_zones`: no `show` capturado ANTES do upgrade (layout antigo), `.swarm/<zona>/` → pasta da zona pelo mapa | `backlog`→`trabalho/backlog`, `state`→`trabalho/estado`, `archive`→`trabalho/arquivo` |
| 660 | `show` do épico depois do upgrade == `show0` (cita `.swarm/state/epicos/…`) | == `_show_in_zones(show0)` (cita `.swarm/trabalho/estado/epicos/…`); o resto da saída segue exigido igual | `state` → `trabalho/estado` |
| 973 | `.swarm/state/ledger.jsonl` | `.swarm/trabalho/estado/ledger.jsonl` | `state` → `trabalho/estado` (prefixo) |

Linhas trocadas: 13 removidas / 56 acrescentadas.

Revisão 2 (rodada do tech-lead no worktree): o `TestCA02.test_ca02_controle_arquivo_antigo_epico_continua_lido` falhou
só porque a expectativa (o `show` de antes do upgrade) citava o caminho antigo do arquivo do épico; a troca acima
aplica o mapa só a esse caminho.

## Testes afetados (falhas na entrega: 32 FAIL + 2 ERROR = 34)

| Teste | Classe | Evidência |
|---|---|---|
| 2 setUpClass + TestCA01..CA06, CA08, CA09 (fresh) | CAMINHO | fixture `make_target(SKILL, "base-nova")` → can't open `.swarm/harness/state.py` (l.113) — CONFIRMADO |
| up_clone/upgraded (CA01 legado, CA02/CA03 controles, CA07 validate) | CAMINHO | can't open `base-legado-atualizado/.swarm/harness/state.py` (motor já nas zonas depois do apply) — CONFIRMADO |
| TestCA02.test_ca02_controle_arquivo_antigo_epico_continua_lido; TestCA03.test_ca03_controle_bug_antigo_continua_com_o_texto | CAMINHO | `item ... sem arquivo na árvore`: `all_items` varre `.swarm/state` depois do apply — CONFIRMADO |
| TestCA07.test_ca07_controle_itens_antigos_continuam_legiveis | CAMINHO | `items1` vazio (mesma varredura) ≠ `items0` — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (91 → 91 `assert`); nenhum `def` removido ou renomeado (123 → 127: 4 auxiliares novos); nenhum skip novo.
- `os.path.join(SD, "emit")` na varredura dos textos emitidos fica (o mapa só tem `emit/manifest.json5`; ver LACUNA).
- O alvo legado segue construído e conferido no layout antigo (entrada do upgrade); `pt_hits(src)` mede o mesmo.
