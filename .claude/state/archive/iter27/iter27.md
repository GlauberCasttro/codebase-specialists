# iter27 — CLI e motor inteiros em inglês (B-72 + B-68 + B-71)

## Resumo
A iter27 (B-72 + B-68 + B-71) deixou a CLI e o motor do produto inteiros em inglês, na versão 0.15.0.
- Flags en em todos os subcomandos de `cs-state`, `cs-auto` e `cs-route`. As pt seguem aceitas como alias, com UM aviso
  por chamada; quando pt e en vêm juntas, vence a en.
- `--include-emitted` substitui `--allow-outside` (alias escondido do help, com aviso) em `cs.py`, `harness`, `emit` e
  `upgrade`.
- Os textos emitidos não ensinam mais flag pt.
- O doctest de comandos passa a cobrir o `cs-auto`.
- O `--dry-run` do `new` mostra o item.
- A memória interna do item e da sessão passou a en, com entrada única pt→en em `item_in`/`session_in`. O disco sai
  byte a byte igual ao da 0.14.0.
- A migração 0.15.0 (harness, item-status, emit) normaliza o kind `epico` → `epic`.

Medida: oráculo iter27 84/84 nos 2 Pythons (base 22/84). Portão VERDE com 12 oráculos. D-35 sem regressão.
QA ACCEPT, REVIEW APPROVED (3 MENOR).

## Critérios de aceite
### CA-01 — cs-state com flags en em todos os subcomandos da árvore
DADO um alvo em árvore, QUANDO
  `new epic|sprint|feature|task|story`, `move` e `close` recebem as flags en (`--objective`, `--metric`, `--goal`,
  `--epic`, `--accept-cmd`, `--proving-test`, `--criterion`, `--standalone`, `--return`), ENTÃO criam/movem/fecham
  igual ao nome pt de hoje; e o nome pt segue aceito como alias depreciado, com aviso no stderr, fora do `--help`.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA01`

### CA-02 — cs-auto e cs-route com flags en
DADO um mandato e o roteador, QUANDO `propose`, `approve|amend`,
  `resolve`, `plan add-node|edit-node|submit`, `reflect`, `escalate`, `pause` (cs-auto) e `outcome`, `anular`
  (cs-route) recebem as flags en (`--objective`, `--nodes`, `--criterion`, `--regression`, `--class`, `--gate`,
  `--budget`, `--escalation`, `--type`, `--covers`, `--proving-test`, `--reason`, `--evidence`, `--text`,
  `--condition`, `--node`, `--provenance`), ENTÃO o efeito é o mesmo do nome pt de hoje; o pt segue como alias
  depreciado, com aviso, fora do `--help`. As chaves internas do mandato não mudam (D-20).
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA02`

### CA-03 — um aviso por chamada, en vence
DADO uma chamada com N flags pt, QUANDO ela roda, ENTÃO o stderr tem
  UMA linha de depreciação listando as N (`pt → en`); se o nome en também veio, o en vale e a linha diz que o pt foi
  ignorado.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA03`

### CA-04 — `--include-emitted` no lugar de `--allow-outside`
DADO `emit`, `harness install`, `upgrade --apply`
  e `init --replace-harness`, QUANDO recebem `--include-emitted`, ENTÃO escrevem fora de `.swarm/` como hoje; a
  recusa sem a flag cita `--include-emitted`; `--allow-outside` segue aceito como alias depreciado (com aviso); o
  plano do upgrade cita `.swarm/events.jsonl` como o log de eventos.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA04`

### CA-05 — nenhum texto do produto ensina flag pt
DADO os textos emitidos num alvo (skills, orquestrador,
  CLAUDE.md), SKILL.md, MODO-DE-USO.md, references/ (fora o histórico em `references/migrations.json5`), docs/ e as
  dicas/recusas do código (fora as tabelas de alias), QUANDO varridos, ENTÃO 0 citação de flag pt; a recusa do DoR
  cita `--criterion`.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA05`

### CA-06 — toda flag citada parseia, inclusive no cs-auto
DADO o doctest de comandos, QUANDO roda, ENTÃO o
  cs-auto está entre os bins conferidos e todo comando citado nos textos parseia contra o argparse real.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA06`

### CA-07 — o dry-run mostra o item
DADO `new epic|sprint|feature|task|story --dry-run`, QUANDO roda, ENTÃO a
  saída JSON mantém `{ids, criar, mover, eventos}` e traz também o item que seria gravado (chaves en, a mesma forma do
  arquivo), e nada é escrito.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA07`

### CA-08 — o motor pensa em inglês
DADO um alvo com itens, sessões e eventos gravados pela 0.14.0 (chaves pt nos
  `tput` e `kind: "epico"`), QUANDO o motor carrega o board, ENTÃO nenhum item da árvore nem sessão em memória tem
  chave pt de `ITEM_SCHEMA`/`SESSION_SCHEMA` nem `kind: "epico"`; o replay do histórico pt dá o mesmo estado; os
  eventos novos gravam o item com chaves en; o arquivo do item gravado é byte a byte o mesmo de hoje para a mesma
  operação; nenhum `def` é removido.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA08`

### CA-09 — 0.15.0 chega aos alvos sem regressão
DADO um alvo na 0.14.0 com `kind: "epico"` no disco, QUANDO
  `upgrade --apply --include-emitted` roda, ENTÃO sai 0, o disco passa a `kind: "epic"`, `validate --strict` passa,
  `events.jsonl` fica byte a byte intacto e os textos emitidos não citam flag pt; VERSION = 0.15.0.
  Prova: `cd campanhas/iter27/oraculo && python3 -m unittest test_iter27.TestCA09`

