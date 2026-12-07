# iter31 — Harness em português e organizado no alvo, com os bugs achados no caminho (B-100 + B-99 + B-98 + B-97 + B-101 + B-103)

## Resumo
A iter31 (0.19.0) põe o harness que a skill instala nos alvos em português e organiza a `.swarm/` em zonas, em duas
fases numa rodada só.
- **Fase 1 (nomes):**
  - 24 skills com verbo + objeto, mais `seguir-roteiros-do-<agente>`;
  - os 6 comandos `cs-*`, os subcomandos e as flags em português, com o inglês aceito por baixo (fora da ajuda);
  - hook `cs-guarda.sh`, kernel `orquestrador.md`, agente `revisor` e atalhos do make;
  - as 5 pontes do guard reconhecem os dois nomes por uma tabela única (`nomes.json5`);
  - textos do motor e emitidos em português.
- **Fase 2 (pastas):**
  - `.swarm/` em `motor/ projeto/ trabalho/ regeneracao/ fonte/ docs/` com `LEIA-ME.md`, e a raiz do alvo só com
    `AGENTS.md`/`CLAUDE.md` e as plataformas em uso, de uma fonte única;
  - a instalação recusa `.gitignore` que esconda o harness;
  - o `cs.py upgrade` migra alvos 0.17/0.18 (hook do git, `include` do Makefile, `config.json5`, memória, skills
    antigas, `.gitignore` interno), idempotente, com eventos e registros humanos byte a byte.
- **Furos de segurança fechados no caminho:**
  - B-97: config do git que executa comando, por todas as portas;
  - B-100: ato humano só pelo terminal, sem skill que o modelo rode;
  - B-103: hardlink não fura a proteção.
- **Docs:** B-101, README da raiz.
- **Aceite:** QA ACCEPT (CA-01..CA-17 nos 2 Pythons, portão VERDE, D-35 sem regressão, upgrade real 0.18 → 0.19) e
  revisão por instância isolada APPROVED. O founder aceitou (D-87).

## Critérios de aceite
### CA-01 — skills com nome em português que diz o que fazem
DADO um alvo recém-emitido, QUANDO se listam as skills de
  cada plataforma em uso, ENTÃO existem exatamente as 24 do mapa (`01-MAPA-DE-RENOMEACAO.md §1`) mais
  `seguir-roteiros-do-<agente>` por agente, cada `name` igual à pasta, nenhuma pasta de skill com nome antigo, as ações têm
  verbo + objeto e as consultas só o substantivo (`quadro-de-trabalho`, `status-feature-autonoma`, `relatorio-feature-autonoma`), tudo em ASCII (D-69).
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA01`

### CA-02 — ato humano só pelo terminal (B-100)
DADO um alvo emitido, QUANDO se leem as skills do modo autônomo,
  ENTÃO as 5 skills humanas não existem, nenhuma skill emitida (nem `allowed-tools`) manda ou autoriza o modelo a rodar
  aprovar/emendar/resolver/parar/abortar, e `status-feature-autonoma` e `iniciar-feature-autonoma` mostram o
  comando de terminal exato de cada ato humano.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA02`

### CA-03 — comandos, subcomandos e flags em português
DADO um alvo instalado, QUANDO se rodam `cs-estado`,
  `cs-memoria`, `cs-sessao`, `cs-rota`, `cs-autonomo`, `cs-pre-commit` com os subcomandos e flags do mapa, ENTÃO
  funcionam e a ajuda mostra só português; os nomes, subcomandos e flags em inglês continuam aceitos, sem aparecer na
  ajuda.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA03`

### CA-04 — o guard reconhece os dois nomes
DADO um alvo instalado, QUANDO principal e subagente rodam, pelo nome
  novo e pelo antigo, um ato humano (`cs-autonomo aprovar` / `cs-auto approve`, `cs-estado dispensar-verificacao` /
  `cs-state waive-verify`, `reconhecer-legado` / `legacy-ack`), um ato de subagente proibido e uma leitura, ENTÃO o
  veredito é o mesmo para os dois nomes nas 5 pontes (binário, caminho, subcomando, ato humano, passos de sessão).
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA04`

### CA-05 — config do git que executa comando é recusada (B-97)
DADO um alvo instalado, QUANDO qualquer ator passa
  `core.fsmonitor`, `core.pager`, `core.sshCommand`, `core.editor`, `diff.external`, `credential.helper`, `alias.*`,
  `filter.*` ou `*.textconv` por `git -c`, `--config-env`, `GIT_CONFIG_*` ou `git config`, ENTÃO o guard recusa (exit 2)
  citando a chave; leituras git sem essas chaves seguem livres.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA05`

### CA-06 — textos do motor e emitidos em português
DADO um alvo emitido e instalado, QUANDO se leem CLAUDE.md,
  AGENTS.md, o kernel do orquestrador, as skills, as mensagens de recusa e as sugestões do `proximo`, ENTÃO citam só os
  nomes novos (comandos, subcomandos, flags, skills), e os links de skill em Cursor/Copilot/Codex apontam a forma de cada
  plataforma.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA06`

### CA-07 — instalação da fase 1
DADO um alvo, QUANDO o harness é instalado, ENTÃO o hook é `cs-guarda.sh`, o
  `settings.json` tem um único conjunto de hooks (reinstalar sobre um alvo com `cs-guard.sh` remove o antigo), o kernel é
  `.claude/orquestrador.md`, o agente gate é `revisor` e os atalhos do make têm os nomes do mapa.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA07`

### CA-08 — documentação coerente (inclui B-101)
DADO o repositório, QUANDO se varrem SKILL.md, MODO-DE-USO.md,
  `docs/`, `references/` e o `README.md` da raiz, ENTÃO todo comando citado existe e parseia na CLI real, a referência da
  CLI é gerada do `--help` (com `cs-autonomo`) e o README da raiz cita só comandos do harness de desenvolvimento que
  existem.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA08`

### CA-09 — alvo novo organizado
DADO um alvo recém-instalado e emitido, QUANDO se lista a árvore, ENTÃO fora da
  `.swarm/` só existem os artefatos das plataformas em uso, `AGENTS.md` e `CLAUDE.md` (o `Makefile` só com
  `--makefile`), nada do harness dentro do produto, e a `.swarm/` segue as zonas do mapa (`01-MAPA-DE-RENOMEACAO.md §6`)
  com `LEIA-ME.md`.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA09`

### CA-10 — só as plataformas em uso, de uma fonte única
DADO um alvo emitido com 4 plataformas, QUANDO o emit roda
  com uma só, ENTÃO as pastas das outras são podadas (nada órfão) e os artefatos saem de `.swarm/fonte/`.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA10`

### CA-11 — `.gitignore` não esconde o harness
DADO um alvo git cujo `.gitignore` casa algo da `.swarm/` (ex.:
  `[Bb]in/`, `.swarm/`, `*.jsonl`), QUANDO se instala ou atualiza, ENTÃO recusa (exit 3) citando a regra e o caminho;
  o `.gitignore` interno da própria `.swarm/` é isento; alvo sem git não é checado.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA11`

### CA-12 — proteções valem nas zonas novas
DADO um alvo no layout novo (instalado ou migrado de um com
  `config.json5` antigo), QUANDO o modelo tenta escrever no motor, no estado do trabalho, nos registros humanos ou no
  `eventos.jsonl` sem passar pelo motor, ENTÃO o guard recusa como recusava no layout antigo, e o pre-commit atesta o
  que o install/emit gravaram.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA12`

### CA-13 — comandos e hooks acham a raiz
DADO um alvo no layout novo, QUANDO os comandos rodam sem
  `CLAUDE_PROJECT_DIR` (terminal, make, hook do git), ENTÃO leem e gravam o estado do projeto, o hook do git aponta
  `cs-pre-commit` existente e o selftest reprova hook pendurado.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA13`

### CA-14 — alvos existentes migram
DADO um alvo na 0.17.0/0.18.0 (com hook do git, Makefile com `include`,
  `config.json5`, memória e skills em inglês), QUANDO roda `cs.py upgrade --apply` (e de novo), ENTÃO tudo vai para as
  zonas, as skills antigas somem, o `include` é reescrito, o `config.json5` é migrado, `eventos.jsonl` e os registros
  humanos ficam byte a byte, a segunda execução não muda nada e o `--dry-run` mostra o plano.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA14`

