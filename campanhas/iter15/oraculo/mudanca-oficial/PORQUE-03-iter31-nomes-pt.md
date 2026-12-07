# PORQUÊ — mudança oficial 03 do oráculo iter15: a trava de nomes se INVERTE (iter31, fase 1)

Decisões: **D-65** (substitui a D-07 no produto: skills e comandos em português, verbo + objeto; inglês aceito por
baixo, sem documentar), **D-67** (flags e sugestões em pt; upgrade apaga os nomes antigos), **D-69/D-70** (consultas só
com o substantivo), **D-74**, **D-76** (mudança oficial só com as trocas da tabela única), **D-35** (iter15 fora do
portão: comparação teste a teste contra o HEAD). B-100: as 5 skills humanas do modo autônomo saem.

Fonte única: `nomes.json5` da iter31 (`skills`, `skills_removidas`, `atos_humanos`, `subcomandos.cs-auto`,
`binarios`, `arquivos`, `skill_por_agente`) e o mapa §1 e §5.

## O que o oráculo faz hoje

A iter15 (0.9.0) trocou 6 nomes pt da 0.8.x por en (`RENAMES`, linha 55) e **proíbe** os pt (`OLD_NAME_RE`, linha 62)
nas fontes da skill e em todo arquivo gerado; compara o alvo gerado pela 0.8.x (extraído do git) com o gerado pela
skill sob teste; e exige os nomes en no CLAUDE.md, no kernel, no guia `MODO-DE-USO.md` e no upgrade.

## Por que muda

A D-65 inverte a direção: os nomes en passam a ser os antigos. Sem a mudança, o oráculo exige exatamente o que a iter31
aboliu (e proíbe `salvar-sessao`, `carregar-sessao`, `planejar-sprint`, que voltaram a ser os nomes atuais).

## A mudança

1. **Trava invertida, mesma força** (linhas 55–66): `RENAMES` vira en(0.9.0) → pt(iter31) pela tabela
   (`save-session→salvar-sessao`, `load-session→carregar-sessao`, `correct→registrar-licao`,
   `plan-sprint→planejar-sprint`, `new-epic→criar-epico`, `close-epic→fechar-epico`). `OLD_NAME_RE` passa a proibir os
   5 hifenizados en (`save-session|load-session|plan-sprint|new-epic|close-epic`) e `correct` como nome
   (`/correct`, `` `correct` ``, `name: correct`), e **continua** proibindo os da 0.8.x que seguem obsoletos
   (`new-epico`, `close-epico`, `/corrigir`, `` `corrigir` ``, `name: corrigir`). Só saem do proibido os 3 nomes pt que
   a tabela torna atuais.
2. **Alvo 0.8.x → atual** (`V08`, nova constante): o alvo legado continua sendo o da 0.8.x; cada skill dele mapeia para
   o nome atual composto pela tabela (`board→quadro-de-trabalho`, `close-task→fechar-tarefa`, `new-task→criar-tarefa`,
   `move→mover-item-do-quadro`, `reopen→reabrir-item`, `park→pausar-feature`, `auto-status→status-feature-autonoma`,
   `auto-plan|tick|report→planejar|avancar|relatorio-feature-autonoma`, `feature-autonoma→iniciar-feature-autonoma`,
   `corrigir→registrar-licao`, `new-epico→criar-epico`, `close-epico→fechar-epico`; `salvar-sessao`, `carregar-sessao`,
   `planejar-sprint` ficam). `OLD_08` guarda as 6 que a 0.8.x gera (a pré-condição do alvo legado não muda).
   `OBSOLETE` = en da 0.9.0 + nomes da 0.8.x que mudaram: nenhuma pasta gerada pode ter esses nomes.
3. **Upgrade (R2)**: o upgrade da 0.8.x troca as skills cujo nome mudou (`V08_CHANGED`) — antes só as 6; agora as 6
   que mudaram desde a 0.8.x mais as 20 en da mesma família (mais estrito). As 5 removidas (B-100) só precisam sair.
4. **Agente**: a skill por agente deixa de ser `<agente>-playbooks` e vira `seguir-roteiros-do-<agente>`
   (`skill_por_agente`); `skill_names` passa a excluir por esse prefixo, como excluía pelo sufixo.