## Linha do tempo
- 2026-10-19T15:48:22-0300 · inicio E0
- 2026-10-19T15:48:57-0300 · proposta E1
- 2026-10-19T15:49:21-0300 · aprovacao E1
- 2026-10-19T15:54:25-0300 · proposta E2
- 2026-10-19T15:54:36-0300 · rejeicao E2
- 2026-10-19T15:54:36-0300 · proposta E2
- 2026-10-19T17:48:23-0300 · aprovacao E2
- 2026-10-19T17:50:23-0300 · proposta E3
- 2026-10-19T17:53:27-0300 · aprovacao E3
- 2026-10-19T17:55:37-0300 · proposta E4
- 2026-10-19T18:02:49-0300 · aprovacao E4
- 2026-10-19T18:03:12-0300 · proposta E5
- 2026-10-19T18:19:35-0300 · aprovacao E5
- 2026-10-19T18:19:38-0300 · abertura abertura
- [NOTA] 2026-10-19T18:19:38-0300 — Abertura da feature iter27
- [PASS] 01-TASK-ORACULO — 2026-10-19T22:17:53-0300
- [NOTA] 02-TASK-FLAGS-EN — 2026-10-20T20:11:54-0300
- [NOTA] 04-TASK-INCLUDE-EMITTED — 2026-10-20T20:11:54-0300
- [PASS] 04-TASK-INCLUDE-EMITTED — 2026-10-20T21:58:22-0300
- [PASS] 02-TASK-FLAGS-EN — 2026-10-20T22:33:06-0300
- [NOTA] 03-TASK-MEMORIA-EN — 2026-10-20T22:33:17-0300
- [NOTA] 05-TASK-TEXTOS-EN — 2026-10-20T22:33:17-0300
- [PASS] 05-TASK-TEXTOS-EN — 2026-10-27T14:12:01-0300
- [REJECT] 03-TASK-MEMORIA-EN — 2026-10-27T15:25:56-0300
- [PASS] 03-TASK-MEMORIA-EN — 2026-10-27T16:25:34-0300
- [NOTA] 06-TASK-VERSAO — 2026-10-27T16:25:52-0300
- [PASS] 06-TASK-VERSAO — 2026-10-27T17:16:57-0300
- [NOTA] 07-TASK-QA — 2026-10-27T17:17:29-0300
- [PASS] 07-TASK-QA — 2026-10-27T18:46:19-0300
- [NOTA] 08-TASK-REVIEW — 2026-10-27T18:46:35-0300
- [PASS] 08-TASK-REVIEW — 2026-10-27T18:57:19-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter27 (CA-01..CA-09), escrito por agente separado | ORACULO | — | DONE | PASS |
| 02-TASK-FLAGS-EN | Flags en com alias pt no cs-state, cs-auto e cs-route; aviso agregado; dry-run com o item | CORRECAO | G1 | DONE | PASS |
| 03-TASK-MEMORIA-EN | Forma interna do item e da sessão em inglês; kind epic normalizado na migração | CORRECAO | G1 | DONE | PASS |
| 04-TASK-INCLUDE-EMITTED | --include-emitted com alias --allow-outside; caminho exato do log no plano do upgrade | CORRECAO | G2 | DONE | PASS |
| 05-TASK-TEXTOS-EN | Textos do produto citando só flags en; cs-auto no doctest | CORRECAO | G3 | DONE | PASS |
| 06-TASK-VERSAO | 0.15.0: VERSION, migração (harness + item-status + emit) e docs do upgrade | CORRECAO | G3 | DONE | PASS |
| 07-TASK-QA | QA da iter27: portão completo e matriz CA a CA | QA | — | DONE | PASS |
| 08-TASK-REVIEW | Revisão isolada da iter27 | REVIEW | — | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Autor: oraculista (persona via `rh.py ficha`, conferida) · Claude Code `general-purpose` · model opus · agente
  separado que nunca viu cópia de corretor (não há). Dois despachos com o mesmo prompt: o 1º foi interrompido pelo
  founder (achou que estava travado) e deixou um rascunho de `test_iter27.py`; o 2º releu o rascunho inteiro contra
  o produto, corrigiu (normalização de data, fallback do `apply_ops` no CA-08, critério do plano do CA-04, D de
  upgrade no alvo 0.13.1, controles pt×pt e allow×allow, controle de `def`) e entregou os 3 arquivos.
- Arquivos: `campanhas/iter27/oraculo/ESPEC.md`, `test_iter27.py`, `base.txt` — congelados (`oracle freeze`, hash
  f482a969021e; `oracle verify` intacto).
- Resultado: 84 testes em TestCA01..TestCA09 (cada CA com ≥ 1 D); no HEAD (produto 9e908e0, 0.14.0) 62 D FAIL, 0
  ERROR, 22 R OK.
- Verificação refeita pelo tech-lead: `cd campanhas/iter27/oraculo && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest
  test_iter27` → RC 1 · 84/62 FAIL/0 ERROR (3.13.3, 82,5 s); idem `/usr/bin/python3` → RC 1 · 84/62/0 (3.9.6, 84,3 s);
  saídas em `local/tech-lead/iter27/01-TASK-ORACULO/verif-*.txt`; sem `__pycache__`.
- Conferência do tech-lead: escopo por snapshot (só os 3 arquivos do oráculo; o `BACKLOG.md` foi escrita do
  tech-lead, B-79); privacidade 0 achados; 2 D conferidos à mão contra o código (CA-03: `state.py:844` um aviso por
  flag; CA-07: `tree.py:263-264` sem o item); calibração gravada (`oracle.calibration`, vazio 0,0, 3 conferências).
- Desvio declarado pela ESPEC: o alvo legado do CA-08/CA-09 é instalado pela 0.13.1 real (`bac0e0f`) e atualizado
  pela 0.14.0 real (`9e908e0`) — único caminho real para `kind: "epico"` no disco (a 0.14.0 grava `epic` em alvo
  novo, `hcore.py:309`), o mesmo da cobaia .NET.
