# 02-TASK-CRITERIO-HISTORICO — Recusar o histórico só pelo layout desta skill

id: 02-TASK-CRITERIO-HISTORICO
feature: iter33
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-03, CA-04, CA-05
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE

## Goal
`_history_unsafe` passa a listar os caminhos de `.swarm/` tocados no histórico (`git log --all --name-only -- .swarm`)
e só recusa quando algum casa com o layout desta skill — nomes legados e de zona da seção `pastas` de
`nomes.json5`, lidos pelo leitor existente (`scripts/cslib/zonas.py`) — ou quando `.swarm` aparece como arquivo,
ou o git falha. Função pública única (ex.: `history_unsafe(root)`) que o `generate` usará. NÃO reescrever histórico;
NÃO copiar caminho de zona no código; NÃO mudar o que a cópia copia do working tree.

## Contexto
CA-03, CA-04, CA-05. Âncoras: `scripts/probes/exam.py:57-64`, `:96`; F1, F6, F7 e F8 da E2.

## Subtasks
1. Rodar `TestCA03`, `TestCA04`, `TestCA05` do oráculo e ver vermelho.
2. Implementar o critério (com o motivo citando o caminho que recusou) e manter `_history_unsafe` como nome aceito.
3. Testes no pacote: legado, zona, outra ferramenta, `.swarm` arquivo, git falhando; e as suítes de `probes` verdes.

## Invariants
- `test_iter4.py:131` continua verde sem mudança. Nenhum `def` existente some.

## Scope IN / OUT
IN: critério e chamada em `exam.py`; testes novos. OUT: emissão (`generate.py`), pontuação.

## Arquivos permitidos
- `scripts/probes/exam.py`
- `scripts/probes/tests/test_iter33_historico.py`

## AC
- `TestCA03`, `TestCA04`, `TestCA05` (a parte do critério) verdes; suítes de `scripts/probes/tests` verdes.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA03 test_iter33.TestCA04 && cd - && python3 -m unittest discover -s scripts/probes/tests -t .
```

## Handoff
