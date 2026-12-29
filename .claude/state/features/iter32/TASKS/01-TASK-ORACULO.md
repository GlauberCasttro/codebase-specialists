# 01-TASK-ORACULO — Oráculo do guard que recusa o que não entende (CA-01..CA-10)

id: 01-TASK-ORACULO
feature: iter32
tipo: ORACULO
grupo: —
agente: oraculista (agente separado, contratado por `rh.py ficha`; nunca o corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: —
status: PENDENTE
gate: PENDENTE

## Goal
Escrever `campanhas/iter32/oraculo/ESPEC.md` e `test_iter32.py`: um teste por forma da E2, pelo guard REAL
(`scripts/harness/engine/guard.py pre-bash`/`pre-write` da skill sob teste, por subprocesso) nos 2 atores, que falha
no HEAD 2e98677 onde a forma passa e passa onde a feature recusa; mais os controles (forma direta recusada) e a lista de
uso legítimo do CA-10, com o veredito do HEAD gravado no oráculo. NÃO tocar o produto, NÃO ver a cópia do corretor,
NÃO depender de rede nem do HOME real.

## Contexto
CA-01..CA-10 do FEATURE.md. Base medida: `local/criar-iter32/medir.py` e `medicao-head.tsv` (57 formas + 11
controles; 50 passam). Âncoras: `bashscan.py:26`, `:32`, `:567`, `:587`, `:687`, `:822`, `:966`, `:980`, `:995`,
`:1015`; `guard.py:333`, `:347`, `:390`; `hcore.py:724`, `:735`.

## Subtasks
1. Ler o FEATURE.md e a E2; escrever a ESPEC (um teste por forma, tipo D = falha no HEAD, R = controle/legítimo verde
   no HEAD) com o comando e o veredito esperado por ator.
2. Escrever `test_iter32.py` (TestCalibracao + TestCA01..TestCA10) usando a skill de `CS_SKILL_DIR` (padrão: a raiz do
   projeto), repo temporário próprio, `HOME` em tempdir; CA-09 confere o disco (pula com motivo se diferenciar caixa).
3. Rodar no HEAD nos 2 Pythons e registrar: D vermelhos, R verdes, 0 ERROR; tempo de `pre-bash` medido (RNF-03).

## Invariants
- Só escreve em `campanhas/iter32/oraculo/`. Nenhum arquivo do produto muda.
- O oráculo decide pelo exit do hook (0 passa, 2 recusa), não pelo texto da mensagem.

## Scope IN / OUT
IN: ESPEC e testes do oráculo. OUT: produto, testes do produto, oráculos antigos.

## Arquivos permitidos
- `campanhas/iter32/oraculo/ESPEC.md`
- `campanhas/iter32/oraculo/test_iter32.py`

## AC
- No HEAD: todos os D vermelhos, todos os R verdes, 0 ERROR, nos 2 Pythons; uma linha da ESPEC por teste.

## DoD
- Tech-lead confere por snapshot que só os 2 arquivos mudaram e congela com `oracle freeze` (os 2 arquivos).

## Verificação
```bash
cd campanhas/iter32/oraculo && python3 -m unittest test_iter32 ; /usr/bin/python3 -m unittest test_iter32
```

## Handoff