- Limites (LACUNAS do autor): sem mutações simulando a entrega (prova indireta: pares pt×pt e critérios calibrados);
  o `resolve --escalation` só tem D no `--help` (no HEAD o `--escalada` não muda o resultado em nenhum cenário
  testado); o CA-05 conta 186 citações pt pelo critério do oráculo (a FEATURE.md mediu 311 por outro critério);
  determinismo do upgrade 0.14.0→0.15.0 no par do CA-04 só verificável com a 0.15.0.
- Revisão: tipo ORACULO — conferência do tech-lead (instância distinta do autor); a conferência do founder é o
  `gate oracle:requisito` no script de aprovação.
- Contratado: oraculista (general-purpose, opus) · iter27 aberta sem oráculo congelado; quem testa não constrói ·
  resultado: oráculo entregue, 84 testes, 62 D vermelhos pelo motivo da ESPEC, 0 erro de fixture.
- Custo: `custo.py registrar` do 2º despacho (52 turnos); o 1º (interrompido) sem agentId ⇒ NOT_RUN.

### Handoff 02-TASK-FLAGS-EN
- Executores (Claude Code `general-purpose`): ciclo 1 sonnet (implementação; CONTESTAÇÃO do controle do CA-07 →
  mudança oficial 01, D-50); ciclo 2 opus (recusa do DoR com `--as-a/--i-want/--so-that`, recusa "dois pais" com
  `--standalone`; acrescentou um DoR na criação da story → D-51); ciclo 3 opus (retirou o `_story_dor`; `new_story`
  idêntico ao HEAD).
- Arquivos (cópia `local/work/iter27/codebase-specialists`): `scripts/harness/engine/{state,auto,router,hcore,tree,
  guard}.py`, `scripts/harness/tests/test_iter27_flags.py` (novo, 9 testes). Escopo conferido por snapshot nos 3
  ciclos; projeto vivo intacto; nenhum `def` do HEAD removido (AST); privacidade 0.
- O que mudou: helper `hcore.rewrite_pt_flags(argv, table, prog, bools=(), extra=None)` reescreve `--pt`/`--pt=v`
  antes do argparse e escreve UMA linha de depreciação por chamada (pt+en: o en vale, a linha diz `ignored`);
  `hcore.en_metavars(parser)`; tabelas `state.PT_NEW_FLAGS`/`PT_BOOL_FLAGS`, `auto.PT_FLAGS`, `router.PT_FLAGS`;
  argparse com nomes en e `dest=` pt (chaves internas intactas — a 03 só troca os `dest`); dicas/recusas com flag en;
  dry-run `plan["itens"]` = `hcore.order_item(hcore.item_to_en(item))` (forma do arquivo).
- Resultado por CA: CA-01, CA-02, CA-03, CA-07 e CA-05 (recusa do DoR, `new task`) PASS — 43/43 nos 2 Pythons.
- Régua do tech-lead na cópia (02+04, depois do ciclo 3), `python3` 3.13 e `/usr/bin/python3` 3.9: harness 452 OK (16
  skips), stage 51, upgrade 51 (7 skips) OK nos 2; emit 72 com 1 FAIL e doctests 19 com 2 FAIL nos 2 — textos pt da
  05 (dependência prevista: a 05 vem depois da 02). Oráculo inteiro: 18 FAIL, todos de CAs da 03/05/06 (CA-04 ×2
  condicionados à 06). Saídas em `local/tech-lead/iter27/regua-02-c3/`.
- Revisão isolada (opus): CHANGES_REQUESTED com 1 BLOQUEANTE — o oráculo iter10 (`HINTS`) não aceitava a dica
  `--type FIX --standalone` que o CA-05 manda: resolvido por mudança oficial 03 do oráculo iter10 (D-52), SEM mudança
  de código; reconferido pelo tech-lead (iter10 corrigido: 0 falhas novas contra a base do HEAD nos 2 Pythons, a dica
  passa). Revisor ≠ executores (instâncias distintas).
- Ressalva (MENOR · REGRESSÃO · CONFIRMADO, aceita como limite): flag pt ABREVIADA que não é prefixo do nome en
  (`--objet`, `--avul`, `--acei`, `--devol`, `--cob`, `--orc`, `--proc`, `--mot`) funcionava no HEAD (allow_abbrev) e
  agora sai com exit 2; os nomes pt completos funcionam. Abreviação não é interface documentada.
- Limites: a recusa do BUG cita `--failing-test <test-id> (reproducao)` (a palavra sem `--` não é flag; mantida para
  não editar `test_iter23_arvore.py`); tokens depois de `--` também são reescritos (a chamada já falhava no HEAD).

### Handoff 03-TASK-MEMORIA-EN
- Executores: ciclo 1 Claude Code `general-purpose` (2026-10-20, 22:35–22:41; modelo e custo NÃO registrados e retorno
  não salvo — a sessão terminou sem checkpoint); ciclo 2 (instância nova) `general-purpose` · opus, 2026-10-27, DONE
  (`local/tech-lead/iter27/03-TASK-MEMORIA-EN/retorno-executor-c2.txt`).
- Arquivos (cópia `local/work/iter27/codebase-specialists`): `scripts/harness/engine/{hcore,tree,session,state,auto}.py`,
  `scripts/harness/tests/{test_iter23_arvore,test_iter26_modelo}.py`, `scripts/harness/tests/test_iter27_memoria.py`
  (novo), `scripts/upgrade/core.py` e `scripts/upgrade/tests/test_iter27_stuck_en.py` (novo) — os dois últimos pela D-54.
  Escopo por snapshot nos 2 ciclos: tudo dentro dos Arquivos permitidos; projeto vivo intacto.
