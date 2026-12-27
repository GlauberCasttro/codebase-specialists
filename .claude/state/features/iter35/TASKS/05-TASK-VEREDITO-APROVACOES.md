# 05-TASK-VEREDITO-APROVACOES — Veredito curto do exame e do painel em projeto/aprovacoes

id: 05-TASK-VEREDITO-APROVACOES
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02, CA-05
depends: 04-TASK-ESTAGIOS-FABRICA (mesmo grupo, em série; lê o rastro já movido)
status: IN_PROGRESS
gate: PENDENTE

## Goal
O `verify` lê o rastro na pasta da fábrica e grava em `projeto/aprovacoes/` um veredito curto por agente (nota, decisão, data); sem a pasta da fábrica (outra máquina), os gates dizem NOT_RUN com o motivo, nunca PASS falso. NÃO mudar o formato de approvals/acceptance.

## Contexto
CA-02, CA-05. Âncoras: `scripts/verify/gates.py` (14 citações), `scripts/verify/report.py`.

## Subtasks
1. RED: TestCA02 (veredito) e TestCA05 (verify).
2. Leitura pela pasta da fábrica + veredito curto.
3. Ajustar testes do verify.
4. GREEN nos 2 Pythons.

## Invariants
- Registros humanos continuam protegidos; nenhum `def` removido.

## Scope IN / OUT
IN: verify. OUT: emit, install, upgrade.

## Arquivos permitidos
- `scripts/verify/cli.py`
- `scripts/verify/gates.py`
- `scripts/verify/report.py`
- `scripts/verify/tests/test_g3_default.py`
- `scripts/verify/tests/test_g5_unavailable.py`
- `scripts/verify/tests/test_iter4_go.py`
- `scripts/verify/tests/test_iter5_exam_card.py`
- `scripts/verify/tests/test_verify.py`
- `scripts/verify/tests/test_iter35_veredito.py`

## AC
- Veredito em `projeto/aprovacoes/`; verify sem a pasta da fábrica dá NOT_RUN; suíte verify verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd scripts/verify && python3 -m unittest discover -s tests
```

## Handoff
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
