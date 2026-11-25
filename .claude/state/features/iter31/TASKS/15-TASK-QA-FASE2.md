# 15-TASK-QA-FASE2 — QA da fase 2: mudanças oficiais, portão completo, upgrade real e matriz CA a CA

id: 15-TASK-QA-FASE2
feature: iter31
tipo: QA
grupo: —
agente: qa (papel; portão sob o tech-lead com caffeinate -i, nunca em subagente — B-70)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17
depends: 10-TASK-INSTALADOR-ZONAS (fim do G1), 12-TASK-UPGRADE (fim do G2), 14-TASK-DOCS-VERSAO (fim do G3)
status: PENDENTE
gate: PENDENTE

## Goal
Aplicar as mudanças oficiais da fase 2 (mapa), rodar o portão completo, D-35, um upgrade real de alvo 0.17/0.18 com hook do git, Makefile e `.gitignore` .NET, e a matriz CA-01..CA-17. ACCEPT ou REJECT. NÃO corrigir código.

## Contexto
Todos os CA. Portão como na 08, com a lista da feature inteira.

## Subtasks
1. Gerar e mostrar as mudanças oficiais da fase 2; founder aprova; aplicar.
2. Portão completo + upgrade real + D-35.
3. Matriz CA-01..CA-16 no Handoff.

## Invariants
- `oracle verify` intacto fora das mudanças oficiais; nenhum arquivo fora da lista entra.

## Scope IN / OUT
IN: medir. OUT: corrigir.

## Arquivos permitidos
- `.claude/state/features/iter31/TASKS/15-TASK-QA-FASE2.md`

## AC
- Portão VERDE com FIM; matriz CA-01..CA-17 PASS; D-35 sem regressão; upgrade real OK.

## DoD
- Handoff com a matriz, o portao.out e o veredito.

## Verificação
```bash
tail -5 local/portao-iter31/portao.out && python3 .claude/tools/ac/ac.py --work campanhas/iter31 oracle verify
```

## Handoff
