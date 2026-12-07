# PORQUÊ — mudança oficial 04 do oráculo iter21: nomes em português da iter31 — pre-commit `cs-pre-commit`, skill `registrar-licao` e `cs-memoria` no texto emitido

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
| 460 | `endswith("cs-precommit")` | `endswith("cs-pre-commit")` | nomes.json5 `binarios`; mapa §2, §5 |
| 461 | mensagem `… ligado ao cs-precommit` | `… ligado ao cs-pre-commit` | idem |
| 624 | `"cs-mem search"` (gatilho no bloco gerado do caderno) | `"cs-memoria buscar"` | nomes.json5 `binarios` (cs-mem) + `subcomandos.cs-mem.search` |
| 1141 | `.claude/skills/correct/SKILL.md` | `.claude/skills/registrar-licao/SKILL.md` | nomes.json5 `skills` (correct); mapa §1 |
| 1142 | mensagem `o /correct gerado` | `o /registrar-licao gerado` | idem |
| 1248 | `.claude/skills/correct/SKILL.md` | `.claude/skills/registrar-licao/SKILL.md` | nomes.json5 `skills` (correct); mapa §1 |
| 1250 | `body.find("cs-mem correct")` | `body.find("cs-memoria registrar-licao")` | nomes.json5 `binarios` + `subcomandos.cs-mem.correct` |
| 1252 | mensagem `o /correct pede` | `o /registrar-licao pede` | nomes.json5 `skills` |
| 1253 | mensagem `ANTES do \`cs-mem correct\`` | `ANTES do \`cs-memoria registrar-licao\`` | idem :1250 |
| 1269 | docstring `O comando \`cs-mem check\`` | `O comando \`cs-memoria conferir\`` | nomes.json5 `binarios` + `subcomandos.cs-mem.check` |
| 1273 | regex `(?:\.swarm/bin/)?cs-mem check…` (comando citado no cartão e no brief) | `(?:\.swarm/bin/)?cs-memoria conferir…` | idem; a pasta `.swarm/bin/` fica (fase 2) |
| 1322 | mensagem `mandam rodar cs-mem check` | `mandam rodar cs-memoria conferir` | idem |

## Testes afetados

- 61 falhas da cópia, todas pela mesma linha (`build_target`, :460-461 → "pre-commit não ficou ligado ao
  cs-precommit"): TestM1 ×5, M2 ×6, M3 ×1, M4 ×7, M5 ×3, M6 ×1, M7 ×5, M8CartaoClaude ×1, M9 ×5, M10 ×7, M11 ×3, M12 ×5,
  M13CheckDocumentado ×2, M14 ×6, M15 ×3 — **NOME, CONFIRMADO** (asserção lida + linha da falha na saída).
- Atrás do setUp (sem linha de falha que prove; **NOME, SUSPEITA**): `TestM1CadernoGerado.test_m1_secoes_do_bloco`
  (:624), `TestM11QuemErrou.test_m11_correct_skill_pergunta_quem_errou` (:1141), `TestM12Refinamento.
  test_m12_correct_mostra_e_confirma_antes_de_gravar` (:1248-1253), `TestM13CheckDocumentado` ×2 (:1273, regex do
  comando documentado; o comando achado continua EXECUTADO e tem de devolver a lição).
- Ficam sem troca (verificado): `MARK_RE` e o token do marcador (`cs-mem…` casa também `cs-memoria…`); o agente
  `reviewer` do `team.json5` ESCRITO pela própria fixture (:168, dado da fixture, não emitido); `--fault brief|agent`,
  `--supersedes` (fora da tabela); `"validate"` na saída do hook (:858; a iter19 CA05, que passa, prova que o hook
  ainda imprime `validate`); `prova_real.py` (medição real, não roda no oráculo; cita `cs-state`/`cs-mem` em
  permissões — fica para a fase de quem o rodar).
- Nada de TRAVA, REMOCAO-B100 ou OUTRA.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- Subcomandos e flags EXECUTADOS pelo oráculo continuam em inglês onde estavam (o inglês segue aceito pela CLI:
  compatibilidade D-65), e assim seguem testados; só o nome do arquivo do binário/agente/skill e o texto emitido mudam.
- Ids de dado (`verified_by`, status, tipos, chaves JSON), `ESPEC.md`, `base.txt` e os caminhos da `.swarm/` ficam.

## Conferência

- Patch: `campanhas/iter21/oraculo/mudanca-oficial/04-iter31-nomes-pt.patch` (caminhos `a/` `b/`). Aplicar da raiz:
  `patch -p1 < campanhas/iter21/oraculo/mudanca-oficial/04-iter31-nomes-pt.patch`.
- Conferido numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_iter21.py`: 9d83fb70ad13386befbe0d23d7bf6b6cbcaf7e09006979d661849943c079ffbb → 34caea85b6796698c5cbee9ae19cc28adde9c9cafb898fbb4a3318b287aba2b4
- Contagem de `def test_*` e de asserções igual antes e depois. `ESPEC.md` e `base.txt` não mudam.
- Ainda NÃO rodado contra a cópia (é do tech-lead, D-76); NÃO congelado (`campanha.py mudanca-oficial` só depois do
  founder).

## 2ª rodada (D-78)

Resíduo medido pelo tech-lead (1 teste): `TestM6UpgradeDe0101.test_m6_upgrade_gera_caderno_de_licao_existente_e_commita`
— `build_target` (:461) → "pre-commit não ficou ligado ao cs-pre-commit" ao montar o alvo ANTIGO
(`template("old")`, skill 0.10.1). **P** (CONFIRMADO: asserção :460-461 lida + linha da falha na saída completa): a
0.10.1 instala `cs-precommit`; o patch da 1ª rodada passou a exigir o nome novo também nela.

| linha (patcheado) | antes (1ª rodada) | depois | motivo |
|---|---|---|---|
| 460-462 | `endswith("cs-pre-commit")` sempre; mensagem fixa | `hook_name = "cs-pre-commit" if skill == SKILL else "cs-precommit"`; `endswith(hook_name)`; mensagem com `hook_name` | P — nome que cada versão instala |

O agente gate da fixture desta campanha é declarado no próprio oráculo (`reviewer`, :168) e não muda. Conferido nesta
rodada: com a skill do HEAD como `CS_SKILL_DIR` e a 0.10.1 por `git archive 97a1718`, `template("old")` monta o alvo
antigo com o hook ligado. Não rodado contra a entrega (é do tech-lead).

- Nenhum `def test_*` removido/renomeado (65); asserções 170 → 170; nenhum skip novo.
- sha256 de `test_iter21.py` (congelado → patch completo desta rodada):
  9d83fb70ad13386befbe0d23d7bf6b6cbcaf7e09006979d661849943c079ffbb →
  0aed347a1dd2f3005bb4e91f2acf81dc3b4cf1dbb7a929dfe3d0919f38cdbe8a
- Patch regenerado a partir do congelado ORIGINAL; `patch -p1 --dry-run` e aplicação limpos; `py_compile` OK (python3 e
  3.9).
