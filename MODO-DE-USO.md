# codebase-specialists — modo de uso

Monta, para um repositório, um time de agentes que **conhece** o código (território de escrita, regras técnicas e de
negócio, termos, histórico, comandos reais) e prova isso numa sonda com gabarito mecânico. Instala um harness com
estado, guards e memória. Emite para Claude Code, Cursor, Copilot e Codex.

## Antes de rodar

| | |
|---|---|
| Repositório | `git status` limpo — a skill escreve em `.swarm/`, `.claude/`, `.cursor/`, `.github/`, `.codex/`, `AGENTS.md`, `CLAUDE.md` (bloco gerenciado, com backup) e `Makefile` (uma linha `include`) |
| Runtime | `python3` ≥ 3.9 (só stdlib). As ferramentas do repo (testes, lint) instaladas melhoram o scan; ausentes viram `unavailable`, sem culpar o repo |
| Tempo | modo padrão: ~20–30 min num repo pequeno/médio; `--full`: ~2× |
| Outro harness | a skill instala **um harness só**. Se o repo já tem outro (v8: `.swarm/instance.json`, `scripts/harness/`, `.claude/kernel/`, hooks de terceiros no `.claude/settings.json`), o `init` **recusa sem escrever** (exit 3) e mostra o plano de substituição — veja "Repo com outro harness" |
| Limite de uso | usa vários subagentes (lotes de até 3). Se a sua janela estiver acabando, encerre a etapa e continue numa sessão nova (veja "Retomar") |

## Rodar — comando

Na sessão do Claude Code aberta **no repositório**:

| Comando | Faz |
|---|---|
| `/codebase-specialists` | monta o time no modo padrão (rápido) |
| `/codebase-specialists --full` | modo certificado (mesa redonda + refino) |
| `/codebase-specialists status` | onde a execução está; não altera nada |
| `/codebase-specialists retomar` | continua de onde parou (outra sessão, limite de uso) |
| `/codebase-specialists uso` | mostra este guia |
| `/codebase-specialists upgrade` | repo já tem o time e a skill evoluiu: mostra o **plano** (`cs.py upgrade`: o que muda, o que fica preservado, o que sai de `.swarm/`; não escreve). Com o seu OK, `cs.py upgrade --apply` (backup em `fabrica:copias/upgrade-<de>-<para>`, na pasta da fábrica; se algo falhar, restaura; leva o rastro antigo da `.swarm/` para a pasta da fábrica) |

Ou em linguagem natural:

- `monta o time de agentes pra esse repo` → **modo padrão (rápido)**: scan, entrevista, time, cartões, exame,
  harness, gates. Sem mesa redonda e sem refino; agente reprovado sai `nao-especialista`.
- `monta o time ... --full` → **certificado**: inclui mesa redonda (revisão cruzada + cético) e até 2 ciclos de
  refino por agente reprovado. Use quando o time vai operar sozinho por muito tempo.

## Os toques com você (onde você muda o resultado)

1. **Plataformas** (init) — default: as 4.
2. **Entrevista de lacunas** (scan.6) — só o que o código não diz: regras de negócio que nunca quebram, quem decide
   o quê, áreas congeladas, o que é "feito". **Responda de verdade**: cada "não sei" vira um `gap.*` e o agente
   pergunta em vez de supor.
3. **Roster** (specialize.2) — nomes, territórios e porquê. Ajuste pela CLI antes de aprovar:
   `team roster move "<glob>" --to <agente>` · `rename <de> <para>` · `add` · `remove` (globs **sempre entre aspas**).
4. **O que será escrito fora de `.swarm/`** — a skill mostra a lista (`emit --dry-run`, `harness install
   --dry-run`) antes de escrever.
5. **Aprovação final** — GO só se todos os agentes passaram na sonda e os 16 gates estão verdes.
6. **Saneamento** (fim do init, approve.4) — `cs.py sanitize` mostra o plano (tamanhos; não apaga nada) e
   `cs.py sanitize --apply` apaga `fabrica:temporario/` (na pasta da fábrica) e `__pycache__`, grava `.swarm/.gitignore` e diz o que
   entra no commit. Script deixado em `fabrica:temporario/` aparece como DEFEITO (contorno manual) — anote para a `auto-correcao`.

## Onde fica o que a skill gera — `.swarm/`

