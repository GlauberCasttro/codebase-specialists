# 03-TASK-EMISSAO-SEM-HISTORICO — generate não emite sonda history sem histórico na cópia

id: 03-TASK-EMISSAO-SEM-HISTORICO
feature: iter33
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-01, CA-05
depends: 02-TASK-CRITERIO-HISTORICO (usa a função única do critério e o mesmo arquivo de teste)
status: DONE
gate: PASS

## Goal
`generate` consulta o critério da 02 (mesma função; alvo sem git também conta) e, com motivo, não monta o pool
`history`; grava `history_probes: {emitted: false, reason}` no banco (com histórico: `{emitted: true}`). A reposição
é a do `pick` (F4). NÃO mudar `pick`, `TOTAL`, `HARD_MIN` nem a lista de tipos; `rotate` segue a mesma regra.

## Contexto
CA-01, CA-05. Âncoras: `scripts/probes/generate.py:237`, `:384-424`, `:483-492`, `:503`, `:571`; F2, F4 da E2.

## Subtasks
1. Rodar `TestCA01` e ver vermelho.
2. Ligar o critério no `Builder` (pool `history` vazio com motivo) e gravar `history_probes` no banco.
3. Testes no pacote: total por agente igual ao do mesmo alvo com histórico limpo quando há fatos; motivo gravado.

## Invariants
- Banco de alvo com histórico limpo: mesmas sondas que hoje (mesma semente). Nenhum `def` some.

## Scope IN / OUT
IN: `generate.py`, testes. OUT: `exam.py`.

## Arquivos permitidos
- `scripts/probes/generate.py`
- `scripts/probes/tests/test_iter33_historico.py`
- `scripts/probes/tests/test_probes.py`

## AC
- `TestCA01` e `TestCA05` verdes; suítes de `scripts/probes/tests` verdes.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA01 test_iter33.TestCA05 && cd - && python3 -m unittest discover -s scripts/probes/tests -t .
```

## Handoff
- Executores sonnet (custo registrado): `scripts/probes/generate.py` (`_history_reason`, `history_status`; pool history
  vazio com motivo; `history_probes` gravado em build/rotate); `test_iter33_historico.py` (GenerateHistoryReason);
  `test_probes.py` (D-94, opção 1: git init + commit na Base, `.swarm/` em info/exclude).
- Revisão isolada (sonnet): APPROVED. Banco com histórico limpo idêntico ao do HEAD (md5); 26→28 defs; import local
  sem ciclo. MENORES (levados à task 04, mesmo arquivo de teste): teste de generate+rotate no pacote; herança que
  duplica os 6 testes de HistoryUnsafe.
- Evidência: oráculo 10 testes, só TestCA02 vermelho (é da task 04); suíte probes 94 OK nos 2 Pythons.
