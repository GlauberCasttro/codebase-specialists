# 04-TASK-ESTAGIOS-FABRICA — Etapas, fatos, entrevista, sanitize, scan e time na fábrica

id: 04-TASK-ESTAGIOS-FABRICA
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02
depends: 03-TASK-SONDAS-PAINEL (mesmo grupo, em série)
status: IN_PROGRESS
gate: PENDENTE

## Goal
Etapas, spot-check, entrevista, `sanitize.json5`, evidências do scan, cartões, roteiros e derivação/validação do time passam a gravar na pasta da fábrica; textos de ajuda citam o lugar novo. NÃO mudar o que cada estágio decide.

## Contexto
CA-02. Âncoras: `scripts/stage/engine.py` (17), `scripts/team/roster.py` (14), `scripts/facts/spotcheck.py` (10), `scripts/scan/l7_operations.py:14`.

## Subtasks
1. RED: TestCA02 (parte etapas/time).
2. Trocar caminhos pelo resolvedor; textos de ajuda.
3. Ajustar testes que afirmam o caminho antigo.
4. GREEN nos 2 Pythons.

## Invariants
- Nenhum `def` removido; `projeto/time.json5` e `projeto/fatos/` continuam no alvo.

## Scope IN / OUT
IN: stage, facts, interview, sanitize, scan, team, cs.py. OUT: verify (05), emit, install, upgrade.

## Arquivos permitidos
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

## AC
- Nenhum desses estágios escreve fora da árvore no alvo; suítes stage, facts, interview, sanitize, scan, team verdes.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
for s in stage facts interview sanitize scan team doctests; do (cd scripts/$s && python3 -m unittest discover -s tests) || exit 1; done
```

## Handoff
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
