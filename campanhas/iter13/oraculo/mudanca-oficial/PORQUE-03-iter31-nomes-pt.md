# PORQUÊ — mudança oficial 03 do oráculo iter13: nomes em português (iter31, fase 1)

Decisões: **D-65** (nomes do produto em português, verbo + objeto; inglês aceito por baixo pela CLI), **D-67** (flags
e sugestões do motor em pt; agente `reviewer`→`revisor`), **D-73/D-74** (jargão fica; palavra comum vai a pt),
**D-76** (uma mudança oficial por oráculo, só troca de nome pela tabela única; o que seguir falhando depois da troca
sai do patch e vira possível regressão). B-100 (as 5 skills humanas do modo autônomo saem).

Fonte única dos nomes: `nomes.json5` (chaves `skills`, `skills_removidas`, `binarios`, `subcomandos`, `valores`) e o
mapa de renomeação §1/§2/§3. Caminhos de pasta da `.swarm/` (`bin/`) **não** mudam (fase 2).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 54-79 | tupla `SKILLS` (23 nomes en) | 18 nomes pt; ver abaixo | nomes.json5 `skills`, `binarios`, `subcomandos`, `valores`; mapa §1-§3 |
| 56 | `board` / `cs-state board` | `quadro-de-trabalho` / `cs-estado quadro` | skills.board; binarios; subcomandos.cs-state.board |
| 57-61 | `new-epic/-sprint/-feature/-task/-story` / `cs-state new <tipo>` | `criar-epico/-sprint/-feature/-tarefa/-historia` / `cs-estado criar <epico\|sprint\|feature\|tarefa\|historia>` | skills.new-*; subcomandos.new; valores.cs-state.new |
| 62-66 | `close-task/-feature/-sprint/-epic/-story` / `cs-state close` | `fechar-tarefa/-feature/-sprint/-epico/-historia` / `cs-estado fechar` | skills.close-*; subcomandos.close |
| 67 | `reopen` / `reopen` | `reabrir-item` / `reabrir` | skills.reopen; subcomandos.reopen |
| 68 | `park` / `park` | `pausar-feature` / `pausar` | skills.park; subcomandos.park |
| 69 | `move` / `move` | `mover-item-do-quadro` / `mover` | skills.move; subcomandos.move |
| 70-73 | `auto-status/-plan/-tick/-report` / `cs-auto status\|plan\|tick\|report` | `status-feature-autonoma`, `planejar-feature-autonoma`, `avancar-feature-autonoma`, `relatorio-feature-autonoma` / `cs-autonomo status\|planejar\|avancar\|relatorio` | skills.auto-*; binarios.cs-auto; subcomandos.cs-auto |
| 74-78 | `auto-approve/-amend/-resolve/-stop/-abort` | **saem** da tupla; o ato humano vira `HUMAN_ACTS_B100` (aprovar, emendar, resolver, parar, abortar) citado na `status-feature-autonoma` | skills_removidas (B-100); subcomandos.cs-auto (atos humanos) |
| 180-189 | laço sobre as skills humanas `cs-auto` | laço sobre `HUMAN_ACTS_B100` na `status-feature-autonoma`, `cs-autonomo <ato>` reconhecido como ato humano pelo guard | B-100 / CA-02 da iter31; binarios.cs-auto |
| 218 | `close-task` | `fechar-tarefa` | skills.close-task |
| 232 | `board` | `quadro-de-trabalho` | skills.board |
| 238 | `close-task` | `fechar-tarefa` | skills.close-task |
| 245 | `auto-approve` | `fechar-tarefa` (outra skill só-humana que fica) | B-100; skills.close-task |
| 258 | `board` | `quadro-de-trabalho` | skills.board |
| 498 | `.swarm/bin/cs-state` | `.swarm/bin/cs-estado` (pasta `bin/` fica) | binarios.cs-state |

Linhas trocadas: 37 removidas / 38 acrescentadas (23 delas são as linhas da tupla).

## Testes afetados (falhas na cópia: 11 FAIL + 3 ERROR = 14)

