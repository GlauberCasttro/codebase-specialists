# PORQUÊ — mudança oficial 01 do oráculo iter28: a entrada da 0.16.0 é ancorada pela versão, não por "a única" (iter29, D-62)

Classe: **defeito do oráculo exposto por evolução aprovada do produto** (decisão do founder, 2026-11-18, D-62).

## O que o oráculo faz hoje

`TestCA07.test_ca07_versao_e_uma_entrada_nova_no_catalogo` (linha ~1305) exigia que o catálogo
`references/migrations.json5` tivesse **UMA** entrada acima da 0.15.0 e que ela levasse à `VERSION` atual. Isso só é
verdade enquanto a 0.16.0 for a última versão: o teste quebra em qualquer subida de versão, mesmo com a entrada da
0.16.0 intacta.

## Por que muda

A iter29 (0.17.0) aprovou o CA-09: uma entrada nova `to: "0.17.0"` no fim do catálogo. Com ela há 2 entradas acima da
0.15.0 (`0.16.0`, `0.17.0`) e o teste falha com `2 != 1`, embora nada da 0.16.0 tenha mudado. O D-35 antecipado da
07-TASK-VERSAO (`local/tech-lead/iter29/regua-07/d35.txt`) mostrou que esta é a ÚNICA diferença HEAD × cópia nos 15
oráculos antigos. É o mesmo defeito que a D-60 corrigiu em `scripts/upgrade/tests/test_iter28_upgrade.py`. Conflito
levado ao founder em 2026-11-18; escolha: mudança oficial (D-62), contra (b) exceção registrada e (c) pausar.

## A mudança

O teste deixa de exigir "a única entrada" e passa a exigir, sobre as entradas acima da 0.15.0:

- nenhuma versão repetida;
- **UMA** entrada `to: "0.16.0"`, e ela é a **primeira** acima da 0.15.0 (nenhuma versão intermediária);
- a **última** entrada leva à `VERSION`; `version` do catálogo = `VERSION` (como antes);
- a entrada da 0.16.0 tem as ações `harness`, `item-status` e `emit` (como antes, agora lidas da entrada 0.16.0);
- o `run.json5` do alvo depois do upgrade grava a `VERSION` (como antes).

No HEAD (0.16.0) as asserções novas equivalem às antigas: a única entrada é a 0.16.0, que é a primeira e a última.
Nenhuma asserção de comportamento sai; nenhum `def` removido; os outros 47 testes não mudam.

## Conferência

- Patch: `campanhas/iter28/oraculo/mudanca-oficial/01-versao-relativa.patch`. Aplicar da raiz:
  `patch -p0 < campanhas/iter28/oraculo/mudanca-oficial/01-versao-relativa.patch`.
- sha256 de `test_iter28.py`: 1c8552f7a0cae2aa901539e982e1bbd92d3c7cfbee42272da32a3ddb2eabb709 →
  b0d938ac163539861672c2c885b318281b4a74353639776b6e527fbb0df7bbbe
- `ESPEC.md` e `base.txt` não mudam.
- Evidência: ver `local/tech-lead/iter29/mo-iter28/evidencia.txt` (oráculo INTEIRO contra o HEAD 2e7de6d e contra a
  cópia da iter29, em python3 e /usr/bin/python3) e `sonda.txt` (o teste novo continua reprovando VERSION sem entrada
  no catálogo).
