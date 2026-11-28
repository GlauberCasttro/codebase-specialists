# 01-TASK-ORACULO — Oráculo da iter31: CA-01..CA-17 que falham no HEAD

id: 01-TASK-ORACULO
feature: iter31
tipo: ORACULO
grupo: —
agente: oraculista (persona via /rh; agente SEPARADO de qualquer corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17
depends: —
status: DONE
gate: PASS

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
- Executor real: oraculista (ficha do /rh `rh-oraculista-01-TASK-ORACULO-1`), Claude Code general-purpose · opus,
  agente SEPARADO de qualquer corretor; 71 turnos (custo medido). Escreveu em RASCUNHO (`local/rascunho-iter31/oraculo/`)
  antes da abertura — a iter30 ainda estava ativa e o `abrir` recusava por colisão de escopo — por decisão do founder de
  não esperar o portão da iter30 (2026-11-25). O tech-lead copiou os 3 arquivos para `campanhas/iter31/oraculo/` depois
  do `criar abrir`.
- Conteúdo: ESPEC.md (cenário, motivo e classe D/R por teste; matriz das 5 pontes do guard × nome antigo/novo × ator;
  portas do B-97: 9 chaves × 4 portas; interpretações e o que fica fora), test_iter31.py (82 testes: TestCA01..TestCA17;
  fase 1 = CA-01..08 + CA-17 → 40; fase 2 = CA-09..16 → 42; CLI real, guard instalado no alvo, alvo antigo por
  `git archive 6ebc4d7`; versão comparada como "> 0.18.0"), base.txt (saneado).
- Medida: oraculista no HEAD 95e1522 (0.17.0) e tech-lead no HEAD 30ae743 (0.18.0), python3 3.13 e /usr/bin/python3
  3.9: 57 D FAIL por asserção, 0 ERROR, 25 R ok — IGUAL teste a teste nos 2 Pythons e entre os dois HEADs
  (`local/tech-lead/iter31/01-TASK-ORACULO/res*.txt`). Privacidade 0. Congelado `413497fb4f7d` (os 3 arquivos).
- Calibração (oraculista): saída boa conhecida passa nos verificadores de texto/ajuda/hooks; saída ruim e vazia
  reprovam (o verificador de textos sozinho não reprova texto vazio — a trava é o mínimo de 20 textos emitidos).
- Para o founder decidir na aprovação (no ESPEC): nomes das flags em português não estão no mapa (o oráculo só exige
  que as em inglês sumam da ajuda e sigam aceitas); 3 interpretações (links de skill nas outras plataformas; agente gate
  medido no `team derive`; sem binário antigo no disco, só subcomandos antigos aceitos).
- Lacunas: upgrade interrompido com as duas convenções (edge case 1) não montado; fixture do emit no layout novo só se
  prova na fase 2; `make` do CA-13 só se existir no PATH.
