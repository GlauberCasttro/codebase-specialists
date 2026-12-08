# 03-TASK-ARCHITECT-ADR — Architect sempre com docs/adr/** e escrita

id: 03-TASK-ARCHITECT-ADR
feature: iter34
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-08
depends: 01-TASK-ORACULO (o oráculo congelado vem antes da correção)
status: DONE
gate: PASS

## Goal
`derive.py` dá ao architect território `docs/adr/**` e tools de escrita mesmo sem `docs/` no repo (decisão do founder:
o arquiteto escreve ADRs). NÃO mudar a derivação dos outros papéis.

## Contexto
CA-08; F9 (`scripts/team/derive.py:102`, `:206`, `:436`); `synth.py:44` sempre cria docs/adr (por isso o teste usa alvo sem docs).

## Subtasks
1. Rodar `TestCA08` e ver vermelho.
2. Território-semente do architect independente de arquivo existente.
3. Teste com alvo sem `docs/`.

## Invariants
- Times derivados de alvos com docs: idênticos aos de hoje.

## Scope IN / OUT
IN: derive.py, teste. OUT: synth.py.

## Arquivos permitidos
- `scripts/team/derive.py`
- `scripts/team/tests/test_iter34_architect.py`

## AC
- `TestCA08` verde; suíte `team` verde.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34.TestCA08 && cd -
```

## Handoff
- Executor sonnet, 2 ciclos (custo registrado). `scripts/team/derive.py`: `docs/adr/**` acrescentado ao architect sempre
  que nenhum glob do território dele cobre `docs/adr` e nenhum outro agente o cobre; `scripts/team/tests/test_iter34_architect.py`
  (3 testes, incl. "sem docs e sem ops").
- Revisão isolada: ciclo 1 CHANGES_REQUESTED (MAIOR: README/pyproject ao architect sem ops ⇒ sem semente); ciclo 2
  APPROVED — teste novo falha com o derive.py do HEAD (2 falhas) e passa com a correção; roster idêntico ao HEAD em 4
  recortes com docs; sem dono duplo. MENOR (opcional): teste permanente do ramo "outro papel cobre docs/adr".
- Evidência: TestCA08 PASS nos 2 Pythons; suíte scripts/team 65 OK nos 2 Pythons.
