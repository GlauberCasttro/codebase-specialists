# iter31 — Harness em português e organizado no alvo, com os bugs achados no caminho

FEATURE-ID: iter31
Nome: Harness em português e organizado no alvo, com os bugs achados no caminho (B-100 + B-99 + B-98 + B-97 + B-101 + B-103)

## História
Como founder que usa o harness gerado num projeto, quero que tudo o que eu digito e leio tenha nome em português que
diga o que faz, que o harness fique numa pasta própria organizada (só AGENTS.md e CLAUDE.md fora dela) e que os bugs
achados no caminho sejam corrigidos junto, para eu reconhecer e achar qualquer coisa do harness sem confundi-la com o
meu produto e sem perder comando, hook ou proteção.

## Problema / Contexto
Medido na E2 (inventário de 6 exploradores, `.claude/state/frentes/frente-portugues/`, 60/61 âncoras conferidas):
454 arquivos citam nome ou caminho que muda. O harness espalha arquivos pela raiz do alvo e dentro do produto e repete
o mesmo conteúdo em até 5 pastas de plataforma (129 arquivos com as 4 plataformas); 29 skills e 6 comandos têm nome em
inglês, vários sem objeto; `.swarm/bin/` some em projetos com `[Bb]in/` no `.gitignore` (provado por `git check-ignore`).
Bugs no caminho: 5 skills humanas do modo autônomo nunca completam (`scripts/emit/platforms.py:180-189`, guard recusa
com exit 2); chaves de config do git que executam comando passam para qualquer ator (`scripts/harness/engine/bashscan.py:367-369`);
o README da raiz ensina comandos que não existem (`README.md:32-37`); links de skill não adaptados a Cursor/Copilot/Codex;
plataforma removida não é podada (`scripts/emit/apply.py:92`); `brief-schema.json5` citado mas ausente no alvo.
Riscos que a troca cria e a feature tem de travar: o guard reconhece comandos por nome em 5 pontes
(`auto.py:3055`, `bashscan.py:317`, `guard.py:63-73,280-380`, `session.py:293`); o `config.json5` do alvo sobrescreve
os protegidos (`hcore.py:944-973`); o hook do git fica pendurado (`install.py:384`); hooks duplicados
(`install.py:241`); a raiz dos binários (`templates/bin/cs-state:5`); detecção do modo árvore pelo caminho
(`hcore.py:140-142`). Decisões travadas: D-65, D-66, D-67, D-68.

## Arquitetura alvo (árvore do projeto depois da iter31)
Referência dos CA-09..CA-16. Árvore aprovada pelo founder (D-66), com os ajustes da D-67; documento com as regras e o
antes × depois: `.claude/state/frentes/frente-portugues/00-ARVORE-DO-ALVO.md`.

```
meu-projeto/
├── AGENTS.md  CLAUDE.md            ← únicos da raiz (Makefile só com --makefile: include .swarm/motor/atalhos.mk)
├── src/ tests/ …                   ← produto limpo: nada do harness aqui dentro
├── .swarm/
│   ├── LEIA-ME.md   .gitignore (interno)   .engine/ (runtime)
│   ├── motor/                      ← o que roda (protegido)
│   │   ├── harness/                  módulos .py, machines/routing/config/MANIFEST, nomes.json5 · adaptadores/
│   │   ├── comandos/                 cs-estado cs-memoria cs-sessao cs-rota cs-autonomo cs-pre-commit
│   │   └── atalhos.mk
│   ├── projeto/                    ← o que o scan sabe
│   │   ├── fatos/  conhecimento/  contexto/ (territorios/)  aprovacoes/ (registros humanos)
│   │   └── time.json5  execucao.json5
│   ├── trabalho/                   ← o dia a dia (só pelos comandos)
│   │   ├── estado/  backlog/  arquivo/  memoria/  sessao/  temporario/  copias/
│   │   └── INDICE.md  eventos.jsonl
│   ├── regeneracao/                ← só a skill relê: manifesto-emit.json5, inventario/grafo, roteiros/, sondas/…
│   ├── docs/                       ← brief-schema.json5
│   └── fonte/                      ← agentes/ skills/ regras/ (escritos uma vez)
└── .claude/                        ← só as plataformas em uso
    ├── settings.json  hooks/cs-guarda.sh  orquestrador.md
    ├── agents/ (dev-<área>, qa, revisor)  rules/
    └── skills/ (sem subpasta): salvar-sessao carregar-sessao registrar-licao quadro-de-trabalho
        criar-{epico,feature,sprint,historia,tarefa} fechar-{epico,feature,sprint,historia,tarefa}
        planejar-sprint mover-item-do-quadro reabrir-item pausar-feature iniciar-feature-autonoma
        status-feature-autonoma planejar-feature-autonoma avancar-feature-autonoma
        relatorio-feature-autonoma seguir-roteiros-do-<agente>
```

