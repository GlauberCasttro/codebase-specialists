# HISTORICO — feature iter35

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-12-10T21:39:15-0300 — Abertura da feature iter35
- campanha: campanhas/iter35 (ac.py init; escopo: scripts/cslib/*.py, scripts/harness/engine/nomes.json5, scripts/harness/install.py, scripts/harness/replace.py, scripts/memory/*.py, scripts/emit/*.py, scripts/upgrade/*.py, scripts/probes/*.py, scripts/panel/*.py, scripts/stage/*.py, scripts/team/*.py, scripts/team/_shared_tmp/*.py, scripts/facts/*.py, scripts/interview/*.py, scripts/sanitize/*.py, scripts/verify/*.py, scripts/scan/*.py, scripts/harness/engine/hcore.py, scripts/cs.py, scripts/*/tests/*.py, docs/*.md, docs/fases/*.md, docs/exemplos/*.md, references/*.md, references/migrations.json5, references/prompts.json5, references/stages.json5, SKILL.md, MODO-DE-USO.md, README.md, VERSION)
- tasks: 12 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    ## Inventário
    - Mapa único das zonas: `scripts/harness/engine/nomes.json5:169-210` (`pastas`, 39 entradas) + `pastas_fixas`
      (`.engine`, `instance.json`) + duas zonas fora do mapa no emit: `fonte/` (`scripts/emit/platforms.py:22`) e
      `projeto/contexto/` (`scripts/emit/platforms.py:24`). Mais o `LEIA-ME.md` da `.swarm` (`scripts/harness/install.py:107`).
    - Zonas do mapa FORA da árvore canônica (D-92): 20 — `regeneracao/{inventario,grafo,manifesto-emit,roteiros,sondas,
      painel,cartoes,etapas,evidencias,entrevista.jsonl,team-derivation,team-validation,spotcheck.jsonl,ledger.jsonl,
      report.md}` (15), `trabalho/temporario`, `trabalho/copias`, `docs/brief-schema.json5`, `projeto/contexto/territorios`,
      `instance.json`; mais `fonte/`, `sanitize.json5` e `LEIA-ME.md`.
    - Citações por zona (literal entre aspas, `.py/.sh/.mk` fora de `tests/`; `local/criar-iter35/medir.py`): sondas 75
      (probes 50), painel 26, etapas 25 (stage 20), temporario 21, roteiros 18, copias 16, cartoes 15, territorios 9,
      entrevista 5, inventario 4, grafo 2, manifesto-emit 3, team-derivation 3, team-validation 2, ledger 2, spotcheck 1,
      report 1, brief-schema 1, fonte 1 (+ 6 usos de `FONTE_DIR`), sanitize 1.
    - Resolvedor: 191 chamadas a `swarm_path/zpath/zp/pasta_pt/zonas.pasta` em 29 arquivos (upgrade/core.py 51,
      engine/tree.py 26, memory/mem.py 20, engine/hcore.py 19); 66 chamadas a `sp_path` nos estágios da fábrica.
    
    ## Classificação
    - Runtime (o motor no alvo LÊ — fica): `motor/`, `.engine/`, `projeto/{time,fatos,conhecimento,aprovacoes,execucao}`,
      `trabalho/{backlog,estado,arquivo,eventos,memoria,sessao,INDICE}` — a árvore D-92.
    - Runtime fora da árvore (decisão na E3): 4 — `regeneracao/{inventario,grafo}` (lidos pelo `mem.py`, que é instalado
      no motor), `docs/brief-schema.json5` (escrito pelo install, citado pelo motor), `trabalho/copias` (backups do
      install/replace/settings).
    - Só da fábrica (scan/entrevista/derivação/sondas/painel/emit/upgrade — sai do alvo): 16 — os outros 13 de
      `regeneracao/`, `trabalho/temporario`, `sanitize.json5`, `fonte/`.
    - Plataforma nativa (fica quando a plataforma foi escolhida): 1 — `projeto/contexto/<pasta>.md` (só Codex).
    - Não é desta skill: 2 — `instance.json` (placa do v8, só detectada) e `projeto/contexto/territorios` (zona sem
      escritor: só o `dirname` é usado). Mais `LEIA-ME.md` (decisão na E3). Soma: 4 + 16 + 1 + 2 = 23 fora da árvore,
      + LEIA-ME.
    
    ## Exclusões
    - Não medido: o tamanho por zona num alvo real (uso o número do par no alvo .NET: `.swarm` 12,9 MB → 3,9 MB, com
      `cs-estado validar --strict`, o quadro e `cs-memoria buscar` verdes); leituras indiretas por subprocesso; o texto das
      docs (`docs/`, `references/`) que descreve as zonas — conta como consequência, não como leitor.
    - Fora: `.claude/agent-memory/` e as pastas das outras plataformas (`.cursor/`, `.github/`, `.codex/`, `.agents/`);
      o motor do harness de desenvolvimento (`.claude/tools/`); a iter34 (guard/gates/pacote/sessão).
    
    ## Achados
    - F1 — `scripts/cslib/paths.py:146-157` — a escrita da fábrica é travada em `<alvo>/.swarm/**`
      (`ensure_inside_specialists`): um workspace fora do alvo exige abrir essa trava só para ele, nunca para "qualquer
      caminho".
    - F2 — `scripts/cslib/zonas.py:62-65` — `swarm_path` sempre junta `<alvo>/.swarm/<zona>`: as 66 chamadas de `sp_path`
      e as 191 do resolvedor seguem o mapa; mudar o DESTINO das zonas da fábrica num ponto só cobre a maior parte dos
      escritores sem tocar cada estágio.
    - F3 — `scripts/memory/mem.py:64-75` (`fact_files`) — o runtime de memória lê `regeneracao/{inventario,grafo}` como
      camadas de fatos: tirá-los do alvo sem levá-los para `projeto/conhecimento/` (ou `projeto/fatos/`) empobrece o
      `cs-memoria buscar`.
    - F4 — `scripts/harness/install.py:47,278-285` — o install escreve `docs/brief-schema.json5` no alvo ("citado pelo
      motor"); `docs/` não está na árvore D-92 — o lugar natural é `motor/harness/` (dado do motor, como `nomes.json5`).
    - F5 — `scripts/harness/install.py:418-423` e `scripts/harness/replace.py:31` — backups do runtime (settings.json, harness
      anterior) vão para `trabalho/copias`, fora da árvore; o upgrade também (`scripts/upgrade/core.py`, 6 citações).
    - F6 — `scripts/emit/platforms.py:20-22,125-157` — o emit escreve `fonte/{agentes,skills,regras}` como "fonte única"
      (D-66) e `scripts/emit/validate.py:433` valida a camada; nenhuma plataforma lê `fonte/` (B-112).
    - F7 — `scripts/harness/install.py:618-627` — a lista do que é "desta skill" no alvo cita `emit/manifest`, inventário,
      grafo, `roteiros/dev.md`, `ledger.jsonl` e `fonte/*`: precisa seguir a árvore nova, senão o install/selftest acusa
      ou recria.
    - F8 — `scripts/harness/install.py:107-125` — o `LEIA-ME.md` documenta `regeneracao/`, `docs/`, `fonte/` e
      `temporario/`/`copias/` como zonas do alvo: muda junto.
    - F9 (DESCARTADO por medição) — suspeita de que o selftest do runtime lê `regeneracao/etapas`:
      `scripts/harness/engine/selftest.py:204-226` lê só `projeto/execucao.json5` (`run.json5`); o "stages" é chave dentro dele.
    - F10 — `scripts/emit/platforms.py:515-541` — `projeto/contexto/<pasta>.md` é artefato do Codex (apontado nos
      cartões `.codex/agents/*.toml`): fica fora da árvore D-92 só quando o Codex não foi escolhido.
    
    ## Enforcement existente
    - Teste que trava `fonte/`: `TestFonteUnica` em `scripts/emit/tests/test_iter31_emit_zonas.py` (6 testes; D-66).
    - Testes do produto que citam as zonas que saem: `regeneracao/` 19 arquivos, `trabalho/temporario` 15,
      `trabalho/copias` 5, `fonte/` 2, `docs/brief-schema` 2.
    - Oráculos de campanhas antigas que citam essas zonas (rodados no portão só quando passados): iter10 (2), iter11 (18),
      iter15 (1), iter16 (17), iter19 (7), iter21 (1), iter27 (1), iter31 (5), iter33 (13) — mudam só por mudança oficial.
    - Nenhum teste prova hoje que install/upgrade deixam SÓ a árvore canônica no alvo, nem que o upgrade não recria o que
      o dono apagou.

## [NOTA] 01-TASK-ORACULO — 2026-12-14T21:45:04-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 01-TASK-ORACULO — 2026-12-14T22:19:37-0300
- status: DONE · gate: PASS
- oráculo congelado 5d1fd2adfc0a; base 27 FAIL/0 ERROR nos 2 Pythons

## [NOTA] 02-TASK-PASTA-FABRICA — 2026-12-24T21:28:44-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 13-TASK-CONFERENCIA-INSTALADO — 2026-12-24T21:28:44-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] plano — D-104 (2026-12-24)
Founder: "sim, aplica as três mudanças e segue autônomo". Task 02: o critério de aceite passa a tolerar o vermelho intermediário nos testes que têm dono numa task seguinte. `test_iter4_scope.py` vai para a 04 e `test_autonomy_install.py` para a 08. `test_iter31_docs.py` vai para a 13 (a 13 ganha a subtask 5). `contrato.py completo` PASS.

## [PASS] 13-TASK-CONFERENCIA-INSTALADO — 2026-12-25T00:29:11-0300
- status: DONE · gate: PASS
- CA-09 PASS 2 Pythons; harness-dev 85 OK 2 Pythons; instalar --check contra dist 0.20.0 rc 0; revisor APPROVED (2 instâncias)

## [NOTA] 02 — revisor isolado (opus) APPROVED com 4 MENORES (2026-12-25)
(1) `scripts/memory/tests/test_iter31_memoria.py` com 2 falhas de layout antigo. O dono é a 06, que entra no parêntese do critério da 02 pela mesma regra da D-104. (2) Os `_env()` de upgrade/test_iter31_upgrade, harness/test_iter31_zonas_instalador e emit/test_iter31_emit_zonas tiram o `CS_FABRICA_DIR` e gravam em `~/.codebase-specialists`. Os donos são 09, 08 e 07, e o portão acusa (13). (3) `hcore.py:157` aceita `CS_FABRICA_DIR` relativo. (4) `fabrica.aponta_para_fabrica` compara só o texto do caminho e recusa a forma realpath. O 3 e o 4 voltam à 02, no ciclo 2.

## [PASS] 02-TASK-PASTA-FABRICA — 2026-12-25T01:14:28-0300
- status: DONE · gate: PASS
- AC D-104: cslib 56 OK 2 Pythons; CA-07/08 7/9 (2 da task 05); vermelhos só em testes com dono; revisor opus APPROVED (2 instâncias)

## [NOTA] 03-TASK-SONDAS-PAINEL — 2026-12-25T01:16:06-0300
- status: IN_PROGRESS · gate: PENDENTE

## [NOTA] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T01:16:06-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T01:22:20-0300
- status: DONE · gate: PASS
- memory 96 OK 2 Pythons; CA-03 parte da 06 PASS, 2 casos pendentes da 09 (movimento do upgrade); revisor APPROVED

## [NOTA] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T01:25:33-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-25T01:30:04-0300
- status: DONE · gate: PASS
- probes 89 + panel 12 OK 2 Pythons; CA-02 parte da 03 PASS (3 vermelhos de 04/05/08); revisor APPROVED

## [NOTA] 04-TASK-ESTAGIOS-FABRICA — 2026-12-25T01:30:23-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-25T01:50:47-0300
- status: DONE · gate: PASS
- stage/facts/interview/sanitize/scan/team OK 2 Pythons; CA-02 parte da 04 PASS (2 vermelhos de 05/08); doctests docs/06 → task 10; revisor APPROVED

## [NOTA] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T01:51:09-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T02:32:08-0300
- status: IN_PROGRESS · gate: FAIL
- revisor CHANGES_REQUESTED: fabrica_presente por isdir sobrescreve veredito atestado (BLOQUEANTE confirmado); ciclo 2

## [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T02:53:00-0300
- status: DONE · gate: PASS
- ciclo 2: verify 34 OK 2 Pythons; CA-02 veredito PASS; CA-05 controles PASS (vermelhos só LEIA-ME da 08); revisor APPROVED

## [NOTA] D-105 — 2026-12-25T18:05:37-0300
- task 07 + `scripts/harness/engine/nomes.json5` (roteiros → `projeto/conhecimento/roteiros/`); task 10 + `scripts/stage/tests/test_iter4_stages.py`, `scripts/doctests/tests/test_commands_parse.py`
- consequência mecânica (grupos disjuntos, `contrato.py completo`): 07 G2→G1 e 10 G3→G1; nenhuma das duas divide arquivo com 06/08/09/13; ordem inalterada (depends)

## [NOTA] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T18:07:56-0300
- status: IN_PROGRESS · gate: PENDENTE
- 2º despacho (D-105): roteiros → projeto/conhecimento/roteiros

## [REJECT] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T19:00:32-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo tech-lead: def de teste renomeado (test_inventario_e_grafo_em_regeneracao_entram_na_memoria) — o portão reprova remoção de def; achado na conferência da 07

## [REJECT] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T19:00:32-0300
- status: IN_PROGRESS · gate: FAIL
- revisor CHANGES_REQUESTED: 7 def de teste renomeados em test_iter31_emit_zonas (BLOQUEANTE confirmado); teste de agentes por plataforma afrouxado; --force desnecessário; ciclo 3

## [PASS] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T19:06:07-0300
- status: DONE · gate: PASS
- ciclo 2: nome do def do HEAD restaurado; memory 96 OK 2 Pythons; revisor APPROVED

## [PASS] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T19:26:57-0300
- status: DONE · gate: PASS
- ciclo 3: emit 147 OK 2 Pythons; harness = base (4F/3E só em arquivos da 08) 2 Pythons; CA-06 só LEIA-ME (08); revisor APPROVED

## [NOTA] 08-TASK-INSTALL-ARVORE — 2026-12-25T19:27:35-0300
- status: IN_PROGRESS · gate: PENDENTE
- executor ciclo 1 (sonnet)

## [REJECT] 08-TASK-INSTALL-ARVORE — 2026-12-25T20:27:21-0300
- status: IN_PROGRESS · gate: FAIL
- revisor APPROVED com 4 MENORES (regressões confirmadas: backup do replace segue symlink fora da fábrica; traceback com CS_FABRICA_DIR relativo; .swarm estranho em projeto/motor/.engine sem backup; docstrings); tech-lead decide corrigir; ciclo 2

## [PASS] 08-TASK-INSTALL-ARVORE — 2026-12-25T21:26:36-0300
- status: DONE · gate: PASS
- ciclo 2: harness 787 OK 2 Pythons; CA-01/CA-05 8/8; upgrade 12F atribuídas às zonas (02-07), arquivos da 09; revisor APPROVED

## [NOTA] 09-TASK-UPGRADE-LIMPA — 2026-12-25T21:27:41-0300
- status: IN_PROGRESS · gate: PENDENTE
- executor ciclo 1 (sonnet)

## [PASS] 09-TASK-UPGRADE-LIMPA — 2026-12-25T22:12:03-0300
- status: DONE · gate: PASS
- upgrade 139 OK 2 Pythons sem HOME temporário; oráculo iter35 44/44 2 Pythons; revisor APPROVED (3 MENORES em ressalva)

## [NOTA] 10-TASK-DOCS-VERSAO — 2026-12-25T22:12:18-0300
- status: IN_PROGRESS · gate: PENDENTE
- executor ciclo 1 (sonnet)

## [REJECT] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T22:26:32-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo tech-lead: help/mensagens de scripts/verify/cli.py (e docstring de report.py) dizem .swarm/regeneracao/report.md; o relatório mora na fábrica (achado na conferência da 10)

## [REJECT] 09-TASK-UPGRADE-LIMPA — 2026-12-25T22:26:32-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo tech-lead: help de scripts/upgrade/cli.py diz backup em .swarm/trabalho/copias/; agora fabrica:copias/upgrade-<de>-<para> (achado na conferência da 10)

## [REJECT] 10-TASK-DOCS-VERSAO — 2026-12-25T22:43:05-0300
- status: IN_PROGRESS · gate: FAIL
- revisor CHANGES_REQUESTED: docs/06 diverge do help (depende das reaberturas 05/09 de texto) + 3 MENORES de texto; ciclo 2

## [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T22:43:40-0300
- status: DONE · gate: PASS
- reabertura de texto: verify 34 OK 2 Pythons; revisor APPROVED

## [PASS] 09-TASK-UPGRADE-LIMPA — 2026-12-25T22:43:40-0300
- status: DONE · gate: PASS
- reabertura de texto: upgrade 139 OK 2 Pythons; revisor APPROVED

## [PASS] 10-TASK-DOCS-VERSAO — 2026-12-25T22:52:06-0300
- status: DONE · gate: PASS
- ciclo 2: doctests/upgrade/emit/stage VERDE 2 Pythons; docs/06 regenerado; varredura do AC ok; revisor APPROVED

## [NOTA] 11-TASK-QA — 2026-12-25T22:52:45-0300
- status: IN_PROGRESS · gate: PENDENTE
- QA (sonnet): portão + oráculos antigos + iter11 HEAD×cópia

## [REJECT] 11-TASK-QA — 2026-12-26T18:24:13-0300
- status: IN_PROGRESS · gate: FAIL
- portão VERMELHO (rodado pelo portao.sh do HEAD, sem CS_FABRICA_DIR): cslib quebra (test_paths espera LOG_REL antigo); oráculos iter10 (20F+1E), iter16 (6F), iter27 (1-2F), iter31 (2F); 183 pastas no HOME real (helpers de oráculo tiram CS_*); agente QA caiu (computador dormiu) sem retorno; 2 diagnosticadores contratados

## [REJECT] 02-TASK-PASTA-FABRICA — 2026-12-26T18:38:00-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo QA (portão): test_paths espera LOG_REL antigo (cslib quebra); zonas.rotulo mostra .swarm/regeneracao/... para zona da fábrica (oráculo iter16 U3 ×5)

## [REJECT] 08-TASK-INSTALL-ARVORE — 2026-12-26T18:38:00-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo QA (portão): replace imprime o caminho absoluto do backup na fábrica (oráculo iter27 CA04 compara en×pt); usar o rótulo fabrica:copias/harness-anterior

## [NOTA] D-106 — 2026-12-26T18:40:24-0300
- portão VERMELHO (rodado pelo portao.sh do HEAD, sem CS_FABRICA_DIR): diagnóstico por 2 diagnosticadores isolados (sonnet). REGRESSÕES do produto → reabertas 02 (test_paths; zonas.rotulo), 08 (mensagem do backup do replace), e depois 03/04 (chamadores do rotulo passam o alvo). Oráculos: iter10 (21) e iter16 U5 (1) PRÉ-EXISTENTES → fora do portão, conferência à parte (B-133); iter31 e iter27 → mudança oficial (helpers apagavam CS_FABRICA_DIR; clone sem a pasta da fábrica). 183 pastas de teste apagadas de ~/.codebase-specialists (a pasta vazia foi removida). O próximo portão roda com o portao.sh da cópia (task 13), via CS_DEV_SKILL_DIR.
- Contratados: diagnosticador ×2 (general-purpose, sonnet) · portão VERMELHO com causas misturadas · resultado: 3 regressões do produto (02, 08, rotulo 03/04), 2 oráculos com defeito (iter31, iter27), 22 falhas pré-existentes (iter10, iter16 U5).

## [NOTA] mudança oficial D-106 preparada — 2026-12-26T18:51:47-0300
- oraculista separado (general-purpose, opus): campanhas/iter31/oraculo/mudanca-oficial/02-iter35-fabrica-env.patch (+PORQUE-02) e campanhas/iter27/oraculo/mudanca-oficial/06-iter35-fabrica-env.patch (+PORQUE-06); git apply --check rc 0 (tech-lead); guard-privacidade 0; snapshot: só esses 4 arquivos. Prova do oraculista (python3, cópia dos oráculos, HOME temporário): iter31 82/82; iter27 83/84 (única falha = CA04, correção de produto da 08 em andamento); HOME temporário vazio.
- correção do texto da D-106 item (2): a mudança oficial de oráculo é aprovada pela palavra literal do founder no chat (como D-81/D-103), não por script com senha; `campanha.py mudanca-oficial` não pede senha.
- Contratado: oraculista (general-purpose, opus) · mudança oficial D-106 nos oráculos iter31 e iter27 · resultado: 2 patches mínimos + PORQUE, aguardando aprovação do founder.

## [REJECT] 03-TASK-SONDAS-PAINEL — 2026-12-26T18:52:53-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo QA: erros que apontam arquivo da fábrica devem passar o alvo a zonas.rotulo (caminho real; convenção D-106/tech-lead)

## [REJECT] 04-TASK-ESTAGIOS-FABRICA — 2026-12-26T18:52:53-0300
- status: IN_PROGRESS · gate: FAIL
- reaberta pelo QA: team/cards.py:423 (oráculo iter16 U3 ×5) e demais erros que apontam arquivo da fábrica passam o alvo a zonas.rotulo

## [PASS] 02-TASK-PASTA-FABRICA — 2026-12-26T19:26:47-0300
- status: DONE · gate: PASS
- reabertura pelo QA: régua VERDE 2 Pythons; iter16 U3 verde; revisor APPROVED

## [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-26T19:26:47-0300
- status: DONE · gate: PASS
- reabertura pelo QA: régua VERDE 2 Pythons; iter16 U3 verde; revisor APPROVED

## [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-26T19:26:47-0300
- status: DONE · gate: PASS
- reabertura pelo QA: régua VERDE 2 Pythons; iter16 U3 verde; revisor APPROVED

## [PASS] 08-TASK-INSTALL-ARVORE — 2026-12-26T20:10:06-0300
- status: DONE · gate: PASS
- reabertura QA: harness 789 OK 2 Pythons; iter27 84/84 e iter31 82/82 2 Pythons; revisor APPROVED (2 MENORES -> B-134)

## [PASS] 11-TASK-QA — 2026-12-26T23:08:04-0300
- status: DONE · gate: PASS
- portão VERDE 2 Pythons (83 OK); CA-01..09 PASS; D-106 0 falhas novas; QA ciclo 2 ACCEPT

## [NOTA] 12-TASK-REVIEW — 2026-12-26T23:09:11-0300
- status: IN_PROGRESS · gate: PENDENTE

## [REJECT] 12-TASK-REVIEW — 2026-12-26T23:26:18-0300
- status: IN_PROGRESS · gate: FAIL
- review CHANGES_REQUESTED: CA-07 FAIL — escrita por symlink fora da pasta da fábrica/do .swarm; reabertas 05, 07, 08

## [REJECT] 05-TASK-VEREDITO-APROVACOES — 2026-12-26T23:26:18-0300
- status: IN_PROGRESS · gate: FAIL
- review CHANGES_REQUESTED: CA-07 FAIL — escrita por symlink fora da pasta da fábrica/do .swarm

## [REJECT] 07-TASK-EMIT-SEM-FONTE — 2026-12-26T23:26:19-0300
- status: IN_PROGRESS · gate: FAIL
- review CHANGES_REQUESTED: CA-07 FAIL — escrita por symlink fora da pasta da fábrica/do .swarm

## [REJECT] 08-TASK-INSTALL-ARVORE — 2026-12-26T23:26:19-0300
- status: IN_PROGRESS · gate: FAIL
- review CHANGES_REQUESTED: CA-07 FAIL — escrita por symlink fora da pasta da fábrica/do .swarm

## [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-27T01:57:15-0300
- status: DONE · gate: PASS
- reabertura CA-07 (review): trava em todos os escritores; revisor(es) APPROVED; portão VERDE 2 Pythons (harness 803, emit 152, verify 38)

## [PASS] 07-TASK-EMIT-SEM-FONTE — 2026-12-27T01:57:15-0300
- status: DONE · gate: PASS
- reabertura CA-07 (review): trava em todos os escritores; revisor(es) APPROVED; portão VERDE 2 Pythons (harness 803, emit 152, verify 38)

## [PASS] 08-TASK-INSTALL-ARVORE — 2026-12-27T01:57:16-0300
- status: DONE · gate: PASS
- reabertura CA-07 (review): trava em todos os escritores; revisor(es) APPROVED; portão VERDE 2 Pythons (harness 803, emit 152, verify 38)

## [NOTA] 11-TASK-QA — 2026-12-27T01:57:25-0300
- status: IN_PROGRESS · gate: PENDENTE
- QA refeito: o código mudou depois do ACCEPT (reabertura CA-07 de 05/07/08); portão novo VERDE

## [PASS] 11-TASK-QA — 2026-12-27T02:10:55-0300
- status: DONE · gate: PASS
- QA ciclo 3 ACCEPT: portão VERDE 2 Pythons (harness 803); CA-01..09 PASS; D-106 0 novas

## [REJECT] 12-TASK-REVIEW — 2026-12-27T02:20:13-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 2 CHANGES_REQUESTED: CA-07 FAIL — upgrade do_fabrica leva conhecimento sem trava (core.py:1295); reaberta 09

## [REJECT] 09-TASK-UPGRADE-LIMPA — 2026-12-27T02:20:13-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 2 CHANGES_REQUESTED: CA-07 FAIL — upgrade do_fabrica leva conhecimento sem trava (core.py:1295)

## [NOTA] 11-TASK-QA — 2026-12-27T02:20:13-0300
- status: IN_PROGRESS · gate: PENDENTE
- QA a refazer depois da reabertura da 09

## [REJECT] 03-TASK-SONDAS-PAINEL — 2026-12-27T09:39:41-0300
- status: IN_PROGRESS · gate: FAIL
- D-108: CA-07 na pasta da fábrica — escritor apaga em outro alvo por symlink (explorador, PROVADO): probes/exam.py remove_exam_copy

## [REJECT] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T09:39:41-0300
- status: IN_PROGRESS · gate: FAIL
- D-108: CA-07 na pasta da fábrica — escritor apaga em outro alvo por symlink (explorador, PROVADO): sanitize/core.py rmtree do temporário

## [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-27T11:55:02-0300
- status: DONE · gate: PASS
- reabertura CA-07 na fábrica (D-108): trava antes de escrever/apagar; revisor APPROVED; portão VERDE 2 Pythons

## [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T11:55:02-0300
- status: DONE · gate: PASS
- reabertura CA-07 na fábrica (D-108): trava antes de escrever/apagar; revisor APPROVED; portão VERDE 2 Pythons

## [PASS] 09-TASK-UPGRADE-LIMPA — 2026-12-27T11:55:02-0300
- status: DONE · gate: PASS
- reabertura CA-07 na fábrica (D-108): trava antes de escrever/apagar; revisor APPROVED; portão VERDE 2 Pythons

## [PASS] 11-TASK-QA — 2026-12-27T12:15:39-0300
- status: DONE · gate: PASS
- QA ciclo 4 ACCEPT: portão VERDE 2 Pythons (09:57); CA-01..09 PASS; D-106 0 novas

## [REJECT] 12-TASK-REVIEW — 2026-12-27T12:22:43-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 3 CHANGES_REQUESTED: CA-07 FAIL — probes existence (author_feedback) apaga na fábrica de outro alvo por symlink; reaberta 03

## [REJECT] 03-TASK-SONDAS-PAINEL — 2026-12-27T12:22:43-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 3 CHANGES_REQUESTED: CA-07 FAIL — probes existence (author_feedback) apaga na fábrica de outro alvo por symlink

## [NOTA] 11-TASK-QA — 2026-12-27T12:22:44-0300
- status: IN_PROGRESS · gate: PENDENTE
- QA a refazer depois da reabertura da 03 (existence)

## [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-27T13:59:58-0300
- status: DONE · gate: PASS
- reabertura review ciclo 3: trava no probes existence; revisor APPROVED; portão VERDE 2 Pythons

## [PASS] 11-TASK-QA — 2026-12-27T14:13:52-0300
- status: DONE · gate: PASS
- QA ciclo 5 ACCEPT: portão VERDE 2 Pythons (12:31); CA-01..09 PASS; D-106 0 novas

## [REJECT] 12-TASK-REVIEW — 2026-12-27T14:31:03-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 4 CHANGES_REQUESTED: CA-04 FAIL — comando da skill nova antes do upgrade grava na fábrica e o upgrade dá conflito (ledger); reabertas 02 e 04

## [REJECT] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T14:31:03-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 4 CHANGES_REQUESTED: CA-04 FAIL — comando da skill nova antes do upgrade grava na fábrica e o upgrade dá conflito (ledger): porteiro em cs.py

## [REJECT] 02-TASK-PASTA-FABRICA — 2026-12-27T14:31:03-0300
- status: IN_PROGRESS · gate: FAIL
- review ciclo 4 CHANGES_REQUESTED: CA-04 FAIL — comando da skill nova antes do upgrade grava na fábrica e o upgrade dá conflito (ledger): detector em zonas.py; mensagem da trava com ~

## [NOTA] 11-TASK-QA — 2026-12-27T14:31:03-0300
- status: IN_PROGRESS · gate: PENDENTE
- QA a refazer depois das reaberturas 02/04

## [PASS] 02-TASK-PASTA-FABRICA — 2026-12-27T15:44:55-0300
- status: DONE · gate: PASS
- reabertura review ciclo 4 (CA-04): porteiro do rastro antes do upgrade; revisor APPROVED; portão VERDE 2 Pythons

## [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T15:44:55-0300
- status: DONE · gate: PASS
- reabertura review ciclo 4 (CA-04): porteiro do rastro antes do upgrade; revisor APPROVED; portão VERDE 2 Pythons

## [PASS] 11-TASK-QA — 2026-12-27T15:51:43-0300
- status: DONE · gate: PASS
- QA ciclo 6 ACCEPT: portão VERDE 2 Pythons (15:07); CA-01..09 PASS; D-106 0 novas

## [PASS] 12-TASK-REVIEW — 2026-12-27T16:04:33-0300
- status: DONE · gate: PASS
- review ciclo 5 APPROVED: CA-01..09 PASS; 1 MENOR (B-134 item 14)

## [NOTA] 05-TASK-VEREDITO-APROVACOES — 2026-12-27T18:38:29-0300
- status: IN_PROGRESS · gate: PENDENTE
- reabre (aceite do founder): B-134 item 14 — verify vaza pastas órfãs no HOME pela suíte do stage; isolar CS_FABRICA_DIR no suite()

## [NOTA] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T18:38:29-0300
- status: IN_PROGRESS · gate: PENDENTE
- reabre (aceite do founder): B-134 item 14 — test_check_audit/test_sanitize criam alvos sem isolar CS_FABRICA_DIR
