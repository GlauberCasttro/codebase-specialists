# Oráculo iter29 (0.17.0) — sessão e lições sem perda no modo árvore, consolidate da árvore e teste .NET de verdade no DoR (B-50 + B-81(a) + B-48)

Exercita a skill num alvo REAL em modo árvore: fixture do emit + `cs.py init --platforms claude-code` +
`harness install --include-emitted` + `emit --include-emitted` + `cs-state init`. Comandos pelo PRÓPRIO alvo
(`.swarm/harness/state.py|session.py|mem.py --root <alvo>` = cs-state, cs-session, cs-mem) e pelo `scripts/cs.py` da
skill sob teste (`upgrade`). O board plano usa a fixture dos testes do harness da skill sob teste
(`make_repo(with_state=True)`) com `scripts/harness/engine/{state,session}.py` e `scripts/memory/mem.py` dela. O que
se mede é o que a CLI imprime, o exit code e os BYTES em disco; nenhum nome interno do produto é importado no processo
do teste.

Skill sob teste: `$CS_SKILL_DIR`, senão a raiz deste projeto. Skill 0.16.0 REAL (CA-09): `$CS_OLD_SKILL_DIR` ou
`git archive a97ee91` rodado com `cwd` = RAIZ do projeto (de subdiretório sai tar vazio — lição da iter28), extraído num
temporário, VERSION conferida = 0.16.0 (o produto não mudou de `53a1034` a `a97ee91`). Temporários: `$CS_ORACLE_TMP`,
senão o TMPDIR do sistema (apagados no fim; `CS_ORACLE_KEEP=1` os mantém). Env dos subprocessos limpo de `CS_*`,
`CLAUDE_PROJECT_DIR`, `GIT_DIR/WORK_TREE/INDEX_FILE`; `PYTHONDONTWRITEBYTECODE=1`. Sem rede, sem sleep, sem data
absoluta. Versão sempre RELATIVA (> 0.16.0). Python 3.9+ (só stdlib).
Rodar: `cd campanhas/iter29/oraculo && python3 -m unittest -v test_iter29` (≈ 40 s).

D = defeito (falha no HEAD por ASSERÇÃO, nunca ERROR, pelo motivo do CA). R = controle (passa no HEAD; trava o que
não pode mudar e prova que a sonda mede — anti-vácuo). Todo CA tem ≥ 1 D e ≥ 1 R.

## RNF-03 — nenhum `dotnet` real; o `dotnet` FALSO

- **PATH sem dotnet real**: todo subprocesso do oráculo recebe um PATH em que cada diretório que tem `dotnet` vira um
  espelho (links para todos os outros programas dele, na mesma posição). O controle
  `test_ca07_controle_dotnet_falso_e_sonda` prova `command -v dotnet` → ausente.
- **`dotnet` falso** (`sh`, criado pelo teste num diretório temporário próprio e posto no INÍCIO do PATH): grava cada
  chamada numa linha de `dotnet-args.log` (argumentos separados por `\037`) e responde conforme o arquivo `modo`:

| chamada | modo | saída | exit |
|---|---|---|---|
| `dotnet --version` / `--info` / `--list-sdks` | qualquer | `10.0.100` | 0 |
| `dotnet <outro subcomando>` (build, restore…) | qualquer | — | 0 |
| `dotnet test …` | `vermelho` | `Failed Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` + `Failed!  - Failed: 1, Passed: 0, Skipped: 0, Total: 1` | 1 |
| `dotnet test …` | `nenhum` | `No test matches the given testcase filter …` | 0 |
| `dotnet test …` | `verde` | `Passed!  - Failed: 0, Passed: 1, Skipped: 0, Total: 1` | 0 |

- **Comando esperado** (sonda `has_filter`): alguma chamada com `test` nos argumentos e `--filter` seguido de
  `FullyQualifiedName~<id>` (ou `--filter=FullyQualifiedName~<id>`); argumentos extras (projeto, `--nologo`) livres.
- **"dotnet ausente"**: PATH sem o falso e sem o real.

## Fixtures (pessoa = Ana; flags en)

- **alvo Python** (base): alvo do emit gerado pela skill sob teste, árvore iniciada, `tests/test_ok.py` (verde),
  `tests/test_red.py` (vermelho), `accept/test_ac_1.py`, sprint `SPR-001` iniciada, commitado. Cada cenário clona.
  Sem `pyproject.toml` (é o alvo Python de hoje).
