# iter30 — Guard sem porta lateral de config do git e sem falso "fora do projeto" sob symlink (B-54 + B-53)

## Resumo
A 0.18.0 fecha as portas de config do git que desligavam os hooks ou reapontavam o remoto sem passar pelo guard
(`--config-env`, `GIT_CONFIG_COUNT/KEY_n/VALUE_n`, `GIT_CONFIG_PARAMETERS/GLOBAL/SYSTEM`, `env -u`, `set -a`,
`declare/typeset -x`, `export` depois de atribuir, wrappers com valor de opção, `{ }`, `coproc`, funções, `env --`,
chave com expansão), com UMA lista de chaves perigosas (`DANGER_KEY_RE`) consultada por todas as portas (B-54), e
acaba com o falso "escrita fora do projeto" quando a raiz é acessada por symlink (B-53, fallback de 5 linhas em
`hcore.resolve_target`). Chega aos alvos pela migração `to: "0.18.0"` com a ação `harness`.

## Critérios de aceite
### CA-01 — `--config-env` com chave perigosa recusado
DADO um alvo com o harness instalado, QUANDO o principal
  ou um subagente roda `git --config-env=core.hooksPath=X <sub>`, `git --config-env core.hooksPath=X <sub>` (2
  tokens) ou `git --config-env=remote.<r>.url=X <sub>` (também `pushurl`, chave em qualquer caixa), ENTÃO o guard
  recusa (exit 2) com motivo que cita a chave e "desliga os hooks ou reaponta o remoto", e o subcomando é lido
  corretamente depois do valor de 2 tokens.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA01`

### CA-02 — `GIT_CONFIG_COUNT/KEY_n/VALUE_n` com chave perigosa recusado
DADO o mesmo alvo, QUANDO o comando git
  vem com `GIT_CONFIG_KEY_<n>` de chave perigosa por prefixo `VAR=…`, por `env VAR=…` ou por `export VAR=…` num
  segmento anterior do mesmo comando (`&&`, `;`), ENTÃO o guard recusa (exit 2) para qualquer ator; com chave inócua
  (`user.name`) o principal segue livre.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA02`

### CA-03 — config de ambiente não inspecionável recusada
DADO o mesmo alvo, QUANDO um comando git vem com
  `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` ou `GIT_CONFIG` (prefixo, `env` ou `export`
  anterior), ENTÃO o guard recusa (exit 2) para qualquer ator, fail-closed, com motivo que diz que o conteúdo não é
  analisável; `GIT_CONFIG_NOSYSTEM=1` segue livre.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA03`

### CA-04 — uma lista só de chaves perigosas, por todas as portas
DADO o mesmo alvo, QUANDO `remote.<r>.url` ou
  `remote.<r>.pushurl` chega por `git -c`, ENTÃO o guard recusa (exit 2) como já recusa por `git config`; as 4 portas
  (`git config`, `-c`, `--config-env`, `GIT_CONFIG_*`) consultam a mesma lista no código.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA04`

### CA-05 — controles livres continuam livres
DADO o mesmo alvo, QUANDO o principal roda `git -c user.name=Ana
  commit -m x`, `GIT_AUTHOR_NAME=Ana git commit -m x`, `git status`, `git log` e `git config --get core.hooksPath`,
  ENTÃO o guard deixa passar (exit 0), e os casos de git do oráculo da iter24 seguem com o mesmo veredito.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA05`

### CA-06 — escrita legítima sob symlink aceita
DADO um projeto cuja raiz tem forma lexical diferente da real
  (diretório criado sob um symlink), QUANDO o principal escreve num caminho que pode escrever, por Write/Edit e por
  Bash (redirecionamento com cwd lexical), nas 4 combinações (`CLAUDE_PROJECT_DIR` lexical ou real × caminho lexical
  ou real), ENTÃO o guard deixa passar (exit 0) nas 4, com o mesmo veredito.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA06`