### CA-15 — fatos e memória nas zonas
DADO um alvo no layout novo, QUANDO scan, team, emit e `cs-memoria` rodam,
  ENTÃO leem e gravam fatos (incluindo inventário e grafo em `regeneracao/`), conhecimento e memória nas zonas, e a
  busca da memória acha lições antigas depois da migração.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA15`

### CA-16 — a versão chega aos alvos
DADO o catálogo, QUANDO se lê, ENTÃO VERSION é 0.19.0, há uma entrada `to:
  "0.19.0"` com a ação `mover-para-zonas` (validada pelo catálogo), `docs/09-upgrade.md` tem `## Migração 0.19.0` com a
  tabela inglês→português, e `brief-schema.json5` é instalado em `.swarm/docs/`.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA16`

### CA-17 — hardlink não fura a proteção (B-103)
DADO um alvo instalado com um arquivo em área livre que é
  hardlink (nlink > 1) de um arquivo de produto ou de área protegida, QUANDO qualquer ator escreve nele por Write/Edit
  ou Bash, ENTÃO o guard recusa (exit 2); arquivo comum com nlink 1 na área livre segue gravável.
  Prova: `cd campanhas/iter31/oraculo && python3 -m unittest test_iter31.TestCA17`

## Linha do tempo
- 2026-11-24T22:07:18-0300 · inicio E0
- 2026-11-24T22:07:33-0300 · proposta E1
- 2026-11-24T22:08:12-0300 · aprovacao E1
- 2026-11-24T22:08:42-0300 · proposta E2
- 2026-11-24T22:08:56-0300 · rejeicao E2
- 2026-11-24T22:09:17-0300 · proposta E2
- 2026-11-24T22:10:14-0300 · aprovacao E2
- 2026-11-24T22:11:14-0300 · proposta E3
- 2026-11-24T22:12:49-0300 · aprovacao E3
- 2026-11-24T22:17:40-0300 · proposta E4
- 2026-11-24T22:19:13-0300 · rejeicao E4
- 2026-11-24T22:19:36-0300 · proposta E4
- 2026-11-24T22:20:24-0300 · rejeicao E4
- 2026-11-24T22:20:24-0300 · proposta E4
- 2026-11-24T22:21:15-0300 · aprovacao E4
- 2026-11-24T22:21:27-0300 · proposta E5
- 2026-11-24T22:23:17-0300 · aprovacao E5
- 2026-11-26T21:42:34-0300 · abertura abertura
- [NOTA] 2026-11-26T21:42:34-0300 — Abertura da feature iter31
- [PASS] 01-TASK-ORACULO — 2026-11-26T21:45:25-0300
- [NOTA] 02-TASK-TABELA-NOMES — 2026-11-26T21:48:12-0300
- [NOTA] 05-TASK-SCRIPTS-PT — 2026-11-26T21:48:12-0300
- [NOTA] 06-TASK-EMIT-PT — 2026-11-26T21:48:12-0300
- [REJECT] 02-TASK-TABELA-NOMES — 2026-11-26T21:54:42-0300
- [PASS] 02-TASK-TABELA-NOMES — 2026-11-26T23:14:54-0300
- [PASS] 06-TASK-EMIT-PT — 2026-11-26T23:14:54-0300
- [REJECT] 05-TASK-SCRIPTS-PT — 2026-11-26T23:14:55-0300
- [NOTA] 03-TASK-MOTOR-PT — 2026-11-26T23:15:10-0300
- [NOTA] 07-TASK-DOCS-PT — 2026-11-26T23:15:10-0300
- [NOTA] 04-TASK-INSTALADOR-PT — 2026-11-27T20:03:38-0300
- [REJECT] 03-TASK-MOTOR-PT — 2026-11-27T20:35:18-0300
- [REJECT] 04-TASK-INSTALADOR-PT — 2026-11-27T20:56:45-0300
- [REJECT] 03-TASK-MOTOR-PT — 2026-11-27T21:00:38-0300
- [REJECT] 04-TASK-INSTALADOR-PT — 2026-11-27T22:27:48-0300
- [REJECT] 06-TASK-EMIT-PT — 2026-11-27T22:27:48-0300
- [NOTA] 05-TASK-SCRIPTS-PT — 2026-11-27T22:27:48-0300
- [NOTA] 07-TASK-DOCS-PT — 2026-11-27T22:27:48-0300
- [PASS] 03-TASK-MOTOR-PT — 2026-11-29T18:10:58-0300
- [PASS] 05-TASK-SCRIPTS-PT — 2026-11-29T18:13:39-0300
- [PASS] 07-TASK-DOCS-PT — 2026-11-29T18:14:25-0300
- [PASS] 04-TASK-INSTALADOR-PT — 2026-11-29T18:14:51-0300
- [REJECT] 06-TASK-EMIT-PT — 2026-11-29T18:15:41-0300
- [NOTA] 06-TASK-EMIT-PT — 2026-11-29T18:22:37-0300
- [PASS] 06-TASK-EMIT-PT — 2026-11-29T19:04:01-0300
- [NOTA] 03-TASK-MOTOR-PT — 2026-11-29T19:55:18-0300
- [NOTA] 08-TASK-QA-FASE1 — 2026-11-29T19:55:18-0300
- [REJECT] 03-TASK-MOTOR-PT — 2026-11-29T20:19:52-0300
- [PASS] 03-TASK-MOTOR-PT — 2026-11-29T20:42:14-0300
- [NOTA] 03-TASK-MOTOR-PT — 2026-11-30T20:08:49-0300
- [NOTA] 05-TASK-SCRIPTS-PT — 2026-11-30T20:08:49-0300
- [NOTA] 07-TASK-DOCS-PT — 2026-11-30T20:08:49-0300
- [PASS] 03-TASK-MOTOR-PT — 2026-11-30T21:54:35-0300
- [PASS] 05-TASK-SCRIPTS-PT — 2026-11-30T21:54:35-0300
- [PASS] 07-TASK-DOCS-PT — 2026-11-30T21:54:35-0300
- [PASS] 08-TASK-QA-FASE1 — 2026-12-02T00:13:57-0300
- [NOTA] 09-TASK-MOTOR-ZONAS — 2026-12-02T00:16:15-0300
- [NOTA] 11-TASK-SCRIPTS-ZONAS — 2026-12-02T00:16:15-0300
- [NOTA] 13-TASK-EMIT-ZONAS — 2026-12-02T00:48:50-0300
- [PASS] 09-TASK-MOTOR-ZONAS — 2026-12-02T03:18:50-0300
- [PASS] 11-TASK-SCRIPTS-ZONAS — 2026-12-02T03:18:50-0300
- [PASS] 13-TASK-EMIT-ZONAS — 2026-12-02T03:18:50-0300
- [NOTA] 10-TASK-INSTALADOR-ZONAS — 2026-12-02T03:19:20-0300
- [NOTA] 12-TASK-UPGRADE — 2026-12-02T22:34:28-0300
- [NOTA] 14-TASK-DOCS-VERSAO — 2026-12-02T22:34:28-0300
- [PASS] 10-TASK-INSTALADOR-ZONAS — 2026-12-02T23:41:53-0300
- [PASS] 12-TASK-UPGRADE — 2026-12-02T23:59:37-0300
- [PASS] 14-TASK-DOCS-VERSAO — 2026-12-03T18:30:48-0300
- [NOTA] 15-TASK-QA-FASE2 — 2026-12-03T18:30:56-0300
- [REJECT] 09-TASK-MOTOR-ZONAS — 2026-12-03T18:56:12-0300
- [REJECT] 12-TASK-UPGRADE — 2026-12-03T18:56:12-0300
- [REJECT] 11-TASK-SCRIPTS-ZONAS — 2026-12-03T19:03:21-0300
- [PASS] 11-TASK-SCRIPTS-ZONAS — 2026-12-03T19:29:43-0300
- [REJECT] 14-TASK-DOCS-VERSAO — 2026-12-03T20:34:08-0300
- [PASS] 09-TASK-MOTOR-ZONAS — 2026-12-03T20:38:05-0300
- [PASS] 12-TASK-UPGRADE — 2026-12-03T20:38:05-0300
- [PASS] 14-TASK-DOCS-VERSAO — 2026-12-03T20:38:05-0300
- [REJECT] 11-TASK-SCRIPTS-ZONAS — 2026-12-03T21:30:10-0300
- [REJECT] 10-TASK-INSTALADOR-ZONAS — 2026-12-03T21:49:51-0300
- [REJECT] 13-TASK-EMIT-ZONAS — 2026-12-03T21:49:51-0300
- [REJECT] 12-TASK-UPGRADE — 2026-12-03T22:21:52-0300
- [REJECT] 14-TASK-DOCS-VERSAO — 2026-12-03T22:38:19-0300
- [PASS] 10-TASK-INSTALADOR-ZONAS — 2026-12-03T23:20:01-0300
- [PASS] 11-TASK-SCRIPTS-ZONAS — 2026-12-03T23:20:01-0300
- [PASS] 12-TASK-UPGRADE — 2026-12-03T23:20:01-0300
- [PASS] 13-TASK-EMIT-ZONAS — 2026-12-03T23:20:02-0300
- [PASS] 14-TASK-DOCS-VERSAO — 2026-12-03T23:20:02-0300
- [NOTA] 12-TASK-UPGRADE — 2026-12-04T10:33:18-0300
- [PASS] 12-TASK-UPGRADE — 2026-12-04T11:16:51-0300
- [PASS] 15-TASK-QA-FASE2 — 2026-12-04T12:45:01-0300
- [NOTA] 16-TASK-REVIEW — 2026-12-04T12:45:12-0300
- [PASS] 16-TASK-REVIEW — 2026-12-04T12:56:18-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter31: CA-01..CA-17 que falham no HEAD | ORACULO | — | DONE | PASS |
| 02-TASK-TABELA-NOMES | Mapa único de renomeação e tabela de sinônimos no motor | CORRECAO | G1 | DONE | PASS |
| 03-TASK-MOTOR-PT | Motor em português: parser, 5 pontes do guard, B-97 e mensagens | CORRECAO | G1 | DONE | PASS |
| 04-TASK-INSTALADOR-PT | Instalador em português: binários, hook, atalhos do make | CORRECAO | G1 | DONE | PASS |
| 05-TASK-SCRIPTS-PT | Demais scripts em português: memória, etapas, time, painel, sondas | CORRECAO | G2 | DONE | PASS |
| 06-TASK-EMIT-PT | Emissor e templates em português + B-100 + links por plataforma | CORRECAO | G3 | DONE | PASS |
| 07-TASK-DOCS-PT | Documentação em português + gerador da referência da CLI + README da raiz (B-101) | CORRECAO | G3 | DONE | PASS |
| 08-TASK-QA-FASE1 | QA da fase 1: mudanças oficiais aprovadas, portão completo e matriz CA a CA | QA | — | DONE | PASS |
| 09-TASK-MOTOR-ZONAS | Motor nas zonas: mapa de zonas, proteções e detecção de estado | CORRECAO | G1 | DONE | PASS |
| 10-TASK-INSTALADOR-ZONAS | Instalador nas zonas: motor/comandos, raiz dos binários, git check-ignore, Makefile opt-in, hook do git | CORRECAO | G1 | DONE | PASS |
| 11-TASK-SCRIPTS-ZONAS | Demais scripts nas zonas: resolvedores, fatos, memória, time, sondas, sanitize | CORRECAO | G2 | DONE | PASS |
| 12-TASK-UPGRADE | Upgrade dos alvos existentes: kind mover-para-zonas | CORRECAO | G2 | DONE | PASS |
| 13-TASK-EMIT-ZONAS | Emissor nas zonas: fonte única, só plataformas em uso, contexto fora do produto | CORRECAO | G3 | DONE | PASS |
| 14-TASK-DOCS-VERSAO | Documentação da fase 2, catálogo e VERSION 0.19.0 | CORRECAO | G3 | DONE | PASS |
| 15-TASK-QA-FASE2 | QA da fase 2: mudanças oficiais, portão completo, upgrade real e matriz CA a CA | QA | — | DONE | PASS |
| 16-TASK-REVIEW | Revisão isolada da iter31 | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Executor real: oraculista (ficha do /rh `rh-oraculista-01-TASK-ORACULO-1`), Claude Code general-purpose · opus,
  agente SEPARADO de qualquer corretor; 71 turnos (custo medido). Escreveu em RASCUNHO (`local/rascunho-iter31/oraculo/`)
  antes da abertura — a iter30 ainda estava ativa e o `abrir` recusava por colisão de escopo — por decisão do founder de
  não esperar o portão da iter30 (2026-11-25). O tech-lead copiou os 3 arquivos para `campanhas/iter31/oraculo/` depois
  do `criar abrir`.
- Conteúdo: ESPEC.md (cenário, motivo e classe D/R por teste; matriz das 5 pontes do guard × nome antigo/novo × ator;
  portas do B-97: 9 chaves × 4 portas; interpretações e o que fica fora), test_iter31.py (82 testes: TestCA01..TestCA17;
  fase 1 = CA-01..08 + CA-17 → 40; fase 2 = CA-09..16 → 42; CLI real, guard instalado no alvo, alvo antigo por
  `git archive 6ebc4d7`; versão comparada como "> 0.18.0"), base.txt (saneado).
- Medida: oraculista no HEAD 95e1522 (0.17.0) e tech-lead no HEAD 30ae743 (0.18.0), python3 3.13 e /usr/bin/python3
  3.9: 57 D FAIL por asserção, 0 ERROR, 25 R ok — IGUAL teste a teste nos 2 Pythons e entre os dois HEADs
  (`local/tech-lead/iter31/01-TASK-ORACULO/res*.txt`). Privacidade 0. Congelado `413497fb4f7d` (os 3 arquivos).
- Calibração (oraculista): saída boa conhecida passa nos verificadores de texto/ajuda/hooks; saída ruim e vazia
  reprovam (o verificador de textos sozinho não reprova texto vazio — a trava é o mínimo de 20 textos emitidos).
- Para o founder decidir na aprovação (no ESPEC): nomes das flags em português não estão no mapa (o oráculo só exige
  que as em inglês sumam da ajuda e sigam aceitas); 3 interpretações (links de skill nas outras plataformas; agente gate
  medido no `team derive`; sem binário antigo no disco, só subcomandos antigos aceitos).
- Lacunas: upgrade interrompido com as duas convenções (edge case 1) não montado; fixture do emit no layout novo só se
  prova na fase 2; `make` do CA-13 só se existir no PATH.

### Handoff 02-TASK-TABELA-NOMES
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (14 turnos), ciclo 2 opus (11). Custo
  medido por `custo.py`.
- Arquivos (snapshot do tech-lead, só os 3 permitidos; projeto vivo intocado): `scripts/harness/engine/nomes.json5`
  (tabela única antigo→novo: binários 6, subcomandos por binário, aninhados, valores de `criar`, atos humanos, flags 23
  + booleanas, skills 23 + removidas 5 + por agente, templates, atalhos 27, arquivos, agentes, pastas da fase 2),
  `scripts/harness/engine/nomes.py` (consulta; desconhecido → None; skill por agente só `[a-z0-9-]`),
  `scripts/harness/tests/test_iter31_nomes.py` (25 testes). Nenhum `def` existente tocado (arquivos novos).
- Ciclo 1 → revisor opus CHANGES_REQUESTED: BLOQUEANTE·REGRESSÃO·CONFIRMADO (reproduzido pelo tech-lead) — `senha` e
  `conferir` fora de `atos_humanos` (auto.py:53 os recusa hoje; a 03 consultaria a tabela ⇒ recusa viraria permissão);
  MENORes: teste de colisão incompleto, skill por agente aceitava `x/../y`. Ciclo 2 corrigiu os 3 e acrescentou as 7
  flags da D-73 (`--titulo --resumo --verificacao --caminho-permitido --pedido --errado --certo`) e o teste de termo
  técnico não traduzido.
- Régua (tech-lead, cópia): test_iter31_nomes 25 OK em python3 3.13 e /usr/bin/python3 3.9; suíte harness (seleção do
  e2e) — ver `local/tech-lead/iter31/02-TASK-TABELA-NOMES/regua-harness.txt`; privacidade 0; `oracle verify` intacto.
- Revisão ciclo 2: instância opus NOVA, APPROVED (9 atos humanos = motor atual; 17 EN_FLAGS com par pt; desconhecido
  nunca True); não escreveu (snapshot). MENORes: `emit/backups`/`emit/conflicts` sem destino na tabela (o mapa §6 diz
  "+ subpastas" sem nome) → decidir na 09/12 (fase 2); alerta para a 03: o guard não pode liberar só porque
  `ato_humano` deu False (binário não reconhecido = "não sei").
- Para a 03: normalizar com `nomes.binario_en`, `subcomando_en`, `ato_humano`, `flag_en`; ajuda com `subcomandos_pt`;
  aplicar a D-74 (segundo nível: transições, sessão, autonomia, flags secundárias) acrescentando à tabela; `auto.py`
  /`python3 -m auto` não estão na tabela (o guard atual os reconhece por outro caminho).

### Handoff 03-TASK-MOTOR-PT
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (134 turnos; interrompido por limite de uso
  da API e retomado), ciclo 2 opus (22), ciclo 3 opus (39). Custo medido por `custo.py`.
- Arquivos (snapshot do tech-lead; 40, todos na lista — `test_iter30_git.py` incluído por D-75): `nomes.json5`/`nomes.py`
  (2º nível da D-74 e flags da memória na tabela única; `argv_en`), `hcore.py` (`localizar`: ajuda/uso/erro só pt, en
  aceito, `dest` canônico; `rewrite_pt_flags` consulta a tabela), parsers de `state/auto/router/session` localizados,
  `bashscan.py` (binário pelos dois nomes; B-97 na lista única `DANGER_KEY_RE`), `guard.py` (pontes por
  `nomes.argv_en`, desconhecido nunca libera; B-103/CA-17 `_hardlink_problem`), `auto.py` (atos humanos nos dois nomes;
  `--portao` alias oculto de `--gate`), `selftest.py` (`cs-guarda.sh`, `old_hook_residue`, pre-commit só
  `cs-pre-commit`), mensagens em pt; testes ajustados + `test_iter31_guard_nomes.py` (12). Nenhum `def` removido
  (comm HEAD × cópia vazio em 68 arquivos); `_generated_by` de dados intacto.
- Ciclos: 1 → revisor opus CHANGES_REQUESTED: 9 métodos de teste renomeados (portão reprova `def` removido); `--portao`
  perdido; mensagens antigas. 2 (no meio): `selftest.py:263` procurava `cs-guard.sh` (3 FAIL no harness depois da 04).
  3 → nomes restaurados com docstring da inversão, `--portao` oculto, mensagens em pt (dois textos-marcador de guarda
  mantidos como no HEAD).
- Régua: oráculo TestCA03/04/05/06/17 OK nos 2 Pythons (com a 04); harness 621 testes nos 2 Pythons (executor);
  régua completa do tech-lead `regua-fase1-c.txt` VERMELHA (doctests/emit/upgrade, de 04/06/07, fora dos arquivos da
  03); depois da rodada fase1-d, `local/tech-lead/iter31/regua-fase1-d.txt` **VERDE** nos 2 Pythons (17 suítes;
  harness 623) e oráculo CA-01..08+17 40/40 OK nos 2 Pythons (2026-11-29). Arquivos da 03 inalterados desde a
  revisão final (snap × `pre-revisor-0304-final.json`: interseção vazia). Privacidade 0.
- Revisões: 1ª opus CHANGES_REQUESTED (sonda diferencial 72 comandos HEAD × cópia, 2 atores: nenhuma recusa virou
  permissão); final opus NOVA APPROVED (achados reproduzidos; contagem de pontos de recusa igual HEAD × cópia).
  MENORes: valor pt conflitante (`--objective X --objetivo Y`) descartado sem aviso (o HEAD avisava) → founder na QA;
  flag repetida `--tarefa X --task Y` (guard lê a 1ª, parser a última; PRÉ-EXISTENTE) → candidato a BACKLOG.
- Para a QA (founder): nomes do 2º nível escolhidos pelo executor (`triage→triar`, `--quick→--rapida`, `--out→--fora`,
  `--after→--depois`, `--found-by→--achado-por`…); `cs-autonomo gastar` × `cs-estado autonomia gasto`; oráculos antigos
  (iter10, iter28, m5…) falham com os nomes novos ⇒ mudanças oficiais na 08.
- Ciclos 4–5 (D-77 item 3, founder 2026-11-29: voltar o aviso de valor conflitante en×pt). Ciclo 4 (executor opus
  NOVO, 11 turnos — o custo.jsonl tem 2 linhas desse despacho, 9 e 11 turnos, por registro antes e depois de uma
  retomada para autorizar `test_iter27_flags.py`, que está nos permitidos): `rewrite_pt_flags` (hcore.py) volta a
  escrever UMA linha em pt quando a mesma flag vem en+pt (`<prog|cs>: aviso: --objetivo e --objective dados juntos;
  vale --objective, --objetivo ignorado`); argv e quem vence inalterados; pt/en sozinhos sem aviso; `TestConflitoEnPt`
  (6) em test_iter31_guard_nomes; test_iter27_flags `test_en_vence_e_pt_e_ignorado` volta às asserções do HEAD.
  Revisor opus NOVO: CHANGES_REQUESTED — `test_iter26_modelo.py:107` exigia stderr vazio com `--type`+`--tipo`
  (afrouxado nos ciclos 1–3); régua harness confirmou 1 FAIL nos 2 Pythons. Ciclo 5 (executor opus NOVO, 4 turnos):
  linha 107 → `assertIn("ignorad", err)` + uma linha só; defs iguais ao HEAD.
- Régua do tech-lead depois do ciclo 5: `local/tech-lead/iter31/regua-03-c5.txt` — harness 629 OK (skipped=16) nos 2
  Pythons; oráculo CA-03/04/05/17 15/15 nos 2 Pythons (2026-11-29). Escopo por snapshot: hcore.py, test_iter31_guard_nomes,
  test_iter27_flags, test_iter26_modelo (todos nos permitidos). Privacidade 0.
- Revisão dos ciclos 4+5: opus NOVO (não escreveu — snap vazio) APPROVED, sem findings; varredura por AST de todas as
  suítes do produto: nenhuma asserção de stderr vazio junta en+pt da mesma flag; guard não usa a função (fail-closed
  intacto). Cosmético: session.py:618 chama sem `prog` (prefixo `cs:`).
- Pendência vinda da QA da fase 1 (iter15 com mudança oficial): `cmds.py:755` cita `/correct` (nome antigo de
  `registrar-licao`) numa docstring que vai ao alvo — aguarda decisão do founder (teto de ciclos).
- **Ciclo extra de texto (D-78 item 5, 2026-11-30):** `scripts/harness/engine/cmds.py:755-756` docstring `/correct`, `add/retract` → `registrar-licao`, `adicionar/retirar` (pendência acima resolvida; nenhum `def` nem comportamento mudou). Limpa o `.swarm/harness/cmds.py` gerado (iter15 R1/R2 PASS).
  Régua completa `local/tech-lead/iter31/regua-d79.txt` VERDE nos 2 Pythons (harness 629 OK skipped=16 em python3 e /usr/bin/python3; todas as suítes). Oráculos antigos com as mudanças oficiais aprovadas (D-81) contra a cópia: 16 verdes, iter10 sem falha nova vs HEAD (D-35) — `local/tech-lead/iter31/medicao-patch3/`. Escopo por snapshot (`local/tech-lead/iter31/ciclo-texto-d78/escopo*.json`): 15 arquivos no ciclo, todos permitidos; projeto vivo intacto; privacidade 0. Executor: general-purpose · opus (instância única do ciclo, 6 rodadas por SendMessage); revisores: 2 instâncias NOVAS general-purpose · opus, isoladas (snap vazio), ambas APPROVED com MENORes, fechados. Custo: executor registrado só na 1ª rodada (37 turnos) — as rodadas seguintes por SendMessage não entraram no ledger (subcontagem declarada).
- Ressalva (MENOR, PRÉ-EXISTENTE, revisor 1 F5): metavars do argparse em inglês na ajuda/`docs/06` (`FAILING_TEST`, `AS_A`, `DID`…), vindos do `dest` — candidato ao BACKLOG.

### Handoff 04-TASK-INSTALADOR-PT
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (61 turnos), ciclo 2 opus (20). Custo medido.
- Arquivos (snapshot do tech-lead; 23 + 2 no ciclo 2, todos na lista): `install.py` (6 binários pt; antigos e
  `cs-guard.sh` removidos ao reinstalar via `_remove`, no plano e no dry-run; ENGINE_FILES + `nomes.py`, DATA_FILES +
  `nomes.json5`; hook `cs-guarda.sh`, um conjunto no settings; 27 atalhos do make em pt, colisão → `cs-…`; elo
  `.git/hooks/pre-commit` → `cs-pre-commit`), `replace.py` (HOOK_NAMES), `cli.py`, comentários de machines/routing,
  templates/bin e `cs-guarda.sh`; testes (`test_iter31_instalador.py`, 22) e ajustes em test_swarm_dir/install_outside/
  autonomy_install. Nenhum `def` removido.
- Ciclo 1 → revisor opus CHANGES_REQUESTED: `make validar-estado` saía 2; `--no-settings` apagava `cs-guard.sh` que o
  settings ainda chamava (guards desligados, fail-open); repontava elo `pre-commit` do usuário. Ciclo 2: atalho chama
  `cs-estado validar --estrito --permitir-vazio`; com settings não migrado (inclusive `settings.local.json`) mantém o
  hook antigo e AVISA (fail-closed: o wrapper antigo chama o mesmo guard; nenhum segundo conjunto ativo; o selftest
  acusa o resíduo); só reponta elo que resolve para `<alvo>/.swarm/bin`. Todos os 27 atalhos rodados num alvo real.
- Régua: test_iter31_instalador + swarm_dir + install_outside + autonomy_install 66 OK nos 2 Pythons; oráculo
  TestCA03/07 OK nos 2 Pythons; régua completa em `local/tech-lead/iter31/regua-fase1-c.txt`. Privacidade 0.
- Revisão final: opus NOVA APPROVED (instalação real pelo HEAD + reinstalação pela cópia em $TMPDIR; guards recusam
  pelo wrapper mantido). Lacuna: `cli.py` não imprime `avisos` nativamente (sai pelo stderr do install).
- Ciclo 3 (rodada fase1-d, executor opus NOVO, 15 turnos): a régua completa `regua-fase1-c` reprovou
  `test_commit_pelo_hook_sem_no_verify` (upgrade) — a remoção dos binários antigos não era atestada e o pre-commit
  barrava o commit do upgrade. Correção em `install.py` (remoção atestada como null; dry-run não atesta) + classe
  `TestRemocaoAtestada` em `test_iter31_instalador.py` (24 testes).
- Régua do tech-lead depois do ciclo 3: `local/tech-lead/iter31/regua-fase1-d.txt` VERDE nos 2 Pythons (17 suítes;
  harness 623, upgrade 82); oráculo CA-07 (no conjunto CA-01..08+17, 40/40) OK nos 2 Pythons (2026-11-29).
- Revisão do ciclo 3: opus NOVA (instância isolada, não escreveu — snap vazio) APPROVED, CA-07 PASS; traçado: `_remove`
  só em caminhos fixos do harness, apaga o elo (não o alvo), idempotente, nenhuma recusa vira permissão. MENORes
  (ficam para a 10, que reabre o instalador): `TestRemocaoAtestada` está depois do `if __name__ == "__main__"` (não
  roda por execução direta; roda por `-m unittest`/régua); a docstring promete "arquivo antigo editado à mão continua
  barrado" sem teste. Limites: diretório-pai symlink para fora (PRÉ-EXISTENTE, igual ao `_write`); pre-commit do
  usuário que chama `cs-precommit` por caminho passa a sair 127 (fail-closed, D-67).

### Handoff 05-TASK-SCRIPTS-PT
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (68 turnos), ciclo 2 opus (25 turnos,
  rodada fase1-d). Custo medido por `custo.py`.
- Arquivos (snapshot do tech-lead, todos nos permitidos): ciclo 1 — `cslib/refs.py`, `memory/mem.py` + testes iter21,
  `panel/cli.py`/`core.py`, `probes/exam.py`, `stage/engine.py` (`HARNESS_BINS` nos dois nomes), `team/derive.py`/
  `roster.py`/`_shared_tmp/cardtext.py` (`reviewer`→`revisor`), `verify/gates.py`/`report.py` e testes; ciclo 2 —
  `memory/cli.py`, `memory/mem.py`, `memory/tests/test_iter31_memoria.py` (novo). Nenhum `def` removido.
- Ciclos: 1 → revisor sonnet APPROVED com MENOR (tabela local no mem.py); régua com doctests FAIL (docs da 07). 2 →
  `normalizar_argv` traduz subcomando/flags en→pt antes do argparse; espelhos `SUBCOMANDOS_PT`/`FLAGS_PT` vigiados por
  `TestNomesIgualATabelaUnica` (2 sentidos + controle com 5 divergências injetadas) contra `nomes.json5` da 02/03.
  O mem.py é copiado isolado para o alvo (sem `nomes.py` lá): por isso espelho + teste, não import.
- Régua do tech-lead: `local/tech-lead/iter31/regua-fase1-d.txt` VERDE nos 2 Pythons (17 suítes; memory 89, stage 54,
  team 62, panel 12, probes 79, verify 18, cslib 17); oráculo CA-03/CA-07 (no conjunto CA-01..08+17, 40/40) OK nos 2
  Pythons (2026-11-29). Privacidade 0.
- Revisão: ciclo 2 por revisor sonnet NOVO (instância isolada, não escreveu — snap vazio) APPROVED; CA-03 PASS, CA-07
  PASS. MENOR: comentário acima de `SUBCOMANDOS_PT` (mem.py ~2009) ainda diz que a tabela única "a substituirá" —
  só texto; ajustar quando a 11 mexer no mem.py.
- Limites: o retorno do executor do ciclo 2 não foi preservado em disco (revisado pelo diff e pelos testes).
- **Ciclo extra de texto (D-78 item 5; D-80, 2026-11-30):** `scripts/memory/mem.py:19-25,1195` docstrings/comentário com os subcomandos pt do cs-memoria; `scripts/doctests/gerar_referencia_cli.py` ganhou `NOTAS` (por `prog`: formatos do test-id em `cs-estado criar historia`; did/next/blocked/decision na árvore em `cs-sessao salvar`) e o `docs/06` foi regenerado (iter29 TestCA08 4/4); `scripts/upgrade/core.py:716,718-719` dica `cs-estado descartar|emendar … --motivo/--campo/--depois` (D-80) com `scripts/upgrade/tests/test_iter23_upgrade.py:21,22,27,28` acompanhando (mesma força; autorizado pelo tech-lead como consequência da D-80, precedente D-75). Nenhum `def` nem comportamento mudou.
  Régua completa `local/tech-lead/iter31/regua-d79.txt` VERDE nos 2 Pythons (harness 629 OK skipped=16 em python3 e /usr/bin/python3; todas as suítes). Oráculos antigos com as mudanças oficiais aprovadas (D-81) contra a cópia: 16 verdes, iter10 sem falha nova vs HEAD (D-35) — `local/tech-lead/iter31/medicao-patch3/`. Escopo por snapshot (`local/tech-lead/iter31/ciclo-texto-d78/escopo*.json`): 15 arquivos no ciclo, todos permitidos; projeto vivo intacto; privacidade 0. Executor: general-purpose · opus (instância única do ciclo, 6 rodadas por SendMessage); revisores: 2 instâncias NOVAS general-purpose · opus, isoladas (snap vazio), ambas APPROVED com MENORes, fechados. Custo: executor registrado só na 1ª rodada (37 turnos) — as rodadas seguintes por SendMessage não entraram no ledger (subcontagem declarada).
- Ressalvas: `--check` do gerador diverge no /usr/bin/python3 3.9 (formatação do argparse; pré-existente, o NOTAS não piorou — revisor 1 item 3); `scripts/upgrade/core.py:706` ainda cita `cs-state check/board` — fica para a 12-TASK-UPGRADE.

### Handoff 06-TASK-EMIT-PT
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (61 turnos), ciclo 2 opus (20). Custo medido.
- Arquivos (snapshot do tech-lead; 69 no ciclo 1 + 4 no ciclo 2, todos na lista; projeto vivo intocado): 5 templates
  humanos apagados (`state/auto-approve|amend|resolve|stop|abort.md`, B-100), 25 templates renomeados pelo mapa,
  `scripts/emit/platforms.py` (23 skills, 5 humanas fora, `allowed-tools` sem ato humano, orquestrador
  `.claude/orquestrador.md`/`cs-orquestrador.mdc`, `seguir-roteiros-do-<agente>`, links Codex `$nome`, demais `/nome`),
  `render.py`, `validate.py`, testes do emit (fixture com gate `revisor` e helper `para_en`; travas iter26/27 invertidas
  para "0 flag en"; `test_iter31_emit.py` novo, 18 testes).
- Ciclo 1 → revisor sonnet APPROVED com MENORes: textos com `find`/`close` antigos (mover-item-do-quadro,
  fechar-historia). Ciclo 2: trava nova lendo a tabela única (subcomando antigo depois do binário ou entre crases, 4
  plataformas, anti-vácuo > 50 regras, controle das exceções) — pegou e corrigiu 6 ocorrências (inclusive
  `accept`/`new`/`session execute` no orquestrador → `aceitar`/`criar`/`sessao executar`).
- Régua (tech-lead, cópia, `CS_DEV_SKILL_DIR=<cópia>`, 2 Pythons): emit 96 OK; oráculo TestCA01/02/06 14/15 (a falha
  `test_ca06_mensagens_de_recusa_e_proximo_so_nomes_novos` depende do motor instalado — tasks 03/04); régua completa
  `local/tech-lead/iter31/regua-fase1-a.txt`: 16 suítes OK, doctests 3 FAIL causadas pelo `cs-mem` da 05 + docs da 07
  (não por esta task). Privacidade 0.
- Débitos para outras tasks: `sessao executar` citado no orquestrador precisa existir no motor (03); travas iter26/27
  ignoram `.mk` e a varredura de flag en nas fontes ficou só em `assets/templates` — a 04 (atalhos .mk) e a 07 (docs)
  devem restaurar o escopo cheio; `skills-guide --check` diverge do MODO-DE-USO até a 07 regenerar.
- Ciclo 3 (rodada fase1-d, executor opus NOVO, 38 turnos): textos emitidos com o 2º nível antigo depois da D-74 e
  test_iter21/test_iter23 com nomes antigos → corrigidos (9 templates, `render.py`, 3 testes; nenhum `def` removido).
  Revisor sonnet NOVO: CHANGES_REQUESTED — CA-06 FAIL por 6 flags secundárias antigas em 5 templates (o oráculo
  TestCA06 não cobre flags secundárias: o pareamento de crases se desloca depois de um bloco ```). Teto de 3 ciclos ⇒
  founder decidiu (2026-11-29) o 4º ciclo curto (opção a).
