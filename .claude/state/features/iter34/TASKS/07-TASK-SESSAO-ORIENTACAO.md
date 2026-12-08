# 07-TASK-SESSAO-ORIENTACAO — Revisão recusada com rastro; orientação aceitar → commit → fechar

id: 07-TASK-SESSAO-ORIENTACAO
feature: iter34
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-05, CA-07
depends: 06-TASK-RAPIDA-ARVORE (mesmo grupo; o teste do fechar usa a faixa rápida)
status: DONE
gate: PASS

## Goal
Recusa de `sessao revisar` vai para o ledger e o relatório alerta; aceitar/fechar imprimem a ordem certa e o `--resumo`
obrigatório. NÃO tornar review obrigatória em classe trivial/pequena.

## Contexto
CA-05, CA-07; F6, F8 (`engine.py:740–750`, `state.py:474`, `state.py:512`, `session.py`).

## Subtasks
1. Rodar `TestCA05` `TestCA07` e ver vermelho.
2. Rastro da recusa + alerta no relatório.
3. Textos do aceitar/fechar.

## Invariants
- Classe com `final_review` segue exigindo PASS.

## Scope IN / OUT
IN: engine.py, state.py, session.py, teste.

## Arquivos permitidos
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/state.py`
- `scripts/harness/engine/session.py`
- `scripts/harness/tests/test_iter34_sessao.py`

## AC
- `TestCA05`, `TestCA07` verdes; suíte `harness` verde.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34.TestCA05 test_iter34.TestCA07 && cd -
```

## Handoff
- Executor sonnet (custo registrado): só `scripts/harness/engine/state.py` (recusa de `sessao revisar` → ledger
  `revisao_recusada` + relança; alerta no `sessao relatorio`; textos do aceitar/fechar na ordem commit → fechar e
  `--resumo` obrigatório); `tests/test_iter34_sessao.py` (3 testes). engine.py e session.py não tocados.
- Revisão isolada (opus): APPROVED, sem defeito; exit 1 preservado; nenhum texto manda commitar produto depois do fechar.
- Evidência: TestCA05 e TestCA07 PASS nos 2 Pythons; suíte harness 750 OK (skipped=16) nos 2 Pythons.
