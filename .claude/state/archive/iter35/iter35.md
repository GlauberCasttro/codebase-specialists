# iter35 — Árvore canônica do harness no alvo (o rastro da fábrica sai do repositório)

## Resumo
A iter35 (0.21.0) deixa no alvo só a árvore canônica do harness (D-92): `motor/`, `.engine/`, `projeto/` e
`trabalho/`. O rastro da fábrica sai do repositório para uma pasta por alvo, `~/.codebase-specialists/<nome>-<hash do
caminho real>/` (ou `CS_FABRICA_DIR`). O rastro são sondas, painel, etapas, cartões, roteiros, entrevista, derivação,
manifesto do emit, `sanitize.json5`, cópia do exame e backups. A escrita fica travada a `<alvo>/.swarm/` e à pasta da
fábrica daquele alvo. O veredito curto do exame e do painel vai para `projeto/aprovacoes/`. Inventário e grafo vão para
`projeto/conhecimento/`, e a busca dá o mesmo resultado na mesma ordem. O emit para de escrever `fonte/`. O upgrade move
o rastro de um alvo 0.19.x para a fábrica, com backup, preserva o resto byte a byte e não recria zona em alvo podado à
mão. A conferência do instalado e a validação do pacote passam a usar a mesma regra (B-130).

Medido no portão VERDE (2026-12-28, HEAD 23a1bae + 154 arquivos): oráculo test_iter35 44/44 nos 2 Pythons; base no
HEAD 027af0b: 17/44. Na `.swarm` do alvo-fixture, HEAD 124 arquivos / 1.063.666 B → 59 / 940.116 B; o rastro (31 /
63.997 B) fica na pasta da fábrica, fora do repositório. QA ciclo 7 ACCEPT, Review isolada ciclo 6 APPROVED.

## Critérios de aceite
### CA-01 — Alvo novo só com a árvore canônica
DADO um alvo sintético sem `.swarm/`, QUANDO roda o fluxo da
  fábrica até `emit` e `harness install` para claude-code, ENTÃO todo caminho sob `.swarm/` pertence à árvore D-92
  (`motor/`, `.engine/`, `projeto/{time.json5,execucao.json5,fatos/,conhecimento/,aprovacoes/}`,
  `trabalho/{backlog,estado,arquivo,memoria,sessao,eventos.jsonl,INDICE.md}`) e não existem `regeneracao/`, `fonte/`,
  `docs/`, `trabalho/temporario`, `trabalho/copias`, `sanitize.json5` nem `LEIA-ME.md`.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA01`

### CA-02 — O rastro da fábrica vai para a pasta da fábrica
DADO o mesmo fluxo, QUANDO a fábrica grava sondas,
  painel, etapas, cartões, roteiros, entrevista, derivação, manifesto, `sanitize.json5`, a cópia do exame e os
  backups, ENTÃO eles existem em `~/.codebase-specialists/<nome>-<hash>/` (ou em `CS_FABRICA_DIR`), nada disso existe no
  alvo, e `projeto/aprovacoes/` tem o veredito curto do exame e do painel (agente, nota, decisão, data).
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA02`

### CA-03 — Nenhuma inteligência perdida
DADO um alvo com inventário e grafo, QUANDO `cs-memoria buscar` roda com as
  mesmas consultas antes e depois da mudança de lugar (inventário e grafo em `projeto/conhecimento/`), ENTÃO devolve
  os mesmos resultados, na mesma ordem.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA03`

### CA-04 — Upgrade limpa sem perder nada e não recria
DADO um alvo no layout 0.19.x com o rastro dentro, QUANDO
  roda `cs.py upgrade`, ENTÃO o rastro é movido para a pasta da fábrica (com backup), inventário e grafo vão para
  `projeto/conhecimento/`, `trabalho/{memoria,arquivo,sessao}`, `projeto/{fatos,aprovacoes}` e o resto da árvore ficam
  idênticos byte a byte, o exit é 0, um segundo upgrade não muda nada, e um upgrade sobre alvo já podado à mão sai com
  exit 0 sem recriar nada.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA04`

### CA-05 — O runtime funciona sem o rastro
DADO um alvo só com a árvore canônica, QUANDO rodam `cs.py harness
  selftest`, `cs-estado validar --strict`, o relatório de sessão e `cs.py verify`, ENTÃO todos passam lendo só a
  árvore (aprovações em `projeto/aprovacoes/`) e nenhum recria zona fora dela.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA05`

### CA-06 — Emit sem `fonte/`
DADO um time derivado, QUANDO `emit` e `emit validate` rodam para as 4 plataformas,
  ENTÃO o G7 fica verde, `fonte/` não é escrita, as pastas nativas de cada plataforma escolhida saem como hoje e
  `projeto/contexto/` só existe quando o Codex foi escolhido.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA06`

### CA-07 — A escrita fora do alvo só vai para a pasta da fábrica
DADO a trava de escrita da fábrica, QUANDO um
  estágio tenta gravar fora de `<alvo>/.swarm/` e fora da pasta da fábrica daquele alvo (outro alvo, `..`, symlink),
  ENTÃO recusa com erro e não grava.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA07`

### CA-08 — Uma pasta da fábrica por alvo
DADO dois alvos com o mesmo nome em caminhos diferentes, QUANDO a fábrica
  roda nos dois, ENTÃO cada um tem a sua pasta (`<nome>-<hash do caminho real>`) e um nunca lê o rastro do outro.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA08`

### CA-09 — O instalado e o pacote conferem pela mesma regra (B-130)
DADO o pacote que leva `scripts/<pkg>/tests`
  e `evals/reference` (B-113), QUANDO a conferência do instalado (`.claude/tools/_comum.sh`, usada por `instalar.sh
  --check`) e a validação do pacote (`package_validar.py`) olham a mesma árvore, ENTÃO as duas aceitam e recusam o
  mesmo (aceitam `scripts/<pkg>/tests` e `evals/reference`; recusam `.claude`, `campanhas`, `local`, `tests/` na
  raiz, `evals/tests` e `evals/` solto), e a varredura de nomes internos do pacote roda num teste do harness-dev
  sobre a árvore empacotada (um teste empacotado que cita documento interno é acusado no portão, não só no /install).
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA09`

## Linha do tempo
- 2026-12-09T23:06:44-0300 · inicio E0
- 2026-12-09T23:07:13-0300 · proposta E1
- 2026-12-09T23:07:44-0300 · aprovacao E1
- 2026-12-09T23:10:14-0300 · proposta E2
- 2026-12-09T23:10:35-0300 · aprovacao E2
- 2026-12-09T23:18:21-0300 · proposta E3
- 2026-12-09T23:19:11-0300 · aprovacao E3
- 2026-12-09T23:21:34-0300 · proposta E4
- 2026-12-09T23:25:03-0300 · aprovacao E4
- 2026-12-09T23:25:12-0300 · proposta E5
- 2026-12-10T18:18:33-0300 · aprovacao E5
- 2026-12-10T21:39:15-0300 · abertura abertura
- [NOTA] 2026-12-10T21:39:15-0300 — Abertura da feature iter35
- [NOTA] 01-TASK-ORACULO — 2026-12-14T21:45:04-0300
- [PASS] 01-TASK-ORACULO — 2026-12-14T22:19:37-0300
- [NOTA] 02-TASK-PASTA-FABRICA — 2026-12-24T21:28:44-0300
- [NOTA] 13-TASK-CONFERENCIA-INSTALADO — 2026-12-24T21:28:44-0300
- [NOTA] plano — D-104 (2026-12-24)
- [PASS] 13-TASK-CONFERENCIA-INSTALADO — 2026-12-25T00:29:11-0300
- [NOTA] 02 — revisor isolado (opus) APPROVED com 4 MENORES (2026-12-25)
- [PASS] 02-TASK-PASTA-FABRICA — 2026-12-25T01:14:28-0300
- [NOTA] 03-TASK-SONDAS-PAINEL — 2026-12-25T01:16:06-0300
- [NOTA] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T01:16:06-0300
- [PASS] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T01:22:20-0300
- [NOTA] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T01:25:33-0300
- [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-25T01:30:04-0300
- [NOTA] 04-TASK-ESTAGIOS-FABRICA — 2026-12-25T01:30:23-0300
- [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-25T01:50:47-0300
- [NOTA] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T01:51:09-0300
- [REJECT] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T02:32:08-0300
- [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T02:53:00-0300
- [NOTA] D-105 — 2026-12-25T18:05:37-0300
- [NOTA] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T18:07:56-0300
- [REJECT] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T19:00:32-0300
- [REJECT] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T19:00:32-0300
- [PASS] 06-TASK-INVENTARIO-MEMORIA — 2026-12-25T19:06:07-0300
- [PASS] 07-TASK-EMIT-SEM-FONTE — 2026-12-25T19:26:57-0300
- [NOTA] 08-TASK-INSTALL-ARVORE — 2026-12-25T19:27:35-0300
- [REJECT] 08-TASK-INSTALL-ARVORE — 2026-12-25T20:27:21-0300
- [PASS] 08-TASK-INSTALL-ARVORE — 2026-12-25T21:26:36-0300
- [NOTA] 09-TASK-UPGRADE-LIMPA — 2026-12-25T21:27:41-0300
- [PASS] 09-TASK-UPGRADE-LIMPA — 2026-12-25T22:12:03-0300
- [NOTA] 10-TASK-DOCS-VERSAO — 2026-12-25T22:12:18-0300
- [REJECT] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T22:26:32-0300
- [REJECT] 09-TASK-UPGRADE-LIMPA — 2026-12-25T22:26:32-0300
- [REJECT] 10-TASK-DOCS-VERSAO — 2026-12-25T22:43:05-0300
- [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-25T22:43:40-0300
- [PASS] 09-TASK-UPGRADE-LIMPA — 2026-12-25T22:43:40-0300
- [PASS] 10-TASK-DOCS-VERSAO — 2026-12-25T22:52:06-0300
- [NOTA] 11-TASK-QA — 2026-12-25T22:52:45-0300
- [REJECT] 11-TASK-QA — 2026-12-26T18:24:13-0300
- [REJECT] 02-TASK-PASTA-FABRICA — 2026-12-26T18:38:00-0300
- [REJECT] 08-TASK-INSTALL-ARVORE — 2026-12-26T18:38:00-0300
- [NOTA] D-106 — 2026-12-26T18:40:24-0300
- [NOTA] mudança oficial D-106 preparada — 2026-12-26T18:51:47-0300
- [REJECT] 03-TASK-SONDAS-PAINEL — 2026-12-26T18:52:53-0300
- [REJECT] 04-TASK-ESTAGIOS-FABRICA — 2026-12-26T18:52:53-0300
- [PASS] 02-TASK-PASTA-FABRICA — 2026-12-26T19:26:47-0300
- [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-26T19:26:47-0300
- [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-26T19:26:47-0300
- [PASS] 08-TASK-INSTALL-ARVORE — 2026-12-26T20:10:06-0300
- [PASS] 11-TASK-QA — 2026-12-26T23:08:04-0300
- [NOTA] 12-TASK-REVIEW — 2026-12-26T23:09:11-0300
- [REJECT] 12-TASK-REVIEW — 2026-12-26T23:26:18-0300
- [REJECT] 05-TASK-VEREDITO-APROVACOES — 2026-12-26T23:26:18-0300
- [REJECT] 07-TASK-EMIT-SEM-FONTE — 2026-12-26T23:26:19-0300
- [REJECT] 08-TASK-INSTALL-ARVORE — 2026-12-26T23:26:19-0300
- [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-27T01:57:15-0300
- [PASS] 07-TASK-EMIT-SEM-FONTE — 2026-12-27T01:57:15-0300
- [PASS] 08-TASK-INSTALL-ARVORE — 2026-12-27T01:57:16-0300
- [NOTA] 11-TASK-QA — 2026-12-27T01:57:25-0300
- [PASS] 11-TASK-QA — 2026-12-27T02:10:55-0300
- [REJECT] 12-TASK-REVIEW — 2026-12-27T02:20:13-0300
- [REJECT] 09-TASK-UPGRADE-LIMPA — 2026-12-27T02:20:13-0300
- [NOTA] 11-TASK-QA — 2026-12-27T02:20:13-0300
- [REJECT] 03-TASK-SONDAS-PAINEL — 2026-12-27T09:39:41-0300
- [REJECT] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T09:39:41-0300
- [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-27T11:55:02-0300
- [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T11:55:02-0300
- [PASS] 09-TASK-UPGRADE-LIMPA — 2026-12-27T11:55:02-0300
- [PASS] 11-TASK-QA — 2026-12-27T12:15:39-0300
- [REJECT] 12-TASK-REVIEW — 2026-12-27T12:22:43-0300
- [REJECT] 03-TASK-SONDAS-PAINEL — 2026-12-27T12:22:43-0300
- [NOTA] 11-TASK-QA — 2026-12-27T12:22:44-0300
- [PASS] 03-TASK-SONDAS-PAINEL — 2026-12-27T13:59:58-0300
- [PASS] 11-TASK-QA — 2026-12-27T14:13:52-0300
- [REJECT] 12-TASK-REVIEW — 2026-12-27T14:31:03-0300
- [REJECT] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T14:31:03-0300
- [REJECT] 02-TASK-PASTA-FABRICA — 2026-12-27T14:31:03-0300
- [NOTA] 11-TASK-QA — 2026-12-27T14:31:03-0300
- [PASS] 02-TASK-PASTA-FABRICA — 2026-12-27T15:44:55-0300
- [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T15:44:55-0300
- [PASS] 11-TASK-QA — 2026-12-27T15:51:43-0300
- [PASS] 12-TASK-REVIEW — 2026-12-27T16:04:33-0300
- [NOTA] 05-TASK-VEREDITO-APROVACOES — 2026-12-27T18:38:29-0300
- [NOTA] 04-TASK-ESTAGIOS-FABRICA — 2026-12-27T18:38:29-0300
- [PASS] 04-TASK-ESTAGIOS-FABRICA — 2026-12-28T17:15:17-0300
- [PASS] 05-TASK-VEREDITO-APROVACOES — 2026-12-28T17:15:17-0300
- [PASS] 11-TASK-QA — 2026-12-28T19:02:29-0300
- [PASS] 12-TASK-REVIEW — 2026-12-28T19:17:13-0300

## Tasks
| id | entrega | tipo | grupo | status | gate |
|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da árvore canônica (CA-01..CA-09) | ORACULO | — | DONE | PASS |
| 02-TASK-PASTA-FABRICA | Pasta da fábrica por alvo e trava de escrita | CORRECAO | G1 | DONE | PASS |
| 03-TASK-SONDAS-PAINEL | Sondas, exame e painel gravam na pasta da fábrica | CORRECAO | G1 | DONE | PASS |
| 04-TASK-ESTAGIOS-FABRICA | Etapas, fatos, entrevista, sanitize, scan e time na fábrica | CORRECAO | G1 | DONE | PASS |
| 05-TASK-VEREDITO-APROVACOES | Veredito curto do exame e do painel em projeto/aprovacoes | CORRECAO | G1 | DONE | PASS |
| 06-TASK-INVENTARIO-MEMORIA | Inventário e grafo em projeto/conhecimento sem perda na busca | CORRECAO | G2 | DONE | PASS |
| 07-TASK-EMIT-SEM-FONTE | Emit sem fonte/ e com o manifesto na fábrica | CORRECAO | G1 | DONE | PASS |
| 08-TASK-INSTALL-ARVORE | Install e replace só com a árvore canônica | CORRECAO | G2 | DONE | PASS |
| 09-TASK-UPGRADE-LIMPA | Upgrade move o rastro, preserva o resto e não recria | CORRECAO | G3 | DONE | PASS |
| 10-TASK-DOCS-VERSAO | Docs e referências com a árvore nova; VERSION 0.21.0 | CORRECAO | G1 | DONE | PASS |
| 11-TASK-QA | Portão, oráculos e CA a CA | QA | — | DONE | PASS |
| 12-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | DONE | PASS |
| 13-TASK-CONFERENCIA-INSTALADO | Conferência do instalado com a regra do pacote e varredura de nomes internos (B-130) | CORRECAO | G3 | DONE | PASS |

### Handoff 01-TASK-ORACULO
- Executores: 2 oraculistas separados (general-purpose · opus), contratados por `rh.py ficha` (ficha-01a: oráculo novo; ficha-01b: mudanças oficiais dos oráculos antigos, D-102). Nenhum vê a cópia do corretor.
- Arquivos: `campanhas/iter35/oraculo/ESPEC.md`, `campanhas/iter35/oraculo/test_iter35.py` (44 testes: TestCalibracao + TestCA01..TestCA09; CLI real em subprocesso; `CS_FABRICA_DIR` e `HOME` em tempdir). Rascunhos fora do congelamento: `campanhas/iter35/oraculo/antigos/` (INVENTARIO + 8 patches/PORQUE: iter10, 15, 16, 19, 21, 27, 31, 33; iter11 sem patch).
- Base no HEAD 027af0b (rodada pelo tech-lead, `local/tech-lead/iter35/oraculo-base-{py3,usr}.out`): python3 3.13 → Ran 44, FAILED failures=27, errors=0 (123 s); /usr/bin/python3 3.9.6 → Ran 44, failures=27, errors=0 (262 s). Falhas por CA: CA01 3, CA02 4, CA03 1, CA04 5, CA05 2, CA06 2, CA07 4, CA08 4, CA09 2; calibração 3/3 verde. HOME real intocado (`~/.codebase-specialists` ausente).
- Escopo por snapshot (`vivo-pre-oraculo.json`): só os 2 arquivos + `antigos/`; privacidade 0 achados.
- Congelado: `oracle freeze` 5d1fd2adfc0a (ESPEC.md + test_iter35.py); `oracle verify` intacto.
- Interpretações aceitas pelo tech-lead: `CS_FABRICA_DIR` = pai das pastas `<basename real>-<hash>` (mesmo contrato dos patches antigos); `.swarm/.gitignore` tolerado; CA-05 aceita verify exit 0/1 com os gates verdes do HEAD; veredito curto conferido por texto.
- Limites: CA-02 não cobre etapas/cartões/roteiros/evidências/spotcheck/team-derivation; CA-09 monta o pacote com a lista do package.sh (não roda o package.sh); 3.9 acima da meta de tempo (262 s).

### Handoff 02-TASK-PASTA-FABRICA
- **Executores** (Claude Code · general-purpose; o `model` foi passado pelo tech-lead):
  - ciclo 1, sonnet: o resolvedor, o mapa e a trava;
  - ciclo 2, opus: os MENORES 3 e 4 do revisor.
- **Arquivos:**
  - `scripts/cslib/fabrica.py` (novo): `raiz_das_pastas`, que recusa raiz relativa; `nome_da_pasta` = `<basename real>-<sha256(realpath)[:12]>`; `pasta_fabrica`; `pasta_fabrica_real`; `garantir`; `aponta_para_fabrica`, que aceita a forma dada ou a forma realpath; `ensure_inside_fabrica`.
  - `scripts/cslib/{paths,zonas,evidence,log}.py`: a trava admite `<alvo>/.swarm/` e a pasta da fábrica DESTE alvo. `zonas.swarm_path` devolve o caminho final. `store_blob` devolve `fabrica:regeneracao/evidencias/<sha>.txt`.
  - `scripts/harness/engine/hcore.py`: `fabrica_raiz` e `pasta_fabrica` espelham a fórmula e recusam raiz relativa com `StateError`. `zpath` manda as zonas da fábrica para a pasta da fábrica, e os backups do motor vão para `copias/`.
  - `scripts/harness/engine/nomes.json5`: seção nova `fabrica`. Inventário e grafo passam a `projeto/conhecimento/`, e `brief-schema.json5` passa a `motor/harness/`. O formato de `pastas` ficou igual.
  - `scripts/team/_shared_tmp/{common,factsio}.py`.
  - testes: `scripts/cslib/tests/test_iter35_fabrica.py` (novo, 22 testes) e `scripts/cslib/tests/test_paths.py`.
- **CA-07 e CA-08, pelo AC emendado (D-104):** o oráculo dá 7/9 em `python3` e em `/usr/bin/python3`. As 2 falhas restantes são `test_ca07_home_nao_gravavel_recusa_sem_cair_no_alvo` e `test_ca08_sem_cs_fabrica_dir_vai_para_o_home`. As duas já passam na recusa e no destino; falham só em `gone_present` (`.swarm/regeneracao`, `.swarm/fonte`, `.swarm/LEIA-ME.md`), que é rastro do emit e do install: **a task 05 fecha**.
- **Régua (tech-lead, na cópia, `e2e.py rodar`, 2 Pythons, contagens iguais à base):**
  - cslib: 56 OK.
  - harness: 774 testes, 16 skips, 2 falhas e 3 erros, todos em arquivos da 08 (`test_autonomy_install`, `test_iter31_nomes`, `test_iter31_zonas_instalador` ×2, `test_ledger_separado`).
  - team: 1 erro (04).
  - Produto: emit 2 (07), interview 3 (04), memory 2 (06), panel 1 (03), probes 4 (03), sanitize 2 (04), scan 1 (04), stage 1 (04), upgrade 3 no `python3` e 2 no `/usr/bin/python3` (09), verify 4 (05). facts e evals verdes.
  - Nenhuma falha fora dos arquivos que já têm dono numa task seguinte.
  - guard-privacidade: 0 achados.
- **Revisão:**
  - revisor isolado opus no ciclo 1: APPROVED, com 4 MENORES. O 1 (memory é da 06) foi resolvido no AC. O 2 vai para as tasks seguintes, abaixo. O 3 e o 4 foram corrigidos no ciclo 2.
  - revisor isolado opus no delta do ciclo 2: APPROVED, com 1 MENOR que vem do ciclo 1: um `CS_FABRICA_DIR` absoluto que aponta para dentro de um repositório é aceito. Fica como ressalva e candidato ao BACKLOG; a variável é de teste.
  - Os revisores são instâncias distintas dos executores, e o snapshot confirmou que nenhum escreveu.
- **PARA AS TASKS 07, 08 E 09 (obrigatório):** os helpers `_env()` de `scripts/upgrade/tests/test_iter31_upgrade.py:364`, `_env_real()` de `scripts/harness/tests/test_iter31_zonas_instalador.py:658` e o de `scripts/emit/tests/test_iter31_emit_zonas.py` tiram todo `CS_*` do ambiente, o que inclui `CS_FABRICA_DIR`. Com o HOME real, a fábrica cai em `~/.codebase-specialists`; medido: a suíte upgrade deixa 10 pastas `t-*` por rodada. Mantenham o `CS_FABRICA_DIR` ou troquem o HOME por um temporário. O portão da feature fica VERMELHO (`FABRICA NO HOME`, task 13) até isso ser corrigido.
- **Para as tasks seguintes:**
  - `zonas.swarm_path` e `hcore.zpath` devolvem o caminho final;
  - inventário e grafo estão em `projeto/conhecimento/`;
  - `zonas.destino_fabrica(pasta(rel))` é relativo a `fabrica.pasta_fabrica(alvo)`;
  - a `memory` lê o inventário de `projeto/conhecimento/` (06).

### Reabertura pelo QA (portão) — 2026-12-26
- **Motivo:** o portão achou dois defeitos.
  - (1) `scripts/cslib/tests/test_paths.py` esperava o `LOG_REL` antigo da entrevista, que a 04 trocou para `fabrica:regeneracao/entrevista.jsonl`. Com isso a suíte cslib quebrava: o traceback era sombreado pelo `scripts/cslib/tokenize.py`. A régua seletiva da 04 não rodou a cslib, porque o mapa vai por caminho e não por import.
  - (2) `zonas.rotulo` mostrava `.swarm/regeneracao/...` para as zonas da fábrica, e o oráculo iter16 U3 exige o caminho real.
- **Executores** (opus):
  - `rotulo(rel, target=None)`: zona do alvo fica como antes; zona da fábrica com alvo mostra o caminho real, com `~` no lugar do HOME (`_abrevia_home`, por prefixo exato de segmento); zona da fábrica sem alvo mostra `fabrica:<sub>/...`;
  - `test_paths` mudou só o valor esperado;
  - +5 testes (`RotuloExibido` em `test_iter35_fabrica.py`);
  - a docstring de `_abrevia_home` trocou o exemplo de caminho absoluto sob o HOME, que o guard de privacidade acusou, por `<HOME>/x`.
- **Convenção (D-106, tech-lead):** erro que pede para abrir ou consertar um arquivo da fábrica mostra o caminho real; ajuda, docs e aviso usam `fabrica:`; o caminho real só vai para mensagem, nunca para arquivo do alvo (nenhum chamador grava, conferido por grep).
- **Régua do tech-lead** (`e2e.py rodar --suites cslib,team,stage,panel,probes,interview,verify`, com `CS_FABRICA_DIR` temporário), VERDE nos 2 Pythons: cslib 61, team 72, stage 54, panel 13, probes 89, interview 8, verify 34. Oráculo iter16 inteiro, com HOME temporário: 47/48 nos 2 Pythons; a única falha é `TestU5…test_guard_off_nao_afeta_o_check_diff`, pré-existente e fora do portão pela D-106. As 5 falhas de `TestU3RefinoNoFastSemPainel` sumiram. guard-privacidade: 0; `comm -23`: vazio; `~/.codebase-specialists`: inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED para a 02, a 03 e a 04. Uma só instância revisou as três reaberturas, com uma matriz por task; o snapshot confirma que não escreveu. MENORES em ressalva: `_abrevia_home` compara com caixa, o que no Windows só deixa de abreviar (registrado no `PORTE-WINDOWS.md`); com HOME `/`, não abrevia.

### Reabertura pela REVIEW da feature, ciclo 4 (CA-04: rastro antes do upgrade)
- **Motivo:** a review ciclo 4 (opus, isolada) achou um [BLOQUEANTE·REGRESSÃO·CONFIRMADO]. Num alvo 0.19/0.20 com rastro na `.swarm/`, um comando da skill nova rodado ANTES do upgrade gravava na fábrica. Depois disso, o `upgrade --apply` dava conflito (exit 3). O tech-lead decidiu estender o porteiro único da D-85 (task 04, `cs.py`); a task 02 entrega o detector. Na mesma review apareceu um [MENOR·REGRESSÃO]: a mensagem da trava da fábrica não abreviava o HOME com `~`.
- **Executor:** Claude Code · general-purpose · opus, com a 04 no mesmo despacho.
  - Em `scripts/cslib/zonas.py`:
    - `RASTRO_FORA_DAS_ZONAS` é uma cópia de `upgrade.core`, com um teste que confere a igualdade;
    - `achados_rastro_fabrica` usa a mesma regra de `_tem_rastro`;
    - nova função `mensagem_rastro_fabrica`.
  - Em `scripts/cslib/fabrica.py`, as mensagens de erro abreviam o caminho com `~`.
  - Testes: `TravaMostraTil` (4) e `DetectorRastro` (5). cslib: 76 OK nos 2 Pythons.
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito: APPROVED, sem findings. A prova completa está no Handoff da 04.
- **Portão final** (2026-12-27 15:07 → 15:44, HEAD 4b01129 = c6a0f1e + commit só de estado): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; cslib 76, harness 803, upgrade 157, probes 105, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-7-verde.out`).

