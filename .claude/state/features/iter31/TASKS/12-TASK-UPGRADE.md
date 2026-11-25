# 12-TASK-UPGRADE — Upgrade dos alvos existentes: kind mover-para-zonas

id: 12-TASK-UPGRADE
feature: iter31
tipo: CORRECAO
grupo: G2
agente: corretor (papel; executor real e model no Handoff)
CA: CA-11, CA-14
depends: 11-TASK-SCRIPTS-ZONAS (o upgrade move para as zonas que os resolvedores da 11 leem)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Kind novo `mover-para-zonas` nos 7 pontos do upgrade (version.py KINDS e validação; core.py ORDER, EXPLICIT_KINDS, consolidate, describe, _run_action), idempotente; reescrita de referências por mapa de prefixos (mais longo primeiro); preservados e `eventos.jsonl` por nome lógico; `config.json5` migrado; hook do git e `include` do Makefile reescritos; skills antigas apagadas pelo manifesto antigo; migração dos dados por agente `reviewer`→`revisor`; `git check-ignore` também no upgrade; `--dry-run` com simulação.

## Contexto
CA-11, CA-14. Pontos: `.claude/state/frentes/frente-portugues/`/03-INVENTARIO §5; upgrade/core.py:49-117,194-347,439-528,925-970,1094-1215; version.py:27,99-131.

## Subtasks
1. Ver os D de CA-14 falharem (RED).
2. Kind novo e reescrita por mapa; preservados por nome lógico.
3. Migração de config, hook, Makefile, skills antigas e agente revisor.
4. Testes `test_iter31_upgrade.py`; suíte de upgrade nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- `eventos.jsonl` e registros humanos byte a byte; segunda execução não muda nada.

## Scope IN / OUT
IN: scripts/upgrade. OUT: catálogo e VERSION (14).

## Arquivos permitidos
- `scripts/upgrade/__init__.py`
- `scripts/upgrade/cli.py`
- `scripts/upgrade/core.py`
- `scripts/upgrade/tests/__init__.py`
- `scripts/upgrade/tests/test_iter19_upgrade.py`
- `scripts/upgrade/tests/test_iter23_upgrade.py`
- `scripts/upgrade/tests/test_iter25_upgrade.py`
- `scripts/upgrade/tests/test_iter26_upgrade.py`
- `scripts/upgrade/tests/test_iter27_include_emitted.py`
- `scripts/upgrade/tests/test_iter27_stuck_en.py`
- `scripts/upgrade/tests/test_iter27_upgrade.py`
- `scripts/upgrade/tests/test_iter28_upgrade.py`
- `scripts/upgrade/tests/test_iter29_upgrade.py`
- `scripts/upgrade/tests/test_upgrade.py`
- `scripts/upgrade/version.py`
- `scripts/upgrade/tests/test_iter31_upgrade.py`

## AC
- TestCA14 verde; suíte de upgrade sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA14
```

## Handoff
