# 01-TASK-ORACULO — Oráculo da árvore canônica (CA-01..CA-09)

id: 01-TASK-ORACULO
feature: iter35
tipo: ORACULO
grupo: —
agente: oraculista (agente separado; quem testa não constrói)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: —
status: DONE
gate: PASS

## Goal
ESPEC + testes em `campanhas/iter35/oraculo/` que provam os 9 CAs (CA-09: conferência do instalado × package_validar e varredura de nomes internos, sobre árvores sintéticas de pacote) sobre alvos sintéticos em tempdir, pela CLI real (`cs.py`), com `CS_FABRICA_DIR` apontando para um tempdir (nunca o HOME real). Os testes FALHAM no HEAD. NÃO escrever código de produto; NÃO depender de detalhe interno além dos caminhos públicos.

## Contexto
CA-01..CA-09 do FEATURE.md; E2 F1–F10; árvore D-92.

## Subtasks
1. Escrever ESPEC.md (CA → classe de teste → comando).
2. Escrever test_iter35.py (TestCA01..TestCA09) sobre o fixture synth + CLI real.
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
- Os 9 CAs têm teste; no HEAD falham pelo motivo do CA (não por erro de import).

## DoD
- Base registrada no Handoff (passou/total por CA, nos 2 Pythons); congelado pelo tech-lead (`oracle freeze`).

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=$PWD/../../.. python3 -m unittest test_iter35
```

## Handoff
- Executores: 2 oraculistas separados (general-purpose · opus), contratados por `rh.py ficha` (ficha-01a: oráculo novo; ficha-01b: mudanças oficiais dos oráculos antigos, D-102). Nenhum vê a cópia do corretor.
- Arquivos: `campanhas/iter35/oraculo/ESPEC.md`, `campanhas/iter35/oraculo/test_iter35.py` (44 testes: TestCalibracao + TestCA01..TestCA09; CLI real em subprocesso; `CS_FABRICA_DIR` e `HOME` em tempdir). Rascunhos fora do congelamento: `campanhas/iter35/oraculo/antigos/` (INVENTARIO + 8 patches/PORQUE: iter10, 15, 16, 19, 21, 27, 31, 33; iter11 sem patch).
- Base no HEAD 027af0b (rodada pelo tech-lead, `local/tech-lead/iter35/oraculo-base-{py3,usr}.out`): python3 3.13 → Ran 44, FAILED failures=27, errors=0 (123 s); /usr/bin/python3 3.9.6 → Ran 44, failures=27, errors=0 (262 s). Falhas por CA: CA01 3, CA02 4, CA03 1, CA04 5, CA05 2, CA06 2, CA07 4, CA08 4, CA09 2; calibração 3/3 verde. HOME real intocado (`~/.codebase-specialists` ausente).
- Escopo por snapshot (`vivo-pre-oraculo.json`): só os 2 arquivos + `antigos/`; privacidade 0 achados.
- Congelado: `oracle freeze` 5d1fd2adfc0a (ESPEC.md + test_iter35.py); `oracle verify` intacto.
- Interpretações aceitas pelo tech-lead: `CS_FABRICA_DIR` = pai das pastas `<basename real>-<hash>` (mesmo contrato dos patches antigos); `.swarm/.gitignore` tolerado; CA-05 aceita verify exit 0/1 com os gates verdes do HEAD; veredito curto conferido por texto.
- Limites: CA-02 não cobre etapas/cartões/roteiros/evidências/spotcheck/team-derivation; CA-09 monta o pacote com a lista do package.sh (não roda o package.sh); 3.9 acima da meta de tempo (262 s).

