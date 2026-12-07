# PORQUÊ — mudança oficial 04 do oráculo iter15: zonas da `.swarm/` (iter31, fase 2)

Decisão: iter31 fase 2 (0.19.0), **CA-09..CA-13** — a `.swarm/` passa a ter zonas e o produto tem UM layout só (só o
`upgrade` lê o antigo, pela ação `mover-para-zonas`). Fonte única dos caminhos: `nomes.json5` chave `pastas` e o mapa
de renomeação §6. Só troca de caminho. Os NOMES das skills geradas (D-07, guardado por este oráculo) não são tocados.

Regra do alvo antigo: o alvo 0.8.x PRISTINO que o R2 constrói (`old_target()`, gerado pela skill 0.8.x) é a ENTRADA do
upgrade e continua no layout antigo — por isso `manifest_paths` ganha o caminho como parâmetro e a pré-condição lê o
manifesto 0.8.x pelo caminho antigo, explícito (`MANIFEST_REL_08`). Tudo o que é lido DEPOIS do upgrade, ou de alvo
gerado pela skill atual, usa o caminho novo.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (`pastas`) |
|---|---|---|---|
| 84 | `MAP_PATHS` = `.swarm/harness/{nomes.json5,nomes.py}` | `.swarm/motor/harness/…` | harness |
| 355-356 | `manifest_paths(target)` lê `.swarm/emit/manifest.json5` | `manifest_paths(target, rel=MANIFEST_REL)`; `MANIFEST_REL` = `.swarm/regeneracao/manifesto-emit.json5`; `MANIFEST_REL_08` = o antigo, só para o alvo 0.8.x | emit/manifest.json5 |
| 525 | `manifest_paths(src)` (alvo 0.8.x) | `manifest_paths(src, MANIFEST_REL_08)` — continua lendo o antigo (entrada do upgrade) | — (alvo antigo fica) |
| 609 | scan `.swarm/bin` depois do upgrade | `.swarm/motor/comandos` | bin |
| 610 | scan `.swarm/harness` depois do upgrade | `.swarm/motor/harness` | harness |
| 638 | `.swarm/run.json5` depois do upgrade | `.swarm/projeto/execucao.json5` | run.json5 |
| 893 | `.swarm/team.json5` (fixture R4, skill atual) | `.swarm/projeto/time.json5` | team.json5 |
| 901 | `.swarm/facts/rules.json5` (fixture R4) | `.swarm/projeto/fatos/rules.json5` | facts |
| 959 | `.swarm/territories/dev-billing.json5` | `.swarm/projeto/contexto/territorios/dev-billing.json5` | territories |

| 961-968 (rodada 3) | candidatos `src/billing/AGENTS.md` ou território; `MAIS_RE` só no AGENTS.md | + `.swarm/projeto/contexto/src/billing.md` como candidato; `MAIS_RE` exigido em cada contexto aninhado que existir (o antigo `src/billing/AGENTS.md` fica como alternativa) | mapa §6: `src/**/AGENTS.md` aninhados → `projeto/contexto/<pasta>.md` |

Linhas trocadas: 12 removidas / 22 acrescentadas.

## Rodada 3

`TestR4InvariantesAlemDoOrcamento.test_codex_nested_ou_territorio_tambem_corta` (test_iter15.py:965-968): o emit
0.19.0 grava o contexto aninhado do Codex em `.swarm/projeto/contexto/src/billing.md` (diagnóstico do tech-lead, com a
linha "Mais N invariante(s)…"). O caminho novo entra como candidato e recebe a MESMA asserção `MAIS_RE` que o
`AGENTS.md` aninhado recebia; os candidatos antigos ficam como alternativas. Fonte: mapa de renomeação §6 (a regra não
está em `nomes.json5 pastas` — a lacuna apontada na rodada 1 foi resolvida pela linha do §6). CAMINHO, CONFIRMADO pelo
diagnóstico; não medido por mim.

Linhas 609/610/638 pertencem a testes de classe UPGRADE (abaixo): a troca NÃO conserta a falha deles; só alinha onde o
teste procura o resultado DEPOIS do upgrade, para que, quando o upgrade passar, a checagem não fique vazia (varrer uma
pasta antiga inexistente devolveria `[]` e enfraqueceria o teste).

## Testes afetados (8 falhas na entrega: 6 FAIL + 2 ERROR; na fase 1 estava 28/28)

| Teste | Classe | Evidência |
|---|---|---|
| TestR4InvariantesAlemDoOrcamento (setUpClass) | CAMINHO (fixture) | l.894 FileNotFound `.swarm/team.json5` — CONFIRMADO |
| TestR4PoucosInvariantesSemCorte.test_sem_linha_mais_quando_cabe | CAMINHO (fixture) | idem — CONFIRMADO |
| TestR1InitProjetoNovo.test_nenhum_nome_antigo_em_nenhum_arquivo_gerado | CAMINHO (isenção exata do mapa en→pt) | l.448: acusados `.swarm/motor/harness/nomes.py` e `nomes.json5`, que são o mapa isento em `MAP_PATHS` (ainda no caminho antigo) — CONFIRMADO |
| TestR2UpgradeDe08.test_apply_remove_as_pastas_antigas_do_manifesto_e_cria_as_novas | UPGRADE | `upgrade recusado … não passa em harness validate --strict ANTES da migração de formato (state-format)`: `board ausente: …/.swarm/trabalho/estado/board.json5` — CONFIRMADO; não patcheado |
| TestR2UpgradeDe08.test_apply_emit_validate_verde_sem_orfao_e_sem_nome_antigo | UPGRADE | idem — CONFIRMADO |
| TestR2UpgradeDe08.test_apply_preserva_pasta_do_usuario_fora_do_manifesto | UPGRADE | idem — CONFIRMADO |
| TestR2UpgradeDe08.test_apply_preserva_arquivo_humano_dentro_de_pasta_gerada | UPGRADE | idem — CONFIRMADO |
| TestR2UpgradeDe08.test_apply_grava_versao_e_e_idempotente | UPGRADE | idem — CONFIRMADO |

OUTRA: nenhuma.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (66 `self.assert*` antes e depois); nenhum `def` removido ou renomeado
  (28 `def test_*` antes e depois); nenhum skip novo (contagem de `skip` igual).
- A isenção do mapa en→pt continua no caminho EXATO onde o motor o instala (D-78 item 2), só que no lugar novo.
- O alvo 0.8.x não é tocado: continua gerado pela skill 0.8.x, no layout antigo.
- `cited_bins` (l.239-240, regex `.swarm/bin/`) NÃO foi trocado: compara os comandos citados na 0.8.x com os da atual
  e o teste que o usa (`test_renomeadas_mantem_politica_argumento_e_comando`) passa na entrega; trocar o prefixo
  esvaziaria o lado 0.8.x. Fica registrado como ponto para o tech-lead (a comparação, com o prefixo antigo, não
  enxerga os comandos da 0.19.0).
- Nomes de skill (D-07) intactos.
