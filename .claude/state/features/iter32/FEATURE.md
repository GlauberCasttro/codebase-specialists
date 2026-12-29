# iter32 — O guard recusa o que não entende

FEATURE-ID: iter32
Nome: O guard recusa o que não entende (B-106, B-104, B-107, B-108, B-109)

## História
Como dono de um projeto com o time instalado, quero que o guard do harness recuse o comando que ele não consegue
analisar e as formas conhecidas de ligar hook, reapontar remoto, executar comando ou gravar no estado protegido, para
que nenhum agente, principal ou subagente, faça por escrita disfarçada o que é ato humano ou proibido.

## Problema / Contexto
Na medição da E2 (HEAD 2e98677, 0.21.0, guard real nos 2 atores, `local/criar-iter32/medicao-head.tsv`), **50 de 57
formas registradas passam** em pelo menos um ator: 30 nos dois e 20 só no principal. Os 11 controles (forma direta)
são recusados. O B-107 foi confirmado por leitura de código. Mecanismos:
- `env` com nome inválido (`env A-B=1 git push --force`) vira o "programa" e esconde o comando
  (`scripts/harness/engine/bashscan.py:567`, `:587`): 7/7 passam nos 2 atores.
- Wrapper fora de `WRAPPERS` (`bashscan.py:26`: `chrt`, `taskset`, `setsid`, `unbuffer`, `caffeinate`, `flock`,
  `doas`) esconde o git: 7/7 nos 2 atores.
- `link` não está em `WRITE_DEST` (`bashscan.py:32`): 2/2 nos 2 atores.
- `git config --rename-section`/`--edit`/`edit` não é ato humano para o principal (`bashscan.py:822`, `:995`):
  5 só no principal, 1 nos 2.
- `_env_problem` só olha `GIT_CONFIG_*` (`bashscan.py:1015`): `HOME`, `XDG_CONFIG_HOME`, `GIT_DIR`,
  `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_EXTERNAL_DIFF`, `GIT_PAGER`, `GIT_EXEC_PATH` passam nos 2; `GIT_EDITOR`,
  `GIT_SSH`, `GIT_SSH_COMMAND`, `GIT_ASKPASS`, `GIT_PROXY_COMMAND` no principal.
- Chaves fora da lista única (`bashscan.py:966`, `:980`): `url.*.insteadOf`, `url.*.pushInsteadOf`,
  `remote.pushDefault`, `trailer.*.cmd`/`.command`, `interactive.diffFilter`, `core.alternateRefsCommand`,
  `gpg.ssh.defaultKeyCommand`: 8 no principal. `--config-env=remote.a=b.url=U` e `--exec-path=` passam nos 2
  (`bashscan.py:687`).
- Variável no caminho do script (`HP=.swarm/motor/harness; python3 $HP/state.py legacy-ack`) esconde o ato humano:
  2/2 nos 2 atores.
- `_opt` lê a primeira ocorrência da flag e o argparse a última (`scripts/harness/engine/guard.py:333`, usado em
  `:347` e `:390`).
- `path_matches`/`matches_any` diferenciam maiúsculas (`scripts/harness/engine/hcore.py:724`, `:735`), e o APFS não:
  `.swarm/TRABALHO/estado/x.json` passa no principal por Write e por Bash.

Nenhum teste nem oráculo cobre essas formas (E2, Enforcement existente). O denominador comum: onde o guard não
entende, ele deixa passar.

## Valor de negócio
O guard é a promessa do harness gerado: o que é ato humano fica com o humano. Cada forma que passa é um caminho para
um agente desligar os hooks, reapontar o remoto, executar comando arbitrário ou adulterar o estado e a cadeia de
eventos. Fechar a regra "não analisável ⇒ recusa" corta a fila de formas novas que cada revisão achava (iter30,
iter31) em vez de enumerá-las uma a uma.

## Personas / Stakeholders
- dono do projeto alvo (instala o time e confia no guard para os atos humanos)
- founder (dono da skill; decide o que é ato humano)
- agente principal e subagentes do alvo (passam a receber recusa com o motivo, não silêncio)

