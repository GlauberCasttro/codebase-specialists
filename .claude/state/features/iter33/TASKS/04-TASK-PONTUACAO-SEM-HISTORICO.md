# 04-TASK-PONTUACAO-SEM-HISTORICO — check tira sonda history do score quando o exame foi sem histórico

id: 04-TASK-PONTUACAO-SEM-HISTORICO
feature: iter33
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02
depends: 03-TASK-EMISSAO-SEM-HISTORICO (mesmo arquivo de teste; serializa), 02-TASK-CRITERIO-HISTORICO (mesmo exam.py)
status: DONE
gate: PASS

## Goal
`exam-pack --out` grava `history` (modo e motivo) também no ponteiro `<agente>.exam-copy.json5` na `.swarm/`; o
`check` lê o modo desse ponteiro (nunca do `exam.json5` fora do alvo) e, com `none`, marca as sondas `history` como
não pontuáveis: fora de `score_territory`/`score_cross`, contadas em `excluded_no_history`, motivo em `reasons`
informativo (não reprova). Ler o ponteiro ANTES do sanitize que o apaga. Sobe `VERSION` para 0.19.1. NÃO mudar G4.

## Contexto
CA-02. Âncoras: `scripts/probes/exam.py:170-175` (ponteiro), `:180-195` (remove), `:410`, `:508-545` (check); F3, F5.

## Subtasks
1. Rodar `TestCA02` e ver vermelho.
2. Gravar `history` no ponteiro; no `check`, excluir as sondas `history` quando `none` e registrar no relatório.
3. Testes no pacote: banco antigo com `history` + exame sem histórico ⇒ score sem elas; com clone ⇒ igual a hoje.

## Invariants
- Sem ponteiro (exame não isolado): comportamento de hoje. Nenhum `def` some.

## Scope IN / OUT
IN: `exam.py` (ponteiro e check), testes, VERSION. OUT: `generate.py`.

## Arquivos permitidos
- `scripts/probes/exam.py`
- `scripts/probes/tests/test_iter33_historico.py`
- `VERSION`

## AC
- `TestCA02` verde e o oráculo inteiro verde; suítes de `scripts/probes/tests` verdes.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter33/oraculo && python3 -m unittest -v test_iter33 && cd - && python3 -m unittest discover -s scripts/probes/tests -t .
```

## Handoff
- Executor sonnet (custo registrado): `scripts/probes/exam.py` (ponteiro grava `history`; `pointer_history_mode` lê só o
  ponteiro antes do remove; `check` tira sondas history do score com modo none → `excluded_no_history` em `info`);
  `test_iter33_historico.py` (_RepoCase sem duplicação; PackageHistoryIsolation generate+rotate); VERSION 0.19.1.
- Revisão isolada (sonnet): APPROVED. MENORES → BACKLOG: re-check após remover o ponteiro volta a pontuar history;
  rows vazio dá motivo enganoso; ponteiro forjável pelo examinado (ganho só nas sondas history); sem teste de pacote de
  `pointer_history_mode`.
- Evidência: oráculo iter33 10/10 OK nos 2 Pythons; suíte probes 89 OK nos 2 Pythons (94 − 6 duplicados + 1).