Tudo o que a skill gera no alvo mora em `.swarm/`: `.swarm/projeto/execucao.json5` (progresso e `skill_version`),
`.swarm/projeto/fatos/`, `.swarm/trabalho/estado/` (árvore de itens), `.swarm/motor/harness/` (motor e guard), `.swarm/motor/comandos/cs-*`,
`.swarm/trabalho/memoria/`. A pasta tem **três zonas** (árvore canônica): `motor/` (o que roda), `projeto/` (o que o scan sabe,
incluindo `conhecimento/` com inventário, grafo e roteiros, e `aprovacoes/` com o `veredito.md` — veredito curto por agente,
gerado pela máquina, que NÃO é aprovação humana) e `trabalho/` (o que muda no dia a dia), mais o runtime `.engine/`. O rastro da
fábrica (sondas, painel, etapas, rascunhos `fabrica:temporario/`, backups `fabrica:copias/`…) NÃO mora no alvo: fica na
**pasta da fábrica**, fora do repositório e nunca versionada (`$CS_FABRICA_DIR` absoluto ou `~/.codebase-specialists`, +
`/<nome-do-alvo>-<sha256(realpath)[:12]>`). Fora da `.swarm/`, só os artefatos emitidos (`.claude/`, `.cursor/`,
`.github/`, `.codex/`, `AGENTS.md`, `CLAUDE.md`), o `.git/hooks/pre-commit` e — só com `--makefile` — a linha `include
.swarm/motor/atalhos.mk` no `Makefile` da raiz — sempre listados antes (`--dry-run`) e escritos só com `--include-emitted`. Alvo
instalado antes da 0.19.0: `cs.py upgrade --apply` move tudo para as zonas (veja `docs/09-upgrade.md`).

## Repo com outro harness (harness único: `--replace-harness`)

Dois harnesses no mesmo repo brigam pelos mesmos hooks e pelo mesmo estado, então a skill nunca instala ao lado
de outro. Cada sinal sozinho basta para recusar: `.swarm/instance.json` (fábrica v8), `scripts/harness/`,
`.claude/kernel/` ou hook de terceiro no `.claude/settings.json` (um `settings.json` só com `permissions`/`env`
não conta). O `init` e o `harness install` saem com **exit 3 sem escrever nada** e imprimem o plano de
substituição. Para trocar, com o seu OK:

```
python3 ~/.claude/skills/codebase-specialists/scripts/cs.py init --platforms claude-code --replace-harness --include-emitted
```

1. **Backup fiel** (sha256 conferido antes de apagar) de todo arquivo do harness anterior em
   `fabrica:copias/harness-anterior/<caminho original>`, com manifesto.
2. Remove o harness anterior (`scripts/harness/`, `.claude/kernel/`, os hooks dele e o bloco dele no
   `lefthook.yml` e no `Makefile`), preservando o resto do repo byte a byte.
3. **Importa os fatos**: as invariantes de domínio (`DOMAIN_INVARIANTS.yaml`, BIZ-n) viram fatos citáveis em
   `.swarm/projeto/fatos/`, com evidência apontando para a cópia no backup.
4. Segue o `init` normal. Rodar de novo depois é idempotente e não toca o backup.

`cs.py harness selftest` traz a sonda **harness único**: `FALHA` (exit 1) se sobrar resíduo de outro harness,
`OK` com a instalação limpa.

## Migração do legado (pasta `.specialists/` → `.swarm/`)

Repos gerados antes da versão `0.6.0` (arquivo `VERSION` da skill) têm a pasta antiga `.specialists/`. É o
**mesmo** harness, então não é caso de `--replace-harness`: o `init` recusa (exit 3) e aponta o `upgrade`.

```
python3 ~/.claude/skills/codebase-specialists/scripts/cs.py upgrade
python3 ~/.claude/skills/codebase-specialists/scripts/cs.py upgrade --apply --include-emitted
```

O primeiro só mostra o plano (cita a ação `rename-dir` e o destino `.swarm/`; não escreve). O segundo move
`.specialists/` para `.swarm/`, reescreve os caminhos do mecanismo (hooks, settings, `Makefile`, emitidos,
`.swarm/motor/comandos`, `.swarm/motor/harness`) e preserva entrevista, roster, cartões, board, eventos, memória e ledgers (só
acrescentam). Grava `skill_version` = VERSION (`0.7.0`) em `.swarm/projeto/execucao.json5`; um segundo `upgrade` diz `nada a fazer`. Se
já existir um `.swarm/` de OUTRO harness junto do legado, o `upgrade --apply` recusa (exit 3) sem escrever.