- **alvo .NET**: clone do alvo Python com TODO `.py` fora de `.swarm/` e `.claude/` apagado (src/, tests/, accept/) e
  `Billing.sln`, `src/Billing/Billing.csproj`, `src/billing/Discount.cs`, `src/billing/Frete.cs`,
  `tests/Billing.Tests/{Billing.Tests.csproj,DiscountTests.cs}`; sem `pyproject.toml`/`setup.py`/`setup.cfg`/
  `requirements.txt` (sem marcador Python). `config.json5` como instalado pela skill sob teste. BUG com
  `--allowed-path src/billing/Discount.cs --verify-cmd true`.
- **duas stacks**: clone do alvo Python + `pyproject.toml` na raiz + `src/Billing/Billing.csproj` (edge case).
- **config antigo**: `.swarm/harness/config.json5` com os `test_runners` EXATOS da 0.16.0 (pytest `arq.py::nome`,
  unittest pontilhado, `cmd:`) — o que um alvo instalado antes da entrega tem (F10).
- **espião**: `tests/test_espia.py` (unittest) que anexa uma linha num arquivo FORA do alvo ao rodar — prova que o id
  pontilhado rodou `python3 -m unittest`.
- **board plano**: `make_repo(with_state=True)` da skill sob teste + `add epic`/`epic activate`/`add feature` (aceite
  `accept.test_accept`, vermelho)/`feature ready`/`add story --type us`/`story ready`. Cada cenário clona.
- **mandato M5 ativo na árvore** (CA-02): `.swarm/.engine/autonomy.json` escrito pelo teste com a forma do
  `autonomy.start` (`state: ACTIVE`, `target`, `budget {tasks, attempts}`, `started_ts`, `counters`, `spent`,
  `escalation: null`) — ver Achados: `cs-state autonomy start` recusa na árvore.
- **alvo 0.16.0** (CA-09): gerado pela skill 0.16.0 REAL, árvore + sprint iniciada + 3 lições (`cs-mem correct`),
  convertido para .NET como acima, commitado; depois `cs.py upgrade --apply --include-emitted` pela skill sob teste e de
  novo (idempotência). O `--include-emitted` é exigido porque a ação `emit` escreve fora de `.swarm/`.

## CA-01 — save da árvore guarda e mostra a sessão (`TestCA01`)

Save com `--did FEZ-ANA-111 --next PROXIMO-ANA-222 --blocked BLOQ-ANA-333 --decision DECIDE-ANA-444`.

- D `test_ca01_save_grava_os_4_valores_no_carimbo`: RC 0, um carimbo NOVO em `.swarm/state/sessoes/` e o texto dele
  contém os 4 valores (o nome das chaves é livre). HEAD: as 4 ausentes (`session.py:585-589`, F1).
- D `test_ca01_load_mostra_antes_dos_8_blocos`: no `load` e no `additionalContext` do `load --brief`, os 4 valores
  aparecem ANTES da 1ª linha `## 1. `. HEAD: nenhum.
- D `test_ca01_episodio_sessao_salva`: `.swarm/memory/episodes.jsonl` tem uma linha com
  `sessão salva: fez FEZ-ANA-111; próximo PROXIMO-ANA-222` (o texto do board plano, `session.py:152-157`). HEAD: 0.
- D `test_ca01_recusa_como_no_board_plano`: para `--next ""`, sem `--next`, `--next` com quebra de linha e `--did` com
  241 caracteres, o RC da árvore = o RC do `cs-session save` do board plano (medido ao vivo); RC 1 não grava carimbo;
  RC 0 grava o valor numa linha só. HEAD: árvore RC 0 onde o plano dá 1 (`--next` vazio, sem `--next`, 241) e o
  `--next` não fica no carimbo. Ver Achados (quebra de linha).
- R `test_ca01_controle_8_blocos_e_check_com_argumentos`: com os argumentos, o carimbo tem os 8 blocos (títulos 1–5 de
  hoje), `save --check` sai 0 e o `load` tem as 8 linhas `## n. `.