5. **Kernel**: `.claude/orchestrator.md` → `.claude/orquestrador.md` (`arquivos`, mapa §5).
6. **O mapa pode citar os nomes antigos** (única troca que não é nome — PONTO PARA O FOUNDER): `SOURCE_EXEMPT` ganha
   `scripts/harness/engine/nomes.json5` e `scripts/harness/engine/nomes.py`, e a varredura do alvo gerado pula os
   arquivos `nomes.json5`/`nomes.py` (`MAP_FILES`). É o mesmo papel do `references/migrations.json5` já isento: o
   arquivo que guarda o mapa antigo→novo (a compatibilidade do inglês, D-65) não pode deixar de citar o antigo. A
   saída da cópia mostra o mapa citando os nomes (`scripts/harness/engine/nomes.json5:115`, `.swarm/harness/nomes.json5`).
7. **B-100 (REMOCAO-B100, PONTO PARA O FOUNDER)**: onde o oráculo exigia `/auto-approve` (pré-condição da família no
   guia, linha 720) e cada skill 0.8.x gerada (linha 350, que incluía as 5 humanas), passa a exigir que as 5
   (`auto-approve|amend|resolve|stop|abort`) **não** sejam geradas e que `status-feature-autonoma` mostre, em cada
   plataforma, o comando de terminal `cs-autonomo aprovar|emendar|resolver|parar|abortar` (CA-02 da iter31; nomes de
   `atos_humanos` + `subcomandos.cs-auto` + `binarios`).
8. O teste do catálogo 0.9.0 (linha 589) passa a ler `NAMES_090` (os en da 0.9.0): a entrada histórica não muda.

## Trocas por linha (arquivo congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 55–66 | `RENAMES` pt→en; `OLD_NAME_RE` proíbe `salvar-sessao|carregar-sessao|planejar-sprint|new-epico|close-epico`, `corrigir` | `RENAMES` en→pt; `OLD_NAME_RE` proíbe `save-session|load-session|plan-sprint|new-epic|close-epic|new-epico|close-epico`, `correct`/`corrigir`; + `NAMES_090`, `OLD_08`, `V08`, `V08_CHANGED`, `OBSOLETE`, `HUMAN_ACTS_PT`, `MAP_FILES` | `skills`, `skills_removidas`, `atos_humanos`, `subcomandos.cs-auto`, `binarios` |
| 71 | `SOURCE_EXEMPT` (3) | + `scripts/harness/engine/nomes.json5`, `nomes.py` | ver item 6 (founder) |
| 180, 188 | exclui `*-playbooks` | exclui `seguir-roteiros-do-*` | `skill_por_agente` |
| 218 | pasta com nome em `OLD` | pula `MAP_FILES`; pasta com nome em `OBSOLETE` | `skills` |
| 350–354 | `OLD.get(n, n)`; `n in OLD` | `V08.get(n, n)` (None = B-100); `n in OBSOLETE` | `skills`, `skills_removidas` |
| 360–361 | pré-condição com `OLD` | + checagem B-100 do `status-feature-autonoma`; pré-condição com `OLD_08` | B-100, `atos_humanos` |
| 393–396 | `/save-session`, `/load-session`, `/correct`, `/plan-sprint`; `.claude/orchestrator.md` cita `/correct` | `/salvar-sessao`, `/carregar-sessao`, `/registrar-licao`, `/planejar-sprint`; `.claude/orquestrador.md` cita `/registrar-licao` | `skills`; `arquivos` |
| 466–468 | `old_skill_paths` filtra por `OLD` | `p08_paths` filtra por `OLD_08` (pré-condição); `old_skill_paths` por `V08_CHANGED` | `skills` |
| 499–500 | pré-condição com `old_skill_paths`/`OLD` | `p08_paths`/`OLD_08` (mesma asserção) | — |
| 513, 524 | nova = `OLD[...]` | nova = `V08_CHANGED[...]`; removida (B-100) só precisa sair | `skills`, `skills_removidas` |
| 538, 547 | `for o in OLD` | `for o in OBSOLETE` | `skills` |
| 589 | `NEW_NAMES` | `NAMES_090` (histórico) | — |
| 720 | `NEW_NAMES + board, close-task, auto-status, auto-approve, feature-autonoma` | `NEW_NAMES + quadro-de-trabalho, fechar-tarefa, status-feature-autonoma, iniciar-feature-autonoma`; + as 5 humanas NÃO geradas | `skills`, `skills_removidas` (B-100) |
| 771–773 | `save-session` | `salvar-sessao` | `skills` |
| 776–777 | `board`, `/board` | `quadro-de-trabalho`, `/quadro-de-trabalho` | `skills` |
| 782, 789, 807, 812 | `close-task` | `fechar-tarefa` | `skills` |

## Testes afetados (D-35: só os que passam no HEAD e falham na cópia — 13)

