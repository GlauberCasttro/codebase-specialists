# 05-TASK-QA — QA da iter30: portão completo e matriz CA a CA

id: 05-TASK-QA
feature: iter30
tipo: QA
grupo: —
agente: qa (papel; o portão longo roda sob o tech-lead com caffeinate -i, nunca dentro de subagente — B-70)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: 04-TASK-VERSAO (a última correção; transitivamente todas as outras)
status: PENDENTE
gate: PENDENTE

## Goal
Provar o critério de parada: oráculo iter30 100% nos 2 Pythons, oráculos iter13, iter16, iter18..iter29 inteiros,
iter10/iter15 sem regressão contra o HEAD (D-35), suítes do produto e harness-dev verdes, 0 `def` removido, VERSION
0.18.0. Emitir ACCEPT ou REJECT com a matriz CA a CA. NÃO corrigir código (devolve à task dona), NÃO mudar oráculo.

## Contexto
Todos os CA. Portão: `bash .claude/tools/portao.sh iter30 --lista <arquivos da feature> --oraculo
campanhas/iter30/oraculo:test_iter30 …`; saída em `local/portao-iter30/portao.out`. Lições: B-70a (caffeinate, sob o
tech-lead), B-70b (máquina que dorme: reexecutar), B-86b (lista = só os arquivos que as tasks mudaram). Atenção ao
oráculo da iter24 (portas do guard): os casos dele não podem mudar de veredito.

## Subtasks
1. Montar a lista: os Arquivos permitidos das CORRECAO que MUDARAM (diff da cópia × HEAD).
2. Rodar o portão completo (tech-lead, background, caffeinate) e ler `RESULTADO:`/`FIM`.
3. D-35 de iter10/iter15 contra o HEAD e a matriz CA a CA no Handoff.

## Invariants
- `oracle verify` intacto; nenhum arquivo fora da lista entra.

## Scope IN / OUT
IN: medir. OUT: corrigir.

## Arquivos permitidos
- `.claude/state/features/iter30/TASKS/05-TASK-QA.md`

## AC
- Portão VERDE com FIM; matriz CA-01..CA-08 PASS; D-35 sem regressão.

## DoD
- Handoff com a matriz, o caminho do portao.out e o veredito ACCEPT/REJECT.

## Verificação
```bash
tail -5 local/portao-iter30/portao.out && python3 .claude/tools/ac/ac.py --work campanhas/iter30 oracle verify
```

## Handoff
