# 08-TASK-QA — Portão e oráculo, CA a CA

id: 08-TASK-QA
feature: iter34
tipo: QA
grupo: —
agente: QA
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: 02-TASK-PACOTE-MEDE (correção G1), 03-TASK-ARCHITECT-ADR (correção G1), 05-TASK-COMMIT-BOOTSTRAP (última do G2), 07-TASK-SESSAO-ORIENTACAO (última do G3)
status: PENDENTE
gate: PENDENTE

## Goal
Rodar o portão (cópia limpa = HEAD + arquivos da feature, 2 Pythons, oráculos, `def` removido) e conferir CA a CA.
NÃO corrigir nada: achado volta para a correção.

## Contexto
CA-01..CA-08; Critério de parada do FEATURE.md.

## Subtasks
1. Montar a lista com os arquivos permitidos das CORRECAO.
2. Rodar o portão com o oráculo iter34 e ler `RESULTADO:`.
3. Registrar CA a CA no Handoff.

## Invariants
- Só o que o portão testou entra no commit.

## Scope IN / OUT
IN: execução e registro. OUT: código.

## Arquivos permitidos
- `.claude/state/features/iter34/TASKS/08-TASK-QA.md`

## AC
- `RESULTADO: PASS`; 8/8 CAs verdes nos 2 Pythons.

## DoD
- Handoff com o caminho de `local/portao-iter34/portao.out` e o resultado por CA.

## Verificação
```bash
bash .claude/tools/portao.sh iter34 --oraculo campanhas/iter34/oraculo:test_iter34 --lista local/portao-iter34.lista
```

## Handoff