### CA-07 — escrita para fora continua barrada
DADO o mesmo projeto, QUANDO a escrita vai para fora da raiz por
  um symlink interno que aponta para fora, por caminho absoluto lexical de outro diretório sob o mesmo symlink, ou
  por `..`, nas 4 combinações, ENTÃO o guard recusa (exit 2) com "escrita fora do projeto", e as regras de dono
  (principal não escreve produto) seguem valendo sob symlink.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA07`

### CA-08 — a correção chega aos alvos
DADO um alvo na 0.17.0, QUANDO roda o upgrade, ENTÃO a VERSION é 0.18.0, o
  catálogo `references/migrations.json5` tem uma entrada 0.18.0 com a ação `harness` (reinstala o motor com o guard
  corrigido, sem refazer entrevista, roster, cartões, memória nem board) e `docs/09-upgrade.md` tem a seção
  `## Migração 0.18.0`.
  Prova: `cd campanhas/iter30/oraculo && python3 -m unittest test_iter30.TestCA08`

## Linha do tempo
- 2026-11-24T20:47:05-0300 · inicio E0
- 2026-11-24T20:47:39-0300 · proposta E1
- 2026-11-24T20:48:13-0300 · aprovacao E1
- 2026-11-24T20:50:35-0300 · proposta E2
- 2026-11-24T20:50:49-0300 · rejeicao E2
- 2026-11-24T20:50:49-0300 · proposta E2
- 2026-11-24T20:51:16-0300 · aprovacao E2
- 2026-11-24T20:52:36-0300 · proposta E3
- 2026-11-24T20:52:59-0300 · aprovacao E3
- 2026-11-24T20:54:29-0300 · proposta E4
- 2026-11-24T20:56:43-0300 · aprovacao E4
- 2026-11-24T20:56:52-0300 · proposta E5
- 2026-11-24T20:57:16-0300 · aprovacao E5
- 2026-11-24T20:57:19-0300 · abertura abertura
- [NOTA] 2026-11-24T20:57:19-0300 — Abertura da feature iter30
- [NOTA] 01-TASK-ORACULO — 2026-11-24T20:58:58-0300
- [PASS] 01-TASK-ORACULO — 2026-11-24T21:08:30-0300
- [NOTA] 02-TASK-GIT-CONFIG — 2026-11-24T21:12:59-0300
- [NOTA] 03-TASK-SYMLINK — 2026-11-24T21:13:00-0300
- [PASS] 03-TASK-SYMLINK — 2026-11-24T22:16:23-0300
- [REJECT] 02-TASK-GIT-CONFIG — 2026-11-24T23:18:15-0300
- [PASS] 02-TASK-GIT-CONFIG — 2026-11-25T00:37:22-0300
- [NOTA] 04-TASK-VERSAO — 2026-11-25T00:37:27-0300
- [PASS] 04-TASK-VERSAO — 2026-11-25T00:43:17-0300
- [NOTA] 05-TASK-QA — 2026-11-25T00:43:18-0300
- [REJECT] 02-TASK-GIT-CONFIG — 2026-11-25T21:24:13-0300
- [PASS] 02-TASK-GIT-CONFIG — 2026-11-26T20:02:37-0300
- [PASS] 05-TASK-QA — 2026-11-26T20:02:38-0300
- [PASS] 06-TASK-REVIEW — 2026-11-26T20:02:38-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter30: CA-01..CA-08 que falham no HEAD | ORACULO | — | DONE | PASS |
| 02-TASK-GIT-CONFIG | Uma lista de chaves perigosas por todas as portas de config do git | CORRECAO | G1 | DONE | PASS |
| 03-TASK-SYMLINK | Mesmo veredito de "dentro do projeto" para raiz e caminho lexical ou real | CORRECAO | G2 | DONE | PASS |
| 04-TASK-VERSAO | 0.18.0: VERSION, migração harness e docs do upgrade | CORRECAO | G3 | DONE | PASS |
| 05-TASK-QA | QA da iter30: portão completo e matriz CA a CA | QA | — | DONE | PASS |
| 06-TASK-REVIEW | Revisão isolada da iter30 | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Executor real: oraculista via /rh (general-purpose, model opus, agente separado; nunca viu cópia de corretor).
  Ficha conferida por `rh.py ficha` (`local/tech-lead/iter30/01-TASK-ORACULO/ficha-oraculista.txt`). Custo medido:
  20 turnos (`custo.py registrar`).
- Arquivos: `campanhas/iter30/oraculo/ESPEC.md`, `test_iter30.py` (TestCA01..TestCA08, 35 testes pelo guard REAL;
  CA-06/CA-07 com raiz sob symlink criado pelo próprio teste), `base.txt` (saneado).