## Valor de negócio
O harness deixa de competir com o produto pela atenção do usuário: ele acha o que é do harness numa pasta só,
reconhece cada comando pelo nome e não perde proteção nem comandos por causa de um `.gitignore` comum. Fecha de uma vez
os bugs que a análise achou, incluindo um furo de segurança (B-97) e um defeito que deixava o modo autônomo sem saída
humana pela skill (B-100).

## Personas / Stakeholders
- founder (usa o harness nos projetos dele; dono das aprovações e da senha)
- time do projeto-alvo (clona e usa os comandos; não tem a skill instalada)
- agente principal e subagentes do alvo (recebem os nomes novos; o guard continua barrando o que barrava)
- projetos .NET e quaisquer outros com `.gitignore` agressivo
- alvos já instalados (migram pelo upgrade, sem perder eventos nem registros humanos)

## Critérios de Aceitação
- **CA-01 — skills com nome em português que diz o que fazem.** DADO um alvo recém-emitido, QUANDO se listam as skills de
  cada plataforma em uso, ENTÃO existem exatamente as 24 do mapa (`01-MAPA-DE-RENOMEACAO.md §1`) mais
  `seguir-roteiros-do-<agente>` por agente, cada `name` igual à pasta, nenhuma pasta de skill com nome antigo, as ações têm
  verbo + objeto e as consultas só o substantivo (`quadro-de-trabalho`, `status-feature-autonoma`, `relatorio-feature-autonoma`), tudo em ASCII (D-69).
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA01`
- **CA-02 — ato humano só pelo terminal (B-100).** DADO um alvo emitido, QUANDO se leem as skills do modo autônomo,
  ENTÃO as 5 skills humanas não existem, nenhuma skill emitida (nem `allowed-tools`) manda ou autoriza o modelo a rodar
  aprovar/emendar/resolver/parar/abortar, e `status-feature-autonoma` e `iniciar-feature-autonoma` mostram o
  comando de terminal exato de cada ato humano.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA02`
- **CA-03 — comandos, subcomandos e flags em português.** DADO um alvo instalado, QUANDO se rodam `cs-estado`,
  `cs-memoria`, `cs-sessao`, `cs-rota`, `cs-autonomo`, `cs-pre-commit` com os subcomandos e flags do mapa, ENTÃO
  funcionam e a ajuda mostra só português; os nomes, subcomandos e flags em inglês continuam aceitos, sem aparecer na
  ajuda.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA03`
- **CA-04 — o guard reconhece os dois nomes.** DADO um alvo instalado, QUANDO principal e subagente rodam, pelo nome
  novo e pelo antigo, um ato humano (`cs-autonomo aprovar` / `cs-auto approve`, `cs-estado dispensar-verificacao` /
  `cs-state waive-verify`, `reconhecer-legado` / `legacy-ack`), um ato de subagente proibido e uma leitura, ENTÃO o
  veredito é o mesmo para os dois nomes nas 5 pontes (binário, caminho, subcomando, ato humano, passos de sessão).
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA04`
- **CA-05 — config do git que executa comando é recusada (B-97).** DADO um alvo instalado, QUANDO qualquer ator passa
  `core.fsmonitor`, `core.pager`, `core.sshCommand`, `core.editor`, `diff.external`, `credential.helper`, `alias.*`,
  `filter.*` ou `*.textconv` por `git -c`, `--config-env`, `GIT_CONFIG_*` ou `git config`, ENTÃO o guard recusa (exit 2)
  citando a chave; leituras git sem essas chaves seguem livres.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA05`
- **CA-06 — textos do motor e emitidos em português.** DADO um alvo emitido e instalado, QUANDO se leem CLAUDE.md,
  AGENTS.md, o kernel do orquestrador, as skills, as mensagens de recusa e as sugestões do `proximo`, ENTÃO citam só os
  nomes novos (comandos, subcomandos, flags, skills), e os links de skill em Cursor/Copilot/Codex apontam a forma de cada
  plataforma.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA06`
