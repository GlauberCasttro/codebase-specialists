# 09-TASK-REVIEW — Revisão isolada da feature

id: 09-TASK-REVIEW
feature: iter32
tipo: REVIEW
grupo: —
agente: revisor isolado (`/revisor`; instância nova, sem escrita)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: 08-TASK-QA (revisa o que passou no portão)
status: PENDENTE
gate: PENDENTE

## Goal
Revisar o diff da feature contra os CAs, as evidências do portão e da QA, procurando a próxima forma que o guard não
entende e deixa passar (adversarial, por ator, com git real numa sandbox) e recusa falsa no uso legítimo. Parecer
APPROVED / CHANGES_REQUESTED com findings classificados. NÃO escrever no produto nem no estado.

## Contexto
CA-01..CA-10; E2 (`local/criar-iter32/E2.md`); regra da E1: "não analisável ⇒ recusa com motivo"; CA-09: proteção
sem caixa, permissão exata.

## Subtasks
1. Ler FEATURE, Handoffs, diff (HEAD × cópia) e o parecer da QA.
2. Tentar formas novas da mesma família contra a cópia, por ator, e conferir o uso legítimo.
3. Emitir o parecer com findings (arquivo:linha, reprodução, severidade).

## Invariants
- Só leitura; snapshot antes e depois prova que nada mudou.

## Scope IN / OUT
IN: diff da feature, evidências, sandbox própria. OUT: corrigir.

## Arquivos permitidos
- `.claude/state/features/iter32/TASKS/09-TASK-REVIEW.md`

## AC
- Parecer APPROVED, ou CHANGES_REQUESTED com cada finding reproduzível.

## DoD
- Parecer registrado pelo tech-lead (`### Aceite Review`), snapshot sem mudança, Handoff preenchido.

## Verificação
```bash
cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../../local/work/iter32/codebase-specialists python3 -m unittest -v test_iter32
```

## Handoff
