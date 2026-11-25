# 01 — Mapa de renomeação (proposta para aprovação na E2)

Fonte da verdade da troca mecânica (D-66 item 2): este mapa vira um arquivo de dados único (`rename-map.json5`,
nome a decidir) consumido pelo script que reescreve o código, pelo upgrade dos alvos e pelas mudanças oficiais dos
oráculos. **Fase 1** = nomes (B-99 + B-100). **Fase 2** = pastas (B-98).

Regras (D-65, D-69): português; **ações com verbo + objeto, consultas só com o substantivo** (sem `ver-` no início: `quadro-de-trabalho`, `status-…`, `relatorio-…`); ASCII sem acento, sem subpasta de skill. Dados internos (chaves JSON,
status `TODO/ACTIVE`, tipos `US/BUG/FIX/CHORE`, ids de guarda como `reviewer_is_gate`, `verified_by: reviewer`) **não
mudam**. O motor continua aceitando o nome antigo por baixo, sem documentar.

Legenda: ✅ decidido (D-65/D-66) · ⚠️ proposta deste inventário, precisa do ok · ❓ decisão aberta (ver 05).

## 1. Skills emitidas (fase 1) — fonte: `scripts/emit/platforms.py:111-189` + `assets/templates/`

| Hoje | Novo | Template hoje → novo | Plataformas | |
|---|---|---|---|---|
| save-session | salvar-sessao | session-save.md → salvar-sessao.md | só Claude | ✅ |
| load-session | carregar-sessao | session-load.md → carregar-sessao.md | só Claude | ✅ |
| correct | registrar-licao | correct.md → registrar-licao.md | só Claude | ✅ |
| plan-sprint | planejar-sprint | plan-sprint.md → planejar-sprint.md | só Claude | ✅ |
| feature-autonoma | iniciar-feature-autonoma | feature-autonoma.md → iniciar-feature-autonoma.md | só Claude | ✅ |
| board | quadro-de-trabalho | state/board.md → state/quadro-de-trabalho.md | 4 | ✅ |
| new-epic / new-sprint / new-feature | criar-epico / criar-sprint / criar-feature | state/new-*.md → state/criar-*.md | 4 | ✅ |
| new-story / new-task | criar-historia / criar-tarefa | idem | 4 | ✅ |
| close-epic / close-feature / close-sprint | fechar-epico / fechar-feature / fechar-sprint | state/close-*.md → state/fechar-*.md | 4 | ✅ |
| close-story / close-task | fechar-historia / fechar-tarefa | idem | 4 | ✅ |
| move | mover-item-do-quadro | state/move.md → state/mover-item-do-quadro.md | 4 | ✅ |
| reopen | reabrir-item | state/reopen.md → state/reabrir-item.md | 4 | ✅ |
| park | pausar-feature | state/park.md → state/pausar-feature.md | 4 | ✅ |
| auto-status | status-feature-autonoma | state/auto-status.md → … | 4 | ✅ |
| auto-plan | planejar-feature-autonoma | state/auto-plan.md → … | 4 | ✅ |
| auto-tick | avancar-feature-autonoma | state/auto-tick.md → … | 4 | ✅ |
| auto-report | relatorio-feature-autonoma | state/auto-report.md → … | 4 | ✅ |
| auto-approve / auto-amend / auto-resolve / auto-stop / auto-abort | **saem** (B-100) | 5 templates apagados | — | ✅ |
| `<agente>-playbooks` | seguir-roteiros-do-`<agente>` | playbooks-skill.md → seguir-roteiros.md | só Claude | ✅ |

Total: 29 → **24 skills fixas + 1 por agente**. A chave da tupla em `platforms.py` = nome do template = nome da pasta
(o validador exige `name == dirname`, `scripts/emit/validate.py`): renomear é movimento triplo no mesmo commit.

## 2. Comandos do motor (`bin/`) (fase 1 + pasta na fase 2)

| Hoje (`.swarm/bin/`) | Novo (`.swarm/motor/comandos/`) | Executa | |
|---|---|---|---|
| cs-state | cs-estado | motor/harness/state.py | ✅ |
| cs-mem | cs-memoria | motor/harness/mem.py | ✅ |
| cs-session | cs-sessao | motor/harness/session.py | ✅ |
| cs-route | cs-rota | motor/harness/router.py | ✅ |
| cs-auto | cs-autonomo | motor/harness/auto.py | ✅ |
| cs-precommit | cs-pre-commit | motor/harness/validate.py + guard.py | ✅ |