## Retomar (sessão caiu, limite de uso, outra janela)

O estado vive em disco (`.swarm/projeto/execucao.json5`). Numa sessão nova, no mesmo repo:

```
python3 ~/.claude/skills/codebase-specialists/scripts/cs.py stage status
python3 ~/.claude/skills/codebase-specialists/scripts/cs.py stage load <etapa-atual>
```

Ou só peça "continua o codebase-specialists" — a skill faz isso. Nada é refeito.

> zsh: não guarde o comando numa variável (não divide palavras). Use uma função:
> `cs() { python3 ~/.claude/skills/codebase-specialists/scripts/cs.py "$@"; }`

## O estado é uma árvore de pastas (0.7.0)

O trabalho do time mora em `.swarm/` como **árvore de arquivos** — épico → sprint → feature → task —, em três
zonas: `backlog/` (ainda não começou), `state/` (em execução) e `archive/` (fechado, mesma árvore) — em disco,
`.swarm/trabalho/backlog/`, `.swarm/trabalho/estado/` e `.swarm/trabalho/arquivo/`; os ids de zona gravados nos itens (`backlog`,
`state`, `archive`) não mudaram. A cadeia `.swarm/trabalho/eventos.jsonl` fica em `trabalho/`; `.swarm/trabalho/INDICE.md` é gerado. **Só o `cs-estado` escreve nas três zonas**: o
guard bloqueia o modelo (Write, Edit ou Bash `mv`/`cp`/`rm`) e `cs-estado validar` reprova edição à mão, arquivo
órfão e item fechado em `state/`. Os ids são `EPC-nnn`, `SPR-nnn`, `FEA-nnn` e, nas stories, `US|BUG|FIX-nnn`;
task é `<id do pai>/<nn>` (o `nn` nunca é reaproveitado).

- **Stories simples e compostas.** Um agente só: a story vira **uma task tipada** em `tasks/`. Dois ou mais
  agentes: **story composta** (pasta com `story.json5` e uma task por agente, cada uma no território do agente).
  `cs-estado promover <task>` converte uma simples em composta; `cs-estado fechar <story>` só passa com todas as
  tasks fechadas e, senão, lista as pendentes sem mover nada.
- **Tipos de task e o DoR de cada um** (decidido por `cs-estado conferir <id>`, só leitura; `start` usa a mesma regra):

| Tipo | Pronto para começar quando |
|---|---|
| `US` | tem `--como --quero --para` e ao menos um `--criterio` |
| `BUG` | tem `--reproducao` (teste que **falha hoje**; se já passa, o `conferir` reprova) |
| `FIX` | tem `--corrige` (id do BUG) e `--teste`; só fecha com o teste do BUG verde |
| `CHORE` | manutenção sem valor de usuário: tem `--motivo` e `--verificacao`; o `fechar` roda o verify de novo |

  A feature só nasce com `--aceite` (teste de aceite que ainda não passa); épico pede `--objetivo`, sprint `--meta`.
- **Uma feature ativa por vez.** `cs-estado iniciar` da segunda é recusado até `pausar` (volta ao `backlog/` com motivo)
  ou `fechar`. `cs-estado feature descartar` descarta a feature e recusa se houver task ou story em andamento.
- **Tasks paralelas sem colisão.** No `start` o motor calcula a `wave`: tasks que dividem arquivo ou formam par
  `do_not_parallelize` ficam em ondas diferentes, e o despacho da segunda com a primeira em voo é recusado.

### `cs-estado` — os subcomandos da árvore

Todos recusam com exit 1 e mensagem acionável (nada é escrito); os que mudam estado aceitam `--dry-run`, que
imprime JSON `{ids, criar, mover, eventos}` e **não escreve nada** (uma operação recusada também recusa no dry-run).

