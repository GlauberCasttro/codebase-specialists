# 06-TASK-INVENTARIO-MEMORIA — Inventário e grafo em projeto/conhecimento sem perda na busca

id: 06-TASK-INVENTARIO-MEMORIA
feature: iter35
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-03
depends: 02-TASK-PASTA-FABRICA (o mapa novo leva inventário e grafo para projeto/conhecimento)
status: PENDENTE
gate: PENDENTE

## Goal
O `mem.py` lê inventário e grafo em `projeto/conhecimento/` (e ainda acha no lugar antigo durante a migração), com os mesmos resultados de busca. NÃO mudar ranking, tokenização nem o índice além da versão.

## Contexto
CA-03. Âncora: `scripts/memory/mem.py:64-75` (`fact_files`).

## Subtasks
1. RED: TestCA03.
2. `fact_files` pelo lugar novo; índice refeito se o caminho mudou.
3. Ajustar testes da memória.
4. GREEN nos 2 Pythons.

## Invariants
- Mesmas consultas → mesmos resultados, mesma ordem; nenhum `def` removido.

## Scope IN / OUT
IN: memory. OUT: emit, install, upgrade.

## Arquivos permitidos
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter21_ciclo2.py`
- `scripts/memory/tests/test_iter21_memoria.py`
- `scripts/memory/tests/test_iter31_memoria.py`
- `scripts/memory/tests/test_mem.py`
- `scripts/memory/tests/test_iter35_conhecimento.py`

## AC
- TestCA03 verde; suíte memory verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA03
```

## Handoff
