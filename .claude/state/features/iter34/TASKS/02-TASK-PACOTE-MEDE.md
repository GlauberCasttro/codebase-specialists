# 02-TASK-PACOTE-MEDE — Pacote leva tests/ e evals/reference; verify mede no alvo

id: 02-TASK-PACOTE-MEDE
feature: iter34
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-01
depends: 01-TASK-ORACULO (o oráculo congelado vem antes da correção)
status: PENDENTE
gate: PENDENTE

## Goal
`package.sh` passa a levar `scripts/*/tests/` e `evals/reference/` (sem `__pycache__`); `gates.py` dá NOT_RUN (nunca PASS) quando a
suíte ou o controle não existem. NÃO levar `campanhas/`, `local/`, `.claude/` de dev nem `evals/tests` se não for necessário.

## Contexto
CA-01; F1, F2 (`scripts/verify/gates.py:60`, `.claude/tools/package.sh:50`, `scripts/probes/antitemplate.py:18`).

## Subtasks
1. Rodar `TestCA01` e ver vermelho.
2. Incluir tests/ e evals/reference no pacote; manter a checagem de vazamento.
3. NOT_RUN explícito em `suite()` sem diretório.

## Invariants
- O pacote continua sem vazamento (`package.sh` verifica). Nenhum `def` some.

## Scope IN / OUT
IN: package.sh, gates.py, teste. OUT: `scripts/probes/**`.

## Arquivos permitidos
- `.claude/tools/package.sh`
- `.claude/tools/package_validar.py`
- `scripts/verify/gates.py`
- `scripts/harness/tests/test_iter34_pacote.py`

## AC
- `TestCA01` verde; suítes `verify` e `harness` verdes.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34.TestCA01 && cd -
```

## Handoff
