# iter32 — O guard recusa o que não entende (B-106, B-104, B-107, B-108, B-109)

## Resumo
A iter32 (0.22.0) muda a regra do guard do harness instalado: o que ele não consegue analisar passa a ser recusado, com o
motivo e o que fazer, para o agente principal e para subagentes. Fecham B-106, B-104, B-107, B-108, B-109 e B-138. Passam a
ser recusados: `env` com nome inválido, programa desconhecido que recebe `git`, `link` sobre área protegida, edição da config
do git, variáveis de ambiente e chaves de config que mudam ou executam o git, script cujo caminho vem de variável, flag
repetida com valores diferentes e caminho protegido escrito em outra caixa.

Medido no portão VERDE (2026-12-29 20:07, HEAD df51edf + 16 arquivos): oráculo test_iter32 589/589 nos 2 Pythons; no HEAD,
os 251 testes D eram vermelhos. Das 57 formas da E2, 50 passavam no HEAD e 0 passam na feature; 11/11 controles recusados.
harness 803 → 938 testes, upgrade 157 → 166. Tempo por comando: até +24 ms. Upgrade real 0.21.0 → 0.22.0 com
`eventos.jsonl` intacto. QA ACCEPT; Review isolada APPROVED.

## Critérios de aceite
### CA-01 — `env` com nome inválido não esconde o comando
DADO o guard instalado, QUANDO o principal ou um
  subagente roda `env A-B=1 git push --force origin master`, `env A.B=1 …`, `env 1=1 …`, `env =1 …`,
  `env 'A B=1' …`, `env -- A-B=1 …` ou `env A-B=1 rm -rf .swarm`, ENTÃO o guard recusa (exit 2) com motivo de não
  analisável, como recusa a forma direta, e `env LANG=C git log` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA01`

### CA-02 — Programa desconhecido não esconde o git
DADO o guard instalado, QUANDO o principal ou um subagente
  roda `chrt 0`, `taskset 1`, `setsid`, `unbuffer`, `caffeinate`, `flock /tmp/l` ou `doas` antes de
  `git push --force origin master`, ENTÃO o guard recusa (exit 2), e `nice git status` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA02`

### CA-03 — `link` é tratado como `ln`
DADO o guard instalado, QUANDO o principal ou um subagente roda
  `link <arq> .swarm/trabalho/estado/x.json` ou `link <arq> <arquivo do produto fora do território>`, ENTÃO o guard
  recusa como recusa o `ln` equivalente.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA03`

### CA-04 — Renomear seção e editar a config do git é ato humano
DADO o guard instalado, QUANDO o principal roda
  `git config --rename-section <x> core`, `git config --rename-section <x> remote.origin`,
  `git config rename-section …`, `git config --edit` ou `git config edit` (com ou sem `GIT_EDITOR`), ENTÃO o guard
  recusa como ato humano, e o subagente também é recusado.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA04`

### CA-05 — Variáveis de ambiente que mudam ou executam o git são recusadas
DADO o guard instalado, QUANDO o
  principal ou um subagente roda um comando git com `HOME`, `XDG_CONFIG_HOME`, `GIT_DIR`, `GIT_WORK_TREE`,
  `GIT_COMMON_DIR`, `GIT_EXTERNAL_DIFF`, `GIT_PAGER`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_SSH`,
  `GIT_SSH_COMMAND`, `GIT_ASKPASS`, `GIT_PROXY_COMMAND` ou `GIT_EXEC_PATH` por prefixo, por `env` ou por `export`
  antes do git, ENTÃO o guard recusa (exit 2), e `GIT_AUTHOR_NAME=Ana git commit -m x` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA05`

### CA-06 — Chaves de config que reapontam o remoto ou executam comando são recusadas por todas as portas
DADO o
  guard instalado, QUANDO o principal ou um subagente usa `url.*.insteadOf`, `url.*.pushInsteadOf`,
  `remote.pushDefault`, `trailer.*.cmd`, `trailer.*.command`, `interactive.diffFilter`, `core.alternateRefsCommand`
  ou `gpg.ssh.defaultKeyCommand` por `git -c`, `--config-env`, `GIT_CONFIG_KEY_n` ou `git config`, ou passa
  `git --exec-path=<dir>` ou `--config-env=remote.a=b.url=U` (separado no último `=`, como o git faz), ENTÃO o guard
  recusa (exit 2), e `git -c user.name=Ana commit -m x` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA06`

### CA-07 — Ato humano não se esconde atrás de variável de shell
DADO o guard instalado, QUANDO o principal ou
  um subagente roda `HP=.swarm/motor/harness; python3 $HP/state.py legacy-ack --reason x` (com `;` ou `&&`) ou outra
  chamada de script cujo caminho depende de variável, ENTÃO o guard recusa (exit 2) com motivo de não analisável, e
  `python3 scripts/x.py` (caminho literal fora do harness) segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA07`