- R `test_ca01_controle_save_sem_argumentos_igual_a_hoje` (edge cases): save sem argumentos grava o carimbo com as
  chaves EXATAS de hoje (`_generated_by, blocks, event_count, head, last_event_hash, saved_at`); o `load` desse carimbo
  (forma antiga) sai 0 com os 8 blocos; `save --check` sai 0. Os oráculos iter10/iter19 travam o resto (F3).

## CA-02 — commit e checkpoint da árvore não se perdem (`TestCA02`)

- D `test_ca02_commit_leva_so_o_carimbo_novo`: com `src/billing/pix.py` sujo, `save --did --next --commit` sai 0, o
  HEAD anda e `git show --name-only HEAD` = [o carimbo novo]; `pix.py` segue sujo. HEAD: não commita (F1).
- D `test_ca02_checkpoint_grava_carimbo_da_arvore`: mandato ativo + task US pela M2 (start → dispatch --manual →
  submit → verify → review PASS → accept): o accept sai 0, um carimbo novo em `sessoes/` contém `ACCEPTED` e o id da
  task (o did do checkpoint é `delegação <task>.d1 ACCEPTED`, `autonomy.py:289`), e o `load` mostra ambos antes dos 8
  blocos. HEAD: nenhum carimbo (F2).
- D `test_ca02_checkpoint_nao_grava_resume_do_board_plano`: no mesmo cenário, `.swarm/session/resume.json5` NÃO existe.
  HEAD: existe (F2).
- R `test_ca02_controle_save_sem_commit_nao_commita`: sem `--commit` o HEAD não anda.
- R `test_ca02_controle_board_plano_checkpoint_grava_resume` (RNF-02): no board plano, `autonomy start --feature
  FEAT-1` + task até ACCEPTED → `resume.json5` existe com `ACCEPTED` e `T-1`.

## CA-03 — lição ilegível nunca vira lista vazia (`TestCA03`)

Base: 5 lições do `dev-billing` por `cs-mem correct`. Arquivo `.swarm/state/memory/agents/dev-billing.json5`
truncado na metade (ou 0 bytes). Para cada comando: RC 1, a saída cita `dev-billing.json5` e um erro de parse
(`parse|json|ilegív|inválid|corromp|malformad|decod|truncad|vazio|expecting|line N|linha N|col…|unexpected`), e o
arquivo fica BYTE A BYTE igual (RNF-04).

- D `test_ca03_correct_com_arquivo_truncado`, `…correct_com_arquivo_vazio_0_bytes`, `…add`, `…retract`, `…archive`,
  `…check` (`--files src/billing/total.py --no-run`), `…revalidate`, `…inject`. HEAD: RC 0 (e o correct/add regravam:
  5 → 1), exceto `retract` (RC 1 "não encontrada", sem citar o arquivo) — F4.
- R `test_ca03_controle_arquivo_ausente_e_lista_vazia`: agente sem arquivo (`dev-web`): `inject` sai 0; `correct`
  cria o arquivo com 1 lição.
- R `test_ca03_controle_arquivo_valido_ganha_a_licao` (anti-vácuo): arquivo íntegro → `correct` sai 0 e 5 → 6.

## CA-04 — promoções ilegíveis também recusam (`TestCA04`)

Base: `cs-mem add --agent dev-billing --rule "nunca usar float para dinheiro da Ana" --promote` (+ 1 correct).
`.swarm/state/memory/promotions.json5` truncado. As 3 escritas de promoções (`mem.py:885` registrar, `:925`
reincidência de lição promovida, `:938` descartar): RC 1, cita `promotions.json5` e o erro de parse, promotions.json5
e o arquivo de lições byte a byte iguais (RNF-04).

- D `test_ca04_registrar_promocao` (`add --promote` de regra nova), `test_ca04_reincidencia_atualiza_a_proposta`
  (`add` da MESMA regra promovida → `_sync_promotion_count`), `test_ca04_descartar_promocao` (`retract` da lição
  promovida → `_discard_promotion`). HEAD: RC 0 (F5).
- R `test_ca04_controle_promocoes_validas`: com o arquivo íntegro, registrar sai 0 e a proposta entra.

## CA-05 — consolidate lê a árvore (`TestCA05`)

Cenário: feature + task US; 1ª tentativa review FAIL com achado (`cupom da Ana aplicado depois do frete dobra o
desconto em src/billing/coupons.py:1`) → reject → retry → 2ª tentativa review PASS → accept → close (commitado).

