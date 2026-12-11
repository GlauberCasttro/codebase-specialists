# 07-TASK-EMIT-SEM-FONTE — Emit sem fonte/ e com o manifesto na fábrica

id: 07-TASK-EMIT-SEM-FONTE
feature: iter35
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-06
depends: 06-TASK-INVENTARIO-MEMORIA (mesmo grupo, em série), 02-TASK-PASTA-FABRICA (resolvedor)
status: PENDENTE
gate: PENDENTE

## Goal
O emit deixa de escrever `fonte/` (D-91 item 3), grava o manifesto na pasta da fábrica, mantém as pastas nativas de cada plataforma e `projeto/contexto/` só para o Codex; `emit validate` sem a camada fonte. `TestFonteUnica` muda junto (D-66 emendada). NÃO mudar o conteúdo dos artefatos das plataformas.

## Contexto
CA-06. Âncoras: `scripts/emit/platforms.py:20-22,125-157`, `scripts/emit/validate.py:433`; `TestFonteUnica` em `scripts/emit/tests/test_iter31_emit_zonas.py`.

## Subtasks
1. RED: TestCA06.
2. Tirar a camada fonte; manifesto pelo resolvedor.
3. Ajustar testes do emit.
4. GREEN nos 2 Pythons (G7 verde nas 4 plataformas).

## Invariants
- Artefatos das plataformas byte a byte iguais (fora os ponteiros para fonte/); nenhum `def` removido.

## Scope IN / OUT
IN: emit. OUT: install, upgrade.

## Arquivos permitidos
- `scripts/emit/apply.py`
- `scripts/emit/cli.py`
- `scripts/emit/knowledge.py`
- `scripts/emit/platforms.py`
- `scripts/emit/render.py`
- `scripts/emit/team.py`
- `scripts/emit/validate.py`
- `scripts/emit/tests/fixture.py`
- `scripts/emit/tests/test_emit.py`
- `scripts/emit/tests/test_emit_iter1.py`
- `scripts/emit/tests/test_iter31_emit_zonas.py`
- `scripts/emit/tests/test_iter3_emit.py`
- `scripts/emit/tests/test_iter35_emit.py`

## AC
- TestCA06 verde; suíte emit verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd scripts/emit && python3 -m unittest discover -s tests
```

## Handoff
