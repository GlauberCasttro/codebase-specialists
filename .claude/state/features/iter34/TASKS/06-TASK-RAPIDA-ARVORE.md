# 06-TASK-RAPIDA-ARVORE — Task --rapida nasce com item de árvore

id: 06-TASK-RAPIDA-ARVORE
feature: iter34
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-04
depends: 01-TASK-ORACULO (o oráculo congelado vem antes da correção)
status: DONE
gate: PASS

## Goal
`adicionar tarefa --rapida` cria o item de árvore da story implícita, de modo que a janela de commit (U5) abre e o `fechar` acha o
item. NÃO mexer em `_accepted_still_open` (guard.py é do G2).

## Contexto
CA-04; F5 (`cmds.py:274–303`, `guard.py:765–774`).

## Subtasks
1. Rodar `TestCA04` e ver vermelho.
2. Criar o item de árvore na faixa rápida.
3. Teste: aceitar → commit → fechar.

## Invariants
- Fluxo completo inalterado; `--rapida` em classe não trivial segue recusado.

## Scope IN / OUT
IN: cmds.py, teste. OUT: guard.py.

## Arquivos permitidos
- `scripts/harness/engine/cmds.py`
- `scripts/harness/tests/test_iter34_rapida.py`

## AC
- `TestCA04` verde; suíte `harness` verde.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34.TestCA04 && cd -
```

## Handoff
- Executor sonnet (custo registrado): `scripts/harness/engine/cmds.py` — `_quick_tree_ops` cria o item de árvore da
  `--rapida` (pai AVULSA, zona state/, m2=T-n, alias T-n); `tests/test_iter34_rapida.py` (2 testes).
- Revisão isolada (opus): APPROVED. MENOR (SUSPEITA): item nasce iniciado sem `tv.event("start")` — histórico da árvore
  sem o evento start do avulso; não quebra fechar. Vai para o BACKLOG.
- Evidência: TestCA04 PASS nos 2 Pythons; suíte harness 747 OK em /usr/bin/python3, RC 0 em python3.
