# 04 — Oráculos congelados e testes do produto

Política aprovada (D-66, opção A): cada campanha afetada recebe **uma mudança oficial** (patch + PORQUE) gerada pelo
mesmo mapa de renomeação, com o diff mostrado ao founder. Patches antigos em `mudanca-oficial/` são história: a nova
mudança é gerada contra o arquivo ATUAL do oráculo. `ESPEC.md` e `base.txt` congelados não se editam fora da mudança oficial.

Classes (por linha): **a** = asserta nome/existência (quebra) · **b** = chama/grava por caminho (quebra na fase 2,
às vezes na 1) · **c** = só chama por nome do motor em inglês (passa pela compatibilidade) · **d** = comentário.

## Oráculos no PORTÃO (rodam a cada feature)

| Campanha | Fase 1 | Fase 2 | O que trava | Próx. nº de mudança oficial |
|---|---|---|---|---|
| iter13 `test_menores.py` | quebra | quebra | tupla `SKILLS` com 23 nomes en (`:55-79`, inclui as 5 que saem), `.swarm/bin/<bin> <sub>` no corpo (`:150,189`), `SD/bin/cs-state` (`:498`) | 03 |
| iter16 `test_uso_real.py` | quebra | quebra | `.claude/orchestrator.md` (`:849`), mensagem com `.swarm/panel` (`:382`), fixtures | 01 |
| iter18 | quebra | quebra | `reviewer.md` ×4 plataformas, `orchestrator.md`, `cs-orchestrator.mdc`, `cs-state review --task` (`:349-401`) | 01 |
| iter19 | quebra | quebra | `readlink … endswith("cs-precommit")` (`:368`), `SD/harness/<mod>.py` (`:119`) | 04 |
| iter20 | quebra | quebra | `.swarm/harness/guard.py` (`:53-59`), `orchestrator.md`, `skills/board`, `cs-precommit` | 01 |
| iter21 | quebra | quebra | `skills/correct/SKILL.md` (`:1141,1248`), `cs-mem check` executado por caminho (`:1273-1277`) | 04 |
| iter22 | quebra | quebra | `SD/bin/cs-state` existe (`:204`), hook com `%s/bin/cs-state …` (`:237-365`), varredura `--help` × guard (`:217-226`: subcomando pt no help sem regra no guard reprova) | 01 |
| iter23 | quebra | quebra | `skills/plan-sprint`, `orchestrator.md`, `specialists.mk` (`:745-746`) | 04 |
| iter24 | quebra | quebra | `SD/bin/cs-state` (`:225`), `bash %s/bin/cs-state waive-verify…` por ator | 01 |
| iter25 | passa | quebra | só `SD/harness/state.py` por caminho (`:92`) | 03 |
| iter26 | quebra | quebra | `specialists.mk` (`:479`), `orchestrator.md` (`:1105-1125`) | 03 |
| iter27 | quebra | quebra | `specialists.mk`, `orchestrator.md`, `state/auto-plan.md` (`:1508`), **trava de flags pt** (`:81-94`) | 03 |
| iter28 | quebra | quebra | templates `orchestrator.md`, `state/close-*.md`, `move.md` (`:1354-1362`); regex sobre a saída do `next` (`cs-state close <id> --summary`, `:444-684`) | 02 |
| iter29 | quebra | quebra | `skills/new-task|new-story` (`:1611`), `state/new-*.md` (`:1454`), título `#### cs-session save` em `docs/06` (`:1477-1517`) | 01 |
| iter30 | passa | quebra | `.swarm/knowledge/nota-da-ana.md` (`:45,328`) — entra no portão ao fechar a iter30 | 01 |

## Fora do portão

| Campanha | Fase 1 | Fase 2 | Observação |
|---|---|---|---|
| iter10 | quebra | quebra | **D-35** (comparação teste a teste contra o HEAD; 20 falhas + 1 erro já no HEAD). 14 skills en (`:1495-1640`). Próx.: 04 |
| iter15 | quebra | quebra | **D-35** (4 falhas no HEAD). **Trava frontal**: `OLD_NAME_RE` (`:62-66`) proíbe `salvar-sessao`, `carregar-sessao`, `planejar-sprint`; `RENAMES` (`:55`) fixa pt→en; exige os nomes en em 4 plataformas (`:345-363`), no CLAUDE.md e no kernel (`:391-396`); `TestR1` varre SKILL.md/docs/templates (`:431-459`). Próx.: 03 |
| iter9 | quebra | quebra | cópia divergente de `test_swarm_dir.py`, já vermelha |
| iter11, iter12 | passa/incerto | quebra | dependem de recursos privados (`$CS_*`) |
| iter14 | quebra | passa | lê `state/auto-approve.md` (`:803`), que sai |
| iter17 | passa | passa | testa o harness de DESENVOLVIMENTO, nada do produto |
| m5 | quebra | quebra | 36 `cs-auto`, ator `orchestrator`, templates |
| harness-dev | passa | passa | sem nomes do produto |

## Travas de nome (o que proíbe ou exige nome específico)
- `iter15:55,62,218,393` — mapa pt→en e varredura de nome antigo (inverter).
- `iter13:55` — 23 nomes en.
- `iter10:1497` — 14 skills → `cs-state new|close|…`.
- `iter27:81` + `scripts/emit/tests/test_iter27_textos.py:20-25` — flags pt proibidas; exemplos `cs-state new …` são
  EXECUTADOS (`ran > 0`: com o texto novo o teste acha zero exemplos e falha).
- `scripts/emit/tests/test_iter23_emit.py:12,34-36` — exige `cs-state new sprint`/`cs-state plan` no template.
- `scripts/harness/tests/test_swarm_dir.py:336-454` — constante única: `.swarm` fica, mas fixa `state_dir`,
  `facts_dir`, `.swarm/harness/guard.py`, os 5 wrappers em `.swarm/bin`, `CS_BIN = .swarm/bin`.
- `scripts/doctests/tests/test_commands_parse.py:79-87,170,214` — todo comando citado nos docs precisa parsear na CLI
  real; o regex só conhece `cs-(state|mem|…)` e `.swarm/bin/`.

## Testes do produto (mudam junto com o código; não precisam de mudança oficial)

| Suíte | Afetados | Fase |
|---|---|---|
| scripts/harness/tests | 34 de 44 | ambas |
| scripts/emit/tests | 8 de 12 | ambas |
| scripts/upgrade/tests | 7 de 11 (+ testes novos do kind `mover-para-zonas` e da poda de skills antigas) | ambas |
| scripts/memory/tests | 6 de 8 | ambas |
| scripts/probes/tests | 8 de 14 | 2 |
| scripts/team/tests | 7 de 11 | ambas |
| scripts/stage/tests | 4 de 8 (`test_check_bins.py:24-32`) | ambas |
| scripts/scan, verify, panel, interview, sanitize, facts, doctests | 4, 3, 3, 2, 1, 1, 1 | ambas/2 |
| scripts/cslib/tests, evals/tests, .claude/tools/tests | 0 | — |

Total: 114 arquivos (26 oráculos + 88 testes); severidade 15 high, 79 medium, 13 low, 7 info.
Dados por arquivo e por classe: `dados/inv-testes-por-arquivo.json`.