- **CA-07 — instalação da fase 1.** DADO um alvo, QUANDO o harness é instalado, ENTÃO o hook é `cs-guarda.sh`, o
  `settings.json` tem um único conjunto de hooks (reinstalar sobre um alvo com `cs-guard.sh` remove o antigo), o kernel é
  `.claude/orquestrador.md`, o agente gate é `revisor` e os atalhos do make têm os nomes do mapa.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA07`
- **CA-08 — documentação coerente (inclui B-101).** DADO o repositório, QUANDO se varrem SKILL.md, MODO-DE-USO.md,
  `docs/`, `references/` e o `README.md` da raiz, ENTÃO todo comando citado existe e parseia na CLI real, a referência da
  CLI é gerada do `--help` (com `cs-autonomo`) e o README da raiz cita só comandos do harness de desenvolvimento que
  existem.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA08`
- **CA-09 — alvo novo organizado.** DADO um alvo recém-instalado e emitido, QUANDO se lista a árvore, ENTÃO fora da
  `.swarm/` só existem os artefatos das plataformas em uso, `AGENTS.md` e `CLAUDE.md` (o `Makefile` só com
  `--makefile`), nada do harness dentro do produto, e a `.swarm/` segue as zonas do mapa (`01-MAPA-DE-RENOMEACAO.md §6`)
  com `LEIA-ME.md`.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA09`
- **CA-10 — só as plataformas em uso, de uma fonte única.** DADO um alvo emitido com 4 plataformas, QUANDO o emit roda
  com uma só, ENTÃO as pastas das outras são podadas (nada órfão) e os artefatos saem de `.swarm/fonte/`.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA10`
- **CA-11 — `.gitignore` não esconde o harness.** DADO um alvo git cujo `.gitignore` casa algo da `.swarm/` (ex.:
  `[Bb]in/`, `.swarm/`, `*.jsonl`), QUANDO se instala ou atualiza, ENTÃO recusa (exit 3) citando a regra e o caminho;
  o `.gitignore` interno da própria `.swarm/` é isento; alvo sem git não é checado.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA11`
- **CA-12 — proteções valem nas zonas novas.** DADO um alvo no layout novo (instalado ou migrado de um com
  `config.json5` antigo), QUANDO o modelo tenta escrever no motor, no estado do trabalho, nos registros humanos ou no
  `eventos.jsonl` sem passar pelo motor, ENTÃO o guard recusa como recusava no layout antigo, e o pre-commit atesta o
  que o install/emit gravaram.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA12`
- **CA-13 — comandos e hooks acham a raiz.** DADO um alvo no layout novo, QUANDO os comandos rodam sem
  `CLAUDE_PROJECT_DIR` (terminal, make, hook do git), ENTÃO leem e gravam o estado do projeto, o hook do git aponta
  `cs-pre-commit` existente e o selftest reprova hook pendurado.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA13`
- **CA-14 — alvos existentes migram.** DADO um alvo na 0.17.0/0.18.0 (com hook do git, Makefile com `include`,
  `config.json5`, memória e skills em inglês), QUANDO roda `cs.py upgrade --apply` (e de novo), ENTÃO tudo vai para as
  zonas, as skills antigas somem, o `include` é reescrito, o `config.json5` é migrado, `eventos.jsonl` e os registros
  humanos ficam byte a byte, a segunda execução não muda nada e o `--dry-run` mostra o plano.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA14`