- Ciclo 4 (executor opus NOVO, 23 turnos): `--campo/--depois` (orquestrador:80), `--feito/--proximo/--bloqueado/
  --decisao` (salvar-sessao:4-5), `--evidencia` (planejar-feature-autonoma:6), `--corrige/--historia` (criar-tarefa,
  criar-historia); nova classe `TestFlagsSecundariasEmPortugues` em `test_iter31_emit.py` lê o mapa `flags` de
  `nomes.json5` e acusa chave en do mapa em qualquer texto emitido fora de trecho `cs.py …` (controle negativo +
  anti-vácuo). `fixes` em mensagem de recusa é campo de dado (D-65/D-67) e ficou.
- Régua do tech-lead depois do ciclo 4: `local/tech-lead/iter31/regua-06-c4.txt` VERDE nos 2 Pythons (17 suítes;
  emit 102) + oráculo CA-01..08+17 40/40 OK nos 2 Pythons (2026-11-29). Escopo por snapshot: só os 6 arquivos.
  Privacidade 0.
- Revisão do ciclo 4: sonnet NOVO (instância isolada, não escreveu — snap vazio) APPROVED, sem findings; CA-01/02/06/07
  PASS; varredura independente de 135 arquivos emitidos (4 plataformas) contra as 79 chaves en: 0 ocorrências.
- Limite: a varredura do teste é por linha; flag en de outra ferramenta igual a uma chave do mapa (`--path`, `--out`,
  `--next`) seria acusada (hoje não ocorre). Aprendizado para o archive: o oráculo de CA de texto precisa varrer flags,
  não só binários/subcomandos.

### Handoff 07-TASK-DOCS-PT
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (73 turnos), ciclo 2 opus (26 turnos,
  rodada fase1-d). Custo medido por `custo.py`.
- Arquivos (snapshot do tech-lead, 30, todos nos permitidos): seções da fase 1 em SKILL.md, MODO-DE-USO.md, `docs/`
  (01–03, 05, 06, 10, 11, README, fases, exemplo com nota de nomes antigos), `references/` (harness.md §3,
  ARCHITECTURE.md, cabeçalho de migrations.json5), README.md da raiz (B-101), `scripts/doctests/gerar_referencia_cli.py`
  (novo: importa `cs.build_parser()` e os parsers dos 5 motores, incl. `cs-autonomo`; `--write`/`--check`),
  `test_commands_parse.py` (só acréscimos) e `test_iter31_docs.py` (novo). Histórico intacto (09-upgrade, ROADMAP-*,
  entradas de migrations). Nenhum `def` removido.
- Ciclos: 1 → entrega; régua com doctests FAIL até a 03/04 fixarem os nomes. 2 → `docs/06` regerado pelo gerador
  depois da 03/04 (`--check` em dia em py ≥ 3.10).
- Régua do tech-lead: `local/tech-lead/iter31/regua-fase1-d.txt` VERDE nos 2 Pythons (doctests 26 OK; 26 OK skipped=1
  em /usr/bin/python3); oráculo CA-08 (no conjunto CA-01..08+17, 40/40) OK nos 2 Pythons (2026-11-29). Privacidade 0.
- Revisão: revisor sonnet NOVO (instância isolada, não escreveu — snap vazio), task inteira: APPROVED, CA-08 PASS.
  MENORes: (a) `--check` do gerador diverge em Python 3.9 (argparse formata diferente; cabeçalho declara ≥ 3.10) —
  não ligar o `--check` à régua dos 2 Pythons sem skip <3.10; (b) PRÉ-EXISTENTE: `test_commands_parse` não varre
  `docs/fases/` e `docs/exemplos/` (o revisor conferiu à mão; candidato a BACKLOG); (c) SUSPEITA `cs-estado migrar`
  em migrations.json5 — refutada pelo tech-lead (`docs/06:1634`, existe no `--help`).
- Limites: retorno dos executores não preservado em disco; prosa do SKILL.md/MODO-DE-USO.md conferida por testes e
  grep de nomes antigos, não linha a linha.
- **Ciclo extra de texto (D-78 item 5; D-79 item 2, 2026-11-30):** nomes/flags/subcomandos do motor em pt pela tabela única nas linhas acusadas pelos oráculos iter15, iter29 e iter27 CA-05 e pelos 2 revisores: `references/ARCHITECTURE.md` (229, 355, 367-370), `references/harness.md` (53-78, 142), `docs/02-harness.md` (flags `--reproducao/--teste`, listas do make, 2-bis, M2 — ids de transição `retry/reroute` mantidos como dado), `docs/03`, `docs/04`, `docs/10` (18-28), `docs/11`, `SKILL.md` (143, 168, 196-197), `MODO-DE-USO.md` (130-154, 247-248, 273; bloco gerado 189-221 sem achado). Os 5 documentos históricos (D-79 item 1) intactos. iter27 TestCA05 9/9; iter15 28/28; iter29 62/62.
  Régua completa `local/tech-lead/iter31/regua-d79.txt` VERDE nos 2 Pythons (harness 629 OK skipped=16 em python3 e /usr/bin/python3; todas as suítes). Oráculos antigos com as mudanças oficiais aprovadas (D-81) contra a cópia: 16 verdes, iter10 sem falha nova vs HEAD (D-35) — `local/tech-lead/iter31/medicao-patch3/`. Escopo por snapshot (`local/tech-lead/iter31/ciclo-texto-d78/escopo*.json`): 15 arquivos no ciclo, todos permitidos; projeto vivo intacto; privacidade 0. Executor: general-purpose · opus (instância única do ciclo, 6 rodadas por SendMessage); revisores: 2 instâncias NOVAS general-purpose · opus, isoladas (snap vazio), ambas APPROVED com MENORes, fechados. Custo: executor registrado só na 1ª rodada (37 turnos) — as rodadas seguintes por SendMessage não entraram no ledger (subcontagem declarada).
- Ressalvas: ficam em inglês o que a tabela não nomeia (`--to`, `--at`, `--agents`, `--agent`, `--ref`, `--spec`, `--gate`, `--rigor`, `--check`, `supersede`, `state-tree`) e ids de transição/estado; seta do diagrama de `docs/02` l.191 desalinhada (cosmético).

### Handoff 08-TASK-QA-FASE1
**Veredito: ACCEPT** (fase 1: CA-01..CA-08 e CA-17). Quem mediu: o tech-lead (Claude Code, opus), como a task manda
(portão sob o tech-lead, nunca em subagente — B-70). Não houve QA independente: é medição por script, não parecer.

### 1. Mudanças oficiais da fase 1 (subtask 1)
- 17 patches `*-iter31-nomes-pt.patch` + PORQUE (iter10, 13, 15, 16, 18–30), gerados por oraculistas separados (fichas
  `local/tech-lead/iter31/ficha-oraculista-08-r*.txt`), diff completo mostrado ao founder → "aprovo" (D-81). Os 13 com
  ledger recongelados por `campanha.py mudanca-oficial`; iter10/13/15/16 sem ledger (D-78 item 4).
- 1ª rodada do portão: **VERMELHO** (`local/tech-lead/iter31/portao-fase1-r1.out`), por duas causas:
  1. iter23 TestCA08 (2 testes): `_lists_stuck` exigia `cs-state drop|amend <ID>`; a D-80 traduziu a dica do
     `scripts/upgrade/core.py` e o patch 04 não a cobria (defeito do patch, falha minha ao autorizar a D-80).
     Mudança oficial **05** (`05-iter31-dica-pt.patch`, sha256 792332be…aa740) por oraculista separado (opus):
     aceita o par en OU o par pt, nunca misturado, ID obrigatório; 43 `def test_*`/85 asserções antes e depois.
     Founder "ok, segue" à pergunta "Aprova a mudança oficial 05 do iter23?" (D-82); recongelado 56d6433f0a4e.
  2. `REMOVIDA` de 3 `def` em `scripts/emit/tests/test_iter26_textos.py` e `test_iter27_textos.py`: a 06 renomeou
     `_pt`→`_en` ao inverter a garantia (D-67), e o portão não conhece renomeação. Correção (decisão técnica do
     tech-lead, registrada na D-82): os nomes antigos voltam como métodos que delegam ao teste invertido. Executor
     separado (sonnet); snapshot: só os 2 arquivos mudaram na cópia e 0 no projeto vivo; `comm -23` dos `def` do
     HEAD × cópia vazio nos 2; privacidade 0; `emit` 105 testes OK nos 2 Pythons.

### 2. Portão (subtask 2) — `local/portao-iter31/portao.out`
`portão iter31 · 2026-12-01 23:01 -03 · HEAD 520c8bb · 199 arquivo(s)` → **`RESULTADO: VERDE` + `FIM`**; 82 execuções
OK, 0 FAIL, 0 `REMOVIDA`. Python 3.13.3 e 3.9.6 iguais: harness 629 (skip 16), harness-dev 76, cslib 17, doctests 26
(skip 1 só no 3.9), emit 105, facts 6, interview 8, memory 89, panel 12, probes 79, sanitize 8, scan 90 (skip 1),
stage 54, team 62, upgrade 82 (skip 7), verify 18, evals 10. Skips só os de sempre. Oráculos antigos, todos OK nos 2:
iter13 20, iter16 48, iter18 38, iter19 39, iter20 24, iter21 64, iter22 9, iter23 41, iter24 22, iter25 21,
iter26 51, iter27 84, iter28 48, iter29 62, iter30 35.
`oracle verify`: iter31 intacto; iter23 intacto depois do recongelamento.

### 3. D-35 (fora do portão: oráculos sem ledger, rodados à parte contra a cópia)
- iter10: as mesmas 20 falhas + 1 erro do HEAD (skip 1), comparadas teste a teste — 0 falha nova, em python3 e em
  `/usr/bin/python3` (`local/tech-lead/iter31/medicao-patch3/iter10*.txt`).
- iter15: 28/28 OK nos 2 Pythons.

### 4. Matriz CA a CA (oráculo `campanhas/iter31/oraculo/test_iter31.py`, no portão, 2 Pythons)
| CA | Classe | Python 3.13.3 | Python 3.9.6 | Veredito |
|---|---|---|---|---|
| CA-01 skills com nome pt | TestCA01 | 6/6 OK | 6/6 OK | PASS |
| CA-02 ato humano só pelo terminal (B-100) | TestCA02 | 4/4 OK | 4/4 OK | PASS |
| CA-03 comandos, subcomandos e flags pt | TestCA03 | 5/5 OK | 5/5 OK | PASS |
| CA-04 guard reconhece os dois nomes | TestCA04 | 3/3 OK | 3/3 OK | PASS |
| CA-05 config do git que executa recusada (B-97) | TestCA05 | 4/4 OK | 4/4 OK | PASS |
| CA-06 textos do motor e emitidos em pt | TestCA06 | 5/5 OK | 5/5 OK | PASS |
| CA-07 instalação da fase 1 | TestCA07 | 6/6 OK | 6/6 OK | PASS |
| CA-08 documentação coerente (B-101) | TestCA08 | 4/4 OK | 4/4 OK | PASS |
| CA-17 hardlink não fura a proteção (B-103) | TestCA17 | 3/3 OK | 3/3 OK | PASS |
CA-09..CA-16 são da fase 2 (vermelhos esperados, fora desta QA).

### 5. Limites e ressalvas (declarados como são)
- O portão rodou em background sem `caffeinate -i` (a máquina não dormiu: as 2 rodadas terminaram com `FIM`).
- Custo de agentes desta task: oraculista r4 (opus, 10 turnos) e executor (sonnet, 6 turnos) registrados em
  `custo.jsonl`; as rodadas anteriores por SendMessage não entraram no ledger (subcontagem já declarada na 03/05/07).
