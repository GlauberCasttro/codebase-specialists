# 08-TASK-QA — Portão, oráculos e CA a CA

id: 08-TASK-QA
feature: iter32
tipo: QA
grupo: —
agente: QA (instância isolada; só leitura no projeto vivo)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: 04-TASK-VARIAVEL-NO-CAMINHO (fim do G1), 06-TASK-FLAG-REPETIDA (fim do G2), 07-TASK-VERSAO-DOCS (fim do G3 e da cadeia)
status: IN_PROGRESS
gate: PENDENTE

## Goal
Conferir o portão VERDE da feature (cópia limpa = HEAD + Arquivos da feature, 2 Pythons, suítes do produto,
`harness-dev`, oráculos novos e antigos, 0 `def` removido) e montar a matriz CA a CA. Medir de novo as 57 formas da E2
(`local/criar-iter32/medir.py` com a skill da cópia) e o tempo de `pre-bash` (RNF-03). NÃO corrigir nada: achado volta
para a task dona.

## Contexto
CA-01..CA-10; Critério de parada do FEATURE.md; base `local/criar-iter32/medicao-head.tsv` (50/57 passam no HEAD).

## Subtasks
1. Ler `local/portao-iter32/portao.out` (RESULTADO e FIM) e conferir cada oráculo nos 2 Pythons.
2. Rodar o oráculo iter32 em modo verboso e a medição da E2 contra a cópia; comparar com o HEAD.
3. Escrever a matriz CA a CA e o parecer ACCEPT/REJECT com os números.

## Invariants
- Só leitura no projeto vivo e na cópia; snapshot antes e depois prova que nada mudou.

## Scope IN / OUT
IN: portão, oráculos, medição. OUT: qualquer escrita no produto.

## Arquivos permitidos
- `.claude/state/features/iter32/TASKS/08-TASK-QA.md`

## AC
- Portão VERDE; oráculo iter32 10/10 CAs nos 2 Pythons; 0 das 50 formas passa; CA-10 igual ao HEAD.

## DoD
- Parecer registrado pelo tech-lead (`### Aceite QA`), snapshot sem mudança, Handoff preenchido.

## Verificação
```bash
bash .claude/tools/portao.sh iter32 --lista local/portao-iter32.lista --oraculo campanhas/iter32/oraculo:test_iter32
```

## Handoff
