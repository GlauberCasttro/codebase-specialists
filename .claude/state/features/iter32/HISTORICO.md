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

## [NOTA] 01-TASK-ORACULO — 2026-12-28T22:09:21-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 01-TASK-ORACULO — 2026-12-28T22:24:49-0300
- status: DONE · gate: PASS
- oráculo congelado 09525a57b476: 251 D vermelhos e 338 R verdes no HEAD nos 2 Pythons; calibração e cobertura repetidas pelo tech-lead

## [NOTA] 02-TASK-ENV-WRAPPER-LINK — 2026-12-28T22:27:04-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 05-TASK-CAIXA-DO-CAMINHO — 2026-12-28T22:27:04-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 02-TASK-ENV-WRAPPER-LINK — 2026-12-28T22:57:24-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 1: revisor CHANGES_REQUESTED, 3 bloqueantes reproduzidos pelo tech-lead (REVIEWS/02-TASK-ENV-WRAPPER-LINK.attempt-1.md); ciclo 2 com executor novo em opus

## [PASS] 05-TASK-CAIXA-DO-CAMINHO — 2026-12-28T23:44:17-0300
- status: DONE · gate: PASS
- régua harness 817 PASS nos 2 Pythons; oráculo CA-09/CA-10 verde; revisor isolado APPROVED; menor do parecer corrigido

## [NOTA] 06-TASK-FLAG-REPETIDA — 2026-12-28T23:44:18-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 02-TASK-ENV-WRAPPER-LINK — 2026-12-28T23:54:54-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 2: revisor CHANGES_REQUESTED, 1 bloqueante novo (argumento real tomado por comentário) reproduzido pelo tech-lead; os 3 do ciclo 1 resolvidos; régua harness 819 PASS; ciclo 3 (último do teto) com executor novo em opus

## [REJECT] 06-TASK-FLAG-REPETIDA — 2026-12-29T00:02:01-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 1: revisor CHANGES_REQUESTED, 2 bloqueantes reproduzidos pelo tech-lead (-- antes do subcomando; texto livre --algo= contado como flag); ciclo 2 com executor novo em opus

## [REJECT] 02-TASK-ENV-WRAPPER-LINK — 2026-12-29T00:29:15-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 3 (teto): revisor CHANGES_REQUESTED, 1 bloqueante reproduzido (isenção de pasta chamada git, decidida pelo tech-lead); demais resolvidos; régua harness 824 PASS; escalado ao founder

## [PASS] 06-TASK-FLAG-REPETIDA — 2026-12-29T00:30:57-0300
- status: DONE · gate: PASS
- régua harness 832 PASS nos 2 Pythons; oráculo CA-08/09/10 verde; revisor isolado APPROVED no ciclo 2

## [NOTA] 02-TASK-ENV-WRAPPER-LINK — 2026-12-29T11:06:06-0300
- status: IN_PROGRESS · gate: PENDENTE
- ciclo 4 autorizado pelo founder em 2026-12-29 ('sim'): remover a isenção de pasta chamada git; executor novo em opus

## [PASS] 02-TASK-ENV-WRAPPER-LINK — 2026-12-29T11:19:41-0300
- status: DONE · gate: PASS
- ciclo 4: régua harness 826 PASS nos 2 Pythons; oráculo CA-01/02/03/10 verde; revisor isolado APPROVED

## [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T11:19:41-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T11:43:35-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 1: revisor CHANGES_REQUESTED, 3 bloqueantes reproduzidos pelo tech-lead (flag de consulta lida de valor; expansão em opção do git config; unset que não vale para o shell); régua harness 839 PASS; ciclo 2 com executor novo em opus

## [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T11:43:35-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T12:50:58-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 2: revisor CHANGES_REQUESTED, 3 bloqueantes reproduzidos pelo tech-lead (valor de GIT_CONFIG_KEY_n trocado sem valer; opção global do git fora da lista; unset em lista de fundo); régua harness 857 PASS; ciclo 3 (último do teto) com executor novo em opus

## [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T12:50:58-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T13:19:42-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 3 (teto): revisor B APPROVED, revisor A CHANGES_REQUESTED com 1 bloqueante reproduzido (continuação de linha vira separador em _tokenize; já passava no HEAD); ciclo 2 resolvido; régua harness 869 PASS; escalado ao founder

## [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T13:42:50-0300
- status: IN_PROGRESS · gate: PENDENTE
- ciclo 4 autorizado pelo founder em 2026-12-29 ('sim'): continuação de linha em _tokenize e 2 testes pedidos pelos revisores. Regra de bloqueio aprovada na mesma resposta, para o resto da iter32: só reprovam recusa do HEAD perdida, forma escrita no CA ou forma simples; forma rebuscada vai para o BACKLOG

