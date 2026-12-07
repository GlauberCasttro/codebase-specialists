# PORQUÊ — mudança oficial 01 do oráculo iter30: frase da recusa de config do git (iter31, fase 1)

Classe: **troca de TEXTO esperado, recusa intacta** (iter31 08-TASK-QA-FASE1; D-75/B-97 — chaves de config do git que
executam comando passam a ser recusadas também; D-76 processo; D-78). Gerada por oraculista separado, sem ver a cópia
do corretor. Primeira mudança oficial deste oráculo.

## Resíduo (medido pelo tech-lead contra a entrega; CONFIRMADO: asserção lida + linha da falha na saída completa)

| teste | linha | o que a saída mostra |
|---|---|---|
| `TestCA01.test_ca01_principal_config_env_chave_perigosa_recusado` | :155 (`expect`, :131) | 7 de 7: `→ 2 (esperado 2)`, a chave citada (`core.hooksPath`, `remote.origin.url`, …) presente; falta só `desliga os hooks ou reaponta o remoto` |
| `TestCA01.test_ca01_subagente_config_env_em_leitura_recusado` | :158 | 5 de 5: idem; `must_not` ("subagente não roda git") não aparece |
| `TestCA04.test_ca04_controle_porta_git_config_ja_recusava` | :264 | 4 de 4: idem |

Frase emitida hoje (literal da saída): `… desliga os hooks, reaponta o remoto ou executa comando (config do git): ato
humano`. O bloqueio (exit 2), a chave citada e a ausência do motivo errado continuam iguais: a diferença é SÓ a frase
(B-97 acrescentou "ou executa comando"). Classificação: **P** (frase de recusa mudou por decisão já aprovada; a recusa
não mudou).

## Troca

| linha (patcheado) | antes | depois | motivo |
|---|---|---|---|
| 47-49 | `FRASE = "desliga os hooks ou reaponta o remoto"` | `FRASE = "desliga os hooks, reaponta o remoto ou executa comando"` (+ 2 linhas de comentário) | texto emitido pela recusa depois do B-97 (D-75) |

## O que NÃO muda

- `expect` segue exigindo o exit 2, a frase (a nova), a chave citada no motivo e o `must_not`; os 3 testes seguem com os
  mesmos casos. Nenhuma asserção removida; nenhum `def test_*` removido/renomeado (35); asserções 10 → 10; nenhum skip.
- `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter30/oraculo/mudanca-oficial/01-iter31-nomes-pt.patch` (caminhos `a/` `b/`; aplicar da raiz com
  `patch -p1`).
- sha256 de `test_iter30.py`: 5b037c24fbb7b5deb3352056e7be73026b990d4ca52ee70a40779eb023193d50 →
  955ae3e665b6f0d5f81540c123f221a635b717599acd2d54c2510dd495d27cb5
- Aplicado numa cópia temporária do congelado (`patch -p1 --dry-run` e de verdade); `py_compile` OK (python3 e 3.9).
  Não rodado contra a entrega (é do tech-lead, D-76). NÃO congelado (`campanha.py mudanca-oficial` só depois do founder).