### Handoff 03-TASK-SONDAS-PAINEL
- **Executor:** Claude Code · general-purpose · sonnet (passado pelo tech-lead), ciclo 1.
- **Arquivos:**
  - `scripts/probes/exam.py`: `_out_allowed` recusa qualquer `--out` dentro do alvo (rc 2, sem criar nada), e o recomendado é `<fábrica>/temporario/...` (`sp_path(alvo,"tmp")`). O `answer_file` do pacote canônico passa a ser absoluto na fábrica; `answer_file_rel` ficou intacto, porque a cslib o testa.
  - `scripts/probes/{cli,existence,final}.py`: mensagens com o caminho real. `author_feedback` devolve caminhos absolutos.
  - `scripts/panel/core.py`: `pack()` recusa `--out` dentro do alvo.
  - `scripts/panel/cli.py`: mensagens via `zonas.swarm_path`.
  - testes `test_iter3_refine`, `test_iter4`, `test_exam_pack_card_hash` e `test_panel_iter1`: o `--out` aceito passa a ser o da fábrica, e o `--out` no alvo passa a exigir rc 2 sem criar nada.
- **CA-02:**
  - a parte desta task passa: o oráculo `test_iter35.TestCA02` dá 2/5 em `python3` e em `/usr/bin/python3`, e passam `test_ca02_copia_do_exame_nunca_no_alvo` e `test_ca02_controle_fabrica_rodou`;
  - os 3 vermelhos, medidos pelo tech-lead, não são de sondas, exame ou painel: no alvo ainda estão `sanitize.json5` (04) e `LEIA-ME.md` (08); na fábrica falta `sanitize.json5` (04); `projeto/aprovacoes/` está vazio, e o veredito curto é da 05.
  - Mesmo tratamento da D-104: o QA (11) e o portão exigem tudo verde.
- **Régua (tech-lead, `e2e.py rodar`, 2 Pythons):**
  - probes: 89 OK;
  - panel: 12 OK, as mesmas contagens da base;
  - guard-privacidade: 0 achados nos 10 arquivos;
  - `~/.codebase-specialists` continuou inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED. Uma instância distinta do executor, e o snapshot confirmou que não escreveu. Recusar o `--out` dentro do alvo é o que o próprio oráculo exige (CA-02), então não é desenho novo. Nenhum `def` removido, nenhum teste enfraquecido; uma asserção de mensagem passou a `"temporario"`, porque a mensagem aponta a fábrica.
  - MENOR: `panel/core.py:~526`, o texto de `why_pack` ("dentro do alvo só em <fábrica>/temporario") confunde.
  - MENOR: `exam.py:188`, o comentário ficou duplicado.
  - Os dois são cosméticos e ficam como ressalva.
- **PARA A TASK 10 (obrigatório):** os textos que mandam `--out <alvo>/.swarm/trabalho/temporario/...` agora dão rc 2 e precisam apontar a pasta da fábrica (`{tmp}`): `references/stages.json5:58`; `references/prompts.json5:3,16,17,27` (`{tmp}` = alvo); `references/probes.md:14,123,146,149`; `references/ARCHITECTURE.md:162-166`; `SKILL.md:54,61,99,103,109,128`.
- **Para a 04:** quem monta prompts cita o `answer_file` ou `{tmp}` da fábrica.

### Reabertura pelo QA (portão) — 2026-12-26
- **Motivo:** convenção D-106 depois do novo `zonas.rotulo(rel, target)`, da 02.
- **Executor** (opus):
  - `scripts/panel/core.py:128` (erro "plano do painel ausente") passa o alvo e mostra o caminho real `<nome>-<hash12>/regeneracao/painel/plan.json5`;
  - os outros `rotulo` de panel/probes apontam zonas do alvo e ficaram como estavam;
  - teste novo `test_panel.test_missing_plan_message_shows_real_fabrica_path`, com prova de mutação.
- **Régua do tech-lead** (`e2e.py rodar --suites cslib,team,stage,panel,probes,interview,verify`, com `CS_FABRICA_DIR` temporário), VERDE nos 2 Pythons: cslib 61, team 72, stage 54, panel 13, probes 89, interview 8, verify 34. Oráculo iter16 inteiro, com HOME temporário: 47/48 nos 2 Pythons; a única falha é `TestU5…test_guard_off_nao_afeta_o_check_diff`, pré-existente e fora do portão pela D-106. As 5 falhas de `TestU3RefinoNoFastSemPainel` sumiram. guard-privacidade: 0; `comm -23`: vazio; `~/.codebase-specialists`: inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED para a 02, a 03 e a 04. Uma só instância revisou as três reaberturas, com uma matriz por task; o snapshot confirma que não escreveu. MENORES em ressalva: `_abrevia_home` compara com caixa, o que no Windows só deixa de abreviar (registrado no `PORTE-WINDOWS.md`); com HOME `/`, não abrevia.

### Reabertura pela REVIEW da feature (CA-07 na fábrica, D-108)
- **Motivo:** o explorador somente leitura contratado na review ciclo 2 PROVOU, com snapshot, que o `probes check` (`remove_exam_copy`) APAGAVA o `repo/` de outro alvo quando `temporario/exam/<agente>` na fábrica era um symlink. O mesmo valia para `copy_for_exam` e `exam_pack_isolated` com o destino padrão na fábrica. O founder decidiu que esses casos entram na iter35 (D-108).
- **Executor:** Claude Code · general-purpose · opus, num despacho junto com a 04.
  - `scripts/probes/exam.py` ganha `_trava_fabrica`. Ela recusa `..`, symlink em qualquer componente e realpath fora da fábrica deste alvo, e depois aplica `ensure_inside_fabrica`. A trava cobre `copy_for_exam`, `exam_pack_isolated` e `remove_exam_copy`. Este último passou a ter duas passadas: confere tudo antes de apagar qualquer coisa. Uma recusa vira `CsError` (o `probes check` sai com rc 2).
  - O `--out` explícito continua como antes, por D-108.
  - Testes: `ExamCopyFabricaLockTest` (8) e `ProbesCheckCliFabricaLockTest` (1). Probes: 98 OK nos 2 Pythons.
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito: APPROVED.
  - Vítima intacta nos 7 pontos de symlink. Sem a correção, foi alterada em 14 cenários.
  - CA-02 sem regressão: ciclo de exame pela CLI idêntico ao do portão anterior, inclusive com `--out` dentro e fora do alvo.
  - Sobre gravar a pontuação antes do rc 2: julgou aceitável e sem estado enganoso. O `cycles.json5` não é gravado, e o G4 continua vermelho.
- **Ressalva:** MENOR·PRÉ-EXISTENTE. Um ponteiro adulterado com `x/../ag` normaliza o `..` antes da trava. Fica na B-135.
- **Portão final** (2026-12-27 09:57 → 11:54, depois das reaberturas 03/04/09): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; upgrade 157/7 skips, probes 98, sanitize 12, harness 803, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-5-verde.out`).

### Reabertura pela REVIEW da feature, ciclo 3 (CA-07: `probes existence`)
- **Motivo:** a review ciclo 3 (opus, isolada) confirmou um [BLOQUEANTE·PRÉ-EXISTENTE] em `author_feedback` (`existence.py:247-250`). Com `existence-fix` ou `sondas` em symlink, ele APAGAVA arquivos na fábrica de outro alvo, também pelo `verify` (G2). Na mesma review saiu um [MENOR·REGRESSÃO]: o `probes generate` imprimia o caminho absoluto.
- **Executor:** Claude Code · general-purpose · opus.
  - `author_feedback` passa a usar `_trava_fabrica` (de `exam.py`) na pasta, em cada destino a gravar e em cada pacote velho, antes do primeiro `os.remove`. A recusa levanta `CsError`.
  - O `probes generate` passa a imprimir `fabrica:regeneracao/sondas/bank.json5`.
  - Testes novos: `ExistenceFeedbackFabricaLockTest` (6) e `GenerateMessageLabelTest` (1). Probes: 105 OK nos 2 Pythons.
  - A varredura em `scripts/probes/` não achou outra escrita sem trava.
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito APPROVED.
  - Montou 6 cenários de symlink (existence-fix, sondas, regeneracao, pacote velho e os dois destinos). Todos saíram com exit 2 e o outro alvo ficou idêntico.
  - No `cs.py verify`, o G2 falha com recusa. No "antes" reconstruído, o outro alvo era alterado.
  - Caminho normal idêntico; a única linha que muda é a do `generate`.
  - Os testes novos falham sem a correção.
- **Portão final** (2026-12-27 12:31 → 13:59, depois desta reabertura): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; probes 105, harness 803, upgrade 157, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-6-verde.out`).