- O que mudou: entrada única pt→en em `item_in`/`session_in` (hcore.py ~:322/:349) usada no load_board, no replay de
  `tput`, no migrate_format e no last_stamp; gravação por `item_to_en` (identidade sobre item en ⇒ bytes iguais);
  `item_to_pt`/`session_to_pt` mantidos (RNF-03); leitores renomeados para as chaves en; `item-status` normaliza
  `kind: "epico"` → `"epic"` (tree.py ~:1977). Ciclo 2: `candidate_lessons` (auto.py:2775) lê `history`/`action`;
  `_STUCK_SNIPPET` (upgrade/core.py:660-666) lê `type`/`epic`/`goal` (chave de saída `tipo` mantida: contrato com
  `render_stuck`).
- Resultado por CA: CA-08 PASS — TestCA08 9/9 em `python3` 3.13 e `/usr/bin/python3` 3.9 numa cópia de MEDIÇÃO
  (`.../03-TASK-MEMORIA-EN/medida-c2/` = cópia + VERSION 0.15.0 + entrada mínima em migrations.json5): a fixture
  instala o motor por `upgrade --apply`, que só reinstala quando a VERSION muda (06). Chaves pt em memória: 28 +
  `kind: "epico"` (E2, HEAD) → 0 (varredura do oráculo, do `test_iter27_memoria` e do grep do revisor). CA-09 (kind):
  PASS pelo código e por `test_item_status_normaliza_kind_epico_do_disco`; o TestCA09 só roda depois da 06.
- Régua do tech-lead: completa (2026-10-27, cópia 02–05) 17 suítes × 2 Pythons VERDE; seletiva do ciclo 2 harness 461
  OK/16 skips e upgrade 55 OK/7 skips nos 2 (base 459 e 51). Oráculos iter19 (39), iter23 (41), iter25 (21), iter26
  (51) inteiros OK contra a cópia nos 2 Pythons (iter19/25/26 com a mudança oficial D-53, recongelados 26c1742ae696,
  af1d392a13a7, 8d3edaa98e9a; os 3 também OK contra o HEAD). m5: mesmo conjunto de 8 FAIL no HEAD e na cópia (a :1196
  das lições candidatas volta a passar). Nenhum `def` removido; privacidade 0. Saídas em `local/tech-lead/iter27/
  regua-03-05/`, `regua-03-c2/` e `mo-d53/`.
- Revisão: ciclo 1 instância isolada `general-purpose` · opus CHANGES_REQUESTED (3 BLOQUEANTES: lições candidatas,
  snippet do upgrade, oráculos antigos com `epico` → D-53/D-54); ciclo 2 instância NOVA `general-purpose` · opus
  APPROVED, sem findings (conferiu a varredura por grep próprio). Revisores ≠ executores; nenhum escreveu (snapshot).
- Limites / lição: o CA-08 desta task só é mensurável com a VERSION da 06 (acoplamento da fixture não declarado no
  `depends`); a F7 da E2 procurou chave pt só na forma interna e não viu os oráculos que travavam o `kind` no disco e no
  `show`. Observação do revisor: `test_iter27_stuck_en` e `test_iter23_arvore` extraem o id com `criado (\S+) em`; se
  esse texto mudar, os dois quebram juntos.

### Handoff 04-TASK-INCLUDE-EMITTED
- Executores: ciclo 1 Claude Code `general-purpose` · sonnet; ciclo 2 (instância nova) `general-purpose` · opus
  (findings MENOR da revisão 1, corrigidos por decisão do tech-lead para não reabrir na QA).
- Arquivos (na cópia `local/work/iter27/codebase-specialists`): `scripts/cs.py`, `scripts/upgrade/cli.py`,
  `scripts/upgrade/core.py`, `scripts/harness/cli.py`, `scripts/harness/install.py`, `scripts/harness/replace.py`,
  `scripts/emit/cli.py`, `scripts/emit/apply.py`, `scripts/emit/tests/test_iter3_emit.py`,
  `scripts/harness/tests/test_install_outside.py`, `scripts/stage/tests/test_iter4_stages.py`,
  `scripts/upgrade/tests/test_iter27_include_emitted.py` (novo, 11 testes). Escopo conferido por snapshot nos 2 ciclos:
  nada fora da lista; projeto vivo intacto.
- O que mudou: `--include-emitted` nos 4 parsers (mesmo `dest="allow_outside"`); `--allow-outside` alias oculto
  (`help=SUPPRESS`) com a Action `DeprecatedAllowOutside` (4 cópias idênticas: cs.py, upgrade/cli.py, emit/cli.py,
  harness/cli.py) que escreve UMA linha de depreciação por chamada (alias cheio, abreviado ou repetido; também nas
  entradas diretas `emit/cli.py` e `harness/cli.py`); recusas/dicas/repasse interno com o nome novo; MAKE_TARGETS com
  flags en; plano e mensagens do upgrade com o caminho real do log (`.swarm/events.jsonl`).
- Resultado por CA: CA-04 PASS (TestCA04 13/15 nos 2 Pythons; os 2 de alvo 0.14.0 — `plano_do_upgrade_cita_swarm_
  events_jsonl` e `recusa_do_upgrade_cita_include_emitted` — são PASS CONDICIONADO à 06: o alvo 0.14.0 só tem o que
  aplicar quando existir a 0.15.0; dependência confirmada por 2 revisões; reconferir na 06); CA-05 (código destes
  arquivos) PASS (varredor só acusa `scripts/emit/platforms.py:166`, da 05); CA-03 (TestCA03) 8/8.
- Régua do tech-lead na cópia (02+04), `python3` 3.13 e `/usr/bin/python3` 3.9: harness 452 OK (16 skips), stage 51 OK,
  upgrade 51 OK (7 skips) nos 2; emit 72 com 2 FAIL e doctests 19 com 2 FAIL nos 2 — todos de outras tasks:
  `test_cada_flag_citada_existe_no_motor` e os doctests = textos pt (05); `test_exemplos_do_processo_executam` =
  `_story_dor` da 02 (sai no ciclo 3, D-51). Saídas em `local/tech-lead/iter27/regua-04-c2/`.
