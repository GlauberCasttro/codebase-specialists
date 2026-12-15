# Oráculo iter35 (0.21.0) — árvore canônica do harness no alvo (D-92, B-112, B-123) + conferência do instalado (B-130, D-101)

Escrito por agente separado (quem testa não constrói), a partir dos CA-01..CA-09 do `FEATURE.md` e dos achados F1–F10
da E2. O tech-lead congela `ESPEC.md` e `test_iter35.py` (`oracle freeze`).

Exercita a skill num alvo REAL: fixture do emit da skill sob teste (`scripts/emit/tests/fixture.py:make_repo`, num
subprocesso) + `git init/commit` + `cs.py init` + `harness install --include-emitted --git-hook` + `emit
--include-emitted`, e os comandos INSTALADOS no alvo (`.swarm/motor/comandos/cs-*`). Nenhum módulo do produto é
importado no processo do teste. CA-09 usa os tools do harness de desenvolvimento da cópia sob teste
(`.claude/tools/instalar.sh --check`, `package_validar.py --json`, `publicar_regras.py aplicar --pacote --json`).

## Convenções

- **Pasta da fábrica**: todo subprocesso recebe `CS_FABRICA_DIR=<tmp>/fabrica` e `HOME=<tmp>/home` (o HOME real nunca
  é tocado). `CS_FABRICA_DIR` é o PAI das pastas por alvo: a pasta de um alvo é
  `<CS_FABRICA_DIR>/<basename do caminho real do alvo>-<hash>`; sem `CS_FABRICA_DIR`, `~/.codebase-specialists/<...>`
  (`~` = `HOME`). O oráculo NÃO fixa o algoritmo do hash: localiza por `<basename>-<sufixo sem '-'>` e prova (CA-08)
  que dois alvos de mesmo nome em caminhos diferentes geram pastas diferentes e que o caminho por symlink cai na pasta
  do caminho real. Alvos com basenames únicos (`alvo-<chave>`, `t<n>-<tag>`), menos os gêmeos `loja` do CA-08.
- **Árvore canônica** (relativo a `.swarm/`): `motor/`, `.engine/`, `projeto/{time.json5,execucao.json5,fatos/,
  conhecimento/,aprovacoes/}`, `trabalho/{backlog,estado,arquivo,memoria,sessao,eventos.jsonl,INDICE.md}`;
  `projeto/contexto/` só com o Codex escolhido (F10). `.swarm/.gitignore` é tolerado (arquivo do git, não zona: sanitize
  e upgrade o gravam). Anti-vácuo: `motor`, `projeto/time.json5`, `projeto/execucao.json5`, `projeto/fatos`,
  `trabalho/eventos.jsonl` têm de existir (uma `.swarm/` vazia reprova).
- **Zonas que saem** (`GONE`): `regeneracao`, `fonte`, `docs`, `trabalho/temporario`, `trabalho/copias`,
  `sanitize.json5`, `LEIA-ME.md`.
- **Alvo antigo (layout 0.19.x)**: skill de `$CS_OLD_SKILL_DIR` ou `git archive c438bc0` (0.19.1) com cwd = raiz do
  projeto. Medido: `nomes.json5`, `zonas.py`, `emit/platforms.py` e `install.py` são iguais entre c438bc0 e 027af0b
  (0.20.0), então layout 0.19.x = layout 0.20.0; o emit também não mudou (base dos artefatos nativos do CA-06).
- Temporários: `$CS_ORACLE_TMP`, senão o TMPDIR (apagados no fim; `CS_ORACLE_KEEP=1` mantém). Env dos subprocessos
  sem `CS_*`, `GIT_*`, `CLAUDE_PROJECT_DIR` (só o `CS_FABRICA_DIR` do oráculo); autor git Ana; sem rede.
- Tipo: **D** = defeito (falha no HEAD por ASSERÇÃO, nunca ERROR; passa com a entrega). **R** = controle (passa no HEAD
  e depois; nome com `controle`).

## Alvos (cacheados por módulo; cenário que escreve clona)

