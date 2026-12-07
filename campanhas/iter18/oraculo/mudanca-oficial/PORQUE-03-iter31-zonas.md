# PORQUÊ — mudança oficial 03 do oráculo iter18: `.swarm/` em zonas (iter31, fase 2)

Decisão: iter31 fase 2 (0.19.0), **CA-09..CA-13** — a `.swarm/` passa a ter UM layout só, em zonas
(`motor/`, `projeto/`, `trabalho/`, `regeneracao/`, `docs/`); o produto não lê o layout antigo (só o `upgrade`, pela
ação `mover-para-zonas`). **D-76**: uma mudança oficial por oráculo, só troca de caminho pelo mapa único; o que seguir
falhando depois da troca sai do patch e vira possível regressão.

Fonte única: `nomes.json5`, seção `pastas` (relativa a `.swarm/`, casa por prefixo de segmentos, o mais longo vence)
e mapa de renomeação §6.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte (chave do mapa) |
|---|---|---|---|
| 151 | `.swarm/team.json5` (fixture) | `.swarm/projeto/time.json5` | `team.json5` |
| 152-154 | `.swarm/facts/{rules,business_rules,glossary}.json5` (fixture) | `.swarm/projeto/fatos/...` | `facts` |
| 155 | `.swarm/knowledge/collision.json5` (fixture) | `.swarm/projeto/conhecimento/collision.json5` | `knowledge` |

Linhas trocadas: 5 (5 removidas / 5 acrescentadas). O oráculo não tem constante de caminho da `.swarm/`; a fixture
do `setUp` é o único lugar.

## Testes afetados (falhas na entrega: 22 FAIL)

Todos CAMINHO (fixture que grava o projeto sintético no layout antigo), CONFIRMADO: a saída mostra
`RECUSADO: team.json5 ausente: não dá para checar território (fail-closed)` no `cs-state start`/`check` (l.171, `ok`)
ou na asserção da dica de emenda (l.518, `assert_amend_hint`), porque o `state.py` 0.19.0 procura
`.swarm/projeto/time.json5`.

| Classe de teste | Testes | Linha da falha |
|---|---|---|
| TestR1TreeShaIgnoraArtefatoIgnorado | r1_controle_arvore_intacta_aceita, r1a_artefato_ignorado_regravado_nao_trava_o_accept, r1b_arquivo_rastreado_mudado_continua_recusando, r1b_files_changed_mudado_continua_recusando, r1c_nao_rastreado_nao_ignorado_continua_contando | 171 |
| TestR2ReverifySemImpasse | r2_accept_recusado_aponta_reverify, r2_reverify_com_arvore_intacta_recusado, r2_reverify_de_verified_sem_review, r2_reverify_invalida_reviews_quando_files_changed_mudaram, r2_reverify_preserva_reviews_quando_files_changed_iguais, r2_why_aponta_reverify | 171 |
| TestR5PreCommitSoDepoisDoAceite | r5_dispatched_barra, r5_regressao_accepted_aberta_libera, r5_regressao_estado_do_harness_liberado, r5_regressao_fechada_barra, r5_returned_barra, r5_reviewed_barra_caso_real, r5_verified_barra | 171 |
| TestR7AllowedPathsNaoETerritorioInteiro | r7_amend_sugerido_destrava, r7_regressao_arquivo_explicito_e_diretorio_estreito_passam | 171 |
| TestR7AllowedPathsNaoETerritorioInteiro | r7_glob_que_contem_o_territorio_recusado, r7_territorio_inteiro_recusado_no_start_e_no_check | 518 (`'emendar' not found` — a recusa é a do `team.json5 ausente`) |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def` removido ou renomeado (39 `def test_` antes e depois);
  nenhum skip novo.
- `git add ... .swarm` (l.157) e `check_staged(".swarm")` (l.482) ficam: a raiz `.swarm/` não muda; o R5 continua
  exigindo que o estado do harness (`.swarm/**`) seja liberado no pre-commit.
- `ENGINE = SCRIPTS/harness/engine` (l.43) é a fonte da skill, não a `.swarm/` do alvo.
- `ESPEC.md`, `base.txt` e `medir.py` não mudam.

## Conferência

- Patch: `campanhas/iter18/oraculo/mudanca-oficial/03-iter31-zonas.patch` (aplicar da raiz com `patch -p1`, depois
  da 02).
- sha256 `test_iter18.py`: 50c45caa186aca2da3872d4623ff0c8707aeef55000b1f814e0e6d06e8985fca →
  9e464c162fe77daf36cc59244bcef4326e76da87eb487eb7c980b26456835d1c
- Conferido: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado + `python3 -m py_compile` OK.
  Ainda NÃO rodado contra a cópia do corretor (o tech-lead roda, D-76).