Cópia: 15 falhas; HEAD: 4 (`test_renomeadas_mantem_politica_argumento_e_comando`, `test_write_regenera_e_preserva_o_resto`,
`test_controle_copia_intacta_passa`, `test_check_verde_na_skill`). Os 2 primeiros falham nos dois: ficam como estão
(D-35), embora as constantes que leem mudem; os 2 últimos falham só no HEAD.

| Teste | Classe | Linha da falha (cópia) | Evidência |
|---|---|---|---|
| TestR1FontesDaSkill.test_nenhum_nome_antigo_em_template_doc_guia_ou_codigo | TRAVA | `MODO-DE-USO.md:187: planejar-sprint` … `scripts/harness/engine/nomes.json5:115` | CONFIRMADO |
| TestR1InitProjetoNovo.test_cada_plataforma_tem_os_nomes_novos_no_lugar_dos_antigos | TRAVA + REMOCAO-B100 | `claude-code: auto-abort (0.8.x: auto-abort) não gerada` … `board … não gerada`, `nome antigo gerado: .claude/skills/salvar-sessao` | CONFIRMADO |
| TestR1InitProjetoNovo.test_claude_md_e_orchestrator_citam_os_novos | TRAVA | `'/save\-session(?![\w-])' not found` (CLAUDE.md cita `revisor`, nomes pt) | CONFIRMADO |
| TestR1InitProjetoNovo.test_nenhum_nome_antigo_em_nenhum_arquivo_gerado | TRAVA | `specialists.mk: ['carregar-sessao', 'salvar-sessao']`, `.swarm/harness/nomes.json5` | CONFIRMADO |
| TestR2UpgradeDe08.test_plano_lista_a_troca_e_nao_escreve | TRAVA | `plano não cita a criação de .claude/skills/save-session/SKILL.md` | CONFIRMADO |
| TestR2UpgradeDe08.test_apply_remove_as_pastas_antigas_do_manifesto_e_cria_as_novas | TRAVA | `nova não gerada: .claude/skills/load-session/SKILL.md`; `SKILL.md antiga sobrou: .claude/skills/carregar-sessao/SKILL.md` | CONFIRMADO |
| TestR2UpgradeDe08.test_apply_emit_validate_verde_sem_orfao_e_sem_nome_antigo | TRAVA | `manifesto ainda lista nome antigo` (`.claude/skills/carregar-sessao/SKILL.md`) | CONFIRMADO |
| TestR3GuiaGeradoDoCodigo.test_precondicao_verdade_tem_todas_as_familias | NOME + REMOCAO-B100 | `'save-session' not found in {…'carregar-sessao'…}` | CONFIRMADO |
| TestR3GuiaGeradoDoCodigo.test_guia_cobre_cada_skill_gerada_com_quem_roda_e_argumento | NOME | `faltando no guia: /seguir-roteiros-do-dev-billing` | CONFIRMADO |
| TestR3CheckReprovaDivergencia.test_reprova_skill_faltando | NOME | `linha de /save-session não achada no bloco` | CONFIRMADO |
| TestR3CheckReprovaDivergencia.test_reprova_skill_sobrando | NOME | `linha de /board não achada no bloco` | CONFIRMADO |
| TestR3CheckReprovaDivergencia.test_reprova_politica_de_quem_roda_trocada | NOME | `linha de /close-task não achada no bloco` | CONFIRMADO |
| TestR3CheckReprovaDivergencia.test_tabela_vem_do_codigo | NOME | `'close-task' not found` (a saída nomeia `/fechar-tarefa`) | CONFIRMADO |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (`assert*`/`fail`/`errs.append`: 92 → 94, as 2 novas são do B-100);
  nenhum `def test_*` removido ou renomeado (28 → 28); nenhum skip novo.
- A força da trava: proíbe os nomes que a tabela troca (os 6 en da 0.9.0) e os da 0.8.x ainda obsoletos; o R2 passa a
  cobrir todas as skills da 0.8.x cujo nome mudou (mais estrito que as 6).
- Exceção explícita (item 6): os arquivos do mapa `nomes.json5`/`nomes.py` ficam isentos da varredura, como já era o
  catálogo `migrations.json5`.
- O alvo legado (skill 0.8.x extraída do git), `USER_OUTSIDE_MANIFEST`, `HUMAN_IN_GENERATED`, R4, `ESPEC.md` e
  `base.txt` não mudam. Caminhos dentro da `.swarm/` não mudam (fase 2).

## Conferência

- Patch: `campanhas/iter15/oraculo/mudanca-oficial/03-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
  Aplicado numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_iter15.py`: 086a75bf3f7cacec206a2e48bcb54c07db2d5e6eb592fb4c64e605babbef5a14 →
  58010ec1423141fc8b69d3ba1f1d64909a17bef8911bac3b512150c53d172ac8
