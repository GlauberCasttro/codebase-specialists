# 16-TASK-REVIEW — Revisão isolada da iter31

id: 16-TASK-REVIEW
feature: iter31
tipo: REVIEW
grupo: —
agente: revisor isolado (/revisor, sem escrita)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17
depends: 15-TASK-QA-FASE2 (revisa o que a QA aceitou, com as evidências do portão)
status: PENDENTE
gate: PENDENTE

## Goal
Parecer APPROVED ou CHANGES_REQUESTED contra os CA, os RNFs, o diff e as evidências. Atenção: as 5 pontes do guard (nome antigo × novo × ator), o config.json5 antigo, o hook do git pendurado, hooks duplicados, a raiz dos binários, B-97 por todas as portas, nome antigo emitido, eventos byte a byte. Tentar ≥ 3 portas e ≥ 3 escritas que o oráculo não cobre. NÃO escrever em nada além deste arquivo.

## Contexto
FEATURE.md (CA-01..CA-17, RNF-01..05), `.claude/state/frentes/frente-portugues/`, Handoffs e QA.

## Subtasks
1. Ler o diff inteiro contra os Arquivos permitidos.
2. Conferir cada CA e RNF com evidência.
3. Registrar achados e o parecer no Handoff.

## Invariants
- Revisor isolado: nenhuma escrita fora deste arquivo.

## Scope IN / OUT
IN: revisar. OUT: corrigir.

## Arquivos permitidos
- `.claude/state/features/iter31/TASKS/16-TASK-REVIEW.md`

## AC
- Parecer com evidência por CA e por RNF.

## DoD
- Handoff com o parecer; o tech-lead confere por snapshot.

## Verificação
```bash
python3 .claude/tools/feature.py checklist iter31 && git diff --stat
```

## Handoff
