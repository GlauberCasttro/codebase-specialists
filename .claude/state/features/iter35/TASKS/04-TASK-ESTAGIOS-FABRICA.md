# 04-TASK-ESTAGIOS-FABRICA — Etapas, fatos, entrevista, sanitize, scan e time na fábrica

id: 04-TASK-ESTAGIOS-FABRICA
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02
depends: 03-TASK-SONDAS-PAINEL (mesmo grupo, em série)
status: PENDENTE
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