- D `test_ca05_consolidate_aprende_a_licao_da_task_rejeitada`: `cs-mem consolidate` sai 0 com `lessons_added ≥ 1`.
  HEAD: `{0, 0, 0}` (lê `.swarm/state/board.json5`, ausente — F6). A task fechada está na projeção com `status`
  ACCEPTED e `reviews` [FAIL com findings, PASS] (medido: o `lessons_from_task` tem o que ler).
- D `test_ca05_backfill_le_o_log_da_arvore`: sem `.swarm/memory/episodes.jsonl`, `episodes_backfilled > 0`. HEAD: 0.
- R `test_ca05_controle_premissa_da_arvore` (anti-vácuo): o achado da review FAIL está em `.swarm/events.jsonl`; os
  caminhos do board plano (`state/board.json5`, `state/events.jsonl`) não existem.
- R `test_ca05_controle_log_vazio_zero_sem_erro` (edge case): `.swarm/events.jsonl` com 0 bytes → RC 0 e
  `{0, 0, 0}`.
- R `test_ca05_controle_board_plano_igual_a_hoje` (RNF-02): a mesma história no board plano (com os episódios no
  lugar) → EXATAMENTE `{episodes_backfilled 0, lessons_added 1, promoted 0}` (medido no HEAD).

## CA-06 — teste que não roda nunca conta como vermelho (`TestCA06`)

"Recusa" = RC 1 no `new` OU no `start` (árvore) / no `add story` OU no `story ready` (plano), `events.jsonl` sem
mudança no passo que recusou, e a saída com o MOTIVO e os FORMATOS (`::`, `cmd:` e `.NET|dotnet`). Motivos:
sem runner = o id ou `resolv|runner|formato`; 127 = `127|não encontrad|não existe|ausente|not found`; 126 =
`126|não execut|sem permiss|permission`; nenhum caso = `nenhum caso|nenhum teste|não execut|no test matches|0 testes`
e SEM dizer que "passa".

Ids: sem runner = `TotalNuncaNegativo`; 127 = `cmd:programa-inexistente-da-ana --rode`; 126 =
`cmd:./scripts/repro-da-ana.sh` (arquivo 0644); nenhum caso = `cmd:dotnet test --filter
FullyQualifiedName~Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` com o dotnet falso em `nenhum`.

- D árvore (alvo Python): `test_ca06_arvore_bug_id_sem_runner_recusa`, `…bug_programa_ausente_127_recusa`,
  `…bug_nao_executavel_126_recusa`, `…bug_nenhum_caso_executado_recusa` (o dotnet falso foi chamado). HEAD: os 3
  primeiros `start` RC 0 / BRIEFED (`tree.py:92-94`, `:637-640`, F7); o "nenhum caso" recusa como "já passa hoje".
- D `test_ca06_arvore_fix_roda_o_proving_test`: BUG real (`tests.test_red`) + FIX `--proving-test` sem runner / 127 /
  nenhum caso → recusa em cada um. HEAD: RC 0 nos 3 (o FIX não roda o teste, `tree.py:657-658`, F9).
- D board plano: `test_ca06_plano_bug_recusa_com_motivo_e_formatos` (os 4 casos; HEAD: sem runner e nenhum caso
  recusam sem os formatos, 127 e 126 ficam READY) e `test_ca06_plano_fix_roda_o_proving_test` (BUG READY com
  `accept.test_accept`; FIX sem runner / 127 / nenhum caso; HEAD: sem runner recusa sem formatos, os outros READY).
- R `test_ca06_controle_arvore_bug_vermelho_de_verdade_aceito`: `tests.test_red` e `cmd:dotnet test …` (falso
  `vermelho`) → `start` RC 0; o falso registrou o filtro.
- R `test_ca06_controle_arvore_bug_verde_recusa_por_passar` (o DoR RODA o teste): `tests.test_ok` → RC 1 "já passa".
- R `test_ca06_controle_arvore_fix_com_teste_que_roda_aceito`: FIX com `--proving-test tests.test_red` → RC 0.
- R `test_ca06_controle_plano_bug_e_fix_vermelhos_aceitos`: BUG `accept.test_accept` e FIX que o cita → READY; BUG
  `tests.test_billing` (verde) → RC 1.