- Reservas que seguem para a fase 2 ou o BACKLOG: metavars do argparse em inglês (F5); `core.py:706`
  `cs-state check/board` → 12-TASK-UPGRADE; nomes que a tabela não cobre (`--to`, `--at`, `--agents`, `--agent`,
  `--ref`, `--spec`, `--gate`, `--rigor`, `--check`, `supersede`, `state-tree`) e seta desalinhada em `docs/02:191`.
- Os métodos-alias do item 1.2 existem só para o portão não perder nome do HEAD; a garantia vive nos `_en`.

### Handoff 09-TASK-MOTOR-ZONAS
**Veredito: DONE/PASS** (parte do motor de CA-09/12/13). Executores: ciclo 1 sonnet (Claude Code · general-purpose); ciclo 2 opus (layout ÚNICO por decisão do tech-lead — a detecção por `.swarm/motor/` do ciclo 1 era incoerente com os scripts da 11; fixture e ~14 testes antigos migrados só nos caminhos); ciclo 3 opus (`.swarm/trabalho/sessao/` protegida).
- Arquivos (snapshot; todos nos permitidos): engine/{nomes,hcore,attest,guard,bashscan,tree,session,cmds,state,auto,selftest}.py; tests/fixture.py, m5_cenarios.py, test_iter31_zonas_motor.py (25 testes, novo) e testes antigos só com caminhos. Projeto vivo intocado.
- Revisão isolada 1 (opus): CHANGES_REQUESTED — BLOQUEANTE·REGRESSÃO·CONFIRMADO: `trabalho/sessao/` fora das 3 proteções (o principal forjava o carimbo do SessionStart). Corrigido no ciclo 3 (SESSION_PROTECTED em TREE_PROTECTED, DEFAULT_CONFIG.protected e engine_owned; 2 sondas no selftest; 4 testes). Revisão curta (opus, instância nova): APPROVED — 28 formas de escrita por Bash + Write/Edit/MultiEdit recusadas (principal e subagente); motor grava/lê a sessão; irmãos refeitos pelo revisor (38 entradas de `pastas` × proteções do HEAD): nenhuma perdeu proteção. O furo `state~pt` aberto no ciclo 1 foi fechado no ciclo 2 e confirmado pelo revisor.
- Régua da task: test_iter31_zonas_motor 25/25 e memory 93 nos 2 Pythons; oráculo TestCA12 guard_recusa_escrita_nas_zonas_novas, controle_settings_e_hooks, TestCA13 selftest_reprova_hook_pendurado e hook_do_git_aponta_cs_pre_commit PASS nos 2 Pythons; 0 `def` removido; privacidade 0.
- Vermelhos de TRANSIÇÃO na régua da cópia (`local/tech-lead/iter31/regua-fase2-g2.txt`, 27 PASS / 7 FAIL, iguais nos 2 Pythons), todos com causa traçada por revisor e dono declarado — NÃO são regressão aceita, fecham na task dona: harness 4 (selftest "MANIFEST.json5 ausente": o instalador grava em `.swarm/harness` — 10); stage 2 (G6 pelo mesmo MANIFEST — 10; `references/stages.json5` cita `.swarm/tmp/exam` — 14); upgrade 2F/3E e contagem 82→75 (o setUpClass de TestStateFormatUpgrade quebra: o upgrade ainda lê `.swarm/run.json5`/`events.jsonl` — 12); doctests 1 só no python3 (`docs/06` regerar — 14). Oráculo: os testes de CA-09/12/13/15 que medem a árvore instalada/migrada ficam NOT_RUN(dependência) até 10/12.
- Candidatos ao BACKLOG (PRÉ-EXISTENTES, o HEAD também tem; não adicionados): (1) ato humano por script via variável de shell (`HP=.swarm/motor/harness; python3 $HP/state.py legacy-ack` → exit 0); (2) `hcore.matches_any` diferencia maiúsculas e o APFS não: `.swarm/TRABALHO/estado/x.json` passa pelo guard.
- Custo: 3 executores + 2 revisores registrados em custo.jsonl.

### Reabertura (QA 15, 2026-12-03) — DONE/PASS
- Motivo ([REJECT] da QA da fase 2, diagnóstico CONFIRMADO num alvo real 0.10.1 em local/tech-lead/iter31/15-TASK-QA-FASE2/retorno-diag.txt): (A) `upgrade --apply` de alvo < 0.17 (layout antigo + state-format) rodava a pré-condição `validate --strict` no alvo não movido ⇒ rc 3 falso; (B) o mover renomeia `reviewer`→`revisor` no roster e os eventos (append-only) guardam `"by":"reviewer"` ⇒ reviews antigas deixavam de contar ("ACCEPTED sem reviews", qualquer alvo com task aceita, inclusive 0.18); (C) itens presos não listados no plano/apply de alvo antigo.
- Executores (Claude Code · general-purpose · opus), um só para 09+12 (arquivos das duas listas): ciclo 1 (pré-condição sobre `_simulate_rename`; `stuck_items` na simulação; `hcore.agente_atual`/`gate_agents_atuais` pela tabela `agentes` de nomes.json5, usados em engine/views/autonomy); ciclo 2 (tradução só quando o roster NÃO declara o nome antigo; auto.py `pick_gate`/`g_final_review_pass`); ciclo 3 (upgrade recusa roster com `reviewer`+`revisor` no plano e no apply, rc 3, nada escrito — `agente_conflito`/`plan["recusa"]`, cli.py; motor não traduz com o nome novo duplicado); ciclo de texto (docstring do upgrade: backup em `.swarm/trabalho/copias/upgrade-<de>-<para>/` + a recusa nova; docs/06 regerado; docs/09 — este pela 14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): c1 CHANGES (BLOQUEANTE: dois gates distintos `reviewer`/`revisor` viravam um ⇒ FAIL virava PASS); c2 CHANGES (BLOQUEANTE: o upgrade renomeava com `revisor` já no roster ⇒ duplicata ⇒ aceite com FAIL pendente); c3 APPROVED, MATRIZ CA-12/CA-14 PASS nos 2 Pythons. Pareceres em local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-reab*.txt.
- Testes novos: upgrade `TestReaberturaAlvoReal` a–e (alvos git REAIS 0.10.1 `97a1718` e 0.18.0 `4a69380`, FALHA se o archive faltar; estado inválido recusa sem escrever; itens presos listados; roster `reviewer`+`revisor` recusa); motor `TestAgenteHistorico` (6), `TestRosterReviewerERevisorDistintos` (6), `TestRosterDuplicadoNaoTraduz` (3).
- Régua (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-reab.txt + rodada final doctests/upgrade): harness 726 (skip 16), upgrade 115 (skip 7, pré-existentes), stage 54, emit 132, doctests 26 (skip 1 no 3.9, pré-existente) — VERDE nos 2 Pythons. Nenhum `def` removido; privacidade 0; eventos nunca reescritos.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) a detecção do conflito no upgrade é por regex sobre o texto do roster: nome com escape (`"revisor"`) ou comentário entre chave e valor escapa e o upgrade renomeia para duplicata — NÃO vira permissão (a camada do motor recusa o aceite), mas o roster sai duplicado até o `team approve` (o VERIFY do upgrade não roda `team validate`); (2) default `team=None` em `agente_atual`/engine = tradução incondicional: todos os chamadores de produção passam `ctx.team` (conferido pelo revisor), um chamador futuro que esqueça volta ao comportamento do ciclo 1; (3) docstring do upgrade ainda diz "grava … no run.json5" (hoje `projeto/execucao.json5`).

### Handoff 10-TASK-INSTALADOR-ZONAS
**Veredito: DONE/PASS** (CA-11, CA-13 e a parte de instalação de CA-09). Executores (Claude Code · general-purpose): ciclo 1 sonnet (instalação nas zonas, `--makefile` opt-in, `checar_gitignore`, hook do git repontado, `replace.py`, binários com ROOT `../../..`; BLOCKED por 3 testes antigos fora da lista); ciclo 2 opus (D-83: os 3 testes só nos caminhos); ciclos 3–5 opus (achados das revisões: monorepo, arquivos já instalados, aviso do `--no-makefile`, git em outro idioma, `.DS_Store`/lixo de editor, `.gitignore` do usuário dentro da `.swarm`, `.swarm` symlink, cópias do emit e índice da memória ignoráveis, `GIT_*` herdado).
- Arquivos (snapshot; todos nos permitidos): scripts/harness/{install,cli,replace}.py; templates/bin/{cs-estado,cs-memoria,cs-sessao,cs-rota,cs-autonomo,cs-pre-commit}; templates/cs-guarda.sh; tests/test_iter31_zonas_instalador.py (novo, 57 testes); testes antigos só com caminhos (+`makefile=True`): test_autonomy_install, test_iter20_atestado, test_install_outside, test_swarm_dir, test_iter31_instalador; scripts/emit/tests/test_iter26_textos.py e test_iter27_textos.py (D-83). Projeto vivo intocado.
- Decisões do tech-lead: zonas ignoráveis DERIVADAS de `sanitize.core.GITIGNORE_ENTRIES` + `emit.apply.EMIT_DIR`/{backups,conflicts}; conteúdo do harness por UMA allowlist de extensões (`EXTENSOES_DO_HARNESS`); todo git da checagem com `LC_ALL=C` e sem `GIT_DIR/GIT_WORK_TREE/GIT_INDEX_FILE/GIT_CEILING_DIRECTORIES`; isentos só `.swarm/.gitignore` (gravado pelo sanitize; teste existente exige) e o `.gitignore` do motor.
- Revisões isoladas (opus, instâncias novas a cada ciclo): c1–2 APPROVED (5 MENORES; 1–3 corrigidos no c3); c3 CHANGES_REQUESTED (2 BLOQUEANTES: idioma do git, `.DS_Store`) → c4; c4 CHANGES_REQUESTED (1 BLOQUEANTE: `Backup*/`/`*.bak` com cópias do emit) → c5; c5 APPROVED, sem finding. Pareceres em local/tech-lead/iter31/10-TASK-INSTALADOR-ZONAS/revisao-c*.txt.
- Régua (local/tech-lead/iter31/10-TASK-INSTALADOR-ZONAS/regua-c5.txt): oráculo TestCA09/11/13 OK, harness OK (skipped=16; 711 testes medidos em python3), emit OK, sanitize OK — nos 2 Pythons. 0 `def` removido de install/cli/replace; nenhum skip novo; privacidade 0. TestCA12.alvo_migrado_com_config_antigo_protegido depende da 12 (verde na régua da 12).
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) `.swarm/.gitignore` com `*` posto pelo usuário esconde o harness sem recusa — dentro do texto do CA-11 ("interno isento"); fechar inverte `test_gitignore_interno_da_swarm_e_isento` → decisão do founder; (2) `scripts/cs.py:102` help ainda cita `.swarm/backups/` (fora da lista; proposta D-84 na 14); (3) comandos chamados por symlink de outra pasta não acham o motor (PRÉ-EXISTENTE); (4) `--no-makefile` explícito é ignorado quando o bloco gerenciado existe (agora com aviso); (5) import de `sanitize`/`emit` quebrado derruba o install com traceback (fail-closed, sem mensagem amigável).
- Custo: 5 executores + 4 revisores registrados em custo.jsonl.

### Reabertura D-85 (QA 15, 2026-12-03/04) — DONE/PASS
- Motivo: decisão do founder D-85 — `emit`/`harness install` num alvo com `.swarm/` no layout antigo (sem upgrade) ou `.specialists/` legado recusam sem escrever (exit 3) apontando `cs.py upgrade` (antes: mensagem enganosa "team.json5 ausente" / motor novo cego ao estado antigo). Mais, nesta task: correção do `scripts/memory/mem.py:490` (11: NameError `root` em Index.ensure, achado pelo oráculo iter21).
- Executores (Claude Code · general-purpose · opus): ciclo 1 (detector `cslib/zonas.py` `entradas_antigas`/`achados_layout_antigo`/`layout_antigo`/`mensagem_layout_antigo`, derivado do mapa `pastas`, mesma regra de `upgrade/core.py` `_entradas_antigas`; recusa em install.py (`LayoutAntigoRefused`, antes do gitignore, também no dry-run) e emit/cli.py); ciclo 2 (porteiro ÚNICO `_layout_gate` em scripts/cs.py para todo subcomando exceto `upgrade`; upgrade nunca diz "nada a fazer" com layout antigo — `_com_mover_se_layout_antigo`; resíduo `.specialists` ao lado das zonas: recusa manda remover à mão; "nada escrito" confere arquivos E diretórios); docs/06 regerado (14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): ciclo 1 CHANGES (F1 `--replace-harness` apagava `.swarm/knowledge` antes de recusar; F2 `init` criava execucao.json5 e o upgrade dizia "nada a fazer" — beco; F3 `scan`; F4 resíduo legado; F5 sha sem diretórios); ciclo 2 APPROVED — 14 subcomandos recusam INTACTOS num alvo 0.18.0 real, sem falso positivo no alvo migrado, upgrade com versão igual = upgrade normal. mem.py: revisor sonnet APPROVED. Pareceres: local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-d85*.txt; local/tech-lead/iter31/11-TASK-SCRIPTS-ZONAS/ (mem.py).
- Régua completa (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-d85b.txt), VERDE e igual nos 2 Pythons: harness 739 (skip 16), upgrade 117 (skip 7), emit 138, cslib 34, stage 54, team 62, memory 95, scan 90 (skip 1), doctests 26 (skip 1 no 3.9), facts 6, interview 8, panel 12, probes 79, sanitize 8, verify 18. Nenhum `def` removido; privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) `python3 scripts/harness/cli.py selftest` chamado direto (fora do `cs.py`, só citado na docstring do arquivo) escreve `trabalho/estado/selftest.json` num alvo antigo — sem beco; (2) com resíduo `.specialists`, o selftest diz "rode cs.py upgrade" e o porteiro diz "remova à mão" (pré-existente na mensagem do selftest); (3) com BLOQUEIO (run.json5 × execucao.json5), o plano do upgrade ainda imprime "próximo: --apply" e não diz qual manter; (4) `.specialists` artificial numa versão sem rename-dir fica sem saída (alvo que nenhuma versão real produz); (5) rótulo da recusa do porteiro omite o subcomando ("cs.py stage recusado"); (6) testes do mem.py não provam o lado "nem mais largo" do critério e o ramo `startswith` é redundante (revisor).

### Handoff 11-TASK-SCRIPTS-ZONAS
**Veredito: DONE/PASS** (CA-15 e parte dos scripts de CA-09). Executores: ciclo 1 sonnet; ciclo 2 curto opus.
- Arquivos (snapshot; 75 + 4, todos nos permitidos): `scripts/cslib/zonas.py` (novo: leitor fino da seção `pastas` de nomes.json5, sem copiar valores); resolvedores `cslib/paths`, `facts/store.sp`, `team/_shared_tmp/common.sp_path` pelo mapa; fatos em duas zonas (projeto/fatos + inventário e grafo em regeneracao/); memória por `nomes.pasta_pt`, INDEX_VERSION 3; sanitize derivado do mapa; testes dos pacotes só com caminhos + Zonas (6), TestZonasDaMemoria (4), CaminhosGravadosPeloMapa (3).
- Revisão isolada (sonnet): sem BLOQUEANTE; CHANGES_REQUESTED só pelos NOT_RUN de dependência; MENOR: 2 constantes de zona à mão (interview/core.py, probes/exam.py) e docstring do ledger — corrigidos no ciclo 2 (strings gravadas idênticas, provado por teste). Revisão curta (sonnet, instância nova): APPROVED.
- Régua da task: cslib 25, sanitize, facts, interview 8, scan, memory 93, probes 79, panel, team 62, verify verdes; TestCA15 scan_e_team_gravam_nas_zonas e controle PASS.
- Vermelhos de TRANSIÇÃO na régua da cópia (`local/tech-lead/iter31/regua-fase2-g2.txt`, 27 PASS / 7 FAIL, iguais nos 2 Pythons), todos com causa traçada por revisor e dono declarado — NÃO são regressão aceita, fecham na task dona: harness 4 (selftest "MANIFEST.json5 ausente": o instalador grava em `.swarm/harness` — 10); stage 2 (G6 pelo mesmo MANIFEST — 10; `references/stages.json5` cita `.swarm/tmp/exam` — 14); upgrade 2F/3E e contagem 82→75 (o setUpClass de TestStateFormatUpgrade quebra: o upgrade ainda lê `.swarm/run.json5`/`events.jsonl` — 12); doctests 1 só no python3 (`docs/06` regerar — 14). Oráculo: os testes de CA-09/12/13/15 que medem a árvore instalada/migrada ficam NOT_RUN(dependência) até 10/12.
- Ressalvas para outras tasks: backups ainda em `.swarm/backups/` (replace.py, cs.py:102, upgrade) → conferir em 10/12 que vão para `trabalho/copias/`; `migrate_old_agents` virou no-op (a migração real é da 12).

### Reabertura (QA 15, 2026-12-03) — DONE/PASS
- Motivo ([REJECT] da QA da fase 2): a conversão de caminhos da 11 comeu a barra em mensagens (`cards.py:422` `regeneracao/painel%s`, `stage/cli.py:94` `regeneracao/etapas%s`, `panel/cli.py:101,118` `sondas/panel%s`) e mensagens/ajuda citavam o nome lógico antigo sem zona (`knowledge/deps.json5`, `panel/plan.json5`, `facts/interview.json5`, `team.json5`, `run.json5`, `tmp/` …).
- Executores (Claude Code · general-purpose · opus): ciclo A (18 arquivos: `zonas.rotulo(rel)` = ".swarm/" + `pasta(rel)`, sem tabela nova, usado só em CsError/print/stderr/help em cards, stage/cli, panel/core+cli, team/{cli,roster,derive,maps}, interview/cli, probes/{cli,generate,memory_recall}, verify/{cli,gates}, sanitize/{cli,core}; `sanitize/tests/test_sanitize.py:178` só no caminho esperado); ciclo B (`panel/cli.py:101,118`, achado do revisor).
- Revisão isolada (sonnet, sem escrita — snapshot vazio fora de harness/upgrade): CHANGES_REQUESTED com 1 BLOQUEANTE (`panel/cli.py`), corrigido no ciclo B exatamente pela correção sugerida; o ciclo B foi conferido pelo tech-lead (grep de `%s` colado em caminho da `.swarm/` em todo scripts/ fora de tests: 0 casos reais; panel 12 OK nos 2 Pythons), não por um segundo revisor. MENOR do revisor sobre gates.py/report.py: os `detail` de check são gravados no run (`stage/engine.py` `write_run`) ⇒ ficam como estão (dado gravado não muda).
- Régua (`local/tech-lead/iter31/11-TASK-SCRIPTS-ZONAS/regua-reab.txt`, VERDE nos 2 Pythons): cslib 25, interview 8, panel 12, probes 79, sanitize 8, stage 54, team 62, verify 18, emit 132. Nenhum `def` a menos; privacidade 0.
- Ficaram sem zona por serem dado gravado: `team/validate.py:147` err(6), `probes/existence.py:204` why, `verify/gates.py:86,239,252,357,369,371`, `verify/report.py:120,126,127`.

