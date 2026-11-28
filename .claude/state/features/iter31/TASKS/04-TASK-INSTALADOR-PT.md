# 04-TASK-INSTALADOR-PT — Instalador em português: binários, hook, atalhos do make

id: 04-TASK-INSTALADOR-PT
feature: iter31
tipo: CORRECAO
grupo: G1
agente: corretor (papel; executor real e model no Handoff)
CA: CA-07
depends: 03-TASK-MOTOR-PT (o instalador grava os binários e hooks do motor em português da 03)
status: IN_PROGRESS
gate: FAIL
complexidade: normal

## Goal
Templates dos binários com os nomes novos (cs-estado…cs-pre-commit), hook `cs-guarda.sh`, `merge_settings` e `replace.py` reconhecendo `cs-guard.sh` e `cs-guarda.sh` (sem duplicar hooks), atalhos do make com os nomes do mapa, textos dos adaptadores e da CLI. NÃO mover pastas (fase 2: task 10).

## Contexto
CA-07. Pontos: `.claude/state/frentes/frente-portugues/`/02-PONTOS-CRITICOS.md §B (B2), 03-INVENTARIO §2; install.py:34-77,217-267,286-313; replace.py:114,144,480; hcore.py:490.

## Subtasks
1. Ver os D de CA-07 falharem (RED).
2. Binários e hook renomeados; reconhecimento dos dois nomes; atalhos pt.
3. Testes `test_iter31_instalador.py`; suíte do harness nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Reinstalar sobre um alvo antigo deixa um único conjunto de hooks.

## Scope IN / OUT
IN: scripts/harness fora de engine. OUT: caminhos (10).

## Arquivos permitidos
- `scripts/harness/cli.py`
- `scripts/harness/install.py`
- `scripts/harness/machines.json5`
- `scripts/harness/replace.py`
- `scripts/harness/routing.json5`
- `scripts/harness/templates/bin/cs-auto`
- `scripts/harness/templates/bin/cs-mem`
- `scripts/harness/templates/bin/cs-precommit`
- `scripts/harness/templates/bin/cs-route`
- `scripts/harness/templates/bin/cs-session`
- `scripts/harness/templates/bin/cs-state`
- `scripts/harness/templates/cs-guard.sh`
- `scripts/harness/templates/bin/cs-estado`
- `scripts/harness/templates/bin/cs-memoria`
- `scripts/harness/templates/bin/cs-sessao`
- `scripts/harness/templates/bin/cs-rota`
- `scripts/harness/templates/bin/cs-autonomo`
- `scripts/harness/templates/bin/cs-pre-commit`
- `scripts/harness/templates/cs-guarda.sh`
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
- `scripts/harness/tests/test_iter31_instalador.py`

## AC
- TestCA07 verde; testes de instalação existentes sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA07
```

## Handoff
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (61 turnos), ciclo 2 opus (20). Custo medido.
- Arquivos (snapshot do tech-lead; 23 + 2 no ciclo 2, todos na lista): `install.py` (6 binários pt; antigos e
  `cs-guard.sh` removidos ao reinstalar via `_remove`, no plano e no dry-run; ENGINE_FILES + `nomes.py`, DATA_FILES +
  `nomes.json5`; hook `cs-guarda.sh`, um conjunto no settings; 27 atalhos do make em pt, colisão → `cs-…`; elo
  `.git/hooks/pre-commit` → `cs-pre-commit`), `replace.py` (HOOK_NAMES), `cli.py`, comentários de machines/routing,
  templates/bin e `cs-guarda.sh`; testes (`test_iter31_instalador.py`, 22) e ajustes em test_swarm_dir/install_outside/
  autonomy_install. Nenhum `def` removido.
- Ciclo 1 → revisor opus CHANGES_REQUESTED: `make validar-estado` saía 2; `--no-settings` apagava `cs-guard.sh` que o
  settings ainda chamava (guards desligados, fail-open); repontava elo `pre-commit` do usuário. Ciclo 2: atalho chama
  `cs-estado validar --estrito --permitir-vazio`; com settings não migrado (inclusive `settings.local.json`) mantém o
  hook antigo e AVISA (fail-closed: o wrapper antigo chama o mesmo guard; nenhum segundo conjunto ativo; o selftest
  acusa o resíduo); só reponta elo que resolve para `<alvo>/.swarm/bin`. Todos os 27 atalhos rodados num alvo real.
- Régua: test_iter31_instalador + swarm_dir + install_outside + autonomy_install 66 OK nos 2 Pythons; oráculo
  TestCA03/07 OK nos 2 Pythons; régua completa em `local/tech-lead/iter31/regua-fase1-c.txt`. Privacidade 0.
- Revisão final: opus NOVA APPROVED (instalação real pelo HEAD + reinstalação pela cópia em $TMPDIR; guards recusam
  pelo wrapper mantido). Lacuna: `cli.py` não imprime `avisos` nativamente (sai pelo stderr do install).