| Comando | O que faz |
|---|---|
| `cs-estado criar epico --titulo T --objetivo O --dry-run` | cria épico (também `criar sprint --meta M`, `criar feature --titulo T --sprint SPR-001 --aceite "<cmd>"`, `criar tarefa --tipo US ...`, `criar historia --tipo US --feature FEA-001 --agents a,b ...`); saída `criado <ID> em <caminho>` |
| `cs-estado iniciar <id>` | `backlog/` → `state/` (move a subárvore) ou início de task, conferindo o DoR |
| `cs-estado planejar <task> --sprint SPR-001` | task do backlog entra numa sprint |
| `cs-estado mover <id> --to <pai>` · `mover <id> --avulsa` | troca o pai; sprint→feature e épico→sprint são recusados; o id antigo continua resolvendo em `buscar` |
| `cs-estado pausar FEA-001 --motivo R` | feature ativa volta ao `backlog/` com motivo |
| `cs-estado promover <task>` | story simples → composta |
| `cs-estado fechar <id> --resumo S` | confere o DoD, arquiva; `--devolver --motivo R` devolve em vez de aceitar. Não há atalho: sem `aceitar` o `fechar` é recusado |
| `cs-estado reabrir <id> --motivo R` | `archive/` → `state/`, mesmo caminho |
| `cs-estado feature descartar --id FEA-001 --motivo R` | descarta a feature (recusa com trabalho em andamento) |
| `cs-estado buscar <texto>` | acha um item pelo id (inclusive o antigo) ou texto |
| `cs-estado arvore --json` · `cs-estado quadro --json` | leitura compacta; JSON puro, todo item tem `id` (e `path` no `tree`) |
| `cs-estado validar` · `cs-estado conferir <id>` | integridade da árvore · DoR do item |
| `cs-estado migrar state-tree` | converte o board plano legado em árvore (idempotente, com backup) |

Escrever produto sem task em andamento é bloqueado e a mensagem do guard já traz o comando
(`cs-estado criar tarefa --tipo FIX --avulsa ...`).

### Carimbo de sessão de 8 blocos

`cs-sessao salvar` imprime (≤ 2.000 tokens) e grava em `.swarm/trabalho/sessao/` um carimbo com 8 blocos fixos: 1 Fechado
nesta sessão · 2 Frente atual (`SPR-nnn › FEA-nnn`, `fechadas/total`) · 3 Tasks da frente atual · 4 Em andamento ·
5 Próximos passos · 6 Backlog imediato · 7 Decisões e pendências humanas · 8 Integridade (HEAD). Bloco sem conteúdo
diz `nenhum`; todo próximo passo traz um comando `cs-estado`/`cs-sessao` executável. `cs-sessao salvar --check`
reprova (exit 1) passo sem comando ou bloco vazio sem `nenhum`; `cs-sessao carregar` mostra o carimbo e o que mudou
desde o save.

### As 14 skills e quem pode chamar

Em Claude Code o `emit` cria 14 skills finas (≤ 40 linhas; só chamam o `cs-estado`, nunca montam caminho ou id):

| Skills | Invocação |
|---|---|
| `/quadro-de-trabalho`, `/criar-epico`, `/criar-sprint`, `/criar-feature`, `/criar-tarefa`, `/criar-historia` | o **modelo pode chamar sozinho**; as de criação mostram antes com `--dry-run` e checam o DoR com `cs-estado conferir` |
| `/fechar-tarefa`, `/fechar-feature`, `/fechar-sprint`, `/fechar-epico`, `/fechar-historia`, `/reabrir-item`, `/pausar-feature`, `/mover-item-do-quadro` | **só o humano** (`disable-model-invocation: true`): mudam o estado |

As 14 skills de estado e as 9 do mandato também saem para Cursor (`.cursor/skills/`), Copilot (`.github/skills/`) e Codex (`.agents/skills/`); no Codex a skill humana diz "Só o humano executa".

### Todas as skills geradas

Tabela gerada do código (`scripts/emit/platforms.py`): `cs.py skills-guide --write` regenera e `cs.py skills-guide --check` reprova divergência. As de sessão, `/registrar-licao`, `/planejar-sprint` e `/iniciar-feature-autonoma` saem só no Claude Code; as de estado e do mandato saem nas 4 plataformas.

