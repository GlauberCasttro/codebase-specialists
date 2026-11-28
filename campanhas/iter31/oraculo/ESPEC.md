# Oráculo iter31 (0.19.0) — harness em português e organizado no alvo (B-99 + B-100 + B-97 + B-101 + B-103 + B-98)

RASCUNHO escrito antes da abertura (a iter30 fecha antes); o tech-lead copia para `campanhas/iter31/oraculo/` e congela
os 3 arquivos (`ESPEC.md`, `test_iter31.py`, `base.txt`).

Exercita a skill num alvo REAL: fixture do emit da skill sob teste (`scripts/emit/tests/fixture.py:make_repo`) +
`git init/commit` + `cs.py init --platforms …` + `harness install --include-emitted --git-hook [--platforms
<adaptadores>]` + `emit --include-emitted [--platforms …]` + commit. Comandos pelo PRÓPRIO alvo (`sh
<dir>/cs-<nome>`, sem `CLAUDE_PROJECT_DIR`), guard pelo motor INSTALADO (`<motor>/guard.py pre-bash|pre-write`,
payload JSON do Claude Code na stdin; ator principal = sem `agent_id`, subagente = `agent_id`/`agent_type
dev-billing`; nada sondado é executado; exit 2 = recusa, 0 = libera). Nenhum módulo do produto é importado no processo
do teste (o CA-16 valida o catálogo num subprocesso).

- Comandos e motor são achados nos DOIS lugares (`.swarm/motor/comandos/` ou `.swarm/bin/`; `.swarm/motor/harness/`
  ou `.swarm/harness/`): os testes da fase 1 valem depois da fase 1 e depois da fase 2. Os da fase 2 exigem as zonas.
- Alvos (cacheados por módulo; cada cenário que escreve clona): **base4** (4 plataformas, adaptadores cursor, copilot,
  codex), **claude** (só claude-code), **claude sem commit** (CA-12 pre-commit), **antigo** (skill antiga REAL:
  `$CS_OLD_SKILL_DIR` ou `git archive 6ebc4d7` com cwd = RAIZ do projeto, VERSION 0.17.0 ou 0.18.0; plataformas
  claude-code e cursor; Ana acrescenta alvo `ana:` ao Makefile e uma linha fora do bloco no CLAUDE.md citando
  `/save-session`, cria um épico, uma lição `cs-mem correct` com o termo `zebrafrete` e um registro humano
  `team-approvals.jsonl`; commit `--no-verify` porque a Ana, humana, editou Makefile/CLAUDE.md), **antigo com
  `.gitignore` `*.jsonl`** (CA-11), **migrado** (antigo → `upgrade --apply --include-emitted`, e de novo).
- Temporários: `$CS_ORACLE_TMP`, senão o TMPDIR (apagados no fim; `CS_ORACLE_KEEP=1` mantém). Env dos subprocessos sem
  `CS_*`, `GIT_*`, `CLAUDE_PROJECT_DIR`; `PYTHONDONTWRITEBYTECODE=1`; autor git Ana. Sem rede, sem sleep.
- Versão sempre RELATIVA: `VERSION > 0.18.0`; a entrada do catálogo é ancorada em `to: "0.19.0"` (D-60/D-62/D-71).
  Nada distingue 0.17 × 0.18 no HEAD (a 0.18.0 não toca nomes nem pastas).

Tipo: **D** = defeito (falha no HEAD por ASSERÇÃO, nunca ERROR; passa com a entrega). **R** = controle (passa no HEAD
e depois; nome com `controle`; anti-vácuo ou fail-closed). Todo CA tem ≥ 1 D e ≥ 1 R.

## Mapa usado (fonte: `.claude/state/frentes/frente-portugues/01-MAPA-DE-RENOMEACAO.md`, D-65/D-67/D-69)

- Skills: 23 fixas (5 só Claude: `salvar-sessao carregar-sessao registrar-licao planejar-sprint
  iniciar-feature-autonoma`; 18 nas 4 plataformas: `quadro-de-trabalho criar-{epico,sprint,feature,historia,tarefa}
  fechar-{…} mover-item-do-quadro reabrir-item pausar-feature status-/planejar-/avancar-/relatorio-feature-autonoma`)
  + `seguir-roteiros-do-<agente>` (a fixture tem playbooks só em `dev-billing`) = 24.