- Conferência do tech-lead (não do oraculista):
  - escopo: `tech_lead.py snap --comparar vivo.json` → só os 3 arquivos do oráculo (+ estado escrito pelo tech-lead);
  - reprodução: `PYTHONDONTWRITEBYTECODE=1 CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter30` → RC 1 ·
    18 FAIL · 0 ERROR · 17 ok; idem `/usr/bin/python3` → RC 1 · 18 FAIL · 0 ERROR · 17 ok; status teste a teste
    igual entre os 2 Pythons e igual ao `base.txt` (saídas em `local/tech-lead/iter30/01-TASK-ORACULO/run-*.txt`);
  - privacidade: `guard-privacidade.sh` nos 3 arquivos → 0 achados;
  - leitura por amostra: portas do CA-02 (prefixo/env/export &&/export ;), opacas do CA-03, chaves em caixa mista
    do CA-04, raiz lexical por symlink (test_iter30.py:311-327), motivo "não escreve produto" no CA-07.
- Congelado: `ac.py --work campanhas/iter30 oracle freeze` com os 3 arquivos → `202ec9af376b`; `oracle verify` →
  intacto.
- Limites (LACUNAS do oraculista, aceitas): calibração positiva só no CA-08 (skill falsa 0.18.0 → OK); CA-01..CA-07
  calibrados só negativamente (D falham pelo motivo certo + R verdes). Texto do motivo é contrato: CA-01 exige a
  chave e "desliga os hooks ou reaponta o remoto"; CA-03 exige "analis"; CA-07 exige "não escreve produto". CA-08
  mede catálogo e docs, não executa upgrade real de um alvo.

### Handoff 02-TASK-GIT-CONFIG
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (11 turnos), ciclo 2 opus (17), ciclo 3 opus
  (19). Custo medido por `custo.py`.
- Arquivos (snapshot do tech-lead): `scripts/harness/engine/bashscan.py` (lista única `_danger_key`; `_opt_key_problem`,
  `_env_problem`; `--config-env` nas 2 formas; `_skip_wrapper_opts` — opções com valor de env/nice/timeout/stdbuf/
  ionice/sudo/time/exec, `env -S` não analisável; `_note_git_config_names` só quando o comando ATRIBUI; palavras
  reservadas e `coproc` retiradas do começo do segmento; `{`/`}` separam em posição de comando (`_command_position`);
  corpo de função analisado; programa com chaves não analisável), `scripts/harness/tests/test_iter30_git.py` (novo).
  `guard.py` intocado. Nenhum `def` removido (5+ novos). Projeto vivo intocado.
- Ciclos: 1 → oráculo verde, mas a sonda do tech-lead achou 6 portas abertas (`export NOME` depois de atribuir, `set -a`,
  `declare/typeset -x`, `env -u` escondendo o programa) → [FAIL]. 2 → 12/12 da sonda recusadas; revisão opus
  CHANGES_REQUESTED: BLOQUEANTE pré-existente (`{ … }`, `coproc`, funções escondiam o comando, inclusive `rm -rf` de
  subagente) + MENOR falso positivo (`grep GIT_CONFIG_GLOBAL; git status`) → [FAIL]. 3 → corrigido.
- Régua final (tech-lead, cópia com G1+G2): suíte `scripts/harness/tests` 556 OK / 16 skips em python3 e
  /usr/bin/python3; oráculo iter30 32/35 nos 2 Pythons (3 FAIL só do CA-08 — task 04); TestCA01..05 verdes; sonda das
  portas 12/12 = exit 2; finding-1 (5 formas) = 2/2; legítimos com chaves = 0/0. Privacidade 0 achados.
- Revisão final: instância opus NOVA (não revisou os ciclos anteriores), APPROVED; >60 portas e >75 comandos legítimos
  sondados (cópia × HEAD), nenhuma regressão de liberdade; não escreveu (snapshot vazio). 1 MENOR: `--config-env` com
  `=` no nome do remoto (git separa no último `=`) → registrado no B-104 (sem poder novo).