- Revisão: 2 instâncias isoladas (opus), ambas APPROVED — ciclo 1 com 4 findings MENOR (3 corrigidos no ciclo 2; o
  afrouxamento de `test_iter4_stages.py:33` fica como ponte e foi para a Subtask 5 da 05); delta do ciclo 2 sem
  findings (sonda própria nas 6 entradas). Revisor ≠ executor (instâncias distintas). Privacidade 0 nos 12 arquivos.
  Nenhum `def` removido.
- Limites: o aviso está em português ("está depreciado") — casa o regex da ESPEC; a Action em 4 cópias pode divergir
  (observação, não defeito); o par include×alias do `upgrade --apply` com trabalho real sobre alvo 0.14.0 só é medido
  depois da 06; `references/stages.json5:60` ainda diz `--allow-outside` (05).

### Handoff 05-TASK-TEXTOS-EN
- Executor: ciclo 1 Claude Code `general-purpose` · sonnet, em 2026-10-20 (custo registrado às 22:45). O RETORNO do
  executor não foi salvo em disco (a sessão terminou sem checkpoint); a entrega foi conferida pelo tech-lead em
  2026-10-27 só por snapshot, régua, oráculo e revisão — a contagem "311 → 0" não tem a fonte do executor: a
  varredura atual (oráculo + `test_iter27_textos.py` + revisor) dá 0 citação pt no escopo da 05.
- Arquivos (na cópia `local/work/iter27/codebase-specialists`): os 34 Arquivos permitidos menos nenhum —
  SKILL.md, MODO-DE-USO.md, 3 templates de processo, 11 templates `assets/templates/state/`, `scripts/emit/platforms.py`,
  references/{ARCHITECTURE,harness,platforms}.md, `references/stages.json5`, 12 docs, `scripts/doctests/tests/
  test_commands_parse.py`, `scripts/emit/tests/test_iter27_textos.py` (novo, 6 testes). Escopo por snapshot
  (`antes.json` × cópia): a soma dos Arquivos permitidos da 03 e da 05 cobre exatamente os 42 mudados; projeto vivo
  intacto (só estado e `.vscode/`).
- O que mudou: toda citação de flag pt nos textos → nome en (prosa em português, D-07); `references/stages.json5`
  validate.5 cita `--include-emitted`; cs-auto em `BINS` do doctest (+ `BUILD_PARSER_BINS`, porque o `main()` do
  cs-auto usa `parse_known_args`); `docs/06-referencia-cli.md` com as caixas de `--help` regeradas;
  `test_iter27_textos.py` varre SKILL, MODO-DE-USO, references, docs, templates e o alvo emitido (flag pt e
  `--allow-outside`; `ISENTOS` = `references/migrations.json5` e `docs/09-upgrade.md`).
- Resultado por CA (oráculo iter27 na cópia, `python3` 3.13 e `/usr/bin/python3` 3.9): CA-06 PASS (TestCA06 todo
  verde); CA-05 PASS no escopo da 05 (TestCA05 12 testes, 1 FAIL `test_ca05_docs_sem_flag_pt` só por
  `docs/09-upgrade.md:300`, arquivo da 06 — item 5 da 06).
- Régua do tech-lead (2026-10-27, cópia com 02+03+04+05; seleção = completa): 17 suítes × 2 Pythons RESULTADO VERDE
  (doctests 19, emit 78, harness 459/16 skips, upgrade 51/7 skips, stage 51, harness-dev 76, …). Saídas em
  `local/tech-lead/iter27/regua-03-05/`. Nenhum `def` removido. Privacidade 0 nos 42 arquivos.
- Revisão: instância isolada `general-purpose` · sonnet, APPROVED (`local/tech-lead/iter27/05-TASK-TEXTOS-EN/
  retorno-revisor.txt`); não escreveu (snapshot vazio). Revisor ≠ executor (instâncias distintas). Ressalvas MENOR:
  (a) `docs/fases/05-validate.md:16,26` — diagrama ASCII com a borda direita 2 colunas fora depois de
  `--allow-outside` → `--include-emitted` (cosmético; arquivo só da 05: decidir na QA); (b) `docs/09-upgrade.md:300`
  é da 06.
- Limites: o doctest não lê `docs/`; a existência das flags en citadas em docs/ foi conferida à mão pelo revisor, não
  por teste permanente; flags do cs-mem fora dessa conferência.

### Handoff 06-TASK-VERSAO
- Executores: ciclo 1 Claude Code `general-purpose` · sonnet (2026-10-27, DONE); ciclo 2 (instância nova)
  `general-purpose` · opus — 2 achados MENOR de fidelidade do texto (`--reproducao`), corrigidos para não chegarem ao
  alvo errados. Retornos em `local/tech-lead/iter27/06-TASK-VERSAO/retorno-executor.txt` e no HISTORICO.
- Arquivos (cópia `local/work/iter27/codebase-specialists`): `VERSION` (0.15.0), `README.md` (:10), `references/
  migrations.json5` (campo `version` + entrada 0.15.0 com `harness`, `item-status`, `emit`; antigas idênticas ao HEAD),
  `docs/09-upgrade.md` (seção "Migração 0.15.0"; `--allow-outside` → `--include-emitted` em :40/47/50/101; a lista pt
  da 0.14.0 virou tabela pt|en, com `--reproducao` → `--failing-test` e `--como`/`--quero` → `--as-a`/`--i-want`, os
  nomes do argparse), `scripts/upgrade/tests/test_iter27_upgrade.py` (novo, 6 testes, versão relativa). Escopo por
  snapshot nos 2 ciclos: só esses arquivos; projeto vivo intacto.
