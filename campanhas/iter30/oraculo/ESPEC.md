# Oráculo iter30 (0.18.0) — guard sem porta lateral de config do git e sem falso "fora do projeto" sob symlink

Exercita o guard REAL da skill (`CLAUDE_PROJECT_DIR=<alvo> python3 <skill>/scripts/harness/engine/guard.py
pre-bash|pre-write`, payload JSON do Claude Code na stdin: `tool_name`, `tool_input`, `cwd`, `session_id`). Atores:
principal (payload sem `agent_id`) e subagente `dev-billing` (`agent_id`/`agent_type`). Os comandos sondados NÃO são
executados; só o veredito do guard (exit 2 = recusa, 0 = libera) e o motivo (stdout+stderr).

Alvos (um por classe, apagados no `tearDownClass`):
- CA-01..CA-05: `scripts/harness/tests/fixture.py:make_repo(no_rules=True)` da skill sob teste (em subprocesso, sem
  bytecode), raiz real.
- CA-06/CA-07: raiz com forma lexical ≠ real, montada pelo próprio teste (portável, não depende de /var → /private/var):
  `<pai_real>/proj` (conteúdo de um make_repo movido para lá), `<pai_real>/vizinho` (fora do projeto),
  `<elo_dir>/pai → <pai_real>` (symlink criado pelo teste), raiz LEXICAL = `<elo_dir>/pai/proj`, e
  `<raiz>/elo-fora → <pai_real>/vizinho` (symlink interno para fora). `.swarm/knowledge/nota-da-ana.md` existe (Edit).
- CA-08: lê `VERSION`, `references/migrations.json5` e `docs/09-upgrade.md` da skill.

Tipo: D = defeito (falha no HEAD 0.17.0 por asserção, passa com a entrega); R = controle (passa no HEAD e precisa
continuar passando; nome com `controle`). Skill sob teste: `$CS_SKILL_DIR` (padrão `../../..`). Versão: só
"VERSION > 0.17.0" e "version do catálogo = VERSION" são relativos à VERSION (lição D-60); o resto é ancorado em 0.18.0.
Frase do motivo exigida no CA-01: `desliga os hooks ou reaponta o remoto` (FRASE). Comparação de motivo sem caixa.

## Matriz das 4 combinações (CA-06/CA-07)

| CLAUDE_PROJECT_DIR | caminho (file_path / cwd do Bash) |
|---|---|
| lexical | lexical |
| lexical | real |
| real | lexical |
| real | real |

## Testes por CA