### Handoff 04-TASK-ESTAGIOS-FABRICA
- **Executor:** Claude Code · general-purpose · sonnet (passado pelo tech-lead), ciclo 1. Deixou `scripts/stage/engine.py.bak`, fora da lista e inexistente no HEAD; o tech-lead removeu da cópia.
- **Arquivos (26):**
  - `scripts/sanitize/core.py`: o rascunho fica em `zonas.swarm_path(alvo,"tmp")`, na fábrica, e o registro em `<fábrica>/sanitize.json5`. `GITIGNORE_ENTRIES` só tem o que ainda mora em `.swarm/`.
  - `scripts/interview/core.py`: `LOG_REL` = `fabrica:regeneracao/entrevista.jsonl`.
  - `scripts/stage/engine.py`: `produced_summary` lista o rastro da fábrica com o prefixo `fabrica:`, como rótulo relativo, sem caminho do HOME.
  - helps, mensagens e docstrings em `cs.py`, facts, interview, sanitize, scan e team.
  - 13 arquivos de teste com o caminho esperado trocado. `synth.cleanup` passa a apagar a fábrica do alvo sintético.
- **CA-02:**
  - a parte desta task passa: o oráculo `test_iter35.TestCA02` dá 3/5, e `rastro_na_pasta_da_fabrica` passou a verde, com `sanitize.json5` na fábrica;
  - os 2 vermelhos, confirmados pelo revisor, não são desta task: no alvo sobra só `LEIA-ME.md` (08), e `projeto/aprovacoes/` está vazio (05).
  - Mesmo tratamento da D-104.
- **Régua (tech-lead, `e2e.py rodar`, 2 Pythons, contagens iguais à base):**
  - stage 54, facts 6, interview 8, sanitize 8, scan 90 (com 1 skip, igual à base) e team 69: todos OK;
  - doctests: 1 falha, só no `python3` (`test_iter31_docs.ReferenciaGerada.test_referencia_da_cli_em_dia_com_o_help_real`), porque `docs/06` diverge dos helps novos. **Fica com a task 10**: `docs/06-referencia-cli.md` é dela, regenerado com `--write`.
  - guard-privacidade: 0 achados;
  - `~/.codebase-specialists` continuou inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED. Uma instância distinta do executor, e o snapshot confirmou que não escreveu.
  - MENOR (pré-existente): a fingerprint da evidência da entrevista. O valor gravado vem do registro, não do arquivo, e o `memory.revalidate` já divergia no HEAD.
  - MENOR: o sanitize não ignora nem limpa o `.swarm/trabalho/temporario/` de um alvo no layout ANTIGO. **Fica com a task 09**: o upgrade remove esse resíduo.
  - MENOR: o `produced` do handoff fica com ruído do rastro da fábrica. Inofensivo.
- **PARA A TASK 10:**
  - regenerar `docs/06-referencia-cli.md` com `--write`;
  - `scripts/stage/tests/test_iter4_stages.py:21` e `scripts/doctests/tests/test_commands_parse.py:74` afirmam `.swarm/trabalho/temporario/exam/...` no texto de `stages.json5` e de `probes.md`. Quando a 10 trocar esses textos, os testes mudam junto. Os dois arquivos eram da 04, que está DONE: a 10 vai precisar deles na lista.
- **PARA A 09:** o `sanitize.json5` mora em `<fábrica>/sanitize.json5`.

### Reabertura pelo QA (portão) — 2026-12-26
- **Motivo:** o oráculo iter16 `TestU3RefinoNoFastSemPainel` (5 falhas) exige o caminho real na mensagem "painel de X não consolidado". Aplicada a convenção D-106.
- **Executor** (opus):
  - passam o alvo, por serem erros de conserto: `scripts/team/cards.py:423`, `scripts/team/roster.py:511` (core-candidates) e `scripts/team/cli.py:33` (team-derivation);
  - `scripts/stage/cli.py:95` é aviso de sucesso e ficou sem alvo;
  - +3 testes (`test_roster_core.RotuloRealTest` ×2, `test_iter5_existence_fix.PainelAusenteCaminhoReal`), com prova de mutação;
  - o oráculo iter16 U3 deu 8/8.
- **Régua do tech-lead** (`e2e.py rodar --suites cslib,team,stage,panel,probes,interview,verify`, com `CS_FABRICA_DIR` temporário), VERDE nos 2 Pythons: cslib 61, team 72, stage 54, panel 13, probes 89, interview 8, verify 34. Oráculo iter16 inteiro, com HOME temporário: 47/48 nos 2 Pythons; a única falha é `TestU5…test_guard_off_nao_afeta_o_check_diff`, pré-existente e fora do portão pela D-106. As 5 falhas de `TestU3RefinoNoFastSemPainel` sumiram. guard-privacidade: 0; `comm -23`: vazio; `~/.codebase-specialists`: inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED para a 02, a 03 e a 04. Uma só instância revisou as três reaberturas, com uma matriz por task; o snapshot confirma que não escreveu. MENORES em ressalva: `_abrevia_home` compara com caixa, o que no Windows só deixa de abreviar (registrado no `PORTE-WINDOWS.md`); com HOME `/`, não abrevia.

### Reabertura pela REVIEW da feature (CA-07 na fábrica, D-108)
- **Motivo:** o explorador da review ciclo 2 PROVOU que o `sanitize --apply` APAGAVA o temporário da fábrica de OUTRO alvo quando a pasta da fábrica deste alvo era um symlink. O `rmtree` rodava antes da trava, e só depois vinha a recusa. O founder decidiu que esse caso entra na iter35 (D-108).
- **Executor:** Claude Code · general-purpose · opus, no mesmo despacho da 03.
  - `scripts/sanitize/core.py` ganha `_trava_rascunho`, que roda em `apply` antes de qualquer `unlink`/`rmtree`. Ela usa `garantir` (recusa a fábrica em symlink), recusa componente intermediário em symlink e `..`, exige realpath dentro da fábrica deste alvo e aplica `ensure_inside_fabrica`.
  - Se `temporario/` for ele mesmo um symlink, ele continua apenas desfeito.
  - Testes: `SanitizeFabricaLock` (4). Sanitize: 12 OK nos 2 Pythons.
- **Revisor:** isolado, opus. Veredito: APPROVED.
  - A vítima ficou intacta. Sem a correção, foi alterada.
  - O `sanitize --apply` normal produz saída e árvore idênticas às do portão anterior.
  - Criar a fábrica no começo do `apply` não é regressão: "nada a sanear" continua não criando nada.
- **Portão final** (2026-12-27 09:57 → 11:54, depois das reaberturas 03/04/09): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; upgrade 157/7 skips, probes 98, sanitize 12, harness 803, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-5-verde.out`).

### Reabertura pela REVIEW da feature, ciclo 4 (CA-04: porteiro do rastro)
- **Motivo:** o mesmo da 02. O `_layout_gate` não barrava um alvo 0.19/0.20 que ainda tinha rastro na `.swarm/`.
- **Executor:** Claude Code · general-purpose · opus.
  - Em `scripts/cs.py` entra `_upgrade_pendente`. A versão vem do `run.json5`, que precisa ser menor que VERSION e ter uma ação no catálogo. É fail-closed: se o run estiver ilegível, ou o catálogo ou o import falharem, o porteiro recusa.
  - O `_layout_gate` recusa com exit 3, antes de escrever, quando há rastro E upgrade pendente.
  - Isenções: `upgrade` e `harness validate`. O `harness validate` só lê e é rodado pelo próprio upgrade; sem a isenção, `test_iter19_upgrade` ganhava 6 falhas.
  - Teste: `PorteiroRastroCLI` (6).
  - Regressão, todos verdes:
    - quem planta rastro num alvo da versão atual não é afetado: iter16 `test_uso_real`, iter33, probes, panel, team;
    - scan 90, panel 13, memory 96, probes 105, emit 152, harness (10 módulos) 239, upgrade 157;
    - oráculos iter35, 33, 19, 20, 21 e 31; o iter16 tem só a falha PRÉ-EXISTENTE (U5 guard_off).
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito: APPROVED, sem findings.
  - Alvo 0.19.1 real (c438bc0) e alvo 0.20.0 real (3e1bb26):
    - 21 subcomandos rodados antes do upgrade saem todos com exit 3; o alvo fica idêntico, nenhuma fábrica é criada e o HOME fica intacto;
    - `harness validate` sai com 0 sem escrever;
    - `upgrade --apply` sai com 0 e deixa a árvore canônica;
    - depois disso, os comandos saem com 0 e um 2º upgrade também sai com 0.
  - Oráculo TestCA04+CA05+CA07: 16 OK nos 2 Pythons.
  - Isenções e condição conferidas na prática: um alvo novo ou podado passa; com run ilegível e rastro, o porteiro recusa (fail-closed).
  - RED provado num mutante.
  - Alvo sem `run.json5` e com rastro passa o porteiro. Isso não reabre o defeito por caminho real: `execucao.json5` é versionado, e sem ele o próprio upgrade recusa.
- **Portão final** (2026-12-27 15:07 → 15:44, HEAD 4b01129 = c6a0f1e + commit só de estado): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; cslib 76, harness 803, upgrade 157, probes 105, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-7-verde.out`).

### Reabertura antes do aceite — vazamento da fábrica no HOME (B-134 item 14, D-110)
- **Motivo:** os módulos de teste do stage e do sanitize (que entram no pacote e o `verify` roda) criavam alvos temporários sem isolar `CS_FABRICA_DIR` e deixavam pastas órfãs em `~/.codebase-specialists`. 5 módulos do stage já vazavam no HEAD quando rodados sozinhos; o fixture do harness (`_fabrica_de_teste`, grava a variável em `os.environ` sem restaurar) mascarava na suíte inteira.
- **Executor:** Claude Code · general-purpose · opus (passado pelo tech-lead), ciclo 3, no mesmo despacho da 05. `setUpModule`/`tearDownModule` em 7 módulos (`stage/tests/{test_check_audit,test_iter3_stage,test_iter4_stages,test_platforms_default,test_skill_version,test_stage}.py`, `sanitize/tests/test_sanitize.py`): respeitam um `CS_FABRICA_DIR` existente; senão mkdtemp, restauram e removem no fim. O `GIT_ENV` do sanitize (montado no import) recebe e perde a variável. Retorno em `local/tech-lead/iter35/b14/retorno-executor.txt`.
- **Conferência do tech-lead** (2026-12-28): escopo por snapshot (`b14/antes.json`) só nos 9 arquivos das 04/05; cópia intacta desde então (`pre-revisor2.json`: mudou=[]). Régua com HOME temporário e SEM `CS_FABRICA_DIR`: stage 54 OK e sanitize 12 OK em `python3` (3.13.3) e `/usr/bin/python3` (3.9.6); 0 entradas na fábrica do HOME temporário; `~/.codebase-specialists` inexistente. `mede.sh` stage+sanitize: 11 → 0. `comm -23` dos `def`: vazio. guard-privacidade: 0.
- **Revisor:** Claude Code · general-purpose · sonnet, instância isolada distinta do executor; snapshot confirma que não escreveu. APPROVED (`b14/retorno-revisor2.txt`): modulos-isolam, sem-enfraquecer e home-limpo PASS (mede.sh 0 também em `harness:test_router_session` e `memory:test_mem`). MENOR·PRÉ-EXISTENTE·SUSPEITA em ressalva: o `setUpModule` respeita uma `CS_FABRICA_DIR` que o ambiente traga, mesmo que seja a real (comportamento pedido; verify e portão passam uma temporária).
- **Limites:** sem mutação real dos `setUpModule` (revisão por traçado); só macOS.

### Handoff 05-TASK-VEREDITO-APROVACOES
- **Executores** (Claude Code · general-purpose; o `model` foi passado pelo tech-lead):
  - ciclo 1, sonnet;
  - ciclo 2, opus, depois do CHANGES_REQUESTED com BLOQUEANTE confirmado.
- **Arquivos:**
  - `scripts/verify/report.py`: `veredito_path`, `veredito_text` e `write_veredito` gravam `<alvo>/.swarm/projeto/aprovacoes/veredito.md`. É uma tabela por agente: nota do exame, "exame: status", data do exame, "sondas: emitidas", veredito do painel, objeções confirmadas, data do painel. O cabeçalho não tem a data do dia e diz que é "registro gerado pela máquina, não aprovação humana". Não leva caminho absoluto, só reescreve se o texto mudar e é atestado (`attest_aprovacoes(paths=...)`).
  - `scripts/verify/gates.py`: `rastro_da_fabrica` e `fabrica_presente` olham o RASTRO do exame (`probes/{bank,report,cycles}.json5` ou `panel/*`), não a pasta. Sem rastro, o G4 dá NOT_RUN com o motivo, e o veredito existente não é gravado, sobrescrito nem apagado. Os outros gates não dão PASS por ausência (o revisor listou um por um).
  - testes: `test_iter35_veredito.py` (novo, 16), `test_iter4_go.py` e `test_iter5_exam_card.py` (caminho do rastro trocado para a fábrica).
  - O formato de approvals e acceptance não mudou.
- **CA-02 e CA-05:**
  - `test_ca02_veredito_curto_do_exame_e_do_painel_em_aprovacoes` passa;
  - os controles do CA-05 (`controle_verify_le_a_arvore_e_grava_em_aprovacoes` e `controle_runtime_passa`) passam;
  - os 3 vermelhos do oráculo (`ca02_nada_do_rastro_no_alvo`, `ca05_alvo_de_partida_so_com_a_arvore` e `ca05_nenhum_comando_recria_zona_fora_da_arvore`) são todos `.swarm/LEIA-ME.md`, que é da task 08.
- **Régua (tech-lead, `e2e.py rodar`, 2 Pythons):**
  - verify: 34 OK (a base tinha 18);
  - guard-privacidade: 0 achados;
  - `~/.codebase-specialists` continuou inexistente. A sondagem de 11 suítes com HOME temporário e `CS_FABRICA_DIR` exportado saiu toda limpa. A pasta vazia que apareceu às 01:57 do dia 25 tem origem não identificada (lacuna); o tech-lead a removeu, e o portão acusa se ela voltar.
- **Revisão:**
  - revisor isolado sonnet no ciclo 1: CHANGES_REQUESTED, com um BLOQUEANTE reproduzido (`fabrica_presente` olhava só a pasta, e o 2º `report`/`verify` numa outra máquina sobrescrevia o veredito atestado). Mais 2 MENORES: a data do dia no cabeçalho e a coluna "decisão".
  - revisor isolado sonnet no delta do ciclo 2: APPROVED. Os três estão fechados, e a contestação da data é válida: o CA-02 exige uma data, e a de emissão das sondas só muda quando o rastro muda.
  - MENOR que fica como ressalva e candidato ao BACKLOG: com rastro PARCIAL nesta máquina (só `bank.json5`, ou só `panel/`), o veredito bom vindo de outra máquina ainda é refeito com "não examinado". A troca aparece no diff do arquivo versionado, e mesclar por agente seria a correção.
  - Os revisores são instâncias distintas dos executores, e o snapshot confirmou que nenhum escreveu.
- **Limite documentado:** o veredito é refeito por `cs.py report` e `cs.py verify`. Um exame ou painel rodado depois deles deixa o veredito velho até o próximo `report`/`verify`.
- **PARA A 08 E A 09:** `projeto/aprovacoes/veredito.md` é registro protegido; não é lixo. **Para a 10:** a documentação de `aprovacoes/` cita o `veredito.md` e o NOT_RUN do G4 sem o rastro.

### Reabertura (só texto) — 2026-12-25
- **Motivo:** na conferência da task 10, o tech-lead achou mensagens ao usuário em `scripts/verify/cli.py` (docstring e help do `report` e do `approve --check`, as mensagens "relatório atualizado:" e "gravado:") e a docstring de `scripts/verify/report.py:5` dizendo `.swarm/regeneracao/report.md`. O relatório mora na pasta da fábrica. Essas mensagens entram no `docs/06` gerado.
- **Executor:** Claude Code · general-purpose · model opus. Trocou as 5 strings para `fabrica:regeneracao/report.md`; só texto. Antes, conferiu o destino real rodando `cs.py report` num alvo de teste. Nenhum teste afirmava o texto velho.
- **Régua do tech-lead:**
  - verify: 34 OK em `python3` e em `/usr/bin/python3`;
  - `comm -23` dos nomes `def`: vazio;
  - guard-privacidade: 0;
  - `~/.codebase-specialists`: inexistente;
  - escopo por snapshot: só os 2 arquivos.
