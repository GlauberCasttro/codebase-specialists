# PORQUÊ — mudança oficial 05 do oráculo iter19: pastas da `.swarm/` em zonas (iter31, fase 2)

Decisão: **iter31 fase 2 (CA-09..CA-13, 0.19.0)** — a `.swarm/` passa a ter UM layout, em zonas (`motor/`,
`projeto/`, `trabalho/`, `regeneracao/`); o produto não lê o layout antigo (só o `upgrade` o lê, pela ação
`mover-para-zonas`). Fonte única dos caminhos: `nomes.json5` chave `pastas` (relativo a `.swarm/`, casa por prefixo de
segmentos, o mais longo vence) e o mapa de renomeação §6. Só troca de caminho; nenhuma regra nova.

O oráculo constrói dois alvos: o `new` (gerado e povoado pela skill sob teste → layout em zonas) e o `old` (skill
0.10.1 real → layout antigo). O alvo `old` **continua no layout antigo**: é a entrada do `upgrade`. Os mesmos helpers
servem os dois (e o alvo `aplicado` muda de layout no meio, pelo upgrade), então a troca é feita **nos helpers**, não em
cada uso: os testes continuam escrevendo a chave canônica (caminho antigo relativo a `.swarm/`) e `sd_rel` a traduz
pelo mapa quando o alvo está em zonas (`.swarm/motor/` existe).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 54 (novo bloco) | — | `PASTAS` = cópia literal de `nomes.json5 pastas`; `em_zonas(root)` (layout 0.19.0 ⇔ `.swarm/motor/` existe); `sd_rel(root, rel)` (tradução pelo mapa; o gêmeo `.json` de um `.json5` do mapa vai ao mesmo destino; caminho já novo passa intacto) | `pastas` inteiro |
| 118-119 `tool()` | `.swarm/harness/<name>.py` | `sd_path(root, "harness/<name>.py")` → `.swarm/motor/harness/<name>.py` em zonas | `harness` → `motor/harness` |
| 202-219 `entity_files()` | anda em `.swarm/{backlog,state,archive}` | anda em `sd_path(root, z)` (`trabalho/{backlog,estado,arquivo}`) e devolve a chave canônica (`state/…`); em zonas também anda em `state/sessoes` → `trabalho/sessao` (o carimbo saiu de `state/`), pulando o `resume.json5` da raiz dela (é o antigo `session/resume.json5`, fora das zonas antes e agora) | `state`, `backlog`, `archive`, `state/sessoes`, `session` |
| 227-228 `sd_path()` | `.swarm/<rel>` | `.swarm/<sd_rel(root, rel)>` — cobre `events.jsonl` → `trabalho/eventos.jsonl`, `team.json5` → `projeto/time.json5`, `run.json5` → `projeto/execucao.json5`, `harness/*.json5` → `motor/harness/*`, `state/memory/…` → `trabalho/memoria/…`, `state/mandatos/…` → `trabalho/estado/mandatos/…`, `.engine` (fixo) | `events.jsonl`, `team.json5`, `run.json5`, `harness`, `state/memory`, `state`; `pastas_fixas` |

| 278 (novo helper) | — | `depois_do_upgrade(root, rel)`: caminho relativo ao alvo gravado ANTES do upgrade (layout antigo) → onde está DEPOIS (`SD/` + `sd_rel`) | `pastas` (rodada 2) |
| 950 (TestCA05 commit) | `"/state/" in s` nos staged | `"/%s/" % sd_rel(r, "state")` = `/trabalho/estado/` depois do upgrade | `state` → `trabalho/estado` (rodada 2) |
| 1036 (TestCA06 logs) | `os.path.join(r["root"], rel)` (chave antiga de `jsonl_before`) | `os.path.join(r["root"], depois_do_upgrade(r["root"], rel))` — `.swarm/events.jsonl` → `.swarm/trabalho/eventos.jsonl` etc. | `events.jsonl`, `memory`, `state/memory`, `ledger.jsonl` (rodada 2) |
| 1041 (TestCA06 episódios) | `os.path.join(r["root"], rel)` com `SD/memory/episodes.jsonl` | `depois_do_upgrade(...)` → `.swarm/trabalho/memoria/episodes.jsonl`; o antes (`jsonl_before`) continua lido no layout antigo | `memory` → `trabalho/memoria` (rodada 2) |

| 963 (TestCA05 órfão, rodada 3) | `write(r, os.path.join(SD, old), …)` → `.swarm/state/…` | `write(r, relpath(sd_path(r, old)), …)` → `.swarm/trabalho/estado/…` (a pasta que a 0.19.0 lê) | `state` → `trabalho/estado` |

