# PORQUÊ — mudança oficial 3 do oráculo iter19: o upgrade 0.15.0 normaliza `kind: "epico"` → `"epic"` (iter27, D-53)

Classe: **evolução aprovada do produto** (decisão do founder, 2026-10-27, D-53).

## O que o oráculo faz hoje

`test_ca05_apply_converte_estado_para_json_ingles` (linha ~895) exigia, para cada entidade convertida pelo `upgrade --apply`, a tupla `(id, title, kind)` IGUAL à de antes do apply — com o `kind: "epico"` do disco antigo preservado.

## Por que muda

A iter27 (0.15.0) aprovou o CA-09: o upgrade passa o disco de `kind: "epico"` para `"epic"` (migração `item-status`), e o CA-08: o motor guarda `kind: "epic"` em memória. O teste passou a reprovar exatamente o que o CA-09 manda fazer. Conflito levado ao founder em 2026-10-27; escolha: mudança oficial (D-53).

## A mudança

Função nova `_kind_en(k)` (devolve `"epic"` para `"epico"`, o resto igual) e a comparação da tupla passa por ela dos dois lados. `id`, `title`, a ordem das chaves, os critérios e o JSON estrito seguem travados; um `kind` que mudasse para qualquer outro valor continua reprovado. Nenhuma asserção sai; nenhum `def` removido.

## Conferência

- Patch: `campanhas/iter19/oraculo/mudanca-oficial/oraculo-iter19-mo3-kind-epic-upgrade.patch`. Aplicar da raiz: `patch -p0 < campanhas/iter19/oraculo/mudanca-oficial/oraculo-iter19-mo3-kind-epic-upgrade.patch`.
- sha256 de `test_iter19.py`: 5eb5c5a49005f597fe5a66c839f27b38cecb1d4c4a43768b527d334fe8c7daba → 604093255d9f44c8d3378559077e24338bda4f77c5dcb2dd3b7edbf0d8d90252
- `ESPEC.md`, `medir.py` e os demais testes não mudam.
- Evidência (2026-10-27): com o patch, o oráculo INTEIRO passa contra o HEAD d8f1dec (0.14.0) e contra a cópia da iter27 (02+03+04+05, ciclo 2 da 03) em python3 3.13 e /usr/bin/python3 3.9 — 39 testes OK. Sem o patch, contra a cópia, falhava só `TestCA05.test_ca05_apply_converte_estado_para_json_ingles` (`('EPC-001', 'Cobrança', 'epic') != ('EPC-001', 'Cobrança', 'epico')`), e passava no HEAD. Saídas em `local/tech-lead/iter27/mo-d53/` (HEAD) e `local/tech-lead/iter27/regua-03-c2/` (cópia).
