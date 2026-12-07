# PORQUÊ — mudança oficial 01 do oráculo iter24: nomes em português da iter31 — binário `cs-estado` no alvo novo; `cs-state` só no alvo 0.12.1

Classe: **troca de nome pela tabela única** (iter31, fase 1, task 08-TASK-QA-FASE1). Gerada por oraculista separado,
sem ver a cópia do corretor; só trocas cobertas por `nomes.json5` / `01-MAPA-DE-RENOMEACAO.md`.

## Decisões

- **D-65** (produto em português; `bin/` e subcomandos em português, inglês aceito por baixo como compatibilidade não
  documentada; agente `reviewer` → `revisor`), **D-67** (flags em pt; item 6: agente `revisor`, `verified_by: reviewer`
  fica; item 8: upgrade reescreve e apaga `cs-guard.sh`/`cs-precommit` antigos, sem shims), **D-73/D-74** (jargão
  técnico fica em inglês; palavra comum vai a pt), **D-76** (uma mudança oficial por oráculo, só com as trocas da tabela
  única `nomes.json5` + mapa; teste que siga falhando depois da troca sai do patch e vira "possível regressão").
- Fase 1 apenas: caminhos dentro da `.swarm/` (`bin/`, `harness/`, `state/`, `memory/` …) NÃO mudam (mapa §6 = fase 2).

## Trocas (linha do congelado → antigo → novo → fonte)

| linha | antigo | novo | fonte |
|---|---|---|---|
| 45 (+2) | — | constantes `BIN = "cs-estado"` e `OLD_BIN = "cs-state"` (o binário que a skill 0.12.1 instala) | nomes.json5 `binarios` (cs-state) |
| 225 | fixture exige `.swarm/bin/cs-state` | exige `.swarm/bin/cs-estado` no alvo da skill sob teste; `cs-state` só no alvo da skill 0.12.1 | idem |
| 256, 257 | `sh|bash .swarm/bin/cs-state waive-verify|accept` (subagente, forma indireta) | `… .swarm/bin/cs-estado …` | `binarios` |
| 269, 270 | `.swarm/bin/cs-state board` (controle) | `.swarm/bin/cs-estado board` | `binarios` |
| 273, 274 | `.swarm/bin/cs-state waive-verify|accept` (caminho direto) | `.swarm/bin/cs-estado …` | `binarios` |
| 336 | `.swarm/bin/cs-state board` (controle CA-03) | `.swarm/bin/cs-estado board` | `binarios` |

## Testes afetados

- 19 falhas, todas pela fixture (`make_target`, :225 → "fixture: .swarm/bin/cs-state ausente no alvo"): `TestCA01` ×4,
  `TestCA02` ×3, `TestCA03` ×3, `TestCA04` ×3, `TestCA05` ×3, `TestCA06` ×3 — **NOME, CONFIRMADO**.
- O ato humano `waive-verify` e o `accept` seguem em inglês no comando executado: o guard consulta `atos_humanos` nos
  dois nomes (nomes.json5), então a recusa por forma indireta continua testada com a mesma força.
- `TestCA07` (hoje verde) fica igual: o alvo 0.12.1 tem `cs-state`, e o comando `bash .swarm/bin/cs-state waive-verify`
  do subagente continua tendo de ser recusado depois do upgrade.
- Nada de TRAVA, REMOCAO-B100 ou OUTRA.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- Subcomandos e flags EXECUTADOS pelo oráculo continuam em inglês onde estavam (o inglês segue aceito pela CLI:
  compatibilidade D-65), e assim seguem testados; só o nome do arquivo do binário/agente/skill e o texto emitido mudam.
- Ids de dado (`verified_by`, status, tipos, chaves JSON), `ESPEC.md`, `base.txt` e os caminhos da `.swarm/` ficam.

## Conferência

- Patch: `campanhas/iter24/oraculo/mudanca-oficial/01-iter31-nomes-pt.patch` (caminhos `a/` `b/`). Aplicar da raiz:
  `patch -p1 < campanhas/iter24/oraculo/mudanca-oficial/01-iter31-nomes-pt.patch`.
- Conferido numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_iter24.py`: b24c8e3672ad931d8ab7c8e0181ddbd4b23f20163bbc41b6b581d7bd46e61d25 → b396a2ad9f65d8e65db9c8d8722a00ad821f221956617bbe2d7e2a67f27de839
- Contagem de `def test_*` e de asserções igual antes e depois. `ESPEC.md` e `base.txt` não mudam.
- Ainda NÃO rodado contra a cópia (é do tech-lead, D-76); NÃO congelado (`campanha.py mudanca-oficial` só depois do
  founder).
