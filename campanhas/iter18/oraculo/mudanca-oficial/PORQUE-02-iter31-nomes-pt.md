# PORQUÊ — mudança oficial 02 do oráculo iter18: nomes em português (iter31, fase 1)

Decisões: **D-65** (nomes do produto em português; inglês aceito por baixo pela CLI), **D-67** (sugestões e recusas
do motor em pt; item 6: agente `reviewer`→`revisor`, `verified_by: reviewer` fica), **D-73/D-74** (flags: palavra
comum vai a pt), **D-76** (uma mudança oficial por oráculo, só troca de nome pela tabela única; o que seguir falhando
depois da troca sai do patch e vira possível regressão).

Fonte única: `nomes.json5` (chaves `agentes`, `arquivos`, `templates`, `binarios`, `subcomandos`, `flags`) e mapa
§2/§3/§5.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 299 | `assertIn("reverify", msg, …cs-state reverify --task…)` | `assertIn("reverificar", msg, …cs-estado reverificar --tarefa…)` | `subcomandos.cs-state.reverify`; `binarios`; `flags.--task` |
| 349-350 | `GATE_CARDS` `…/agents/reviewer.md`, `reviewer.agent.md`, `reviewer.toml` | `…/agents/revisor.md`, `revisor.agent.md`, `revisor.toml` | `agentes.reviewer` / mapa §5 |
| 353 | `.claude/orchestrator.md`, `.cursor/rules/cs-orchestrator.mdc` | `.claude/orquestrador.md`, `.cursor/rules/cs-orquestrador.mdc` | `arquivos` / mapa §5 |
| 355 | template `orchestrator.md` | `orquestrador.md` | `templates.orchestrator.md` |
| 382 | `"cs-state review --task"` | `"cs-estado revisar --tarefa"` | `binarios`; `subcomandos.cs-state.review`; `flags.--task` |
| 383 | `"cs-state review --task"` e `"--verdict"` | `"cs-estado revisar --tarefa"` e `"--veredito"` | idem; `flags.--verdict` |
| 384 | mensagem `` `cs-state review --task … --verdict` `` | `` `cs-estado revisar --tarefa … --veredito` `` | idem |
| 390 | regex `cs-state\|review\|veredito` | `cs-estado\|revisar\|veredito` | `binarios`; `subcomandos.cs-state.review` |
| 393 | `"abstain"` | `"abster"` | `subcomandos.cs-state.abstain` |
| 401 | `assertNotIn("cs-state review --task", …)` (cartão de dev) | `assertNotIn("cs-estado revisar --tarefa", …)` | idem 382 — mantém a força da regressão (o texto antigo nunca mais aparece, a asserção ficaria vazia) |
| 518 | `assertIn("amend", msg, …cs-state amend --field…)` | `assertIn("emendar", msg, …cs-estado emendar --campo…)` | `subcomandos.cs-state.amend`; `flags.--field` |

Linhas trocadas: 12.

## Testes afetados (falhas na cópia: 4 FAIL + 6 ERROR = 10)

| Teste | Classe | Evidência |
|---|---|---|
| TestR3CartaoDoGateRegistraVeredito.test_r3_gate_manda_registrar_com_cs_state_review | NOME | ERROR FileNotFound `.claude/agents/reviewer.md` — CONFIRMADO (arquivo); texto `cs-estado revisar --tarefa … --veredito` no cartão: SUSPEITA (a recusa do motor da cópia já cita `cs-estado revisar --tarefa … --por <gate> --veredito`, saída da iter25) |
| TestR3CartaoDoGateRegistraVeredito.test_r3_regressao_enum_de_veredito_continua | NOME | idem — CONFIRMADO |
| TestR3CartaoDoGateRegistraVeredito.test_r3_so_leitura_e_nao_editar_e_comandos_de_estado_sao_do_gate | NOME | idem — CONFIRMADO (arquivo); `abster` no cartão: SUSPEITA |
| TestR4OrquestradorNaoDitaVeredito.test_r4_nao_pede_ao_usuario_para_carimbar | NOME | ERROR FileNotFound `assets/templates/orchestrator.md` — CONFIRMADO |
| TestR4OrquestradorNaoDitaVeredito.test_r4_nunca_dita_o_veredito_ao_gate | NOME | idem — CONFIRMADO |
| TestR4OrquestradorNaoDitaVeredito.test_r4_redespacha_revisao_independente_com_mesmo_id | NOME | idem — CONFIRMADO |
| TestR2ReverifySemImpasse.test_r2_accept_recusado_aponta_reverify | NOME | `'reverify' not found in 'RECUSADO: … cs-estado reverificar --tarefa …'` — CONFIRMADO |
| TestR7AllowedPathsNaoETerritorioInteiro.test_r7_despacho_legado_recusa_territorio_inteiro | NOME | `'amend' not found in '… cs-estado emendar T-1 --campo allowed_paths …'` — CONFIRMADO |
| TestR7AllowedPathsNaoETerritorioInteiro.test_r7_glob_que_contem_o_territorio_recusado | NOME | `'amend' not found` na recusa com `allowed_paths` — CONFIRMADO |
| TestR7AllowedPathsNaoETerritorioInteiro.test_r7_territorio_inteiro_recusado_no_start_e_no_check | NOME | idem — CONFIRMADO |

Não falhava, mas muda para não ficar vazio: `test_r3_regressao_dev_nao_recebe_comando_de_gate` (linha 401).

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- `test_r2_why_aponta_reverify` (linha 305) passa na cópia e não foi tocado.
- Os testes que rodam o `state.py` com subcomandos/flags em inglês (`reverify`, `review --by reviewer`, `amend
  --field`) seguem em inglês: é a compatibilidade da CLI, e o time da fixture tem o próprio agente `reviewer`.
- O enum de veredito (`PASS` | `FAIL` | `NEEDS_SPECIALIST`), `allowed_paths` e as chaves de dado ficam.
- `ESPEC.md`, `base.txt` e `medir.py` não mudam.

## Conferência

- Patch: `campanhas/iter18/oraculo/mudanca-oficial/02-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 `test_iter18.py`: 268ddbb3745779233699bcec15f5b3134e1557adb9046933ab8cd64d3e9405e7 →
  50c45caa186aca2da3872d4623ff0c8707aeef55000b1f814e0e6d06e8985fca
- Conferido: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado + `python3 -m py_compile` OK.
  Ainda NÃO rodado contra a cópia do corretor (o tech-lead roda, D-76).
