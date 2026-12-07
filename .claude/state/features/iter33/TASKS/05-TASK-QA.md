# 05-TASK-QA — Portão e oráculo, CA a CA

id: 05-TASK-QA
feature: iter33
tipo: QA
grupo: —
agente: QA
CA: CA-01, CA-02, CA-03, CA-04, CA-05
depends: 04-TASK-PONTUACAO-SEM-HISTORICO (última correção)
status: PENDENTE
gate: PENDENTE

## Goal
Rodar o portão (cópia limpa = HEAD + arquivos da feature, 2 Pythons, oráculos, `def` removido) e conferir CA a CA.
NÃO corrigir nada: achado volta para a correção.

## Contexto
CA-01..CA-05; Critério de parada do FEATURE.md.

## Subtasks
1. Montar a lista com os 4 arquivos do Escopo de escrita.
2. Rodar o portão com o oráculo iter33 e ler `RESULTADO:`.
3. Registrar CA a CA no Handoff.

## Invariants
- Só o que o portão testou entra no commit.

## Scope IN / OUT
IN: execução e registro. OUT: código.

## Arquivos permitidos
- `.claude/state/features/iter33/TASKS/05-TASK-QA.md`

## AC
- `RESULTADO: PASS`; 5/5 CAs verdes nos 2 Pythons.

## DoD
- Handoff com o caminho de `local/portao-iter33/portao.out` e o resultado por CA.

## Verificação
```bash
bash .claude/tools/portao.sh iter33 --oraculo campanhas/iter33/oraculo:test_iter33 --lista local/portao-iter33.lista
```

## Handoff
