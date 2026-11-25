# 13-TASK-EMIT-ZONAS — Emissor nas zonas: fonte única, só plataformas em uso, contexto fora do produto

id: 13-TASK-EMIT-ZONAS
feature: iter31
tipo: CORRECAO
grupo: G3
agente: corretor (papel; executor real e model no Handoff)
CA: CA-09, CA-10
depends: 08-TASK-QA-FASE1 (a fase 2 só começa com a fase 1 verde no portão)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Fonte única em `.swarm/fonte/` (agentes, skills, regras) com as pastas de plataforma como saída; default das plataformas = as em uso (registradas em `projeto/execucao.json5`); poda de plataforma removida; contexto aninhado em `projeto/contexto/<pasta>.md` com o AGENTS.md da raiz listando; manifesto em `regeneracao/manifesto-emit.json5`; roteiros e territórios nas zonas.

## Contexto
CA-09, CA-10. Pontos: `.claude/state/frentes/frente-portugues/`/02 §C5 §E; emit/platforms.py:53-58,238-256,391-505; apply.py:19-20,92,154-185,258; cli.py:49-72; validate.py:40-43,410.

## Subtasks
1. Ver os D de CA-10 e a parte de emissão de CA-09 falharem (RED).
2. Fonte única e plataformas em uso com poda.
3. Contexto fora do produto; manifesto e roteiros nas zonas.
4. Testes `test_iter31_emit_zonas.py`; suíte do emit (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Atestado aceita o commit do que o emit grava e apaga no mesmo passo.

## Scope IN / OUT
IN: scripts/emit e assets. OUT: docs (14).

## Arquivos permitidos
- `scripts/emit/__init__.py`
- `scripts/emit/apply.py`
- `scripts/emit/budget.py`
- `scripts/emit/cli.py`
- `scripts/emit/common.py`
- `scripts/emit/guide.py`
- `scripts/emit/j5.py`
- `scripts/emit/knowledge.py`
- `scripts/emit/maps.py`
- `scripts/emit/platforms.py`
- `scripts/emit/render.py`
- `scripts/emit/team.py`
- `scripts/emit/tests/__init__.py`
- `scripts/emit/tests/fixture.py`
- `scripts/emit/tests/test_budget.py`
- `scripts/emit/tests/test_emit.py`
- `scripts/emit/tests/test_emit_iter1.py`
- `scripts/emit/tests/test_gate_invariants_budget.py`
- `scripts/emit/tests/test_iter21_emit.py`
- `scripts/emit/tests/test_iter23_emit.py`
- `scripts/emit/tests/test_iter26_textos.py`
- `scripts/emit/tests/test_iter27_textos.py`
- `scripts/emit/tests/test_iter3_emit.py`
- `scripts/emit/tests/test_shipped_dirs.py`
- `scripts/emit/validate.py`
- `assets/templates/card.md`
- `assets/templates/core-block.md`
- `assets/templates/correct.md`
- `assets/templates/feature-autonoma.md`
- `assets/templates/memory.md`
- `assets/templates/nested-agents-md-block.md`
- `assets/templates/orchestrator.md`
- `assets/templates/plan-sprint.md`
- `assets/templates/playbooks-skill.md`
- `assets/templates/product-process.md`
- `assets/templates/session-load.md`
- `assets/templates/session-save.md`
- `assets/templates/state/auto-abort.md`
- `assets/templates/state/auto-amend.md`
- `assets/templates/state/auto-approve.md`
- `assets/templates/state/auto-plan.md`
- `assets/templates/state/auto-report.md`
- `assets/templates/state/auto-resolve.md`
- `assets/templates/state/auto-status.md`
- `assets/templates/state/auto-stop.md`
- `assets/templates/state/auto-tick.md`
- `assets/templates/state/board.md`
- `assets/templates/state/close-epic.md`
- `assets/templates/state/close-feature.md`
- `assets/templates/state/close-sprint.md`
- `assets/templates/state/close-story.md`
- `assets/templates/state/close-task.md`
- `assets/templates/state/move.md`
- `assets/templates/state/new-epic.md`
- `assets/templates/state/new-feature.md`
- `assets/templates/state/new-sprint.md`
- `assets/templates/state/new-story.md`
- `assets/templates/state/new-task.md`
- `assets/templates/state/park.md`
- `assets/templates/state/reopen.md`
- `assets/templates/territory-rule.md`
- `assets/templates/salvar-sessao.md`
- `assets/templates/carregar-sessao.md`
- `assets/templates/registrar-licao.md`
- `assets/templates/planejar-sprint.md`
- `assets/templates/iniciar-feature-autonoma.md`
- `assets/templates/orquestrador.md`
- `assets/templates/seguir-roteiros.md`
- `assets/templates/state/quadro-de-trabalho.md`
- `assets/templates/state/criar-epico.md`
- `assets/templates/state/criar-sprint.md`
- `assets/templates/state/criar-feature.md`
- `assets/templates/state/criar-historia.md`
- `assets/templates/state/criar-tarefa.md`
- `assets/templates/state/fechar-epico.md`
- `assets/templates/state/fechar-feature.md`
- `assets/templates/state/fechar-sprint.md`
- `assets/templates/state/fechar-historia.md`
- `assets/templates/state/fechar-tarefa.md`
- `assets/templates/state/mover-item-do-quadro.md`
- `assets/templates/state/reabrir-item.md`
- `assets/templates/state/pausar-feature.md`
- `assets/templates/state/status-feature-autonoma.md`
- `assets/templates/state/planejar-feature-autonoma.md`
- `assets/templates/state/avancar-feature-autonoma.md`
- `assets/templates/state/relatorio-feature-autonoma.md`
- `scripts/emit/tests/test_iter31_emit.py`
- `scripts/emit/tests/test_iter31_emit_zonas.py`

## AC
- TestCA10 e a parte de emissão de TestCA09 verdes.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA10
```

## Handoff
