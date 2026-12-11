# Oráculo iter34 — o pacote instalado fecha o próprio ciclo sem furar o guard

Lei: CA-01..CA-08 de `.claude/state/features/iter34/FEATURE.md` (B-113, B-115, B-116, B-118..B-122). Teste:
`test_iter34.py` (mesma pasta), uma classe por CA (`TestCA01`..`TestCA08`). Tudo em subprocesso, nenhum módulo do
produto importado no processo do teste. Skill sob teste: `$CS_SKILL_DIR`, senão a raiz do projeto. Temporários por
`tempfile` (apagados). Pessoa nos fixtures: Ana. Python 3.9+ stdlib.

Rodar: `cd campanhas/iter34/oraculo && python3 -m unittest -v test_iter34`

## Cenários (fixtures)

- **alvo instalado**: `scripts/team/tests/synth.py` + `team.derive` (subprocesso) → `git init` + commit `init` →
  `cs.py init` → `cs.py harness install --git-hook --include-emitted` → commit `harness` (`--no-verify`, é fixture).
  O fluxo usa o que foi INSTALADO: `.swarm/motor/comandos/cs-estado`, `.claude/hooks/cs-guarda.sh <modo>` (payload na
  stdin, `CLAUDE_PROJECT_DIR` = alvo) e `.swarm/motor/harness/guard.py check-diff --staged` (o pre-commit).
- **primeiro commit pós-init** (CA-03): o alvo instalado SEM o commit `harness`; `acceptance.json5` de fixture
  (decision NO-GO, gates vazios; o `cs.py verify` real leva ~75 s e não muda o que se prova) + `cs.py approve --by Ana
  --decision NO-GO` real (grava `approvals.jsonl`) → `git add -A`.
- **task --rapida** (CA-04/05): sessão `trivial`, `adicionar tarefa --rapida --agent ops --caminho-permitido README.md
  --verificacao true`, `sessao executar`, `despachar --manual` (modelo recomendado), edição do README, `entregar` (ator
  ops), `verificar`, `aceitar`.
- **task da árvore** (CA-07): sprint iniciada, `criar task --tipo CHORE --agent ops` (README.md), `iniciar`,
  `despachar`, `entregar`, `verificar`, review PASS do gate `revisor`, `aceitar`.
- **modo autônomo** (CA-03, RNF-03): `.swarm/.engine/autonomy.json` com mandato ACTIVE (mesmo arranjo de
  `test_iter29_sessao`).
