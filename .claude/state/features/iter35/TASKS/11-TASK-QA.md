# 11-TASK-QA — Portão, oráculos e CA a CA

id: 11-TASK-QA
feature: iter35
tipo: QA
grupo: —
agente: QA
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: 10-TASK-DOCS-VERSAO (última correção da cadeia principal), 13-TASK-CONFERENCIA-INSTALADO (correção do B-130, fora da cadeia)
status: PENDENTE
gate: PENDENTE

## Goal
Rodar o portão (cópia limpa = HEAD + arquivos da feature, 2 Pythons, oráculo iter35 e os oráculos antigos afetados depois das mudanças oficiais, `def` removido) e conferir CA a CA. NÃO corrigir nada.

## Contexto
CA-01..CA-09; Critério de parada do FEATURE.md.

## Subtasks
1. Montar a lista = união dos Arquivos permitidos das CORRECAO.
2. Rodar o portão e ler `RESULTADO:`.
3. Registrar CA a CA e o tamanho da `.swarm` antes/depois no Handoff.

## Invariants
- Só o que o portão testou entra no commit.

## Scope IN / OUT
IN: execução e registro. OUT: código.

## Arquivos permitidos
- `.claude/state/features/iter35/TASKS/11-TASK-QA.md`

## AC
- `RESULTADO: VERDE`; 9/9 CAs verdes nos 2 Pythons; oráculos antigos verdes.

## DoD
- Handoff com o caminho de `local/portao-iter35/portao.out` e o resultado por CA.

## Verificação
```bash
bash .claude/tools/portao.sh iter35 --oraculo campanhas/iter35/oraculo:test_iter35 --lista local/portao-iter35.lista
```

## Handoff
