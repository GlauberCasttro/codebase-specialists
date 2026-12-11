# 01-TASK-ORACULO — Oráculo da árvore canônica (CA-01..CA-08)

id: 01-TASK-ORACULO
feature: iter35
tipo: ORACULO
grupo: —
agente: oraculista (agente separado; quem testa não constrói)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: —
status: PENDENTE
gate: PENDENTE

## Goal
ESPEC + testes em `campanhas/iter35/oraculo/` que provam os 8 CAs sobre alvos sintéticos em tempdir, pela CLI real (`cs.py`), com `CS_FABRICA_DIR` apontando para um tempdir (nunca o HOME real). Os testes FALHAM no HEAD. NÃO escrever código de produto; NÃO depender de detalhe interno além dos caminhos públicos.

## Contexto
CA-01..CA-08 do FEATURE.md; E2 F1–F10; árvore D-92.

## Subtasks
1. Escrever ESPEC.md (CA → classe de teste → comando).
2. Escrever test_iter35.py (TestCA01..TestCA08) sobre o fixture synth + CLI real.
3. Rodar no HEAD nos 2 Pythons e registrar o vermelho esperado (base).

## Invariants
- Testes isolados em tempdir; HOME real e alvo real intocados.
- CA-03 compara resultados do cs-memoria buscar, não implementação.

## Scope IN / OUT
IN: oráculo. OUT: produto.

## Arquivos permitidos
- `campanhas/iter35/oraculo/ESPEC.md`
- `campanhas/iter35/oraculo/test_iter35.py`

## AC
- Os 8 CAs têm teste; no HEAD falham pelo motivo do CA (não por erro de import).

## DoD
- Base registrada no Handoff (passou/total por CA, nos 2 Pythons); congelado pelo tech-lead (`oracle freeze`).

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=$PWD/../../.. python3 -m unittest test_iter35
```

## Handoff