Os módulos `.py` do motor **mantêm o nome de arquivo** ⚠️ (14 oráculos os chamam por caminho; mudar o nome só aumenta
a mudança oficial sem ganho para quem usa — o usuário digita o comando, não o módulo).

## 3. Subcomandos ⚠️ (inglês continua aceito por baixo; ajuda e mensagens só em português)

### cs-estado (49 de 1º nível; `scripts/harness/engine/state.py:46-293`)
| en | pt | en | pt | en | pt |
|---|---|---|---|---|---|
| init | inicializar | new | criar | start | iniciar |
| plan | planejar | move | mover | park | pausar |
| close | fechar | reopen | reabrir | promote | promover |
| find | buscar | show | mostrar | tree | arvore |
| check | conferir | migrate | migrar | board | quadro |
| next | proximo | why | porque | status | status |
| validate | validar | version | versao | ask | perguntar |
| consult | consultar | dispatch | despachar | ready | preparar |
| submit | entregar | return | devolver | verify | verificar |
| review | revisar | accept | aceitar | reject | rejeitar |
| retry | repetir | escalate | escalar | block | bloquear |
| reroute | redirecionar | abstain | abster | delegate | delegar |
| amend | emendar | brief | instruir | drop | descartar |
| reverify | reverificar | **waive-verify** | **dispensar-verificacao** (ato humano) | **legacy-ack** | **reconhecer-legado** (ato humano) |
| session | sessao | autonomy | autonomia | add / epic / feature / story / sprint | adicionar / epico / feature / historia / sprint (board plano legado) |

`init`→`inicializar` (e não `iniciar`) para não colidir com `start`→`iniciar`. Sub-valores de `criar`: `epico | sprint |
feature | historia | tarefa` (o motor já aceita `epico` como alias depreciado, `state.py:880`).

### cs-autonomo (20 + 4 aninhados; `scripts/harness/engine/auto.py:3142-3270`)
propose→propor · status→status · plan→planejar (add-node→adicionar-no, edit-node→editar-no, reset→reiniciar,
submit→submeter) · tick→avancar · report→relatorio · reflect→refletir · orphan→orfao · final-review→revisao-final ·
escalate→escalar · pause→pausar · resume→retomar · spend→gastar · **atos humanos**: approve→aprovar, amend→emendar,
resolve→resolver, stop→parar, abort→abortar, senha (já pt), conferir (já pt).

### cs-memoria (`scripts/memory/mem.py:2007-2065`)
add→adicionar · correct→registrar-licao (igual à skill) · retract→retirar · inject→injetar · archive→arquivar ·
check→conferir · search→buscar · revalidate→revalidar · consolidate→consolidar · stats→estatisticas · notebook→caderno.

### cs-sessao: save→salvar · load→carregar. cs-rota: recommend→recomendar · override→sobrepor · outcome→resultado ·
anular (já pt) · stats→estatisticas.

### Flags ❓ (ver 05, decisão 1): `--title --objective --goal --summary --as-a --i-want --so-that --failing-test
--proving-test --criterion --accept-cmd --verify-cmd --allowed-path --reason --by --reviewer …` (132 citações só nos
docs). Hoje a iter27 **proíbe** flags em português em textos emitidos.

## 4. Atalhos do make (fase 1; arquivo vai para `.swarm/motor/atalhos.mk` na fase 2) — `scripts/harness/install.py:48-75`

Mesmo nome da skill quando há skill equivalente ✅; o resto ⚠️:

| Hoje | Novo | Hoje | Novo |
|---|---|---|---|
| next | proximo-passo | board | quadro-de-trabalho |
| new-epic / new-sprint / new-feature | criar-epico / criar-sprint / criar-feature | new-story / new-task | criar-historia / criar-tarefa |
| plan | planejar-item-na-sprint | sprint-start / sprint-review / sprint-close | iniciar-sprint / revisar-sprint / fechar-sprint |
| brief | gerar-instrucao-da-tarefa | dispatch | despachar-tarefa |
| verify | verificar-tarefa | review | revisar-tarefa |
| accept / reject | aceitar-tarefa / rejeitar-tarefa | abstain | abster-se-da-tarefa |
| session-save / session-load | salvar-sessao / carregar-sessao | mem | buscar-na-memoria |
| autonomy-start / autonomy-status | iniciar-autonomia / status-autonomia | selftest | rodar-autoteste |
| validate | validar-estado | drift | conferir-integridade-do-motor |
| help | ajuda | | |

(26 alvos + `help`; o B-98 dizia 28 — a contagem real é 27.)

## 5. Arquivos emitidos/instalados fora da `.swarm/` (fase 1)

| Hoje | Novo | Fonte | |
|---|---|---|---|
| `.claude/orchestrator.md` | `.claude/orquestrador.md` | `platforms.py:108`, `assets/templates/orchestrator.md` | ✅ |
| `.cursor/rules/cs-orchestrator.mdc` | `.cursor/rules/cs-orquestrador.mdc` | `platforms.py:109` | ⚠️ |
| `.claude/agents/reviewer.md` (+ .cursor/.github/.codex) | `revisor.md` … | nome vem de `scripts/team/derive.py:452` | ✅ |
| `.claude/hooks/cs-guard.sh` | `.claude/hooks/cs-guarda.sh` | `scripts/harness/install.py:35,221` | ⚠️ |
| `.claude/rules/cs-<agente>.md` · `.cursor/rules/cs-core.mdc` | prefixo `cs-` mantido | `platforms.py:276,317` | ⚠️ |
| `.git/hooks/pre-commit` → `cs-precommit` | → `motor/comandos/cs-pre-commit` | `install.py:382-389` | ✅ |
| título do kernel `# Orquestrador — kernel` | mantém (já pt) | `validate.py:360` | — |

