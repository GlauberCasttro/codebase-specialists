# 08-TASK-QA — Portão, oráculos, cobaia e projetos reais

id: 08-TASK-QA
feature: iter37
tipo: QA
grupo: —
agente: QA (instância isolada; só leitura no projeto vivo)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: 06-TASK-SONDAS (fim das sondas), 07-TASK-VERSAO-DOCS (fim da cadeia de correção)
status: PENDENTE
gate: PENDENTE

## Goal
Conferir o portão VERDE (cópia limpa, 2 Pythons, suítes, `harness-dev`, oráculos novos e antigos, 0 `def` removido), montar a matriz CA a CA e
repetir as medições do Critério de parada. NÃO corrigir nada: achado volta para a task dona.

## Contexto
CA-01..CA-10; Critério de parada do FEATURE.md. Lista de 991 da cobaia: `local/criar-iter37/com2.tsv`, feita com o compilador e confirmada por
prova independente.

## Subtasks
1. Ler `local/portao-iter37/portao.out` (RESULTADO e FIM) e conferir cada oráculo nos 2 Pythons.
2. Medir a cobaia: erradas, achadas e tempo do L1.
3. Sortear, com semente diferente da usada na correção, 60 ligações em Kotlin, 60 em Rust e 60 em TypeScript e conferir por leitura.
4. Escrever a matriz e o parecer ACCEPT ou REJECT com os números.

## Invariants
- Só leitura; snapshot antes e depois prova que nada mudou. Projetos reais do founder só são lidos.

## Scope IN / OUT
IN: portão, oráculos, medições. OUT: qualquer escrita no produto.

## Arquivos permitidos
- `.claude/state/features/iter37/TASKS/08-TASK-QA.md`

## AC
- Portão VERDE; 10 de 10 CAs nos 2 Pythons, 0 pulado; cobaia com 0 erradas e >= 970 de 991; 0 errada nas amostras.

## DoD
- Parecer registrado pelo tech-lead (`### Aceite QA`), snapshot sem mudança, Handoff preenchido.

## Verificação
```bash
bash .claude/tools/portao.sh iter37 --lista local/portao-iter37.lista --oraculo campanhas/iter37/oraculo:test_iter37
```

## Handoff
