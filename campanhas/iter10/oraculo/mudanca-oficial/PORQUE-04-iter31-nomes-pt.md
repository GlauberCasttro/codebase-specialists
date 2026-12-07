# PORQUÊ — mudança oficial 04 do oráculo iter10: nomes em português (iter31, fase 1)

Decisões: **D-65** (tudo o que se digita ou se reconhece no alvo em português, verbo + objeto; inglês aceito por baixo,
sem documentar), **D-67** (flags também em português; sugestões do motor em português), **D-73/D-74** (palavra comum
traduzida, jargão fica), **D-76** (uma mudança oficial por oráculo, só com as trocas da tabela única), **D-35** (iter10
fora do portão: comparação teste a teste contra o HEAD).

Fonte única das trocas: `nomes.json5` da iter31 (chaves `binarios`, `subcomandos.cs-state`, `valores.cs-state.new`,
`flags`, `skills`) e o mapa de renomeação §1–§3.

## Escopo (D-35)

Contra a entrega (python3): 32 falhas + 1 erro; contra o HEAD: 20 falhas + 1 erro. Entram só os **13 testes que passam
no HEAD e falham na cópia** (12). Os que já falhavam no HEAD ficam como estão.

| Teste | Classe | Linha da falha (cópia) | Evidência |
|---|---|---|---|
| TestCheckDoR.test_check_por_tipo | NOME | recusa diz `FIX sem --corrige <id do BUG>`; o teste procura `fixes` | CONFIRMADO |
| TestTiposDeTask.test_fix_sem_fixes_nao_comeca_e_com_fixes_comeca | NOME | idem | CONFIRMADO |
| TestGuard.test_alteracao_de_produto_sem_task_bloqueada_com_a_dica | NOME | `o bloqueio traz a dica mínima cs-state new task --tipo FIX --avulsa ...` (a saída do guard não é impressa: a forma exata pt é derivada da tabela) | SUSPEITA |
| TestSessao.test_session_3_sessao_nova_so_com_load_executa_o_passo_1 | NOME | `'cs-estado' not found in ('cs-state', 'cs-session') : cs-estado verificar FEA-001/01` | CONFIRMADO |
| TestSkillsEmitidas.test_emite_as_14_skills_e_cada_uma_cita_o_subcomando_real | TRAVA | `emit gera .claude/skills/board/SKILL.md` | CONFIRMADO (ausência); conteúdo SUSPEITA |
| TestSkillsEmitidas.test_consulta_e_model_invocable | TRAVA | idem (`board`) | CONFIRMADO |
| TestSkillsEmitidas.test_criacao_e_model_invocable_e_mostra_antes_via_dry_run | TRAVA | `.claude/skills/new-epic/SKILL.md` ausente | CONFIRMADO (ausência); conteúdo SUSPEITA |
| TestSkillsEmitidas.test_criacao_decide_dor_pelo_script_check | TRAVA | `.claude/skills/new-task/SKILL.md` ausente | CONFIRMADO (ausência); conteúdo SUSPEITA |
| TestSkillsEmitidas.test_mudanca_de_estado_nao_e_model_invocable | TRAVA | `.claude/skills/close-task/SKILL.md` ausente | CONFIRMADO |
| TestSkillsEmitidas.test_new_task_cita_chore_e_seu_dor | TRAVA | `new-task` ausente | CONFIRMADO (ausência); conteúdo SUSPEITA |
| TestSkillsEmitidas.test_skills_de_criacao_carregam_o_dor_do_tipo | TRAVA | `new-epic` ausente | CONFIRMADO (ausência); conteúdo SUSPEITA |
| TestSkillsEmitidas.test_skills_finas_sem_logica_do_motor | TRAVA | `board` ausente | CONFIRMADO (ausência); conteúdo SUSPEITA |

Total: 12 testes (4 NOME + 8 TRAVA, TestSkillsEmitidas inteira); 33 − 21 do HEAD = 12, todos falham só na cópia.

"Conteúdo SUSPEITA": a falha de hoje para na ausência do arquivo; o que o corpo da skill pt cita (`cs-estado criar
tarefa`, `--corrige`, `--verificacao`, `cs-estado conferir`) só se confirma rodando o oráculo patcheado. Se algum
desses testes seguir falhando depois da troca, ele sai deste patch e vira "possível regressão" (D-76).