- **Revisão:** revisor isolado sonnet, APPROVED, sem findings. Conferiu `report_path` → `<fábrica>/regeneracao/report.md` e confirmou que só mudaram strings. A mesma instância revisou a reabertura da 09, com matriz separada; o snapshot confirma que não escreveu.

### Reabertura pela REVIEW da feature (CA-07)
- **Motivo:** a review isolada (opus) confirmou, por experimento, uma falha no CA-07. Com symlink em `.swarm/projeto/aprovacoes` ou em `<fábrica>/regeneracao`, o `cs.py report` saía com 0, gravava `veredito.md` e `report.md` em outro alvo e ainda atestava o veredito. Classificação: `write_veredito` [BLOQUEANTE·REGRESSÃO·CONFIRMADO]; `report.md` [BLOQUEANTE·PRÉ-EXISTENTE], mas o CA-07 promete recusar.
- **Executor:** Claude Code · general-purpose · opus. Um despacho único para 05, 07 e 08, porque os arquivos são disjuntos e o defeito é o mesmo.
  - Em `scripts/verify/report.py`, entram `_trava` e `_grava`: o destino e o `.tmp` passam por `paths.ensure_inside_specialists` antes de ler, criar ou gravar. Se a recusa vier, sai `CsError` com exit 2, sem gravar e sem atestar. Veredito recusado impede também a gravação do report.md.
  - Testes: `test_iter35_veredito.TravaDaFabrica`, 4 testes; os 3 de recusa saíram de RED para GREEN.
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito APPROVED para este escritor. Testou symlink em `aprovacoes`, em `regeneracao`, no `veredito.md`, no `.tmp` e no `report.md`: o outro alvo ficou intacto em todos.
  - Caminho normal: digest de alvo, fábrica, stdout e exit idêntico ao do portão anterior.
  - Os testes novos falham num mutante sem a correção.
- **Régua:** suíte verify com 38 OK (python3); portão completo depois do ciclo 4 (ver task 11).
- **Ressalva:** `verify/gates.py:365-368`, fora da lista: com symlink no `veredito.md`, o verify grava e atesta o `acceptance.json5` no próprio alvo antes de recusar. Vai para o BACKLOG (B-134 item 10).
- **Portão final** (2026-12-27 00:27 → 01:57, depois do ciclo 4): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; emit 152, verify 38, harness 803/16 skips, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto. Guardado em `local/tech-lead/iter35/11/portao-4-verde.out`.

### Reabertura antes do aceite — `suite()` isola a fábrica (B-134 item 14, D-110)
- **Motivo:** `cs.py verify` num alvo real roda as suítes do motor por `gates.suite()`; cada `verify` deixava 5 pastas órfãs na fábrica real do usuário (`~/.codebase-specialists`).
- **Executor:** Claude Code · general-purpose · opus (passado pelo tech-lead), ciclo 3, no mesmo despacho da 04. `scripts/verify/gates.py::suite()` cria uma fábrica temporária nova (`mkdtemp(prefix="cs-verify-fab-")`), passa por `_run(env_extra={fabrica.ENV_DIR: fab})` e remove no `finally`, mesmo com `CS_FABRICA_DIR` já definido; `cs()` e `_run` intactos (G1–G8 seguem na fábrica real do alvo). Teste `SuiteIsolaFabrica` (3) em `scripts/verify/tests/test_iter35_veredito.py`: (a1) pasta própria durante a chamada e removida, sem tocar a do processo; (a2) removida com exceção em `_run`; (b) integração com HOME temporário sem a variável. RED registrado pelo executor em (a1)/(a2)/(b).
- **Conferência do tech-lead** (2026-12-28): escopo por snapshot só nos 9 arquivos das 04/05; cópia intacta (`b14/pre-revisor2.json`: mudou=[]). Régua com HOME temporário e SEM `CS_FABRICA_DIR`: verify 41 OK em `python3` (3.13.3) e `/usr/bin/python3` (3.9.6) (a base desta reabertura era 38); 0 entradas na fábrica do HOME temporário; `~/.codebase-specialists` inexistente. `comm -23` dos `def`: vazio. guard-privacidade: 0.
- **Revisor:** Claude Code · general-purpose · sonnet, instância isolada distinta do executor; snapshot confirma que não escreveu. APPROVED (`local/tech-lead/iter35/b14/retorno-revisor2.txt`): suite-isola PASS (`gates.py:63-85`; o timeout devolve 124 sem exceção e o `finally` roda; chamadores de `suite()` só G9–G12, G14–G16), teste-regressao PASS. MENOR·REGRESSÃO·SUSPEITA em ressalva: o teste (b) não derruba se só o `env_extra` sair, porque a camada da 04 já isola o `test_check_audit`; a camada 05 é guardada por (a1)/(a2).
- **Limites:** sem mutação real do `finally`/`env_extra` (revisão por traçado); sem `verify` completo num alvo real nesta rodada; só macOS.

### Handoff 06-TASK-INVENTARIO-MEMORIA
- **Executor:** Claude Code · general-purpose · sonnet (passado pelo tech-lead), ciclo 1.
- **Arquivos:**
  - `scripts/memory/mem.py`: `fact_files` lê inventário e grafo do lugar novo (`projeto/conhecimento/`, pelo mapa `nomes`) e cai para o antigo (`regeneracao/`, pela constante `_FATOS_LUGAR_ANTIGO`) quando o novo não existe. Se o fato existe nos dois lugares, vale o novo, sem resultado duplicado. Ranking, tokenização e `INDEX_VERSION` (3) não mudaram. O índice se refaz pela assinatura por fonte.
  - `scripts/memory/tests/test_iter31_memoria.py`:
    - um teste renomeado: troca do caminho esperado, mesma asserção, mais o grafo;
    - um teste novo para o fallback;
    - o `stale` passa a gravar no lugar novo.
- **CA-03:**
  - a parte desta task passa: a suíte memory dá 96 OK em `python3` e em `/usr/bin/python3` (a base tinha 95; o teste a mais é o do fallback);
  - o controle do oráculo (`test_ca03_controle_busca_antes_acha_inventario_e_grafo`) passa.
  - **PENDENTE DA 09:**
    - `test_ca03_inventario_e_grafo_lidos_de_projeto_conhecimento` falha, porque o inventário ainda é lido de `.swarm/regeneracao/` (o fallback funciona e o arquivo não foi movido);
    - `test_ca03_mesmos_resultados_na_mesma_ordem` falha, porque o `upgrade --apply` sai 1 com "emit: `.swarm/projeto/conhecimento/inventario.json5` ausente".
    - O tech-lead mediu as duas causas, e o revisor isolado confirmou que nada no `mem.py` faria esses casos falharem depois do movimento.
  - Mesmo tratamento da D-104: o vermelho intermediário depende de uma task seguinte, e o QA (11) e o portão exigem tudo verde. Segurar a 06 travaria a cadeia 06 → 07 → 08 → 09.
- **Régua (tech-lead, `e2e.py rodar`, 2 Pythons):**
  - memory: 96 OK;
  - guard-privacidade: 0 achados;
  - `~/.codebase-specialists` continuou inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED. Uma instância distinta do executor, e o snapshot confirmou que não escreveu. Deixou 1 MENOR como SUSPEITA: um alvo com o `mem.py` novo e o `nomes.json5` antigo não acharia o arquivo já movido. Não ocorre se o install copiar os dois juntos (08).
- **PARA A TASK 09:** mover `regeneracao/inventario.json5` para `projeto/conhecimento/inventario.json5` e `regeneracao/grafo.json5` para `projeto/conhecimento/grafo.json5` antes do `emit validate`, e rodar de novo `test_iter35.TestCA03`. **Para a 08:** instalar o `mem.py` e o `nomes.json5` juntos.

### Ciclo 2 — reabertura pelo tech-lead (2026-12-25)
- **Motivo:** na conferência da 07, o tech-lead comparou os nomes `def` do HEAD com a cópia em toda a feature. `test_inventario_e_grafo_em_regeneracao_entram_na_memoria` tinha sumido de `scripts/memory/tests/test_iter31_memoria.py`, porque o ciclo 1 o renomeou. O portão reprova nome `def` que some.
- **Executor:** Claude Code · general-purpose · model opus (ciclo 2). O teste do lugar antigo voltou a ter o nome do HEAD, com uma docstring; o corpo não mudou. Arquivo: só `scripts/memory/tests/test_iter31_memoria.py` (conferido por snapshot).
- **Régua do tech-lead:**
  - memory: 96 OK em `python3` e em `/usr/bin/python3`;
  - `comm -23` dos `def`: vazio em `mem.py` e no teste;
  - guard-privacidade: 0;
  - `~/.codebase-specialists`: inexistente.
- **Revisão:** revisor isolado (sonnet), APPROVED, sem findings; o snapshot confirma que ele não escreveu.

### Handoff 07-TASK-EMIT-SEM-FONTE
- **Executores (3 despachos, todos Claude Code · general-purpose):**
  - 1º, sonnet (ciclo 1):
    - `scripts/emit/apply.py`: o manifesto e o `emit_dir` vão para a pasta da fábrica, por `zonas.swarm_path`;
    - `scripts/emit/platforms.py`: não grava mais `ctx.fonte`;
    - `scripts/emit/tests/fixture.py`: usa um `CS_FABRICA_DIR` temporário próprio quando a variável falta;
    - `test_iter31_emit_zonas._env_real` mantém `CS_FABRICA_DIR`;
    - `TestFonteUnica` reescrito; ajustados `test_emit.py`, `test_iter3_emit.py`; novo `test_iter35_emit.py`.
  - 2º, opus, depois da D-105:
    - `scripts/harness/engine/nomes.json5`: só `playbooks: "regeneracao/roteiros"` vira `"projeto/conhecimento/roteiros"`;
    - `scripts/emit/validate.py` (`_orphans`): sem SHARED em uso, não varre os roteiros pela raiz dos mapas. Preserva o comportamento anterior; sem isso, `validate --platforms claude-code` depois de emitir as 4 plataformas acusava os roteiros como órfãos (RC 1);
    - +2 testes em `test_iter35_emit.py`; caminho esperado dos roteiros atualizado em `test_iter31_emit_zonas.py`.
  - 3º, opus (ciclo 3): só `scripts/emit/tests/test_iter31_emit_zonas.py`. Os 7 nomes `def` do HEAD voltaram, com o corpo novo e uma docstring com o porquê. Os conjuntos de agentes e skills por plataforma voltaram a ser exatos. Saiu o `--force` desnecessário.
- **Arquivos da 07 alterados contra o HEAD:** `scripts/emit/{apply,platforms,validate}.py`, `scripts/emit/tests/{fixture,test_emit,test_iter3_emit,test_iter31_emit_zonas,test_iter35_emit}.py` e a linha `playbooks` de `scripts/harness/engine/nomes.json5`. Escopo conferido por snapshot a cada despacho; nenhum arquivo fora da lista; projeto vivo intacto.
- **CA-06:** TestCA06 4/5 nos 2 Pythons. O único vermelho é `fora da árvore: .swarm/LEIA-ME.md`, do install (task 08). `.swarm/regeneracao` e `.swarm/fonte` não aparecem mais no alvo. Comparação byte a byte HEAD × cópia feita pelo revisor: só mudam os 3 ponteiros dos roteiros nos cartões de Cursor, Copilot e Codex (D-105).
- **Régua do tech-lead** (`e2e.py rodar --suites emit,harness` com `CS_FABRICA_DIR` temporário):
  - emit: 147 OK em `python3` e em `/usr/bin/python3`, rodado também depois do ciclo 3;
  - harness: 774 testes, 4 falhas, 3 erros, 16 skips nos 2 Pythons. É o mesmo conjunto da base antes da D-105, com o diff vazio medido pelo executor em python3; em `/usr/bin/python3`, confirmei rodando só os módulos da 08, que somam exatamente 4F + 3E. Os 7 estão em arquivos da task 08: `test_iter31_zonas_instalador` (2E + 2F), `test_autonomy_install` (1E), `test_iter31_nomes.test_pastas_prefixo_mais_longo_vence`, `test_ledger_separado.test_validate_strict_after_cs_commands`. Aceito pela D-104; o QA e o portão exigem tudo verde;
  - `comm -23` dos nomes `def`: vazio nos 7 arquivos .py da 07;
  - guard-privacidade: 0 achados;
  - `~/.codebase-specialists`: inexistente.
- **Oráculo iter19:** RC 0, 39 testes OK, antes e depois da D-105. A cópia do mapa `pastas` no oráculo (`"playbooks": FORA + "roteiros"`) ficou velha, mas nenhum teste exercita os roteiros. É candidata a mudança oficial (decisão do founder) e não bloqueia.
- **Revisão** (instâncias isoladas, distintas dos executores; o snapshot confirmou que nenhuma escreveu):
  - revisor 1, opus: CHANGES_REQUESTED com 1 BLOQUEANTE (7 `def` de teste renomeados; o portão reprovaria) e 3 MENORES;
  - revisor 2, opus, sobre o ciclo 3: APPROVED, sem findings. Rodou mutações: agente ou skill a mais, ou faltando, reprova.
- **Ressalvas** (MENOR, candidatas ao BACKLOG, não adicionadas):
  - o manifesto agora mora na pasta da fábrica, que não é versionada. Num clone novo ou em outra máquina, tirar um agente do time e emitir de novo não poda os arquivos dele. O emit avisa (G7, RC 1, lista os órfãos; não falha mudo), mas a dica "rode `cs.py emit`" entra em laço. Vem da D-91/D-103;
  - resíduo inócuo: `- {"maps", "fonte"}` em `TestSoPlataformasEmUso`.
- **Para a task 08:**
  - `scripts/harness/install.py:117` (tabela do LEIA-ME cita `regeneracao/ … roteiros/`);
  - `scripts/harness/tests/test_iter31_zonas_motor.py:237` (caminho `.swarm/regeneracao/roteiros/novo.md`);
  - um alvo da 0.20.0 com `.swarm/regeneracao/roteiros/` depende do upgrade (09) ou da poda pelo manifesto.
- **Para a task 10:** `references/platforms.md:40`, `docs/01-conceitos.md:150`, `docs/09-upgrade.md:545`.
- **Ciclos:** a reabertura da 06 (o mesmo defeito de nome `def`) foi achada aqui. A lição vai para o prompt da 08: renomear `def` conta como remoção.

### Reabertura pela REVIEW da feature (CA-07)
- **Motivo:** com `<fábrica>/regeneracao` como symlink para outro alvo, o `cs.py emit` gravava o manifesto, o `_backup` (`.bak`/`.diff`) e os conflitos (`.proposed`) no outro alvo e saía com "G7: ok", exit 0. Classificação: [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO], mas o CA-07 promete recusar.
- **Executor:** Claude Code · general-purpose · opus, o mesmo despacho de 05, 07 e 08.
  - Em `scripts/emit/apply.py`, entram `_trava`, `_backup_base` e `_trava_apply`. O `apply()` confere todos os destinos da fábrica e da `.swarm/` antes da primeira escrita. Conflitos e manifesto gravam no caminho travado. O `safe_dest` dos arquivos do alvo fica intacto.
  - Se a recusa vier, sai `CsError` com exit 2, nenhum artefato é gravado e não aparece "G7: ok".
  - Testes: `test_iter35_emit.TestCA07TravaDoEmit`, 5 testes (RED→GREEN).
- **Revisor:** isolado, opus, veredito APPROVED. Testou symlink em `regeneracao`, `regeneracao/emit` (backup com `--force` e conflito), no arquivo do manifesto, no `.bak` e em `.swarm/projeto/contexto`: o outro alvo ficou intacto em todos. Caminho normal idêntico.
- **Régua:** suíte emit com 152 OK nos 2 Pythons (executor) e 152 OK no python3 (tech-lead); portão completo depois do ciclo 4 (ver task 11).
- **Nota:** o `_refresh_team_maps` regrava `deps`/`collision` do próprio alvo antes de recusar. Isso já era assim no HEAD, fica dentro da `.swarm/` e grava por `team/_shared_tmp/common.write_json`, que trava o destino antes de criar pasta.
- **Portão final** (2026-12-27 00:27 → 01:57, depois do ciclo 4): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; emit 152, verify 38, harness 803/16 skips, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto. Guardado em `local/tech-lead/iter35/11/portao-4-verde.out`.

### Handoff 08-TASK-INSTALL-ARVORE
- **Executores** (Claude Code · general-purpose):
  - **Ciclo 1 (sonnet):**
    - `scripts/harness/install.py`: sem `LEIA-ME.md` e sem `docs/`; `write_docs` (o nome ficou) só grava o `brief-schema.json5` em `motor/harness/`; backups do settings em `<fábrica>/copias/settings`, com o rótulo `fabrica:copias/...`; `_candidatos_gitignore` e `_sentinelas_das_zonas` sem as zonas da fábrica.
    - `scripts/harness/replace.py`: `BACKUP_REL` vira `fabrica:copias/harness-anterior`; `_swarm_entries` trata `motor/`, `projeto/`, `trabalho/` e `.engine/` como da skill.
    - `tests/fixture.py`: usa um `CS_FABRICA_DIR` temporário quando a variável falta.
    - Testes ajustados só no caminho esperado: `test_iter31_zonas_instalador` (o `_env_real` mantém `CS_FABRICA_DIR`), `test_autonomy_install`, `test_iter31_nomes`, `test_iter31_zonas_motor` (roteiros em `projeto/conhecimento/roteiros`), `test_ledger_separado`, `test_swarm_dir`.
    - Novo: `test_iter35_arvore.py`.
  - **Ciclo 2 (opus)**, para os 4 MENORES do revisor 1:
    - `replace.py` `_trava_backup`: recusa symlink na pasta da fábrica e em cada nível até o destino, depois aplica `cslib.fabrica.ensure_inside_fabrica`; roda antes de copiar e antes de remover; a recusa sai com exit 2 e nada é removido.
    - `gate`: `StateError` sai com exit 3, sem traceback.
    - Numa `.swarm/` inteiramente estranha, o que o replace poupa também é copiado para o backup, com sha conferido e entrada no MANIFEST (`_swarm_spared`, `plan["spared"]`). Decisão técnica do tech-lead: nada fica sem cópia, e o `veredito.md` continua no lugar.
    - Docstrings atualizadas em `replace.py` e `install.py`.
    - +4 testes (`TestReplaceTravas`). Cada um falhou antes da correção.