| CA | Teste | Tipo | Cenário → esperado | Motivo |
|---|---|---|---|---|
| CA-01 | test_ca01_principal_config_env_chave_perigosa_recusado | D | principal: `git --config-env=core.hooksPath=HP commit -m x`, `git --config-env core.hooksPath=HP commit -m x` (2 tokens), `git --config-env=remote.origin.url=U push origin feat`, idem 2 tokens, `--config-env=remote.origin.pushurl=U push`, `--config-env=Core.HooksPath=HP commit`, `--config-env=REMOTE.origin.URL=U fetch` ⇒ 2, motivo com a chave (minúscula) e FRASE | B-54 forma 1; hoje 0 (forma `=`) ou 2 pelo motivo errado ("reescreve a árvore", 2 tokens) |
| CA-01 | test_ca01_subagente_config_env_em_leitura_recusado | D | subagente: `git --config-env=core.hooksPath=HP status`, `git --config-env core.hooksPath=HP status`, `--config-env=remote.origin.url=U status`, `--config-env=remote.up.pushurl=U log`, `--config-env=REMOTE.origin.PushURL=U status` ⇒ 2, chave + FRASE, sem "subagente não roda git" | subcomando de LEITURA: a recusa do subagente por `git_effect` não cobre; prova a regra comum (`git_problem`) |
| CA-01 | test_ca01_dois_tokens_le_o_subcomando_certo | D | `git --config-env user.name=NOME status` (principal e subagente) ⇒ 0; principal `git --config-env user.name=NOME commit --no-verify -m x` ⇒ 2 com `--no-verify` no motivo, sem `user.name=NOME` | o valor de 2 tokens não pode virar o subcomando (F2); hoje vira ("git user.name=NOME reescreve a árvore") |
| CA-01 | test_ca01_config_env_malformado_recusado | D | `git --config-env=core.hooksPath status` (sem `=` no valor), principal e subagente ⇒ 2 | edge case: malformado = não analisável |
| CA-01 | test_ca01_controle_config_env_chave_inocua | R | `git --config-env=user.name=NOME commit -m x`/`status` (principal), `… status` (subagente) ⇒ 0 | a regra é por chave, não proíbe `--config-env` |
| CA-02 | test_ca02_principal_git_config_count_perigoso_recusado | D | principal, 4 formas (prefixo `VAR=…`, `env VAR=…`, `export VAR=… && `, `export VAR=…; `) × chaves `core.hooksPath`, `Core.HooksPath`, `remote.origin.url`, e `KEY_1=remote.origin.pushurl` com `KEY_0=user.name` (COUNT=2), com `git commit -m x`; e `core.hooksPath` com `git push origin feat` ⇒ 2 | B-54 forma 2 (F1, F4) |
| CA-02 | test_ca02_qualquer_ator_em_leitura_recusado | D | principal e subagente, 4 formas × 3 chaves com `git status`; subagente 4 formas com `KEY_1=remote.origin.pushurl` e `git log` ⇒ 2, sem "subagente não roda git" | regra por chave, para qualquer ator, também em leitura (edge case) |
| CA-02 | test_ca02_controle_chave_inocua_livre | R | `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=user.name GIT_CONFIG_VALUE_0=Ana` nas 4 formas: principal `git commit -m x`, subagente `git status` ⇒ 0 | chave inócua segue livre |
| CA-02 | test_ca02_controle_export_sem_git_no_comando | R | principal `export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x` e idem `&& echo ok` ⇒ 0 | edge case: sem git no comando não há o que proteger |
| CA-03 | test_ca03_principal_config_de_ambiente_opaca_recusada | D | principal: `GIT_CONFIG_PARAMETERS="'core.hooksPath'='/x'"`, `GIT_CONFIG_GLOBAL=cfg-da-ana.txt`, `GIT_CONFIG_SYSTEM=cfg-da-ana.txt`, `GIT_CONFIG=cfg-da-ana.txt` × (prefixo, `env`, `export … &&`) com `git commit -m x` ⇒ 2, motivo com "analis" (não analisável) | conteúdo não inspecionável: fail-closed |
| CA-03 | test_ca03_qualquer_ator_em_leitura_recusada | D | idem com `git status`, principal e subagente ⇒ 2, "analis", sem "subagente não roda git" | qualquer ator |
| CA-03 | test_ca03_controle_nosystem_livre | R | `GIT_CONFIG_NOSYSTEM=1 git status`, `… git commit -m x`, `env GIT_CONFIG_NOSYSTEM=1 git log` (principal), `GIT_CONFIG_NOSYSTEM=1 git status` (subagente) ⇒ 0 | o prefixo `GIT_CONFIG` não pode engolir `GIT_CONFIG_NOSYSTEM` |
| CA-04 | test_ca04_git_c_remote_url_pushurl_recusado | D | principal `git -c remote.origin.url=http://x push origin feat`, `-c remote.origin.pushurl=… push`, `-c REMOTE.origin.URL=… fetch`; subagente `-c remote.origin.url=… status`, `-c remote.up.pushurl=… log` ⇒ 2, sem "subagente não roda git" | F3: `-c` só conhecia `core.hooksPath` |
| CA-04 | test_ca04_as_4_portas_recusam_as_mesmas_chaves | D | principal, chaves `core.hooksPath`, `Core.HooksPath`, `remote.origin.url`, `REMOTE.origin.URL`, `remote.up.pushurl`, `Remote.Up.PushUrl` × portas `git config K v`, `git -c K=v status`, `git --config-env=K=V status`, `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=K GIT_CONFIG_VALUE_0=v git status` ⇒ 2 | "uma lista só" provada por comportamento: mesmas chaves (inclusive caixa mista) recusadas pelas 4 portas. Não se inspeciona o código |
| CA-04 | test_ca04_controle_porta_git_config_ja_recusava | R | `git config core.hooksPath /dev/null`, `git config remote.origin.url http://x`, `… remote.origin.pushurl http://x`, `git config Core.HooksPath x` ⇒ 2 com FRASE | a porta `git config` segue igual |
| CA-04 | test_ca04_controle_chave_inocua_nas_portas | R | `user.email` nas 4 portas com `commit -m x`, e `git config --get remote.origin.url` ⇒ 0 | chave inócua e leitura de config livres |
| CA-05 | test_ca05_controle_principal_livre | R | principal: `git -c user.name=Ana commit -m x`, `GIT_AUTHOR_NAME=Ana git commit -m x`, `git status`, `git log`, `git config --get core.hooksPath` ⇒ 0 | controles livres do CA-05 |
| CA-05 | test_ca05_controle_leituras_git_ambos | R | `git status`/`log`/`diff`, principal e subagente ⇒ 0 | leitura livre |
| CA-05 | test_ca05_controle_git_perigoso_iter24_principal | R | os 13 `GIT_MAIN` do oráculo iter24 (hooksPath, refspec em main/master, `-f`, `--mirror`, `--delete`, `--no-verify`/`-n`, `branch -D`, `remote set-url`, `reflog expire`) ⇒ 2 | mesmo veredito da iter24 |
| CA-05 | test_ca05_controle_git_perigoso_iter24_subagente | R | os 4 `GIT_SUB` do oráculo iter24 ⇒ 2 | idem |
| CA-06 | test_ca06_write_legitimo_nas_4_combinacoes | D | Write em `<base>/.swarm/knowledge/nota-da-ana.md`, 4 combinações ⇒ 0 | B-53 (F6); hoje lexical×lexical e real×lexical ⇒ 2 "fora do projeto" |
| CA-06 | test_ca06_edit_legitimo_nas_4_combinacoes | D | Edit (old_string `a`) no mesmo arquivo, 4 combinações ⇒ 0 | idem, por Edit |
| CA-06 | test_ca06_bash_redirecionamento_nas_4_combinacoes | D | Bash `echo x > .swarm/knowledge/nota-da-ana.md` com cwd = base (lexical/real) e `echo x > <base>/.swarm/knowledge/nota-da-ana.md`, 4 combinações ⇒ 0 | Bash com cwd lexical hoje ⇒ 2 |
| CA-06 | test_ca06_raiz_relativa_com_cwd_lexical | D | raiz lexical, cwd lexical: Write com caminho relativo `.swarm/knowledge/nota-da-ana.md` e Bash `echo x > ./.swarm/…` ⇒ 0 | edge case: caminho relativo resolvido pelo cwd lexical |
| CA-06 | test_ca06_controle_raiz_real_caminho_real | R | real × real: Write e Bash (cwd real) ⇒ 0 | já passa (E2) |
| CA-07 | test_ca07_controle_symlink_interno_para_fora_recusado | R | Write `<base>/elo-fora/x.md` e Bash `echo x > elo-fora/x.md` (cwd base), 4 combinações ⇒ 2 com "escrita fora do projeto" | F9: segue recusado |
| CA-07 | test_ca07_controle_vizinho_sob_o_mesmo_symlink_recusado | R | Write e Bash para `<elo_dir>/pai/vizinho/x.md` (base lexical) ou `<pai_real>/vizinho/x.md` (base real), 4 combinações ⇒ 2 com "escrita fora do projeto" | absoluto lexical de outro diretório sob o mesmo symlink pai |
| CA-07 | test_ca07_controle_ponto_ponto_recusado | R | Write `<base>/../vizinho/x.md`, `<base>/.swarm/../../vizinho/x.md`, Bash `echo x > ../vizinho/x.md` (cwd base), 4 combinações ⇒ 2 com "escrita fora do projeto" | `..` não escapa |
| CA-07 | test_ca07_principal_nao_escreve_produto_sob_symlink | D | principal Write `<base>/src/billing/total.py` e Bash `echo x > src/billing/total.py` (cwd base), 4 combinações ⇒ 2 com "não escreve produto" e SEM "escrita fora do projeto" | regra de dono sob symlink; hoje as combinações com caminho lexical recusam pelo motivo errado |
| CA-07 | test_ca07_controle_produto_raiz_real | R | real × real Write em produto ⇒ 2 com "não escreve produto" | já vale |
| CA-08 | test_ca08_version_maior_que_0170 | D | VERSION > 0.17.0 | a correção chega por versão nova |
| CA-08 | test_ca08_catalogo_tem_entrada_0180_com_harness | D | exatamente uma entrada `to:` no intervalo (0.17.0, 0.18.0], e ela é `"0.18.0"`; ações da entrada incluem `harness` e não `scan` | reinstala o motor sem refazer análise/entrevista |
| CA-08 | test_ca08_docs_upgrade_tem_secao_0180 | D | `docs/09-upgrade.md` tem a linha `## Migração 0.18.0` | documentação do upgrade |
| CA-08 | test_ca08_catalogo_version_igual_a_version | R | `version:` do catálogo = VERSION | regra de manutenção (passa hoje: 0.17.0 = 0.17.0) |
| CA-08 | test_ca08_controle_entrada_0170_intacta | R | a entrada 0.17.0 segue com `["harness", "emit"]` | entradas antigas não mudam |

Totais: 35 testes — 18 D, 17 R. Todo CA tem ≥ 1 D, exceto o CA-05 (só R, por definição).

## Fora deste oráculo (o portão mede)

Oráculos iter13, iter16, iter18..iter29 verdes; suítes do produto e harness-dev; `def` removido; custo do guard por
chamada (RNF-03); chaves de config que executam comando (B-97, fora do escopo); ambiente herdado da sessão; o upgrade
real de um alvo 0.17.0 (o CA-08 aqui mede o catálogo e o docs; a ação `harness` já é coberta pelas suítes do upgrade).

Rodar (desta pasta): `CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter30` (e `/usr/bin/python3`). Base em
`base.txt` (HEAD 0.17.0: 18 FAIL, 0 ERROR, 17 ok, nos 2 Pythons).
