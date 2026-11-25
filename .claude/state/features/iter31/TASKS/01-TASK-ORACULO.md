# 01-TASK-ORACULO — Oráculo da iter31: CA-01..CA-17 que falham no HEAD

id: 01-TASK-ORACULO
feature: iter31
tipo: ORACULO
grupo: —
agente: oraculista (persona via /rh; agente SEPARADO de qualquer corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17
depends: —
status: PENDENTE
gate: PENDENTE

## Goal
Escrever a ESPEC e os testes de CA-01..CA-17 contra a CLI e os artefatos reais do alvo (init, harness install, emit, upgrade em diretório temporário), com defeitos (D) que falham no HEAD por asserção e controles (R) que passam (o guard continua recusando o que recusava; leituras livres; eventos byte a byte). Classes separadas por fase (fase 1: CA-01..CA-08 e CA-17; fase 2: CA-09..CA-16) para o portão de cada fase rodar só a sua. NÃO corrigir o produto, NÃO escrever fora de `campanhas/iter31/oraculo/`, NÃO depender de recurso privado.

## Contexto
CA-01..CA-16 do FEATURE.md; mapa de nomes e zonas em `.claude/state/frentes/frente-portugues/` (01-MAPA, 02-PONTOS-CRITICOS); sondas de referência da E2 da iter30 (`local/criar-iter30/sonda_iter30.py`) e o oráculo da iter30 (raiz sob symlink, guard real). Upgrade do CA-14: alvo 0.17.0 por `git archive` do commit 6ebc4d7 rodado da RAIZ do projeto. Pessoa nos fixtures: Ana.

## Subtasks
1. ESPEC.md: cenário, motivo e classe D/R de cada teste, por CA; matriz das 5 pontes do guard (nome antigo × novo × ator) e das portas do B-97.
2. test_iter31.py: TestCA01..TestCA17, um alvo temporário por classe; asserções sobre arquivos, exit code e motivo.
3. Rodar no HEAD nos 2 Pythons e gravar base.txt (D FAIL por asserção, 0 ERROR; R ok), saneado.

## Invariants
- Quem testa não constrói: nenhuma escrita fora de `campanhas/iter31/oraculo/`.
- D falha por asserção, nunca por ERROR de fixture; R passa no HEAD.

## Scope IN / OUT
IN: ESPEC, testes e base do oráculo. OUT: produto, testes do produto, congelamento (tech-lead).

## Arquivos permitidos
- `campanhas/iter31/oraculo/ESPEC.md`
- `campanhas/iter31/oraculo/test_iter31.py`
- `campanhas/iter31/oraculo/base.txt`

## AC
- Cada CA tem ≥ 1 D e os R pedidos; base.txt igual teste a teste nos 2 Pythons.

## DoD
- Os 3 arquivos escritos; o tech-lead reproduz o base.txt e congela (`oracle freeze` com os 3).

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter31 2>&1 | tail -5
```

## Handoff
