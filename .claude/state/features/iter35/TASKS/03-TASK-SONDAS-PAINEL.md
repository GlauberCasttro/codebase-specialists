# 03-TASK-SONDAS-PAINEL — Sondas, exame e painel gravam na pasta da fábrica

id: 03-TASK-SONDAS-PAINEL
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02
depends: 02-TASK-PASTA-FABRICA (usa o resolvedor novo)
status: DONE
gate: PASS

## Goal
Sondas, exame (inclusive a cópia do repositório do exam-pack) e painel passam a gravar e ler o rastro na pasta da fábrica. NÃO mudar o conteúdo das sondas, a pontuação nem o fluxo do exame.

## Contexto
CA-02. Âncoras: `scripts/probes/exam.py` (33 citações), `scripts/probes/final.py` (17), `scripts/panel/core.py` (20).

## Subtasks
1. RED: TestCA02 (parte sondas/painel).
2. Trocar caminhos montados à mão pelo resolvedor.
3. Ajustar os testes que afirmam `.swarm/regeneracao/...`.
4. GREEN nos 2 Pythons.

## Invariants
- Nenhum `def` removido; nenhum teste enfraquecido (troca de caminho esperado, não de asserção).

## Scope IN / OUT
IN: probes, panel. OUT: stage, team, verify (04, 05).

## Arquivos permitidos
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

## AC
- Sondas e painel não escrevem nada sob `.swarm/` do alvo; suítes probes e panel verdes.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd scripts/probes && python3 -m unittest discover -s tests && cd ../panel && python3 -m unittest discover -s tests
```

## Handoff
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