| Teste | Classe | Evidência |
|---|---|---|
| TestR3InitNasceEmArvore.test_arvore_utilizavel_e_validate_verde | NOME | ERROR FileNotFound `.swarm/bin/cs-state` (linha 498) — CONFIRMADO |
| TestR3InitNasceEmArvore.test_cs_state_tree_e_board_funcionam_sem_migrate | NOME | idem — CONFIRMADO |
| TestR3InitNasceEmArvore.test_reinstalar_mantem_arvore | NOME | idem — CONFIRMADO |
| TestR1CadaPlataformaSozinha.test_dry_run_lista_as_skills_no_bloco_outside | NOME | `.cursor/skills/close-task/SKILL.md` not found; o bloco lista skills pt — CONFIRMADO |
| TestR1ValidateCobre.test_validate_verde_logo_apos_emit | NOME | skill board não emitida — CONFIRMADO |
| TestR1ValidateCobre.test_validate_acusa_skill_ausente | NOME | skill close-task não emitida — CONFIRMADO |
| TestR1ValidateCobre.test_validate_acusa_orfao_gerado | NOME | skill board não emitida — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_cursor_23_skills_com_politica_e_comando_real | TRAVA (tupla SKILLS) | skill board não emitida — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_copilot_23_skills_com_politica_e_comando_real | TRAVA | idem — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_codex_23_skills_com_texto_so_humano_e_comando_real | TRAVA | idem — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_claude_code_continua_igual | TRAVA | idem — CONFIRMADO |
| TestR1CadaPlataformaSozinha.test_emit_so_da_plataforma_gera_as_23_sem_depender_do_claude | TRAVA | `.cursor/skills/board/SKILL.md` ausente — CONFIRMADO |
| TestR1EmitSkillsMultiplataforma.test_guard_continua_bloqueando_os_comandos_humanos_citados | REMOCAO-B100 (para o founder) | skill auto-approve não emitida — CONFIRMADO |
| TestR1ValidateCobre.test_validate_acusa_edicao_que_tira_a_politica | REMOCAO-B100 (para o founder) | skill auto-approve não emitida — CONFIRMADO |

### REMOCAO-B100 — para o founder decidir

- `test_guard_continua_bloqueando_os_comandos_humanos_citados` exigia que cada skill humana `auto-*` (cursor, copilot,
  codex) citasse `.swarm/bin/cs-auto <ato>` e que o guard reconhecesse o comando como ato HUMANO. Troca proposta
  (CA-02/B-100): a `status-feature-autonoma` de cada plataforma cita `.swarm/bin/cs-autonomo <ato>` para os 5 atos
  (aprovar, emendar, resolver, parar, abortar) e o guard (`auto.human_act_in_command`) reconhece cada um como humano.
  Mesma força: 5 atos × 3 plataformas, citação + reconhecimento. SUSPEITA de forma: o texto pode citar o comando sem o
  prefixo `.swarm/bin/` — se o tech-lead vir esta falha, é forma do texto, não regressão do guard.
- `test_validate_acusa_edicao_que_tira_a_politica` usava `auto-approve` como skill só-humana para tirar a política à
  mão. Troca proposta: `fechar-tarefa` (só-humana que fica, `disable-model-invocation: true` / "só o humano executa"
  no Codex). Mesma garantia: o `validate` acusa a política removida.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida: as asserções por skill (marcador, `name` = pasta, `description`, comando
  real citado, política de invocação) continuam para as 18 skills que existem; o corte das 5 é o B-100, e a garantia
  delas (ato humano reconhecido pelo guard) passa para os 5 atos citados na `status-feature-autonoma`.
- Nenhum `def test_*` removido ou renomeado (os nomes com `_23_` ficam); nenhum skip novo.
- R2 (`reroute`/`retry`) não muda: roda pelo `state.py` com subcomandos e flags em inglês (compatibilidade) e o time da
  fixture tem o agente `reviewer` dela mesma.
- `ESPEC.md` e `base.txt` não mudam. Subcomandos/flags executados em R3 (`new epico --title --objetivo`) ficam
  (compatibilidade da CLI).

## Conferência

- Patch: `campanhas/iter13/oraculo/mudanca-oficial/03-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 `test_menores.py`: 6fb29ea9f13b46a40cd83327955e790ee9a271afd4dfa0975719eb07f8fbb723 →
  de0506fef18ed984a1fb661e030298b0c5d830ff34b92efe97d03fb651907d22
- Conferido: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado + `python3 -m py_compile` OK.
  Ainda NÃO rodado contra a cópia do corretor (o tech-lead roda, D-76).