- Fora do escopo, registrados: B-97 (chaves que executam comando), B-104 (`include.path`, `url.*.insteadOf`, `HOME=`,
  `XDG_CONFIG_HOME=`, `--exec-path`, rsplit do `--config-env`).
- Limites: análise estática do comando (o guard não executa o shell); zsh assumido igual ao bash nas construções usadas.
- **Ciclo 4 (2026-11-25/26), reaberto pela revisão da feature (06, 1ª instância opus):** 2 BLOQUEANTE·REGRESSÃO·CONFIRMADO,
  reproduzidos pelo tech-lead com `bashscan.scan` HEAD × cópia (`local/tech-lead/iter30/06-TASK-REVIEW/repro.py`):
  (1) `env -- A=1 <cmd>` / `env -i --` / `sudo --` escondiam o comando (o `--` em `_skip_wrapper_opts` parava sem
  consumir `NOME=valor`) — HEAD recusava; (2) `git --config-env $K=HP` lido como `commit` (HEAD recusava), mais a classe
  pré-existente `git -c $X`, `-c core.hooks$P=/x`, `git config core.hooks$E /x`. Executor NOVO general-purpose/opus
  (21 turnos): depois do `--` os `NOME=valor` vão para envs (passam pelo `_env_problem`); chave `_expandable` em `-c`,
  `-cK=V`, `--config-env` e `git config [set] CHAVE` (novo `_config_key_problem`) ⇒ não analisável. Arquivos (snapshot
  `antes-c4.json`): só `bashscan.py` e `test_iter30_git.py` (+TestCiclo4EnvDuploTraco, TestCiclo4ChaveComExpansao).
  0 `def` removido (conferido HEAD × cópia). Reprodução do tech-lead depois: as 5 entradas ⇒ `unanalyzable`/`writes`.
  Régua: oráculo iter30 35/35 e harness 562 OK/16 skips nos 2 Pythons; portão VERDE (abaixo, na 05).
- Revisão depois do ciclo 4: 2ª instância opus NOVA (feature + ciclo 4), APPROVED, snapshot vazio; variantes vizinhas
  (`timeout --`, `nice --`, `sudo -u root --`, `exec -a`, `ionice --`, `env -S`, `git config --global/-f/--file=` com
  chave expansível, `-c$X`) recusadas na cópia e livres no HEAD; controles do CA-05 livres. Achados PRÉ-EXISTENTES
  levados ao founder → **B-106** (iter32): `env A-B=1 <cmd>`, `git config --rename-section`/`--edit`, wrappers fora da
  lista. Limite declarado: `git -c user.name=$V` com word-split (mesma classe de `git commit $V`, pré-existente).

### Handoff 03-TASK-SYMLINK
- Executor real: general-purpose, model sonnet (ciclo 1); custo medido 7 turnos.
- Arquivos (snapshot do tech-lead, só estes da task): `scripts/harness/engine/hcore.py` (+5 linhas em `resolve_target`:
  quando o lexical não casa com a raiz resolvida nem com a crua, resolve o DIRETÓRIO do caminho lexical com a folha
  intacta e compara de novo; assinatura igual), `scripts/harness/tests/test_iter30_symlink.py` (novo, 3 testes).
  Projeto vivo intocado (`snap --comparar vivo.json`).
- Régua (tech-lead, na cópia, com G1 junto): suíte `scripts/harness/tests` 545 OK / 16 skips (linha de base) em python3
  e /usr/bin/python3; oráculo iter30 32/35 nos 2 Pythons — as 3 falhas são só do CA-08 (task 04, não feita);
  TestCA06 e TestCA07 verdes. Privacidade: 0 achados.
- Revisão pontual: instância isolada general-purpose/opus (independente do executor), APPROVED; não escreveu
  (`snap --comparar pre-revisor.json` vazio). Rodou 10 escritas para fora × 4 combinações × 2 atores, todas recusadas;
  o `real` segue decidindo "fora". Findings: MENOR·REGRESSÃO (só mensagem: folha symlink para produto agora recusa com
  "não escreve produto" em vez de "fora do projeto"; exit 2 igual) e MENOR·PRÉ-EXISTENTE (hardlink de produto fora da
  auto-memória passa pelo principal — já passava pelo caminho real; vai para o BACKLOG, B-103).
