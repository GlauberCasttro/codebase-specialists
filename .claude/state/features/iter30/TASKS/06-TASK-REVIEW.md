# 06-TASK-REVIEW — Revisão isolada da iter30

id: 06-TASK-REVIEW
feature: iter30
tipo: REVIEW
grupo: —
agente: revisor isolado (/revisor, sem escrita)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: 05-TASK-QA (revisa o que a QA aceitou, com as evidências do portão)
status: PENDENTE
gate: PENDENTE

## Goal
Parecer APPROVED ou CHANGES_REQUESTED contra os CA, os RNFs, o diff e as evidências. Atenção especial, por ser
segurança: procurar uma QUINTA porta para as mesmas chaves (outra forma de passar config ao git que o oráculo não
cobre), recusa existente que virou permissão (RNF-02), escrita para fora que passou a ser aceita sob symlink, custo
novo no guard (RNF-03), lista de chaves duplicada de novo. NÃO escrever em nada além deste arquivo.

## Contexto
FEATURE.md (CA-01..CA-08, RNF-01..04), E2 (F1–F9 e a tabela da sonda), Handoff da 05-TASK-QA, diff da cópia de
trabalho.

## Subtasks
1. Ler o diff inteiro contra os Arquivos permitidos de cada task.
2. Conferir cada CA e RNF com evidência (arquivo:linha ou saída); tentar ao menos 3 variantes de porta e 3 de
   escrita para fora que o oráculo não tem.
3. Registrar achados (BLOQUEANTE/MENOR) e o parecer no Handoff.

## Invariants
- Revisor isolado: nenhuma escrita fora deste arquivo; nada de "corrigir de passagem".

## Scope IN / OUT
IN: revisar. OUT: corrigir, medir de novo.

## Arquivos permitidos
- `.claude/state/features/iter30/TASKS/06-TASK-REVIEW.md`

## AC
- Parecer emitido com evidência por CA e por RNF.

## DoD
- Handoff com o parecer e os achados; o tech-lead confere por `tech_lead.py snap`.

## Verificação
```bash
python3 .claude/tools/feature.py checklist iter30 && git diff --stat
```

## Handoff
