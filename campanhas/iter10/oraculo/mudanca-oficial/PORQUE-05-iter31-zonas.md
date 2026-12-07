# PORQUÊ — mudança oficial 05 do oráculo iter10: a `.swarm/` em zonas (iter31, fase 2)

Decisões: iter31 fase 2 (**CA-09..CA-13**: a `.swarm/` passa a ter UM layout, em zonas `motor/`, `projeto/`,
`trabalho/`, `regeneracao/`, `docs/`, `fonte/`; o produto 0.19.0 não lê o layout antigo, só o `upgrade` o lê),
**D-76** (uma mudança oficial por oráculo, só troca pela tabela única), **D-35** (iter10 fora do portão: comparação
teste a teste contra o HEAD).

Fonte única das trocas: `nomes.json5` da iter31, chave `pastas` (mapa antigo→novo relativo a `.swarm/`, casa por
prefixo de segmentos, o mais longo vence) e o mapa de renomeação §6. Os ids de zona gravados nos itens (`backlog`,
`state`, `archive`) e as chaves JSON **não** mudam (docs02 §1): só a pasta.

## Escopo (D-35)

Contra a entrega (python3): 51 falhas + 2 erros; contra o HEAD (`medicao-patch3/iter10.copia.txt`): 20 falhas + 1 erro.
Entram só os **32 testes que passam no HEAD e falham na entrega**. Os 21 que já falhavam no HEAD (`.json` × `.json5`
no nome do arquivo de item, D-35) ficam fora; as linhas de caminho deles foram trocadas junto (é o mesmo helper e o
mesmo mapa), mas eles continuam falhando pelo motivo antigo e não entram na contagem.

## Como (uma tradução, não 30 literais soltos)

- Novo bloco depois de `ZONES` (l.73 do congelado): `PASTAS` (só as chaves do mapa que este oráculo usa), `zonas(*parts)`
  (tradução por prefixo de segmentos, o mais longo vence), `sdr(*parts)` (caminho relativo ao alvo com `/`),
  `ZD` (pasta de cada zona) e `SESSOES`.
- `sd(root, *parts)` passa a traduzir pelo mapa: todo `sd(r, "state", ...)`, `sd(r, "events.jsonl")`,
  `sd(r, "INDEX.md")`, `os.walk(sd(root, z))` das zonas e `sd(r, "state", "sessoes", ...)` vão ao lugar novo sem
  mudar a chamada.
- Literais `"%s/<zona>/..." % SD` viram `"%s/..." % ZD["<zona>"]`.

