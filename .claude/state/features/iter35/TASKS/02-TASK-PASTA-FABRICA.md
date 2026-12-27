# 02-TASK-PASTA-FABRICA — Pasta da fábrica por alvo e trava de escrita

id: 02-TASK-PASTA-FABRICA
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-07, CA-08
depends: 01-TASK-ORACULO (o oráculo congelado é a régua)
status: DONE
gate: PASS

## Goal
Criar o resolvedor da pasta da fábrica (`~/.codebase-specialists/<nome>-<hash do caminho real>/`, `CS_FABRICA_DIR` para testes), marcar no mapa de zonas quais zonas são da fábrica, fazer o resolvedor mandar essas zonas para a pasta da fábrica e abrir a trava de escrita SÓ para ela. Inventário e grafo passam a `projeto/conhecimento/`; `brief-schema.json5` a `motor/harness/`; backups do motor a `copias/` da fábrica. NÃO mudar o formato de nenhum arquivo; NÃO abrir a trava para outro caminho.

## Contexto
CA-07, CA-08. Âncoras: `scripts/cslib/paths.py:146` (trava), `scripts/cslib/zonas.py:62` (swarm_path), `scripts/harness/engine/nomes.json5:169` (mapa), `scripts/harness/engine/hcore.py` (zpath do motor, backups).

## Subtasks
1. RED: TestCA07/TestCA08 do oráculo.
2. Resolvedor da pasta da fábrica + zonas marcadas no mapa.
3. Trava de escrita admite só a pasta da fábrica do alvo; testes da cslib.
4. GREEN nos 2 Pythons.

## Invariants
- Nenhum `def` removido.
- Zonas da árvore D-92 continuam resolvendo para dentro do alvo.

## Scope IN / OUT
IN: resolvedor, mapa, trava. OUT: os estágios (03–05), emit, install, upgrade.

## Arquivos permitidos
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

## AC
- TestCA07 e TestCA08 verdes, salvo os casos que dependem da task 05 (o emit ainda grava em `.swarm/`); suíte cslib verde; nenhuma falha nova fora dos arquivos de teste que já têm dono numa task seguinte (03, 04, 05, 06, 07, 08, 09). O QA (11) e o portão exigem tudo verde nos 2 Pythons (D-104).

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA07 test_iter35.TestCA08
```

## Handoff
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