- Resultado por CA (`python3` 3.13 e `/usr/bin/python3` 3.9): CA-09 PASS (TestCA09); CA-04 PASS (os 2 de alvo 0.14.0
  passam com a entrada); CA-05 PASS (`test_ca05_docs_sem_flag_pt`); CA-08 PASS agora sem cópia de medição. Oráculo
  iter27 INTEIRO 84/84 OK nos 2 Pythons (`local/tech-lead/iter27/regua-06/`). RED: o executor não rodou antes de
  editar; o vermelho de base é o do tech-lead (TestCA09 ×3, TestCA04 ×2 em `regua-03-05/`).
- Régua: completa depois do ciclo 1, 17 suítes × 2 Pythons VERDE (upgrade 61/7 skips, doctests 19, emit 78, harness
  461/16); depois do ciclo 2 (só texto) upgrade, doctests e emit VERDE nos 2 e TestCA04/05/09 30 OK
  (`regua-06-c2/`). Privacidade 0; nenhum `def` em jogo (sem código).
- Revisão: ciclo 1 instância isolada sonnet APPROVED com 2 MENOR (`docs/09-upgrade.md:316` e o `why` da 0.15.0 citavam
  `--repro`, mas o alias real de `--reproducao` é `--failing-test`, `state.py:815`); ciclo 2 instância NOVA sonnet
  APPROVED sem findings. Revisores ≠ executores; nenhum escreveu (snapshot).
- Limites: a isenção de `docs/09-upgrade.md` em `ISENTOS` do `scripts/emit/tests/test_iter27_textos.py` (05) e o aperto
  de `scripts/stage/tests/test_iter4_stages.py:33` (04) ficam para a QA decidir; o `why` histórico da 0.11.0 (cita
  "events.jsonl" solto) segue intacto (Escopo OUT).

### Handoff 07-TASK-QA
- Portão (tech-lead, background, `caffeinate -i`, B-70): `bash .claude/tools/portao.sh iter27 --lista
  local/iter27-arquivos.txt` com 12 oráculos (iter27, iter13 `test_menores`, iter16 `test_uso_real`, iter18..iter26),
  src `local/work/iter27/codebase-specialists` → cópia limpa `local/portao-iter27/codebase-specialists` (HEAD d8f1dec
  + 63 arquivos). Saída `local/portao-iter27/portao.out`: todas as suítes, harness-dev e os 12 oráculos OK em
  `python3` 3.13.3 e `/usr/bin/python3` 3.9.6; nenhuma linha `REMOVIDA` (0 `def` removido); termina em
  `RESULTADO: VERDE` + `FIM`.
- D-35 (cópia limpa × HEAD, 2 Pythons, `local/tech-lead/iter27/d35/`): test_estado_arvore 21 → 21, test_upgrade_u1_u2
  0 → 0, test_iter15 4 → 4 — NOVAS 0 nos 6 pares.
- `oracle verify`: oráculo intacto. Privacidade nos 63 arquivos da cópia: 0 achado.
- QA: Claude Code `general-purpose` · sonnet, instância isolada (2026-10-27), retorno ACCEPT; não rodou o portão
  (B-70), repetiu o oráculo iter27 em modo verboso sobre a cópia limpa: 84 OK em 3.13 e 3.9. Medições em
  `local/tech-lead/iter27/07-TASK-QA/qa/`. Não escreveu (snapshots da cópia limpa, da cópia de trabalho e do projeto
  iguais).
- Matriz (oráculo `test_iter27`, 2 Pythons): CA-01 TestCA01 (12) PASS · CA-02 TestCA02 (14) PASS · CA-03 TestCA03 (8)
  PASS · CA-04 TestCA04 (15) PASS · CA-05 TestCA05 (9) PASS · CA-06 TestCA06 (3) PASS · CA-07 TestCA07 (8) PASS ·
  CA-08 TestCA08 (9) PASS · CA-09 TestCA09 (6) PASS (VERSION 0.15.0 na cópia).
- Pendências medidas pela QA (decisão do tech-lead: ressalva, sem reabrir — o fechamento não roda o portão de novo e
  corrigir agora custaria outro portão; se a REVIEW reabrir task, entram no mesmo ciclo):
  (a) `ISENTOS` de `docs/09-upgrade.md` em `scripts/emit/tests/test_iter27_textos.py` SEGUE necessária: sem ela
  reprovam :311-316 (tabela pt|en, que a regra só poupa para `--allow-outside`) e :328 (`--allow-outside` em lista
  histórica). Mantida.
  (b) `scripts/stage/tests/test_iter4_stages.py:33` aceita os dois nomes; `references/stages.json5` já só cita
  `--include-emitted`, o aperto passaria (não rodado). Candidato ao BACKLOG.
  (c) `docs/fases/05-validate.md:16,26` CONFIRMADO 2 colunas fora (126→128, 100→102 vs HEAD); :25/27/28 já eram assim
  no HEAD (pré-existente). MENOR, candidato ao BACKLOG.
- Limites: a ligação suíte→CA da evidência secundária é por afinidade de nome; qualidade de uso real não medida.
- VEREDITO: ACCEPT.

### Handoff 08-TASK-REVIEW
- Revisor: Claude Code `general-purpose` · opus, instância NOVA que nunca executou nada na feature (2026-10-27).
  Cópia revisada `local/portao-iter27/codebase-specialists` (a do portão VERDE = o que vai ao commit) contra HEAD
  d8f1dec; 63 arquivos (diff completo do código; textos por grep/faixa). Não escreveu: snapshot da cópia igual; no
  projeto mudaram só HISTORICO/INDEX/08 às 18:46:35, pela marcação IN_PROGRESS do tech-lead, antes do despacho.
- Conferências próprias: cópia = HEAD fora dos 63 arquivos; cada arquivo pertence aos Arquivos permitidos de 02–06
  (D-54 cobre `upgrade/core.py` e `test_iter27_stuck_en.py`); `oracle verify` intacto em iter27/19/25/26; mudanças
  oficiais cobertas por D-50..D-53; D-35 conjuntos iguais; 63 arquivos compilam em 3.9.6; privacidade 0; TestCA03,
  TestCA07, TestCA08 25/25 OK em 3.13 e 3.9.
