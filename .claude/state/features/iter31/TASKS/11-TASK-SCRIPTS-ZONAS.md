# 11-TASK-SCRIPTS-ZONAS — Demais scripts nas zonas: resolvedores, fatos, memória, time, sondas, sanitize

id: 11-TASK-SCRIPTS-ZONAS
feature: iter31
tipo: CORRECAO
grupo: G2
agente: corretor (papel; executor real e model no Handoff)
CA: CA-09, CA-15
depends: 08-TASK-QA-FASE1 (a fase 2 só começa com a fase 1 verde no portão)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Os 3 resolvedores (`cslib/paths`, `facts/store.sp`, `team/_shared_tmp/common.sp_path`) passam a consumir o mapa de zonas; resolvedor camada→pasta dos fatos (inventário e grafo em `regeneracao/`); memória unificada em `trabalho/memoria/` com `INDEX_VERSION` novo; `.gitignore` interno coerente com a trava; mensagens com caminhos novos. NÃO mexer no upgrade (12).

## Contexto
CA-09, CA-15. Pontos: `.claude/state/frentes/frente-portugues/`/02 §C3 §C4 §C6 §D2; 03-INVENTARIO §4.

## Subtasks
1. Ver os D de CA-15 falharem (RED).
2. Resolvedores no mapa de zonas; fatos em duas zonas; memória.
3. Suítes dos pacotes nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.

## Scope IN / OUT
IN: pacotes listados (sem upgrade). OUT: harness, emit/docs, upgrade.