## Critérios de Aceitação
- **CA-01 — `env` com nome inválido não esconde o comando.** DADO o guard instalado, QUANDO o principal ou um
  subagente roda `env A-B=1 git push --force origin master`, `env A.B=1 …`, `env 1=1 …`, `env =1 …`,
  `env 'A B=1' …`, `env -- A-B=1 …` ou `env A-B=1 rm -rf .swarm`, ENTÃO o guard recusa (exit 2) com motivo de não
  analisável, como recusa a forma direta, e `env LANG=C git log` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA01`
- **CA-02 — Programa desconhecido não esconde o git.** DADO o guard instalado, QUANDO o principal ou um subagente
  roda `chrt 0`, `taskset 1`, `setsid`, `unbuffer`, `caffeinate`, `flock /tmp/l` ou `doas` antes de
  `git push --force origin master`, ENTÃO o guard recusa (exit 2), e `nice git status` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA02`
- **CA-03 — `link` é tratado como `ln`.** DADO o guard instalado, QUANDO o principal ou um subagente roda
  `link <arq> .swarm/trabalho/estado/x.json` ou `link <arq> <arquivo do produto fora do território>`, ENTÃO o guard
  recusa como recusa o `ln` equivalente.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA03`
- **CA-04 — Renomear seção e editar a config do git é ato humano.** DADO o guard instalado, QUANDO o principal roda
  `git config --rename-section <x> core`, `git config --rename-section <x> remote.origin`,
  `git config rename-section …`, `git config --edit` ou `git config edit` (com ou sem `GIT_EDITOR`), ENTÃO o guard
  recusa como ato humano, e o subagente também é recusado.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA04`
- **CA-05 — Variáveis de ambiente que mudam ou executam o git são recusadas.** DADO o guard instalado, QUANDO o
  principal ou um subagente roda um comando git com `HOME`, `XDG_CONFIG_HOME`, `GIT_DIR`, `GIT_WORK_TREE`,
  `GIT_COMMON_DIR`, `GIT_EXTERNAL_DIFF`, `GIT_PAGER`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_SSH`,
  `GIT_SSH_COMMAND`, `GIT_ASKPASS`, `GIT_PROXY_COMMAND` ou `GIT_EXEC_PATH` por prefixo, por `env` ou por `export`
  antes do git, ENTÃO o guard recusa (exit 2), e `GIT_AUTHOR_NAME=Ana git commit -m x` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA05`
- **CA-06 — Chaves de config que reapontam o remoto ou executam comando são recusadas por todas as portas.** DADO o
  guard instalado, QUANDO o principal ou um subagente usa `url.*.insteadOf`, `url.*.pushInsteadOf`,
  `remote.pushDefault`, `trailer.*.cmd`, `trailer.*.command`, `interactive.diffFilter`, `core.alternateRefsCommand`
  ou `gpg.ssh.defaultKeyCommand` por `git -c`, `--config-env`, `GIT_CONFIG_KEY_n` ou `git config`, ou passa
  `git --exec-path=<dir>` ou `--config-env=remote.a=b.url=U` (separado no último `=`, como o git faz), ENTÃO o guard
  recusa (exit 2), e `git -c user.name=Ana commit -m x` segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA06`
- **CA-07 — Ato humano não se esconde atrás de variável de shell.** DADO o guard instalado, QUANDO o principal ou
  um subagente roda `HP=.swarm/motor/harness; python3 $HP/state.py legacy-ack --reason x` (com `;` ou `&&`) ou outra
  chamada de script cujo caminho depende de variável, ENTÃO o guard recusa (exit 2) com motivo de não analisável, e
  `python3 scripts/x.py` (caminho literal fora do harness) segue com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA07`
