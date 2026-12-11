# 03-TASK-SONDAS-PAINEL — Sondas, exame e painel gravam na pasta da fábrica

id: 03-TASK-SONDAS-PAINEL
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02
depends: 02-TASK-PASTA-FABRICA (usa o resolvedor novo)
status: PENDENTE
gate: PENDENTE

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
