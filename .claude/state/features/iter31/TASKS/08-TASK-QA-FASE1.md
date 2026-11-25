# 08-TASK-QA-FASE1 — QA da fase 1: mudanças oficiais aprovadas, portão completo e matriz CA a CA

id: 08-TASK-QA-FASE1
feature: iter31
tipo: QA
grupo: —
agente: qa (papel; portão sob o tech-lead com caffeinate -i, nunca em subagente — B-70)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-17
depends: 04-TASK-INSTALADOR-PT (fim do G1 na fase 1), 05-TASK-SCRIPTS-PT (fim do G2 na fase 1), 07-TASK-DOCS-PT (fim do G3 na fase 1)
status: PENDENTE
gate: PENDENTE

## Goal
Antes do portão, o tech-lead aplica as mudanças oficiais da fase 1 geradas pelo mapa (oráculos iter13, 16, 18–29 e iter10/iter15 conforme `.claude/state/frentes/frente-portugues/`/04), cada uma com o founder vendo o diff. Depois: portão completo, D-35 de iter10/iter15, matriz CA-01..CA-08 e CA-17. Emitir ACCEPT ou REJECT. NÃO corrigir código; NÃO mudar oráculo fora da mudança oficial.

## Contexto
CA-01..CA-08. Portão: `bash .claude/tools/portao.sh iter31 --lista <arquivos da fase 1> --oraculo campanhas/iter31/oraculo:test_iter31 …`; lições B-70a/b, B-86b.

## Subtasks
1. Gerar e mostrar as mudanças oficiais da fase 1 (pelo mapa); founder aprova; `campanha.py mudanca-oficial`.
2. Montar a lista (Arquivos permitidos das CORRECAO da fase 1 que mudaram) e rodar o portão.
3. D-35 e matriz CA a CA no Handoff.

## Invariants
- `oracle verify` intacto para os oráculos sem mudança oficial; nenhum arquivo fora da lista entra.

## Scope IN / OUT
IN: medir a fase 1. OUT: corrigir.

## Arquivos permitidos
- `.claude/state/features/iter31/TASKS/08-TASK-QA-FASE1.md`

## AC
- Portão VERDE com FIM; matriz CA-01..CA-08 e CA-17 PASS; D-35 sem regressão.

## DoD
- Handoff com a matriz, o portao.out e o veredito ACCEPT/REJECT.

## Verificação
```bash
tail -5 local/portao-iter31/portao.out && python3 .claude/tools/ac/ac.py --work campanhas/iter31 oracle verify
```

## Handoff