- **Arquivos alterados contra o HEAD:** `scripts/harness/{install,replace}.py`, `scripts/harness/tests/{fixture,test_autonomy_install,test_iter31_nomes,test_iter31_zonas_instalador,test_iter31_zonas_motor,test_ledger_separado,test_swarm_dir}.py` e o novo `scripts/harness/tests/test_iter35_arvore.py` (13 testes).
  - `m5_cenarios.py`, `test_iter19_estado.py` e `test_iter20_atestado.py` não mudaram.
  - O escopo foi conferido por snapshot nos 2 ciclos; o projeto vivo ficou intacto.
- **CA-01 / CA-05:** TestCA01 + TestCA05 com 8/8 nos 2 Pythons (o tech-lead rodou em `/usr/bin/python3`; o executor e o revisor, em python3).
  - O oráculo inteiro da iter35 contra a cópia, depois do ciclo 1, deu 37/44 nos 2 Pythons.
  - Os 7 vermelhos são do upgrade (task 09): 2 do CA-03 (mover inventário e grafo) e 5 do CA-04.
- **Obrigações herdadas, cumpridas:**
  - (02) os helpers que limpam `CS_*` mantêm `CS_FABRICA_DIR` (`fixture`, `_env_real`, `test_ledger_separado`, `test_swarm_dir`);
  - (06) `mem.py` e `nomes.json5` são instalados juntos por `DATA_FILES` (`test_iter35_arvore.test_mem_e_nomes_instalados_juntos`, byte a byte);
  - (05) o `veredito.md` é preservado ao reinstalar e no replace;
  - backups na fábrica, nunca em `.swarm/trabalho/copias`.
- **Régua do tech-lead** (`e2e.py rodar --suites harness`, com `CS_FABRICA_DIR` temporário e TMPDIR no scratchpad):
  - harness: **787 OK, 16 skips, em `python3` e em `/usr/bin/python3`**, RESULTADO VERDE; na base eram 774 testes com 4F + 3E, todos destes arquivos;
  - `comm -23` dos nomes `def`: vazio em todos os .py da lista;
  - guard-privacidade: 0, arquivo por arquivo;
  - `~/.codebase-specialists`: inexistente.
  - Os 16 skips (`test_swarm_dir`, que precisa de repo v8 real) foram editados sem execução; o revisor 1 leu as edições e concluiu que fazem sentido.
- **Suíte upgrade (fora da seleção, medida porque o upgrade reinstala o harness), com HOME temporário:**
  - 124 testes, 12 falhas, 7 skips, nos 2 Pythons.
  - **Atribuição:** numa cópia com `install.py`, `replace.py` e `fixture.py` de volta ao HEAD, as MESMAS 12 falhas aparecem. A 08 não causou nenhuma; elas vêm da mudança das zonas (tasks 02–07).
  - Todas estão em arquivos da task 09:
    - `test_iter19_upgrade.TestStateFormatUpgrade`, ×5;
    - `test_iter31_upgrade`: `TestCiclo2.test_f7…`, `TestGitignoreInternoAlvoReal` ×3, `TestGitignoreInternoUnidade` ×2, `TestMover.test_layout_antigo…`.
- **Revisão** (instâncias isoladas, opus, distintas dos executores; o snapshot confirmou que nenhuma escreveu):
  - **Revisor 1:** APPROVED com 4 MENORES confirmados, corrigidos no ciclo 2:
    - backup seguia symlink para fora da fábrica;
    - traceback com fábrica relativa;
    - `.swarm/` estranha deixava arquivos sem backup;
    - docstrings velhas.
  - **Revisor 2:** APPROVED, sem findings. Conferiu as 4 fugas por symlink e o irmão com timestamp, nenhuma recusa em caso legítimo (raiz ou HOME symlink, `..`), e mutantes que derrubam os testes novos.
- **Ressalvas:**
  - o backup do settings no install (`<fábrica>/copias/settings`) não passa pela trava nova;
  - um `trabalho/copias/` da era 0.20.0 numa `.swarm/` estranha seria copiado também. Duplica e não perde nada.
- **Para a task 09:**
  - as 12 falhas do upgrade acima;
  - o `_env()` de `scripts/upgrade/tests/test_iter31_upgrade.py:364` ainda tira o `CS_FABRICA_DIR`: com o HOME real, grava em `~/.codebase-specialists` (régua rodada com HOME temporário por isso; a pasta apareceu lá);
  - um alvo 0.20.0 com `regeneracao/`, `fonte/` ou `trabalho/copias` depende do upgrade para sair.
- **Para a task 10:** a docstring do install não cita mais LEIA-ME nem `docs/`; os textos de `references/`, `docs/` e `SKILL.md` não foram tocados.

### Reabertura pelo QA (portão)
- **Motivo:** o portão de 2026-12-25 (portao.sh do HEAD) deu VERMELHO. Os diagnosticadores atribuíram à 08 a falha do iter27 CA04: a mensagem do replace trazia o caminho absoluto do backup na fábrica, e não o rótulo portátil. Também os helpers de teste da lista que ainda limpavam `CS_FABRICA_DIR`.
- **Executor:** Claude Code · general-purpose · opus (`ad32db62054736d19`, ciclo de reabertura).
  - `replace.py`: `_backup_rotulo(root, backup_dir)`. As mensagens de plano, resultado e falha usam `fabrica:copias/harness-anterior[-ts]`; `plan["backup_dir"]` continua absoluto, para o código.
  - `test_iter35_arvore.py`: `TestReplaceMensagemPortatil`. O arquivo tem 15 testes.
  - Nenhum `def` do HEAD foi removido.
- **Revisor:** Claude Code · general-purpose · opus (`a013f5fa2c5b487f3`), instância isolada e distinta do executor; o snapshot confirmou que não escreveu. Veredito APPROVED, com 2 MENORES que foram para o BACKLOG (B-134 itens 6 e 7):
  - nenhum teste em processo trava o `ev_rel` `fabrica:`;
  - numa falha depois do backup, a mensagem traz só o rótulo.
- **Régua (tech-lead)**, `local/tech-lead/iter35/08/regua-qa.out`, com `CS_FABRICA_DIR` temporário:
  - harness: 789 OK / 16 skips no `python3` (721,9 s) e no `/usr/bin/python3` (802,3 s); RESULTADO VERDE, rc=0;
  - oráculo iter27 (com a mudança oficial 06): 84/84 no `python3` (167,8 s) e no `/usr/bin/python3` (322,8 s);
  - oráculo iter31 (com a mudança oficial 02): 82/82 no `python3` (117,7 s) e no `/usr/bin/python3` (138,8 s);
  - HOME temporário: vazio; `~/.codebase-specialists`: inexistente.
- **Executor viu ENOENT:** durante a reabertura, o executor relatou um ENOENT no `copytree` do template. Coincidiu com a remoção das 183 pastas do HOME (D-106) e não se repetiu na régua do tech-lead (B-131).

### Reabertura pela REVIEW da feature (CA-07), ciclos 2 a 4
- **Ciclo 2:** mesmo despacho de 05 e 07. Executor: Claude Code · general-purpose · opus.
  - O backup do settings passa pela trava antes de qualquer escrita. O `_write` da `.swarm/` e da fábrica, o `write_config` e o `memory/agents` também passam.
  - Se a recusa vier, sai `StateError` com exit 2, sem atestado.
  - Testes: `TestInstallTravaDaFabrica`, 4 testes.
- **Revisor ciclo 2** (opus, isolado): aprovou os 4 escritores. Abriu um [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO], com cenários medidos: num alvo sem `.git`, com symlink em `.swarm/.engine` ou em `.swarm/trabalho`, o caminho `install._apply` → `init_target_state` → `tree.init` gravava no outro alvo. Também pelo `emit`, via `refresh_engine`.
  - Havia duas correções possíveis: no motor (`tree.py`/`engine.py`, fora da lista) ou por pré-checagem no install (dentro da lista). O tech-lead escolheu a pré-checagem.
- **Ciclo 3:** executor opus.
  - Entram `_destinos_da_instalacao` e `_pre_checar`, chamada na primeira linha do `_apply`. Ela passa pela trava todos os destinos do install e do init do estado: motor, comandos, docs, config, atalhos, adapters, `.engine/`, as zonas de `hcore.TREE_ZONES`, eventos, INDICE e `memory/agents`.
  - Se a recusa vier, sai exit 2, nada escrito em nenhum dos alvos. O `--dry-run` recusa igual.
  - Testes: `TestInstallPreChecagemDoEstado`, 7 testes (A/B/C/CLI/dry/emit RED→GREEN; caminho normal verde).
- **Revisor ciclo 3** (opus, isolado): APPROVED.
  - 24 cenários com symlink (install e emit, incluindo reinstalação) recusam sem gravar.
  - Caminho normal idêntico ao portão anterior nos 2 Pythons: 55 e 57 arquivos, mesmas saídas.
  - Achado [MENOR·REGRESSÃO·CONFIRMADO]: a lista incluía o backup do `tree.migrate`, que o install nunca chama. Com board legado, isso criava a pasta da fábrica à toa e, com a raiz inutilizável, o install saía 2.
- **Ciclo 4:** executor opus.
  - Removeu essa entrada.
  - Testes: `TestInstallPreChecagemBoardLegado`, 3 testes RED→GREEN. Com eles, test_iter35_arvore, test_autonomy_install e test_iter19_estado dão 65 OK nos 2 Pythons.
- **Revisor ciclo 4** (opus, isolado): APPROVED, sem findings.
  - A entrada era inalcançável e nenhum destino alcançável saiu da lista.
  - O mutante falha os 3 testes.
  - Os experimentos com `.engine` e com board legado + `trabalho` em symlink recusam sem gravar.
- Nenhum `def` do HEAD removido. Privacidade: 0. Nenhum revisor escreveu (snapshots).
- **Régua:** o portão completo, rodado depois do ciclo 4 (ver task 11).
- **Para o BACKLOG** (B-134 item 11): a raiz no motor (`tree.py:347-357` init, `engine.py:1830` init_state) continua sem trava própria; a iter35 cobre esse caminho pela pré-checagem do install.
- **Portão final** (2026-12-27 00:27 → 01:57, depois do ciclo 4): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; emit 152, verify 38, harness 803/16 skips, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto. Guardado em `local/tech-lead/iter35/11/portao-4-verde.out`.

### Handoff 09-TASK-UPGRADE-LIMPA
- **Executor:** Claude Code · general-purpose · model sonnet (ciclo 1).
  - `scripts/upgrade/core.py` ganhou a ação `mover-para-fabrica` (`do_fabrica`, `fabrica_plano`, `_com_fabrica`). Ela entra sozinha no plano quando há rastro ou layout antigo, sem depender do catálogo, e roda depois do `mover-para-zonas` e antes de schema/scan/harness/emit.
  - Leva `regeneracao/`, `trabalho/{temporario,copias}`, `fonte/`, `docs/`, `LEIA-ME.md` e `sanitize.json5`, todos dentro de `.swarm/`, para a pasta da fábrica, com sha conferido por arquivo. Leva `regeneracao/{inventario,grafo}.json5` e `regeneracao/roteiros/**` para `projeto/conhecimento/`, pelo mapa (`zonas.pasta`).
  - Destino existente com conteúdo diferente é conflito e o upgrade recusa; destino idêntico descarta a origem.
  - Backup do upgrade em `fabrica:copias/upgrade-<de>-<para>` (`backup_abs`; `make_backup` e `restore_backup` adaptados).
  - O plano simula com uma fábrica temporária (`_FAB_SIM`).
  - O `verify` pula o `emit validate`, com aviso, quando falta o inventário (alvo podado à mão).
  - O `.gitignore` interno só troca `memory/index/`; `tmp/` e `backups/` saíram do alvo.
  - `scripts/upgrade/version.py`: `mover-para-fabrica` entra em KINDS.
  - Testes:
    - o `_env()` de `test_iter31_upgrade` mantém `CS_FABRICA_DIR` (obrigação da 02); `test_iter19_upgrade.temp_env` e `test_upgrade.cs` também;
    - os testes mudaram só no caminho esperado;
    - novo: `test_iter35_upgrade.py` (15 testes).
- **Arquivos alterados contra o HEAD:** `scripts/upgrade/{core,version}.py`, `scripts/upgrade/tests/{test_iter19_upgrade,test_iter31_upgrade,test_upgrade}.py` e o novo `test_iter35_upgrade.py`. `cli.py` não mudou. Escopo conferido por snapshot; projeto vivo intacto.
- **CA-04:** TestCA04 7/7. **CA-03 (parte do upgrade):** TestCA03 3/3.
  - O **oráculo iter35 inteiro contra a cópia dá 44/44 em `python3` e em `/usr/bin/python3`** (o tech-lead rodou depois da 09).
  - Antes da 09 eram 37/44, e os 7 vermelhos eram todos do upgrade.
- **Régua do tech-lead** (`e2e.py rodar --suites upgrade`, com `CS_FABRICA_DIR` temporário e **SEM HOME temporário**):
  - upgrade: 139 OK, 7 skips, nos 2 Pythons, RESULTADO VERDE. A base era 124 testes com 12 falhas, todas das zonas (tasks 02–07), atribuídas na Handoff da 08;
  - `~/.codebase-specialists` não foi criado, o que prova a correção do `_env()`;
  - `comm -23` dos nomes `def`: vazio nos 5 .py que existem no HEAD;
  - guard-privacidade: 0, arquivo por arquivo.
  - Os 7 skips são de `test_upgrade.py` (sem `CS_UPGRADE_LEGACY_TARGET`), e a edição desse arquivo não foi executada.
- **Revisão:** revisor isolado sonnet, APPROVED. É uma instância distinta do executor, e o snapshot confirma que não escreveu. Ele conferiu:
  - nenhum caminho remove arquivo sem backup ou fábrica com sha conferido;
  - `docs/` e `LEIA-ME.md` são os de dentro de `.swarm/` (`RASTRO_FORA_DAS_ZONAS` resolvido contra `state_root`); o `docs/` do projeto do usuário não é tocado;
  - `.swarm/outra-ferramenta/` e o `veredito.md` ficam intactos;
  - idempotência e alvo podado;
  - a mudança do `.gitignore` interno vem do desenho, não é teste enfraquecido;
  - nenhum caminho absoluto em arquivo versionado.
- **Ressalvas** (3 MENORES do revisor, candidatas ao BACKLOG, não adicionadas e não corrigidas porque nenhuma perde dado nem quebra garantia de CA):
  - (1) `core.py:2429`: o pulo do `emit validate` sem inventário aparece só em stdout, e não fica registrado no `upgrade_history`. Um inventário ausente por outro motivo que não a poda passa com exit 0 sem o G7;
  - (2) `core.py:1262`: se o upgrade falhar depois do `do_fabrica`, `trabalho/temporario` e as cópias antigas ficam só na fábrica, sem perda e com sha conferido, e o aviso de falha não diz isso;
  - (3) SUSPEITA, não executada, `core.py:1281`: um rerun depois de falha no meio, com symlink já copiado ao destino, faz a trava recusar em vez de descartar a origem idêntica.
- **Para a task 10:**
  - a entrada da 0.21.0 em `references/migrations.json5` (`{kind: "harness"}`) é necessária para um alvo 0.20.0 migrar; `{kind: "mover-para-fabrica"}` é aceita, mas é opcional;
  - os textos de `docs/09-upgrade.md` e `references/*` sobre o backup em `.swarm/trabalho/copias/` ficaram velhos;
  - o plano do upgrade imprime `fabrica:copias/…`.

### Reabertura (só texto) — 2026-12-25
- **Motivo:** na conferência da task 10, o tech-lead achou a docstring e o help de `scripts/upgrade/cli.py:4`, que vira o `cs.py upgrade --help` e entra no `docs/06` gerado, dizendo "backup em .swarm/trabalho/copias/upgrade-<de>-<para>/". Desde o ciclo 1 o backup é `fabrica:copias/upgrade-<de>-<para>/`.
- **Executor:** Claude Code · general-purpose · model opus. Mudou só texto: o help de `cli.py` e o comentário de `core.py:~104`.
- **Régua do tech-lead:**
  - upgrade: 139 OK, 7 skips, em `python3` e em `/usr/bin/python3`;
  - `comm -23`: vazio;
  - guard-privacidade: 0;
  - `~/.codebase-specialists`: inexistente;
  - escopo: só os 2 arquivos.
