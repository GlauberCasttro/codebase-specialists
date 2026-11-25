# 03-TASK-MOTOR-PT — Motor em português: parser, 5 pontes do guard, B-97 e mensagens

id: 03-TASK-MOTOR-PT
feature: iter31
tipo: CORRECAO
grupo: G1
agente: corretor (papel; executor real e model no Handoff)
CA: CA-03, CA-04, CA-05, CA-06, CA-17
depends: 02-TASK-TABELA-NOMES (as 5 pontes e o parser consultam a tabela que a 02 cria)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Parser dos 6 comandos aceitando pt (oficial, na ajuda) e en (escondido); as 5 pontes do guard (bashscan:317, guard:63-73 e 280-380, auto:3045-3069 e HUMAN_CMDS, session:293) consultando a tabela da 02 com o mesmo veredito para pt e en; B-97 (chaves que executam comando recusadas por todas as portas, a partir da lista única da iter30); hardlink (nlink > 1) de produto ou área protegida recusado para qualquer ator fora da auto-memória também (B-103, CA-17); mensagens, sugestões do `proximo`, views, brief e recusas em pt. NÃO mudar caminhos de pasta (fase 2), NÃO mudar dados gravados, NÃO renomear módulos `.py`.

## Contexto
CA-03..CA-06. Pontos: `.claude/state/frentes/frente-portugues/`/02-PONTOS-CRITICOS.md §A, 03-INVENTARIO §1. Marcador `cs-mem` do caderno (guard.py:121,174) só muda junto com mem.py (task 05) e aceitando o antigo.

## Subtasks
1. Ver os D de CA-03..CA-06 falharem no oráculo (RED).
2. Parser pt+en nos 6 comandos; normalização na entrada antes das 5 pontes.
3. B-97 na lista única de chaves do bashscan (todas as portas, qualquer ator).
4. Textos do motor em pt; testes `test_iter31_guard_nomes.py`; suíte do harness nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Ato humano bloqueado pelo nome novo E pelo antigo, para principal e subagente.

## Scope IN / OUT
IN: scripts/harness/engine e testes do harness. OUT: instalador (04), caminhos (09).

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
- `scripts/harness/tests/test_iter31_nomes.py`
- `scripts/harness/tests/test_iter31_guard_nomes.py`

## AC
- TestCA03..TestCA06 (parte do motor) verdes; test_iter24_guard e test_iter30_git sem regressão.

## DoD
- Régua da task verde (e2e-loop seletivo); diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA03 test_iter31.TestCA04 test_iter31.TestCA05 test_iter31.TestCA17
```

## Handoff
