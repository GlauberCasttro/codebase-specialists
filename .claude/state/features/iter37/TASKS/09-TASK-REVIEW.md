# 09-TASK-REVIEW — Revisão isolada da feature

id: 09-TASK-REVIEW
feature: iter37
tipo: REVIEW
grupo: —
agente: revisor isolado (`/revisor`; instância nova, sem escrita)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: 08-TASK-QA (revisa o que passou no portão)
status: PENDENTE
gate: PENDENTE

## Goal
Revisar o diff contra os CAs e as evidências, procurando ligação falsa que ainda passe, ligação citada que ainda falte e texto que promete
mais do que o scan faz. Parecer APPROVED ou CHANGES_REQUESTED com findings classificados. NÃO escrever no produto nem no estado.

## Contexto
CA-01..CA-10; "Regra de ligação" e Escopo OUT do FEATURE.md; parecer da QA.

## Subtasks
1. Ler FEATURE, Handoffs, diff (HEAD x cópia) e o parecer da QA.
2. Criar mini-projetos novos por linguagem numa pasta temporária e comparar com gabarito próprio.
3. Emitir o parecer com findings (arquivo:linha, reprodução, severidade).

## Invariants
- Só leitura; snapshot antes e depois prova que nada mudou.

## Scope IN / OUT
IN: diff, evidências, pasta temporária própria. OUT: corrigir.

## Arquivos permitidos
- `.claude/state/features/iter37/TASKS/09-TASK-REVIEW.md`

## AC
- Parecer APPROVED, ou CHANGES_REQUESTED com cada finding reproduzível.

## DoD
- Parecer registrado pelo tech-lead (`### Aceite Review`), snapshot sem mudança, Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists python3 -m unittest -v test_iter37
```

## Handoff