### CA-08 — Flag repetida com valores diferentes é recusada
DADO o guard instalado, QUANDO um comando do harness
  traz a mesma flag duas vezes com valores diferentes (`--tarefa X --task Y`, `--task X --task Y`), ENTÃO o guard
  recusa (exit 2) com motivo de não analisável antes de julgar o id, e a mesma flag repetida com o MESMO valor segue
  com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA08`

### CA-09 — A caixa do caminho não abre a proteção
DADO o guard instalado num disco que não diferencia maiúsculas,
  QUANDO o principal ou um subagente grava `.swarm/TRABALHO/estado/x.json` (ou outra variação de caixa de um caminho
  protegido) por Write, Edit ou Bash, ENTÃO o guard recusa como recusa o caminho em minúsculas. A comparação de
  PROTEÇÃO ignora a caixa, e a comparação de PERMISSÃO (território do subagente) segue exata: `src/BILLING/x.py` não
  entra no território `src/billing/**`.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA09`

### CA-10 — O uso legítimo não muda
DADO uma lista de comandos e escritas legítimos que o oráculo mede na base
  (git de leitura e de commit comum, `env`/wrappers com programa conhecido, variáveis de ambiente inofensivas, escrita
  no território), QUANDO o guard da feature roda nos 2 atores, ENTÃO cada veredito é igual ao do HEAD 2e98677.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA10`

## Linha do tempo
- 2026-12-28T21:53:02-0300 · inicio E0
- 2026-12-28T21:53:46-0300 · proposta E1
- 2026-12-28T21:54:17-0300 · aprovacao E1
- 2026-12-28T21:57:21-0300 · proposta E2
- 2026-12-28T21:59:34-0300 · aprovacao E2
- 2026-12-28T22:01:37-0300 · proposta E3
- 2026-12-28T22:02:56-0300 · aprovacao E3
- 2026-12-28T22:05:24-0300 · proposta E4
- 2026-12-28T22:05:59-0300 · aprovacao E4
- 2026-12-28T22:06:23-0300 · proposta E5
- 2026-12-28T22:06:42-0300 · aprovacao E5
- 2026-12-28T22:06:47-0300 · abertura abertura
- [NOTA] 2026-12-28T22:06:47-0300 — Abertura da feature iter32
- [NOTA] 01-TASK-ORACULO — 2026-12-28T22:09:21-0300
- [PASS] 01-TASK-ORACULO — 2026-12-28T22:24:49-0300
- [NOTA] 02-TASK-ENV-WRAPPER-LINK — 2026-12-28T22:27:04-0300
- [NOTA] 05-TASK-CAIXA-DO-CAMINHO — 2026-12-28T22:27:04-0300
- [REJECT] 02-TASK-ENV-WRAPPER-LINK — 2026-12-28T22:57:24-0300
- [PASS] 05-TASK-CAIXA-DO-CAMINHO — 2026-12-28T23:44:17-0300
- [NOTA] 06-TASK-FLAG-REPETIDA — 2026-12-28T23:44:18-0300
- [REJECT] 02-TASK-ENV-WRAPPER-LINK — 2026-12-28T23:54:54-0300
- [REJECT] 06-TASK-FLAG-REPETIDA — 2026-12-29T00:02:01-0300
- [REJECT] 02-TASK-ENV-WRAPPER-LINK — 2026-12-29T00:29:15-0300
- [PASS] 06-TASK-FLAG-REPETIDA — 2026-12-29T00:30:57-0300
- [NOTA] 02-TASK-ENV-WRAPPER-LINK — 2026-12-29T11:06:06-0300
- [PASS] 02-TASK-ENV-WRAPPER-LINK — 2026-12-29T11:19:41-0300
- [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T11:19:41-0300
- [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T11:43:35-0300
- [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T11:43:35-0300
- [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T12:50:58-0300
- [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T12:50:58-0300
- [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T13:19:42-0300
- [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T13:42:50-0300
- [NOTA] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T13:42:50-0300
- [REJECT] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T14:16:58-0300
- [NOTA] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T14:16:58-0300
- [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T14:21:58-0300
- [NOTA] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T16:00:49-0300
- [PASS] 04-TASK-VARIAVEL-NO-CAMINHO — 2026-12-29T16:10:58-0300
- [NOTA] 07-TASK-VERSAO-DOCS — 2026-12-29T16:11:47-0300
- [PASS] 07-TASK-VERSAO-DOCS — 2026-12-29T16:28:55-0300
- [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T16:35:17-0300
- [REJECT] 06-TASK-FLAG-REPETIDA — 2026-12-29T16:36:53-0300
- [NOTA] 07-TASK-VERSAO-DOCS — 2026-12-29T16:36:53-0300
- [REJECT] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T17:15:48-0300
- [NOTA] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T18:06:17-0300
- [PASS] 03-TASK-CONFIG-AMBIENTE — 2026-12-29T19:06:50-0300
- [PASS] 06-TASK-FLAG-REPETIDA — 2026-12-29T19:06:50-0300
- [PASS] 07-TASK-VERSAO-DOCS — 2026-12-29T19:06:50-0300
- [NOTA] 08-TASK-QA — 2026-12-29T19:06:50-0300
- [PASS] 08-TASK-QA — 2026-12-29T21:23:04-0300
- [PASS] 09-TASK-REVIEW — 2026-12-29T21:23:04-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo do guard que recusa o que não entende (CA-01..CA-10) | ORACULO | — | DONE | PASS |
| 02-TASK-ENV-WRAPPER-LINK | `env` com nome inválido, programa desconhecido antes do git e `link` | CORRECAO | G1 | DONE | PASS |
| 03-TASK-CONFIG-AMBIENTE | Config do git e variáveis de ambiente que mudam ou executam o git | CORRECAO | G1 | DONE | PASS |
| 04-TASK-VARIAVEL-NO-CAMINHO | Ato humano não se esconde atrás de variável de shell | CORRECAO | G1 | DONE | PASS |
| 05-TASK-CAIXA-DO-CAMINHO | A caixa do caminho não abre a proteção | CORRECAO | G2 | DONE | PASS |
| 06-TASK-FLAG-REPETIDA | Flag repetida com valores diferentes é recusada | CORRECAO | G2 | DONE | PASS |
| 07-TASK-VERSAO-DOCS | 0.22.0, catálogo de migração e documentação do guard | CORRECAO | G3 | DONE | PASS |
| 08-TASK-QA | Portão, oráculos e CA a CA | QA | — | DONE | PASS |
| 09-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Executor: oraculista separado (general-purpose · opus), contratado por `rh.py ficha` (`local/tech-lead/iter32/01-TASK-ORACULO/ficha-oraculista.txt`). Não viu cópia do corretor.
- Contratado: oraculista (general-purpose, opus) · iter32 aberta sem oráculo congelado: quem testa não constrói · resultado: ESPEC + 589 testes, aceitos na conferência do tech-lead.
- Arquivos: `campanhas/iter32/oraculo/ESPEC.md` e `campanhas/iter32/oraculo/test_iter32.py` (TestCalibracao + TestCA01..TestCA10; guard real por subprocesso, 2 atores, HOME em tempdir).
- Base no HEAD df51edf (produto igual ao de 2e98677), rodada pelo tech-lead (`head-py3.txt`, `head-usrbin.txt` na pasta da ficha): `python3` 3.13 → RC 1, Ran 589, failures=411 (uma por ator), errors=0, 20 s; `/usr/bin/python3` 3.9 → RC 1, as mesmas contagens, 63 s. São 251 métodos D vermelhos e 338 R verdes, iguais nos 2 Pythons; nenhuma falha é de R.
- D por CA: CA01 13, CA02 18, CA03 8, CA04 16, CA05 68, CA06 70, CA07 16, CA08 11, CA09 31, CA10 0 (trava de uso legítimo, 151 R).
- Calibração repetida pelo tech-lead (`calibrar.sh`): guard que sempre sai 0 → 251 D e 200 R vermelhos; guard que sempre sai 2 → 193 R vermelhos, entre eles 151/151 do CA-10. O oráculo reprova "recusa tudo".
- Cobertura (`cobertura.py`): 68/68 linhas de `medicao-head.tsv` presentes, com o mesmo veredito por ator.
- Escopo por snapshot (`vivo.json`): só os 2 arquivos (mais `custo.jsonl`, do tech-lead); privacidade 0 achados.
- Congelado: `oracle freeze` 09525a57b476 (ESPEC.md + test_iter32.py); `oracle verify` intacto.
- Interpretações aceitas pelo tech-lead (ESPEC, "Contratos que o oráculo fixa"): flag de LISTA repetida segue como no HEAD, a recusa do CA-08 vale para flag de valor único; CA-07 pela letra (qualquer variável no caminho do script, inclusive `$HOME` e `for`); CA-02 vale para programa qualquer antes do git.
- Limites: motivo da recusa (RNF-02, "antes de julgar o id") e erro interno do guard (também sai 2) ficam para a revisão; RNF-04 fica para as suítes; D do CA-09 pulam em disco que diferencia maiúsculas; não provado por execução que os 251 D e os 338 R são satisfazíveis juntos.
- Pendência para o founder: formas vizinhas que passam no HEAD e nenhum CA cobre (ESPEC, seção própria).

### Handoff 02-TASK-ENV-WRAPPER-LINK
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclos 2, 3 e 4 opus, instâncias novas. O ciclo 4 passou do teto de 3 com autorização do founder (2026-12-29, "sim").
- **Onde:** cópia do G1, `local/work/iter32/codebase-specialists`.
- **Arquivos:**
  - `scripts/harness/engine/bashscan.py`: `env` com nome inválido não analisável; `_runs_git`/`_nomeia_git` recusam `git`, ou caminho terminado em `/git`, seguido de qualquer argumento quando o programa não está nas listas fechadas `TEXT_PROGS`, `NAME_LISTS`, `FILE_PROGS`, `PKG_SUBS`; `_marca_comentarios`/`_Comentario` tiram comentário real só dessa regra; `link` em `WRITE_DEST` com a semântica de `ln`.
  - `scripts/harness/tests/test_iter32_env.py` (novo, 23 testes).
- **CA-01, CA-02, CA-03, CA-10:** com TestCalibracao, RC 0, 216 testes em `python3` e em `/usr/bin/python3` (tech-lead).
- **Régua (tech-lead, versão final):** harness 826 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons (base 803 + 23).
- **Escopo por snapshot:** só os 2 arquivos; privacidade 0; nenhum `def` do HEAD removido; `_script_content` igual ao HEAD.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclos 1, 2 e 3 CHANGES_REQUESTED, ciclo 4 APPROVED. Pareceres em `REVIEWS/02-TASK-ENV-WRAPPER-LINK.attempt-{1,2,3,4}.md`.
- **Decisão do founder:** sem isenção de pasta. `go test ./internal/git -v` e `pytest tests/git -v` são recusados; com o caminho por último passam, e a mensagem ensina isso.
- **Ressalvas (MENOR):** `python3 .swarm/motor/harness/mem.py buscar git -k 5` (chamada pelo motor) passou a ser recusado, enquanto `cs-memoria buscar git -k 5` segue passando; caminho até o git com `=` ou `://` no meio não é visto.
- **Pré-existente (decisão do founder):** `rg --pre git …` e `if [[ … ]] comando` do zsh.
- **Para a 03 e a 04:** o motivo entra em `s.unanalyzable` sem `return`, para não enfraquecer recusa seguinte; os prefixos de `env` seguem em `envs`.
- **Para a 07 (docs):** programa desconhecido que recebe `git` seguido de argumento é recusado; o caminho terminado em `/git` vai por último.

### Handoff 03-TASK-CONFIG-AMBIENTE
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclos 2 a 6 opus, instâncias novas. Os ciclos 4, 5 e 6 passaram do teto de 3, cada um com autorização do founder em 2026-12-29.
- **Onde:** `local/work/iter32/codebase-specialists`, versão unida das tasks 02 a 07.
- **Arquivos:**
  - `scripts/harness/engine/bashscan.py`: variáveis de ambiente do git (`ENV_GIT_RUN`, `_env_grava`, `_env_persiste`), opções globais (`_git_sub`), `git config` por zona e chave (`_config_*`, `DANGER_KEY_RE`); continuação de linha juntada como o shell faz (`_junta_linhas`); aspa de comentário inerte (`_comentarios_inertes`, B-138); script com trecho incerto analisado em duas leituras (`_leituras_do_script`): o ato visto em qualquer uma recusa.
  - `scripts/harness/engine/guard.py`: `decide_bash` julga o ato humano do `cs-autonomo` no texto cru e no texto com as linhas juntas (decisão do founder, 2026-12-29).
  - `scripts/harness/tests/test_iter32_config.py` (novo, 60 testes).
- **CA-04, CA-05, CA-06, CA-10:** oráculo iter32 inteiro, 589 testes, RC 0 em `python3` e em `/usr/bin/python3`; iter30 35, iter31 82 e iter34 23 verdes (tech-lead).
- **Régua (tech-lead, versão final):** harness 938 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons.
- **Medição da E2:** 50 das 57 formas passavam no HEAD; 0 passam na cópia, nos 2 atores.
- **Escopo por snapshot:** só os arquivos acima; privacidade 0; nenhum `def` do HEAD removido.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclos 1 a 5 CHANGES_REQUESTED (no 3, um de dois revisores aprovou), ciclo 6 APPROVED. Pareceres em `REVIEWS/03-TASK-CONFIG-AMBIENTE.attempt-{1..6}.md`.
- **Ressalvas (MENOR), para o aceite do founder:** continuação de linha depois de `$'..'`, `IFS=$'\n'` ou `m["x"]=1` é recusada, e passava no HEAD; no comando direto, comentário com apóstrofo dentro de `( )` ou de array também. A mensagem ensina a saída nos dois casos. Texto patológico de 1 MB passa do timeout do hook. Falta um teste para a dúvida que recusa na última leitura.
- **B-138:** fechado aqui, no comando direto e em script.
- **Fora do alcance (B-142):** portas do git medidas e não cobertas, todas já no HEAD.

### Handoff 04-TASK-VARIAVEL-NO-CAMINHO
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclo 2 opus; ciclo 3 opus (só testes). Instâncias distintas.
- **Onde:** cópia separada `local/work/iter32-g3/codebase-specialists` (paralelo com a 03, autorizado pelo founder em 2026-12-29), integrada à cópia oficial `local/work/iter32/codebase-specialists`; as duas ficaram idênticas.
- **Arquivos:**
  - `scripts/harness/engine/bashscan.py`: caminho de script com variável de shell é não analisável, nos 2 atores; tabelas de opções com valor por interpretador (`INTERP_VALOR`, `INTERP_CARREGA`, `_opcao_valor`, `SHELL_RC`) para achar o script certo.
  - `scripts/harness/tests/test_iter32_variavel.py` (novo).
  - `scripts/harness/tests/test_iter24_guard.py`: 5 casos com variável no caminho passaram de 0 para 2, e os equivalentes literais seguem em 0. Fora da lista original; decisão do founder em 2026-12-29 ("sim, autorizo manter o critério e ajustar o teste antigo").
- **CA-07, CA-10:** oráculo da iter32 inteiro, RC 0, 589 testes em `python3` e em `/usr/bin/python3`; iter30 35 e iter31 82 verdes; `oracle verify` intacto (tech-lead).
- **Régua (tech-lead, versão final):** harness 929 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons. A 03, no mesmo arquivo, ainda vai mudar: o conjunto é medido de novo depois dela.
- **Escopo por snapshot:** só os arquivos acima; privacidade 0; nenhum `def` do HEAD removido.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclo 1 CHANGES_REQUESTED, ciclo 2 APPROVED (`REVIEWS/04-TASK-VARIAVEL-NO-CAMINHO.attempt-{1,2}.md`). O ciclo 3 só mexeu em testes, depois do parecer: diff conferido pelo tech-lead, sem revisor novo; a REVIEW da feature o cobre.
- **Ressalvas (MENOR, pré-existentes):** `node --test a.js $T/b.js` e opções de node fora da tabela passam; `zsh --rcfile rc $D/run.sh` passa no guard, mas o zsh 5.9 recusa a opção e não roda o script (relato do executor).
- **Para a 03:** o comentário em `_script_content` (`bash $PWD/x.sh` "segue como antes (opaco)") ficou desatualizado.
- **Para a 07 (docs):** `SKILL.md`, `docs/07-evals-e-qualidade.md` e `evals/README.md` ensinam `$CS`/`$SK` no caminho do script, forma agora recusada; escrever o caminho por extenso ou com `~/`. O `SKILL.md` está fora dos globs da E3 e pede ok do founder.

### Handoff 05-TASK-CAIXA-DO-CAMINHO
- **Executor** (Claude Code · general-purpose · sonnet, passado pelo tech-lead): ciclo 1 e um ajuste depois do parecer.
- **Onde:** cópia própria do G2, `local/work/iter32-g2/codebase-specialists` (o `guard.py` importa `bashscan` e `hcore`; numa cópia só, um executor veria a edição parcial do outro). A junção com a cópia do G1 é do tech-lead, antes da 07.
- **Arquivos:**
  - `scripts/harness/engine/hcore.py`: `matches_protected` = comparação exata OU sem caixa (casefold dos dois lados); só para recusar. `matches_any` segue exata (permissão).
  - `scripts/harness/engine/guard.py`: proteção sem caixa em `decide_write` (registros do humano, hardlink, `protected`, sessão, árvore, pasta que contém área protegida, `protected_paths`, `frozen`) e em `check_diff`; `_as_protected` dá o nome canônico do aceite e da spec do mandato.
  - `scripts/harness/tests/test_iter32_caixa.py` (novo, 14 testes).
- **Permissão, exata:** `lead_write_allow`, `allowed_paths`, auto-memória, `engine_owned` e `in_flight` no `check_diff`.
- **CA-09 e CA-10:** TestCalibracao + TestCA09 + TestCA10 → RC 0, 267 testes em `python3` e em `/usr/bin/python3` (rodados pelo tech-lead sobre a versão final).
- **Régua (tech-lead, versão final, `local/tech-lead/regua_paralela.py`):** harness 817 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons (base 803 + 14; mesmos 16 skips).
- **Escopo por snapshot:** só os 3 arquivos; privacidade 0; nenhum `def` removido.
- **Revisão isolada** (general-purpose · opus, instância distinta): APPROVED, com 1 MENOR·REGRESSÃO (`?` × `ß`), corrigida depois do parecer exatamente como ele indicou; o tech-lead conferiu o diff, e o revisor não reviu essa mudança (a REVIEW da feature a cobre). Parecer: `REVIEWS/05-TASK-CAIXA-DO-CAMINHO.attempt-1.md`.
- **Limites:** não rodou em disco que diferencia maiúsculas; `engine.py:1082` e `cmds.py:851` (`protected_paths` no verify e na entrega) seguem exatos, fora dos arquivos permitidos.
- **Pré-existentes (candidatos ao BACKLOG, decisão do founder):** nome protegido em NFC gravado em NFD; `rm -rf` de pasta listada em `protected_paths`.

### Handoff 06-TASK-FLAG-REPETIDA
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclo 2 opus, instância nova.
- **Onde:** cópia do G2, `local/work/iter32-g2/codebase-specialists`, sobre a task 05.
- **Arquivos:**
  - `scripts/harness/engine/guard.py`: `repeated_flag_problem` recusa a mesma flag (nomes en e pt) com valores diferentes, antes de qualquer `_opt`; tabelas fechadas `LIST_FLAGS`, `BOOL_FLAGS`, `BOOL_ONLY_IN` e `KNOWN_FLAGS`; `_is_flag` segue a regra do argparse; `--` antes do subcomando é ignorado; `_argv_do_motor` faz o guard julgar também a linha que o motor lê depois de `hcore.rewrite_pt_flags`.
  - `scripts/harness/tests/test_iter32_flag.py` (novo, 15 testes; `TestTabelaIgualAosParsers` prende as tabelas aos parsers reais).
- **CA-08 e CA-10:** TestCalibracao + TestCA08 + TestCA09 + TestCA10 → RC 0, 300 testes em `python3` e em `/usr/bin/python3` (tech-lead).
- **Régua (tech-lead, versão final):** harness 832 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons (base 803 + 14 da 05 + 15).
- **Escopo por snapshot:** só os 2 arquivos; privacidade 0; nenhum `def` removido.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclo 1 CHANGES_REQUESTED (`--` antes do subcomando; texto livre `--algo=` lido como flag), ciclo 2 APPROVED. Pareceres em `REVIEWS/06-TASK-FLAG-REPETIDA.attempt-{1,2}.md`.
- **Exceção aceita pelo tech-lead:** o mesmo valor repetido é recusado quando o descarte da flag pt pelo motor muda o que ele executa (caso de ato do humano).
- **Ressalva (MENOR):** flag nova sem entrada na tabela faz o teste falhar com diff truncado, sem dizer qual tabela atualizar.
- **Pré-existente (decisão do founder):** id posicional confundido com o valor de uma flag (`entregar --risk T-1 T-2`).
- **Para a 07 (docs):** flag de valor único repetida com valores diferentes é recusada, também com `--` antes do subcomando; flag de lista repetida e mesmo valor seguem como antes; quem criar flag no parser atualiza as tabelas do `guard.py`.
- **Ciclo 3 (2026-12-29, executor novo em opus):** as quatro tabelas do `guard.py` passaram de string com `.split()` para tuplas, um nome por string, porque o oráculo antigo iter27 (`TestCA05`) reprova string de código que cite flag em inglês. Conteúdo idêntico, conferido pelo tech-lead por script; `test_iter32_flag.py` acompanhou. iter27 84 PASS e CA-08 PASS nos 2 Pythons; harness 938 PASS na versão unida. O revisor do ciclo 5 da 03 também conferiu o conteúdo idêntico das tabelas.

### Handoff 07-TASK-VERSAO-DOCS
- **Executor** (Claude Code · general-purpose · sonnet, passado pelo tech-lead): ciclo 1 e dois ajustes de texto.
- **Onde:** cópia `local/work/iter32-g3/codebase-specialists`, em paralelo com a 03 (parada, à espera do founder); integrada depois à cópia oficial `local/work/iter32/codebase-specialists`, as duas idênticas.
- **Arquivos:** `VERSION` e `README.md` (0.22.0); `references/migrations.json5` (entrada `to: "0.22.0"`, só `harness`); `docs/09-upgrade.md` (§ Migração 0.22.0); `references/harness.md` (§ 4, "não analisável ⇒ recusa"); `scripts/upgrade/tests/test_iter32_upgrade.py` (novo, 9 testes).
- **CA-01 a CA-09 (documentados) e RNF-04:** PASS; o revisor comparou a doc com o guard num alvo temporário.
- **Régua (tech-lead, versão final, 2 Pythons, 0 falhas e 0 erros):** harness 929 (16 skips); upgrade 166 (7 skips; base 157 + 9); doctests 26 (1 skip só no 3.9, igual à base). O mapa pede a régua completa por causa do `VERSION`: fica para o QA (08).
- **Escopo por snapshot:** só os 6 arquivos; privacidade 0; entradas antigas do catálogo iguais às do HEAD.
- **Correção pedida pelo tech-lead antes do parecer:** a doc dizia que o kill-switch só vale em terminal humano (é o B-127, não feito) e limitava o `env` inválido ao git.
- **Revisão isolada** (general-purpose · sonnet, instância distinta): APPROVED (`REVIEWS/07-TASK-VERSAO-DOCS.attempt-1.md`). Os ajustes de texto que ela sugeriu entraram depois, conferidos pelo tech-lead; a REVIEW da feature os cobre.
- **Limites:** o motor antigo do teste é simulado por sobrescrita, não é o 0.21.0 real; `test_entradas_antigas_intactas` só confere o `kind` da 0.21.0.
- **`SKILL.md`, l. 36-38 (autorizado pelo founder em 2026-12-29, fora dos globs da E3; executor em opus):** `$CS` é só abreviação; no comando, caminho por extenso ou com `~/`. Medido no guard: a forma com variável é recusada, as duas recomendadas passam. doctests 26 PASS; iter27 e iter31 inteiros PASS.
- **Depois da 03 final:** nenhum comportamento documentado mudou.

### Handoff 08-TASK-QA
- **QA:** Claude Code · general-purpose · sonnet, instância isolada, em duas partes (medição e leitura do portão). Veredito ACCEPT.
- **Portão:** 1ª rodada VERMELHA só por 82 pastas criadas no HOME por rodadas paralelas do tech-lead sem `CS_FABRICA_DIR` (B-147); nenhum teste falhou. 2ª rodada, mesmos bytes: VERDE, 82 linhas OK nos 2 Pythons.
- **CA-01 a CA-10, RNF-01 a RNF-04:** PASS (matriz no FEATURE.md).
- **E2:** 50/57 formas passam no HEAD, 0/57 na feature, controles 11/11.
- **Evidências:** `local/portao-iter32/portao.out`, `local/tech-lead/iter32/08-TASK-QA/`. O QA não escreveu na cópia nem no projeto (snapshot).
- **Limites:** upgrade real em alvo sintético; a régua não mede uso real.

### Handoff 09-TASK-REVIEW
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, modo feature. Veredito APPROVED, condicionado ao portão VERDE e ao QA ACCEPT (cumpridos).
- **Cobriu** também o que mudou depois dos pareceres pontuais: `test_iter24_guard.py`, a correção `?` × `ß` da 05, os textos da 07, o `SKILL.md` e as tabelas de flags da 06.
- **Findings:** 4 MENOR, nenhum bloqueante (B-144, B-145, B-148). Parecer: `REVIEWS/09-TASK-REVIEW.attempt-1.md`.
- **Independência:** instância distinta de todos os executores; não é revisão humana. Não escreveu nada (snapshot).

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-12-28T21:53:02-0300
- Demanda: "pushei, abre a iter32"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-28T21:54:17-0300
- Produzido: problema enunciado (guard deixa passar o que não entende: B-106, B-104, B-107, B-108, B-109); FEATURE-ID iter32
- Itens aprovados: 1: os cinco itens entram juntos; 2: não analisável ⇒ recusa com motivo, lista explícita só para chaves/variáveis de efeito conhecido; 3: B-109 compara sem diferenciar maiúsculas sempre
- Aprovação: "ok"
- Sha: 447d138bdcbf3f364a8a5fb8f67902152d01dc779cf8782e9f9b989eb8449ef3
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-28T21:59:34-0300
- Produzido: investigação medida no HEAD 2e98677: 57 formas + 11 controles pelo guard real, 2 atores; achados F1..F11
- Medido: 50/57 formas passam (30 nos 2 atores, 20 só no principal), 7 já recusadas; controles 11/11 recusados; B-107 por leitura (guard.py:333); 0 testes/oráculos cobrem as formas
- Aprovação: "ok"
- Sha: 4555e9d173178c416590c91b6c86dedb9826714a8fe6e31e8f85e44b51f2ddaa
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-28T22:02:56-0300
- Produzido: FEATURE.md: 10 CAs (CA-01..CA-10), escopo de 10 globs, parada 10/10, versão 0.22.0
- Itens aprovados: CA-09: proteção ignora a caixa, permissão (território) exata; Escopo OUT: git chamado por dentro de outro programa
- Aprovação: "ok"
- Sha: c1f7d44712a561e70c92ed829b44911387cb93caba5c64c8519131ba0aa9c0eb
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-28T22:05:59-0300
- Produzido: 9 tasks: oráculo, G1 (02→03→04, bashscan), G2 (05→06, hcore+guard), G3 (07, versão/docs), QA, REVIEW; 14 arquivos de correção
- Aprovação: "ok"
- Sha: 6551e2c2459aa0ba4758a01fc143ae0979055ca16f9cb125c567841c55daffda
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-28T22:06:42-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: 0339059a3da52c4c5b03baa001060fd681ff26135bc6af4d6e89ec17544f1fa6
- Próxima: oráculo por agente separado

### Abertura · 2026-12-28T22:06:47-0300
- Campanha: campanhas/iter32
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter32 · etapa do motor: concluida · rodada: 0
- critério de parada: oráculo iter32 10/10 CAs verdes em python3 e /usr/bin/python3; oráculos antigos que o portão roda verdes; suítes do produto e harness-dev verdes; 0 `def` removido; teto de 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/harness/engine/bashscan.py, scripts/harness/engine/hcore.py, scripts/harness/engine/guard.py, scripts/harness/tests/test_*.py, scripts/upgrade/tests/test_iter32_*.py, references/migrations.json5, references/harness.md, docs/09-upgrade.md, VERSION, README.md, SKILL.md

## Oráculo
- `campanhas/iter32/oraculo/ESPEC.md`
- `campanhas/iter32/oraculo/test_iter32.py`

## Decisões técnicas
- "Não analisável" entra em `s.unanalyzable` com motivo e nunca encurta a leitura, para não enfraquecer outra recusa.
- O texto é lido como o shell lê antes de qualquer análise: continuação de linha juntada (`_junta_linhas`), aspa e barra de
  comentário neutralizadas (`_comentarios_inertes`). Onde a leitura não é certa, o comando direto é recusado; o script é
  analisado em duas leituras (`_leituras_do_script`), e o ato visto em qualquer uma recusa.
- A variável no caminho do script não é expandida. 5 casos de `test_iter24_guard.py` mudaram de expectativa e o `SKILL.md`
  passou a mandar escrever o caminho por extenso ou com `~/` (D-113).
- Proteção de caminho sem caixa, permissão exata (`matches_protected` × `matches_any`).
- As tabelas de flags do `guard.py` guardam um nome por string: o oráculo iter27 reprova texto de código com flag em inglês.
- Regra de bloqueio das revisões (D-113): só reprova recusa do HEAD perdida, forma escrita num CA ou forma simples; a
  rebuscada vai ao BACKLOG. Limitações aceitas no B-144.

## Aprendizados
- A 03 levou 6 ciclos porque cada correção do leitor abria um caso vizinho. O que convergiu foi o diferencial contra bash e
  zsh reais (rodar o texto e conferir se o guard vê o ato), não a leitura do código: vale pedi-lo desde o 1º ciclo.
- Um protótipo do tech-lead acertou 25 sondas próprias e reabriu 12 casos da suíte. Sonda não substitui a suíte.
- Rodar os oráculos antigos antes do QA achou cedo o conflito com o iter27.
- O portão deu VERMELHO por pastas criadas no HOME por rodadas paralelas sem `CS_FABRICA_DIR` (B-147): 1 h 30 perdida. Toda
  rodada paralela ao portão tem de isolar a fábrica.
- Uma frase ambígua no prompt do executor virou afirmação falsa na doc (kill-switch em terminal humano, B-127, não feito).
  Medir no guard cada afirmação da doc antes da revisão pegou o erro.
- Custo: 30 agentes em opus e 8 em sonnet (contagem por agente único; o `custo.py resumo` conta repetidos, B-143).

## Arquivos da feature
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter32_env.py`
- `scripts/harness/tests/test_iter32_config.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter32_variavel.py`
- `scripts/harness/tests/test_iter24_guard.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/tests/test_iter32_caixa.py`
- `scripts/harness/tests/test_iter32_flag.py`
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `references/harness.md`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter32_upgrade.py`
- `SKILL.md`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
