# 05-TASK-COMMIT-BOOTSTRAP — Primeiro commit pós-init por atestado; CS_GUARD_OFF registrado no check-diff

id: 05-TASK-COMMIT-BOOTSTRAP
feature: iter34
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-03
depends: 04-TASK-GUARD-VALIDATE-RESTORE (mesmo arquivo guard.py: serializa), 02-TASK-PACOTE-MEDE (mesmo arquivo gates.py: serializa; D-94)
status: PENDENTE
gate: PENDENTE

## Goal
`attest`/`check_diff` liberam no primeiro commit só o emitido + aprovações + docs semeados com sha atestado; `check-diff` honra
`CS_GUARD_OFF=1` com linha no ledger (ignorado no modo autônomo). NÃO liberar produto.

## Contexto
CA-03; F4 (`attest.py:30–45`, `guard.py:788–846`, `:890`).

## Subtasks
1. Rodar `TestCA03` e ver vermelho.
2. Atestado das aprovações/docs semeados no install (só os gerados), conferido por sha.
3. Kill-switch registrado no check-diff.

## Invariants
- Atestado forjado barra; commit misto barra.

## Scope IN / OUT
IN: attest.py, guard.py, teste.

## Arquivos permitidos
- `scripts/harness/engine/attest.py`
- `scripts/verify/gates.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter34_bootstrap.py`

## AC
- `TestCA03` verde; suíte `harness` verde.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34.TestCA03 && cd -
```

## Handoff
