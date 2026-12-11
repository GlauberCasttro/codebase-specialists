# 05-TASK-VEREDITO-APROVACOES — Veredito curto do exame e do painel em projeto/aprovacoes

id: 05-TASK-VEREDITO-APROVACOES
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-02, CA-05
depends: 04-TASK-ESTAGIOS-FABRICA (mesmo grupo, em série; lê o rastro já movido)
status: PENDENTE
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