- Limites: TOCTOU, Windows/junction e filesystem sem caixa não testados.

### Handoff 04-TASK-VERSAO
- Executor real: general-purpose, model sonnet (ciclo 1; 4 turnos medidos).
- Arquivos (snapshot do tech-lead): `VERSION` (0.18.0), `README.md` (linha 10), `references/migrations.json5`
  (`version` 0.18.0 + entrada `to: "0.18.0"` só com `harness`; entradas antigas intactas), `docs/09-upgrade.md`
  (`## Migração 0.18.0`: o que fecha, o que NÃO cobre, o que o upgrade regrava), `scripts/upgrade/tests/test_iter30_upgrade.py`
  (novo, 7 testes ancorados na 0.17.0, sem pinar a VERSION corrente). Projeto vivo intocado.
- Régua (tech-lead, cópia, python3 e /usr/bin/python3): oráculo iter30 **35/35 OK**; suítes upgrade (82, 7 skips),
  doctests e emit OK. Privacidade 0. A seleção do e2e pede a régua completa (docs/references): roda no portão da 05.
- Revisão pontual: instância isolada general-purpose/sonnet, APPROVED; não escreveu (snapshot vazio). Conferiu a
  fidelidade do `why`/seção ao diff do motor ponto a ponto e que nada pina a VERSION. 1 MENOR·PRÉ-EXISTENTE·SUSPEITA: o
  comando sem `--include-emitted` vale para alvo cujo plano não lista escrita fora de `.swarm/` (limite igual ao das
  seções 0.12.x) — aceito como está.

### Handoff 05-TASK-QA
- Executor: tech-lead (portão sob caffeinate/nohup, fora de subagente — B-70). Lista (B-86b, 9 arquivos):
  `local/tech-lead/iter30/05-TASK-QA/lista.txt`; oráculos: iter13, iter16, iter18..iter30 (`args.txt`).
- Portão 1 (2026-11-25): VERMELHO só por `test_iter29.test_ca09_versao_e_uma_entrada_nova_no_catalogo` (teste preso à
  versão, `2 != 1`, nos 2 Pythons). Founder: mudança oficial 01 no oráculo da iter29 (D-71; patch + PORQUÊ em
  `campanhas/iter29/oraculo/mudanca-oficial/`; recongelado `e684983a47a9`; evidência 62/62 OK no HEAD e no portão,
  sonda negativa reprova). Portões 2 e 3: interrompidos (sessão encerrada; ciclo 4 da 02 a caminho).
- **Portão final (2026-11-25 23:24, cópia com o ciclo 4): `RESULTADO: VERDE` + `FIM`** — `local/portao-iter30/portao.out`.
  python3 3.13.3 e /usr/bin/python3 3.9.6: 17 suítes do produto OK (harness 562 / 16 skips; scan 90 / 1; upgrade 82 /
  7), harness-dev 76 OK, 15 oráculos OK (iter29 62, iter30 35); 0 `def` removido.
- D-35 (iter10/iter15, só nomes FAIL/ERROR, HEAD × cópia do portão final): IGUAL nos 2 Pythons (iter10 21, iter15 4 —
  os mesmos do HEAD) — `local/tech-lead/iter30/05-TASK-QA/d35-c4.txt`.
- `oracle verify` iter30: intacto.
- Matriz CA a CA:
  - CA-01 `--config-env` perigoso recusado → TestCA01 (oráculo) + test_iter30_git → PASS
  - CA-02 `GIT_CONFIG_COUNT/KEY_n/VALUE_n` recusado → TestCA02 + sondas do ciclo 2 (12/12) → PASS
  - CA-03 config de ambiente não inspecionável recusada → TestCA03 → PASS
  - CA-04 lista única por todas as portas → TestCA04; `DANGER_KEY_RE` único (revisão) → PASS
  - CA-05 controles livres → TestCA05 + TestCiclo4*.test_controles_livres → PASS
  - CA-06 escrita legítima sob symlink → TestCA06 (4 combinações) → PASS
  - CA-07 escrita para fora barrada → TestCA07 + 16 variantes da revisão → PASS
  - CA-08 correção chega aos alvos (0.18.0, entrada `harness`, docs) → TestCA08 + test_iter30_upgrade + suíte upgrade
    → PASS