Linhas trocadas: 12 removidas / 100 acrescentadas (43 do bloco `PASTAS`/`em_zonas`/`sd_rel`, 7 do `depois_do_upgrade`, 37 da rodada 4).

## Rodada 3

`TestCA05.test_ca05_json5_orfao_e_acusado` (test_iter19.py:1012-1013): o `.json5` órfão era gravado no layout antigo
(`.swarm/state/…`), pasta que a 0.19.0 não lê, então o validate não tinha o que acusar. Agora vai para a zona via
`sd_path`. Asserção igual (validate ≠ 0 e cita o basename). CAMINHO, pelo diagnóstico do tech-lead.

## Rodada 2 (medição do tech-lead no worktree, `medicao-wt/iter19.py3.txt`)

Com o upgrade já passando, duas falhas eram deste patch (caminho antigo lido DEPOIS do upgrade) e foram corrigidas:

- `TestCA06.test_ca06_upgrade_logs_jsonl_continuam_iguais` — `log sumiu: .swarm/events.jsonl` (l.1087 do patcheado):
  o antes fica no layout antigo; o depois é procurado pelo mapa (`depois_do_upgrade`). Mesma asserção (existe e só
  anexou; episódios byte a byte). CONFIRMADO.
- `TestCA05.test_ca05_commit_do_resultado_passa_no_pre_commit` — `nada de estado staged` (l.1000 do patcheado): o
  prefixo de estado depois do upgrade é `/trabalho/estado/`. Mesma asserção. CONFIRMADO.

Não tocados (em diagnóstico ou decisão do founder): `TestCA02` (2), `TestCA05.test_ca05_json5_orfao_e_acusado`,
`TestCA06.test_ca06_upgrade_config_memoria_mandato_continuam` (o upgrade renomeia `reviewer`→`revisor` por desenho).

## Testes afetados (falhas na saída do tech-lead: 17 FAIL + 3 ERROR = 20)

| Teste | Classe | Evidência |
|---|---|---|
| TestCA01 (setUpClass) | CAMINHO | `template("new")` → `populate` → `st_ok(init)` → `can't open file …/alvo-new/.swarm/harness/state.py` (test_iter19.py:119, saída l.43) — CONFIRMADO |
| TestCA02 (setUpClass) | CAMINHO | idem (saída l.62) — CONFIRMADO |
| TestCA04 (setUpClass) | CAMINHO | idem (saída l.81) — CONFIRMADO |
| TestCA03.test_ca03_amend_allowed_paths_nao_iniciada_continua | CAMINHO | setUp → `template("new")`, mesmo `.swarm/harness/state.py` (l.100) — CONFIRMADO |
| TestCA03.test_ca03_amend_campo_nao_espelhavel_continua | CAMINHO | idem (l.119) — CONFIRMADO |
| TestCA03.test_ca03_amend_iniciada_historico_antes_depois_motivo | CAMINHO | idem (l.138) — CONFIRMADO |
| TestCA03.test_ca03_amend_iniciada_some_do_arquivo | CAMINHO | idem (l.157) — CONFIRMADO |
| TestCA03.test_ca03_amend_nao_iniciada_acceptance_criteria | CAMINHO | idem (l.176) — CONFIRMADO |
| TestCA03.test_ca03_reopen_nao_ressuscita_ac2 | CAMINHO | idem (l.195) — CONFIRMADO |
| TestCA06.test_ca06_catalogo_e_config_continuam_json5 | CAMINHO | `template("new")` (l.550); depois lê `team/run/harness/*.json5` por `sd_path` — CONFIRMADO |
| TestCA06.test_ca06_eventos_continuam_jsonl_canonico | CAMINHO | `template("new")` (l.569); depois `events.jsonl` por `sd_path` — CONFIRMADO |
| TestCA06.test_ca06_memoria_e_mandato_novos_continuam | CAMINHO | `template("new")` (l.588); depois `state/memory/…` e `state/mandatos/…` por `sd_path` — CONFIRMADO |
| TestCA05.test_ca05_apply_converte_estado_para_json_ingles | UPGRADE (não patcheado) | `upgrade recusado (nada escrito): state-format --dry-run recusado (exit 1)` — ACCEPTED sem reviews (l.243-251) |
| TestCA05.test_ca05_commit_do_resultado_passa_no_pre_commit | UPGRADE | idem (l.299-307) |
| TestCA05.test_ca05_json5_orfao_e_acusado | UPGRADE | idem (l.355-363) |
| TestCA05.test_ca05_motor_opera_depois_da_migracao | UPGRADE | idem (l.411-419) |
| TestCA05.test_ca05_segunda_execucao_nao_muda_nada | UPGRADE | idem (l.467-475) |
| TestCA05.test_ca05_um_evento_encadeado_novo_sem_reescrever | UPGRADE | idem (l.523-531) |
| TestCA06.test_ca06_upgrade_config_memoria_mandato_continuam | UPGRADE | idem (exit 3, mesmo BLOQUEIO) |
| TestCA06.test_ca06_upgrade_logs_jsonl_continuam_iguais | UPGRADE | idem (exit 3, mesmo BLOQUEIO) |

