# PORQUÊ — mudança oficial 03 do oráculo iter25: nomes em português da iter31 — gate `revisor` no `review`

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
| 389 | `review … "--by", "reviewer"` | `"--by", "revisor"` | nomes.json5 `agentes` (reviewer → revisor); mapa §5; D-67 item 6 |

## Testes afetados

- 5 falhas pela mesma linha (`run_m2`, :389): "cs-state review SPR-001/01 --by reviewer … → 1 / RECUSADO: 'reviewer'
  não é agente gate em team.json5 (gates: revisor)": `TestCA02` ×3, `TestCA03.test_ca03_close_de_task_aceita_fechada`,
  `TestCA04.test_ca04_controle_sem_edicao_valida` — **NOME, CONFIRMADO**.
- `verified_by: reviewer` (dado) não é tocado pelo oráculo.
- Nada de TRAVA, REMOCAO-B100 ou OUTRA.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- Subcomandos e flags EXECUTADOS pelo oráculo continuam em inglês onde estavam (o inglês segue aceito pela CLI:
  compatibilidade D-65), e assim seguem testados; só o nome do arquivo do binário/agente/skill e o texto emitido mudam.
- Ids de dado (`verified_by`, status, tipos, chaves JSON), `ESPEC.md`, `base.txt` e os caminhos da `.swarm/` ficam.

## Conferência

- Patch: `campanhas/iter25/oraculo/mudanca-oficial/03-iter31-nomes-pt.patch` (caminhos `a/` `b/`). Aplicar da raiz:
  `patch -p1 < campanhas/iter25/oraculo/mudanca-oficial/03-iter31-nomes-pt.patch`.
- Conferido numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_iter25.py`: dd95bf4fdef9c0de6e49ba7ef176b8cdbfdde4e5dcee71fe5354f90f5eadc0ef → 5bbc9f0c6dd5c3cf161382db3cb711d4c3b5324486a77aa3755b729491331e04
- Contagem de `def test_*` e de asserções igual antes e depois. `ESPEC.md` e `base.txt` não mudam.
- Ainda NÃO rodado contra a cópia (é do tech-lead, D-76); NÃO congelado (`campanha.py mudanca-oficial` só depois do
  founder).