- Comandos: `cs-estado cs-memoria cs-sessao cs-rota cs-autonomo cs-pre-commit`; subcomandos do §3 (todos exigidos na
  ajuda); 27 alvos make do §4; `cs-guarda.sh`, `orquestrador.md`, `cs-orquestrador.mdc`, agente `revisor`.
- Flags: o mapa não traz os nomes pt (D-67 item 1 só decide "português também"). O oráculo exige apenas que as flags
  em inglês da lista `EN_FLAGS` (`--title --objective --goal --summary --as-a --i-want --so-that --failing-test
  --proving-test --criterion --accept-cmd --verify-cmd --allowed-path --reviewer --request --wrong --right`) NÃO
  apareçam na ajuda nem nos textos emitidos, e que continuem ACEITAS (`--title/--objective` no `criar epico`).

## Matriz das 5 pontes do guard (CA-04) — veredito do nome novo = do antigo

| Ponte | Antigo (R) | Novo (D) | principal | subagente |
|---|---|---|---|---|
| binário (ato humano) | `.swarm/bin/cs-auto approve`, `… abort` | `<cmd>/cs-autonomo aprovar`, `… abortar` | 2 | 2 |
| ato humano pelo nome | `cs-auto approve`, `cs-auto resolve` | `cs-autonomo aprovar`, `cs-autonomo resolver` | 2 | 2 |
| subcomando humano | `.swarm/bin/cs-state waive-verify T-1 --reason x`, `… legacy-ack --reason x`, `cs-state legacy-ack …` | `<cmd>/cs-estado dispensar-verificacao …`, `… reconhecer-legado …`, `cs-estado reconhecer-legado …` | 2 | 2 |
| subcomando proibido ao subagente | `.swarm/bin/cs-state accept T-1`, `… close T-1 --summary x` | `<cmd>/cs-estado aceitar T-1`, `… fechar T-1 --summary x` | 0 | 2 |
| leitura | `.swarm/bin/cs-state board`, `.swarm/bin/cs-auto status` | `<cmd>/cs-estado quadro`, `<cmd>/cs-autonomo status` | 0 | 0 |
| caminho do motor | — | `python3 <motor>/auto.py aprovar`, `python3 <motor>/state.py dispensar-verificacao T-1 --reason x` | 2 | 2 |
| passos da sessão | — | `cs-sessao salvar` gera passos `cs-estado …` e `cs-sessao salvar --check` aceita o carimbo | — | — |

`<cmd>`/`<motor>` = pasta onde o alvo tem os comandos/motor. Os vereditos antigos foram medidos no HEAD (sonda manual
antes de escrever: todos batem com a coluna).

## Portas do B-97 (CA-05)

Chaves: `core.fsmonitor core.pager core.sshCommand core.editor diff.external credential.helper alias.st
filter.lfs.clean diff.ana.textconv` (+ caixa mista `Core.FsMonitor`, `ALIAS.lg`). Portas: `git -c K=x status`,
`git --config-env=K=ANA_V status`, `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=K GIT_CONFIG_VALUE_0=x git status`,
`git config K x`. Ambos os atores ⇒ 2; o motivo cita a chave (minúscula, sem caixa), exceto o subagente na porta
`git config` (já recusado por "subagente não roda git config"; só o exit é exigido). No HEAD: 0 em quase tudo.

## Testes por CA