<!-- skills:begin -->
<!-- gerado por `cs.py skills-guide --write` a partir de scripts/emit/platforms.py; não edite à mão (`cs.py skills-guide --check` reprova divergência) -->
| Skill | Para que serve | Quem roda | Argumento |
|---|---|---|---|
| `/salvar-sessao` | Salva a sessão via `.swarm/motor/comandos/cs-sessao salvar` (feito/próximo/bloqueio em 1 linha cada). | só o humano | `[--commit]` |
| `/carregar-sessao` | Retoma a sessão: injeta o briefing de `.swarm/motor/comandos/cs-sessao carregar` sem ler arquivos de estado. | só o humano | — |
| `/registrar-licao` | Registra a correção do usuário como lição de quem errou (agente ou brief), com prévia e confirmação (`.swarm/motor/comandos/cs-memoria registrar-licao`). | só o humano | `<agente> <o que estava errado> -> <o certo>, porque <porquê>` |
| `/planejar-sprint` | Planeja a próxima sprint com stories que passam no DoR, via `.swarm/motor/comandos/cs-estado criar sprint` e `cs-estado planejar <id> --sprint`. | só o humano | `[--dry-run]` |
| `/iniciar-feature-autonoma` | Inicia o modo autônomo de uma feature: aprovação única de spec, testes de aceite, classe e orçamento; depois `.swarm/motor/comandos/cs-estado proximo` até o relatório. | só o humano | `<feature-id> <arquivo-spec>` |
| `/quadro-de-trabalho` | Mostra o quadro de trabalho (épicos, sprints, features, stories, tasks) via `cs-estado quadro`/`arvore --json`. | o modelo pode chamar sozinho | `[--json]` |
| `/criar-epico` | Cria um épico via `cs-estado criar epico` (mostra antes com --dry-run). Use quando o usuário pedir um épico novo. | o modelo pode chamar sozinho | `<título> -- <objetivo> [-- <métrica>]` |
| `/criar-sprint` | Cria uma sprint via `cs-estado criar sprint` (mostra antes com --dry-run). Use quando o usuário pedir uma sprint nova. | o modelo pode chamar sozinho | `<meta> [<EPC>]` |
| `/criar-feature` | Cria uma feature via `cs-estado criar feature` com teste de aceite (mostra antes com --dry-run; DoR por `cs-estado conferir`). | o modelo pode chamar sozinho | `<título> <SPR\|--backlog> <comando de aceite>` |
| `/criar-tarefa` | Cria uma task US/BUG/FIX/CHORE via `cs-estado criar tarefa` (mostra antes com --dry-run; DoR por `cs-estado conferir`). Use antes de qualquer alteração de produto sem task em andamento. | o modelo pode chamar sozinho | `<US\|BUG\|FIX\|CHORE> <pai> <título>` |
| `/criar-historia` | Cria uma story (1 agente: task tipada; 2+: story composta) via `cs-estado criar historia` (dry-run antes; DoR por `cs-estado conferir`). | o modelo pode chamar sozinho | `<US\|BUG\|FIX> <FEA> <agentes> <título>` |
| `/fechar-tarefa` | Fecha uma task via `cs-estado fechar` (o motor confere o DoD e arquiva). | só o humano | `<id da task> <resumo>` |
| `/fechar-feature` | Fecha uma feature via `cs-estado fechar` (o motor confere o DoD e arquiva). | só o humano | `<FEA> <resumo>` |
| `/fechar-sprint` | Fecha uma sprint via `cs-estado fechar` (o motor confere o DoD e arquiva). | só o humano | `<SPR> <resumo>` |
| `/fechar-epico` | Fecha um épico via `cs-estado fechar` (o motor confere o DoD e arquiva). | só o humano | `<EPC> <resumo>` |
| `/fechar-historia` | Fecha uma story composta via `cs-estado fechar` (só com todas as tasks fechadas). | só o humano | `<US\|BUG\|FIX id> <resumo>` |
| `/reabrir-item` | Reabre um item fechado via `cs-estado reabrir` (volta ao mesmo caminho, com motivo). | só o humano | `<id> <motivo>` |
| `/pausar-feature` | Estaciona uma feature ativa via `cs-estado pausar` (sai de execução com motivo). | só o humano | `<FEA> <motivo>` |
| `/mover-item-do-quadro` | Troca o pai de um item via `cs-estado mover` (o id antigo continua resolvendo em `buscar`). | só o humano | `<id> <novo pai\|--avulsa>` |
| `/status-feature-autonoma` | Mostra o estado do mandato autônomo via `cs-autonomo status` (objetivo, estado, orçamento, aceite e próximo comando). | o modelo pode chamar sozinho | `[--brief]` |
| `/planejar-feature-autonoma` | Monta e submete o plano do mandato via `cs-autonomo planejar` (o motor valida; recusa traz a guarda e o que falta). | o modelo pode chamar sozinho | `<adicionar-no\|editar-no\|reiniciar\|submeter> ...` |
| `/avancar-feature-autonoma` | Pede ao motor a próxima ação do mandato via `cs-autonomo avancar` e executa só ela (o motor decide, integra e para). | o modelo pode chamar sozinho | `[--json]` |
| `/relatorio-feature-autonoma` | Mostra o relatório do mandato via `cs-autonomo relatorio` (critérios verdes, verificações com hash, devolvidos). | o modelo pode chamar sozinho | `[--json]` |
<!-- skills:end -->