### Reabertura D-85 (QA 15, 2026-12-03/04) — DONE/PASS
- Motivo: decisão do founder D-85 — `emit`/`harness install` num alvo com `.swarm/` no layout antigo (sem upgrade) ou `.specialists/` legado recusam sem escrever (exit 3) apontando `cs.py upgrade` (antes: mensagem enganosa "team.json5 ausente" / motor novo cego ao estado antigo). Mais, nesta task: correção do `scripts/memory/mem.py:490` (11: NameError `root` em Index.ensure, achado pelo oráculo iter21).
- Executores (Claude Code · general-purpose · opus): ciclo 1 (detector `cslib/zonas.py` `entradas_antigas`/`achados_layout_antigo`/`layout_antigo`/`mensagem_layout_antigo`, derivado do mapa `pastas`, mesma regra de `upgrade/core.py` `_entradas_antigas`; recusa em install.py (`LayoutAntigoRefused`, antes do gitignore, também no dry-run) e emit/cli.py); ciclo 2 (porteiro ÚNICO `_layout_gate` em scripts/cs.py para todo subcomando exceto `upgrade`; upgrade nunca diz "nada a fazer" com layout antigo — `_com_mover_se_layout_antigo`; resíduo `.specialists` ao lado das zonas: recusa manda remover à mão; "nada escrito" confere arquivos E diretórios); docs/06 regerado (14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): ciclo 1 CHANGES (F1 `--replace-harness` apagava `.swarm/knowledge` antes de recusar; F2 `init` criava execucao.json5 e o upgrade dizia "nada a fazer" — beco; F3 `scan`; F4 resíduo legado; F5 sha sem diretórios); ciclo 2 APPROVED — 14 subcomandos recusam INTACTOS num alvo 0.18.0 real, sem falso positivo no alvo migrado, upgrade com versão igual = upgrade normal. mem.py: revisor sonnet APPROVED. Pareceres: local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-d85*.txt; local/tech-lead/iter31/11-TASK-SCRIPTS-ZONAS/ (mem.py).
- Régua completa (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-d85b.txt), VERDE e igual nos 2 Pythons: harness 739 (skip 16), upgrade 117 (skip 7), emit 138, cslib 34, stage 54, team 62, memory 95, scan 90 (skip 1), doctests 26 (skip 1 no 3.9), facts 6, interview 8, panel 12, probes 79, sanitize 8, verify 18. Nenhum `def` removido; privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) `python3 scripts/harness/cli.py selftest` chamado direto (fora do `cs.py`, só citado na docstring do arquivo) escreve `trabalho/estado/selftest.json` num alvo antigo — sem beco; (2) com resíduo `.specialists`, o selftest diz "rode cs.py upgrade" e o porteiro diz "remova à mão" (pré-existente na mensagem do selftest); (3) com BLOQUEIO (run.json5 × execucao.json5), o plano do upgrade ainda imprime "próximo: --apply" e não diz qual manter; (4) `.specialists` artificial numa versão sem rename-dir fica sem saída (alvo que nenhuma versão real produz); (5) rótulo da recusa do porteiro omite o subcomando ("cs.py stage recusado"); (6) testes do mem.py não provam o lado "nem mais largo" do critério e o ramo `startswith` é redundante (revisor).

### Handoff 12-TASK-UPGRADE
**Veredito: DONE/PASS** (CA-14 e a parte do upgrade de CA-11). Executores (Claude Code · general-purpose): ciclo 1 sonnet (kind `mover-para-zonas` no version.py e nos pontos do core.py; mover pelo `cslib.zonas`; config migrado; `reviewer`→`revisor`; skills antigas apagadas pelo manifesto; `--dry-run`; checagem de .gitignore pelo `harness.install.checar_gitignore`); ciclos 2–4 opus (achados das revisões).
- Arquivos (snapshot; todos nos permitidos): scripts/upgrade/{core,cli,version}.py; tests/test_iter31_upgrade.py (novo, 28 testes, inclui ponta a ponta num alvo git REAL 0.17.0 via `git archive 6ebc4d7` ou `$CS_SKILL_0170_DIR`, commit pelo hook SEM bypass; FALHA se a skill antiga faltar); tests/test_iter19_upgrade.py e test_iter23_upgrade.py só fixture/caminhos. Projeto vivo intocado.
- Revisões isoladas (opus; o roteamento sugeria sonnet — o tech-lead subiu para opus porque o upgrade apaga/move dado do usuário e atesta no pre-commit): c1 CHANGES_REQUESTED (3 BLOQUEANTES: config enfraquecido à mão atestado; restauração apagava tmp/ e .git aninhado; alvo migrado não commitava pelo hook; + 4 MENORES) → c2 APPROVED com 2 MENORES (manifesto antigo lido da árvore liberava remoção de arquivo protegido — RNF-02; nome de variável de teste) → c3 APPROVED com 1 MENOR (arquivo do usuário com nome do motor NOVO apagado e atestado — RNF-02) → c4 APPROVED, sem finding; alvo 0.18.0 real (`git archive HEAD`) sem conflito falso, commit pelo hook rc 0, 2ª execução limpa. Pareceres em local/tech-lead/iter31/12-TASK-UPGRADE/revisao-c*.txt.
- Decisões do tech-lead: atestar só o que veio de origem intacta contra o HEAD; "do motor antigo" = MANIFEST do HEAD + binários antigos; arquivo do usuário com nome do motor novo ⇒ upgrade RECUSA com conflito nominal, nada escrito (desvio aceito do executor: mover para a zona seria sobrescrito pelo install); `_migra_config` só acrescenta ao `protected` o que falta do DEFAULT_CONFIG.
- Régua (local/tech-lead/iter31/12-TASK-UPGRADE/regua-c4.txt): oráculo TestCA11/12/14/16 26 OK; suíte upgrade 110 OK (skipped=7, os mesmos do alvo 0.10.1) — nos 2 Pythons (base da fase 1: 82). 0 `def` removido; nenhum skip novo; nenhum bypass de hook novo; privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) motor commitado com `harness/MANIFEST.json5` fora do HEAD (só com bypass do hook) ⇒ recusa falsa (fail-closed; robustez: exigir o MANIFEST no HEAD); (2) arquivo do usuário NÃO commitado com nome do motor novo ⇒ apagado, cópia no backup; (3) alvo legado `.specialists` não testado de ponta a ponta; (4) adicionar tudo ao índice num alvo 0.17 commita `.swarm/trabalho/copias/` (sem .gitignore dos backups; PRÉ-EXISTENTE); (5) `reviewer`→`revisor` exige `cs.py team approve` de novo (avisado no plano e na saída).
- Handoff para a 14: entrada 0.19.0 do catálogo com `mover-para-zonas`, `harness`, `emit` nesta ordem; backup em `.swarm/trabalho/copias/upgrade-<de>-<para>/`; o `--help` do upgrade ganhou `--dry-run` (regerar `docs/06`).
- Custo: 4 executores + 4 revisores registrados em custo.jsonl.

### Reabertura (QA 15, 2026-12-03) — DONE/PASS
- Motivo ([REJECT] da QA da fase 2, diagnóstico CONFIRMADO num alvo real 0.10.1 em local/tech-lead/iter31/15-TASK-QA-FASE2/retorno-diag.txt): (A) `upgrade --apply` de alvo < 0.17 (layout antigo + state-format) rodava a pré-condição `validate --strict` no alvo não movido ⇒ rc 3 falso; (B) o mover renomeia `reviewer`→`revisor` no roster e os eventos (append-only) guardam `"by":"reviewer"` ⇒ reviews antigas deixavam de contar ("ACCEPTED sem reviews", qualquer alvo com task aceita, inclusive 0.18); (C) itens presos não listados no plano/apply de alvo antigo.
- Executores (Claude Code · general-purpose · opus), um só para 09+12 (arquivos das duas listas): ciclo 1 (pré-condição sobre `_simulate_rename`; `stuck_items` na simulação; `hcore.agente_atual`/`gate_agents_atuais` pela tabela `agentes` de nomes.json5, usados em engine/views/autonomy); ciclo 2 (tradução só quando o roster NÃO declara o nome antigo; auto.py `pick_gate`/`g_final_review_pass`); ciclo 3 (upgrade recusa roster com `reviewer`+`revisor` no plano e no apply, rc 3, nada escrito — `agente_conflito`/`plan["recusa"]`, cli.py; motor não traduz com o nome novo duplicado); ciclo de texto (docstring do upgrade: backup em `.swarm/trabalho/copias/upgrade-<de>-<para>/` + a recusa nova; docs/06 regerado; docs/09 — este pela 14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): c1 CHANGES (BLOQUEANTE: dois gates distintos `reviewer`/`revisor` viravam um ⇒ FAIL virava PASS); c2 CHANGES (BLOQUEANTE: o upgrade renomeava com `revisor` já no roster ⇒ duplicata ⇒ aceite com FAIL pendente); c3 APPROVED, MATRIZ CA-12/CA-14 PASS nos 2 Pythons. Pareceres em local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-reab*.txt.
- Testes novos: upgrade `TestReaberturaAlvoReal` a–e (alvos git REAIS 0.10.1 `97a1718` e 0.18.0 `4a69380`, FALHA se o archive faltar; estado inválido recusa sem escrever; itens presos listados; roster `reviewer`+`revisor` recusa); motor `TestAgenteHistorico` (6), `TestRosterReviewerERevisorDistintos` (6), `TestRosterDuplicadoNaoTraduz` (3).
- Régua (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-reab.txt + rodada final doctests/upgrade): harness 726 (skip 16), upgrade 115 (skip 7, pré-existentes), stage 54, emit 132, doctests 26 (skip 1 no 3.9, pré-existente) — VERDE nos 2 Pythons. Nenhum `def` removido; privacidade 0; eventos nunca reescritos.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) a detecção do conflito no upgrade é por regex sobre o texto do roster: nome com escape (`"revisor"`) ou comentário entre chave e valor escapa e o upgrade renomeia para duplicata — NÃO vira permissão (a camada do motor recusa o aceite), mas o roster sai duplicado até o `team approve` (o VERIFY do upgrade não roda `team validate`); (2) default `team=None` em `agente_atual`/engine = tradução incondicional: todos os chamadores de produção passam `ctx.team` (conferido pelo revisor), um chamador futuro que esqueça volta ao comportamento do ciclo 1; (3) docstring do upgrade ainda diz "grava … no run.json5" (hoje `projeto/execucao.json5`).

### Reabertura D-85 (QA 15, 2026-12-03/04) — DONE/PASS
- Motivo: decisão do founder D-85 — `emit`/`harness install` num alvo com `.swarm/` no layout antigo (sem upgrade) ou `.specialists/` legado recusam sem escrever (exit 3) apontando `cs.py upgrade` (antes: mensagem enganosa "team.json5 ausente" / motor novo cego ao estado antigo). Mais, nesta task: correção do `scripts/memory/mem.py:490` (11: NameError `root` em Index.ensure, achado pelo oráculo iter21).
- Executores (Claude Code · general-purpose · opus): ciclo 1 (detector `cslib/zonas.py` `entradas_antigas`/`achados_layout_antigo`/`layout_antigo`/`mensagem_layout_antigo`, derivado do mapa `pastas`, mesma regra de `upgrade/core.py` `_entradas_antigas`; recusa em install.py (`LayoutAntigoRefused`, antes do gitignore, também no dry-run) e emit/cli.py); ciclo 2 (porteiro ÚNICO `_layout_gate` em scripts/cs.py para todo subcomando exceto `upgrade`; upgrade nunca diz "nada a fazer" com layout antigo — `_com_mover_se_layout_antigo`; resíduo `.specialists` ao lado das zonas: recusa manda remover à mão; "nada escrito" confere arquivos E diretórios); docs/06 regerado (14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): ciclo 1 CHANGES (F1 `--replace-harness` apagava `.swarm/knowledge` antes de recusar; F2 `init` criava execucao.json5 e o upgrade dizia "nada a fazer" — beco; F3 `scan`; F4 resíduo legado; F5 sha sem diretórios); ciclo 2 APPROVED — 14 subcomandos recusam INTACTOS num alvo 0.18.0 real, sem falso positivo no alvo migrado, upgrade com versão igual = upgrade normal. mem.py: revisor sonnet APPROVED. Pareceres: local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-d85*.txt; local/tech-lead/iter31/11-TASK-SCRIPTS-ZONAS/ (mem.py).
- Régua completa (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-d85b.txt), VERDE e igual nos 2 Pythons: harness 739 (skip 16), upgrade 117 (skip 7), emit 138, cslib 34, stage 54, team 62, memory 95, scan 90 (skip 1), doctests 26 (skip 1 no 3.9), facts 6, interview 8, panel 12, probes 79, sanitize 8, verify 18. Nenhum `def` removido; privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) `python3 scripts/harness/cli.py selftest` chamado direto (fora do `cs.py`, só citado na docstring do arquivo) escreve `trabalho/estado/selftest.json` num alvo antigo — sem beco; (2) com resíduo `.specialists`, o selftest diz "rode cs.py upgrade" e o porteiro diz "remova à mão" (pré-existente na mensagem do selftest); (3) com BLOQUEIO (run.json5 × execucao.json5), o plano do upgrade ainda imprime "próximo: --apply" e não diz qual manter; (4) `.specialists` artificial numa versão sem rename-dir fica sem saída (alvo que nenhuma versão real produz); (5) rótulo da recusa do porteiro omite o subcomando ("cs.py stage recusado"); (6) testes do mem.py não provam o lado "nem mais largo" do critério e o ramo `startswith` é redundante (revisor).

### Reabertura (QA 15, upgrade real, 2026-12-04) — DONE/PASS
- Motivo: no upgrade REAL 0.18.0 → 0.19.0 (local/tech-lead/iter31/15-TASK-QA-FASE2/upgrade-real/), o `.swarm/.gitignore` interno (árvore aprovada D-66: ignora `trabalho/temporario/`, `trabalho/copias/`, índice da memória) ficava com as entradas antigas (`tmp/`, `memory/index/`, `backups/`) ⇒ o backup do upgrade (98 arquivos) entrava no `git add -A` do usuário. REGRESSÃO (na 0.18.0 `backups/` era ignorado); reproduzida por `repro-sanitize.sh`.
- Executor (Claude Code · general-purpose · opus, ciclo de reabertura): `scripts/upgrade/core.py` — `_sanitize`, `gitignore_zonas` (troca só a linha cuja tradução pelo mapa `pastas` cai em `sanitize.core.GITIGNORE_ENTRIES`; resto byte a byte, ordem, CRLF, surrogateescape), `gitignore_linhas` (linha no plano), `aplica_gitignore_zonas` (cria com o cabeçalho do sanitize se ausente; escrita atômica guardada; idempotente; link/pasta pulados com aviso); chamado em `do_mover` (também no "nada a mover") e no `build_plan`. Testes: `TestGitignoreInternoUnidade` (3) e `TestGitignoreInternoAlvoReal` (4: sanitizado + linha da Ana; sem .gitignore; plano sem escrita; falha de verificação restaura o antigo), alvo REAL 0.18.0 por git archive (falha sem o archive). RED: 4 falhas com as chamadas removidas.
- Conferência do tech-lead: escopo (snapshot) = core.py + test_iter31_upgrade.py; nenhum `def` removido; privacidade 0; revisor sem escrita (snapshot vazio).
- Régua seletiva (regua-gitignore/resumo.txt), 2 Pythons: upgrade 124 (skip 7), sanitize 8, cslib 34 — VERDE. Oráculos contra a cópia, 2 Pythons: iter19 39, iter20 24, iter23 41, iter25 21, iter26 51, iter27 84, iter28 48, iter29 62, iter30 35, iter31 82 — todos OK. Repro: copias NÃO ignoradas 98 → 0.
- Revisão isolada (Claude Code · general-purpose · sonnet, instância nova): APPROVED, CA-a..CA-f PASS (local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-gitignore.txt).
- Ressalvas (MENOR): (1) linha sem barra `tmp`/`backups` vira a forma ancorada com barra (formato do sanitize); (2) negação `!tmp/x` não é traduzida (letra morta, não ignora a mais); (3) com `**/__pycache__` o upgrade acrescenta `__pycache__/` duplicado (inofensivo); (4) restauração após falha devolve o `.gitignore` antigo, que não ignora o backup (comportamento pedido). Pré-existente (candidato ao BACKLOG, não adicionado): install sem sanitize não cria o `.gitignore` interno (alvo novo só o ganha no sanitize do pipeline).

