# 06-TASK-EMIT-PT — Emissor e templates em português + B-100 + links por plataforma

id: 06-TASK-EMIT-PT
feature: iter31
tipo: CORRECAO
grupo: G3
agente: corretor (papel; executor real e model no Handoff)
CA: CA-01, CA-02, CA-06, CA-07
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: IN_PROGRESS
gate: FAIL
complexidade: normal

## Goal
Renomear as skills (tupla em platforms.py + template + pasta, juntos), apagar as 5 humanas e seus templates (B-100), `allowed-tools` sem ato humano, status e `iniciar-feature-autonoma` mostrando o comando de terminal, `orquestrador.md`/`cs-orquestrador.mdc`, `revisor`, textos S0/S1/S2 e kernel em pt, links de skill adaptados a Cursor/Copilot/Codex, `team.json5` no template de roteiros. NÃO mudar caminhos (task 13).

## Contexto
CA-01, CA-02, CA-06, CA-07. Pontos: `.claude/state/frentes/frente-portugues/`/01-MAPA §1 §5, 02 §E, 03 §3 (platforms.py:108-286, render.py, validate.py:178,360, guide.py; templates).

## Subtasks
1. Ver os D de CA-01, CA-02, CA-06 falharem (RED).
2. Renomear tupla+template+pasta; apagar as 5 humanas; status com comando de terminal.
3. Textos e links por plataforma; regenerar o guia de skills (`cs.py skills-guide --write` fica para a 07).
4. Testes `test_iter31_emit.py`; suíte do emit nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- `name == dirname` em toda skill emitida.

## Scope IN / OUT
IN: scripts/emit e assets. OUT: docs (07), caminhos (13).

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

## AC
- TestCA01, TestCA02, TestCA06 verdes; suíte do emit sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA01 test_iter31.TestCA02 test_iter31.TestCA06
```

## Handoff
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (61 turnos), ciclo 2 opus (20). Custo medido.
- Arquivos (snapshot do tech-lead; 69 no ciclo 1 + 4 no ciclo 2, todos na lista; projeto vivo intocado): 5 templates
  humanos apagados (`state/auto-approve|amend|resolve|stop|abort.md`, B-100), 25 templates renomeados pelo mapa,
  `scripts/emit/platforms.py` (23 skills, 5 humanas fora, `allowed-tools` sem ato humano, orquestrador
  `.claude/orquestrador.md`/`cs-orquestrador.mdc`, `seguir-roteiros-do-<agente>`, links Codex `$nome`, demais `/nome`),
  `render.py`, `validate.py`, testes do emit (fixture com gate `revisor` e helper `para_en`; travas iter26/27 invertidas
  para "0 flag en"; `test_iter31_emit.py` novo, 18 testes).
- Ciclo 1 → revisor sonnet APPROVED com MENORes: textos com `find`/`close` antigos (mover-item-do-quadro,
  fechar-historia). Ciclo 2: trava nova lendo a tabela única (subcomando antigo depois do binário ou entre crases, 4
  plataformas, anti-vácuo > 50 regras, controle das exceções) — pegou e corrigiu 6 ocorrências (inclusive
  `accept`/`new`/`session execute` no orquestrador → `aceitar`/`criar`/`sessao executar`).
- Régua (tech-lead, cópia, `CS_DEV_SKILL_DIR=<cópia>`, 2 Pythons): emit 96 OK; oráculo TestCA01/02/06 14/15 (a falha
  `test_ca06_mensagens_de_recusa_e_proximo_so_nomes_novos` depende do motor instalado — tasks 03/04); régua completa
  `local/tech-lead/iter31/regua-fase1-a.txt`: 16 suítes OK, doctests 3 FAIL causadas pelo `cs-mem` da 05 + docs da 07
  (não por esta task). Privacidade 0.
- Débitos para outras tasks: `sessao executar` citado no orquestrador precisa existir no motor (03); travas iter26/27
  ignoram `.mk` e a varredura de flag en nas fontes ficou só em `assets/templates` — a 04 (atalhos .mk) e a 07 (docs)
  devem restaurar o escopo cheio; `skills-guide --check` diverge do MODO-DE-USO até a 07 regenerar.
