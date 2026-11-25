# 10-TASK-INSTALADOR-ZONAS — Instalador nas zonas: motor/comandos, raiz dos binários, git check-ignore, Makefile opt-in, hook do git

id: 10-TASK-INSTALADOR-ZONAS
feature: iter31
tipo: CORRECAO
grupo: G1
agente: corretor (papel; executor real e model no Handoff)
CA: CA-09, CA-11, CA-13
depends: 09-TASK-MOTOR-ZONAS (o instalador copia o motor para as zonas que a 09 define)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Instalar em `motor/harness`, `motor/comandos`, `motor/atalhos.mk`; `ROOT` dos binários em `../../..`; `cs-pre-commit` sem caminho fixo de `bin`; hook do git recriado quando pendurado; `--makefile` opt-in; `git check-ignore` antes do plano (exit 3, isentando o `.gitignore` interno da `.swarm/`, alvo sem git pula); `replace.py` reconhecendo o layout novo; `brief-schema.json5` em `.swarm/docs/`; `LEIA-ME.md`.

## Contexto
CA-09, CA-11, CA-13. Pontos: `.claude/state/frentes/frente-portugues/`/02 §A5 §B1 §B3 §B4; install.py:144-159,191-213,217-220,286-313,350-389,421-427; templates/bin/*; replace.py:36,61,91.

## Subtasks
1. Ver os D de CA-11, CA-13 e a parte de instalação de CA-09 falharem (RED).
2. Caminhos novos, raiz dos binários, hook do git, Makefile opt-in.
3. Trava `git check-ignore`; testes `test_iter31_zonas_instalador.py`; suíte do harness (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Hook do git do usuário (não symlink do harness) nunca é sobrescrito.

## Scope IN / OUT
IN: scripts/harness fora de engine. OUT: upgrade (12).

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
- `scripts/harness/tests/test_iter31_zonas_instalador.py`

## AC
- TestCA11 e TestCA13 verdes; parte de instalação de TestCA09 verde.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA11 test_iter31.TestCA13
```

## Handoff
