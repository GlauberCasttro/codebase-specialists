# 13-TASK-CONFERENCIA-INSTALADO — Conferência do instalado com a regra do pacote e varredura de nomes internos (B-130)

id: 13-TASK-CONFERENCIA-INSTALADO
feature: iter35
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-09
depends: 01-TASK-ORACULO (o oráculo congelado é a régua)
status: PENDENTE
gate: PENDENTE

## Goal
A conferência do instalado em `.claude/tools/_comum.sh` passa a aceitar e recusar exatamente o que `package_validar.py` aceita e recusa (aceita `scripts/<pkg>/tests` e `evals/reference`; recusa `.claude`, `campanhas`, `local`, `tests/` na raiz, `evals/tests` e `evals/` solto). `test_harness_dev.py` ganha o teste dessa regra e um teste que roda a varredura de nomes internos sobre a árvore empacotada. NÃO mexer em `publicar_regras.py` nem `package.sh` (mecanismo do pacote: se precisar, BLOCKED e escalar); NÃO tocar o produto.

## Contexto
CA-09 (D-101, D-102). Âncoras: `.claude/tools/_comum.sh:79-80` (find por nomes `tests`/`evals` em qualquer nível), `.claude/tools/package_validar.py:26-38` (a regra certa, da iter34/B-113). Sintoma: `instalar.sh --check` sai 1 com a 0.20.0 correta; a limpeza real (PACOTE_INTERNOS) só acusou `scripts/doctests/tests/test_iter31_docs.py:27` no /install.

## Subtasks
1. Trocar o `find` de `_comum.sh:79-80` por uma conferência com a mesma regra do `package_validar.py` (de preferência chamando-o, para não haver duas fontes).
2. Teste em `test_harness_dev.py`: árvore sintética de pacote aceita `scripts/x/tests` e `evals/reference`, recusa os 6 casos internos — pela conferência do instalado e pelo `package_validar.py`, com o mesmo veredito.
3. Teste em `test_harness_dev.py`: a varredura de nomes internos roda sobre uma árvore empacotada sintética e acusa um teste que cita documento interno.
4. Suíte harness-dev verde nos 2 Pythons; oráculo TestCA09 verde.

## Invariants
- Uma regra só para "pasta interna" (o `package_validar.py`); a conferência do instalado não diverge dela.
- Sem efeito no produto nem no pacote gerado.

## Scope IN / OUT
IN: conferência do instalado e seus testes. OUT: produto; `publicar_regras.py`; `package.sh`; `dist/`.

## Arquivos permitidos
- `.claude/tools/_comum.sh`
- `.claude/tools/tests/test_harness_dev.py`

## AC
- Oráculo `test_iter35.TestCA09` verde; `test_harness_dev.py` verde nos 2 Pythons; contra o `dist/` 0.20.0, a conferência do instalado aceita.

## DoD
- Régua seletiva verde; revisor APPROVED; Handoff preenchido.

## Verificação
```bash
python3 -m unittest .claude/tools/tests/test_harness_dev.py && /usr/bin/python3 -m unittest .claude/tools/tests/test_harness_dev.py && cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA09
```

## Handoff
