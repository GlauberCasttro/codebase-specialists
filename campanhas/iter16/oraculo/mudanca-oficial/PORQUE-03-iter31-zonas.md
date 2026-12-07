# PORQUÊ — mudança oficial 03 do oráculo iter16: `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (0.19.0), **CA-09..CA-13** — a `.swarm/` passa a ter UM layout só, em zonas
(`motor/`, `projeto/`, `trabalho/`, `regeneracao/`, `docs/`); o produto não lê o layout antigo (só o `upgrade`, pela
ação `mover-para-zonas`). **D-76**: uma mudança oficial por oráculo, só troca de caminho pelo mapa único; o que seguir
falhando depois da troca sai do patch e vira possível regressão.

Fonte única: `nomes.json5`, seção `pastas` (relativa a `.swarm/`, casa por prefixo de segmentos, o mais longo vence)
e mapa de renomeação §6.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 147 | `.swarm/facts/graph.json5` | `.swarm/regeneracao/grafo.json5` | `facts/graph.json5` (prefixo mais longo vence `facts`) |
| 382 | `.swarm/panel/<agente>.json5` (na mensagem de recusa) | `.swarm/regeneracao/painel/<agente>.json5` | `panel` |
| 547 | `.swarm/facts` (pasta de `rationale.json5`/`index.json5`) | `.swarm/projeto/fatos` | `facts` |
| 652 | `.swarm/probes/reports/<agente>.json5` | `.swarm/regeneracao/sondas/reports/<agente>.json5` | `probes` |
| 720 | `.swarm/team.json5` (fixture) | `.swarm/projeto/time.json5` | `team.json5` |
| 721-723 | `.swarm/facts/{rules,business_rules,glossary}.json5` (fixture) | `.swarm/projeto/fatos/...` | `facts` |
| 724 | `.swarm/knowledge/collision.json5` (fixture) | `.swarm/projeto/conhecimento/collision.json5` | `knowledge` |
| 897 | `.swarm/facts/graph.json5` | `.swarm/regeneracao/grafo.json5` | `facts/graph.json5` |
| 342, 343, 376, 419, 444, 446, 455 (rodada 5) | `.swarm/tmp/<x>.json5` (rascunhos da U3, entrada de `--file`) | `.swarm/trabalho/temporario/<x>.json5` | `tmp` → `trabalho/temporario` |

Linhas trocadas: 17 (17 removidas / 17 acrescentadas). O oráculo não tem constante de caminho da `.swarm/`; cada
uso foi trocado no lugar.

## Testes afetados (falhas na entrega: 11 FAIL + 4 ERROR = 15)

| Teste | Classe | Evidência |
|---|---|---|
| TestU1BomGrafoDoScan (setUpClass) | CAMINHO | FileNotFound `.swarm/facts/graph.json5` (l.147) — CONFIRMADO |
| TestU12NamespaceEmStringCSharp (setUpClass) | CAMINHO | FileNotFound `.swarm/facts/graph.json5` (l.897) — CONFIRMADO |
| TestU8aU10Sondas (setUpClass) | CAMINHO | FileNotFound `.swarm/facts/rationale.json5` (l.548, via l.547) — CONFIRMADO |
| TestU11CopiaDoExameComPainelPendente.test_copia_fica_com_painel_pendente_e_sai_depois_do_painel | CAMINHO | FileNotFound `.swarm/probes/reports/dev-billing.json5` (l.652) — CONFIRMADO |
| TestU3RefinoNoFastSemPainel.test_conserto_de_existencia_sem_painel_continua | TRAVA | l.382: `'.swarm/panel/dev-billing.json5' not found` — CONFIRMADO |
| TestU3RefinoNoFastSemPainel.test_exame_aprovado_nao_abre_refino | TRAVA | idem — CONFIRMADO |
| TestU3RefinoNoFastSemPainel.test_refino_e_unico_por_ciclo_reprovado | TRAVA | idem — CONFIRMADO |
| TestU3RefinoNoFastSemPainel.test_reprovacao_de_outro_agente_nao_abre_refino | TRAVA | idem — CONFIRMADO |
| TestU3RefinoNoFastSemPainel.test_sem_ciclo_sem_falta_rt4_sem_painel_recusada | TRAVA | idem — CONFIRMADO |
| TestU5CheckDiffDepoisDoAceite (6 testes: aceita_e_aberta_libera_no_pre_commit_staged, aceita_e_aberta_libera_os_allowed_paths, aceita_mas_arquivo_fora_continua_barrado, briefed_ou_ready_barra, fechada_barra, guard_off_nao_afeta_o_check_diff) | CAMINHO (fixture no layout antigo) | l.745: `cs-state start` → 1, `team.json5 ausente: não dá para checar território` — CONFIRMADO |

Total: 4 ERROR (CAMINHO) + 5 FAIL (TRAVA) + 6 FAIL (CAMINHO) = 15.

### Possível regressão que o patch NÃO resolve (para o tech-lead)

Os 5 testes TRAVA da U3 continuarão falhando com o caminho novo: a recusa da entrega imprime
`.swarm/regeneracao/paineldev-billing.json5` — falta a `/` entre `painel` e o nome do agente (saída do oráculo,
linhas 125/139/151/163/176 da falha). O caminho exigido (`.swarm/regeneracao/painel/dev-billing.json5`) é o do mapa;
a mensagem do produto está errada. CONFIRMADO pela linha da falha; não é caminho do oráculo.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def` removido ou renomeado (49 `def test_` antes e depois);
  nenhum skip novo.
- (rodada 5) Os rascunhos `.swarm/tmp/*.json5` da U3, que na rodada 1 ficaram como estavam porque os testes passavam,
  foram trocados por `.swarm/trabalho/temporario/` pelo mapa. Com o porteiro da D-85, o produto trata uma `.swarm/tmp/`
  existente como layout antigo e recusa com "rode cs.py upgrade", e isso é o correto. Os 8 testes da
  TestU3RefinoNoFastSemPainel falhavam por esse caminho na medição final. Nenhuma asserção mudou.
- Docstrings/comentários (l.11, 139, 335) não foram tocados.
- `ENGINE = SCRIPTS/harness/engine` (l.681) é a fonte da skill, não a `.swarm/` do alvo.
- `ESPEC.md`, `base.txt` e `medir.py` não mudam.

## Conferência

- Patch: `campanhas/iter16/oraculo/mudanca-oficial/03-iter31-zonas.patch` (aplicar da raiz com `patch -p1`).
- sha256 `test_uso_real.py`: 17157a6202ed2ce25ed7a1c5bb90853a8ff4ed71656bb92946ef781c564ed1f3 →
  123885d42c045d4dc7cd81b812fbff817e6e427c31a21f5c2bfe959759be9ddd
- Conferido: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado + `python3 -m py_compile` OK.
  Ainda NÃO rodado contra a cópia do corretor (o tech-lead roda, D-76).
