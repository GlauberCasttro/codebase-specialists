# Revisão pontual — 06-TASK-FLAG-REPETIDA · ciclo 1

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, distinta do executor
BASE: df51edf + cópia de trabalho do G2 · 9 arquivos examinados
(transcrição resumida pelo tech-lead)

## MATRIZ
- CA-08 → FAIL (finding 1) · CA-10 → FAIL (finding 2) · RNF-02 → PASS com ressalva · RNF-03 → PASS (200 flags em 0,3 ms)

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO: lacuna do Goal; o HEAD também passa] [CONFIRMADO] `guard.py:396` — `--` antes do subcomando desliga a conferência: `cs-estado -- entregar --task T-1 --task T-2` sai 0 no subagente, e o argparse do 3.13 resolve T-2 (o do 3.9 recusa o `--` inicial).
2. [BLOQUEANTE] [REGRESSÃO] [CONFIRMADO] `guard.py:382`, `:406` — texto livre que começa com `--algo=` conta como flag: `--rule "--limite=10 falha" --porque "--limite=20 passa"` foi de 0 para 2, sem flag repetida.
3. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `guard.py:467` — `cs-estado entregar --arquivos-alterados T-1 T-2` no subagente passa; o guard toma T-1 (valor de outra flag) como id e o argparse resolve o posicional T-2.
4. [MENOR] [REGRESSÃO] [CONFIRMADO] `test_iter32_flag.py` — o teste da tabela não vê flag nova com `nargs="+"` sem `extend`.

Sem achado: posicional junto de `--task`, `--task=` e `--task` sem valor; ordem dos motivos; 8 de 8 outras divergências simuladas da tabela são pegas; nenhuma recusa do HEAD virou passagem em 39 formas.

VEREDITO: CHANGES_REQUESTED
LIMITES: `--` inicial só testado em 3.13.3 e 3.9.6; flag abreviada fora (B-137).
LACUNAS: —