## [NOTA] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T13:42:50-0300
- status: IN_PROGRESS · gate: PENDENTE
- em paralelo com a 03, autorizado pelo founder em 2026-12-29 ('sim'): cópia separada iter32-g3, merge com a 03 depois

## [REJECT] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T14:16:58-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 1: revisor CHANGES_REQUESTED, 2 bloqueantes simples reproduzidos pelo tech-lead (bash -euo pipefail toma pipefail por script; valor separado de opção de node/php/ruby/perl/osascript tomado por script); ciclo 2 com executor novo em opus

## [NOTA] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T14:16:58-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T14:21:58-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 4: revisor CHANGES_REQUESTED, 1 bloqueante (recusa do HEAD perdida: comentário com aspa depois de continuação esconde comando dentro de script); CA-04/05/06/10 PASS; escalado ao founder

## [NOTA] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T16:00:49-0300
- status: IN_PROGRESS · gate: PENDENTE
- decisão do founder em 2026-12-29 ('sim, autorizo manter o critério e ajustar o teste antigo'): o CA-07 fica como está e os 5 casos de test_iter24_guard.py com variável no caminho do script passam a esperar recusa; esse arquivo entra nos permitidos da 04 só para isso

## [PASS] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T16:10:58-0300
- status: DONE · gate: PASS
- régua harness 929 PASS nos 2 Pythons; oráculo iter32 589, iter30 35 e iter31 82 PASS; revisor APPROVED no ciclo 2; ciclo 3 só de testes, por decisão do founder, conferido pelo tech-lead

## [NOTA] 07-TASK-VERSAO-DOCS — 2026-12-29T16:11:47-0300
- status: IN_PROGRESS · gate: PENDENTE
- em paralelo com a 03 (o script a deu por elegível: 04 e 06 DONE), na cópia iter32-g3; se a 03 mudar algo documentado, a doc é revista

## [PASS] 07-TASK-VERSAO-DOCS — 2026-12-29T16:28:55-0300
- status: DONE · gate: PASS
- régua PASS 2 Pythons (harness 929, upgrade 166, doctests 26); revisor APPROVED; ajustes de texto posteriores conferidos pelo tech-lead

## [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T16:35:17-0300
- status: IN_PROGRESS · gate: PENDENTE
- ciclo 5 autorizado pelo founder em 2026-12-29 ('sim'), acima do teto de 3: B-138 junto (comentário descartado antes das aspas), correção do cs-autonomo com continuação de linha em guard.py, e a linha 36 do SKILL.md (fora dos globs da E3)

## [REJECT] 06-TASK-FLAG-REPETIDA — 2026-12-29T16:36:53-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] reaberta pelo tech-lead: o oráculo antigo iter27 (TestCA05, textos do código sem flag en) falha por causa da forma das tabelas de flags do guard.py; comportamento do guard certo; ajuste de forma, com executor novo

## [NOTA] 07-TASK-VERSAO-DOCS — 2026-12-29T16:36:53-0300
- status: IN_PROGRESS · gate: PENDENTE
- reaberta para a linha 36 do SKILL.md, autorizada pelo founder em 2026-12-29 ('sim')

## [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T17:15:48-0300
- status: IN_PROGRESS · gate: FAIL
- [REJECT] ciclo 5: revisor CHANGES_REQUESTED, 1 bloqueante reproduzido (linha # que fecha texto, depois de ponto incerto, dentro de script); B-138 no comando direto e cs-autonomo resolvidos; oráculo 589 e harness 935 PASS; escalado ao founder com protótipo medido

## [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T18:06:17-0300
- status: IN_PROGRESS · gate: PENDENTE
- ciclo 6 autorizado pelo founder em 2026-12-29 ('sim, autorizo o 6º ciclo da 03'), proposto como o último; causa diagnosticada pelo tech-lead com protótipo descartável

## [PASS] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T19:06:50-0300
- status: DONE · gate: PASS
- ciclo 6: régua harness 938 PASS nos 2 Pythons; oráculo iter32 589 PASS; 0 das 57 formas da E2 passa; revisor APPROVED, 3 MENOR; ressalvas de uso legítimo vão ao aceite do founder

## [PASS] 06-TASK-FLAG-REPETIDA — 2026-12-29T19:06:50-0300
- status: DONE · gate: PASS
- ciclo 3: forma das tabelas, conteúdo idêntico; iter27 84 PASS, CA-08 PASS, harness 938 PASS nos 2 Pythons

## [PASS] 07-TASK-VERSAO-DOCS — 2026-12-29T19:06:50-0300
- status: DONE · gate: PASS
- SKILL.md l. 36-38 com ok do founder; doctests 26, upgrade 166, iter27 e iter31 PASS nos 2 Pythons

## [NOTA] 08-TASK-QA — 2026-12-29T19:06:50-0300
- status: IN_PROGRESS · gate: PENDENTE
