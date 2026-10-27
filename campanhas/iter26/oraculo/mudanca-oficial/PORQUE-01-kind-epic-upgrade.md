# PORQUÊ — mudança oficial 01 do oráculo iter26: o `show` do épico antigo passa a dizer `tipo: epic` (iter27, D-53)

Classe: **evolução aprovada do produto** (decisão do founder, 2026-10-27, D-53).

## O que o oráculo faz hoje

`test_ca02_controle_arquivo_antigo_epico_continua_lido` (linha ~633) exigia a saída de `cs-state show <épico>` IDÊNTICA antes e depois do upgrade de um alvo 0.13.1 com `kind: "epico"` no disco. O próprio teste já aceitava `epico` ou `epic` no disco.

## Por que muda

A iter27 (0.15.0) aprovou o CA-08 (o motor guarda `kind: "epic"` em memória) e o CA-09 (o upgrade normaliza o disco). O `show` imprime o `kind` em memória (`- tipo: epic`), então a linha muda. Conflito levado ao founder em 2026-10-27; escolha: mudança oficial (D-53).

## A mudança

Função nova `_shown_kind_en(r)` (= `_shown` + a linha `- tipo: epico` lida como `- tipo: epic`) só na comparação do `show`. O `board`, o resto da saída do `show` e o `validate --strict` seguem travados. Nenhuma asserção sai; nenhum `def` removido.

## Conferência

- Patch: `campanhas/iter26/oraculo/mudanca-oficial/01-kind-epic-upgrade.patch`. Aplicar da raiz: `patch -p0 < campanhas/iter26/oraculo/mudanca-oficial/01-kind-epic-upgrade.patch`.
- sha256 de `test_iter26.py`: af64c9ac2f87936308ccac836df99771f602ca20ab22c34751798fa54ce12b26 → 46c05a35a359a57af2a0aa0d0605760c08b313f245a7911bc6b13157227f2ec9
- `ESPEC.md`, `medir.py` e os demais testes não mudam.
- Evidência (2026-10-27): com o patch, o oráculo INTEIRO passa contra o HEAD d8f1dec (0.14.0) e contra a cópia da iter27 (02+03+04+05, ciclo 2 da 03) em python3 3.13 e /usr/bin/python3 3.9 — 51 testes OK. Sem o patch, contra a cópia, falhava só `TestCA02.test_ca02_controle_arquivo_antigo_epico_continua_lido` (`- tipo: epic` ≠ `- tipo: epico` na saída do `show`), e passava no HEAD. Saídas em `local/tech-lead/iter27/mo-d53/` (HEAD) e `local/tech-lead/iter27/regua-03-c2/` (cópia).
