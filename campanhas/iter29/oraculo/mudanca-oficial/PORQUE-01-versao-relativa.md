# PORQUÊ — mudança oficial 01 do oráculo iter29: a entrada da 0.17.0 é ancorada pela versão, não por "a única" (iter30, D-71)

Classe: **defeito do oráculo exposto por evolução aprovada do produto** (decisão do founder, 2026-11-25, D-71; mesmo
caso da D-62 no oráculo da iter28).

## O que o oráculo faz hoje

`TestCA09.test_ca09_versao_e_uma_entrada_nova_no_catalogo` (linha ~1580) exige que o catálogo
`references/migrations.json5` tenha **UMA** entrada acima da 0.16.0 e que ela leve à `VERSION` atual. Isso só vale
enquanto a 0.17.0 for a última versão: o teste quebra em qualquer subida de versão, mesmo com a entrada da 0.17.0
intacta.

## Por que muda

A iter30 (0.18.0) aprovou o CA-08: uma entrada nova `to: "0.18.0"` no fim do catálogo. Com ela há 2 entradas acima da
0.16.0 (`0.17.0`, `0.18.0`) e o portão da iter30 falhou só neste teste (`2 != 1`), nos 2 Pythons, com os outros 14
oráculos, as 17 suítes do produto e o harness-dev verdes. Conflito levado ao founder em 2026-11-25; escolha: mudança
oficial (a), contra (b) exceção registrada e (c) pausar.

## A mudança

O teste deixa de exigir "a única entrada" e passa a exigir, sobre as entradas acima da 0.16.0:

- nenhuma versão repetida;
- **UMA** entrada `to: "0.17.0"`, e ela é a **primeira** acima da 0.16.0;
- a **última** entrada leva à `VERSION`; `version` do catálogo = `VERSION` (como antes);
- a entrada da 0.17.0 tem as ações `harness` e `emit` (como antes, agora lidas da entrada 0.17.0);
- o `run.json5` do alvo depois do upgrade grava a `VERSION` (como antes).

No HEAD (0.17.0) as asserções novas equivalem às antigas. Nenhuma asserção de comportamento sai; nenhum `def`
removido; os outros testes não mudam.

## Conferência

- Patch: `campanhas/iter29/oraculo/mudanca-oficial/01-versao-relativa.patch`. Aplicar da raiz:
  `patch -p0 < campanhas/iter29/oraculo/mudanca-oficial/01-versao-relativa.patch`.
- sha256 de `test_iter29.py`: 33f151bccc9dd147f018b4f3b82564891fd8608beb683bbf57f14d3045fc3878 →
  bb1887e2cfdbb7d4f987b2be09311d9c8318c0c54a3416f0a1d328744cea81dc
- `ESPEC.md` e `base.txt` não mudam.
- Evidência: `local/tech-lead/iter30/05-TASK-QA/mudanca-iter29/evidencia.txt` (oráculo INTEIRO, 62 testes, OK contra
  o HEAD 95e1522 e contra a cópia do portão da iter30, em python3 e /usr/bin/python3; sonda: VERSION 0.19.0 sem
  entrada no catálogo continua reprovada).