## CA-07 — id pontilhado num alvo .NET roda o dotnet (`TestCA07`)

Id: `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo`. Comando exigido: `dotnet test --filter
FullyQualifiedName~<id>` (sonda `has_filter` nos argumentos registrados).

- D `test_ca07_dor_id_pontilhado_roda_dotnet_test_filter`: falso `vermelho` → o filtro registrado e `start` RC 0.
- D `test_ca07_config_json5_antigo_tambem_roda_dotnet`: idem com o config.json5 da 0.16.0.
- D `test_ca07_dor_teste_net_verde_recusa_por_passar`: falso `verde` → filtro registrado e RC 1 "já passa".
- D `test_ca07_dor_nenhum_caso_recusa`: falso `nenhum` → filtro registrado e recusa de CA-06 (nenhum caso).
- D `test_ca07_dotnet_ausente_recusa_nunca_vermelho`: PATH sem dotnet → recusa de CA-06 citando `dotnet`.
- D `test_ca07_verify_test_id_roda_dotnet`: US com critério `AC-1|…|<id>` (vira `test:<id>` na M2) → `verify` com o
  falso `verde` registra o filtro e dá `verify PASS`.
- D `test_ca07_duas_stacks_id_pontilhado_pede_cmd`: `pyproject.toml` + `.csproj` em subpasta, BUG `tests.test_espia`
  → RC 1 citando `cmd:`, o espião NÃO rodou e o dotnet não foi chamado.
  HEAD (os 7): o id pontilhado roda `python3 -m unittest` (`hcore.py:957`, F8): nenhuma chamada ao dotnet; vermelho
  por ModuleNotFoundError aceito; no verify, `verify REPROVOU … exit=1`; nas duas stacks o espião roda e o BUG fica
  BRIEFED.
- R `test_ca07_controle_alvo_python_id_pontilhado_e_unittest` (RNF-02): alvo Python, `tests.test_espia` (vermelho) →
  RC 0, o espião rodou, o dotnet nunca foi chamado.
- R `test_ca07_controle_cmd_explicito_vence`: `cmd:dotnet test --filter …` no alvo .NET (falso `vermelho`) → RC 0 e
  o filtro registrado; `cmd:python3 -m unittest tests.test_red` nas duas stacks → RC 0.
- R `test_ca07_controle_dotnet_falso_e_sonda` (calibração): o falso responde 1/0/0 nos 3 modos e registra; a sonda
  casa o bom (`--filter X` e `--filter=X`), reprova a lista vazia e outro id; o PATH do oráculo não tem dotnet.

## CA-08 — os textos ensinam o formato que funciona (`TestCA08`)

Textos (os que mostram `--failing-test`/`--proving-test` no Escopo de escrita): `assets/templates/product-process.md`,
`assets/templates/state/new-story.md`, `assets/templates/state/new-task.md`, `references/harness.md`,
`docs/02-harness.md`, `docs/06-referencia-cli.md`, `docs/10-arvore-de-estado.md`. Conteúdo mínimo POR ARQUIVO (sem
travar redação): exemplo pytest `<arq>.py::<nome>`; `cmd:` seguido de comando ou `<…>`; exemplo .NET = id pontilhado
com ≥ 4 segmentos começando em maiúscula (ex.: `Contoso.Billing.Tests.DiscountTests.Total`) + a palavra `.NET` ou
`dotnet` no arquivo.

- D `test_ca08_textos_do_test_id_ensinam_os_formatos`. HEAD: os 7 sem `cmd:` e sem exemplo .NET; 6 sem `::`
  (`product-process.md` já tem `tests/test_boleto.py::…`) — F11.
- D `test_ca08_referencia_do_save_na_arvore`: a seção `#### \`cs-session save\`` de `docs/06-referencia-cli.md` cita
  `árvore`, `load` e `did`, `next`, `blocked`, `decision`. HEAD: só o `--help`.
- R `test_ca08_controle_textos_existem_e_sonda_reconhece` (calibração): os 7 mostram as flags; texto bom casa os 3
  formatos e a referência; texto vazio reprova.
- R `test_ca08_controle_doctest_de_comandos`: `scripts/doctests/tests/test_commands_parse.py` da skill sob teste
  verde (todo comando citado parseia na CLI real).

