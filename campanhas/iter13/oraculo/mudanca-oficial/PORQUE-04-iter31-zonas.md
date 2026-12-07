# PORQUÊ — mudança oficial 04 do oráculo iter13: zonas da `.swarm/` (iter31, fase 2)

Decisão: iter31 fase 2 (0.19.0), **CA-09..CA-13** — a `.swarm/` passa a ter zonas (`motor/`, `projeto/`,
`trabalho/`, `regeneracao/`, `docs/`, `fonte/`) e o produto tem UM layout só. Fonte única dos caminhos: `nomes.json5`
chave `pastas` (mapa antigo→novo relativo a `.swarm/`, casa por prefixo de segmentos, o mais longo vence) e o mapa de
renomeação §6. Só troca de caminho; nomes (fase 1) já estão no congelado pela mudança 03.

Este oráculo constrói só alvos NOVOS (fixture `TreeBase` com estado sintético; `cs.py init` + `harness install`), nunca
um alvo de versão antiga — então todo caminho da `.swarm/` passa para a zona.

As trocas ficam em constantes novas no topo (`BIN`, `EVENTS`, `TEAM_F`, `FACTS`, `KNOWLEDGE`, `TREE_ZONES`), usadas
nos pontos de uso.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (`pastas`) |
|---|---|---|---|
| 46 (+7 linhas) | — | constantes `BIN`, `EVENTS`, `TEAM_F`, `FACTS`, `KNOWLEDGE`, `TREE_ZONES` | bin, events.jsonl, team.json5, facts, knowledge, backlog/state/archive |
| 54 | comentário `.swarm/bin/<bin> <sub>` | `.swarm/motor/comandos/<bin> <sub>` | bin |
| 79 | comentário `.swarm/bin/cs-autonomo <ato>` | `.swarm/motor/comandos/cs-autonomo <ato>` | bin |
| 108-109 | `cited_commands`: regex `` `(\.swarm/bin/<bin> …)` `` | `` `(\.swarm/motor/comandos/<bin> …)` `` | bin |
| 152 | `cmd = ".swarm/bin/%s %s"` | `".swarm/motor/comandos/%s %s"` | bin |
| 190 | mensagem `.swarm/bin/cs-autonomo` | `.swarm/motor/comandos/cs-autonomo` | bin |
| 332 | `SD/events.jsonl` | `SD/trabalho/eventos.jsonl` | events.jsonl |
| 359 | `SD/team.json5` | `SD/projeto/time.json5` | team.json5 |
| 360-362 | `SD/facts/{rules,business_rules,glossary}.json5` | `SD/projeto/fatos/…` | facts |
| 363 | `SD/knowledge/collision.json5` | `SD/projeto/conhecimento/collision.json5` | knowledge |
| 499 | `SD/bin/cs-estado` | `SD/motor/comandos/cs-estado` | bin |
| 526 | zonas `backlog`, `state`, `archive` | `trabalho/backlog`, `trabalho/estado`, `trabalho/arquivo` | backlog, state, archive |
| 529 | `SD/events.jsonl` (existência + mensagem) | `SD/trabalho/eventos.jsonl` | events.jsonl |
| 553 | `startswith("SD/backlog/")` | `startswith("SD/trabalho/backlog/")` | backlog |

Linhas trocadas: 16 removidas / 23 acrescentadas (7 são as constantes novas).

## Testes afetados (13 falhas na entrega: 10 FAIL + 3 ERROR)

| Teste | Classe | Evidência |
|---|---|---|
| TestR1EmitSkillsMultiplataforma.test_cursor_23_skills_com_politica_e_comando_real | TRAVA (exige `.swarm/bin/`) | l.153 `'.swarm/bin/cs-estado quadro' not found`; o corpo cita `.swarm/motor/comandos/cs-estado quadro` — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_copilot_23_skills_com_politica_e_comando_real | TRAVA | idem — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_codex_23_skills_com_texto_so_humano_e_comando_real | TRAVA | idem — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_claude_code_continua_igual | TRAVA | idem — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_guard_continua_bloqueando_os_comandos_humanos_citados | TRAVA (regex `cited_commands`) | l.190 `não cita .swarm/bin/cs-autonomo aprovar` — CONFIRMADO que a falha é o prefixo; SUSPEITA sobre o 2º passo (`auto.human_act_in_command` com o prefixo novo) — não rodado contra a 0.19.0 |
| TestR2RerouteRetryNaArvore.test_reroute_atualiza_agent_no_arquivo_e_evento_de_para | CAMINHO (fixture) | `RECUSADO: team.json5 ausente` — a fixture grava `.swarm/team.json5` — CONFIRMADO |
| TestR2RerouteRetryNaArvore.test_retry_atualiza_route_no_arquivo_e_evento_de_para | CAMINHO (fixture) | idem — CONFIRMADO |
| TestR2RerouteRetryNaArvore.test_retry_por_decisao_humana_mantem_arquivo_coerente | CAMINHO (fixture) | idem — CONFIRMADO |
| TestR3InitNasceEmArvore.test_zonas_da_arvore_e_nenhum_board_plano | CAMINHO | l.527 `zona da árvore ausente: .swarm/backlog` — CONFIRMADO |
| TestR3InitNasceEmArvore.test_nasce_em_arvore_sem_migracao | CAMINHO | l.533 `cadeia de eventos vazia` (lia `.swarm/events.jsonl`) — CONFIRMADO |
| TestR3InitNasceEmArvore.test_cs_state_tree_e_board_funcionam_sem_migrate | CAMINHO | ERROR FileNotFound `.swarm/bin/cs-estado` — CONFIRMADO |
| TestR3InitNasceEmArvore.test_arvore_utilizavel_e_validate_verde | CAMINHO | idem; a asserção l.553 passa a exigir `trabalho/backlog/` — CONFIRMADO |
| TestR3InitNasceEmArvore.test_reinstalar_mantem_arvore | CAMINHO | idem — CONFIRMADO |

UPGRADE: nenhum. OUTRA: nenhuma.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (61 `self.assert*` antes e depois); nenhum `def` removido ou renomeado
  (20 `def test_*` antes e depois); nenhum skip novo.
- O caminho antigo não é aceito em lugar nenhum: os testes passam a exigir SÓ o novo (a 0.19.0 tem um layout só).
- A checagem de "nenhum `board.json5` plano" continua sobre toda a `.swarm/` (recursiva).
- O docstring do módulo (l.5-10) ainda descreve "backlog/ state/ archive/" como zonas — prosa, não caminho testado.
