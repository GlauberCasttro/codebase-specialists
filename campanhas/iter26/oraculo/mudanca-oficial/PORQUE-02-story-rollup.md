# PORQUÊ — mudança oficial 02 do oráculo iter26: a story composta sem task iniciada passa a TODO (iter28, D-57)

Classe: **evolução aprovada do produto** (decisão do founder, 2026-10-28, D-57).

## O que o oráculo faz hoje

Dois controles do `TestCA02` travam a story composta do fixture (`US-001`, 2 tasks nunca iniciadas) como ela era na
0.13.1:

- `test_ca02_controle_arquivo_antigo_epico_continua_lido` (linha ~639) exige o `board` IDÊNTICO antes e depois do
  upgrade de um alvo 0.13.1; a linha da story dizia `[ativo]`;
- `test_ca02_controle_demais_campos_iguais_a_0131` (linha ~663) exige todo item igual ao da 0.13.1 (sem timestamps),
  exceto o `kind` do épico; o `status` da story era `ACTIVE`.

## Por que muda

A iter28 (0.16.0) aprovou o CA-01: o status da story COMPOSTA vem do rollup das tasks dela — TODO ("a fazer") sem task
iniciada nem fechada, ACTIVE com alguma — e o CA-07 leva isso aos alvos antigos pelo upgrade. A story do fixture não
tem trabalho, então passa a TODO e a linha do `board` passa a `[a fazer]`. Os 2 controles passam no HEAD e falham com
a 02-TASK-ROLLUP-STORY; os outros 12 oráculos antigos ficaram iguais ao HEAD. Conflito levado ao founder em
2026-10-28; escolha: mudança oficial (D-57).

## A mudança

- Função nova `_board_story_rollup(r, story)` (= `_shown` + só a linha da story composta lida com `[ativo]` →
  `[a fazer]`), aplicada aos dois lados da comparação do `board`. O resto do `board`, o `show` do épico e o
  `validate --strict` seguem travados.
- No controle dos campos, só para a story (`k == "story"`) e só o par `ACTIVE` (0.13.1) × `TODO` (skill sob teste)
  é igualado; qualquer outro campo ou outro status segue reprovando.

Nenhuma asserção sai; nenhum `def` removido. O comportamento novo em si (TODO/ACTIVE, sem evento, `validate`) é
travado pelo oráculo iter28 (`TestCA01`, `TestCA07`), não por este.

## Conferência

- Patch: `campanhas/iter26/oraculo/mudanca-oficial/02-story-rollup.patch`. Aplicar da raiz:
  `patch -p0 < campanhas/iter26/oraculo/mudanca-oficial/02-story-rollup.patch`.
- sha256 de `test_iter26.py`: 46c05a35a359a57af2a0aa0d0605760c08b313f245a7911bc6b13157227f2ec9 →
  691fb67aad7d5739b03d507a3449e4e2f342e73599ac825c7fb6e46bb60cde6d
- `ESPEC.md`, `medir.py` e os demais testes não mudam.
- Evidência (2026-10-28): com o patch, o oráculo INTEIRO passa contra o HEAD 3c67a3b (0.15.0) e contra a cópia da
  iter28 (02 + 05 em andamento) em python3 3.13 e /usr/bin/python3 3.9 — 51 testes OK nos 4. Sem o patch, contra a
  cópia, falhavam só os 2 controles acima (`US-001 [a fazer]` ≠ `[ativo]`; `US-001 (story): ['status']`), e passavam
  no HEAD. Saídas em `local/tech-lead/iter28/mo-d57/prova.txt` (com o patch) e `local/tech-lead/iter28/d35.out`
  (D-35 antecipado, sem o patch). A skill 0.13.1 foi passada por `$CS_OLD_SKILL_DIR` (extração de `bac0e0f`).
