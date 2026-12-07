# PORQUÊ — mudança oficial 01 do oráculo iter22: nomes em português da iter31 — binário `cs-estado` no alvo novo; `cs-state` só no alvo 0.12.0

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
| 46 (+2) | — | constantes `BIN = "cs-estado"` e `OLD_BIN = "cs-state"` (o binário que a skill 0.12.0 instala) | nomes.json5 `binarios` (cs-state) |
| 204 | fixture exige `.swarm/bin/cs-state` | exige `.swarm/bin/cs-estado` no alvo da skill sob teste; `cs-state` só no alvo da skill 0.12.0 | idem |
| 225 | `"show" not in subs` (lista `{…}` do `--help`) | `"mostrar" not in subs` | nomes.json5 `subcomandos.cs-state.show` (a ajuda só mostra pt) |
| 237 | `.swarm/bin/cs-state show` | `.swarm/bin/cs-estado show` | `binarios` |
| 250, 256, 263 | `.swarm/bin/cs-state show|board` | `.swarm/bin/cs-estado show|board` | `binarios` |
| 269-271 | `.swarm/bin/cs-state close|start|new …` (mutações do subagente) | `.swarm/bin/cs-estado …` | `binarios` |
| 282 | `.swarm/bin/cs-state <sub>` (varredura CA-03) | `.swarm/bin/cs-estado <sub>` | `binarios` |
| 338 | `hook_before` no alvo 0.12.0: `.swarm/bin/cs-state show` | `.swarm/bin/%s` com `OLD_BIN` (mesmo texto de antes) | o alvo 0.12.0 tem só `cs-state` |
| 365 | alvo atualizado: `.swarm/bin/cs-state show` | `.swarm/bin/cs-estado show` | `binarios`; D-67 item 8 (upgrade não deixa shim) |

## Testes afetados

- 5 falhas pela fixture (`make_target`, :204 → "fixture: .swarm/bin/cs-state ausente no alvo"): `TestCA01` ×2,
  `TestCA02` ×2, `TestCA03.test_ca03_todo_subcomando_do_argparse_tem_regra_no_guard` — **NOME, CONFIRMADO**.
- `TestCA04.test_ca04_upgrade_de_alvo_0120_lista_0121_e_libera_show` — "cs-state show … → 127: .swarm/bin/cs-state:
  No such file or directory" (:365 → :237) — **NOME, CONFIRMADO** (o upgrade troca o binário por `cs-estado`).
- :225 (`"show"` na lista do `--help`) — **NOME, SUSPEITA** (atrás da fixture; a ajuda passa a listar `mostrar`).
- **Força da CA-03 preservada**: a varredura continua pegando TODO subcomando que o `--help` do motor instalado lista
  (≥ 40) e roda cada um pelo hook real; com a ajuda em pt, a varredura cobre os nomes pt (os que o usuário digita).
  `assert_unblocked` e a calibração ficam iguais.
- `test_ca04_alvo_0120_show_barrado_antes_controle` (hoje verde) segue com o binário `cs-state` do alvo 0.12.0 (`OLD_BIN`).
- Nada de TRAVA, REMOCAO-B100 ou OUTRA.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- Subcomandos e flags EXECUTADOS pelo oráculo continuam em inglês onde estavam (o inglês segue aceito pela CLI:
  compatibilidade D-65), e assim seguem testados; só o nome do arquivo do binário/agente/skill e o texto emitido mudam.
- Ids de dado (`verified_by`, status, tipos, chaves JSON), `ESPEC.md`, `base.txt` e os caminhos da `.swarm/` ficam.

## Conferência

- Patch: `campanhas/iter22/oraculo/mudanca-oficial/01-iter31-nomes-pt.patch` (caminhos `a/` `b/`). Aplicar da raiz:
  `patch -p1 < campanhas/iter22/oraculo/mudanca-oficial/01-iter31-nomes-pt.patch`.
- Conferido numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_iter22.py`: 47820c71a14fcbc50c2c44d7208086cb5ea9a0da21c1ea082c934c99e930e0f1 → e5bd6d1fca40ebba6d6d313d4b465102f486813d84cb14c2ddaf26e82cebb3f1
- Contagem de `def test_*` e de asserções igual antes e depois. `ESPEC.md` e `base.txt` não mudam.
- Ainda NÃO rodado contra a cópia (é do tech-lead, D-76); NÃO congelado (`campanha.py mudanca-oficial` só depois do
  founder).