## CA-09 — a versão nova chega aos alvos (`TestCA09`)

- D `test_ca09_versao_e_uma_entrada_nova_no_catalogo`: `VERSION` > 0.16.0; `references/migrations.json5` com
  EXATAMENTE UMA entrada `to` > 0.16.0, `to` = VERSION, `version` do catálogo = VERSION, ações com `harness` e `emit`;
  `run.json5` do alvo com `skill_version` = VERSION. HEAD: `(0, 16, 0) not greater`.
- D `test_ca09_sessao_da_arvore_no_alvo_atualizado`: depois do upgrade, `save --did --next` → o `load` mostra os 2
  antes dos 8 blocos.
- D `test_ca09_id_pontilhado_net_sem_mudar_o_config`: config.json5 restaurado aos bytes de ANTES do upgrade; BUG com o
  id pontilhado (falso `vermelho`) → filtro registrado e `start` RC 0.
- D `test_ca09_textos_emitidos_novos`: `.claude/skills/new-task/SKILL.md` e `new-story/SKILL.md` do alvo com os 3
  formatos de CA-08.
- R `test_ca09_controle_events_e_licoes_intactos`: `events.jsonl` e `agents/dev-billing.json5` byte a byte iguais.
- R `test_ca09_controle_reaplicar_nao_muda`: o 2º `upgrade --apply` sai 0 e não muda arquivo (snapshot fora de .git).
- R `test_ca09_controle_alvo_0160_nao_roda_dotnet` (anti-vácuo): no alvo da 0.16.0, antes do upgrade, o id pontilhado
  não chama o dotnet; a skill antiga é mesmo 0.16.0.

## Achados medidos (para o tech-lead)

- **CA-01 × medida (quebra de linha)**: o CA diz "um valor com quebra de linha recusa como no board plano", mas o board
  plano NÃO recusa quebra de linha: `_one_line` (`session.py:112-118`) junta os espaços — `cs-session save --did
  'fez\nisso' --next 'prox\nlinha'` → RC 0, grava `did: "fez isso"`, `next: "prox linha"`. Recusa só vazio/ausente
  (`:131-135`) e > 240 caracteres. O oráculo trava "como no board plano" (mesmo RC, medido ao vivo; RC 0 ⇒ 1 linha no
  carimbo), não "recusa".
- **CA-02 × medida (mandato na árvore)**: `cs-state autonomy start --feature FEA-001 …` (e `--story US-001`) num alvo em
  árvore → RC 1 "inexistente (mandato é por Feature ou Story)" (`autonomy.py:58-60` só acha FEAT-/story do board
  plano). O checkpoint (`engine.py:1659-1662` → `autonomy.checkpoint`) só lê `.swarm/.engine/autonomy.json`; o `cs-auto`
  (mandato da árvore) não grava esse arquivo. O oráculo escreve o mandato ativo à mão (forma do `autonomy.start`); com
  ele o `validate --strict` reprova a assinatura — o oráculo não roda o validate nesse cenário.
- **CA-04 × medida ("aplica")**: nenhum comando em `scripts/` grava `applied: true` numa promoção (só `mem.py:884`
  grava `applied: False`). As 3 escritas do E2 são registrar, reincidência e descartar — são elas que o oráculo cobre.
- **PRÉ-EXISTENTE (CA-05)**: o `backfill_episodes` passa o evento cru (`type` `delegation.dispatch`, `epic.add`…) ao
  `episode_from_event`, que só reconhece a forma do episódio (`dispatch`, `add`…, `engine._episode_view`). Mesmo no
  board plano, sem `episodes.jsonl` o backfill reconstrói 0. Por isso o controle do board plano roda com os episódios
  no lugar; o D da árvore exige > 0 quando faltam.
- **CA-06 (nenhum caso por `cmd:`)**: na árvore o "nenhum caso" é medido com `cmd:dotnet test …` (o CA vale para
  qualquer `--failing-test`); pelo id pontilhado ele é medido no CA-07.

## Medição no HEAD (base.txt)

62 testes nos dois Pythons (`python3` 3.13 e `/usr/bin/python3` 3.9): 40 D FAIL, 22 R ok, 0 ERROR; a mesma
classificação teste a teste. Comando, data e o motivo de cada D em `base.txt`.