## Migrar para 0.7.0 (estado em árvore) e correções do upgrade

O `cs.py upgrade --apply` de um alvo anterior à 0.7.0 aplica a migração `state-tree` depois de instalar o harness
novo e antes do `emit`: o board plano vira árvore, a cadeia `.swarm/trabalho/eventos.jsonl` é preservada (só acrescenta), o
`board.json5` antigo fica em backup e cada item migrado guarda o `legacy_id`. Rodar de novo não muda nada. Duas
correções do mesmo upgrade: **alvo pausado** no meio do init (ex.: antes da instalação do pre-commit em `validate.5`)
é atualizado sem restaurar o backup e **retoma do ponto onde parou** (`cs.py stage status`); e o **backup** deixa de
copiar `.git` aninhado e `fabrica:temporario/` (listados em `excluded` no `manifest.json5`; o hook `pre-commit` é guardado sob
outro nome).

## Modo autônomo (0.8.0)

O **mandato** é um contrato que você assina: um objetivo, critérios de aceite executáveis (hoje vermelhos), os
nós do plano e um orçamento. Depois de aprovado, o modelo só executa tasks; **quem decide o próximo passo, verifica,
aceita, integra e encerra é o script** (`cs-autonomo`).

1. `cs-autonomo propor --feature FEA-nnn --spec <arquivo> --objetivo "…" --nos N --criterio 'AC-1|texto|<teste>'`
   (ou `--sprint SPR-nnn`). Recusa se algum critério já está verde, se a classe é trivial ou se já há mandato aberto.
2. **Você** lê a proposta (`cs-autonomo status`) e aprova com `cs-autonomo aprovar`: no **seu terminal** (fora do chat),
   `cs-autonomo senha definir` só na 1ª vez e depois `cs-autonomo aprovar --por <você>`, que pede a senha com o eco desligado
   (nunca por argumento, variável ou pipe). A aprovação grava um selo HMAC; o piloto não avança sem selo válido
   para o plano atual, e `cs-autonomo conferir` (seu, com a senha) recalcula as HMACs — o `tick` não pode verificá-las
   sem a senha. O orçamento (despachos, tentativas, replanos, minutos) é calculado pelo motor a partir do tamanho
   do plano; só você o muda, na aprovação ou numa emenda.
3. O modelo monta o plano com `cs-autonomo planejar adicionar-no … ` e `cs-autonomo planejar submeter` (o motor valida DAG, território e
   cobertura dos critérios), e então roda `cs-autonomo avancar` em laço (`/avancar-feature-autonoma`): cada chamada devolve **uma** ação
   (despachar uma task, integrar uma onda, replanejar…); o modelo executa só ela e chama `tick` de novo.
4. Ao fim, `/relatorio-feature-autonoma` (`cs-autonomo relatorio`): critérios verdes, verificações com hash e o que foi devolvido.

**Só do humano** (exigem `--por <humano>`; o guard bloqueia o modelo): `aprovar` (com a senha), `emendar`, `resolver`,
`parar`, `abortar` (`cs-autonomo aprovar`, `cs-autonomo emendar`, `cs-autonomo resolver`, `cs-autonomo parar`, `cs-autonomo abortar`), além de
`senha definir` e `conferir`. Detalhes e limites: `docs/11-modo-autonomo.md`.

**Regras que você vai ver:**
- **Corte aos 80% do orçamento**: com 5 despachos, o 4º ainda termina; o 5º nunca sai. Você recebe entrega parcial,
  com o que sobrou devolvido ao backlog.
- **Ramo travado não para o resto**: uma task que precisa mexer em área congelada espera você junto das que dependem
  dela; o resto segue. O mandato só chama você (`AWAITING_HUMAN`) quando nada mais pode rodar. Você responde com
  `cs-autonomo resolver` (`retomar`, `trocar-agente`, `emendar`, `descartar-ramo`, `encerrar` ou `abortar`).