## 6. Pastas e arquivos da `.swarm/` (fase 2) — ✅ = árvore aprovada; ⚠️ = sem zona na árvore, proposta aqui

| Hoje | Novo | |
|---|---|---|
| `bin/` | `motor/comandos/` | ✅ |
| `harness/` · `harness/adapters/` | `motor/harness/` · `motor/harness/adaptadores/` | ✅ |
| `harness/machines.json5`, `routing.json5`, `config.json5`, `MANIFEST.json5` | `motor/harness/` (o motor os procura ao lado de si) | ✅ |
| `specialists.mk` (raiz do alvo) | `motor/atalhos.mk`; `Makefile` da raiz opcional | ✅ |
| `facts/` (exceto inventory/graph) | `projeto/fatos/` | ✅ |
| `facts/inventory.json5` · `facts/graph.json5` | `regeneracao/inventario.json5` · `regeneracao/grafo.json5` | ✅ (exige resolvedor camada→pasta, ver 02) |
| `knowledge/` | `projeto/conhecimento/` | ✅ |
| `team.json5` · `run.json5` | `projeto/time.json5` · `projeto/execucao.json5` | ✅ |
| `src/**/AGENTS.md` aninhados | `projeto/contexto/<pasta>.md` | ✅ |
| `territories/<agente>.json5` | `projeto/contexto/territorios/` | ⚠️ |
| `state/` · `backlog/` · `archive/` | `trabalho/estado/` · `trabalho/backlog/` · `trabalho/arquivo/` | ✅ (só a pasta; o id de zona no dado fica — ver 05) |
| `events.jsonl` | `trabalho/eventos.jsonl` (conteúdo intacto) | ✅ |
| `memory/` + `state/memory/` (lições, promoções, rastro de busca) | `trabalho/memoria/` (unificadas, subpastas) | ⚠️ |
| `session/resume.json5` · `state/sessoes/` | `trabalho/sessao/` | ⚠️ |
| `INDEX.md` (índice gerado da árvore) | `trabalho/INDICE.md` (não `docs/`, porque é gerado do trabalho) | ⚠️ muda a árvore aprovada |
| `approvals.jsonl` · `team-approvals.jsonl` · `acceptance.json5` (registros HUMANOS) | `projeto/aprovacoes/` (protegidos) | ⚠️ |
| `emit/manifest.json5` (+ `emit/backups`, `emit/conflicts`) | `regeneracao/manifesto-emit.json5` (+ subpastas) | ✅ |
| `playbooks/` | `regeneracao/roteiros/` | ✅ |
| `probes/` (banco = gabarito), `panel/`, `cards/`, `stages/`, `team-derivation.json5`, `team-validation.json5`, `interview.jsonl`, `spotcheck.jsonl`, `evidence/`, `ledger.jsonl`, `report.md` | `regeneracao/` (sondas/, painel/, cartoes/, etapas/, entrevista.jsonl…) | ⚠️ |
| `tmp/` · `backups/` | `trabalho/temporario/` · `trabalho/copias/` (continuam ignorados pelo `.gitignore` interno — ver 05) | ⚠️ |
| `.engine/` | fica em `.swarm/.engine/` | ✅ |
| `brief-schema.json5` (hoje só na skill) | `docs/brief-schema.json5` (copiado pelo install) | ✅ |
| `instance.json` | **não muda** — é sinal do OUTRO harness (v8), usado na detecção | — |