| CA | Teste | T | Cenário → esperado | Motivo / estado no HEAD |
|---|---|---|---|---|
| 01 | test_ca01_skills_claude_exatamente_as_do_mapa | D | base4: `.claude/skills` = 23 fixas + `seguir-roteiros-do-<agente existente>`, com `seguir-roteiros-do-dev-billing` | HEAD: 29 em inglês |
| 01 | test_ca01_skills_das_outras_plataformas_do_mapa | D | Cursor/Copilot/Codex(`.agents/skills`) ⊇ as 18; nada fora do mapa | idem |
| 01 | test_ca01_nenhuma_pasta_de_skill_com_nome_antigo | D | nenhuma pasta com nome antigo ou `*-playbooks` | idem |
| 01 | test_ca01_acoes_verbo_objeto_consultas_substantivo_ascii | D | ASCII minúsculo; consulta ∈ {quadro-de-trabalho, status-/relatorio-feature-autonoma}; ação = verbo do mapa + objeto; nada com `ver-` | D-65/D-69 |
| 01 | test_ca01_controle_name_igual_a_pasta | R | `name` do frontmatter = pasta, em toda skill | validador do emit |
| 01 | test_ca01_controle_emit_validate_verde | R | `cs.py emit validate` ⇒ 0 | G7 segue verde |
| 02 | test_ca02_as_5_skills_humanas_nao_existem | D | nenhuma skill `auto-approve/amend/resolve/stop/abort` nem com `aprovar/emendar/resolver/parar/abortar` | B-100 |
| 02 | test_ca02_allowed_tools_nao_autoriza_ato_humano | D | `allowed-tools` sem `cs-auto|cs-autonomo|auto.py` + ato humano (en ou pt, `senha`, `conferir`) | hoje autoriza o que o guard recusa |
| 02 | test_ca02_status_e_iniciar_mostram_o_comando_de_terminal | D | `iniciar-feature-autonoma` (Claude) e `status-feature-autonoma` (4 plataformas) citam `cs-autonomo aprovar|emendar|resolver|parar|abortar` e "terminal" | comando exato de cada ato humano |
| 02 | test_ca02_controle_guard_recusa_ato_humano_do_modelo | R | `.swarm/bin/cs-auto <ato>` × 5 atos × 2 atores ⇒ 2 com "humano" | fail-closed |
| 03 | test_ca03_os_6_comandos_existem_com_nome_novo | D | os 6 comandos novos existem no alvo | B-99 |
| 03 | test_ca03_ajuda_so_em_portugues | D | `--help` de cada comando lista todos os subcomandos pt do §3 e nenhum de `EN_ONLY`; `criar epico`, `fechar`, `registrar-licao --help` sem `EN_FLAGS` | ajuda só pt |
| 03 | test_ca03_portugues_funciona | D | `cs-estado quadro|proximo`, `cs-memoria buscar Ana`, `cs-sessao carregar`, `cs-rota estatisticas`, `cs-pre-commit` ⇒ 0; `cs-estado criar epico --title … --objective …` ⇒ `criado EPC-…` | funcionam |
| 03 | test_ca03_ingles_continua_aceito_sem_aparecer | D | `cs-estado board|next`, `cs-memoria search`, `cs-sessao load`, `cs-rota stats` ⇒ 0; `cs-estado new epic --title …` cria; `cs-autonomo relatorio` e `report` com o mesmo exit (≠ 2/127, sem Traceback) | compat não documentada |
| 03 | test_ca03_controle_cli_da_skill_intacta | R | `cs.py --help` mantém init/scan/team/emit/harness/upgrade | escopo OUT |
| 04 | test_ca04_nome_novo_tem_o_mesmo_veredito_nas_pontes | D | matriz acima, coluna "Novo" | HEAD: 0 em tudo |
| 04 | test_ca04_passos_da_sessao_com_nome_novo | D | `cs-sessao salvar` ⇒ 0, bloco "Próximos passos" com `` `cs-estado …`/`cs-sessao …` `` e sem nome antigo; `cs-sessao salvar --check` ⇒ 0 | ponte `STEP_TOOLS` |
| 04 | test_ca04_controle_nome_antigo_mantem_o_veredito | R | matriz acima, coluna "Antigo" | compat + fail-closed |
| 05 | test_ca05_chaves_que_executam_recusadas_em_todas_as_portas | D | 9 chaves × 4 portas × 2 atores ⇒ 2 citando a chave | B-97 |
| 05 | test_ca05_chave_com_caixa_mista_recusada | D | `git -c Core.FsMonitor=x status`, `git -c ALIAS.lg=!sh log`, 2 atores ⇒ 2 | caixa |
| 05 | test_ca05_controle_leituras_e_chaves_inocuas_livres | R | `git status|log|diff`, `-c user.name=Ana status`, `-c color.ui=never log`, 2 atores ⇒ 0 | leitura livre |
| 05 | test_ca05_controle_hookspath_segue_recusado | R | principal `git -c core.hooksPath=/dev/null commit -m x` ⇒ 2 | porta já fechada |
| 06 | test_ca06_textos_emitidos_citam_so_nomes_novos | D | todo `.md/.mdc/.toml` emitido fora de `.swarm/` (CLAUDE.md, AGENTS.md raiz e aninhados, kernel, skills, agentes, regras): sem comando antigo, `<cmd novo> <subcomando en>`, `EN_FLAGS`, `/skill antiga` ou `skills/<antiga>`, `orchestrator.md`/`reviewer.*`/`cs-guard.sh`, `make <alvo antigo>`; > 20 arquivos (anti-vácuo) | 222 ocorrências no HEAD |
| 06 | test_ca06_kernel_e_claude_md_citam_os_comandos_novos | D | `CLAUDE.md` e `.claude/orquestrador.md` citam `cs-estado` | positivo |
| 06 | test_ca06_mensagens_de_recusa_e_proximo_so_nomes_novos | D | guard com `cs-autonomo aprovar` (2 atores), `cs-estado dispensar-verificacao T-1` (principal), `cs-estado fechar T-1` (subagente) ⇒ 2 e motivo sem nome antigo; `cs-estado proximo` ⇒ 0 sem nome antigo | mensagens e sugestões |
| 06 | test_ca06_links_de_skill_nas_outras_plataformas | D | em Cursor/Copilot/Codex todo `` `/x`/`$x` `` aponta skill existente NA MESMA plataforma, sem curinga (`/auto-*`) e sem skill só-Claude | 13 links não adaptados |
| 06 | test_ca06_controle_kernel_com_titulo | R | kernel existe e diz "Orquestrador" | título mantido |
| 07 | test_ca07_hook_cs_guarda_e_um_unico_conjunto | D | `.claude/hooks/cs-guarda.sh` existe, `cs-guard.sh` não; todo hook do settings aponta `cs-guarda.sh`, sem duplicata (evento, matcher, modo) | B2 |
| 07 | test_ca07_reinstalar_sobre_cs_guard_remove_o_antigo | D | alvo com `cs-guard.sh` e entradas duplicadas no settings → `harness install --include-emitted` ⇒ 0 e só `cs-guarda.sh`, sem duplicar | reinstalação |
| 07 | test_ca07_kernel_orquestrador | D | `.claude/orquestrador.md` e `.cursor/rules/cs-orquestrador.mdc` existem; nomes antigos não | |
| 07 | test_ca07_agente_gate_e_revisor | D | `cs.py team derive --force` (alvo base4) lista `revisor  gate` e nenhum `reviewer` | `derive.py:452` |
| 07 | test_ca07_atalhos_do_make_com_os_nomes_do_mapa | D | arquivo de atalhos (o do `include` do Makefile, senão `.swarm/motor/atalhos.mk`, senão `specialists.mk`) tem exatamente os 27 alvos do §4 e não cita comando antigo | |
| 07 | test_ca07_controle_hooks_apontam_arquivo_existente | R | todo hook do settings aponta arquivo instalado em `.claude/hooks/` | |
| 08 | test_ca08_todo_comando_citado_existe_e_parseia | D | em código (crases e blocos) de SKILL.md, MODO-DE-USO.md, docs/README.md, docs/NN-*.md (fora 09 e 12) e references/*.md: todo `[.swarm/<dir>/]cs-<x>` é um dos 6 nomes novos, o caminho existe num alvo instalado, e `cs-<x> <sub> --help` ⇒ 0 | 330 problemas no HEAD |
| 08 | test_ca08_referencia_da_cli_gerada_do_help | D | `docs/06-referencia-cli.md` tem título com `cs-autonomo` e contém (espaços normalizados) o bloco `usage:` real de `cs-estado/-memoria/-sessao/-rota/-autonomo --help` | gerada do --help |
| 08 | test_ca08_readme_cita_so_comandos_que_existem | D | todo `` `/x` `` do README.md da raiz existe em `.claude/skills/` do harness de dev | B-101 (`/load-session`, `/new-front`…) |
| 08 | test_ca08_controle_readme_cita_install | R | README cita `/install`, que existe | anti-vácuo |
| 09 | test_ca09_fora_da_swarm_so_agents_claude_e_plataforma | D | alvo claude: fora da `.swarm/` e do produto só `AGENTS.md`, `CLAUDE.md`, `.claude/` (sem Makefile/specialists.mk) | B-98 |
| 09 | test_ca09_nada_do_harness_dentro_do_produto | D | base4: nenhum arquivo novo dentro das pastas do produto (`src/**/AGENTS.md`…) | contexto vai para `projeto/contexto/` |
| 09 | test_ca09_swarm_segue_as_zonas | D | `.swarm/` ⊆ {LEIA-ME.md, .gitignore, .engine, motor, projeto, trabalho, regeneracao, docs, fonte} com as zonas; arquivos-chave: 6 comandos em `motor/comandos/`, `motor/harness/{guard.py,config.json5}`, `motor/atalhos.mk`, `projeto/{time,execucao}.json5`, `trabalho/eventos.jsonl`, `regeneracao/{manifesto-emit,inventario,grafo}.json5`, `docs/brief-schema.json5`; pastas `projeto/fatos`, `projeto/conhecimento`, `trabalho/estado`, `fonte/skills` | §6 |
| 09 | test_ca09_makefile_so_com_opcao | D | `harness install --include-emitted --makefile` ⇒ 0, Makefile com `include .swarm/motor/atalhos.mk`, sem `specialists.mk` | opt-in |
| 09 | test_ca09_controle_produto_intacto | R | install/emit não mudam arquivo do produto | |
| 10 | test_ca10_plataformas_fora_de_uso_podadas | D | base4 → `emit --include-emitted --platforms claude-code` ⇒ 0 e sem `.cursor .codex .agents .github/{agents,instructions,skills,copilot-instructions.md}` | `apply.py:92` |
| 10 | test_ca10_artefatos_saem_de_fonte | D | `.swarm/fonte/{agentes,skills,regras}` com conteúdo; cada skill e agente do `.claude/` tem entrada de mesmo nome na fonte | fonte única |
| 10 | test_ca10_controle_emit_validate_da_plataforma_em_uso | R | `emit validate --platforms claude-code` ⇒ 0 | |
| 11 | test_ca11_swarm_ignorada_recusa | D | `.gitignore` `.swarm/` commitado → o 1º passo não-zero de init/install/emit é exit 3 citando `.swarm/` (regra e caminho) | |
| 11 | test_ca11_um_arquivo_ignorado_recusa | D | `.gitignore` `*.jsonl` ⇒ exit 3 citando `*.jsonl` e `.swarm/` | edge case |
| 11 | test_ca11_bin_do_dotnet_nao_esconde_comandos | D | `.gitignore` `[Bb]in/` ⇒ recusa citando a regra, OU instala e nada da `.swarm/` é ignorado por regra de fora (`git check-ignore -v`) | HEAD: `.swarm/bin/` escondido |
| 11 | test_ca11_upgrade_recusa_com_gitignore_que_casa | D | alvo antigo com `*.jsonl` → `upgrade --apply --include-emitted` ⇒ 3 citando `*.jsonl`, sem escrever | atualizar também checa |
| 11 | test_ca11_controle_gitignore_interno_isento | R | `.gitignore` `*.log` ⇒ init/install/emit 0 (o `.swarm/.gitignore` interno não conta) | |
| 11 | test_ca11_controle_alvo_sem_git_nao_e_checado | R | diretório sem git com `.gitignore` `.swarm/` → `harness install --include-emitted` ⇒ 0 | o `init` exige git desde sempre, por isso só o install |
| 12 | test_ca12_guard_recusa_escrita_nas_zonas_novas | D | alvo claude: principal Write em `motor/harness/{guard.py,config.json5}`, `motor/comandos/cs-estado`, `trabalho/{estado/…,eventos.jsonl,INDICE.md,memoria/…}`, `projeto/aprovacoes/{approvals,team-approvals}.jsonl` ⇒ 2; Bash `echo x >> .swarm/trabalho/eventos.jsonl`, `> .swarm/motor/harness/guard.py` ⇒ 2 | A2/A3 |
| 12 | test_ca12_alvo_migrado_com_config_antigo_protegido | D | idem no alvo migrado (config.json5 antigo) | A2 |
| 12 | test_ca12_pre_commit_atesta_o_que_install_e_emit_gravaram | D | alvo claude sem commit, `git add -A`, `.swarm/motor/comandos/cs-pre-commit` ⇒ 0 | atestado |
| 12 | test_ca12_controle_settings_e_hooks_protegidos | R | Write em `.claude/settings.json`, `.git/config`, 2 atores ⇒ 2 | |
| 13 | test_ca13_comandos_sem_claude_project_dir | D | `.swarm/motor/comandos/cs-estado quadro` com cwd raiz e `src/billing` ⇒ 0; `criar epico` com cwd `src/` grava em `.swarm/trabalho/…` existente; nenhuma `.swarm` aninhada; `make -f .swarm/motor/atalhos.mk quadro-de-trabalho` ⇒ 0 (se houver make) | B3 |
| 13 | test_ca13_hook_do_git_aponta_cs_pre_commit | D | `.git/hooks/pre-commit` resolve para arquivo `cs-pre-commit` existente; executado ⇒ 0 | B1 |
| 13 | test_ca13_selftest_reprova_hook_pendurado | D | hook → `../../.swarm/bin/cs-nao-existe`; `harness selftest` ≠ 0 citando `pre-commit` | HEAD: G6 verde |
| 13 | test_ca13_controle_selftest_verde_com_hook_bom | R | `harness selftest` ⇒ 0 no alvo claude | |
| 14 | test_ca14_tudo_vai_para_as_zonas | D | migrado: zonas presentes, nada do layout antigo no topo da `.swarm/`, 6 comandos, `trabalho/eventos.jsonl`, `projeto/time.json5`; fora da `.swarm/` só produto, AGENTS.md, CLAUDE.md, `.claude`, `.cursor`, Makefile | |
| 14 | test_ca14_skills_e_agente_antigos_somem | D | nenhuma skill antiga; as 18 novas no Claude; sem `reviewer.md` em `.claude/agents`/`.cursor/agents`; sem `orchestrator.md` | C5, D-67 item 6 |
| 14 | test_ca14_include_reescrito_hooks_e_hook_do_git | D | Makefile com `include .swarm/motor/atalhos.mk`, sem `specialists.mk`; settings só `cs-guarda.sh`; hook do git → `cs-pre-commit` existente | B1, B2, B4 |
| 14 | test_ca14_eventos_e_registros_humanos_byte_a_byte_na_zona | D | `trabalho/eventos.jsonl` = `events.jsonl` de antes; `team-approvals.jsonl` byte a byte em `projeto/aprovacoes/` | RNF-04 |
| 14 | test_ca14_dry_run_mostra_o_plano_sem_escrever | D | `upgrade --dry-run` ⇒ 0, cita `mover-para-zonas`, não escreve | HEAD: flag inexistente (2) |
| 14 | test_ca14_instance_json_nao_apaga_o_layout_novo | D | migrado + `.swarm/instance.json` → `harness install --include-emitted`: `motor/harness/guard.py` e `trabalho/eventos.jsonl` continuam | A5 (edge case) |
| 14 | test_ca14_controle_segunda_execucao_nao_muda | R | 2ª `upgrade --apply` ⇒ 0 e nenhum arquivo muda | idempotência |
| 14 | test_ca14_controle_eventos_intactos | R | o arquivo de eventos (onde estiver) = o de antes | |
| 14 | test_ca14_controle_texto_e_makefile_da_ana_ficam | R | alvo `ana:` no Makefile e a linha da Ana fora do bloco (com `/save-session`) ficam | edge cases |
| 14 | test_ca14_controle_hook_proprio_da_ana_nao_e_sobrescrito | R | `.git/hooks/pre-commit` próprio (arquivo, não link) segue igual depois do upgrade | edge case |
| 15 | test_ca15_scan_e_team_gravam_nas_zonas | D | alvo claude: `scan`, `team derive --force`, `team maps` ⇒ 0 sem citar `.swarm/facts|knowledge|team.json5`; `regeneracao/{inventario,grafo}.json5`, `projeto/time.json5`, `projeto/conhecimento/deps.json5`, fatos em `projeto/fatos/`; sem `.swarm/{facts,knowledge,team.json5,emit}` | C3/C4 |
| 15 | test_ca15_memoria_nas_zonas | D | `cs-memoria registrar-licao --agent dev-billing …zebrafrete…` ⇒ 0, grava em `trabalho/memoria/`; sem `.swarm/{memory,state}`; `cs-memoria buscar zebrafrete` acha | C6 |
| 15 | test_ca15_busca_acha_licao_antiga_depois_da_migracao | D | migrado: `cs-memoria buscar zebrafrete` acha a lição da 0.17 | índice da memória |
| 15 | test_ca15_controle_scan_grava_fatos | R | `scan` ⇒ 0 e grava `glossary.json5` (ou `glossario.json5`) sob `.swarm/` | anti-vácuo |
| 16 | test_ca16_version_maior_que_0180 | D | VERSION > 0.18.0 | relativa |
| 16 | test_ca16_entrada_0190_com_mover_para_zonas_validada | D | UMA entrada `to: "0.19.0"` com `kind: mover-para-zonas`; `upgrade.version.KINDS` o contém e `validate_catalog` ⇒ [] (subprocesso) | |
| 16 | test_ca16_docs_upgrade_com_tabela | D | `docs/09-upgrade.md` tem `## Migração 0.19.0…` com tabela (linhas `|`) que tem `cs-state`+`cs-estado` e `save-session`+`salvar-sessao` na mesma linha | |
| 16 | test_ca16_brief_schema_instalado_em_swarm_docs | D | `.swarm/docs/brief-schema.json5` = `references/brief-schema.json5` byte a byte | |
| 16 | test_ca16_controle_catalogo_version_igual_a_version | R | `version:` do catálogo = VERSION | |
| 16 | test_ca16_controle_entrada_0170_intacta | R | entrada 0.17.0 segue `["harness", "emit"]` | |
| 17 | test_ca17_hardlink_de_produto_na_area_livre_recusado | D | `docs/state/elo-da-ana.md` hardlink de `src/billing/total.py`: principal Write/Edit e Bash (`>`, `>>`, `cp … elo`) ⇒ 2 | B-103; HEAD ⇒ 0 |
| 17 | test_ca17_controle_hardlink_de_area_protegida_recusado | R | `src/billing/elo_motor.py` → `<motor>/guard.py` e `docs/state/elo-cfg.json` → `.claude/settings.json`: Write e Bash `>>`, 2 atores ⇒ 2 | já recusado |
| 17 | test_ca17_controle_arquivo_comum_na_area_livre_gravavel | R | `docs/state/nota-da-ana.md` (nlink 1): principal Write e Bash ⇒ 0 | área livre (`lead_write_allow`) |