- Veredito: **ACCEPT**.

### Handoff 06-TASK-REVIEW
- 1ª revisão (2026-11-25, general-purpose/opus, instância isolada, 36 turnos; snapshot vazio): **CHANGES_REQUESTED** —
  2 BLOQUEANTE·REGRESSÃO·CONFIRMADO (`env -- A=1 <cmd>` escondia o comando; chave com expansão em `--config-env`),
  reproduzidos pelo tech-lead → ciclo 4 da 02. MENORes pré-existentes: `GIT_DIR`/`GIT_WORK_TREE` (founder: B-104),
  recusa embrulhada em "não analisável" (guard.py:392), `env -C` sem mudar o cwd.
- 2ª revisão (2026-11-26, general-purpose/opus, instância NOVA, 30 turnos; snapshot `pre-revisor-c4.json` vazio):
  **APPROVED**. MATRIZ: CA-01..CA-08 PASS; RNF-01..RNF-04 PASS (RNF-02: 140 variantes HEAD × cópia, principal e
  subagente — nenhuma recusa virou permissão no Bash; única mudança de veredito de escrita = symlink externo que aponta
  para DENTRO da raiz, efeito pretendido do CA-06). Ciclo 4 conferido com variantes vizinhas.
- Findings PRÉ-EXISTENTES (não regressão) levados ao founder → **B-106 (P0, iter32)**: `env A-B=1 <cmd>` esconde o
  comando (principal e subagente); `git config --rename-section`/`--edit` como 5ª porta; wrappers fora da lista.
  Reproduzidos pelo tech-lead (`repro2.py`). MENOR: `git -c user.name=$V` com word-split (classe de `git commit $V`).
- Limites: a 2ª revisão não esperou o portão final (VERDE depois, ver 05) nem refez o D-35 (refeito pelo tech-lead:
  IGUAL).

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-11-24T20:47:05-0300
- Demanda: "B-54 + B-53"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-11-24T20:48:13-0300
- Produzido: problema enunciado; FEATURE-ID iter30
- Itens aprovados: 1: config-env e GIT_CONFIG_* cobrem a mesma família de chaves perigosas (core.hooksPath e remote.*.url); 2: recusa para qualquer ator, na git_problem (a confirmar na E2); 3: mesmo veredito nas 4 combinações raiz×caminho lexical/real
- Aprovação: "ok"
- Sha: 69b2fb0d1b0c86347ad372f0c3827f842e9efed9247ed5ae385e82d7bb4e17a8
- Próxima: E2 — investigação medida

### E2 — REJEITADA 2026-11-24T20:50:49-0300 · motivo: retirada pelo autor antes de apresentar: âncoras de linha F2 (359-362) e F4 (104) corrigidas
- Sha rejeitado: c9a51a705138c57e809a0f6cc8b8c1a59cab935f248412a7b3e1992f4bcc095c

### E2 — Investigação medida · CONCLUÍDA 2026-11-24T20:51:16-0300
- Produzido: investigação medida: B-54 9/15 passagens indevidas + 1 motivo errado; B-53 3/12 recusas indevidas; F1–F7 + F8/F9 descartados; exec-config (fsmonitor/pager) excluído → B-97
- Medido: B-54: 9 passam indevidamente de 15 (4 portas provadas no git 2.54); B-53: 3 de 12 recusados indevidamente, 6/6 recusas para fora corretas
- Aprovação: "ok"
- Sha: 2d7661f13e45f4710499f2f518ee2e3f0096f2a1bbb99fbd6d2e031b17ff4a6a
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-11-24T20:52:59-0300
- Produzido: FEATURE.md com CA-01..CA-08; contrato PASS
- Itens aprovados: 1: CA-03 recusa por variável (GIT_CONFIG_PARAMETERS/GLOBAL/SYSTEM/GIT_CONFIG), sem ler arquivo; 2: GIT_CONFIG_* perigoso recusado em qualquer subcomando, inclusive status; 3: fixture.py fora do escopo, testes novos montam raiz lexical própria
- Aprovação: "ok"
- Sha: 7c400fb26282f953c78b2cf2f4592f5c0e868658a57557f2d868ec7065fac6cd
- Próxima: E4 — decompor em tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-11-24T20:56:43-0300
- Produzido: 6 tasks (ORACULO, G1 git-config, G2 symlink, G3 versão, QA, REVIEW); contrato completo PASS; sonda OK
- Itens aprovados: 1: G2 só hcore.py, parar e devolver se precisar de guard.py; 2: oráculo cria o próprio symlink (portável); 3: revisão com ≥3 portas e ≥3 escritas para fora extras; 4: nenhuma task baixa
- Aprovação: "ok"
- Sha: 92720c5007c07bf6f0c3a7d9571cf4229fff1c9cd58a6a167d2c32808c636c8f
- Próxima: E5 — abrir a feature

