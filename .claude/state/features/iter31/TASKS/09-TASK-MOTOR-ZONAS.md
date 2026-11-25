# 09-TASK-MOTOR-ZONAS — Motor nas zonas: mapa de zonas, proteções e detecção de estado

id: 09-TASK-MOTOR-ZONAS
feature: iter31
tipo: CORRECAO
grupo: G1
agente: corretor (papel; executor real e model no Handoff)
CA: CA-09, CA-12, CA-13
depends: 08-TASK-QA-FASE1 (a fase 2 só começa com a fase 1 verde no portão)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Mapa de zonas num ponto só do motor (consumindo `nomes.json5`), `tree_mode`/`state_paths`/`tree_paths`, `TREE_PROTECTED`, `HUMAN_RECORDS`, `DEFAULT_CONFIG` + mescla com o `config.json5` antigo, `attest`, `check_diff`, `_harness_script`, sessão e mandato nas zonas; zona lógica `state/backlog/archive` no dado fica (D-67 item 3); selftest com sondas nos caminhos novos e reprovando hook do git pendurado.

## Contexto
CA-09, CA-12, CA-13. Pontos: `.claude/state/frentes/frente-portugues/`/02 §A2 §A3 §A4 §C1 §C2; hcore.py:125-190,908,944-973; attest.py:31-43; guard.py:792-800; bashscan.py:187-199; tree.py:33,66; selftest.py:137-245.

## Subtasks
1. Ver os D de CA-09, CA-12, CA-13 (parte do motor) falharem (RED).
2. Mapa de zonas e consumidores; proteções e atestado nas zonas.
3. Selftest nos caminhos novos; testes `test_iter31_zonas_motor.py`; suíte do harness (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Escrita no motor, no estado, nos registros humanos e no eventos.jsonl continua recusada.

## Scope IN / OUT
IN: scripts/harness/engine e testes. OUT: instalador (10), demais scripts (11), upgrade (12).

## Arquivos permitidos
- `scripts/harness/engine/attest.py`
- `scripts/harness/engine/auto.py`
- `scripts/harness/engine/autonomy.py`
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/brief.py`
- `scripts/harness/engine/cmds.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/envfail.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/j5.py`
- `scripts/harness/engine/router.py`
- `scripts/harness/engine/selftest.py`
- `scripts/harness/engine/senha.py`
- `scripts/harness/engine/session.py`
- `scripts/harness/engine/state.py`
- `scripts/harness/engine/tree.py`
- `scripts/harness/engine/validate.py`
- `scripts/harness/engine/views.py`
- `scripts/harness/tests/fixture.py`
- `scripts/harness/tests/m5_cenarios.py`
- `scripts/harness/tests/test_atalho_guarda.py`
- `scripts/harness/tests/test_autonomy_install.py`
- `scripts/harness/tests/test_cobertura_maquinas.py`
- `scripts/harness/tests/test_d013_reroute.py`
- `scripts/harness/tests/test_d102_d103_extra.py`
- `scripts/harness/tests/test_d104_extra.py`
- `scripts/harness/tests/test_despacho_e_verify_isolado.py`
- `scripts/harness/tests/test_escalada_saidas.py`
- `scripts/harness/tests/test_faixas_aceite.py`
- `scripts/harness/tests/test_gate_precedence.py`
- `scripts/harness/tests/test_guards.py`
- `scripts/harness/tests/test_install_outside.py`
- `scripts/harness/tests/test_iter18_a_escopo.py`
- `scripts/harness/tests/test_iter18_b_bashscan.py`
- `scripts/harness/tests/test_iter18_b_precommit.py`
- `scripts/harness/tests/test_iter19_estado.py`
- `scripts/harness/tests/test_iter20_atestado.py`
- `scripts/harness/tests/test_iter21_motor.py`
- `scripts/harness/tests/test_iter22_guard.py`
- `scripts/harness/tests/test_iter23_arvore.py`
- `scripts/harness/tests/test_iter24_guard.py`
- `scripts/harness/tests/test_iter25_status.py`
- `scripts/harness/tests/test_iter26_custo.py`
- `scripts/harness/tests/test_iter26_modelo.py`
- `scripts/harness/tests/test_iter26_verify_harness.py`
- `scripts/harness/tests/test_iter27_flags.py`
- `scripts/harness/tests/test_iter27_memoria.py`
- `scripts/harness/tests/test_iter28_dor_story.py`
- `scripts/harness/tests/test_iter28_nivel_legado.py`
- `scripts/harness/tests/test_iter28_plan.py`
- `scripts/harness/tests/test_iter28_rollup.py`
- `scripts/harness/tests/test_iter28_transicoes.py`
- `scripts/harness/tests/test_iter29_sessao.py`
- `scripts/harness/tests/test_iter29_teste_dor.py`
- `scripts/harness/tests/test_ledger_separado.py`
- `scripts/harness/tests/test_legacy_hierarquia.py`
- `scripts/harness/tests/test_machines.py`
- `scripts/harness/tests/test_maquinas_vivacidade.py`
- `scripts/harness/tests/test_router_session.py`
- `scripts/harness/tests/test_swarm_dir.py`
- `scripts/harness/tests/test_trabalho_na_arvore.py`
- `scripts/harness/tests/test_workflow_e2e.py`
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/engine/nomes.py`
- `scripts/harness/tests/test_iter31_zonas_motor.py`

## AC
- TestCA12 e a parte do motor de TestCA09/TestCA13 verdes; sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA12
```

## Handoff