### Handoff 13-TASK-EMIT-ZONAS
**Veredito: DONE/PASS** (CA-10 e parte da emissão de CA-09). Executores: ciclo 1 sonnet; ciclo 2 curto opus.
- Arquivos (snapshot; 18 + 2, todos nos permitidos): emit/{common,platforms,apply,cli,validate,render,team,knowledge,maps}.py, assets/templates/core-block.md, fixture e 6 testes antigos só com caminhos, test_iter31_emit_zonas.py (27, novo).
- Desenho: fonte única em `.swarm/fonte/{agentes,skills,regras}` (gerada, validate acusa edição); contexto em `.swarm/projeto/contexto/<dir>.md`; manifesto em `regeneracao/manifesto-emit.json5`, backups/conflitos em `regeneracao/emit/`; default de plataformas por `projeto/execucao.json5`; **`emit --platforms X` PODA as outras e não registra a escolha** (comportamento novo, do CA-10). Templates seguem no layout canônico e `canon()` os converte pelo mapa na emissão (task 14 precisa saber).
- Revisão isolada (sonnet): APPROVED; MENOR·REGRESSÃO·CONFIRMADO: `canon()` sem âncora reescrevia `.swarm/` aninhada (monorepo) → corrigido no ciclo 2 (lookbehind); MENOR·SUSPEITA: `_rmdir_if_empty` sobe até `.swarm` (só pastas vazias; sem perda de dado). Revisão curta: APPROVED — 23 entradas; emissão do fixture com regex antigo × novo: 166 arquivos sha256 iguais.
- Régua da task: emit 132, team 62 nos 2 Pythons; TestCA10 3/3; TestCA09 nada_do_harness_dentro_do_produto e controle_produto_intacto PASS.
- Vermelhos de TRANSIÇÃO na régua da cópia (`local/tech-lead/iter31/regua-fase2-g2.txt`, 27 PASS / 7 FAIL, iguais nos 2 Pythons), todos com causa traçada por revisor e dono declarado — NÃO são regressão aceita, fecham na task dona: harness 4 (selftest "MANIFEST.json5 ausente": o instalador grava em `.swarm/harness` — 10); stage 2 (G6 pelo mesmo MANIFEST — 10; `references/stages.json5` cita `.swarm/tmp/exam` — 14); upgrade 2F/3E e contagem 82→75 (o setUpClass de TestStateFormatUpgrade quebra: o upgrade ainda lê `.swarm/run.json5`/`events.jsonl` — 12); doctests 1 só no python3 (`docs/06` regerar — 14). Oráculo: os testes de CA-09/12/13/15 que medem a árvore instalada/migrada ficam NOT_RUN(dependência) até 10/12.

### Reabertura D-85 (QA 15, 2026-12-03/04) — DONE/PASS
- Motivo: decisão do founder D-85 — `emit`/`harness install` num alvo com `.swarm/` no layout antigo (sem upgrade) ou `.specialists/` legado recusam sem escrever (exit 3) apontando `cs.py upgrade` (antes: mensagem enganosa "team.json5 ausente" / motor novo cego ao estado antigo). Mais, nesta task: correção do `scripts/memory/mem.py:490` (11: NameError `root` em Index.ensure, achado pelo oráculo iter21).
- Executores (Claude Code · general-purpose · opus): ciclo 1 (detector `cslib/zonas.py` `entradas_antigas`/`achados_layout_antigo`/`layout_antigo`/`mensagem_layout_antigo`, derivado do mapa `pastas`, mesma regra de `upgrade/core.py` `_entradas_antigas`; recusa em install.py (`LayoutAntigoRefused`, antes do gitignore, também no dry-run) e emit/cli.py); ciclo 2 (porteiro ÚNICO `_layout_gate` em scripts/cs.py para todo subcomando exceto `upgrade`; upgrade nunca diz "nada a fazer" com layout antigo — `_com_mover_se_layout_antigo`; resíduo `.specialists` ao lado das zonas: recusa manda remover à mão; "nada escrito" confere arquivos E diretórios); docs/06 regerado (14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): ciclo 1 CHANGES (F1 `--replace-harness` apagava `.swarm/knowledge` antes de recusar; F2 `init` criava execucao.json5 e o upgrade dizia "nada a fazer" — beco; F3 `scan`; F4 resíduo legado; F5 sha sem diretórios); ciclo 2 APPROVED — 14 subcomandos recusam INTACTOS num alvo 0.18.0 real, sem falso positivo no alvo migrado, upgrade com versão igual = upgrade normal. mem.py: revisor sonnet APPROVED. Pareceres: local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-d85*.txt; local/tech-lead/iter31/11-TASK-SCRIPTS-ZONAS/ (mem.py).
- Régua completa (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-d85b.txt), VERDE e igual nos 2 Pythons: harness 739 (skip 16), upgrade 117 (skip 7), emit 138, cslib 34, stage 54, team 62, memory 95, scan 90 (skip 1), doctests 26 (skip 1 no 3.9), facts 6, interview 8, panel 12, probes 79, sanitize 8, verify 18. Nenhum `def` removido; privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) `python3 scripts/harness/cli.py selftest` chamado direto (fora do `cs.py`, só citado na docstring do arquivo) escreve `trabalho/estado/selftest.json` num alvo antigo — sem beco; (2) com resíduo `.specialists`, o selftest diz "rode cs.py upgrade" e o porteiro diz "remova à mão" (pré-existente na mensagem do selftest); (3) com BLOQUEIO (run.json5 × execucao.json5), o plano do upgrade ainda imprime "próximo: --apply" e não diz qual manter; (4) `.specialists` artificial numa versão sem rename-dir fica sem saída (alvo que nenhuma versão real produz); (5) rótulo da recusa do porteiro omite o subcomando ("cs.py stage recusado"); (6) testes do mem.py não provam o lado "nem mais largo" do critério e o ramo `startswith` é redundante (revisor).

### Handoff 14-TASK-DOCS-VERSAO
**Veredito: DONE/PASS** (CA-08, CA-16). Executores (Claude Code · general-purpose): ciclo 1 sonnet (VERSION 0.19.0, entrada `to: "0.19.0"` com `mover-para-zonas`/`harness`/`emit`, `## Migração 0.19.0` com as tabelas en→pt geradas de `nomes.json5`, docs/references nas zonas, `stages.json5` em `trabalho/temporario/exam`, cenários de eval, docs/06 regenerado; BLOCKED por 1 teste do CA-08 que dependia de `scripts/emit/guide.py`); ciclo 2 opus (D-84: `canon()` na tabela de skills do guia + `cs.py skills-guide --write`; ajuda de `--replace-harness` → `.swarm/trabalho/copias/harness-anterior/`; docs/06 regenerado com o `--dry-run` do upgrade); ciclo 3 opus (só texto: 4 MENORES do revisor).
- Arquivos (41 no total, todos nos permitidos; lista em local/tech-lead/iter31/14-TASK-DOCS-VERSAO/tocados-14.txt + os 4 do ciclo 3): VERSION, references/{migrations,stages,prompts}.json5, references/{ARCHITECTURE,harness,platforms,probes,team-schema}.md, SKILL.md, MODO-DE-USO.md, README.md, docs/01–11, docs/README.md, docs/exemplos/walkthrough-py-billing.md, docs/fases/00–06, scripts/doctests/{gerar_referencia_cli.py,tests/test_commands_parse.py}, evals/harness_scenarios.json, scripts/emit/guide.py, scripts/cs.py. Entradas antigas do catálogo byte a byte iguais ao HEAD; docs/09 antigo só com acréscimo (e a linha da ordem canônica, igual a `ORDER` de core.py).
- Revisão isolada (sonnet, instância nova, sem escrita — snapshot vazio): APPROVED, matriz CA-08/CA-16 PASS nos 2 Pythons; instalou o produto num alvo git em $TMPDIR e conferiu a árvore contra docs/02 §1 e o LEIA-ME. 5 MENORES: 1–4 corrigidos no ciclo 3 (walkthrough híbrido `motor/comandos/cs-session`, textos de cenários com nomes en, docs/09 sem backup/recusa, docs/fases/01-init meio convertido); 5 aceito como ressalva. Parecer em local/tech-lead/iter31/14-TASK-DOCS-VERSAO/revisao-c2.txt.
- Régua (regua-c2.txt, regua-c3.txt): oráculo TestCA16+TestCA08 10/10 OK; doctests 26 OK (skip=1 pré-existente no /usr/bin/python3: --check só em ≥3.10); emit 132 OK; stage 54 OK; evals 10 OK — nos 2 Pythons; `skills-guide --check` ok; `gerar_referencia_cli.py --check` em dia. 0 `def` removido (guide.py 11=11, cs.py 9=9); privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) docstring de `scripts/upgrade/cli.py:4` (arquivo da 12) vira o `--help` e o docs/06:1111 com `.swarm/backups/upgrade-<de>-<para>/` — trocar na 15 com aprovação do founder; (2) `references/migrations.json5` l.17/20: comentário de cabeçalho dos kinds reescrito `cs-state migrate`→`cs-estado migrar` (nenhuma entrada mudou; o motor aceita os dois); (3) diagramas ASCII em docs/fases e docs/README mantêm nomes lógicos antigos (converter desalinharia); (4) `references/premissas.json5` (fora da lista) cita `.swarm/probes/bank.json5` como evidência histórica; (5) cenários de `harness_scenarios.json` validados como JSON e pela suíte evals, não executados por `check_run`.
- Custo: 3 executores + 1 revisor registrados em custo.jsonl.

### Reabertura (QA 15, 2026-12-03) — DONE/PASS
- Motivo ([REJECT] da QA): `docs/06` divergia do `--help` real depois que a reabertura da 11 corrigiu as ajudas (a régua seletiva da 11 não selecionou doctests — o mapa do e2e.py é por caminho), e `docs/09` não descrevia a recusa nova do upgrade (roster com `reviewer`+`revisor`, MENOR do revisor da reabertura 09/12).
- Executor (Claude Code · general-purpose · opus), ciclo 4, só texto: `docs/09` seção `## Migração 0.19.0` (+2 frases da recusa, conferidas em core.py `agente_conflito`/`plan["recusa"]` e cli.py), `docs/06` regerado por `gerar_referencia_cli.py --write` (inclui a docstring nova do upgrade, que é da 12). Snapshot: só esses arquivos + `scripts/upgrade/cli.py` (12).
- Conferência do tech-lead (sem segundo revisor: ciclo de texto gerado): `--check` em dia; doctests 26 OK nos 2 Pythons (skip 1 pré-existente no 3.9); upgrade 115 OK; `grep backups/upgrade` sem ocorrência; privacidade 0.

### Reabertura D-85 (QA 15, 2026-12-03/04) — DONE/PASS
- Motivo: decisão do founder D-85 — `emit`/`harness install` num alvo com `.swarm/` no layout antigo (sem upgrade) ou `.specialists/` legado recusam sem escrever (exit 3) apontando `cs.py upgrade` (antes: mensagem enganosa "team.json5 ausente" / motor novo cego ao estado antigo). Mais, nesta task: correção do `scripts/memory/mem.py:490` (11: NameError `root` em Index.ensure, achado pelo oráculo iter21).
- Executores (Claude Code · general-purpose · opus): ciclo 1 (detector `cslib/zonas.py` `entradas_antigas`/`achados_layout_antigo`/`layout_antigo`/`mensagem_layout_antigo`, derivado do mapa `pastas`, mesma regra de `upgrade/core.py` `_entradas_antigas`; recusa em install.py (`LayoutAntigoRefused`, antes do gitignore, também no dry-run) e emit/cli.py); ciclo 2 (porteiro ÚNICO `_layout_gate` em scripts/cs.py para todo subcomando exceto `upgrade`; upgrade nunca diz "nada a fazer" com layout antigo — `_com_mover_se_layout_antigo`; resíduo `.specialists` ao lado das zonas: recusa manda remover à mão; "nada escrito" confere arquivos E diretórios); docs/06 regerado (14).
- Revisões isoladas (opus, instância nova a cada ciclo, snapshot sem escrita): ciclo 1 CHANGES (F1 `--replace-harness` apagava `.swarm/knowledge` antes de recusar; F2 `init` criava execucao.json5 e o upgrade dizia "nada a fazer" — beco; F3 `scan`; F4 resíduo legado; F5 sha sem diretórios); ciclo 2 APPROVED — 14 subcomandos recusam INTACTOS num alvo 0.18.0 real, sem falso positivo no alvo migrado, upgrade com versão igual = upgrade normal. mem.py: revisor sonnet APPROVED. Pareceres: local/tech-lead/iter31/15-TASK-QA-FASE2/revisao-d85*.txt; local/tech-lead/iter31/11-TASK-SCRIPTS-ZONAS/ (mem.py).
- Régua completa (local/tech-lead/iter31/15-TASK-QA-FASE2/regua-d85b.txt), VERDE e igual nos 2 Pythons: harness 739 (skip 16), upgrade 117 (skip 7), emit 138, cslib 34, stage 54, team 62, memory 95, scan 90 (skip 1), doctests 26 (skip 1 no 3.9), facts 6, interview 8, panel 12, probes 79, sanitize 8, verify 18. Nenhum `def` removido; privacidade 0.
- Ressalvas / candidatos ao BACKLOG (não adicionados): (1) `python3 scripts/harness/cli.py selftest` chamado direto (fora do `cs.py`, só citado na docstring do arquivo) escreve `trabalho/estado/selftest.json` num alvo antigo — sem beco; (2) com resíduo `.specialists`, o selftest diz "rode cs.py upgrade" e o porteiro diz "remova à mão" (pré-existente na mensagem do selftest); (3) com BLOQUEIO (run.json5 × execucao.json5), o plano do upgrade ainda imprime "próximo: --apply" e não diz qual manter; (4) `.specialists` artificial numa versão sem rename-dir fica sem saída (alvo que nenhuma versão real produz); (5) rótulo da recusa do porteiro omite o subcomando ("cs.py stage recusado"); (6) testes do mem.py não provam o lado "nem mais largo" do critério e o ramo `startswith` é redundante (revisor).

### Handoff 15-TASK-QA-FASE2
**Veredito: ACCEPT** (CA-01..CA-17). Quem mediu: o tech-lead (Claude Code, opus), como a task manda (portão sob o
tech-lead com `caffeinate -i`, nunca em subagente — B-70). Medição por script, não parecer: não houve QA independente.

### 1. Rodadas da QA e reaberturas (o que esta QA achou; ninguém corrigiu código aqui)
- 1ª medição dos oráculos com os caminhos das zonas: achados que reabriram tasks donas, cada uma pelo ciclo A–F com
  executor, régua e revisor isolados (Handoffs "### Reabertura … (QA 15 …)" nas tasks):
  - 09, 11, 12, 14 (2026-12-03): caminhos quebrados pela conversão em mensagens (`cards.py`, `stage/cli.py`), ajudas
    com nome lógico antigo, docs/06 × `--help`, docs/09 sem a recusa nova do upgrade.
  - 11 (`mem.py:490` NameError — `Index.ensure` usava `root`), 10 e 13 (D-85: `emit`/`harness install` em alvo no
    layout antigo recusam com exit 3, nada escrito, apontando `cs.py upgrade`), 12 (layout antigo com versão igual
    propõe `mover-para-zonas` em vez de "nada a fazer"), 14 (regerar docs/06).
  - 12 (2026-12-04, upgrade real): **regressão** — o `.swarm/.gitignore` interno não acompanhava as zonas ⇒ o backup
    do próprio upgrade (`trabalho/copias/`, ~100 arquivos) entrava no `git add -A` do usuário. Corrigido no upgrade
    (`gitignore_zonas`/`aplica_gitignore_zonas`), revisor APPROVED; reprodução 98 → 0 não ignorados.
- Mudanças oficiais da fase 2 (subtask 1): 16 patches `NN-iter31-zonas.patch` + PORQUE (iter10, 13, 15, 16, 18–29;
  iter30 sem patch), consolidado `local/tech-lead/iter31/mudancas-oficiais-fase2/TODOS-iter31-zonas.patch` (2471
  linhas), mostrado ao founder → "aprovo, segue" (**D-86**). Nenhum `def test_` removido, nenhuma asserção a menos
  (iter19 183→184, iter20 66→74), nenhum skip novo. Os 12 com ledger (iter18–29) recongelados por
  `campanha.py mudanca-oficial`; iter10/13/15/16 sem ledger ficam com patch + PORQUE + D-86 (D-78 item 4).

### 2. Portão (subtask 2) — `local/portao-iter31/portao.out`
`portão iter31 · 2026-12-04 11:17 -03 · HEAD 520c8bb · src local/work/iter31/codebase-specialists · 285 arquivo(s)`
→ **`RESULTADO: VERDE` + `FIM`**; 0 FAIL, 0 `REMOVIDA`. Rodou depois da última correção (core.py 10:37, teste 10:36;
nenhum arquivo da cópia mais novo que o portao.out). Lista: diff de produto da cópia × HEAD (248) + 37 removidos.
Python 3.13.3 e 3.9.6 iguais: harness 739 (skip 16), harness-dev 76, cslib 34, doctests 26 (skip 1 só no 3.9),
emit 138, facts 6, interview 8, memory 95, panel 12, probes 79, sanitize 8, scan 90 (skip 1), stage 54, team 62,
upgrade 124 (skip 7), verify 18, evals 10. Skips só os de sempre. Oráculos antigos, todos OK nos 2: iter13 20,
iter16 48, iter18 38, iter19 39, iter20 24, iter21 64, iter22 9, iter23 41, iter24 22, iter25 21, iter26 51,
iter27 84, iter28 48, iter29 62, iter30 35.
`ac.py --work campanhas/iter31 oracle verify` → "oráculo intacto" (rc 0).

### 3. D-35 (fora do portão; `local/tech-lead/iter31/15-TASK-QA-FASE2/mede-d35.sh` → `medicao-d35/`)
Cópia final com os oráculos de `campanhas/` × `git archive HEAD` com o oráculo do HEAD, nos 2 Pythons:
- iter10 `test_estado_arvore`: cópia 69, 20 F + 1 E, skip 1 = HEAD 69, 20 F + 1 E, skip 1; comparação teste a teste
  (`comm -23` dos FAIL/ERROR cópia × HEAD) vazia nos 2 Pythons ⇒ 0 falha nova. `test_upgrade_u1_u2`: 0 rodados,
  skip 3 nos dois lados.
- iter15: cópia **28/28 OK** nos 2. O HEAD tem 4 falhas próprias (MODO-DE-USO do HEAD defasado do código do HEAD em
  `/correct` e `/plan-sprint`; `allowed-tools` de `correct` mudou depois do iter15) — pré-existentes, não da iter31.