### Para depois do diagnóstico do UPGRADE (não tocados aqui)

Os testes UPGRADE passam pelos mesmos helpers (o retrato "antes" lê o layout antigo; o "depois", as zonas — a chave
canônica mantém as comparações antes × depois). Ficam, no corpo desses testes, caminhos FÍSICOS antigos que só
importam quando o upgrade passar: `SD + "/backups/"` (l.499, l.933; mapa `backups` → `trabalho/copias`),
`write(r, os.path.join(SD, old), …)` (l.963). Não foram trocados (`jsonl_before` e os staged foram trocados na rodada 2,
acima).

### Risco conhecido (SUSPEITA, não patcheado)

`TestCA02._old_with_new_engine` (test_ca02_le_chaves_pt_*): alvo 0.10.1 (layout antigo) + `harness install` da skill
sob teste, SEM upgrade. Com o layout único, o motor novo não lê `.swarm/state/`; esses dois testes podem falhar depois
deste patch por decisão de produto (layout único), não por caminho do oráculo.

## O que NÃO muda

Nenhuma asserção removida ou enfraquecida (183 `self.assert*`/`self.fail` antes e depois); nenhum `def` removido ou
renomeado (três helpers novos: `em_zonas`, `sd_rel`, `depois_do_upgrade`); nenhum skip novo. O alvo 0.10.1 continua construído no layout
antigo. Os ids de zona gravados nos itens (`state`, `backlog`, `archive`) e as chaves JSON não mudam (docs 02 §1), então
as asserções sobre `items_before`/zonas seguem valendo na chave canônica.

## Rodada 4 — D-85

Decisão do founder D-85 (grupo F da QA da fase 2): o motor 0.19.0 só lê as zonas. O `emit` e o `harness install` em
alvo com a `.swarm/` antiga recusam e apontam o `upgrade`. O `upgrade` renomeia o agente `reviewer`→`revisor`
(tabela `agentes`, desenho da fase 1).

| Onde | Antes | Depois | Fonte |
|---|---|---|---|
| `sd_rel` | tradução embutida | chama `pelo_mapa(rel)` (a mesma tradução, sem a condição de layout) | refatoração; comportamento igual |
| novo `pelo_mapa(rel)`, `MOTOR_ANTIGO`, `mover_para_zonas(root)` | — | move cada arquivo da `.swarm/` antiga para o caminho do mapa (bytes intactos). Pasta antiga vazia vira a pasta nova vazia. `.engine/` fica (`pastas_fixas`). O motor antigo (`bin/`, `harness/`, `specialists.mk`) sai, e o `harness install` grava o novo | `pastas` (mesmo princípio do `FLAT_TO_ZONES` do iter28) |
| `TestCA02._old_with_new_engine` | `copy_target(old)` → `harness install` | `copy_target(old)` → `mover_para_zonas` → `harness install` | D-85 (2) |
| `TestCA06.test_ca06_upgrade_config_memoria_mandato_continuam` | `team.json5` depois == antes, byte a byte | depois (no caminho do mapa, `projeto/time.json5`) == antes com SÓ `name: "reviewer"` → `name: "revisor"` (`re.subn` restrito ao valor da chave `name`) + `n ≥ 1` (a fixture tem o reviewer: a troca não pode ser vazia) | D-85 (3); nomes.json5 `agentes` |

Os testes ficam com a mesma intenção e a mesma força:
- **CA02** continua provando que o motor novo lê as chaves pt de um estado antigo e grava em inglês, e que o brief
  continua. O `upgrade` não entra porque converteria as chaves e o teste perderia o objeto. Só a pasta muda, pelo mapa.
- **CA06** continua exigindo o `team.json5` byte a byte. A única diferença tolerada é a renomeação de desenho, restrita
  ao valor de `name:`; texto livre com "reviewer" continuaria acusando. Config, memória e mandato continuam exigidos
  iguais. Há 1 asserção nova (183→184).
