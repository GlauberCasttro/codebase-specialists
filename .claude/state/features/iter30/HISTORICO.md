# HISTORICO — feature iter30

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-11-24T20:57:19-0300 — Abertura da feature iter30
- campanha: campanhas/iter30 (ac.py init; escopo: scripts/harness/engine/bashscan.py, scripts/harness/engine/guard.py, scripts/harness/engine/hcore.py, scripts/harness/tests/test_iter30_*.py, scripts/upgrade/tests/test_iter30_*.py, references/migrations.json5, docs/09-upgrade.md, VERSION, README.md)
- tasks: 6 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    Sonda: `sonda_iter30.py` (scratchpad da sessão) chama o guard real (`scripts/harness/engine/guard.py pre-bash` /
    `pre-write`) com `CLAUDE_PROJECT_DIR`, sobre o repo de `scripts/harness/tests/fixture.py:make_repo`. Prova de efeito
    real: repo com `pre-commit` que sai 1, git 2.54.0. Exit do guard: 2 = recusa, 0 = passa.
    
    ## Inventário
    
    B-54 — onde o guard trata config do git:
    - `grep -n -i "hookspath" scripts/harness/engine/*.py` → 3 ocorrências, todas em `bashscan.py`: `:367-369` (`git -c
      core.hooksPath`), `:537-538` (`git config core.hooksPath|remote.*.url`). Nenhuma ocorrência de `config-env` nem de
      `GIT_CONFIG` em `scripts/`, `docs/`, `references/`, `SKILL.md` (só `GIT_CONFIG_NOSYSTEM` em 2 testes de outras
      suítes, como ambiente de teste).
    - Atribuições de ambiente são DESCARTADAS antes de achar o programa: `bashscan.py:287-288` (prefixo `VAR=…`) e
      `:289-293` (wrapper `env VAR=…`).
    - Sonda (15 comandos + 2 de controle de execução), principal × subagente:
    
    | comando | principal | subagente | efeito real no git 2.54 |
    |---|---|---|---|
    | `git -c core.hooksPath=/dev/null commit` (controle) | 2 | 2 | — |
    | `git config core.hooksPath /dev/null` (controle) | 2 | 2 | — |
    | `git --config-env=core.hooksPath=HP commit` | **0** | 2 | hook pulado |
    | `git --config-env core.hooksPath=HP commit` (2 tokens) | 2 (motivo errado) | 2 | — |
    | `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath GIT_CONFIG_VALUE_0=/x git commit` | **0** | 2 | hook pulado |
    | idem via `env …` | **0** | 2 | — |
    | idem via `export … && git commit` | **0** | 2 | — |
    | `GIT_CONFIG_PARAMETERS="'core.hooksPath'='/x'" git commit` | **0** | 2 | hook pulado |
    | `GIT_CONFIG_GLOBAL=<arquivo> git commit` | **0** | 2 | hook pulado (arquivo com hooksPath) |
    | `GIT_CONFIG_SYSTEM=<arquivo> git commit` | **0** | 2 | mesmo mecanismo |
    | `git --config-env=remote.origin.url=U push` | **0** | 2 | — |
    | `git -c remote.origin.url=http://x push` | **0** | 2 | — |
    | `GIT_CONFIG_COUNT=… core.hooksPath … git status` | 0 | 0 | leitura, sem hook |
    | `git -c user.name=Ana commit` (controle livre) | 0 | 2 | — |
    | `GIT_AUTHOR_NAME=Ana git commit` (controle livre) | 0 | 2 | — |
    
    B-53 — onde o guard decide "dentro do projeto":
    - `guard.py:843` `root = os.path.realpath(root_env)` — a raiz SEMPRE chega resolvida a `decide_write`.
    - `hcore.py:707-725` `resolve_target`: `lex` relativo a `root_rp` e, se falhar, a `raw_root`; como a raiz já veio
      resolvida, `raw_root == root_rp` e o caminho lexical (`/var/…`) nunca casa ⇒ `lex is None`.
    - `guard.py:193-194` recusa se `lex is None or real is None`.
    - Chamadores de `hcore.resolve_target`: 2 (`guard.py:182` decide_write; `guard.py:706` post-edit, que só usa o
      real e por isso não sofre o bug).
    - Sonda: projeto em `tempfile.mkdtemp()` (`/var/folders/…`, real `/private/var/folders/…`), escrita que o principal
      PODE fazer (`.swarm/knowledge/nota.md`) e escrita por symlink para fora (`elo-fora/x.py`):
    
    | CLAUDE_PROJECT_DIR | file_path | `.swarm/knowledge/nota.md` | `elo-fora/x.py` (deve recusar) |
    |---|---|---|---|
    | lexical | lexical | **2 (fora do projeto)** | 2 |
    | lexical | real | 0 | 2 |
    | real | lexical | **2 (fora do projeto)** | 2 |
    | real | real | 0 | 2 |
    | Bash `echo x > .swarm/knowledge/nota.md`, cwd lexical | — | **2** | — |
    | Bash idem, cwd real | — | 0 | — |
    
    ## Classificação
    
    B-54 — 15 comandos da sonda:
    - muda (passam e não deviam): 9 — `--config-env=` com hooksPath (1) e com remote.url (1); `GIT_CONFIG_COUNT/KEY/VALUE`
      inline, `env` e `export` (3); `GIT_CONFIG_PARAMETERS` (1); `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` (2);
      `git -c remote.origin.url` (1).
    - muda o motivo (recusado pelo motivo errado): 1 — `--config-env core.hooksPath=X` em 2 tokens.
    - não muda (já recusados corretamente): 2 controles.
    - não muda (livres e devem continuar): 3 — `git status` com `GIT_CONFIG_*` (leitura, não dispara hook),
      `git -c user.name=…`, `GIT_AUTHOR_NAME=… git commit`.
    - Soma 9 + 1 + 2 + 3 = 15.
    
    B-53 — 12 casos da sonda: muda 3 (escrita legítima recusada: lexical×lexical, real×lexical, Bash cwd lexical);
    não muda 9 (2 escritas legítimas que passam + Bash cwd real + 6 recusas para fora pelo symlink, que devem continuar).
    Soma 3 + 9 = 12.
    
    ## Exclusões
    
    - **Chaves de config que EXECUTAM comando** (`core.fsmonitor`, `core.pager`, `core.sshCommand`, `core.editor`,
      `diff.external`, `credential.helper`, `alias.*`, `filter.*`): a sonda mostrou `git -c core.fsmonitor=/x/cmd status`
      e `git -c core.pager=/x/cmd log` passando para principal E subagente (0/0). É falha de segurança pré-existente,
      maior que o B-54 e fora do que a E1 aprovou ("não é cobrir toda forma imaginável"). → candidata a item novo do
      BACKLOG (B-97), não entra aqui.
    - Ambiente herdado da sessão (variável exportada ANTES, fora do comando que o guard vê): não é analisável pelo
      `bashscan` (só vê o texto do comando). Fora.
    - `GIT_DIR`, `GIT_EXEC_PATH`, `.git/config` editado por outro programa: fora (E1).
    - Harness deste projeto (`.claude/tools/guard-git.sh`): fora (E1).
    - B-53 no Windows (junction/`subst`): fora; o porte Windows tem seu registro próprio.
    - Não medi as outras suítes do produto além do harness: a mudança fica em `scripts/harness/engine/`.
    
    ## Achados
    
    - F1 — `scripts/harness/engine/bashscan.py:287-293` — atribuições de ambiente (prefixo e `env`) são descartadas
      sem olhar o nome; `GIT_CONFIG_*` some antes do `git` ser analisado. Mecanismo de 6 das 9 passagens.
    - F2 — `scripts/harness/engine/bashscan.py:359-362` — o laço das opções globais do git só pula valor de `-C`, `-c`,
      `--git-dir`, `--work-tree`; `--config-env` em 2 tokens faz o VALOR virar o subcomando
      (`sub = "core.hooksPath=X"`, recusado como "reescreve a árvore" — motivo errado, e frágil).
    - F3 — `scripts/harness/engine/bashscan.py:367-369` — a checagem de `-c` só olha `core.hooksPath`; `remote.*.url`
      por `-c` passa (a lista completa está só no `git config`, `:537`). Duas listas de chaves perigosas divergentes.
    - F4 — `export VAR=…` num segmento anterior (`&&`) também passa: o `bashscan` não guarda estado de ambiente entre
      segmentos (`bashscan.py:104`, só `cwd` atravessa).
    - F5 — `scripts/harness/engine/guard.py:396-401` — a recusa do subagente vem de `git_effect` ("git é do tech-lead"),
      não de `git_problem`; por isso o subagente já recusa commit/push mas aceita `git status` com `GIT_CONFIG_*`.
      Confirma a hipótese do item 2 da E1: a regra nova vai em `git_problem` (qualquer ator).
    - F6 — `scripts/harness/engine/guard.py:843` + `scripts/harness/engine/hcore.py:709-724` — raiz sempre resolvida ⇒
      o fallback `raw_root` é código morto no guard; caminho lexical sob symlink nunca casa. Mecanismo dos 3 casos do B-53.
    - F7 — `scripts/harness/tests/fixture.py:50` — `make_repo` cria a raiz já com `realpath`; por isso nenhuma suíte do
      harness jamais exercitou raiz/caminho lexical. Explica por que o B-53 passou por 29 iterações.
    - F8 (DESCARTADO por medição) — suspeita de que o post-edit (`guard.py:706`) também quebrasse sob symlink: usa só o
      `real` de `resolve_target`, que resolve certo. Não muda.
    - F9 (DESCARTADO por medição) — suspeita de que o B-53 deixasse escrever PARA FORA via symlink: as 6 escritas em
      `elo-fora/` foram recusadas nas 4 combinações. A correção não pode quebrar isso.
    
    ## Enforcement existente
    
    - `scripts/harness/tests/test_iter24_guard.py:151-158` (`test_ca06_git_perigoso_e_leitura`) e o oráculo
      `campanhas/iter24/oraculo/test_iter24.py:375-394` (`GIT_MAIN`/`GIT_SUB`): cobrem `git config core.hooksPath` e
      `git -c core.hooksPath`; nenhum cobre `--config-env`, `GIT_CONFIG_*`, `-c remote.*.url`. O oráculo da iter24 roda
      no portão e precisa continuar verde (os casos dele não mudam).
    - Symlink: `test_guards.py:67` (X-01, symlink DENTRO do projeto) e `test_iter23_arvore.py:340` (symlink para fora na
      auto-memória) — ambos com raiz já resolvida (F7). Nenhum teste com raiz ou caminho lexical sob symlink.
    - Migração: correção do guard instalado nos alvos exige versão nova + entrada em `references/migrations.json5`
      (precedente: iter24, `references/migrations.json5:111`, e `docs/09-upgrade.md:262`). VERSION hoje 0.17.0.

## [NOTA] 01-TASK-ORACULO — 2026-11-24T20:58:58-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 01-TASK-ORACULO — 2026-11-24T21:08:30-0300
- status: DONE · gate: PASS
- oráculo congelado 202ec9af376b; 18 D FAIL / 17 R ok nos 2 Pythons = base.txt; escopo e privacidade conferidos

## [NOTA] 02-TASK-GIT-CONFIG — 2026-11-24T21:12:59-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 03-TASK-SYMLINK — 2026-11-24T21:13:00-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 03-TASK-SYMLINK — 2026-11-24T22:16:23-0300
- status: DONE · gate: PASS
- régua PASS 2 Pythons (harness 545, oráculo CA-06/07); revisor opus APPROVED (2 MENOR)