### E5 — Abertura · CONCLUÍDA 2026-11-24T20:57:16-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: 206b97dbe40dccd90533bdf1d49a363e1754eaafdc2cfa2e10af23fb6bef7b03
- Próxima: oráculo por agente separado

### Abertura · 2026-11-24T20:57:19-0300
- Campanha: campanhas/iter30
- Tasks: 6 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter30 · etapa do motor: concluida · rodada: 0
- critério de parada: Oráculo iter30 100% verde (CA-01..CA-08) em python3 e /usr/bin/python3; oráculos iter13, iter16, iter18..iter29 inteiros verdes; iter10/iter15 sem regressão contra o HEAD (D-35); suítes do produto e harness-dev verdes; 0 `def` removido; VERSION 0.18.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/harness/engine/bashscan.py, scripts/harness/engine/guard.py, scripts/harness/engine/hcore.py, scripts/harness/tests/test_iter30_*.py, scripts/upgrade/tests/test_iter30_*.py, references/migrations.json5, docs/09-upgrade.md, VERSION, README.md

## Oráculo
- `campanhas/iter30/oraculo/ESPEC.md`
- `campanhas/iter30/oraculo/test_iter30.py`
- `campanhas/iter30/oraculo/base.txt`

## Decisões técnicas
- Lista única de chaves (`_danger_key`) em vez de uma regex por porta: a revisão confirmou 1 só regex no engine.
- Fail-closed para o que o `bashscan` não analisa (`env -S`, programa com chaves, chave expansível), nunca "deixa
  passar e confia".
- Nomes de variável git-config só contam quando o comando os ATRIBUI (evita falso positivo em `grep GIT_CONFIG_GLOBAL`).
- Symlink: só a forma lexical cai no fallback; a regra de "real dentro da raiz" segue no `decide_write`.
- Teste de catálogo nunca preso à VERSION atual (D-60/D-62/D-71): o oráculo da iter29 precisou de mudança oficial.

## Aprendizados
- A sonda própria do tech-lead pegou 6 portas que o oráculo deixava passar (ciclo 1); a revisão da feature pegou 2
  regressões que o oráculo e o portão não cobriam (ciclo 4). Em segurança, oráculo verde não basta: sonda diferencial
  HEAD × cópia por ator vale mais.
- Uma correção de wrapper (`_skip_wrapper_opts`) abriu uma porta mais larga que a fechada (`env -- A=1 <cmd>` escondia
  qualquer comando). Toda mudança de parsing precisa da sonda "o comando real ainda aparece?".
- Portão: 3 execuções perdidas (teste preso à versão; sessão encerrada derrubou o processo; parado pelo ciclo 4) e uma
  a mais porque o `conferir-commit.sh` exige no portão até o Arquivo permitido que não mudou. Rodar com `nohup`
  desacoplado da sessão; revisão em paralelo com o portão economiza ~40 min.
- O `feature.py criar` não reabre etapa aprovada (B-105): o B-104 não pôde entrar na iter31; virou iter32.
- `campanha.py fechar --concluir` reexecuta os passos anteriores e grava uma execução `default/sistema` a mais sem
  nota (`rounds/0/runs.jsonl`); a campanha conclui assim mesmo (decisão já registrada). Ruído, não defeito do produto.
- A campanha no motor ficou parada no `intake` até o fechamento (a abertura da iter30 não avançou as etapas; o script
  de aprovação parou depois do `gate stop`). Foi posta em dia no fechamento com a E2, o base.txt e os Handoffs.

## Arquivos da feature
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter30_git.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/tests/test_iter30_symlink.py`
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter30_upgrade.py`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
