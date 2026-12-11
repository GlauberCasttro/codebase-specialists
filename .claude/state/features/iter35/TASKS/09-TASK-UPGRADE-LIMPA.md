# 09-TASK-UPGRADE-LIMPA — Upgrade move o rastro, preserva o resto e não recria

id: 09-TASK-UPGRADE-LIMPA
feature: iter35
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-04
depends: 08-TASK-INSTALL-ARVORE (o upgrade reinstala o harness), 05-TASK-VEREDITO-APROVACOES (o rastro já mora na fábrica)
status: PENDENTE
gate: PENDENTE

## Goal
O upgrade de um alvo 0.19.x move o rastro para a pasta da fábrica (com backup), leva inventário e grafo a `projeto/conhecimento/`, deixa memória/arquivo/sessão/fatos/aprovações idênticos byte a byte, é idempotente e não recria nada num alvo podado. NÃO mover o que não é desta skill.

## Contexto
CA-04. Âncora: `scripts/upgrade/core.py` (24 citações, 51 chamadas ao resolvedor).

## Subtasks
1. RED: TestCA04.
2. Migração 0.19.x → árvore canônica (com backup antes de remover).
3. Ajustar testes do upgrade.
4. GREEN nos 2 Pythons.

## Invariants
- Nada removido sem backup; nenhum `def` removido.

## Scope IN / OUT
IN: upgrade. OUT: docs (10).

## Arquivos permitidos
- `scripts/upgrade/cli.py`
- `scripts/upgrade/core.py`
- `scripts/upgrade/version.py`
- `scripts/upgrade/tests/test_iter19_upgrade.py`
- `scripts/upgrade/tests/test_iter31_upgrade.py`
- `scripts/upgrade/tests/test_upgrade.py`
- `scripts/upgrade/tests/test_iter35_upgrade.py`

## AC
- TestCA04 verde; suíte upgrade verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA04
```

## Handoff