## Trocas (linha do congelado → antigo → novo → chave do mapa)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 73 (+35 linhas) | — | `PASTAS`, `zonas()`, `sdr()`, `ZD`, `SESSOES` | `pastas` (subconjunto literal) |
| 151 | `os.path.join(root, SD, *parts)` | `os.path.join(root, SD, *zonas(*parts))` | `pastas` |
| 179, 203 | `startswith("state/sessoes")` | `startswith(SESSOES)` = `trabalho/sessao` | `state/sessoes` |
| 272 | `.swarm/team.json5` | `.swarm/projeto/time.json5` | `team.json5` |
| 273-275 | `.swarm/facts/{rules,business_rules,glossary}.json5` | `.swarm/projeto/fatos/...` | `facts` |
| 276 | `.swarm/knowledge/collision.json5` | `.swarm/projeto/conhecimento/collision.json5` | `knowledge` |
| 441 | `.swarm/backlog/epicos/...` | `.swarm/trabalho/backlog/epicos/...` | `backlog` |
| 443, 484, 498, 499, 508, 884, 1299 | `.swarm/state/...` | `.swarm/trabalho/estado/...` | `state` |
| 554 | `startswith(".swarm/backlog/")` | `startswith(".swarm/trabalho/backlog/")` | `backlog` (TRAVA) |
| 792-793 | `.swarm/<zona>/tasks/x.json5` (Write/Edit do modelo) | `.swarm/trabalho/{backlog,estado,arquivo}/tasks/x.json5` | `backlog`/`state`/`archive` |
| 794-795 | `mv/cp/rm/echo` em `.swarm/{archive,backlog,state}` | os mesmos comandos em `.swarm/trabalho/{arquivo,backlog,estado}` | idem |
| 900 | `startswith(".swarm/backlog/tasks/")` | `startswith(".swarm/trabalho/backlog/tasks/")` | `backlog` |
| 916, 1038 | `"%s/archive/%s" % (SD, p.split("/state/",1)[1])` | `"%s/%s" % (ZD["archive"], p.split(ZD["state"]+"/",1)[1])` | `archive`, `state` |
| 921 | `.swarm/archive/sprints/...` | `.swarm/trabalho/arquivo/sprints/...` | `archive` |
| 1232 | mensagem `%s/events.jsonl` | mensagem `.swarm/trabalho/eventos.jsonl` | `events.jsonl` |
| 1511 | `HAND_LOGIC`: `(backlog\|state\|archive)/` | `(backlog\|state\|archive\|trabalho/estado\|trabalho/arquivo)/` | `state`, `archive` (TRAVA: o nome novo da pasta também é "caminho de zona montado no texto") |
| 1536 | `.swarm/team.json5` (emit_target) | `.swarm/projeto/time.json5` | `team.json5` |
| 1538 | `.swarm/facts/<n>` | `.swarm/projeto/fatos/<n>`; `inventory.json5`/`graph.json5` → `.swarm/regeneracao/{inventario,grafo}.json5` | `facts`, `facts/inventory.json5`, `facts/graph.json5` |
| 1540 | `.swarm/knowledge/<n>` | `.swarm/projeto/conhecimento/<n>` | `knowledge` |

Pelas chamadas a `sd()` (sem mudar a linha): l.167 `events.jsonl` → `trabalho/eventos.jsonl`; l.825 `state/board.json5`
→ `trabalho/estado/board.json5` (o `sd(r, "board.json5")` da mesma linha não está no mapa e fica); l.827/928
`INDEX.md` → `trabalho/INDICE.md`; l.854, 904, 925-926, 941, 964, 995; l.1100 `state/sessoes/*.json5` →
`trabalho/sessao/*.json5`; l.1214-1217 (migrate, já falhava no HEAD) grava o board legado em `trabalho/estado/`, que é
onde o `migrate state-tree` da 0.19.0 o procura (`.swarm/trabalho/estado/board.json5 ausente` na saída).

Linhas trocadas: 30 removidas / 59 acrescentadas (35 delas são o bloco novo).

## Testes afetados (32; todos CONFIRMADOS pela linha da falha em `falhas/iter10.python3.txt`)