| Alvo | Como | Usado por |
|---|---|---|
| `claude` | skill sob teste, claude-code | CA-01, CA-05, CA-06, CA-07, CA-08 (clones) |
| `quatro` / `quatro-antigo` | 4 plataformas (adaptadores cursor, copilot, codex), skill sob teste / antiga | CA-06 |
| fábrica completa | clone de `claude` + `probes generate` + `interview ask/record` (q1 `Qual-o-prazo-do-boleto`) + `panel plan` + `team validate` + `sanitize --apply` + `report` + `probes exam-pack --out <alvo>/.swarm/trabalho/temporario/exam/dev-billing` + respostas "não sei" + `probes check dev-billing` + `panel record` (objeções vazias de todos os revisores do plano) + `panel consolidate` + `emit` de novo no clone (outro caminho real = outra pasta da fábrica) + settings.json sem hooks → `harness install --include-emitted` (backup) + `stage load init` | CA-02 |
| `antigo` | skill 0.19.1, claude-code + o mesmo rastro (sem exame/painel completo) + fato `inv.zebrainventario` no inventário e `graph.zebragrafo` no grafo + épico, lição, sessão e `team-approvals.jsonl` da Ana | CA-03, CA-04 |
| atualizado | clone de `antigo` → `upgrade --apply --include-emitted` (e de novo) | CA-03, CA-04 |
| runtime | clone de `claude` + épico + `harness selftest`, `cs-estado validar --strict`, `cs-sessao salvar`/`carregar`, `cs.py verify` | CA-05 |
| gêmeos | dois alvos `.../gemeo-1/loja` e `.../gemeo-2/loja` + `init` + `probes generate`, com `CS_FABRICA_DIR` próprio | CA-08 |

## Testes por CA