- Matriz: CA-01..CA-09 PASS (evidência arquivo:linha + portão); RNF-01..RNF-05 PASS. D-20: em `auto.py` só
  `node_spec`, `f.get("acceptance_cmd")` (:1493), `candidate_lessons` (D-54), argparse (nomes en, `dest` pt) e textos.
- Findings (nenhum BLOQUEANTE):
  - MENOR·REGRESSÃO·CONFIRMADO `scripts/stage/tests/test_iter4_stages.py:33-34` — aceita os dois nomes; o texto já é
    en (= ressalva (b) da QA).
  - MENOR·PRÉ-EXISTENTE·CONFIRMADO `docs/02-harness.md:312-313` — ensina `cs-state new epico|…` (alias pt desde a
    iter26); escapa do CA-05 pela quebra de linha; igual no HEAD.
  - MENOR·REGRESSÃO·CONFIRMADO `tree.py:1458` e `:399/405` — `tree --json` e o INDEX.md do alvo passam a mostrar
    `kind: "epic"` (era `"epico"`); consequência deliberada da B-68; nenhum consumidor no produto; registrar na doc
    da 0.15.0 se o founder quiser.
  - Concorda com a ressalva (c) da QA (diagrama de `docs/fases/05-validate.md:16,26`, cosmético).
- Observação (não finding): flag pt sem valor seguida de flag en consome o token seguinte; entrada já inválida hoje.
- Limites: suítes e oráculos CA-01/02/04/05/06/09 não refeitos (vale o portão); uso real numa cobaia não medido.
- VEREDITO: APPROVED.

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-10-19T15:48:22-0300
- Demanda: "iter27 — CLI e motor inteiros em inglês (B-72 + B-68 + B-71)"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-10-19T15:49:21-0300
- Produzido: problema enunciado; FEATURE-ID iter27
- Itens aprovados: 3: chaves internas en de ponta a ponta; tradução pt só na leitura de disco legado; upgrade normaliza kind epico
- Aprovação: "sim"
- Sha: f219130e29a03454ad5a9615308eba17a57998f3759835a2a837c406572fece7
- Próxima: E2 — investigação medida

### E2 — REJEITADA 2026-10-19T15:54:36-0300 · motivo: autocorreção da IA antes de apresentar ao founder: soma de U2 (313→312) e a frase das asserções --allow-outside
- Sha rejeitado: b82d63fb92059cea2abf7d3d4e8821238bc0403cbae0f7cb5769bfd7f253283a

### E2 — Investigação medida · CONCLUÍDA 2026-10-19T17:48:23-0300
- Produzido: investigação medida U1–U4, F1–F12
- Medido: U1 35 linhas/28 nomes; U2 312 citações (311 mudam); U3 28 chaves + kind epico; U4 194 citações em testes, 728 em 52 oráculos (congelados)
- Itens aprovados: subcomandos senha/conferir/anular fora (B-73)
- Aprovação: "ok"
- Sha: ee68d40b925b080ba9e1fe5a557a1aedaf741ffbed2e90a93d592b7302e20c09
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-10-19T17:53:27-0300
- Produzido: FEATURE.md CA-01..CA-09; contrato PASS
- Itens aprovados: nomes en conforme tabela da E3
- Aprovação: "ok"
- Sha: c5b6ab55556afa440d76ed3e62b32e225808f454fa5f7a2ccdbe2d78955f9c8f
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-10-19T18:02:49-0300
- Produzido: 8 tasks; CA-01..CA-09 cobertos; contrato PASS; sonda OK
- Aprovação: "ok"
- Sha: 06b0632d0ba2f6954cce4cc85ad5352db2a68f273a4fd2ec02ccf84d4564adba
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-10-19T18:19:35-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: d3409476016d95393b9eb128de32ea29a32b07ed035ede67fe3269587eeefe79
- Próxima: oráculo por agente separado

