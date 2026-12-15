# 12-TASK-REVIEW — Revisão isolada da feature

id: 12-TASK-REVIEW
feature: iter35
tipo: REVIEW
grupo: —
agente: revisor isolado (/revisor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: 11-TASK-QA (revisa o que passou no portão)
status: PENDENTE
gate: PENDENTE

## Goal
Revisar o diff contra os CAs, com foco em perda de informação (CA-03/CA-04) e na trava de escrita (CA-07). Parecer APPROVED ou CHANGES_REQUESTED. NÃO escrever código.

## Contexto
CA-01..CA-09; E2 F1–F10.

## Subtasks
1. Ler o diff e os Handoffs.
2. Tentar perder dado num upgrade e escrever fora da pasta da fábrica.
3. Emitir o parecer.

## Invariants
- Revisor sem escrita.

## Scope IN / OUT
IN: parecer. OUT: correção.

## Arquivos permitidos
- `.claude/state/features/iter35/TASKS/12-TASK-REVIEW.md`

## AC
- Parecer com achados classificados e provados.

## DoD
- Handoff com o parecer.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA04 test_iter35.TestCA07
```

## Handoff