## As trocas (linha do arquivo congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 59–61 | `HINT = "cs-state new task --tipo FIX --avulsa"`; `HINTS` com as formas en (`--type`, `--standalone`) | `HINT = "cs-estado criar tarefa --tipo FIX --avulsa"`; `HINTS = (HINT,)` | binarios `cs-state`; subcomandos `new→criar`; valores `new.task→tarefa`; flags `--type→--tipo`, `--standalone→--avulsa` (a dica emitida só pode ter o pt) |
| 606, 1459 | palavra exigida na recusa: `"fixes"` | `"--corrige"` | flags `--fixes→--corrige` |
| 1149 | basename do comando em `("cs-state", "cs-session")` | `("cs-estado", "cs-sessao")` | binarios `cs-state`, `cs-session` |
| 1201 | `tool == "cs-state"` | `tool == "cs-estado"` | binarios `cs-state` |
| 1496–1501 | `SKILLS_CLI` (14 skills en → `cs-state new epic|sprint|feature|task|story`, `close`, `reopen`, `park`, `move`, `board`) | `criar-epico|criar-sprint|criar-feature|criar-tarefa|criar-historia` → `cs-estado criar epico|sprint|feature|tarefa|historia`; `fechar-tarefa|feature|sprint|epico|historia` → `cs-estado fechar`; `reabrir-item` → `cs-estado reabrir`; `pausar-feature` → `cs-estado pausar`; `mover-item-do-quadro` → `cs-estado mover`; `quadro-de-trabalho` → `cs-estado quadro` | skills; subcomandos `new/close/reopen/park/move/board`; valores `new.*` |
| 1503–1505 | `CONSULTA`, `CRIACAO`, `MUDANCA` com os nomes en | os mesmos conjuntos com os nomes pt | skills |
| 1513–1516 | `DOR_FLAGS` chaves `new-*`; flag `--fixes` | chaves `criar-*`; `--corrige` | skills; flags `--fixes→--corrige` |
| 1598–1600 | `("new-task", "new-story", "new-feature")`; exige `cs-state check` no corpo | `("criar-tarefa", "criar-historia", "criar-feature")`; exige `cs-estado conferir` | skills; binarios; subcomandos `check→conferir` |
| 1603–1604 | skill `new-task`; exige `--verify-cmd` | `criar-tarefa`; exige `--verificacao` | skills; flags `--verify-cmd→--verificacao` (D-73) |
| 1630 | `("new-task", "new-story")` | `("criar-tarefa", "criar-historia")` | skills |
| 1634 | DoR de FIX cita `fixes` | cita `corrige` | flags `--fixes→--corrige` |

Execução: `cs()` e `sess()` chamam `state.py`/`session.py` direto, com os subcomandos e flags em inglês — seguem assim
(compatibilidade). Nada dentro da `.swarm/` muda de caminho (fase 2). `FLAG_EN` fica como está (só é consultado quando
o nome pt não está no texto).

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (299 `assert*`/`fail` antes e depois); nenhum `def test_*` removido ou
  renomeado (72 antes e depois); nenhum skip novo. A lista de dicas aceitas (`HINTS`) encolheu de 3 formas para 1
  (só a pt): ficou mais estrita.
- Dados gravados (`fixes:` no item, tipos `US/BUG/FIX/CHORE`, status) e os nomes dos parâmetros Python não mudam.
- `ESPEC.md`, `base.txt`, `legacy_flat/` e `test_upgrade_u1_u2.py` não mudam.

## Conferência

- Patch: `campanhas/iter10/oraculo/mudanca-oficial/04-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
  Aplicado numa cópia temporária do congelado: `patch -p1 --dry-run` e aplicação limpos; `python3 -m py_compile` OK.
- sha256 de `test_estado_arvore.py`: 20587f2a5f679db87637351ef5cfbd6775f2f0eec45f7fdbd16261cd33bc258e →
  81f2a73151119588954a94c2f1873ba7ae298b8dfa35dbb7706d44af863c95bc
- Não rodado contra a entrega (o oraculista não vê a cópia do corretor): o tech-lead roda o oráculo patcheado e tira
  do patch todo teste que seguir falhando (D-76).
