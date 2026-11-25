# 06 — Plano de execução (proposta para a E4 do /criar-feature)

Uma feature, versão **0.19.0**, duas fases com portão VERDE próprio (D-66). Abre depois do fechamento da iter30
(colisão de escopo: `bashscan.py`, `guard.py`, `hcore.py`, `migrations.json5`, `VERSION`…).

## Fase 1 — nomes + bug das skills humanas (B-99 + B-100)

| # | Task | Grupo | Arquivos principais |
|---|---|---|---|
| 01 | ORÁCULO da frente (agente separado) — CAs das duas fases; inclui sondas das 5 pontes do guard por nome antigo × novo × ator | — | `campanhas/<id>/oraculo/` |
| 02 | **Mapa único** (`rename-map`) + **tabela de sinônimos** no motor (pt↔en: binários, subcomandos, flags se decidido) | G1 | módulo novo no motor + `hcore.py` |
| 03 | Motor: parser pt com en aceito; as 5 pontes do guard consultam a tabela; mensagens/sugestões em pt | G1 (depois da 02) | `state.py`, `auto.py`, `guard.py`, `bashscan.py`, `session.py`, `views.py`, `brief.py`, `tree.py`, `engine.py`, `cmds.py`, `router.py`, `senha.py`, `selftest.py` |
| 04 | Instalador: bins novos, `cs-guarda.sh`, `merge_settings`/`replace.py` reconhecendo os dois nomes, `atalhos.mk` com alvos pt | G2 | `scripts/harness/install.py`, `cli.py`, `replace.py`, `templates/**` |
| 05 | Emissor + templates: 24 skills renomeadas (tupla+template+pasta), 5 removidas, status mostrando o comando de terminal (B-100), links adaptados por plataforma, `orquestrador.md`, `revisor` | G3 | `scripts/emit/**`, `assets/templates/**` |
| 06 | Demais scripts: `cs-memoria`, `HARNESS_BINS`, `reviewer→revisor` no derive, `--revisor`, refs/exam | G2 (depois da 04) | `scripts/{memory,stage,team,panel,probes,cslib,verify}/**` |
| 07 | Docs: seções da fase 1 + gerador do `docs/06` + regra D-65 declarada | — | `docs/**`, `references/**`, `SKILL.md`, `MODO-DE-USO.md` |
| 08 | Mudanças oficiais da fase 1 (pelo mapa): iter13, 15, 16, 18–24, 26–29, 10 | — | `campanhas/*/mudanca-oficial/` (founder aprova) |
| 09 | QA fase 1 (portão completo + D-35) | — | — |

## Fase 2 — pastas (B-98)

| # | Task | Grupo | Arquivos principais |
|---|---|---|---|
| 10 | **Mapa de zonas** num ponto só; `cslib/paths`, `store.sp`, `sp_path` e `hcore.state_paths` consomem; resolvedor camada→pasta dos fatos | G1 | `cslib/paths.py`, `facts/store.py`, `team/_shared_tmp/common.py`, `hcore.py` |
| 11 | Motor nas zonas: `TREE_PROTECTED`, `HUMAN_RECORDS`, `DEFAULT_CONFIG`, `attest`, `check_diff`, `tree_mode`, `_harness_script`, sessão, mandato | G1 (depois da 10) | `scripts/harness/engine/**` |
| 12 | Instalador nas zonas + `git check-ignore` + Makefile opt-in + hook do git recriado + `ROOT ../../..` | G2 | `scripts/harness/**` (fora engine) |
| 13 | Emissor nas zonas + fonte única em `.swarm/fonte/` + só plataformas em uso (com poda) + contexto aninhado em `projeto/contexto/` | G3 | `scripts/emit/**`, `assets/**` |
| 14 | Upgrade: kind `mover-para-zonas` (7 pontos), migração do `config.json5`, `INDEX_VERSION` da memória, preservados por nome lógico, poda das skills antigas pelo manifesto antigo | G2 (depois da 12) | `scripts/upgrade/**`, `references/migrations.json5` |
| 15 | Demais scripts nas zonas (scan, facts, team, probes, panel, verify, sanitize, stage, interview, memory) | G3 (depois da 13) | `scripts/**` |
| 16 | Docs da fase 2 + `VERSION` 0.19.0 + `docs/09` seção 0.19.0 + `evals/harness_scenarios.json` + `references/stages.json5` | — | docs, references, evals |
| 17 | Mudanças oficiais da fase 2 (pelo mapa) | — | `campanhas/*/mudanca-oficial/` |
| 18 | QA fase 2 (portão completo + D-35 + upgrade real de um alvo 0.17/0.18 com hook do git, Makefile e `.gitignore` .NET) | — | — |
| 19 | REVIEW (opus, isolado; atenção às 5 pontes, ao config sobrescrito e ao hook pendurado) | — | — |

Critério de parada proposto: oráculo da frente 100% verde nos 2 Pythons; oráculos do portão verdes depois das
mudanças oficiais; D-35 sem regressão; suítes verdes; 0 `def` removido; `grep` dos nomes e caminhos antigos no que é
emitido para o alvo = 0 (exceto a compatibilidade listada); upgrade real de um alvo existente preserva
`eventos.jsonl` byte a byte e registros humanos.

Tamanho: é a maior frente do projeto até agora (comparável à iter23 + iter28 juntas). As duas fases separadas
permitem parar entre elas com o produto consistente.