- Não rodado contra a entrega (o oraculista não vê a cópia do corretor): o tech-lead roda o oráculo patcheado; teste que
  seguir falhando sai do patch e vira "possível regressão" (D-76).

## 2ª rodada (D-78)

Resíduo medido pelo tech-lead: 5 testes. Classificação (CONFIRMADO: asserção lida + linha da falha na saída completa):

- `TestR1InitProjetoNovo.test_cada_plataforma_tem_os_nomes_novos_no_lugar_dos_antigos` → "claude-code:
  dev-billing-playbooks (0.8.x: dev-billing-playbooks) não gerada". **P**: a 1ª rodada trocou a exclusão de
  `skill_names` de `*-playbooks` para `seguir-roteiros-do-*`, e a skill por agente da 0.8.x passou a ser comparada pelo
  nome antigo; faltava o par do mapa §1 (`<agente>-playbooks` → `seguir-roteiros-do-<agente>`, nomes.json5
  `skill_por_agente`).
- `TestR3CheckReprovaDivergencia.test_write_regenera_e_preserva_o_resto` → "linha de /correct não achada no bloco".
  **P**: `_row_line("correct")` procurava a linha da skill antiga (`correct` → `registrar-licao`, nomes.json5 `skills`).
- `TestR1FontesDaSkill.test_nenhum_nome_antigo_em_template_doc_guia_ou_codigo`,
  `TestR1InitProjetoNovo.test_nenhum_nome_antigo_em_nenhum_arquivo_gerado`,
  `TestR2UpgradeDe08.test_apply_emit_validate_verde_sem_orfao_e_sem_nome_antigo` → `references/ARCHITECTURE.md:367
  new-epic`, `docs/02-harness.md:482 new-epic`, `docs/03-memoria-e-licoes.md:127,150 /correct`, `` `correct` ``,
  `scripts/memory/mem.py:23,1195 /correct`, `scripts/harness/engine/cmds.py:755 /correct` (e o `mem.py`/`cmds.py`
  instalados). **OUTRA** (texto do produto com nome antigo; NÃO patcheado — é o ciclo de texto da D-78 item 5).

| linha (patcheado) | antes (1ª rodada) | depois | motivo |
|---|---|---|---|
| 83-84 | isenção de `nomes.json5`/`nomes.py` por NOME de arquivo (qualquer pasta) | `MAP_PATHS = (".swarm/harness/nomes.json5", ".swarm/harness/nomes.py")` | F-2 — isenção por caminho exato, como a do `migrations.json5` |
| 260 | `if parts[-1] in MAP_FILES: continue` | isenta só se o caminho termina em `/.swarm/harness/nomes.json5` ou `/.swarm/harness/nomes.py` | F-2 |
| 215 | `skill_names` exclui só `seguir-roteiros-do-*` | exclui as duas formas da skill por agente (`*-playbooks`, `seguir-roteiros-do-*`), como a 0.8.x já ficava fora | P |
| 221-235 | (novo) | `AGENT_SKILL_OLD/NEW` e `agent_skill_names(target, platform, gen=False)` | P |
| 413-419 | (novo) | para cada `<agente>-playbooks` gerado pela 0.8.x (com marcador), exige `seguir-roteiros-do-<agente>` no alvo novo; reprova `*-playbooks` gerado no alvo novo | P (asserção a mais) |
| 864 | `self._row_line("correct")` | `self._row_line("registrar-licao")` | P |

Fontes da skill: a isenção por caminho exato (`scripts/harness/engine/nomes.json5`, `scripts/harness/engine/nomes.py`)
já estava na 1ª rodada (`SOURCE_EXEMPT`, :96-97) e fica. D-78 item 3 (B-100) conferido no patch: `V08` mapeia as 5
`auto-*` humanas para `None` (saem; `OBSOLETE` reprova se forem geradas) e o teste exige `cs-autonomo
aprovar|emendar|resolver|parar|abortar` na `status-feature-autonoma` — fica como está.

- Nenhum `def test_*` removido/renomeado (28); asserções 66 → 67; nenhum skip novo.
- sha256 de `test_iter15.py` (congelado → patch completo desta rodada):
  086a75bf3f7cacec206a2e48bcb54c07db2d5e6eb592fb4c64e605babbef5a14 →
  aa4e77285901d303c8739653c4534250958ea093f6d76c24f16c817aa95dfb5c
- Patch regenerado a partir do congelado ORIGINAL; `patch -p1 --dry-run` e aplicação limpos; `py_compile` OK (python3 e
  3.9). Não rodado contra a entrega (é do tech-lead).