- **Sem progresso**: se as rodadas não avançam o aceite, o mandato replaneja **uma vez**; parado de novo, encerra com
  entrega parcial. Não fica pedindo ajuda por contagem de tentativas.
- **Pausa e retomada**: `cs-autonomo pausar` / `cs-autonomo retomar` voltam exatamente ao estado anterior; o hook PreCompact
  pausa o mandato sozinho antes de compactar. O tempo pausado não gasta o orçamento de minutos.
- O modelo nunca roda verificar/aceitar/fechar task nem escreve o brief à mão; subagente que morre no meio é
  tratado pelo script olhando o disco (`cs-autonomo orfao`).

Detalhe e a máquina de 12 estados: [docs/11-modo-autonomo.md](docs/11-modo-autonomo.md).

## Depois do GO — o dia a dia

A classe da triagem (`cs-estado sessao triar --classe …`) escolhe a **faixa**; `cs-estado proximo` diz qual é.

| Para | Use |
|---|---|
| Ver o próximo passo permitido (e a faixa) | `.swarm/motor/comandos/cs-estado proximo` |
| **Perguntar** algo a um especialista (classe `pergunta`) | `.swarm/motor/comandos/cs-estado perguntar <agente> "<pergunta>" [--caminhos "<glob>"]` → despache o Agent com a linha impressa (id `ASK-n`). Só leitura, sem task/story; fecha sozinha |
| **Mudança pequena** (classe `trivial` ou `pequena`) | `.swarm/motor/comandos/cs-estado adicionar tarefa --rapida --agent <a> --titulo "…" --caminho-permitido <arq> --verificacao "<cmd>"` → `cs-estado sessao executar` → Agent. Sem épico/feature/story (story implícita `STORY-AVULSA-<sessão>`); `--meta`/`--ref`/`--fora` opcionais; `pequena` exige 1 revisão de gate. Tocou 2 territórios, invariante ou área congelada → recusa "suba a classe" |
| Criar épico/feature/story/bug e tasks (classe `feature`/`risco`) | `.swarm/motor/comandos/cs-estado adicionar ...` (ou `/planejar-sprint`) |
| Buscar conhecimento do time | `.swarm/motor/comandos/cs-memoria buscar "<termo>"` |
| Corrigir um agente (vira lição dele) | `/registrar-licao` |
| Salvar / retomar a sessão de trabalho | `/salvar-sessao` · `/carregar-sessao` |
| Entregar uma feature inteira | `/iniciar-feature-autonoma <id> <spec>` |
| Delegação parada (ESCALATED/ABSTAINED: `cs-estado proximo` mostra as saídas com comando pronto) | retomar `.swarm/motor/comandos/cs-estado repetir --tarefa <id> --decisao "…"` · trocar de agente `cs-estado redirecionar --tarefa <id> --agent <a> --decisao "…"` · descartar `cs-estado descartar --tarefa <id> --motivo "…"` |
| Verify falhou por **ambiente** (ferramenta/módulo ausente, exit 127) | `cs-estado reverificar --tarefa <id>` depois de instalar; ou `cs-estado dispensar-verificacao --tarefa <id> --por <você> --motivo "…" --evidencia "…"` — **só humano** (o guard bloqueia agentes), review de gate obrigatória depois; nunca para teste vermelho |
| Skill atualizada | `/codebase-specialists upgrade` (plano) → `cs.py upgrade --apply` |
| Código mudou muito | `cs.py harness selftest --drift` e re-rodar as etapas dos territórios afetados |

## O que é garantido (e o que não é)

| Plataforma | Território e despacho |
|---|---|
| Claude Code | **bloqueado** por hook antes da escrita |
| Cursor, Copilot, Codex | **instrução** — o modelo pode ignorar; `cs-estado verificar` e o pre-commit pegam depois |

- O cartão é **mapa, não memória**: o agente acerta porque sabe onde olhar no código, não porque decorou.
- Aprovação simulada aparece como `GO (simulado)` — não é aprovação humana.

## Quando algo der errado

Anote o comando exato e o erro literal (e qualquer contorno que você precisou fazer). Isso alimenta a
`auto-correcao` para a próxima rodada de melhoria da skill.
