# PORQUÊ — mudança oficial 04 do oráculo iter19: nomes em português da iter31 — pre-commit ligado ao `cs-pre-commit` e gate `revisor`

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
| 368 | `endswith("cs-precommit")` | `endswith("cs-pre-commit")` | nomes.json5 `binarios` (cs-precommit); mapa §2, §5 |
| 369 | mensagem `… ligado ao cs-precommit` | `… ligado ao cs-pre-commit` | idem |
| 396 | `review … "--by", "reviewer"` | `"--by", "revisor"` | nomes.json5 `agentes` (reviewer); mapa §5; D-67 item 6 |

## Testes afetados

- 12 falhas da cópia, todas pela mesma linha (`make_target`, :368-369 → "pre-commit não ficou ligado ao cs-precommit"):
  `TestCA01.setUpClass`, `TestCA02.setUpClass`, `TestCA04.setUpClass` (ERROR) e `TestCA03` ×6, `TestCA06` ×3
  (`catalogo_e_config_continuam_json5`, `eventos_continuam_jsonl_canonico`, `memoria_e_mandato_novos_continuam`) —
  **NOME, CONFIRMADO** (asserção :368 lida + linha da falha na saída; o hook do git agora aponta `cs-pre-commit`).
- :396 (`pipeline`, chamado pelo `populate` de CA01–CA04/CA06) — **NOME, SUSPEITA**: escondida atrás do setUp; a
  mesma chamada falha na iter25 com "'reviewer' não é agente gate em team.json5 (gates: revisor)" (fixture do emit
  é a mesma).
- Nada de TRAVA, REMOCAO-B100 ou OUTRA.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- Subcomandos e flags EXECUTADOS pelo oráculo continuam em inglês onde estavam (o inglês segue aceito pela CLI:
  compatibilidade D-65), e assim seguem testados; só o nome do arquivo do binário/agente/skill e o texto emitido mudam.
- Ids de dado (`verified_by`, status, tipos, chaves JSON), `ESPEC.md`, `base.txt` e os caminhos da `.swarm/` ficam.

## Conferência

- Patch: `campanhas/iter19/oraculo/mudanca-oficial/04-iter31-nomes-pt.patch` (caminhos `a/` `b/`). Aplicar da raiz:
  `patch -p1 < campanhas/iter19/oraculo/mudanca-oficial/04-iter31-nomes-pt.patch`.
- Conferido numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_iter19.py`: 604093255d9f44c8d3378559077e24338bda4f77c5dcb2dd3b7edbf0d8d90252 → af6df37c2414cd653346f8c52bc75cf05844f03ab1e37475bd2884fd1bb7c974
- Contagem de `def test_*` e de asserções igual antes e depois. `ESPEC.md` e `base.txt` não mudam.
- Ainda NÃO rodado contra a cópia (é do tech-lead, D-76); NÃO congelado (`campanha.py mudanca-oficial` só depois do
  founder).

## 2ª rodada (D-78)

Medição do tech-lead (patch da 1ª rodada aplicado num worktree do HEAD, rodado contra a entrega): 5 resíduos, todos
pela mesma causa — `TestCA05.setUpClass` (ERROR), `TestCA02.test_ca02_le_chaves_pt_e_grava_em_ingles`,
`TestCA02.test_ca02_le_chaves_pt_brief_continua`, `TestCA06.test_ca06_upgrade_logs_jsonl_continuam_iguais`,
`TestCA06.test_ca06_upgrade_config_memoria_mandato_continuam`: `make_target` → "pre-commit não ficou ligado ao
cs-pre-commit" no alvo ANTIGO (`template("old")`, skill 0.10.1 real). **P** (defeito do patch da 1ª rodada,
CONFIRMADO: asserção :368 lida + a linha da falha na saída completa): a 0.10.1 instala `cs-precommit`; o nome novo só
vale no alvo gerado pela skill sob teste. O mesmo vale para o agente gate do `review` do `populate`: a fixture do emit
da 0.10.1 declara `reviewer` (conferido no `git show 97a1718:scripts/emit/tests/fixture.py`).

| linha (patcheado) | antes (1ª rodada) | depois | motivo |
|---|---|---|---|
| 368-370 | `endswith("cs-pre-commit")` sempre; mensagem fixa | `hook_name = "cs-pre-commit" if skill == SKILL else "cs-precommit"`; `endswith(hook_name)`; mensagem com `hook_name` | P — nome que cada versão instala |
| 390, 397 | `pipeline(...)` com `"--by", "revisor"` fixo | parâmetro `revisor="revisor"` (padrão = nome novo) passado ao `--by` | P |
| 405, 420, 429, 432 | `populate(root)` chama `pipeline` sem gate | `populate(root, revisor="revisor")` repassa a `pipeline` | P |
| 479 | `populate(d)` | `populate(d, revisor="revisor" if which == "new" else "reviewer")` | P — agente gate da versão do alvo |

Alvo novo (skill sob teste) continua exigindo `cs-pre-commit` e `revisor` com a mesma força; só o alvo 0.10.1 deixa de
exigir o nome que ele nunca teve. Conferido nesta rodada: com a skill do HEAD como `CS_SKILL_DIR` e a 0.10.1 extraída por
`git archive 97a1718`, `template("old")` do arquivo patcheado monta o alvo antigo e o povoa até o fim (pre-commit
ligado ao `cs-precommit`, `review --by reviewer` aceito, validate verde). Não rodado contra a entrega (é do tech-lead).

- Nenhum `def test_*` removido/renomeado (41); asserções 183 → 183; nenhum skip novo.
- sha256 de `test_iter19.py` (congelado → patch completo desta rodada, que substitui o da 1ª):
  604093255d9f44c8d3378559077e24338bda4f77c5dcb2dd3b7edbf0d8d90252 →
  508eb112ee0f8d0128fd2f7e0c74764f7552f8f00e7fae5846d1bfe0796300d8
- O patch foi regenerado a partir do congelado ORIGINAL (1ª rodada + correções); `patch -p1 --dry-run` e aplicação
  limpos numa cópia temporária; `py_compile` OK em `python3` e `/usr/bin/python3` (3.9).
