# 05-TASK-SCRIPTS-PT — Demais scripts em português: memória, etapas, time, painel, sondas

id: 05-TASK-SCRIPTS-PT
feature: iter31
tipo: CORRECAO
grupo: G2
agente: corretor (papel; executor real e model no Handoff)
CA: CA-03, CA-07
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: IN_PROGRESS
gate: PENDENTE
complexidade: normal

## Goal
`cs-memoria` (prog, subcomandos e mensagens pt com en aceito; marcador do caderno aceitando o antigo), `HARNESS_BINS` das etapas com os dois nomes, agente `reviewer`→`revisor` no derive (com migração dos dados por agente pela task 12), flag `--revisor` com alias, comandos aceitos na checagem de existência dos cartões, textos do verify. NÃO mover pastas (task 11).

## Contexto
CA-03, CA-07. Pontos: `.claude/state/frentes/frente-portugues/`/03-INVENTARIO §4; mem.py:1598-2097, stage/engine.py:25, team/derive.py:385,452, panel/cli.py:151,191, cslib/refs.py:35, probes/exam.py:18, verify/report.py:17-22,99.

## Subtasks
1. Ver os D correspondentes falharem (RED).
2. Nomes pt com en aceito em memória, etapas, time, painel, sondas, verify.
3. Testes por suíte; suítes tocadas nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.

## Scope IN / OUT
IN: os pacotes listados. OUT: harness (G1), emit/docs (G3), caminhos (11).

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
- `scripts/cs.py`
- `scripts/memory/tests/test_iter31_memoria.py`

## AC
- Suítes de memory, stage, team, panel, probes, cslib, verify verdes nos 2 Pythons.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd scripts/memory && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
```

## Handoff
