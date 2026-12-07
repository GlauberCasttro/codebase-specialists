# PORQUÊ — mudança oficial 02 do oráculo iter22: a `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (CA-09..CA-13) — a `.swarm/` passa a ter zonas (`motor/`, `trabalho/`, `projeto/`,
`regeneracao/`); o produto 0.19.0 tem UM layout só e só o `upgrade` (ação `mover-para-zonas`) lê o antigo. Fonte única
das trocas: mapa `pastas` de `scripts/harness/engine/nomes.json5` (relativo a `.swarm/`; prefixo de segmentos, o mais
longo vence). Só troca de caminho; nenhuma regra nova.

O alvo 0.12.0 que o oráculo constrói com a skill antiga (`make_target(old_skill(), ...)`) é a ENTRADA do upgrade e
continua no layout antigo (`OLD_HD`/`OLD_BD`); o que muda é onde o teste procura o motor DEPOIS do `upgrade --apply`.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 46 (+47-50) | — | constantes `HD = .swarm/motor/harness`, `BD = .swarm/motor/comandos`, `OLD_HD`, `OLD_BD` (layout da 0.12.0) | `harness`, `bin` |
| 95-96, 102-103 | `st`/`st_ok`: `.swarm/harness/state.py` | `<hd>/state.py` (padrão `HD`; o alvo da 0.12.0 passa `OLD_HD`) | `harness` |
| 114, 119 | `hook_bash`: `.swarm/harness/guard.py` | `<hd>/guard.py` (padrão `HD`) | `harness` |
| 199, 202 | `make_target`: `st_ok(dest, ...)` | escolhe `hd, bd` pela skill que instalou (mesma regra que já escolhia `BIN`/`OLD_BIN`) | `harness`, `bin` |
| 206 | `need`: `.swarm/harness/guard.py`, `.swarm/bin/<bin>` | `<hd>/guard.py`, `<bd>/<bin>` | `harness`, `bin` |
| 239, 252, 258, 265, 271-273, 284 | comandos `.swarm/bin/cs-estado …` | `.swarm/motor/comandos/cs-estado …` | `bin` |
| 339-340 | antes do upgrade: `.swarm/harness/guard.py`, `.swarm/bin/cs-state` | `OLD_HD`/`OLD_BD` explícitos (entrada do upgrade, layout antigo) | — (não muda) |
| 365, 367 | depois do upgrade: `.swarm/harness/guard.py`, `.swarm/bin/cs-estado` | `HD/guard.py`, `BD/cs-estado` | `harness`, `bin` |

Linhas trocadas: 21 removidas / 26 acrescentadas.

## Testes afetados (falhas na entrega: 5 FAIL + 1 ERROR = 6)

| Teste | Classe | Evidência |
|---|---|---|
| TestCA01.test_ca01_principal_show_pelo_hook_liberado_e_imprime_markdown | CAMINHO | fixture `st_ok(dest, "init")` → can't open `.swarm/harness/state.py` (l.199/105) — CONFIRMADO |
| TestCA01.test_ca01_principal_board_continua_liberado_controle | CAMINHO | idem — CONFIRMADO |
| TestCA02.test_ca02_subagente_show_pelo_hook_liberado | CAMINHO | idem — CONFIRMADO |
| TestCA02.test_ca02_subagente_mutacao_continua_barrada | CAMINHO | idem — CONFIRMADO |
| TestCA03.test_ca03_todo_subcomando_do_argparse_tem_regra_no_guard | CAMINHO | idem — CONFIRMADO |
| TestCA04.test_ca04_upgrade_de_alvo_0120_lista_0121_e_libera_show | CAMINHO | `apply` saiu 0 (l.364 passou); FileNotFound `.swarm/harness/guard.py` depois do upgrade (l.365) — CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (29 → 29 `assert`); nenhum `def` removido ou renomeado; nenhum skip novo.
- O alvo 0.12.0 segue construído e conferido no layout antigo (é a entrada do upgrade); o hook do "antes" continua
  medindo o defeito no motor antigo.
- As docstrings que citam `.swarm/bin`/`.swarm/harness` ficam como estavam (texto, não critério).