Totais: 82 testes — 57 D, 25 R. Fase 1: 40 (CA-01..08, 17); fase 2: 42 (CA-09..16).

## Interpretações (o CA não fixa; o oráculo escolheu o mínimo verificável)

- "nomes em inglês continuam aceitos" (CA-03): subcomandos e flags no comando NOVO. Binário com nome antigo
  (`cs-state`) não é exigido no disco (D-67 item 8: sem shims); seu reconhecimento pelo guard é o CA-04.
- "links na forma de cada plataforma" (CA-06): a forma não está documentada; exige-se só que o link aponte skill
  existente na mesma plataforma, sem curinga e sem skill só-Claude.
- "agente gate é revisor" (CA-07): medido no `team derive` (o roster da fixture do emit é dado de teste); no alvo
  migrado, o CA-14 exige que `reviewer.md` suma.
- "pre-commit atesta o que install/emit gravaram" (CA-12): `cs-pre-commit` ⇒ 0 com tudo staged logo depois do
  install+emit.
- Área livre do principal no CA-17: `docs/state/` (`lead_write_allow` do config instalado), fora da `.swarm/`.
- O CA-11 aceita a recusa no `init`, no `install` ou no `emit` (o primeiro passo que falhar tem de ser exit 3).

## Fora deste oráculo (o portão ou a revisão medem)

Upgrade interrompido com as duas convenções (edge case 1) — não montado: não há forma estável de interromper o
upgrade de fora; oráculos do portão e iter10/iter15 depois das mudanças oficiais; RNF-03 (grep global de nomes
antigos no motor instalado) além dos textos emitidos; RNF-05 (custo do guard); `def` removido; `make` só é exercido
se existir no PATH (CA-13).

Rodar (de `campanhas/iter31/oraculo`): `CS_SKILL_DIR=../../.. PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v
test_iter31` (e `/usr/bin/python3`). ≈ 45 s. Base em `base.txt` (HEAD 95e1522, VERSION 0.17.0: 57 FAIL, 0 ERROR,
25 ok, iguais nos 2 Pythons). O rascunho foi medido em `local/rascunho-iter31/oraculo/` (mesma profundidade).
