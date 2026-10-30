# 01-TASK-ORACULO — Oráculo da iter29: CA-01..CA-09 que falham no HEAD

id: 01-TASK-ORACULO
feature: iter29
tipo: ORACULO
grupo: —
agente: oraculista (persona via /rh; agente SEPARADO de qualquer corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: —
status: PENDENTE
gate: PENDENTE

## Goal
Escrever a ESPEC e os testes que provam CA-01..CA-09 contra a CLI do alvo (como as provas da E2), com defeitos (D) que
falham no HEAD por asserção e controles (R) que passam no HEAD e precisam continuar passando (alvo Python, board plano,
8 blocos, save sem argumentos). NÃO corrigir o produto, NÃO escrever fora de `campanhas/iter29/oraculo/`, NÃO depender do
`dotnet` instalado (use um `dotnet` falso no PATH, criado pelo próprio teste num diretório temporário).

## Contexto
CA-01..CA-09 do FEATURE.md; achados F1–F11 da E2 e as provas em `local/criar-iter29/prova_*.py` (reproduzem F1, F2, F4,
F6, F7/F8). Skill sob teste por `$CS_SKILL_DIR`; skill antiga (0.16.0, para o CA-09) por `$CS_OLD_SKILL_DIR` ou
`git archive a97ee91` rodado da RAIZ do projeto (lição da iter28: de subdiretório sai tar vazio). Pessoa nos fixtures:
"Ana". Restrição F3: os 8 blocos do carimbo seguem travados pelos oráculos iter10/iter19.

## Subtasks
1. ESPEC.md: cenário, motivo e classe (D/R) de cada teste, por CA; formato do `dotnet` falso (o que ele recebe e devolve
   para "teste vermelho", "nenhum caso" e "verde").
2. test_iter29.py: TestCA01..TestCA09, um alvo temporário por classe; asserções sobre saída, exit code e bytes em disco.
3. Rodar no HEAD nos 2 Pythons e gravar base.txt (D FAIL por asserção, 0 ERROR; R ok), com caminhos saneados.

## Invariants
- Quem testa não constrói: nenhuma escrita fora de `campanhas/iter29/oraculo/`.
- D falha por asserção (FAIL), nunca por ERROR de fixture; R passa no HEAD.

## Scope IN / OUT
IN: ESPEC, testes e base do oráculo. OUT: produto, testes do produto, congelamento (é do tech-lead).

## Arquivos permitidos
- `campanhas/iter29/oraculo/ESPEC.md`
- `campanhas/iter29/oraculo/test_iter29.py`
- `campanhas/iter29/oraculo/base.txt`

## AC
- Cada CA tem ≥ 1 D e os controles R pedidos no Goal; base.txt igual teste a teste nos 2 Pythons.

## DoD
- Os 3 arquivos escritos; o tech-lead reproduz o base.txt e congela (`oracle freeze` com os 3 arquivos).

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter29 2>&1 | tail -5
```

## Handoff
