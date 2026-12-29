# HISTORICO — feature iter32

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-12-28T22:06:47-0300 — Abertura da feature iter32
- campanha: campanhas/iter32 (ac.py init; escopo: scripts/harness/engine/bashscan.py, scripts/harness/engine/hcore.py, scripts/harness/engine/guard.py, scripts/harness/tests/test_*.py, scripts/upgrade/tests/test_iter32_*.py, references/migrations.json5, references/harness.md, docs/09-upgrade.md, VERSION, README.md)
- tasks: 9 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    Base: HEAD 2e98677 (0.21.0). Método: `local/criar-iter32/medir.py` passa cada forma do registro pelo guard REAL
    (`scripts/harness/engine/guard.py pre-bash` / `pre-write`, o mesmo hook que o agente aciona), para o principal e para
    o subagente (`agent_type: dev-billing`), num repo de `fixture.make_repo()`. Ao lado de cada família vai um CONTROLE: a
    forma direta, que tem de ser recusada. Saída: `local/criar-iter32/medicao-head.tsv` (rc 0 = passa, 2 = recusa).
    Disco do fixture: não diferencia maiúsculas (APFS).
    
    ## Inventário
    - 57 formas do registro (B-104, B-106, B-108, B-109) + 11 controles, medidos pelos 2 atores = 136 decisões do guard.
      O B-107 foi medido por leitura de código (`guard.py:333`), porque a divergência é entre o guard e o argparse.
    - Os 11 controles são recusados pelos 2 atores (11/11): o guard bloqueia a forma direta e a medição discrimina.
    - Formas por família (passa = rc 0 em pelo menos um ator):
    
      | Família | Formas | Passa nos 2 | Só no principal | Recusada nos 2 |
      |---|---|---|---|---|
      | B-106.1 `env` com nome inválido | 7 | 7 | 0 | 0 |
      | B-106.2 `config --rename-section`/`edit` | 6 | 1 | 5 | 0 |
      | B-106.3 wrapper fora da lista | 7 | 7 | 0 | 0 |
      | B-106.4 `link` | 2 | 2 | 0 | 0 |
      | B-104 chaves/variáveis de config e ambiente | 28 | 11 | 13 | 4 |
      | B-108 ato humano por variável de shell | 3 | 2 | 0 | 1 |
      | B-109 caixa do caminho | 4 | 0 | 2 | 2 |
      | **Total** | **57** | **30** | **20** | **7** |
    
    - Superfície: `scripts/harness/engine/bashscan.py` (1085 linhas), `hcore.py` (1273), `guard.py` (973); 25 arquivos
      de teste em `scripts/harness/tests/` citam `bashscan`/`guard.py`.
    
    ## Classificação
    - muda: 50 formas que passam em pelo menos um ator (30 nos dois + 20 só no principal) + o B-107 = 51 casos.
    - não muda (já recusadas no HEAD, medidas e descartadas): 7. São `git -c include.path`, `includeIf.*.path`,
      `GIT_SEQUENCE_EDITOR` com `rebase -i`, `sendemail.toCmd`, a variável no SUBCOMANDO (`S=legacy-ack; … $S`) e as duas
      variações de caixa no 1º componente (`.SWARM/…`, `.Swarm/…/Estado/…`).
    - congelado: 0.
    - Soma: 50 + 7 = 57 formas medidas; o B-107 à parte.
    - Ator exposto: das 50 que passam, 20 passam só no principal. No subagente, o território já recusa `git config`,
      `fetch`/`push` com `-c` e a escrita fora do território. O principal é o ator que a feature mais protege, e os 30 casos
      que passam nos dois são os mais graves (o subagente também os usa).
    
    ## Exclusões
    - Não refiz o EFEITO com git real nesta etapa: o efeito de cada forma (liga hook, reaponta remoto, executa comando)
      foi provado com git real nas revisões de origem (iter30 e iter31, registradas no BACKLOG). Aqui medi só o
      veredito do guard; o oráculo da feature reprova pela decisão do guard e, onde couber, pelo efeito real.
    - Wrappers: medi os 7 do registro. Outros (`script`, `expect`, `ssh localhost`, `xargs`, interpretadores com `-c`)
      ficaram fora desta medição; a regra "programa desconhecido que recebe `git` como argumento" é o que a feature decide
      (E1, pergunta 2).
    - `export` só medido para `GIT_DIR`; as outras variáveis `GIT_*` só como prefixo do comando.
    - Fora do universo: o guard do harness de desenvolvimento (`.claude/tools/`), o motor embutido (`.claude/tools/ac/`),
      Windows (porte em outra branch), a trava de escrita dos escritores da fábrica (B-135).
    
    ## Achados
    - F1 — `scripts/harness/engine/bashscan.py:567` — a atribuição de prefixo só é reconhecida se o nome casar
      `^[A-Za-z_][A-Za-z0-9_]*=`. Com `env`, o nome inválido (`A-B=1`, `A.B=1`, `1=1`, `=1`, `'A B=1'`, depois de `env --`)
      vira o "programa" (`prog_tok`, linha 587), e o comando real (`git push --force`, `rm -rf .swarm`) some da análise.
      Medido: 7/7 passam nos 2 atores (`_skip_wrapper_opts`, linha 903).
    - F2 — `scripts/harness/engine/bashscan.py:26` — `WRAPPERS` tem 11 nomes (`sudo`, `env`, `nohup`, `time`, `command`,
      `exec`, `nice`, `ionice`, `stdbuf`, `timeout`, `builtin`). `chrt`, `taskset`, `setsid`, `unbuffer`, `caffeinate`,
      `flock` e `doas` não estão lá, então o git vira argumento de programa desconhecido. Medido: 7/7 passam nos 2 atores
      (controle `nice git push --force`: recusado).
    - F3 — `scripts/harness/engine/bashscan.py:32` — `WRITE_DEST` tem `ln` mas não `link`. Medido: `link README.md
      .swarm/trabalho/estado/x.json` e `link … src/billing/novo.py` passam nos 2 atores (controle com `ln`: recusado).
    - F4 — `scripts/harness/engine/bashscan.py:822` e `:995` — o guard conhece `--rename-section`/`edit` em
      `git config`, mas para o PRINCIPAL o veredito não é ato humano. Medido: 5 formas passam só no principal, e
      `git config edit` (sem traço) passa nos dois.
    - F5 — `scripts/harness/engine/bashscan.py:1015` — `_env_problem` só olha `GIT_CONFIG_*` (linha 1021). `HOME`,
      `XDG_CONFIG_HOME`, `GIT_DIR`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_EXTERNAL_DIFF`, `GIT_PAGER` e `GIT_EXEC_PATH`
      passam nos 2 atores; `GIT_EDITOR`, `GIT_SSH`, `GIT_SSH_COMMAND`, `GIT_ASKPASS` e `GIT_PROXY_COMMAND` passam no
      principal. Medido: 9 variáveis em 2 atores, 5 só no principal.
    - F6 — `scripts/harness/engine/bashscan.py:980` (`_danger_key`) e `:966` (`DANGER_KEY_RE`) — `url.*.insteadOf`,
      `url.*.pushInsteadOf`, `remote.pushDefault`, `trailer.*.cmd`, `trailer.*.command`, `interactive.diffFilter`,
      `core.alternateRefsCommand` e `gpg.ssh.defaultKeyCommand` não estão na lista única: 8 passam no principal.
    - F7 — `scripts/harness/engine/bashscan.py:687` — `--config-env=remote.a=b.url=U` passa nos 2 atores (o guard separa no
      1º `=`, o git no último). `--exec-path=` (opção global do git) também passa nos 2.
    - F8 — `scripts/harness/engine/bashscan.py:587` — a variável no PROGRAMA é recusada (`programa via variável`), mas a
      variável no CAMINHO do script não é. `HP=.swarm/motor/harness; python3 $HP/state.py legacy-ack` passa nos 2 atores,
      com `;` e com `&&` (controle com o caminho literal: recusado). A variável no SUBCOMANDO (`$S`) é recusada:
      DESCARTADO como furo.
    - F9 — `scripts/harness/engine/guard.py:333` — `_opt` devolve a PRIMEIRA ocorrência da flag, e o argparse fica com a
      ÚLTIMA. `guard.py:347` e `:390` decidem o id da tarefa por `_opt(rest, "--task")`, então `--tarefa X --task Y` faz o
      guard julgar X enquanto o comando age sobre Y.
    - F10 — `scripts/harness/engine/hcore.py:724` (`path_matches`) e `:735` (`matches_any`) — a comparação diferencia
      maiúsculas. Medido: `.swarm/TRABALHO/estado/x.json` passa no principal por Write e por Bash (`echo x >`); o disco do
      fixture não diferencia, então o arquivo cairia no estado protegido. A variação no 1º componente (`.SWARM/…`) já é
      recusada nos 2 atores: o mecanismo dessa recusa entra na correção, sem suposição aqui.
    - F11 (DESCARTADO por medição) — `include.path`, `includeIf.*.path`, `GIT_SEQUENCE_EDITOR` (com `rebase -i`) e
      `sendemail.toCmd` já são recusados nos 2 atores no HEAD (o registro do B-104 é anterior às iter31/iter34).
    
    ## Enforcement existente
    - 16 oráculos de campanha citam o guard (`campanhas/{iter9,10,14,16,18,20,21,22,23,24,26,30,31,34,35,m5}/oraculo`), e
      25 arquivos de teste em `scripts/harness/tests/`. Nenhum teste nem oráculo cobre as formas medidas: zero
      ocorrência de `A-B=1`, `chrt`, `rename-section`, `include.path`, `GIT_PAGER`, `GIT_DIR=`, `--exec-path`, `$HP`, `link`
      ou caixa trocada em `.swarm/`. As ocorrências de `HOME=` (`test_iter23_arvore.py:321`, `campanhas/iter35`) e de
      `TRABALHO` (`campanhas/iter35`, constante `TRABALHO_OK`) são outro uso, não estas formas.
    - O oráculo da iter30 cobre as portas de config conhecidas (`-c`, `--config-env`, `GIT_CONFIG_*`, `config`) para as
      chaves da lista única; a iter31 acrescentou as chaves que executam comando (B-97). A feature estende essas listas e
      as portas; os oráculos antigos têm de seguir verdes (o portão roda iter30 e iter31).