- **repo sem docs/** (CA-08): synth sem a pasta `docs/` e sem as entradas `docs/` do inventário, depois `derive`.
- **cópia da skill** (CA-01): `scripts/` (+ `references/`, `assets/`, `SKILL.md`, `VERSION`) com ou sem `tests/` e
  `evals/reference/`; `verify.gates.run_gates` dessa cópia contra um alvo git vazio.

## CA → teste → o que prova

| CA | Teste | Prova |
|---|---|---|
| CA-01 | `TestCA01.test_regra_de_inclusao_leva_tests_e_evals_reference` | `package.sh --dry-run --worktree`: FICA DE FORA sem `scripts/*/tests/`; ENTRA com `evals/reference/` |
| CA-01 | `TestCA01.test_pacote_sem_tests_e_evals_da_not_run_nunca_pass` | cópia sem `tests/`/`evals/` (pacote antigo): G3, G9–G12, G14–G16 `passed == false` e declaram `NOT_RUN` |
| CA-01 | `TestCA01.test_calibracao_pacote_com_tests_e_evals_mede` | cópia com `tests/` + `evals/reference/`: G9–G12, G14–G16 com `Ran N tests` (N ≥ 1) e sem NOT_RUN/ImportError (medir, não passar: o resultado da suíte é do produto), G3 sem "controle ausente" |
| CA-02 | `TestCA02.test_baseline_e_exame_em_validate_liberam_com_registro` | `current_stage = validate`; `Agent(general-purpose)` com description `validate.2 baseline <agente>` / `validate.3 exame <agente>` ⇒ pre-agent exit 0 e linha nova no ledger (kind ≠ block) citando `validate` |
| CA-02 | `TestCA02.test_negativo_agente_do_time_sem_briefed_segue_barrado` | `subagent_type = dev-billing` sem BRIEFED ⇒ exit 2 citando BRIEFED |
| CA-02 | `TestCA02.test_negativo_general_purpose_fora_da_faixa_segue_barrado` | general-purpose sem a faixa ⇒ exit 2 |
| CA-02 | `TestCA02.test_negativo_baseline_fora_do_validate_segue_barrado` | mesmo payload com `current_stage = finished` ⇒ exit 2 |
| CA-03 | `TestCA03.test_primeiro_commit_so_do_harness_e_aprovacoes_passa` | staged = install + `projeto/aprovacoes/*` ⇒ `check-diff --staged` exit 0 |
| CA-03 | `TestCA03.test_negativo_commit_misto_com_produto_segue_barrado` | + `src/billing/tax.py` ⇒ exit 1, `FORA: src/billing/tax.py` |
| CA-03 | `TestCA03.test_kill_switch_no_check_diff_libera_e_registra` | `CS_GUARD_OFF=1` no check-diff ⇒ exit 0 + linha `kind=killswitch` citando `check-diff` |
| CA-03 | `TestCA03.test_negativo_kill_switch_ignorado_no_modo_autonomo` | mandato autônomo ativo + `CS_GUARD_OFF=1` ⇒ exit 1 |
| CA-04 | `TestCA04.test_rapida_aceita_commita_e_fecha` | `--rapida` ACCEPTED ⇒ `check-diff --staged` do README exit 0; `fechar T-1 --resumo` exit 0; edição nova depois do fechar ⇒ exit 1 |
| CA-04 | `TestCA04.test_negativo_commit_antes_do_aceite_segue_barrado` | DISPATCHED ⇒ commit do README exit 1 |
| CA-04 | `TestCA04.test_negativo_rapida_em_classe_nao_trivial_segue_recusada` | sessão `feature` ⇒ `--rapida` exit 1 |
| CA-05 | `TestCA05.test_revisar_recusado_no_ledger_e_relatorio_alerta` | `sessao revisar` em EXECUTING (recusado, exit 1) ⇒ linha nova no ledger citando `S-1` e revis/review; `sessao relatorio` (classe trivial) exit 0 com "revisão tentada e recusada" |
| CA-05 | `TestCA05.test_negativo_final_review_segue_exigindo_pass` | sessão retriada `feature` ⇒ `sessao relatorio` exit 1 "review final PASS" |
| CA-06 | `TestCA06.test_principal_restore_staged_liberado` | principal: `git restore --staged README.md` (e com `--`) ⇒ pre-bash exit 0 |
| CA-06 | `TestCA06.test_negativo_restore_da_arvore_segue_barrado` | `git restore X`, `--staged --worktree`, `--worktree --staged`, `-W -S` ⇒ exit 2 |
| CA-06 | `TestCA06.test_negativo_subagente_sem_git` | subagente (`agent_id`) com `restore --staged` ⇒ exit 2 |
| CA-07 | `TestCA07.test_aceitar_manda_commitar_antes_de_fechar_e_cita_resumo` | saída do `aceitar`: "commit" antes de "fech…", `--resumo` + "obrigat…"; nenhuma linha manda commitar depois do fechar |
| CA-07 | `TestCA07.test_fechar_diz_que_o_commit_seguinte_e_so_do_estado` | commit do produto antes; saída do `fechar`: toda linha com "commit" fala de "estado", alguma com só/somente/apenas; nenhuma manda commitar depois do fechar |
| CA-08 | `TestCA08.test_sem_docs_architect_escreve_adr` | sem `docs/`: architect com `docs/adr/**`, Write e Edit; nenhum outro dono de `docs/adr` |
| CA-08 | `TestCA08.test_calibracao_com_docs_architect_escreve` | com `docs/`: território não vazio e Write (igual a hoje) |

## Contratos que o oráculo fixa (onde o CA não diz o formato)

- CA-01: "NOT_RUN" aparece no registro do gate (campo ou evidência), e o gate continua `passed: false`.
- CA-02: a faixa da fábrica é reconhecida por `subagent_type = general-purpose` + id de sub-etapa `validate.2`/`validate.3`
  na description + `execucao.json5.current_stage == "validate"`; o registro no ledger tem `kind` ≠ `block` e cita
  `validate`.
- CA-05: o texto do alerta contém "revisão tentada e recusada" (ou "revisao", sem acento) na saída de `sessao relatorio`.
- CA-07: verificação por padrão de texto (commit/fech/estado/só), não por frase literal.

## Natureza dos testes

- D (vermelho no HEAD, verde com a entrega): CA-01 (inclusão, NOT_RUN), CA-02 (positivo), CA-03 (primeiro commit,
  kill-switch), CA-04 (fluxo `--rapida`), CA-05 (ledger + alerta), CA-06 (positivo), CA-07, CA-08 (sem docs).
- R (controle, verde no HEAD e depois): todos os negativos e as calibrações — seguram o afrouxamento (RNF-02/03).