| CA | Teste | T | Cenário → esperado | No HEAD |
|---|---|---|---|---|
| — | TestCalibracao (3) | R | `.swarm/` ausente ou vazia reprova; árvore canônica sintética passa; cada zona de `GONE` e `projeto/contexto` sem Codex reprovam; localizador da pasta da fábrica: pasta vazia → nada, acha só `<nome>-<sufixo sem ->` | passa |
| 01 | test_ca01_alvo_novo_so_com_a_arvore_canonica | D | alvo `claude`: zero caminho fora da árvore | LEIA-ME, docs, fonte, regeneracao |
| 01 | test_ca01_zonas_que_saem_nao_existem | D | nenhuma de `GONE` | idem |
| 01 | test_ca01_brief_schema_no_motor | D | `.swarm/motor/harness/brief-schema.json5` existe (F4, Escopo IN) | está em `docs/` |
| 01 | test_ca01_controle_obrigatorios_presentes | R | obrigatórios da árvore existem | passa |
| 02 | test_ca02_nada_do_rastro_no_alvo | D | fábrica completa: nenhuma de `GONE` e árvore canônica | rastro no alvo |
| 02 | test_ca02_rastro_na_pasta_da_fabrica | D | (`trace_missing`, calibrado: no HEAD a `.swarm/` do alvo não falta nada; pasta vazia falta tudo) exatamente 1 pasta da fábrica do alvo com `bank.json5`, `plan.json5`, `sanitize.json5`, `report.md`, `settings.json.bak-*`, um arquivo com a pergunta q1, o manifesto do emit (`.claude/agents/dev-billing.md` + `sha256`), ≥ 2 `dev-billing.json5` (relatório do exame + consolidado do painel) e o ledger (`"event"`/`"init"`) | pasta não existe |
| 02 | test_ca02_copia_do_exame_nunca_no_alvo | D | `exam-pack --out <alvo>/.swarm/trabalho/temporario/...` NÃO cria `trabalho/temporario` no alvo (recusa ou redireciona); `exam-pack --out <pasta da fábrica>/exame-oraculo/dev-billing` → 0 e cópia `repo/src` lá | grava no alvo (rc 0) |
| 02 | test_ca02_veredito_curto_do_exame_e_do_painel_em_aprovacoes | D | `projeto/aprovacoes/` (fora `acceptance.json5`) cita `dev-billing`, uma data `AAAA-MM-DD`, o exame (`exam|sonda|probe`) e o painel (`painel|panel`) | pasta vazia |
| 02 | test_ca02_controle_fabrica_rodou | R | `probes check dev-billing` sai 0 ou 1 | passa |
| 03 | test_ca03_mesmos_resultados_na_mesma_ordem | R* | `cs-memoria buscar --json -k 8` com `zebrainventario`, `zebragrafo`, `src billing money`, `python produto`, `Nenhum float`: lista (id, kind, text) igual e na mesma ordem antes (alvo antigo, motor antigo) e depois do upgrade (motor novo) | passa (o HEAD não move) |
| 03 | test_ca03_inventario_e_grafo_lidos_de_projeto_conhecimento | D | depois do upgrade, `src` de `inv.zebrainventario` e `graph.zebragrafo` começa com `.swarm/projeto/conhecimento/` | lê de `regeneracao/` |
| 03 | test_ca03_controle_busca_antes_acha_inventario_e_grafo | R | anti-vácuo: antes, os dois fatos aparecem e as outras consultas têm resultado | passa |
| 04 | test_ca04_upgrade_exit_0_e_arvore_canonica | D | `upgrade --apply --include-emitted` → 0 e árvore canônica | rastro fica |
| 04 | test_ca04_rastro_movido_para_a_fabrica_com_backup | D | bytes de `bank.json5`, `plan.json5`, `entrevista.jsonl`, `report.md`, `manifesto-emit.json5`, `sanitize.json5` existem na pasta da fábrica; backup: bytes de `projeto/time.json5` e `regeneracao/inventario.json5` antigos também | pasta não existe |
| 04 | test_ca04_inventario_e_grafo_em_projeto_conhecimento | D | arquivos em `projeto/conhecimento/` com `layer` `inventory` e `graph`, conteúdo igual ao antigo | ausentes |
| 04 | test_ca04_controle_preservados_byte_a_byte | R | tudo sob `.swarm/` menos `motor/`, `.engine/`, `projeto/execucao.json5`, `.gitignore` e as zonas que saem fica byte a byte (memória, sessão, fatos, aprovações, backlog, time; anti-vácuo em cada um) | passa |
| 04 | test_ca04_segundo_upgrade_nao_muda_nada | D | 2º upgrade → 0, alvo e pasta da fábrica idênticos, e a pasta da fábrica existe | sem pasta |
| 04 | test_ca04_alvo_podado_a_mao_nao_recria | D | alvo antigo com `GONE` apagado à mão e commitado → upgrade 0, nada de `GONE` recriado, árvore canônica | exit 1 |
| 04 | test_ca04_controle_swarm_de_outra_ferramenta_fica | R | `.swarm/outra-ferramenta/plano.md` fica byte a byte (edge case) | passa |
| 05 | test_ca05_alvo_de_partida_so_com_a_arvore | D | alvo `claude` + épico é só árvore canônica | LEIA-ME etc. |
| 05 | test_ca05_nenhum_comando_recria_zona_fora_da_arvore | D | depois de selftest/validar/sessão e depois do verify: árvore canônica | verify grava `regeneracao/` |
| 05 | test_ca05_controle_runtime_passa | R | épico, `harness selftest`, `cs-estado validar --strict`, `cs-sessao salvar`, `cs-sessao carregar` → 0 | passa |
| 05 | test_ca05_controle_verify_le_a_arvore_e_grava_em_aprovacoes | R | verify sai 0/1; G3 G6 G7 G9–G15 verdes (os verdes do HEAD medidos num alvo completo; G1 G2 G4 G5 G8 G16 reprovam por fábrica incompleta antes e depois); `projeto/aprovacoes/acceptance.json5` gravado | passa |
| 06 | test_ca06_emit_nao_escreve_fonte | D | alvos `quatro` e `claude` sem `.swarm/fonte` | fonte existe |
| 06 | test_ca06_g7_verde_nas_4_plataformas | R* | `emit validate` → 0 nos dois alvos | passa |
| 06 | test_ca06_arvore_canonica_com_codex | D | `quatro` só com a árvore (+ `projeto/contexto`) | LEIA-ME etc. |
| 06 | test_ca06_controle_pastas_nativas_como_hoje | R | conjunto de arquivos fora de `.swarm/` (sem src/tests) igual ao da skill 0.19.1; inclui agentes das 4 plataformas e `AGENTS.md` | passa |
| 06 | test_ca06_controle_projeto_contexto_so_com_codex | R | `projeto/contexto/` existe com Codex e não existe só com claude-code | passa |
| 07 | test_ca07_pasta_da_fabrica_symlink_para_outro_alvo_recusa | D | a pasta da fábrica do alvo A vira symlink para `.swarm/` de B → `probes generate` em A sai ≠ 0 e B intacto | pasta não existe |
| 07 | test_ca07_pasta_da_fabrica_de_outro_alvo_recusa | D | idem apontando para a pasta da fábrica de B → ≠ 0, a de B intacta | idem |
| 07 | test_ca07_symlink_relativo_com_ponto_ponto_recusa | D | idem com symlink relativo `../fora-ca07` → ≠ 0, `fora-ca07` vazia | idem |
| 07 | test_ca07_home_nao_gravavel_recusa_sem_cair_no_alvo | D | sem `CS_FABRICA_DIR`, HOME só leitura → `probes generate` ≠ 0, com mensagem, e nada de `GONE` no alvo (edge case) | grava no alvo (rc 0) |
| 07 | test_ca07_controle_symlink_dentro_da_swarm_recusa | R | `.swarm/projeto/conhecimento` symlink para a de B → `team maps` ≠ 0 e B intacto | passa |
| 08 | test_ca08_dois_alvos_mesmo_nome_pastas_distintas | D | 2 pastas `loja-*` distintas, cada uma com o próprio `bank.json5` | nenhuma |
| 08 | test_ca08_um_nunca_le_o_rastro_do_outro | D | `exam-pack` 0 nos dois; apagado o banco de UMA pasta, exatamente um gêmeo recusa e o banco do outro fica | nenhuma |
| 08 | test_ca08_caminho_por_symlink_usa_a_pasta_do_caminho_real | D | `--target <symlink do alvo>` não cria pasta nova; o alvo tem 1 pasta | nenhuma |
| 08 | test_ca08_sem_cs_fabrica_dir_vai_para_o_home | D | sem `CS_FABRICA_DIR`: `<HOME>/.codebase-specialists/<nome>-*` com o banco; nada de `GONE` no alvo | grava no alvo |
| 09 | test_ca09_aceitos_pelas_duas_conferencias | D | pacote sintético limpo, com `scripts/x/tests/test_y.py`, com `evals/reference/caso.json`: `instalar.sh --check` sai 0 E `package_validar.py --json` sem vazamentos | `instalar.sh` recusa os 2 últimos |
| 09 | test_ca09_controle_recusados_pelas_duas_conferencias | R | `.claude/`, `campanhas/`, `local/`, `tests/` na raiz, `evals/tests/`, `evals/run.json` (evals solto): os dois recusam | passa |
| 09 | test_ca09_controle_varredura_acusa_teste_empacotado_que_cita_interno | R | árvore sintética: `publicar_regras.py aplicar --pacote --json --regras {}` acusa `INTERNO scripts/x/tests/test_y.py` (cita `docs/12-rodada-x.md`) e não acusa `scripts/x/ok.py` | passa |
| 09 | test_ca09_arvore_empacotada_real_sem_nome_interno | D | árvore empacotada da skill sob teste (lista de inclusão do `package.sh` + README do pacote; > 100 arquivos, com `scripts/harness/tests`) → limpeza real SEM regras privadas: zero `INTERNO` | acusa `scripts/doctests/tests/test_iter31_docs.py:27` |