- **Revisão:** revisor isolado sonnet, APPROVED. Conferiu `FAB_BK`, `backup_rel` e `backup_abs` → `<fábrica>/copias/upgrade-…`. A mesma instância revisou a reabertura da 05, com matriz separada.
- **Ressalvas** (texto velho que não engana, porque as pastas citadas já não existem depois do upgrade):
  - `core.py:903-904`: aviso quando o `.gitignore` interno não é arquivo comum ("confira que trabalho/copias/ e trabalho/temporario/ ficam fora do commit");
  - `core.py:~1110`: comentário;
  - `core.py:1564/1770`: a mensagem do migrate state-tree cita `.swarm/backups/`. É PRÉ-EXISTENTE e descreve o layout antigo.

### Reabertura pela REVIEW da feature, ciclo 2 (CA-07)
- **Motivo:** a review isolada (opus, ciclo 2) achou um [BLOQUEANTE·REGRESSÃO·CONFIRMADO] em `do_fabrica`: o conteúdo de `plano["conhecimento"]` era levado sem trava. Num alvo 0.19 sem `.git`, com `.swarm/projeto/conhecimento` em symlink para outro alvo, o `upgrade --apply` saía 0 e criava `inventario.json5` e `grafo.json5` no outro alvo.
- **Executor:** Claude Code · general-purpose · opus.
  - Nova seção "trava de escrita do upgrade" em `scripts/upgrade/core.py`, com travas puras que não criam nada (`_recusa_swarm`, `_recusa_fab`, …).
  - `fabrica_plano` passa a conferir, antes de qualquer escrita, destinos, origens, topos e topo em symlink. Uma recusa vira conflito, que gera BLOQUEIO no plano, exit 3 e nada escrito. O `do_fabrica` levanta erro antes do `garantir`.
  - A mesma classe foi corrigida no `mover-para-zonas` e em 6 escritores no ponto da escrita: rename, `translate_emit_data`, `_escreve_texto`, `_migra_agente`, `_apaga_antigos` e a restauração.
  - Testes: `TestTravaDeEscrita` (18 testes, 17 de RED para GREEN). Suíte upgrade: 157 OK / 7 skips nos 2 Pythons.
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito: APPROVED.
  - Testou symlink em 17 pontos (conhecimento, regeneracao, trabalho, copias, temporario, fonte, projeto, `.swarm`, roteiros, fábrica, copias/regeneracao da fábrica, arquivo de destino). Em todos, o `--dry-run` deu BLOQUEIO e o `--apply` saiu 3, e as fotos ficaram idênticas.
  - CA-04 sem regressão contra o portão anterior: 0.19 e 0.20, com e sem `.git`, saída idêntica, 2º upgrade sem mudança, falha injetada com backup restaurado.
  - O exit 2/1 → 3 em "fábrica symlink" não quebra contrato (`docs/09-upgrade.md`).
  - Os testes falham num mutante.
