# 09-TASK-REVIEW — Revisão isolada da feature

id: 09-TASK-REVIEW
feature: iter34
tipo: REVIEW
grupo: —
agente: revisor isolado (/revisor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: 08-TASK-QA (revisa o que passou no portão)
status: PENDENTE
gate: PENDENTE

## Goal
Revisão isolada (sem escrita) contra os CAs, o diff e as evidências do portão. NÃO corrigir.

## Contexto
CA-01..CA-08; diff dos arquivos permitidos; `local/portao-iter34/portao.out`.

## Subtasks
1. Ler FEATURE, diff e portão.
2. Conferir cada CA e cada negativo.
3. Parecer APPROVED / CHANGES_REQUESTED.

## Invariants
- O revisor não escreve no produto.

## Scope IN / OUT
IN: leitura. OUT: código.

## Arquivos permitidos
- `.claude/state/features/iter34/TASKS/09-TASK-REVIEW.md`

## AC
- Parecer com achados `arquivo:linha`.

## DoD
- Handoff com o parecer.

## Verificação
```bash
grep -n 'RESULTADO:' local/portao-iter34/portao.out
```

## Handoff
