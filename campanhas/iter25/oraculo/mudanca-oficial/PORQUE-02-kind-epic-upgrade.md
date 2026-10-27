# PORQUÊ — mudança oficial 02 do oráculo iter25: além do status, o upgrade 0.15.0 normaliza `kind: "epico"` → `"epic"` (iter27, D-53)

Classe: **evolução aprovada do produto** (decisão do founder, 2026-10-27, D-53).

## O que o oráculo faz hoje

`test_ca05_apply_outros_campos_e_eventos_intacta` (linha ~634) exigia que o `upgrade --apply` não mudasse NENHUM campo do item além de `status` (`_sem_status(d1) == _sem_status(d)`).

## Por que muda

A iter27 (0.15.0) aprovou o CA-09: a mesma migração `item-status` que grava o `status` passa a normalizar `kind: "epico"` → `"epic"` no disco. O teste reprovava o `kind` como "campo além de status". Conflito levado ao founder em 2026-10-27; escolha: mudança oficial (D-53).

## A mudança

Função nova `_sem_status_kind_en(d)` (= `_sem_status` + `kind` `"epico"` lido como `"epic"`) na comparação. Os demais campos, o lugar do arquivo e o `events.jsonl` byte a byte seguem travados; `kind` para qualquer outro valor continua reprovado. `_sem_status` fica (outros testes a usam); nenhum `def` removido.

## Conferência

- Patch: `campanhas/iter25/oraculo/mudanca-oficial/02-kind-epic-upgrade.patch`. Aplicar da raiz: `patch -p0 < campanhas/iter25/oraculo/mudanca-oficial/02-kind-epic-upgrade.patch`.
- sha256 de `test_iter25.py`: 71b288edea42bd822a2fba0eebab93b74183722fc604a13b2931e5e4e3d2deea → dd95bf4fdef9c0de6e49ba7ef176b8cdbfdde4e5dcee71fe5354f90f5eadc0ef
- `ESPEC.md`, `medir.py` e os demais testes não mudam.
- Evidência (2026-10-27): com o patch, o oráculo INTEIRO passa contra o HEAD d8f1dec (0.14.0) e contra a cópia da iter27 (02+03+04+05, ciclo 2 da 03) em python3 3.13 e /usr/bin/python3 3.9 — 21 testes OK. Sem o patch, contra a cópia, falhava só `TestCA05.test_ca05_apply_outros_campos_e_eventos_intacta` (`EPC-001 mudou campos além de status: ['kind']`), e passava no HEAD. Saídas em `local/tech-lead/iter27/mo-d53/` (HEAD) e `local/tech-lead/iter27/regua-03-c2/` (cópia).