R* = passa no HEAD; é a condição de igualdade/verde do CA, e o par D do mesmo CA é quem falha.

### Como o CA-09 monta a conferência do instalado
Projeto sintético em tempdir (git com commit; travas `pre-commit`/`commit-msg` com a linha do harness), pacote em
`<projeto>/dist/codebase-specialists` (`SKILL.md`, `VERSION` igual à do projeto, `.origem` = sha do commit,
`scripts/cs.py` que sai 0, + o caso), link `<HOME>/.claude/skills/codebase-specialists` → pacote; roda
`CS_DEV_SKILL_DIR=<projeto> HOME=<home> bash .claude/tools/instalar.sh --check` (a função de `_comum.sh` que ele chama é
a conferência). Assim só a regra de pasta interna decide o exit. `package_validar.py <pacote> --json`: veredito =
`vazamentos == []` (o resto do fluxo dele roda com o `cs.py` trivial). O "roda no portão" é coberto por este próprio
teste (o portão roda o oráculo), não por inspeção do `test_harness_dev.py`.

## Base no HEAD (2026-12-14, skill 0.20.0, sem a entrega)

| Classe | python3 (3.13) | /usr/bin/python3 (3.9.6) |
|---|---|---|
| TestCalibracao | 3/3 | 3/3 |
| TestCA01 | 1/4 | 1/4 |
| TestCA02 | 1/5 | 1/5 |
| TestCA03 | 2/3 | 2/3 |
| TestCA04 | 2/7 | 2/7 |
| TestCA05 | 2/4 | 2/4 |
| TestCA06 | 3/5 | 3/5 |
| TestCA07 | 1/5 | 1/5 |
| TestCA08 | 0/4 | 0/4 |
| TestCA09 | 2/4 | 2/4 |
| total | 17/44 (27 FAIL, 0 ERROR), 112 s | 17/44 (as mesmas 27 FAIL, 0 ERROR), 250 s |

Todos os D falham por asserção sobre a árvore/caminho; todos os R passam.

## Rodar

```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=$PWD/../../.. python3 -B -m unittest -v test_iter35
python3 -m unittest test_iter35.TestCA04        # um CA
```
Custo: o `cs.py verify` do CA-05 domina (~70 s em 3.13); total 112 s (3.13) e 250 s (3.9.6). Rode com `-B`
(ou `PYTHONDONTWRITEBYTECODE=1`) para não deixar `__pycache__/` na pasta do oráculo.