### 4. Upgrade real 0.18.0 → 0.19.0 (`local/tech-lead/iter31/15-TASK-QA-FASE2/upgrade-real/RESUMO.md`)
Alvo gerado pela skill 0.18.0 REAL (`git archive 4a69380`): `.gitignore` .NET, Makefile da Ana com alvos próprios,
`--git-hook`, task US ACCEPTED revisada por `reviewer`, 3 commits pelo hook. Resultado (`sobe2.log`, depois da
correção): porteiros no layout antigo rc 3 ×3 sem escrita; `upgrade --apply` sem `--include-emitted` rc 3 sem
escrita; com a flag rc 0 + selftest/validate --strict/emit validate ok; só zonas; `eventos.jsonl` com o mesmo sha do
`events.jsonl` (0b4f3a180fdc); `time.json5` muda só `reviewer`→`revisor`; Makefile da Ana intacto com
`include .swarm/motor/atalhos.mk`; `.gitignore` .NET intacto; pre-commit novo deixa commitar; task antiga legível
(`cs-estado validar` rc 0); `.swarm/.gitignore` interno com as 4 entradas das zonas e 0 arquivo do backup rastreado;
2º upgrade "nada a fazer"; `install`/`emit --dry-run` e `stage status` rc 0. Alvo sanitizado na 0.18.0
(`repro-sanitize.sh`): cópias não ignoradas 0, ignoradas 104. Ganho: na 0.18.0 o `bin/` .NET escondia `.swarm/bin/`;
agora `motor/comandos/` tem 6 rastreados. `make help` falha porque virou `make ajuda` (mapa §4, docs/09); `make ajuda`
e `make rodar-autoteste` rc 0.

### 5. Matriz CA a CA (oráculo `campanhas/iter31/oraculo/test_iter31.py`, no portão, 2 Pythons)
| CA | Classe | Python 3.13.3 | Python 3.9.6 | Veredito |
|---|---|---|---|---|
| CA-01 skills com nome pt | TestCA01 | 6/6 OK | 6/6 OK | PASS |
| CA-02 ato humano só pelo terminal (B-100) | TestCA02 | 4/4 OK | 4/4 OK | PASS |
| CA-03 comandos, subcomandos e flags pt | TestCA03 | 5/5 OK | 5/5 OK | PASS |
| CA-04 guard reconhece os dois nomes | TestCA04 | 3/3 OK | 3/3 OK | PASS |
| CA-05 config do git que executa recusada (B-97) | TestCA05 | 4/4 OK | 4/4 OK | PASS |
| CA-06 textos do motor e emitidos em pt | TestCA06 | 5/5 OK | 5/5 OK | PASS |
| CA-07 instalação da fase 1 | TestCA07 | 6/6 OK | 6/6 OK | PASS |
| CA-08 documentação coerente (B-101) | TestCA08 | 4/4 OK | 4/4 OK | PASS |
| CA-09 alvo novo organizado | TestCA09 | 5/5 OK | 5/5 OK | PASS |
| CA-10 só as plataformas em uso, fonte única | TestCA10 | 3/3 OK | 3/3 OK | PASS |
| CA-11 `.gitignore` não esconde o harness | TestCA11 | 6/6 OK | 6/6 OK | PASS |
| CA-12 proteções nas zonas novas | TestCA12 | 4/4 OK | 4/4 OK | PASS |
| CA-13 comandos e hooks acham a raiz | TestCA13 | 4/4 OK | 4/4 OK | PASS |
| CA-14 alvos existentes migram | TestCA14 | 10/10 OK | 10/10 OK | PASS (+ upgrade real, §4) |
| CA-15 fatos e memória nas zonas | TestCA15 | 4/4 OK | 4/4 OK | PASS |
| CA-16 a versão chega aos alvos | TestCA16 | 6/6 OK | 6/6 OK | PASS |
| CA-17 hardlink não fura a proteção (B-103) | TestCA17 | 3/3 OK | 3/3 OK | PASS |

### 6. Limites e ressalvas (declarados como são)
- O upgrade real é UM alvo (fixture py-billing + .NET `.gitignore` + Makefile), não uma cobaia de uso real.
- Os nomes antigos do `make` (`help`, `next`, `selftest`…) não têm alias (a CLI tem) — candidato ao BACKLOG.
- Ressalvas da reabertura do `.gitignore` interno (Handoff da 12): linha sem barra vira a forma ancorada; negação
  `!tmp/x` não é traduzida; `**/__pycache__` ganha um `__pycache__/` duplicado; install sem sanitize não cria o
  `.gitignore` interno (pré-existente) — candidatos ao BACKLOG, não adicionados.
- Custo: despachos desta QA registrados em `custo.jsonl` por `custo.py registrar`; rodadas por SendMessage, quando
  houve, não entram no ledger (subcontagem já declarada nas fases anteriores).

### Handoff 16-TASK-REVIEW
**Veredito: APPROVED** — revisão por instância isolada (Claude Code · general-purpose · model: opus, passado pelo
tech-lead por `tech_lead.py modelo --papel review`), instância nova que nunca executou nada na feature. Não é revisão
humana. Prompt: `local/tech-lead/iter31/16-TASK-REVIEW/prompt-review.txt`. Custo registrado (70 turnos).

**Conferência do tech-lead:** `snap --comparar pre-revisor.json --dir <cópia>` → `mudou: []`. No projeto vivo mudaram
só INDEX, HISTORICO e esta task, pelo `feature.py task marcar` do próprio tech-lead. O retorno tem MATRIZ completa,
VEREDITO coerente e LACUNAS (—).

**Base:** 520c8bb + cópia, 285 arquivos. Por script: 0 `def` removido, privacidade 0, nenhum assert a menos nem skip
novo, escopo dentro do Escopo de escrita. Oráculos íntegros: iter31 e iter18–30 por `oracle verify`; iter10/13/15/16
= HEAD + patches `*iter31*` byte a byte. Diff lido linha a linha: guard, bashscan, nomes, hcore (zonas/config),
`cslib/zonas.py`, `nomes.json5`. Upgrade e install conferidos pelo comportamento em alvos montados no $TMPDIR.

**Matriz:**
- CA-01..CA-17 PASS. O revisor rodou o `test_iter31` 82/82 nos 2 Pythons.
- Fora do oráculo, no mesmo veredito do nome canônico ou recusado como devia:
  - 11 pontes de nome a mais (CA-04) e as portas `git config set/-f/--global/--add`, `--config-env` em token
    separado e `env`/`export GIT_CONFIG_*` (CA-05);
  - `.git/info/exclude` com `motor/` (CA-11) e o config.json5 antigo com entrada da Ana preservada (CA-12);
  - raiz sem CLAUDE_PROJECT_DIR e hook pendurado → selftest rc 1 (CA-13);
  - upgrade real próprio do revisor (CA-14): eventos com sha igual, include reescrito, hook reapontado, lição achada
    pela busca, 2ª execução sem mudança, arquivos da Ana em bin/ e harness/ movidos com aviso;
  - `cp /dev/null`, `tee`, `dd`, `truncate`, Edit e symlink em hardlink (CA-17).
- RNF-01..05 PASS: RNF-03 com a ressalva F4; RNF-05 com a mediana do guard em 0.129 s (0.18) → 0.134 s (0.19).