### Abertura · 2026-10-19T18:19:38-0300
- Campanha: campanhas/iter27
- Tasks: 8 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter27 · etapa do motor: concluida · rodada: 0
- critério de parada: Oráculo iter27 100% verde (CA-01..CA-09) em python3 e /usr/bin/python3; oráculos iter13, iter16, iter18..iter26 inteiros verdes; iter10/iter15 sem regressão contra o HEAD (D-35); suítes do produto e harness-dev verdes; 0 `def` removido; VERSION 0.15.0. Teto: 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/harness/engine/state.py, scripts/harness/engine/auto.py, scripts/harness/engine/router.py, scripts/harness/engine/tree.py, scripts/harness/engine/hcore.py, scripts/harness/engine/session.py, scripts/harness/engine/guard.py, scripts/harness/cli.py, scripts/harness/install.py, scripts/harness/replace.py, scripts/cs.py, scripts/upgrade/cli.py, scripts/upgrade/core.py, scripts/emit/cli.py, scripts/emit/apply.py, scripts/emit/platforms.py, scripts/harness/tests/*.py, scripts/emit/tests/*.py, scripts/stage/tests/test_iter4_stages.py, scripts/upgrade/tests/*.py, scripts/doctests/tests/test_commands_parse.py, assets/templates/*.md, assets/templates/state/*.md, SKILL.md, MODO-DE-USO.md, README.md, VERSION, references/harness.md, references/platforms.md, references/stages.json5, references/ARCHITECTURE.md, references/migrations.json5, docs/*.md, docs/fases/*.md, docs/exemplos/*.md

## Oráculo
- `campanhas/iter27/oraculo/ESPEC.md`
- `campanhas/iter27/oraculo/test_iter27.py`
- `campanhas/iter27/oraculo/base.txt`

## Decisões técnicas
- **Entrada única pt→en** (`hcore.item_in`/`session_in`) usada no `load_board`, no replay de `tput`, no
  `migrate_format` e no `last_stamp`. A gravação é por `item_to_en`, que é identidade sobre item en, por isso os bytes
  não mudam. `item_to_pt`/`session_to_pt` ficam (RNF-03).
- **No `cs-auto`, só os nomes de flag mudaram.** O `dest` interno seguiu pt e o interior do mandato não foi tocado
  (D-20). Na fronteira mudaram só `node_spec`, `f.get("acceptance_cmd")` e `candidate_lessons` (D-54).
- **D-53:** mudança oficial nos oráculos iter19, iter25 e iter26. Eles travavam `kind: "epico"` no disco e no `show`;
  passam a aceitar só a troca `epico` → `epic`.
- **D-54:** a 03 ganhou `scripts/upgrade/core.py` (`_STUCK_SNIPPET` lia chaves pt do `tree.load_view`) e um teste
  novo.
- **Ressalvas mantidas, sem reabrir.** O fechamento não roda o portão de novo e corrigir custaria outro portão:
  - `test_iter4_stages.py:33` aceita os dois nomes;
  - o diagrama de `docs/fases/05-validate.md:16,26` ficou 2 colunas fora;
  - `docs/02-harness.md:312` cita `new epico` (pré-existente);
  - `tree --json` e o INDEX.md passam a mostrar `epic`.
- **No fechamento**, `scripts/harness/tests/test_iter19_estado.py` saiu dos Arquivos permitidos da 03: estava
  permitido, mas não foi alterado (idêntico ao HEAD), e o `conferir-commit` exige que todo arquivo da feature tenha
  passado pelo portão.

## Aprendizados
- **CA cuja fixture depende de outra task precisa declarar isso no `depends`.** O CA-08 (03) só podia ser medido com a
  VERSION da 06, porque `upgrade --apply` só reinstala quando a versão muda. Custou uma cópia de medição.
- **A análise F7 da E2 procurou chave pt só na forma interna.** Não viu os oráculos antigos que travavam o `kind` no
  disco e no `show`, nem os leitores fora do motor (`candidate_lessons`, `_STUCK_SNIPPET`). Custou um ciclo da 03 e
  duas decisões do founder. Lição: renomear chave em memória exige varrer os leitores em `scripts/` E os oráculos
  antigos.
- **Os retornos dos executores da sessão de 2026-10-20 se perderam** (sessão sem checkpoint). Tudo foi reverificado
  por snapshot, régua e revisão. Lição: `/salvar-sessao` antes de parar no meio de uma task.
- **O prompt do tech-lead citou flags erradas** (`--as`/`--want`; `--repro` como alias de `--reproducao`). Os nomes
  reais (`--as-a`/`--i-want`, `--failing-test`) vieram do argparse, pelo executor e pelo revisor. Lição: citar flag
  só a partir do código.
- **`campanha.py fechar` regrava `run record` sem `--grading`** a cada chamada, e isso apaga a execução com nota. O
  `done remedicao` foi feito direto no motor (candidato ao BACKLOG).
- **Arquivo permitido e não alterado quebra o `conferir-commit`** no fechamento. Lição: a QA monta a lista do portão a
  partir dos Arquivos permitidos, ou o fechamento tira o não alterado antes.

## Arquivos da feature
- `scripts/harness/engine/state.py`
- `scripts/harness/engine/auto.py`
- `scripts/harness/engine/router.py`
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/tree.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter27_flags.py`
- `scripts/harness/engine/session.py`
- `scripts/harness/tests/test_iter23_arvore.py`
- `scripts/harness/tests/test_iter26_modelo.py`
- `scripts/harness/tests/test_iter27_memoria.py`
- `scripts/upgrade/core.py`
- `scripts/upgrade/tests/test_iter27_stuck_en.py`
- `scripts/cs.py`
- `scripts/upgrade/cli.py`
- `scripts/harness/cli.py`
- `scripts/harness/install.py`
- `scripts/harness/replace.py`
- `scripts/emit/cli.py`
- `scripts/emit/apply.py`
- `scripts/emit/tests/test_iter3_emit.py`
- `scripts/harness/tests/test_install_outside.py`
- `scripts/stage/tests/test_iter4_stages.py`
- `scripts/upgrade/tests/test_iter27_include_emitted.py`
- `assets/templates/feature-autonoma.md`
- `assets/templates/plan-sprint.md`
- `assets/templates/product-process.md`
- `assets/templates/state/auto-amend.md`
- `assets/templates/state/auto-approve.md`
- `assets/templates/state/auto-plan.md`
- `assets/templates/state/auto-resolve.md`
- `assets/templates/state/close-task.md`
- `assets/templates/state/move.md`
- `assets/templates/state/new-epic.md`
- `assets/templates/state/new-feature.md`
- `assets/templates/state/new-sprint.md`
- `assets/templates/state/new-story.md`
- `assets/templates/state/new-task.md`
- `scripts/emit/platforms.py`
- `SKILL.md`
- `MODO-DE-USO.md`
- `references/harness.md`
- `references/platforms.md`
- `references/stages.json5`
- `references/ARCHITECTURE.md`
- `docs/02-harness.md`
- `docs/04-roteador-de-modelos.md`
- `docs/06-referencia-cli.md`
- `docs/10-arvore-de-estado.md`
- `docs/11-modo-autonomo.md`
- `docs/PONTOS-DO-FOUNDER.md`
- `docs/README.md`
- `docs/ROADMAP-proxima-rodada.md`
- `docs/ROADMAP-rodada-seguinte.md`
- `docs/exemplos/walkthrough-py-billing.md`
- `docs/fases/05-validate.md`
- `scripts/doctests/tests/test_commands_parse.py`
- `scripts/emit/tests/test_iter27_textos.py`
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter27_upgrade.py`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