| Teste | Classe | Linha da falha |
|---|---|---|
| TestCheckDoR.test_check_por_tipo | CAMINHO | `team.json5 ausente: não dá para checar território` (fixture l.272) |
| TestChore.test_close_de_chore_exige_verify_cmd_verde | CAMINHO | idem, no `start SPR-001/01` |
| TestD012FeatureDrop.test_feature_drop_com_task_em_andamento_recusado | CAMINHO | idem |
| TestDryRun.test_dry_run_close_e_reopen | CAMINHO | idem |
| TestDryRun.test_dry_run_dos_new_bate_com_o_real | CAMINHO | `agente 'dev-billing' não existe em team.json` (fixture l.272) |
| TestDryRun.test_dry_run_start_park_move_promote | CAMINHO | `o comando real levou ao destino anunciado .swarm/trabalho/estado/...` — `tree_paths` andava em `.swarm/state` (l.192 via `sd`) |
| TestFechamento.test_archive_5_reopen_devolve_ao_state_com_historico | CAMINHO | `team.json5 ausente` |
| TestFechamento.test_close_sem_accept_e_recusado_nenhum_atalho | CAMINHO | idem |
| TestGuard.test_com_uma_task_avulsa_a_escrita_e_liberada | CAMINHO | idem |
| TestGuard.test_modelo_nunca_escreve_em_backlog_state_archive | CAMINHO | idem (e l.792-795 levadas às pastas novas) |
| TestIntegridade.test_arquivo_orfao_e_acusado | CAMINHO | ERROR `FileNotFoundError .../.swarm/state/tasks/2020-01-01-01-US-orfao.json5` (l.855) |
| TestIntegridade.test_eventos_sao_append_only | CAMINHO | `team.json5 ausente` |
| TestIntegridade.test_fechado_dentro_de_state_e_acusado | CAMINHO | idem |
| TestParalelismo.test_sem_arquivo_comum_despacham_em_paralelo | CAMINHO | idem |
| TestParalelismo.test_arquivo_comum_manda_a_segunda_para_a_wave_seguinte | CAMINHO | idem |
| TestParalelismo.test_par_do_not_parallelize_manda_para_a_wave_seguinte | CAMINHO | idem |
| TestSessao.test_session_3_sessao_nova_so_com_load_executa_o_passo_1 | CAMINHO | idem |
| TestSkillsEmitidas (8: emite_as_14, consulta, criacao_e_model_invocable, criacao_decide_dor, mudanca_de_estado, new_task_cita_chore, skills_de_criacao, skills_finas) | CAMINHO | `emit: team.json5 ausente: .../.swarm/projeto/time.json5` (emit_target l.1536) |
| TestTiposDeTask.test_bug_com_teste_vermelho_comeca | CAMINHO | `team.json5 ausente` |
| TestTiposDeTask.test_fix_sem_fixes_nao_comeca_e_com_fixes_comeca | CAMINHO | idem |
| TestTiposDeTask.test_fix_so_fecha_com_o_teste_do_bug_verde | CAMINHO | idem |
| TestTiposDeTask.test_us_sem_criterio_nao_comeca_e_com_criterio_comeca | CAMINHO | idem |
| TestUmaFeatureAtiva.test_avulsa_e_task_da_sprint_nao_contam_como_feature_ativa | CAMINHO | idem |
| TestCombinacoesInvalidas.test_feature_nao_iniciada_nunca_fica_em_state | CAMINHO | `[] is not true` (l.568): `mentions(..., "backlog")` andava em `.swarm/backlog` |
| TestCombinacoesInvalidas.test_feature_nunca_executa_fora_de_sprint | TRAVA | `feature --backlog nasce em backlog/: .swarm/trabalho/backlog/features/...` (l.554 exigia `.swarm/backlog/`) |

Contagem: CAMINHO 31 · TRAVA 1 · UPGRADE 0 · OUTRA 0. Nenhum teste deste oráculo roda `upgrade`.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (299 `self.assert*`/`self.fail` antes e depois); nenhum `def` removido ou
  renomeado (72 antes e depois); nenhum skip novo (1 antes e depois).
- A `HAND_LOGIC` fica mais larga só no que o mapa renomeou: o nome antigo da zona continua proibido no texto da skill e
  o nome novo da pasta passa a ser proibido também (mesma regra, layout novo).
- O alvo congelado de leitura `ITER4_TARGET/.specialists/state` (l.1258) e o fixture `legacy_flat/` continuam no layout
  antigo: são entrada.
- O docstring do módulo (l.10, "disco: <STATE_DIR>/{backlog,state,archive}/...") é prosa e não foi trocado.
- `test_upgrade_u1_u2.py` não está em `falhas/iter10.python3.txt` e não foi tocado.

## Limite

Os testes patcheados não foram rodados contra a 0.19.0 (a cópia do corretor está fora do escopo do oraculista): que as
32 falhas somem é dedução pela linha da falha e pelo mapa. Atrás do fixture podem aparecer falhas que o `setUp` hoje
esconde; o que não for caminho é possível regressão, não motivo para nova troca.