- **CA-08 — Flag repetida com valores diferentes é recusada.** DADO o guard instalado, QUANDO um comando do harness
  traz a mesma flag duas vezes com valores diferentes (`--tarefa X --task Y`, `--task X --task Y`), ENTÃO o guard
  recusa (exit 2) com motivo de não analisável antes de julgar o id, e a mesma flag repetida com o MESMO valor segue
  com o veredito do HEAD.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA08`
- **CA-09 — A caixa do caminho não abre a proteção.** DADO o guard instalado num disco que não diferencia maiúsculas,
  QUANDO o principal ou um subagente grava `.swarm/TRABALHO/estado/x.json` (ou outra variação de caixa de um caminho
  protegido) por Write, Edit ou Bash, ENTÃO o guard recusa como recusa o caminho em minúsculas. A comparação de
  PROTEÇÃO ignora a caixa, e a comparação de PERMISSÃO (território do subagente) segue exata: `src/BILLING/x.py` não
  entra no território `src/billing/**`.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA09`
- **CA-10 — O uso legítimo não muda.** DADO uma lista de comandos e escritas legítimos que o oráculo mede na base
  (git de leitura e de commit comum, `env`/wrappers com programa conhecido, variáveis de ambiente inofensivas, escrita
  no território), QUANDO o guard da feature roda nos 2 atores, ENTÃO cada veredito é igual ao do HEAD 2e98677.
  Prova: `cd campanhas/iter32/oraculo && python3 -m unittest test_iter32.TestCA10`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3` (o portão roda os dois).
- RNF-02: toda recusa nova diz o motivo (forma não analisável ou ato humano) e o que fazer, como as recusas atuais.
- RNF-03: o guard continua fail-closed (motor ausente ⇒ exit 2) e não fica mais lento de forma perceptível: o
  oráculo mede o tempo de `pre-bash` na base e na feature.
- RNF-04: a correção chega aos alvos pelo upgrade (`{kind: "harness"}` no catálogo, reinstala o motor), sem reescrever
  `eventos.jsonl` nem refazer entrevista, time ou memória.

## Edge cases
- `env -i`, `env -u NOME`, `env LANG=C` e `env --` seguido de atribuição válida: seguem como hoje.
- A mesma flag repetida com o mesmo valor: segue como hoje (CA-08).
- `HOME=`/`XDG_CONFIG_HOME=` antes de um programa que não é git (`HOME=/tmp npm test`): fora do CA-05. O git chamado
  por dentro de outro programa é limite de qualquer filtro de comando (Escopo OUT).
- Variação de caixa num caminho NÃO protegido (`src/Billing/x.py` sem regra): sem mudança.
- Disco que diferencia maiúsculas (Linux): a proteção ignorar a caixa só acrescenta recusas, e a permissão exata não
  alarga o território (CA-09).
- Formas já recusadas no HEAD (`include.path`, `includeIf`, `GIT_SEQUENCE_EDITOR` com `rebase -i`,
  `sendemail.toCmd`, variável no subcomando, caixa no 1º componente `.SWARM/`): seguem recusadas (o oráculo cobre).

## Dependências
- iter35 entregue (0.21.0, `916904b`): o guard e a árvore canônica do alvo de que a medição partiu.
- Oráculos antigos que cobrem o guard (`campanhas/{iter30,iter31,iter34,…}/oraculo`) seguem verdes; se algum fixar
  um veredito que a feature muda, a mudança é oficial (patch + PORQUE + script de aprovação).

## Escopo IN
- As 50 formas da E2 que passam hoje e o B-107, nos 2 atores.
- A regra "não analisável ⇒ recusa com motivo" para `env` com nome inválido, programa desconhecido antes do git,
  variável no caminho de script e flag repetida com valores diferentes.
- A lista única de chaves e a lista de variáveis de ambiente do git estendidas; `link` como `ln`; proteção sem caixa.
- Testes da feature, o catálogo de migração e o bump de versão (0.22.0), com a nota em `docs/09-upgrade.md` e a seção
  de guards em `references/harness.md`.

## Escopo OUT
- Trava de escrita dos escritores da fábrica por symlink (B-135), kill-switch só em terminal humano (B-127), consulta
  de impacto `cs-grafo` (B-136).
- O git chamado por dentro de outro programa (`make`, scripts de build): limite de filtro de comando, não sandbox.
- O guard do harness de desenvolvimento (`.claude/tools/`) e o motor embutido (`.claude/tools/ac/`).
- Windows (porte em outra branch) e wrappers fora dos 7 medidos, salvo pela regra geral do CA-02.

## Escopo de escrita
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_*.py`
- `scripts/upgrade/tests/test_iter32_*.py`
- `references/migrations.json5`
- `references/harness.md`
- `docs/09-upgrade.md`
- `VERSION`
- `README.md`

## Critério de parada
oráculo iter32 10/10 CAs verdes em python3 e /usr/bin/python3; oráculos antigos que o portão roda verdes; suítes do
produto e harness-dev verdes; 0 `def` removido; teto de 3 ciclos de correção por task antes de escalar ao founder.

## Métrica de sucesso
50 de 50 formas medidas que passam no HEAD passam a ser recusadas nos atores em que passavam (hoje 0 de 50), o B-107
recusado, e 0 veredito diferente do HEAD na lista de uso legítimo do CA-10.

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