- **CA-15 — fatos e memória nas zonas.** DADO um alvo no layout novo, QUANDO scan, team, emit e `cs-memoria` rodam,
  ENTÃO leem e gravam fatos (incluindo inventário e grafo em `regeneracao/`), conhecimento e memória nas zonas, e a
  busca da memória acha lições antigas depois da migração.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA15`
- **CA-16 — a versão chega aos alvos.** DADO o catálogo, QUANDO se lê, ENTÃO VERSION é 0.19.0, há uma entrada `to:
  "0.19.0"` com a ação `mover-para-zonas` (validada pelo catálogo), `docs/09-upgrade.md` tem `## Migração 0.19.0` com a
  tabela inglês→português, e `brief-schema.json5` é instalado em `.swarm/docs/`.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA16`
- **CA-17 — hardlink não fura a proteção (B-103).** DADO um alvo instalado com um arquivo em área livre que é
  hardlink (nlink > 1) de um arquivo de produto ou de área protegida, QUANDO qualquer ator escreve nele por Write/Edit
  ou Bash, ENTÃO o guard recusa (exit 2); arquivo comum com nlink 1 na área livre segue gravável.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA17`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3`.
- RNF-02: fail-closed preservado — nenhuma recusa existente vira permissão; os 5 pontos de reconhecimento por nome
  consultam uma tabela única.
- RNF-03: troca mecânica por um mapa único de dados (consumido pelo código, pelo upgrade e pelas mudanças oficiais);
  `grep` dos nomes/caminhos antigos no que é emitido ao alvo = 0, exceto a compatibilidade listada.
- RNF-04: upgrade idempotente; `eventos.jsonl` e registros humanos byte a byte.
- RNF-05: o custo do guard por chamada não cresce de ordem.

## Edge cases
- alvo com as duas convenções ao mesmo tempo (upgrade interrompido): o upgrade conclui sem duplicar.
- usuário já tinha `Makefile` próprio com o bloco gerenciado: o bloco é reescrito, o resto fica.
- `.git/hooks/pre-commit` próprio do usuário (não symlink do harness): não é sobrescrito.
- alvo com `.swarm/instance.json` (outro harness) e layout novo: não é apagado como "só do outro harness".
- `.gitignore` que ignora só um arquivo da `.swarm/` (ex.: `*.jsonl`): recusa também.
- nome antigo de skill citado num texto do usuário fora do bloco gerado: não é reescrito.

## Dependências
- iter30 fechada (escopo em comum: `bashscan.py`, `guard.py`, `hcore.py`, `migrations.json5`, `VERSION`); a iter31
  parte da lista única de chaves que a iter30 entrega.
- mudanças oficiais nos oráculos do portão e em iter10/iter15 (opção A, D-66), aprovadas pelo founder.

## Escopo IN
- Fase 1: B-99 (nomes, subcomandos, flags, atalhos, arquivos emitidos), B-100, B-97, B-101, B-103 (hardlink), textos e mensagens, gerador
  da referência da CLI, bugs do D-67 item 13.
- Fase 2: B-98 (zonas, raiz limpa, contexto fora do produto, fonte única, só plataformas em uso com poda,
  `git check-ignore`, `bin/` → `motor/comandos/`), upgrade `mover-para-zonas`, versão 0.19.0.

## Escopo OUT
- formato dos dados gravados; nome da pasta `.swarm/`; nomes dos módulos `.py`; pastas exigidas pelas ferramentas.
- as portas que desligam hooks (iter30); oráculos fora do portão iter9/11/12/14/17/m5 (B-102).

## Escopo de escrita
- `scripts/harness/**`
- `scripts/emit/**`
- `scripts/upgrade/**`
- `scripts/memory/**`
- `scripts/cslib/**`
- `scripts/stage/**`
- `scripts/team/**`
- `scripts/panel/**`
- `scripts/probes/**`
- `scripts/verify/**`
- `scripts/sanitize/**`
- `scripts/scan/**`
- `scripts/facts/**`
- `scripts/interview/**`
- `scripts/doctests/**`
- `scripts/cs.py`
- `assets/**`
- `docs/**`
- `references/**`
- `evals/harness_scenarios.json`
- `SKILL.md`
- `MODO-DE-USO.md`
- `README.md`
- `VERSION`

## Critério de parada
Por fase: oráculo iter31 da fase 100% verde em python3 e /usr/bin/python3; oráculos do portão (iter13, 16, 18–30)
verdes depois das mudanças oficiais; iter10/iter15 sem regressão (D-35) depois das mudanças oficiais; suítes do produto
e harness-dev verdes; 0 `def` removido; 0 nome/caminho antigo no que é emitido ao alvo (fora a compatibilidade listada).
Final: CA-01..CA-17 verdes, VERSION 0.19.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.

## Métrica de sucesso
- Skills: 29 com nome em inglês (5 quebradas) → 24 + 1 por agente, 100% em português verbo + objeto.
- Arquivos do harness fora da `.swarm/` num alvo só com Claude Code: 4 na raiz + 3 no produto + 5 pastas de plataforma
  → `AGENTS.md`, `CLAUDE.md` e `.claude/`.
- Furos de segurança achados: B-97 (0/0 hoje) → recusado por todas as portas; 0 das 5 pontes do guard com nome único.
- Alvo .NET com `[Bb]in/`: comandos escondidos hoje → instalação recusada com a regra citada.

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
