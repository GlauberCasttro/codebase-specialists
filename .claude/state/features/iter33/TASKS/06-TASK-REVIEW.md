# 06-TASK-REVIEW — Revisão isolada da feature

id: 06-TASK-REVIEW
feature: iter33
tipo: REVIEW
grupo: —
agente: revisor isolado (/revisor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05
depends: 05-TASK-QA (revisa o que passou no portão)
status: PENDENTE
gate: PENDENTE

## Goal
Revisar o diff contra os CAs e as evidências, com foco no isolamento (CA-04: algum caminho desta skill escapa do
critério?). Parecer APPROVED ou CHANGES_REQUESTED. NÃO escrever código.

## Contexto
CA-01..CA-05; F6–F8 da E2.

## Subtasks
1. Ler o diff da cópia de trabalho e os Handoffs.
2. Tentar furar o CA-04 (nome legado esquecido, caixa, `.swarm` arquivo, renomeação no histórico).
3. Emitir o parecer.

## Invariants
- Revisor sem escrita.

## Scope IN / OUT
IN: parecer. OUT: correção.

## Arquivos permitidos
- `.claude/state/features/iter33/TASKS/06-TASK-REVIEW.md`

## AC
- Parecer com achados classificados e provados.

## DoD
- Handoff com o parecer.

## Verificação
```bash
cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA04
```

## Handoff