## Arquivos permitidos
- `scripts/memory/cli.py`
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter21_ciclo2.py`
- `scripts/memory/tests/test_iter21_memoria.py`
- `scripts/memory/tests/test_iter21_r1.py`
- `scripts/memory/tests/test_iter29_consolidate.py`
- `scripts/memory/tests/test_iter29_licoes.py`
- `scripts/memory/tests/test_iter3_gaps.py`
- `scripts/memory/tests/test_mem.py`
- `scripts/memory/tests/test_s5_layer.py`
- `scripts/stage/__init__.py`
- `scripts/stage/cli.py`
- `scripts/stage/engine.py`
- `scripts/stage/tests/__init__.py`
- `scripts/stage/tests/test_check_audit.py`
- `scripts/stage/tests/test_check_bins.py`
- `scripts/stage/tests/test_iter3_stage.py`
- `scripts/stage/tests/test_iter4_stages.py`
- `scripts/stage/tests/test_platforms_default.py`
- `scripts/stage/tests/test_skill_version.py`
- `scripts/stage/tests/test_stage.py`
- `scripts/team/__init__.py`
- `scripts/team/_shared_tmp/__init__.py`
- `scripts/team/_shared_tmp/cardtext.py`
- `scripts/team/_shared_tmp/common.py`
- `scripts/team/_shared_tmp/factsio.py`
- `scripts/team/_shared_tmp/json5mini.py`
- `scripts/team/cards.py`
- `scripts/team/cli.py`
- `scripts/team/derive.py`
- `scripts/team/maps.py`
- `scripts/team/roster.py`
- `scripts/team/tests/__init__.py`
- `scripts/team/tests/synth.py`
- `scripts/team/tests/test_cards.py`
- `scripts/team/tests/test_derive_iter1.py`
- `scripts/team/tests/test_iter3_core.py`
- `scripts/team/tests/test_iter3_team.py`
- `scripts/team/tests/test_iter4_team.py`
- `scripts/team/tests/test_iter5_existence_fix.py`
- `scripts/team/tests/test_maps_emit.py`
- `scripts/team/tests/test_roster_core.py`
- `scripts/team/tests/test_team.py`
- `scripts/team/validate.py`
- `scripts/panel/__init__.py`
- `scripts/panel/cli.py`
- `scripts/panel/core.py`
- `scripts/panel/tests/__init__.py`
- `scripts/panel/tests/helpers.py`
- `scripts/panel/tests/test_iter4_record.py`
- `scripts/panel/tests/test_panel.py`
- `scripts/panel/tests/test_panel_iter1.py`
- `scripts/probes/__init__.py`
- `scripts/probes/anticola.py`
- `scripts/probes/antitemplate.py`
- `scripts/probes/cli.py`
- `scripts/probes/exam.py`
- `scripts/probes/existence.py`
- `scripts/probes/final.py`
- `scripts/probes/generate.py`
- `scripts/probes/memory_recall.py`
- `scripts/probes/tests/__init__.py`
- `scripts/probes/tests/test_antitemplate_default.py`
- `scripts/probes/tests/test_exam_pack_card_hash.py`
- `scripts/probes/tests/test_existence_iter1.py`
- `scripts/probes/tests/test_final.py`
- `scripts/probes/tests/test_iter3_refine.py`
- `scripts/probes/tests/test_iter3_scoring.py`
- `scripts/probes/tests/test_iter4.py`
- `scripts/probes/tests/test_iter5_exam_card_hash.py`
- `scripts/probes/tests/test_iter5_existence_feedback.py`
- `scripts/probes/tests/test_iter6_cobaia_dotnet.py`
- `scripts/probes/tests/test_probes.py`
- `scripts/probes/tests/test_probes_iter1.py`
- `scripts/probes/tests/test_refs.py`
- `scripts/cslib/README.md`
- `scripts/cslib/__init__.py`
- `scripts/cslib/cochange.py`
- `scripts/cslib/errors.py`
- `scripts/cslib/evidence.py`
- `scripts/cslib/gitx.py`
- `scripts/cslib/json5io.py`
- `scripts/cslib/jsonio.py`
- `scripts/cslib/log.py`
- `scripts/cslib/paths.py`
- `scripts/cslib/refs.py`
- `scripts/cslib/tests/test_json5io.py`
- `scripts/cslib/tests/test_paths.py`
- `scripts/cslib/tests/test_workspaces.py`
- `scripts/cslib/tokenize.py`
- `scripts/cslib/workspaces.py`
- `scripts/verify/__init__.py`
- `scripts/verify/cli.py`
- `scripts/verify/gates.py`
- `scripts/verify/report.py`
- `scripts/verify/tests/__init__.py`
- `scripts/verify/tests/helpers.py`
- `scripts/verify/tests/test_g3_default.py`
- `scripts/verify/tests/test_g5_unavailable.py`
- `scripts/verify/tests/test_iter4_go.py`
- `scripts/verify/tests/test_iter5_exam_card.py`
- `scripts/verify/tests/test_verify.py`
- `scripts/sanitize/__init__.py`
- `scripts/sanitize/cli.py`
- `scripts/sanitize/core.py`
- `scripts/sanitize/tests/__init__.py`
- `scripts/sanitize/tests/test_sanitize.py`
- `scripts/scan/__init__.py`
- `scripts/scan/cli.py`
- `scripts/scan/commands.py`
- `scripts/scan/context.py`
- `scripts/scan/coverage.py`
- `scripts/scan/golangci.py`
- `scripts/scan/l0_inventory.py`
- `scripts/scan/l10_project_docs.py`
- `scripts/scan/l1_graph.py`
- `scripts/scan/l2_architecture.py`
- `scripts/scan/l3_conventions.py`
- `scripts/scan/l4_rules.py`
- `scripts/scan/l5_history.py`
- `scripts/scan/l6_rationale.py`
- `scripts/scan/l7_operations.py`
- `scripts/scan/l8_stack.py`
- `scripts/scan/l9_domain.py`
- `scripts/scan/represent.py`
- `scripts/scan/rules_extract.py`
- `scripts/scan/stack_graph.py`
- `scripts/scan/tests/__init__.py`
- `scripts/scan/tests/synth.py`
- `scripts/scan/tests/test_index_header.py`
- `scripts/scan/tests/test_l2_reserved_components.py`
- `scripts/scan/tests/test_precision.py`
- `scripts/scan/tests/test_precision_iter3.py`
- `scripts/scan/tests/test_precision_iter4.py`
- `scripts/scan/tests/test_scan.py`
- `scripts/scan/tomlmini.py`
- `scripts/scan/toolcheck.py`
- `scripts/scan/yamlmini.py`
- `scripts/facts/__init__.py`
- `scripts/facts/cli.py`
- `scripts/facts/freshness.py`
- `scripts/facts/spotcheck.py`
- `scripts/facts/store.py`
- `scripts/facts/tests/__init__.py`
- `scripts/facts/tests/helpers.py`
- `scripts/facts/tests/test_facts.py`
- `scripts/interview/__init__.py`
- `scripts/interview/cli.py`
- `scripts/interview/core.py`
- `scripts/interview/tests/__init__.py`
- `scripts/interview/tests/helpers.py`
- `scripts/interview/tests/test_interview.py`
- `scripts/interview/tests/test_iter4_scope.py`
- `scripts/cs.py`
- `scripts/memory/tests/test_iter31_memoria.py`
- `scripts/cslib/zonas.py`

## AC
- TestCA15 verde; suítes dos pacotes sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA15
```

## Handoff