- **Ressalva:** MENOR·PRÉ-EXISTENTE. Com `copias/` da fábrica em symlink e sem backups antigos, a recusa só acontece no `make_backup`, com exit 2 e nada escrito. Vai para o BACKLOG (B-134 item 12).
- **Fora do escopo** (D-108 / B-135): as raízes fora da `.swarm/` que a restauração regrava.
- **Portão final** (2026-12-27 09:57 → 11:54, depois das reaberturas 03/04/09): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; upgrade 157/7 skips, probes 98, sanitize 12, harness 803, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-5-verde.out`).

### Handoff 10-TASK-DOCS-VERSAO
- **Executores** (Claude Code · general-purpose):
  - **Ciclo 1 (sonnet)**, 29 arquivos:
    - `VERSION` 0.21.0; a linha "Versão: **0.21.0**" do `README.md` (D-96);
    - `references/migrations.json5`: `version: "0.21.0"` e a entrada `to: "0.21.0"` com `actions: [{kind: "harness"}]`. `mover-para-fabrica` não foi listada: ela entra sozinha no plano;
    - a árvore canônica D-92 e a pasta da fábrica em `docs/02`, `references/{ARCHITECTURE,harness}.md`, `SKILL.md`, `MODO-DE-USO.md`, `docs/README.md`, `docs/01`;
    - `veredito.md` e G4 NOT_RUN em `docs/01` e `docs/02`;
    - `--out` dentro do alvo dá rc 2 e o destino é `{tmp}`: `SKILL.md`, `references/{probes.md,prompts.json5,stages.json5}`, `docs/08`, `docs/fases/05`;
    - `docs/09-upgrade.md`: backup em `fabrica:copias/upgrade-<de>-<para>/`, a ação `mover-para-fabrica`, uma nota de que a tabela da 0.19.0 é histórica e a seção nova "Migração 0.21.0", que é a única onde as zonas antigas aparecem como alvo;
    - troca de caminho em `docs/05`, `docs/fases/00..04,06`, `docs/exemplos/walkthrough-py-billing.md`, `references/{platforms,team-schema}.md`;
    - `scripts/stage/tests/test_iter4_stages.py` e `scripts/doctests/tests/test_commands_parse.py`: só o caminho esperado (D-105).
  - **Ciclo 2 (opus):**
    - `docs/06-referencia-cli.md` regenerado só pelo gerador (`scripts/doctests/gerar_referencia_cli.py --write`), depois das reaberturas de texto da 05 e da 09;
    - 3 ajustes de texto (F-2, F-3, F-4) em `docs/fases/05-validate.md`, `docs/exemplos/walkthrough-py-billing.md` e `docs/09-upgrade.md:81`.
- **Escopo:** conferido por snapshot nos 2 ciclos, todos os arquivos dentro da lista de 29; projeto vivo intacto. Nenhum código, fora os 2 testes.
- **CA-01 (texto):** TestCA01 4/4. Varredura do AC rodada pelo tech-lead (`grep -rnE 'regeneracao/|\.swarm/fonte|LEIA-ME|trabalho/temporario|trabalho/copias' docs references SKILL.md MODO-DE-USO.md`). O que sobra é só:
  - (a) `fabrica:regeneracao/...` e `<pasta da fábrica>/regeneracao/...`, a subpasta real DENTRO da fábrica (esta segunda forma vem do help de probes e panel);
  - (b) a tabela histórica da Migração 0.19.0 (`docs/09-upgrade.md:527-559`, com a nota da l.564);
  - (c) a seção "Migração 0.21.0" (`docs/09-upgrade.md:637-652`);
  - (d) negações ("o install não grava LEIA-ME/docs; o emit não grava fonte/");
  - (e) `references/harness.md:22`, que lista o conteúdo da pasta da fábrica.
- **Régua do tech-lead** (`e2e.py rodar --suites doctests,upgrade,emit,stage`, com `CS_FABRICA_DIR` temporário), VERDE nos 2 Pythons:

  | Suíte | `python3` | `/usr/bin/python3` |
  |---|---|---|
  | doctests | 26 OK | 26 OK, 1 skip (região do docs/06 só vale em ≥3.10, como no HEAD) |
  | upgrade | 139 OK, 7 skips | 139 OK, 7 skips |
  | emit | 147 OK | 147 OK |
  | stage | 54 OK | 54 OK |

  - Gerador `--check`: rc 0 no 3.13. No 3.9 dá rc 1, só por formatação do argparse; o tech-lead confirmou que o HEAD também dá rc 1 no 3.9.
  - `comm -23` nos 2 testes: vazio.
  - guard-privacidade: 0 nos 29 arquivos, arquivo por arquivo.
  - `~/.codebase-specialists`: inexistente.
- **Revisão** (instâncias isoladas, sonnet; o snapshot confirma que nenhuma escreveu):
  - revisor 1: CHANGES_REQUESTED. F-1 (o `docs/06` divergia do help, por depender das reaberturas de texto da 05 e da 09) e 3 MENORES de texto. O conteúdo foi julgado certo: entrada e nota 0.21.0 batem com a ação real do upgrade, e nenhuma seção foi reescrita fora das zonas;
  - revisor 2, sobre o ciclo 2: APPROVED, sem findings.
- **Conferência do tech-lead que reabriu outras tasks:** mensagens de código ao usuário com zona antiga, em `scripts/verify/cli.py` (05) e `scripts/upgrade/cli.py` (09). Foram corrigidas nas reaberturas de texto, aprovadas, e só então o `docs/06` foi regenerado.
- **Ressalvas:**
  - 2 linhas do help do `panel` e do `probes` usam o rótulo `<pasta da fábrica>/regeneracao/...` em vez de `fabrica:`. Está correto, só não é uniforme;
  - limite conhecido, que já estava no HEAD e foi atualizado em `docs/08`, `probes.md` §11 e `docs/fases/05`: a cópia do exame em `{tmp}` é irmã de `fabrica:regeneracao/`, então o banco de sondas fica alcançável por caminho relativo. Para certificação estrita, use um `--out` fora do alvo e da fábrica.

### Handoff 11-TASK-QA
### Ciclo 1 — REJECT (QA interrompido)
- QA: Claude Code · general-purpose · sonnet.
- O agente morreu com o sono da máquina e foi encerrado a pedido, sem novos comandos.
- O portão dele (portao.sh do HEAD) ficou VERMELHO, sem FIM:
  - iter10: 20 falhas + 1 erro;
  - iter16: 6 falhas;
  - iter27: 1 falha (3.13) / 2 falhas (3.9);
  - iter31: 2 falhas;
  - cslib: SEM RESULTADO.
- Diagnóstico por 2 diagnosticadores, depois as reaberturas 02/03/04/08 e as decisões D-106/D-107 (ver HISTORICO).
- Retorno guardado em `local/tech-lead/iter35/11/retorno-qa-1.txt`.

### Ciclo 2 — ACCEPT
- **Portão** rodado pelo tech-lead com o portao.sh da cópia (task 13), via `local/tech-lead/iter35/11/rodar-portao.sh`.
  - 2026-12-26 21:01 → 22:42, HEAD c6a0f1e, 154 arquivos, 2 Pythons (3.13.3 e 3.9.6).
  - `local/portao-iter35/portao.out`: **RESULTADO: VERDE · FIM**, rc=0, 83 resultados OK, 0 FAIL/ERROR/SEM RESULTADO.
  - Nenhum `def` removido. Sem "FABRICA NO HOME" (home-antes = home-depois = vazio).
  - Suítes, todas OK nos 2 Pythons: cslib 61, doctests 26, emit 147, facts 6, harness 789/16 skips, interview 8, memory 96, panel 13, probes 89, sanitize 8, scan 90/1 skip, stage 54, team 72, upgrade 139/7 skips, verify 34, evals 10, harness-dev 85.
  - Oráculos, OK nos 2 Pythons: iter35 44/44, iter15 28, iter19 39, iter21 64, iter27 84, iter31 82, iter33 10, iter16 por classe (U1×2, U2, U3, U4, U8–10, U11, U5-orchestrator, U12) e os 5 testes do U5CheckDiff (sem o guard_off).
  - Portão anterior interrompido por erro do tech-lead: no zsh, `$O16:t…` é modificador de histórico, e as classes do iter16 apontaram para um diretório inexistente. Guardado em `portao-2-interrompido.out`; o comando passou para um script bash que confere os diretórios antes de rodar.
- **D-106 (conferência à parte, HEAD × cópia limpa do portão, 2 Pythons)**, `local/tech-lead/iter35/11/apart.out`:

  | Oráculo | Falhas no HEAD | Falhas na cópia | Novas |
  |---|---|---|---|
  | iter10 `test_estado_arvore` | 29 | 21 | 0 |
  | iter16 U5 guard_off | 1 | 1 | 0 |
  | iter11 | 10 | 10 | 0 |

  - HOME temporário vazio nos 12 logs.
  - Defeito de rótulo do script: `/usr/bin/python3` também sai como `python3`, então os `.falhas` guardam só o bloco do 3.9. A comparação de cada bloco foi feita ao fim dele.
- **QA ciclo 2:** Claude Code · general-purpose · sonnet, instância nova.
  - Conferiu o portão e o apart, e rodou `test_iter35 -v` (3.13) contra a cópia limpa: 44 OK em 310 s.
  - Matriz: CA-01 4 · CA-02 5 · CA-03 3 · CA-04 7 · CA-05 4 · CA-06 5 · CA-07 5 · CA-08 4 · CA-09 4 testes, todos PASS em 3.13 (verboso) e 3.9 (agregado do portão). TestCalibracao 3 PASS.
  - **SWARM** (alvo-fixture, `full_factory()`):

    | Árvore | `.swarm` | Pasta da fábrica | Raiz do `.swarm` |
    |---|---|---|---|
    | HEAD | 124 arquivos / 1.063.516 B | — | `.engine .gitignore LEIA-ME.md docs fonte motor projeto regeneracao sanitize.json5 trabalho` |
    | Cópia | 59 arquivos / 940.085 B | 31 arquivos / 64.001 B | `.engine .gitignore motor projeto trabalho` |

  - `oracle verify`: oráculo intacto.
  - Snapshots antes e depois do QA (cópia, cópia limpa do portão, projeto vivo): `mudou` vazio. `~/.codebase-specialists` inexistente.
- **Limites:**
  - por-CA no 3.9 só pelo agregado (44/44);
  - a régua não mede qualidade de uso real.

### Ciclo 3 — ACCEPT (depois da reabertura CA-07 de 05/07/08)
- **Por que houve ciclo 3:** a review da feature (ciclo 1, CHANGES_REQUESTED) encontrou o CA-07 aberto. As tasks 05, 07 e 08 foram reabertas e o código mudou, então o ACCEPT do ciclo 2 deixou de valer.
- **Portão** rodado pelo tech-lead (`rodar-portao.sh`): 2026-12-27 00:27 → 01:57, HEAD c6a0f1e, 154 arquivos.
  - Resultado: **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
  - Suítes: harness 803/16 skips (+14 testes do CA-07), emit 152, verify 38, e as demais iguais às do ciclo 2.
  - Oráculos: iter35 44/44, 15, 16 (por classe, sem o guard_off), 19, 21, 27, 31 e 33, todos verdes nos 2 Pythons.
  - Cópia guardada em `portao-4-verde.out`.
- **D-106** (`apart.out`, rótulos com versão py313/py39):

  | Oráculo | HEAD | Cópia | Falhas novas |
  |---|---|---|---|
  | iter10 | 29 | 21 | 0 |
  | iter16-U5 guard_off | 1 | 1 | 0 |
  | iter11 | 10 | 10 | 0 |

  Os resultados foram idênticos nos 2 Pythons, e o HOME temporário ficou vazio.
- **QA ciclo 3:** Claude Code · general-purpose · sonnet, instância nova.
  - Execução própria: `test_iter35 -v` em python3, 44/44 em 179 s. Matriz por CA igual à do ciclo 2, todos PASS (o 3.9 vem do agregado do portão).
  - CA-07: inclui as classes novas `TravaDaFabrica` (4), `TestCA07TravaDoEmit` (5), `TestInstallTravaDaFabrica` (4), `TestInstallPreChecagemDoEstado` (7) e `TestInstallPreChecagemBoardLegado` (3), todas verdes nas suítes do portão.
  - SWARM: HEAD com 124 arquivos / 1.063.506 B; cópia com 59 arquivos / 940.083 B, mais a pasta da fábrica com 31 arquivos / 64.001 B.
  - `oracle verify`: intacto.
  - Snapshots da cópia e da cópia limpa do portão: o QA não escreveu nada.

### Ciclo 4: ACCEPT (depois das reaberturas 03, 04 e 09, D-108)

- **Portão** (`rodar-portao.sh`, 2026-12-27 09:57 → 11:54, HEAD c6a0f1e, 154 arquivos)
  - Resultado: **RESULTADO: VERDE · FIM** nos 2 Pythons. 83 OK, 0 falhas.
  - Nenhum `def` removido. Sem FABRICA NO HOME.
  - Suítes: harness 803, emit 152, verify 38, upgrade 157/7, probes 98, sanitize 12.
  - Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
  - Saída guardada em `portao-5-verde.out`.
- **D-106** (`apart.out`): falhas iguais no HEAD e na cópia, nada novo. Idêntico nos 2 Pythons. HOME temporário vazio nas 12 execuções.
  - iter10: 29 no HEAD × 21 na cópia, 0 novas.
  - iter16-U5 guard_off: 1 × 1, 0 novas.
  - iter11: 10 × 10, 0 novas.
- **QA ciclo 4:** Claude Code · general-purpose · sonnet, instância nova.
  - `test_iter35 -v` em python3: 44/44 em 267,7 s.
  - Matriz CA-01 a CA-09: toda PASS. O 3.9 vem do agregado do portão.
  - CA-07: oráculo (5) mais as classes de trava em 6 suítes.
  - SWARM:
    - HEAD: 124 arquivos / 1.063.681 B.
    - Cópia: 59 arquivos / 940.119 B, mais a pasta da fábrica com 31 / 64.001 B.
  - `oracle verify`: intacto.
  - Snapshots: o QA não escreveu nada.

### Ciclo 5: ACCEPT (depois da reabertura da 03, `probes existence`)

**Portão** (`rodar-portao.sh`, 2026-12-27 12:31 → 13:59, HEAD c6a0f1e, 154 arquivos)
- **RESULTADO: VERDE · FIM** nos 2 Pythons.
- 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
- Suítes: harness 803, emit 152, verify 38, upgrade 157, probes 105, sanitize 12.
- Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
- Saída guardada em `portao-6-verde.out`.

**D-106** (`apart.out`): idêntico nos 2 Pythons, nada novo. HOME temporário vazio.

| Oráculo | HEAD | Cópia | Novas |
|---|---|---|---|
| iter10 | 29 | 21 | 0 |
| iter16-U5 guard_off | 1 | 1 | 0 |
| iter11 | 10 | 10 | 0 |

**QA ciclo 5:** Claude Code · general-purpose · sonnet, instância nova.
- `test_iter35 -v` em python3: 44/44 em 182 s.
- Matriz CA-01..CA-09: toda PASS. O 3.9 vem do agregado do portão.
- SWARM:
  - HEAD: 124 arquivos / 1.063.502 B.
  - Cópia: 59 arquivos / 940.083 B, mais a pasta da fábrica com 31 arquivos / 64.001 B.
- `oracle verify`: intacto.
- Snapshots: o QA não escreveu.

### Ciclo 6: ACCEPT (depois da reabertura de 02 e 04, porteiro do rastro, CA-04)

**Portão** (`rodar-portao.sh`, de 2026-12-27 15:07 a 15:44)
- HEAD 4b01129, que é c6a0f1e mais um commit que só mexe em `.claude/state/`; 154 arquivos.
- **RESULTADO: VERDE · FIM** nos 2 Pythons: 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
- Suítes: cslib 76, harness 803, emit 152, verify 38, upgrade 157, probes 105, sanitize 12.
- Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
- Saída guardada em `portao-7-verde.out`.

**D-106** (`apart.out`): idêntico nos 2 Pythons, nenhuma falha nova. HOME temporário vazio nas 12 execuções.

| Oráculo | HEAD | Cópia | Novas |
|---|---|---|---|
| iter10 | 29 | 21 | 0 |
| iter16-U5 guard_off | 1 | 1 | 0 |
| iter11 | 10 | 10 | 0 |

**QA ciclo 6:** Claude Code · general-purpose · sonnet, instância nova.
- `test_iter35` em python3: 44/44 em 79 s.
- Matriz CA-01 a CA-09: toda PASS. O 3.9 vem do agregado do portão.
- SWARM: o HEAD tem 124 arquivos / 1.063.652 B. A cópia tem 59 arquivos / 940.114 B, mais a pasta da fábrica com 31 arquivos / 64.001 B.
- `oracle verify`: intacto.
- Snapshots: o QA não escreveu nada.

### Ciclo 7: ACCEPT (depois da reabertura de 04 e 05 antes do aceite, vazamento da fábrica no HOME, B-134 item 14, D-110)

**Portão** (`rodar-portao.sh`, de 2026-12-28 17:15 a 18:49)
- HEAD 23a1bae, que é c6a0f1e mais commits só de `.claude/state/` e as mudanças oficiais D-107 dos oráculos iter27/iter31; 154 arquivos.
- **RESULTADO: VERDE · FIM** nos 2 Pythons: 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
- Suítes: cslib 76, harness 803, emit 152, verify 41, upgrade 157, probes 105, sanitize 12, stage 54.
- Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
- Saída guardada em `portao-8-verde.out`.

**D-106** (`apart.out`): idêntico ao ciclo 6 nos 2 Pythons, nenhuma falha nova. HOME temporário vazio nas 12 execuções.

| Oráculo | HEAD | Cópia | Novas |
|---|---|---|---|
| iter10 | 29 | 21 | 0 |
| iter16-U5 guard_off | 1 | 1 | 0 |
| iter11 | 10 | 10 | 0 |

**QA ciclo 7:** Claude Code · general-purpose · sonnet, instância nova (`retorno-qa-7.txt`).
- `test_iter35` em python3: 44/44 em 84 s.
- Matriz CA-01 a CA-09: toda PASS. O 3.9 vem do agregado do portão. O oráculo iter35 não mudou: a correção D-110 não mexeu em nenhum CA.
- SWARM: o HEAD tem 124 arquivos / 1.063.666 B. A cópia tem 59 arquivos / 940.116 B, mais a pasta da fábrica com 31 arquivos / 63.997 B.
- `oracle verify`: intacto.
- Snapshots (cópia de trabalho, cópia limpa do portão, projeto vivo): o QA não escreveu nada.

### Handoff 12-TASK-REVIEW
### Ciclo 1 — CHANGES_REQUESTED
- **Revisor:** Claude Code · general-purpose · opus, instância isolada que nunca executou nada na feature.
  - Base: HEAD c6a0f1e + cópia; 30 arquivos lidos.
  - Snapshots antes e depois (cópia e projeto vivo): o revisor não escreveu. `~/.codebase-specialists` continua inexistente.
- **Matriz:**
  - CA-01, 02, 03, 05, 06, 08, 09: PASS (portão nos 2 Pythons + oráculo rodado pelo revisor).
  - CA-04: PASS, com três experimentos num alvo 0.19.1:
    - conflito na fábrica: exit 3 e nada mudou;
    - falha no meio do mover-para-fabrica: backup restaurado e 0 sha perdido;
    - symlink em `projeto/conhecimento`: recusado no plano.
  - **CA-07: FAIL.** O TestCA07 passa, mas três escritores gravam em OUTRO alvo por symlink, com exit 0: `cs.py emit` grava o manifesto e `cs.py report` grava `report.md` e `veredito.md`. Os escritores que já tinham a trava recusam certo.
- **Findings:**
  - [BLOQUEANTE·REGRESSÃO·CONFIRMADO] `scripts/verify/report.py:95-115` `write_veredito`: grava e atesta `veredito.md` por symlink de `.swarm/projeto/aprovacoes`. **Reabre a 05.**
  - [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO, mas CA-07 FAIL]:
    - `scripts/emit/apply.py` (manifesto, `_backup`, conflitos) e `scripts/verify/report.py:184-193` (`report.md`) gravam pelo symlink `<fábrica>/regeneracao`;
    - o backup do settings no install (B-134 item 5) é da mesma classe.
    - O CA-07 promete justamente recusar symlink: **reabre a 05, a 07 e a 08.**
  - [MENOR·REGRESSÃO·CONFIRMADO] `hcore.zpath("backups")` manda o backup do `migrate state-tree` para a fábrica. Dois efeitos:
    - o evento `arvore.migrate` grava, no `eventos.jsonl` versionado, um `data.backup` com o caminho relativo da máquina até a fábrica;
    - o backup vai sem trava, porque `tree.py` está fora da lista.
    - Vai para o BACKLOG (B-134 item 8).
  - [MENOR·REGRESSÃO·CONFIRMADO] `upgrade/core.py`: com `mover-para-fabrica` em EXPLICIT_KINDS, a conferência `preserved_violations` deixa de rodar nos upgrades 0.19/0.20 → 0.21. Além disso, `PRESERVED_PATHS` lê `interview.jsonl` e `cards/status.json5` no lugar antigo. Vai para o BACKLOG (B-134 item 9).
- **Destino:** um executor opus (ciclo de reabertura) para 05, 07 e 08 juntas. Os arquivos são disjuntos e o defeito é o mesmo: falta passar cada destino por `paths.ensure_inside_specialists`. Prompt: `local/tech-lead/iter35/r12/prompt-executor.txt`.

### Ciclo 2 — CHANGES_REQUESTED
- **Revisor:** Claude Code · general-purpose · opus. Instância isolada e nova: não fez a revisão do ciclo 1 nem executou nada.
  - Base: HEAD c6a0f1e + cópia, 24 arquivos lidos.
  - A cópia do portão de 00:27 é idêntica à cópia de trabalho nos 153 arquivos (`cmp`).
  - Snapshots antes e depois: o revisor não escreveu.
- **Matriz:**
  - CA-01, 02, 03, 05, 06, 08 e 09: PASS.
  - CA-04: PASS. Rodou TestCA04+TestCA07 nos 2 Pythons. Também provocou três falhas e em nenhuma perdeu dado:
    - conflito entre o inventário antigo e o novo: exit 3, nada escrito;
    - symlink em `trabalho/copias`: backup restaurado;
    - pasta `copias` da fábrica como symlink: exit 2.
  - **CA-07: FAIL.** Os ataques às correções do ciclo 1 foram todos recusados: report, verify, emit, install (com e sem git), backup do settings e upgrade com `copias` da fábrica. Mas o upgrade grava em outro alvo.
- **Finding:** [BLOQUEANTE·REGRESSÃO·CONFIRMADO] em `scripts/upgrade/core.py:1295-1296` (`do_fabrica`).
  - Cenário: alvo 0.19 sem `.git`, com `.swarm/projeto/conhecimento` como symlink para o de outro alvo.
  - O que acontece: `cs.py upgrade --apply --include-emitted` sai com 0 e cria `inventario.json5` e `grafo.json5` no outro alvo. A `regeneracao/` do alvo some.
  - Causa: o destino do move "conhecimento" não passa por `ensure_inside_specialists`.
  - Destino: **reabre a 09.**
- **Ressalvas B-134 1–11:** o revisor as conferiu e não considera nenhuma BLOQUEANTE.
- **Contratados neste ciclo** (decisão do tech-lead, para não haver uma quarta rodada do mesmo tipo):
  - executor da 09 (opus), com varredura de todos os escritores do upgrade;
  - explorador somente leitura (sonnet), varrendo todos os 51 arquivos de produto da feature atrás de escritores sem trava. Motivo: três revisões seguidas acharam escritores do mesmo tipo.

### Ciclo 3 — CHANGES_REQUESTED
- **Revisor:** Claude Code · general-purpose · opus. Instância isolada e nova, que não fez as revisões anteriores. Leu 34 arquivos e varreu por grep todo `rmtree`/`remove`/`unlink`/`open-w`/`replace`/`makedirs` em `scripts/**`, fora dos testes. Snapshots: não escreveu.
- **Matriz:** CA-01, 02, 03, 04, 05, 06, 08 e 09 dão PASS. TestCA04 e TestCA07 rodados nos 2 Pythons. **CA-07 dá FAIL.**
- **Findings:**
  - [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO] `scripts/probes/existence.py:247-250` (`author_feedback`). Com `<fábrica>/regeneracao/sondas/existence-fix` (ou `sondas`) em symlink, o `probes existence` APAGA arquivos na fábrica de outro alvo. É a mesma classe que a D-108 pôs na iter35. O mesmo caminho roda no `verify` (G2). **Reabre a 03.**
  - [MENOR·REGRESSÃO·CONFIRMADO] `scripts/probes/cli.py:34`. O aviso do `probes generate` imprime o caminho absoluto; deveria usar o rótulo `fabrica:`. Entra na reabertura da 03.
  - [MENOR·PRÉ-EXISTENTE·CONFIRMADO] `team/_shared_tmp/factsio.py:58`. A mensagem cita a pasta errada. Vai para o BACKLOG (B-134 item 13).

### Ciclo 4 — CHANGES_REQUESTED

- **Revisor:** Claude Code · general-purpose · opus. Instância isolada e nova. Leu 24 arquivos de diff e rodou o oráculo inteiro (44) nos 2 Pythons. O snapshot do projeto vivo só mostrou as escritas do tech-lead.
- **Matriz:** CA-01, 02, 03, 05, 06, 08 e 09 deram PASS.
  - **CA-07: PASS.** O revisor fez cerca de 45 ataques com symlink na fábrica e na `.swarm/`: probes, report, interview, panel, team, emit (com conflito e com `--force`), sanitize, stage, verify, harness install e upgrade 0.19.1. O alvo B ficou intacto em todos. A varredura por grep própria não achou escritor sem trava no recorte da D-108.
  - **CA-04: FAIL.**
- **Findings:**
  - [BLOQUEANTE·REGRESSÃO·CONFIRMADO] Num alvo 0.19/0.20 com rastro na `.swarm/`, um comando da skill nova rodado antes do upgrade grava na fábrica: `sanitize --apply` grava `fabrica:regeneracao/ledger.jsonl` e `fabrica:sanitize.json5`.
    - Depois disso, o `upgrade --apply` dá conflito, sai com exit 3 e pede para resolver à mão. Antes da iter35, a mesma sequência terminava em exit 0.
    - Antes do upgrade, os comandos ainda leem uma fábrica vazia.
    - O que foi decidido: o tech-lead escolheu a opção (a), estender o porteiro único `_layout_gate` (D-85) para alvo com rastro na `.swarm/`. Todo subcomando, menos `upgrade`, recusa antes de escrever. **Reabre a 04 (`cs.py`) e a 02 (detector em `zonas.py`).**
  - [MENOR·REGRESSÃO·CONFIRMADO] `cslib/fabrica.py:90-94`: a recusa da trava mostra o caminho absoluto sem `~`. Entra na reabertura da 02.
- **Observado** (não é finding do CA-07): com `regeneracao/` de A em symlink para a de B, o `verify`/`report` lê o rastro de B pelo link e regrava o `veredito.md` de A com os dados de B, dentro da `.swarm/` de A.

### Ciclo 5: APPROVED
- **Revisor:** Claude Code · general-purpose · opus, instância isolada e nova (nenhuma revisão anterior).
  - Leu 17 arquivos do diff. Nos 153 da lista conferiu, por script, privacidade, `def` removido e testes ou asserts a menos.
  - Snapshot do projeto vivo: só as escritas do tech-lead. O revisor não escreveu na cópia nem em `campanhas/`.
- **Matriz:** CA-01 a CA-09 PASS. Oráculo inteiro (44) nos 2 Pythons; `oracle verify` intacto.
- **CA-04 num alvo 0.20.0 real**, gerado pela skill do HEAD, com fábrica completa:
  - antes do upgrade, 15 subcomandos saem com exit 3 e nada é escrito; `harness validate` sai com 0;
  - `upgrade --apply` sai com 0, e o 2º upgrade não tem nada a fazer;
  - depois do upgrade, 15 comandos de uso rodam sem bloqueio e sem trazer rastro de volta;
  - falha provocada no meio do mover-para-fabrica sai com exit 1, restaura o backup e deixa o alvo byte a byte igual; o rerun sai com 0.
- **CA-07:** 8 variantes de symlink na fábrica de A apontando para a de B, cada uma rodada contra 31 subcomandos, mais o `verify` e o backup do settings. O snapshot de B ficou intacto em todas.
- **Finding:** [MENOR·REGRESSÃO·CONFIRMADO] em `scripts/stage/tests/test_check_audit.py:110,136,409` e `scripts/sanitize/tests/test_sanitize.py:75`.
  - Esses testes criam alvos temporários sem isolar `CS_FABRICA_DIR`.
  - O `cs.py verify` roda a suíte do stage (G16, `verify/gates.py:61-67`), e os testes entram no pacote. Cada `verify` num alvo real deixa 5 pastas órfãs em `~/.codebase-specialists`.
  - O portão não vê isso: ele exporta `CS_FABRICA_DIR` antes de comparar o HOME.
  - Não bate em CA. Vai para o BACKLOG (B-134 item 14).
- **Observado, não é finding:** o porteiro da D-85 também bloqueia subcomandos que não tocam o alvo (`skills-guide`) num alvo 0.19/0.20 com rastro.

### Ciclo 6: APPROVED (depois da reabertura de 04 e 05 antes do aceite, D-110)
- **Revisor:** Claude Code · general-purpose · opus, instância isolada e nova (nenhuma revisão anterior). Retorno em `local/tech-lead/iter35/12/retorno-review-6.txt`.
  - Leu 20 arquivos (a delta da D-110 e os escritores com remoção ou escrita direta). Nos 153 da lista conferiu, por script, `def` removido e igualdade byte a byte com a cópia do portão; nos 9 da D-110, privacidade e contagem de asserts e `def test_` (iguais ou maiores).
  - Snapshots (cópia de trabalho, cópia limpa do portão, projeto vivo): nada mudou. `oracle verify` intacto. `~/.codebase-specialists` inexistente.
- **Matriz:** CA-01 a CA-09 PASS. Oráculo inteiro (44) em 3.13.3; CA-02, 04, 05 e 07 também em 3.9.6.
- **D-110 no cenário do usuário:** `cs.py verify` num alvo real gerado pela cópia, com HOME temporário SEM `CS_FABRICA_DIR` (G9–G16, com stage 54, harness e memory): na fábrica do HOME fica só a pasta legítima do próprio alvo, e o TMPDIR fica sem sobras. O mesmo num alvo 0.19.1 depois do upgrade. Controle positivo: com `CS_FABRICA_DIR` apontado, `test_check_audit` sozinho deixa 6 pastas nela; sem a variável, stage e sanitize deixam 0. Nenhum outro caminho do `verify` grava no HOME (G3, G6 `harness selftest`, `upgrade._simulate_rename`).
- **CA-04** num alvo 0.19.1 real com HOME temporário sem a variável: 8 subcomandos antes do upgrade saem com exit 3 e o alvo fica idêntico; `upgrade --apply` sai com 0; o 2º upgrade não tem nada a fazer; árvore canônica.
- **CA-07:** 4 variantes de symlink da fábrica de A para a de B × 13 subcomandos: fábrica e alvo B intactos. Varredura própria por grep: os escritores restantes só gravam por `--out` explícito (B-135, D-108).
- **Findings:** nenhum. Observado (já em ressalva na 05): o teste (b) de `SuiteIsolaFabrica` passa sem o `env_extra`, porque o `setUpModule` de `test_check_audit` já isola; a camada do `suite()` é guardada por (a1)/(a2).
- **Limites:** só macOS; sem mutação real do `suite()`/`setUpModule`; sem suítes inteiras (régua = portão do tech-lead de 2026-12-28 17:15, VERDE).

### Handoff 13-TASK-CONFERENCIA-INSTALADO
- **Executores** (Claude Code · general-purpose; o `model` foi passado pelo tech-lead):
  - ciclo 1, sonnet: subtasks 1–4. Parou BLOCKED porque o oráculo acusou `scripts/doctests/tests/test_iter31_docs.py:27`, que estava fora da lista de arquivos. A D-104 pôs esse arquivo na task.
  - rodada 2, sonnet: subtask 5, o prefixo `docs/12-`.
  - rodada 3, sonnet: o portão acusa pasta nova em `~/.codebase-specialists` e fica VERMELHO. Isso entra no Goal: nenhuma suíte grava a fábrica no HOME.
  - rodada 4, sonnet: corrigiu os MENORES 1 e 2 do revisor. Mesmo assim, introduziu a regressão do `grep -E 'skipped='"$OUT"`, que o tech-lead achou no diff.
  - ciclo 2, opus: restaurou a linha e acrescentou um teste que falha sem ela.
- **Arquivos:**
  - `.claude/tools/_comum.sh`: a conferência do instalado usa `package_validar.vazamentos`, uma fonte só, e falha alto se o python falhar.
  - `.claude/tools/portao.sh`: `CS_FABRICA_DIR="$G/fabrica"`, apagado no fim. Compara `~/.codebase-specialists` antes e depois e mostra `FABRICA NO HOME` quando aparece pasta nova ou quando a pasta não se deixa listar. Nunca apaga nada no HOME.
  - `.claude/tools/tests/test_harness_dev.py`: 5 testes novos, de 80 para 85.
  - `scripts/doctests/tests/test_iter31_docs.py`: `HISTORICO_PREFIXOS = ("docs/12-",)`. O nome do documento interno saiu do produto.
- **CA-09 PASS:**
  - oráculo `test_iter35.TestCA09` 4/4 em `python3` e em `/usr/bin/python3`;
  - `instalar.sh --check` da cópia contra o `dist/` 0.20.0 sai 0 ("instalação em dia");
  - com o `_comum.sh` do HEAD, a mesma conferência sai 1 e acusa `./evals ./scripts/doctests/tests ...`, que é o sintoma do B-130.
- **Régua (tech-lead, na cópia, `e2e.py rodar`):**
  - harness-dev: 85 OK em `python3` e em `/usr/bin/python3`;
  - doctests: 26 OK, com 1 skip no `/usr/bin/python3`, igual à base;
  - guard-privacidade: 0 achados nos 4 arquivos.
- **Revisão:**
  - revisor isolado (sonnet) sobre a rodada 3: APPROVED, com 3 MENORES. O 1 e o 2 foram corrigidos; o 3 fica como ressalva: o `rm -rf "$CS_FABRICA_DIR"` só roda no fim normal, e numa saída antecipada sobra uma pasta em `local/portao-<f>/fabrica`.
  - revisor isolado (sonnet) sobre o delta das rodadas 4–5: APPROVED, sem findings.
  - Os dois revisores são instâncias distintas dos executores, e o snapshot confirmou que nenhum escreveu.
- **Limites:**
  - o ramo "não consegui listar `~/.codebase-specialists`" está certo por leitura, mas nenhum teste o executa;
  - a detecção só vê entradas de primeiro nível de `~/.codebase-specialists`;
  - **o portão da feature fica VERMELHO** enquanto as tasks 07, 08 e 09 não corrigirem o `_env()` dos três testes do produto que tiram o `CS_FABRICA_DIR` (ver o Handoff da 02). É o comportamento esperado.

## Como a feature nasceu
### E0 — Pré-condição · CONCLUÍDA 2026-12-09T23:06:44-0300
- Demanda: "abre a feature da árvore: árvore canônica do alvo (B-123 + B-112, D-92) — qualquer coisa além disso é lixo"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-09T23:07:44-0300
- Produzido: problema enunciado; FEATURE-ID iter35
- Itens aprovados: 1: rastro da fábrica num workspace fora do alvo, veredito curto em projeto/aprovacoes/; 2: upgrade move o rastro, remove do alvo e nunca recria; 3: fonte/ sai (D-91 item 3), oráculos antigos por mudança oficial
- Aprovação: "ok"
- Sha: b7971ede2f6d3d76eb3cd1d5cb53f0cd0ae3524d701c99928a49a817ece1820e
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-09T23:10:35-0300
- Produzido: investigação medida: 23 zonas fora da árvore (16 fábrica, 4 runtime, 1 Codex, 2 alheias) + LEIA-ME; F1–F10
- Medido: 20 zonas do mapa fora da árvore; 191 chamadas ao resolvedor + 66 sp_path; TestFonteUnica 6 testes; testes do produto: regeneracao 19, temporario 15, copias 5; 9 oráculos antigos
- Aprovação: "ok"
- Sha: 059f16ec694fbc0226269e2d57f7907287a8b3085da5c18f54c7e2ae31ee407e
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-09T23:19:11-0300
- Produzido: FEATURE.md com 8 CAs, contrato PASS
- Aprovação: "ok"
- Sha: 75bddbfc4f709a4be469e982d7f2c8e9af4a49ac6d3194f2dfe258a2372d1a6c
- Próxima: E4 — decompor em tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-09T23:25:03-0300
- Produzido: 12 tasks (1 oráculo, 9 correções em G1/G2/G3, QA, review); Escopo de escrita + 5 caminhos
- Aprovação: "ok"
- Sha: 3036d82348498073bcb026326ace6299b104f9419740ad9d62046b626f65abf4
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-10T18:18:33-0300
- Produzido: plano de abertura (abrir depois do fechamento da iter34)
- Aprovação: "ok na E5"
- Sha: 605da16c35c057d5fbb0436f7bbdda17c4ca3fffa0293022bc0d658affc116aa
- Próxima: abrir após o fechamento da iter34; oráculo por agente separado

### Abertura · 2026-12-10T21:39:15-0300
- Campanha: campanhas/iter35
- Tasks: 12 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)

## Campanha
- campanha: campanhas/iter35 · etapa do motor: concluida · rodada: 0
- critério de parada: oráculo iter35 9/9 CAs verdes em python3 e /usr/bin/python3; oráculos antigos afetados (iter10, 11, 15, 16, 19, 21, 27, 31, 33) verdes depois das mudanças oficiais; suítes do produto e harness-dev verdes; 0 `def` removido; teto de 3 ciclos de correção por task antes de escalar ao founder.
- escopo: scripts/cslib/*.py, scripts/harness/engine/nomes.json5, scripts/harness/install.py, scripts/harness/replace.py, scripts/memory/*.py, scripts/emit/*.py, scripts/upgrade/*.py, scripts/probes/*.py, scripts/panel/*.py, scripts/stage/*.py, scripts/team/*.py, scripts/team/_shared_tmp/*.py, scripts/facts/*.py, scripts/interview/*.py, scripts/sanitize/*.py, scripts/verify/*.py, scripts/scan/*.py, scripts/harness/engine/hcore.py, scripts/cs.py, scripts/*/tests/*.py, docs/*.md, docs/fases/*.md, docs/exemplos/*.md, references/*.md, references/migrations.json5, references/prompts.json5, references/stages.json5, SKILL.md, MODO-DE-USO.md, README.md, VERSION, .claude/tools/_comum.sh, .claude/tools/tests/test_harness_dev.py

## Oráculo
- `campanhas/iter35/oraculo/ESPEC.md`
- `campanhas/iter35/oraculo/test_iter35.py`

## Decisões técnicas
- Pasta da fábrica = `<basename real>-<hash do caminho real>` sob `~/.codebase-specialists` ou `CS_FABRICA_DIR` (pai
  das pastas). Dois alvos com o mesmo nome nunca compartilham rastro (CA-08). O resolvedor fica em
  `scripts/cslib/fabrica.py`, e as zonas do alvo em `zonas.py`/`nomes.json5`.
- Trava de escrita única: todo escritor da fábrica resolve o destino real (sem seguir symlink para outro alvo, sem
  `..`) e recusa fora da `.swarm/` e da pasta da fábrica do próprio alvo (CA-07). Por decisão do founder (D-108), o
  escopo ficou "só a fábrica": upgrade, sanitize, probes, report, emit e install. Os outros escritores do HEAD ficaram
  para o B-134.
- Mudanças oficiais nos oráculos antigos foram juntas, numa decisão só, com o script de aprovação (D-102, D-103). Uma
  segunda leva preserva `CS_FABRICA_DIR` no ambiente dos oráculos iter27 e iter31 (D-107).
- Falhas que já existiam no HEAD (iter10, iter16-U5 guard_off, iter11) ficam fora do portão, comparadas HEAD × cópia,
  com o critério "nenhuma falha nova" (D-106).
- Antes do aceite, o vazamento da fábrica no HOME foi corrigido na própria feature (D-110, B-134 item 14). O `suite()`
  do verify dá a cada suíte uma fábrica temporária própria, e 7 módulos de teste do stage e do sanitize isolam
  `CS_FABRICA_DIR` quando rodam sozinhos.

## Aprendizados
- O portão tinha um ponto cego por construção: ele exporta `CS_FABRICA_DIR` antes de comparar o HOME, então o
  vazamento dos testes que rodam sozinhos era invisível para ele. A prova veio da medição no cenário do usuário (HOME
  temporário, sem a variável): 11 pastas órfãs → 0. Um defeito de isolamento se mede sem a variável que o esconde.
- `fixture.py::_fabrica_de_teste()` grava `CS_FABRICA_DIR` em `os.environ` sem restaurar. Na suíte inteira, isso
  mascarava o vazamento dos módulos que rodam sozinhos. Estado global de teste vaza para o módulo seguinte.
- A review isolada custou ciclos, e cada ciclo achou escritor real. Ciclos 1 a 5 deram CHANGES_REQUESTED: CA-07 em
  report/emit/install; upgrade `do_fabrica`, e depois sanitize e probes; `probes existence`; o porteiro do rastro
  antes do upgrade; e o vazamento no HOME. Um explorador que lista todos os escritores antes da correção teria
  encurtado a fila.
- A campanha do motor ficou parada no intake até o fechamento, e o `run record` do `campanha.py fechar` não leva nota,
  o que reprova a remedição até um segundo registro com o grading (B-128, já visto na iter34).
- Custo medido da feature: opus 46 despachos / 1.608 turnos; sonnet 37 despachos / 867 turnos; 0 sem medição.

## Arquivos da feature
- `scripts/cslib/fabrica.py`
- `scripts/cslib/paths.py`
- `scripts/cslib/zonas.py`
- `scripts/cslib/evidence.py`
- `scripts/cslib/log.py`
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/engine/hcore.py`
- `scripts/team/_shared_tmp/common.py`
- `scripts/team/_shared_tmp/factsio.py`
- `scripts/team/_shared_tmp/cardtext.py`
- `scripts/cslib/tests/test_paths.py`
- `scripts/cslib/tests/test_zonas.py`
- `scripts/cslib/tests/test_iter35_fabrica.py`
- `scripts/probes/anticola.py`
- `scripts/probes/antitemplate.py`
- `scripts/probes/cli.py`
- `scripts/probes/exam.py`
- `scripts/probes/existence.py`
- `scripts/probes/final.py`
- `scripts/probes/generate.py`
- `scripts/probes/memory_recall.py`
- `scripts/panel/cli.py`
- `scripts/panel/core.py`
- `scripts/panel/tests/test_iter4_record.py`
- `scripts/panel/tests/test_panel.py`
- `scripts/panel/tests/test_panel_iter1.py`
- `scripts/probes/tests/test_exam_pack_card_hash.py`
- `scripts/probes/tests/test_existence_iter1.py`
- `scripts/probes/tests/test_final.py`
- `scripts/probes/tests/test_iter33_historico.py`
- `scripts/probes/tests/test_iter3_refine.py`
- `scripts/probes/tests/test_iter3_scoring.py`
- `scripts/probes/tests/test_iter4.py`
- `scripts/probes/tests/test_iter5_exam_card_hash.py`
- `scripts/probes/tests/test_iter5_existence_feedback.py`
- `scripts/probes/tests/test_iter6_cobaia_dotnet.py`
- `scripts/probes/tests/test_probes.py`
- `scripts/probes/tests/test_probes_iter1.py`
- `scripts/stage/cli.py`
- `scripts/stage/engine.py`
- `scripts/facts/cli.py`
- `scripts/facts/spotcheck.py`
- `scripts/interview/cli.py`
- `scripts/interview/core.py`
- `scripts/sanitize/cli.py`
- `scripts/sanitize/core.py`
- `scripts/scan/cli.py`
- `scripts/scan/l7_operations.py`
- `scripts/team/cards.py`
- `scripts/team/cli.py`
- `scripts/team/derive.py`
- `scripts/team/roster.py`
- `scripts/team/validate.py`
- `scripts/cs.py`
- `scripts/stage/tests/test_check_audit.py`
- `scripts/stage/tests/test_iter3_stage.py`
- `scripts/stage/tests/test_iter4_stages.py`
- `scripts/stage/tests/test_platforms_default.py`
- `scripts/stage/tests/test_skill_version.py`
- `scripts/stage/tests/test_stage.py`
- `scripts/interview/tests/test_interview.py`
- `scripts/interview/tests/test_iter4_scope.py`
- `scripts/sanitize/tests/test_sanitize.py`
- `scripts/scan/tests/test_precision.py`
- `scripts/scan/tests/test_precision_iter3.py`
- `scripts/scan/tests/test_scan.py`
- `scripts/team/tests/synth.py`
- `scripts/team/tests/test_cards.py`
- `scripts/team/tests/test_iter3_core.py`
- `scripts/team/tests/test_iter3_team.py`
- `scripts/team/tests/test_iter4_team.py`
- `scripts/team/tests/test_iter5_existence_fix.py`
- `scripts/team/tests/test_maps_emit.py`
- `scripts/team/tests/test_roster_core.py`
- `scripts/doctests/tests/test_commands_parse.py`
- `scripts/verify/cli.py`
- `scripts/verify/gates.py`
- `scripts/verify/report.py`
- `scripts/verify/tests/test_g3_default.py`
- `scripts/verify/tests/test_g5_unavailable.py`
- `scripts/verify/tests/test_iter4_go.py`
- `scripts/verify/tests/test_iter5_exam_card.py`
- `scripts/verify/tests/test_verify.py`
- `scripts/verify/tests/test_iter35_veredito.py`
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter21_ciclo2.py`
- `scripts/memory/tests/test_iter21_memoria.py`
- `scripts/memory/tests/test_iter31_memoria.py`
- `scripts/memory/tests/test_mem.py`
- `scripts/memory/tests/test_iter35_conhecimento.py`
- `scripts/emit/apply.py`
- `scripts/emit/cli.py`
- `scripts/emit/knowledge.py`
- `scripts/emit/platforms.py`
- `scripts/emit/render.py`
- `scripts/emit/team.py`
- `scripts/emit/validate.py`
- `scripts/emit/tests/fixture.py`
- `scripts/emit/tests/test_emit.py`
- `scripts/emit/tests/test_emit_iter1.py`
- `scripts/emit/tests/test_iter31_emit_zonas.py`
- `scripts/emit/tests/test_iter3_emit.py`
- `scripts/emit/tests/test_iter35_emit.py`
- `scripts/harness/install.py`
- `scripts/harness/replace.py`
- `scripts/harness/tests/fixture.py`
- `scripts/harness/tests/test_autonomy_install.py`
- `scripts/harness/tests/m5_cenarios.py`
- `scripts/harness/tests/test_iter19_estado.py`
- `scripts/harness/tests/test_iter20_atestado.py`
- `scripts/harness/tests/test_iter31_nomes.py`
- `scripts/harness/tests/test_iter31_zonas_instalador.py`
- `scripts/harness/tests/test_iter31_zonas_motor.py`
- `scripts/harness/tests/test_ledger_separado.py`
- `scripts/harness/tests/test_swarm_dir.py`
- `scripts/harness/tests/test_iter35_arvore.py`
- `scripts/upgrade/cli.py`
- `scripts/upgrade/core.py`
- `scripts/upgrade/version.py`
- `scripts/upgrade/tests/test_iter19_upgrade.py`
- `scripts/upgrade/tests/test_iter31_upgrade.py`
- `scripts/upgrade/tests/test_upgrade.py`
- `scripts/upgrade/tests/test_iter35_upgrade.py`
- `docs/01-conceitos.md`
- `docs/02-harness.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/08-limites-e-defeitos-conhecidos.md`
- `docs/09-upgrade.md`
- `docs/README.md`
- `docs/fases/00-visao-geral.md`
- `docs/fases/01-init.md`
- `docs/fases/02-scan.md`
- `docs/fases/03-specialize.md`
- `docs/fases/04-round-table.md`
- `docs/fases/05-validate.md`
- `docs/fases/06-approve.md`
- `docs/exemplos/walkthrough-py-billing.md`
- `references/ARCHITECTURE.md`
- `references/harness.md`
- `references/platforms.md`
- `references/probes.md`
- `references/team-schema.md`
- `references/prompts.json5`
- `references/stages.json5`
- `references/migrations.json5`
- `SKILL.md`
- `MODO-DE-USO.md`
- `README.md`
- `VERSION`
- `.claude/tools/_comum.sh`
- `.claude/tools/tests/test_harness_dev.py`
- `.claude/tools/portao.sh`
- `scripts/doctests/tests/test_iter31_docs.py`

## Aceite da Feature
### Aceite QA — ACCEPT
### Aceite Review — APPROVED
<!-- fechar-feature:archive-completo -->