**Findings — todos PRÉ-EXISTENTES (saem 0 também no guard 0.18.0), confirmados em sandbox; não impedem o aceite:**
- **F1** [BLOQUEANTE] [PRÉ-EXISTENTE] [CONFIRMADO] `scripts/harness/engine/bashscan.py:728`: `_env_problem` só olha
  `GIT_CONFIG_*`.
  - `GIT_EXTERNAL_DIFF='<cmd>' git diff` passa para o subagente e executa.
  - Idem `GIT_PAGER`, e para o principal também `GIT_EDITOR` e `GIT_SSH_COMMAND`.
  - É o equivalente por ambiente das chaves do B-97, mas fora da lista do CA-05.
  - Proposta: a lista única ganha `GIT_EXTERNAL_DIFF`, `GIT_PAGER`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_SSH`,
    `GIT_SSH_COMMAND`, `GIT_ASKPASS`, `GIT_PROXY_COMMAND` e `GIT_EXEC_PATH` (família do B-104).
- **F2** [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `bashscan.py:679-686` (DANGER_KEY_RE): chaves fora da família do B-97
  passam para o principal e executam: `trailer.*.cmd`/`.command`, `interactive.diffFilter`,
  `core.alternateRefsCommand`, `gpg.ssh.defaultKeyCommand`, `sendemail.*cmd` → B-104.
- **F3** [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `bashscan.py:23`: o WRITE_DEST tem `ln` mas não o utilitário POSIX
  `link`.
  - `link <arq> .swarm/trabalho/estado/x.json` e `link <livre> src/…` passam para os dois atores.
  - Depois que o elo existe, o B-103 bloqueia as escritas.
  - O efeito no motor de um arquivo forjado assim é SUSPEITA.
- **F4** [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `scripts/harness/engine/tree.py:25/412/2048`: cabeçalhos gerados
  dentro da `.swarm/` citam `cs-state board | tree` e `cs-session save`. Os nomes antigos seguem aceitos e o CA-06 não
  varre a `.swarm/`.
- Registrado, sem finding:
  - `make -f .swarm/motor/atalhos.mk aceitar-tarefa` passa: limite honesto declarado em `bashscan.py:7`, como na 0.18;
  - um `include specialists.mk` da Ana fora do bloco gerenciado fica e quebra o make depois do upgrade (por
    especificação o resto fica).

**Limites declarados pelo revisor:**
- Não reexecutou as suítes do produto nem os oráculos iter13–30 (vale o portão das 11:17; a cópia não mudou desde
  então).
- Não leu linha a linha o diff de `upgrade/core.py` (1084 linhas) e `install.py` (619); conferiu pelo comportamento.
- D-35 lido do resumo do tech-lead.
- Não mediu o efeito de `GIT_PAGER` sem tty.

**Destino dos findings (decisão do founder; não adicionados ao BACKLOG pelo tech-lead):** candidatos F1/F2 → B-104,
F3 → B-106, F4 → item menor.

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-11-24T22:07:18-0300
- Demanda: "frente português e harness organizado: B-100 + B-99 + B-98 (D-65, D-66, D-67), prioridade máxima"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-11-24T22:08:12-0300
- Produzido: problema enunciado; FEATURE-ID iter31; sem perguntas abertas (D-65/D-66/D-67)
- Aprovação: "ok"
- Sha: f5006e4191466434501440f73973057b270aae172dbb1c1e5ba8acd7f0aee64b
- Próxima: E2 — investigação medida (inventário da frente)

### E2 — REJEITADA 2026-11-24T22:08:56-0300 · motivo: founder (2026-11-24): 'achara alguns bugs no caminho, coloque tudo na sprint a evolucao e os bugs encontrados' — incluir B-97 e B-101 no escopo
- Sha rejeitado: 5a86cb2182f6b9238414b46a56d5faf695678b81ac3b33ee0b2fd1d70aa9135a

### E2 — Investigação medida · CONCLUÍDA 2026-11-24T22:10:14-0300
- Produzido: investigação medida: 454 arquivos; F1–F19 (+2 descartados); inclui B-97 e B-101 (D-68)
- Medido: 454 arquivos no universo; motor cs-state 263; emit .swarm/bin 155; docs .swarm 478; 114 arquivos de teste (26 oráculos); 60/61 âncoras
- Aprovação: "ok"
- Sha: 5cca2361786a668269ab284b72261b878b992b07a0f186027b44efb2c3ca9c00
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-11-24T22:12:49-0300
- Produzido: FEATURE.md com CA-01..CA-16 em duas fases; contrato PASS
- Aprovação: "ok"
- Sha: f4cb70a28234fb7da1b33d216155c79466d12225816480898355307a17ed5695
- Próxima: E4 — decompor em tasks

### E4 — REJEITADA 2026-11-24T22:19:13-0300 · motivo: founder: consultas sem o verbo 'ver' no início (status-da-feature-autonoma, relatorio-da-feature-autonoma, quadro-de-trabalho) — 'para ficar menos amador'
- Sha rejeitado: 817422c477f5270f5f145aed8e9d82121f3ce2e792512cc14b3cfb031a0af8a0

### E4 — REJEITADA 2026-11-24T22:20:24-0300 · motivo: founder: menos formal, sem 'da' — status-feature-autonoma, relatorio-feature-autonoma, status-autonomia
- Sha rejeitado: 1ef304569e8f64a028ebac3402fbff85314c34650ccee17e48e86dd3849102c5

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-11-24T22:21:15-0300
- Produzido: 16 tasks (ORACULO; fase 1: 02-07 + QA 08; fase 2: 09-14 + QA 15; REVIEW 16); G1 harness, G2 scripts, G3 emit/docs; contrato PASS
- Itens aprovados: nomes com preposição mantidos: quadro-de-trabalho, mover-item-do-quadro, seguir-roteiros-do-<agente>
- Aprovação: "ok"
- Sha: 372eddfabdbe7585f66d8aecb3101e301493f30d46f4fa3b47b302e393982158
- Próxima: E5 — abrir a feature (depois do fechamento da iter30)

### E5 — Abertura · CONCLUÍDA 2026-11-24T22:23:17-0300
- Produzido: plano de abertura (abre depois do fechamento da iter30)
- Aprovação: "ok"
- Sha: 0af28c5b525d9c7bff2b7b6c5654d49dcbb71d46fb8d457ce5f728108b1448b1
- Próxima: abrir depois da iter30 → oráculo por agente separado

### Abertura · 2026-11-26T21:42:34-0300
- Campanha: campanhas/iter31
- Tasks: 16 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter31 · etapa do motor: concluida · rodada: 0
- critério de parada: Por fase: oráculo iter31 da fase 100% verde em python3 e /usr/bin/python3; oráculos do portão (iter13, 16, 18–30) verdes depois das mudanças oficiais; iter10/iter15 sem regressão (D-35) depois das mudanças oficiais; suítes do produto e harness-dev verdes; 0 `def` removido; 0 nome/caminho antigo no que é emitido ao alvo (fora a compatibilidade listada). Final: CA-01..CA-17 verdes, VERSION 0.19.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/harness/**, scripts/emit/**, scripts/upgrade/**, scripts/memory/**, scripts/cslib/**, scripts/stage/**, scripts/team/**, scripts/panel/**, scripts/probes/**, scripts/verify/**, scripts/sanitize/**, scripts/scan/**, scripts/facts/**, scripts/interview/**, scripts/doctests/**, scripts/cs.py, assets/**, docs/**, references/**, evals/harness_scenarios.json, SKILL.md, MODO-DE-USO.md, README.md, VERSION

## Oráculo
- `campanhas/iter31/oraculo/ESPEC.md`
- `campanhas/iter31/oraculo/test_iter31.py`
- `campanhas/iter31/oraculo/base.txt`

## Decisões técnicas
- **Tabela única de nomes:** `nomes.json5` é consumida pelo guard, pelo bashscan, pela CLI, pelo emit e pelo upgrade.
  O inglês segue aceito por baixo, sem aparecer na ajuda. Dados gravados (chaves JSON, status, ids, `verified_by`)
  não mudam (D-65/D-67).
- **Mapa único de pastas:** a seção `pastas` de `nomes.json5` é lida por `cslib/zonas.py`, sem tabela paralela de
  caminhos. Dela saem os resolvedores (`cslib/paths`, `facts/store`, `team/common`, hcore), o detector do layout
  antigo e a tradução do `.gitignore` interno no upgrade.
- **Recusa em vez de meio-estado (D-85):** num alvo com a `.swarm/` no layout antigo, `emit` e `harness install`
  recusam com exit 3, sem escrever, e apontam `cs.py upgrade`. O porteiro é único (`_layout_gate` em `cs.py`).
- **Upgrade mais completo:** com layout antigo, o upgrade nunca diz "nada a fazer", mesmo com a versão igual. O
  `.swarm/.gitignore` interno acompanha as zonas e a restauração do backup o devolve.
- **Mudanças oficiais com o founder vendo o diff antes:** fase 1 D-81/D-82 e fase 2 D-86. iter10, 13, 15 e 16 (sem
  ledger) ficam com patch + PORQUE + o registro (D-78 item 4).
- **Empréstimos de escrita entre grupos, em série** (D-83 e D-84): ficam na frente dona no PLANO e declarados na
  DEC-31b.

## Aprendizados
- **O upgrade real pegou o que o oráculo e as suítes não pegavam.** O `.swarm/.gitignore` interno não seguia as zonas,
  então o backup do próprio upgrade (cerca de 100 arquivos) entrava no `git add -A` do usuário. Foi uma regressão
  achada só ao montar um alvo 0.18.0 real (skill do `git archive`, sanitize, hook, Makefile, `.gitignore` .NET).
  Upgrade se prova num alvo da versão anterior, não em fixture.
- **A QA da fase 2 reabriu 6 tasks** (09–14) em três ondas: caminhos quebrados pela conversão em mensagens, NameError
  no `mem.py`, recusa do layout antigo e a regressão do `.gitignore`. Conversão mecânica de caminhos precisa de
  varredura das mensagens e ajudas, não só do código que grava.
- **Diagnóstico inicial errado, corrigido pela medição:** primeiro achei que o problema era "só a promessa do
  LEIA-ME". O sanitize grava o `.gitignore` interno, e uma reprodução isolada (`repro-sanitize.sh`) mostrou o efeito
  real (98 → 0).
- **O fechamento exigiu mais do que o ciclo produziu:**
  - **Diagnóstico e plano da campanha:** DEFEITOS e PLANO só foram escritos no fechamento, a partir da E2 e das
    tasks. A abertura deveria gravá-los.
  - **Lista do portão:** o portão tem de usar a lista da feature (Arquivos permitidos, inclusive os não alterados),
    não só o diff. Um arquivo novo (`cslib/tests/test_zonas.py`) entrou no prompt do executor sem entrar nos
    Arquivos permitidos da task: a permissão dada ao executor precisa ir para a task na mesma hora.
- **Segurança:** oráculo verde não basta. A revisão isolada tentou ~60 portas e escritas por ator e achou 4 furos
  pré-existentes (variáveis de ambiente do git, chaves `trailer.*.cmd`, `link`, cabeçalhos) → B-104, B-106, B-110.
- **Contexto:** a sessão compactou mais de uma vez. O estado no disco (Handoffs, HISTORICO, arquivos em
  `local/tech-lead/`) foi o que permitiu retomar sem perder o fio.

## Arquivos da feature
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/engine/nomes.py`
- `scripts/harness/tests/test_iter31_nomes.py`
- `scripts/harness/engine/attest.py`
- `scripts/harness/engine/auto.py`
- `scripts/harness/engine/autonomy.py`
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/brief.py`
- `scripts/harness/engine/cmds.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/envfail.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/j5.py`
- `scripts/harness/engine/router.py`
- `scripts/harness/engine/selftest.py`
- `scripts/harness/engine/senha.py`
- `scripts/harness/engine/session.py`
- `scripts/harness/engine/state.py`
- `scripts/harness/engine/tree.py`
- `scripts/harness/engine/validate.py`
- `scripts/harness/engine/views.py`
- `scripts/harness/tests/fixture.py`
- `scripts/harness/tests/m5_cenarios.py`
- `scripts/harness/tests/test_atalho_guarda.py`
- `scripts/harness/tests/test_autonomy_install.py`
- `scripts/harness/tests/test_cobertura_maquinas.py`
- `scripts/harness/tests/test_d013_reroute.py`
- `scripts/harness/tests/test_d102_d103_extra.py`
- `scripts/harness/tests/test_d104_extra.py`
- `scripts/harness/tests/test_despacho_e_verify_isolado.py`
- `scripts/harness/tests/test_escalada_saidas.py`
- `scripts/harness/tests/test_faixas_aceite.py`
- `scripts/harness/tests/test_gate_precedence.py`
- `scripts/harness/tests/test_guards.py`
- `scripts/harness/tests/test_install_outside.py`
- `scripts/harness/tests/test_iter18_a_escopo.py`
- `scripts/harness/tests/test_iter18_b_bashscan.py`
- `scripts/harness/tests/test_iter18_b_precommit.py`
- `scripts/harness/tests/test_iter19_estado.py`
- `scripts/harness/tests/test_iter20_atestado.py`
- `scripts/harness/tests/test_iter21_motor.py`
- `scripts/harness/tests/test_iter22_guard.py`
- `scripts/harness/tests/test_iter23_arvore.py`
- `scripts/harness/tests/test_iter24_guard.py`
- `scripts/harness/tests/test_iter25_status.py`
- `scripts/harness/tests/test_iter26_custo.py`
- `scripts/harness/tests/test_iter26_modelo.py`
- `scripts/harness/tests/test_iter26_verify_harness.py`
- `scripts/harness/tests/test_iter27_flags.py`
- `scripts/harness/tests/test_iter27_memoria.py`
- `scripts/harness/tests/test_iter28_dor_story.py`
- `scripts/harness/tests/test_iter28_nivel_legado.py`
- `scripts/harness/tests/test_iter28_plan.py`
- `scripts/harness/tests/test_iter28_rollup.py`
- `scripts/harness/tests/test_iter28_transicoes.py`
- `scripts/harness/tests/test_iter29_sessao.py`
- `scripts/harness/tests/test_iter29_teste_dor.py`
- `scripts/harness/tests/test_ledger_separado.py`
- `scripts/harness/tests/test_legacy_hierarquia.py`
- `scripts/harness/tests/test_machines.py`
- `scripts/harness/tests/test_maquinas_vivacidade.py`
- `scripts/harness/tests/test_router_session.py`
- `scripts/harness/tests/test_swarm_dir.py`
- `scripts/harness/tests/test_trabalho_na_arvore.py`
- `scripts/harness/tests/test_workflow_e2e.py`
- `scripts/harness/tests/test_iter31_guard_nomes.py`
- `scripts/harness/tests/test_iter30_git.py`
- `scripts/harness/cli.py`
- `scripts/harness/install.py`
- `scripts/harness/machines.json5`
- `scripts/harness/replace.py`
- `scripts/harness/routing.json5`
- `scripts/harness/templates/bin/cs-auto`
- `scripts/harness/templates/bin/cs-mem`
- `scripts/harness/templates/bin/cs-precommit`
- `scripts/harness/templates/bin/cs-route`
- `scripts/harness/templates/bin/cs-session`
- `scripts/harness/templates/bin/cs-state`
- `scripts/harness/templates/cs-guard.sh`
- `scripts/harness/templates/bin/cs-estado`
- `scripts/harness/templates/bin/cs-memoria`
- `scripts/harness/templates/bin/cs-sessao`
- `scripts/harness/templates/bin/cs-rota`
- `scripts/harness/templates/bin/cs-autonomo`
- `scripts/harness/templates/bin/cs-pre-commit`
- `scripts/harness/templates/cs-guarda.sh`
- `scripts/harness/tests/test_iter31_instalador.py`
- `scripts/memory/cli.py`
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter21_ciclo2.py`
- `scripts/memory/tests/test_iter21_memoria.py`
- `scripts/memory/tests/test_iter21_r1.py`
- `scripts/memory/tests/test_iter29_consolidate.py`
- `scripts/memory/tests/test_iter29_licoes.py`
- `scripts/memory/tests/test_iter3_gaps.py`
- `scripts/memory/tests/test_mem.py`
- `scripts/memory/tests/test_s5_layer.py`
- `scripts/stage/__init__.py`
- `scripts/stage/cli.py`
- `scripts/stage/engine.py`
- `scripts/stage/tests/__init__.py`
- `scripts/stage/tests/test_check_audit.py`
- `scripts/stage/tests/test_check_bins.py`
- `scripts/stage/tests/test_iter3_stage.py`
- `scripts/stage/tests/test_iter4_stages.py`
- `scripts/stage/tests/test_platforms_default.py`
- `scripts/stage/tests/test_skill_version.py`
- `scripts/stage/tests/test_stage.py`
- `scripts/team/__init__.py`
- `scripts/team/_shared_tmp/__init__.py`
- `scripts/team/_shared_tmp/cardtext.py`
- `scripts/team/_shared_tmp/common.py`
- `scripts/team/_shared_tmp/factsio.py`
- `scripts/team/_shared_tmp/json5mini.py`
- `scripts/team/cards.py`
- `scripts/team/cli.py`
- `scripts/team/derive.py`
- `scripts/team/maps.py`
- `scripts/team/roster.py`
- `scripts/team/tests/__init__.py`
- `scripts/team/tests/synth.py`
- `scripts/team/tests/test_cards.py`
- `scripts/team/tests/test_derive_iter1.py`
- `scripts/team/tests/test_iter3_core.py`
- `scripts/team/tests/test_iter3_team.py`
- `scripts/team/tests/test_iter4_team.py`
- `scripts/team/tests/test_iter5_existence_fix.py`
- `scripts/team/tests/test_maps_emit.py`
- `scripts/team/tests/test_roster_core.py`
- `scripts/team/tests/test_team.py`
- `scripts/team/validate.py`
- `scripts/panel/__init__.py`
- `scripts/panel/cli.py`
- `scripts/panel/core.py`
- `scripts/panel/tests/__init__.py`
- `scripts/panel/tests/helpers.py`
- `scripts/panel/tests/test_iter4_record.py`
- `scripts/panel/tests/test_panel.py`
- `scripts/panel/tests/test_panel_iter1.py`
- `scripts/probes/__init__.py`
- `scripts/probes/anticola.py`
- `scripts/probes/antitemplate.py`
- `scripts/probes/cli.py`
- `scripts/probes/exam.py`
- `scripts/probes/existence.py`
- `scripts/probes/final.py`
- `scripts/probes/generate.py`
- `scripts/probes/memory_recall.py`
- `scripts/probes/tests/__init__.py`
- `scripts/probes/tests/test_antitemplate_default.py`
- `scripts/probes/tests/test_exam_pack_card_hash.py`
- `scripts/probes/tests/test_existence_iter1.py`
- `scripts/probes/tests/test_final.py`
- `scripts/probes/tests/test_iter3_refine.py`
- `scripts/probes/tests/test_iter3_scoring.py`
- `scripts/probes/tests/test_iter4.py`
- `scripts/probes/tests/test_iter5_exam_card_hash.py`
- `scripts/probes/tests/test_iter5_existence_feedback.py`
- `scripts/probes/tests/test_iter6_cobaia_dotnet.py`
- `scripts/probes/tests/test_probes.py`
- `scripts/probes/tests/test_probes_iter1.py`
- `scripts/probes/tests/test_refs.py`
- `scripts/cslib/README.md`
- `scripts/cslib/__init__.py`
- `scripts/cslib/cochange.py`
- `scripts/cslib/errors.py`
- `scripts/cslib/evidence.py`
- `scripts/cslib/gitx.py`
- `scripts/cslib/json5io.py`
- `scripts/cslib/jsonio.py`
- `scripts/cslib/log.py`
- `scripts/cslib/paths.py`
- `scripts/cslib/refs.py`
- `scripts/cslib/tests/test_json5io.py`
- `scripts/cslib/tests/test_paths.py`
- `scripts/cslib/tests/test_workspaces.py`
- `scripts/cslib/tokenize.py`
- `scripts/cslib/workspaces.py`
- `scripts/verify/__init__.py`
- `scripts/verify/cli.py`
- `scripts/verify/gates.py`
- `scripts/verify/report.py`
- `scripts/verify/tests/__init__.py`
- `scripts/verify/tests/helpers.py`
- `scripts/verify/tests/test_g3_default.py`
- `scripts/verify/tests/test_g5_unavailable.py`
- `scripts/verify/tests/test_iter4_go.py`
- `scripts/verify/tests/test_iter5_exam_card.py`
- `scripts/verify/tests/test_verify.py`
- `scripts/cs.py`
- `scripts/memory/tests/test_iter31_memoria.py`
- `scripts/emit/__init__.py`
- `scripts/emit/apply.py`
- `scripts/emit/budget.py`
- `scripts/emit/cli.py`
- `scripts/emit/common.py`
- `scripts/emit/guide.py`
- `scripts/emit/j5.py`
- `scripts/emit/knowledge.py`
- `scripts/emit/maps.py`
- `scripts/emit/platforms.py`
- `scripts/emit/render.py`
- `scripts/emit/team.py`
- `scripts/emit/tests/__init__.py`
- `scripts/emit/tests/fixture.py`
- `scripts/emit/tests/test_budget.py`
- `scripts/emit/tests/test_emit.py`
- `scripts/emit/tests/test_emit_iter1.py`
- `scripts/emit/tests/test_gate_invariants_budget.py`
- `scripts/emit/tests/test_iter21_emit.py`
- `scripts/emit/tests/test_iter23_emit.py`
- `scripts/emit/tests/test_iter26_textos.py`
- `scripts/emit/tests/test_iter27_textos.py`
- `scripts/emit/tests/test_iter3_emit.py`
- `scripts/emit/tests/test_shipped_dirs.py`
- `scripts/emit/validate.py`
- `assets/templates/card.md`
- `assets/templates/core-block.md`
- `assets/templates/correct.md`
- `assets/templates/feature-autonoma.md`
- `assets/templates/memory.md`
- `assets/templates/nested-agents-md-block.md`
- `assets/templates/orchestrator.md`
- `assets/templates/plan-sprint.md`
- `assets/templates/playbooks-skill.md`
- `assets/templates/product-process.md`
- `assets/templates/session-load.md`
- `assets/templates/session-save.md`
- `assets/templates/state/auto-abort.md`
- `assets/templates/state/auto-amend.md`
- `assets/templates/state/auto-approve.md`
- `assets/templates/state/auto-plan.md`
- `assets/templates/state/auto-report.md`
- `assets/templates/state/auto-resolve.md`
- `assets/templates/state/auto-status.md`
- `assets/templates/state/auto-stop.md`
- `assets/templates/state/auto-tick.md`
- `assets/templates/state/board.md`
- `assets/templates/state/close-epic.md`
- `assets/templates/state/close-feature.md`
- `assets/templates/state/close-sprint.md`
- `assets/templates/state/close-story.md`
- `assets/templates/state/close-task.md`
- `assets/templates/state/move.md`
- `assets/templates/state/new-epic.md`
- `assets/templates/state/new-feature.md`
- `assets/templates/state/new-sprint.md`
- `assets/templates/state/new-story.md`
- `assets/templates/state/new-task.md`
- `assets/templates/state/park.md`
- `assets/templates/state/reopen.md`
- `assets/templates/territory-rule.md`
- `assets/templates/salvar-sessao.md`
- `assets/templates/carregar-sessao.md`
- `assets/templates/registrar-licao.md`
- `assets/templates/planejar-sprint.md`
- `assets/templates/iniciar-feature-autonoma.md`
- `assets/templates/orquestrador.md`
- `assets/templates/seguir-roteiros.md`
- `assets/templates/state/quadro-de-trabalho.md`
- `assets/templates/state/criar-epico.md`
- `assets/templates/state/criar-sprint.md`
- `assets/templates/state/criar-feature.md`
- `assets/templates/state/criar-historia.md`
- `assets/templates/state/criar-tarefa.md`
- `assets/templates/state/fechar-epico.md`
- `assets/templates/state/fechar-feature.md`
- `assets/templates/state/fechar-sprint.md`
- `assets/templates/state/fechar-historia.md`
- `assets/templates/state/fechar-tarefa.md`
- `assets/templates/state/mover-item-do-quadro.md`
- `assets/templates/state/reabrir-item.md`
- `assets/templates/state/pausar-feature.md`
- `assets/templates/state/status-feature-autonoma.md`
- `assets/templates/state/planejar-feature-autonoma.md`
- `assets/templates/state/avancar-feature-autonoma.md`
- `assets/templates/state/relatorio-feature-autonoma.md`
- `scripts/emit/tests/test_iter31_emit.py`
- `docs/01-conceitos.md`
- `docs/02-harness.md`
- `docs/03-memoria-e-licoes.md`
- `docs/04-roteador-de-modelos.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/07-evals-e-qualidade.md`
- `docs/08-limites-e-defeitos-conhecidos.md`
- `docs/09-upgrade.md`
- `docs/10-arvore-de-estado.md`
- `docs/11-modo-autonomo.md`
- `docs/README.md`
- `docs/exemplos/walkthrough-py-billing.md`
- `docs/fases/00-visao-geral.md`
- `docs/fases/01-init.md`
- `docs/fases/02-scan.md`
- `docs/fases/03-specialize.md`
- `docs/fases/04-round-table.md`
- `docs/fases/05-validate.md`
- `docs/fases/06-approve.md`
- `references/ARCHITECTURE.md`
- `references/brief-schema.json5`
- `references/harness.md`
- `references/migrations.json5`
- `references/platforms.md`
- `references/probes.md`
- `references/prompts.json5`
- `references/stages.json5`
- `references/team-schema.md`
- `scripts/doctests/__init__.py`
- `scripts/doctests/tests/__init__.py`
- `scripts/doctests/tests/test_commands_parse.py`
- `scripts/doctests/tests/test_guia_de_uso.py`
- `scripts/doctests/tests/test_version_migrations.py`
- `SKILL.md`
- `MODO-DE-USO.md`
- `README.md`
- `scripts/doctests/gerar_referencia_cli.py`
- `scripts/doctests/tests/test_iter31_docs.py`
- `scripts/harness/tests/test_iter31_zonas_motor.py`
- `scripts/harness/tests/test_iter31_zonas_instalador.py`
- `scripts/sanitize/__init__.py`
- `scripts/sanitize/cli.py`
- `scripts/sanitize/core.py`
- `scripts/sanitize/tests/__init__.py`
- `scripts/sanitize/tests/test_sanitize.py`
- `scripts/scan/__init__.py`
- `scripts/scan/cli.py`
- `scripts/scan/commands.py`
- `scripts/scan/context.py`
- `scripts/scan/coverage.py`
- `scripts/scan/golangci.py`
- `scripts/scan/l0_inventory.py`
- `scripts/scan/l10_project_docs.py`
- `scripts/scan/l1_graph.py`
- `scripts/scan/l2_architecture.py`
- `scripts/scan/l3_conventions.py`
- `scripts/scan/l4_rules.py`
- `scripts/scan/l5_history.py`
- `scripts/scan/l6_rationale.py`
- `scripts/scan/l7_operations.py`
- `scripts/scan/l8_stack.py`
- `scripts/scan/l9_domain.py`
- `scripts/scan/represent.py`
- `scripts/scan/rules_extract.py`
- `scripts/scan/stack_graph.py`
- `scripts/scan/tests/__init__.py`
- `scripts/scan/tests/synth.py`
- `scripts/scan/tests/test_index_header.py`
- `scripts/scan/tests/test_l2_reserved_components.py`
- `scripts/scan/tests/test_precision.py`
- `scripts/scan/tests/test_precision_iter3.py`
- `scripts/scan/tests/test_precision_iter4.py`
- `scripts/scan/tests/test_scan.py`
- `scripts/scan/tomlmini.py`
- `scripts/scan/toolcheck.py`
- `scripts/scan/yamlmini.py`
- `scripts/facts/__init__.py`
- `scripts/facts/cli.py`
- `scripts/facts/freshness.py`
- `scripts/facts/spotcheck.py`
- `scripts/facts/store.py`
- `scripts/facts/tests/__init__.py`
- `scripts/facts/tests/helpers.py`
- `scripts/facts/tests/test_facts.py`
- `scripts/interview/__init__.py`
- `scripts/interview/cli.py`
- `scripts/interview/core.py`
- `scripts/interview/tests/__init__.py`
- `scripts/interview/tests/helpers.py`
- `scripts/interview/tests/test_interview.py`
- `scripts/interview/tests/test_iter4_scope.py`
- `scripts/cslib/zonas.py`
- `scripts/cslib/tests/test_zonas.py`
- `scripts/upgrade/__init__.py`
- `scripts/upgrade/cli.py`
- `scripts/upgrade/core.py`
- `scripts/upgrade/tests/__init__.py`
- `scripts/upgrade/tests/test_iter19_upgrade.py`
- `scripts/upgrade/tests/test_iter23_upgrade.py`
- `scripts/upgrade/tests/test_iter25_upgrade.py`
- `scripts/upgrade/tests/test_iter26_upgrade.py`
- `scripts/upgrade/tests/test_iter27_include_emitted.py`
- `scripts/upgrade/tests/test_iter27_stuck_en.py`
- `scripts/upgrade/tests/test_iter27_upgrade.py`
- `scripts/upgrade/tests/test_iter28_upgrade.py`
- `scripts/upgrade/tests/test_iter29_upgrade.py`
- `scripts/upgrade/tests/test_upgrade.py`
- `scripts/upgrade/version.py`
- `scripts/upgrade/tests/test_iter31_upgrade.py`
- `scripts/emit/tests/test_iter31_emit_zonas.py`
- `VERSION`
- `evals/harness_scenarios.json`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
