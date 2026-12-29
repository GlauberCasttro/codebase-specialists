# Revisão pontual — 06-TASK-FLAG-REPETIDA · ciclo 2

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia de trabalho do G2 · 11 arquivos examinados
(transcrição resumida pelo tech-lead)

## MATRIZ
- CA-08 → PASS (oráculo 202 OK e `test_iter32_flag` 15 OK nos 2 Pythons; diferencial próprio contra o argparse real, 400 mil linhas por Python, todos os subcomandos, 3 atores: linhas com valores diferentes na mesma flag e ato alheio liberadas pelo guard: HEAD 1.937/1.840 + 68, cópia 0)
- CA-10 → PASS (0 recusas do HEAD viraram passagem; 509 comandos realistas com 1 recusa nova, numa linha que o argparse já rejeita)
- RNF-02 → PASS · RNF-03 → PASS (hook 0,14 s × 0,14 s do HEAD)

## CICLO 1
Findings 1, 2 e 4 resolvidos. A recursão sobre `_argv_do_motor` termina (1 nível extra no máximo) e julga a mesma linha que o motor lê (0 diferenças em cerca de 194 mil).

## FINDINGS
1. [MENOR] [REGRESSÃO] [CONFIRMADO] `test_iter32_flag.py:250` — flag nova no parser faz o teste falhar com diff truncado, sem dizer qual tabela de `guard.py` atualizar. Só manutenção.
2. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `guard.py:510` — id posicional confundido com o valor de qualquer flag (`entregar --risk T-1 T-2`, `abster --motivo T-1 T-2`): o subagente passa e o motor resolve T-2. Fora da task.

VEREDITO: APPROVED
LIMITES: só 3.13.3 e 3.9.6; flag abreviada não testada (fora da task).
LACUNAS: —

Tech-lead: o revisor não escreveu nada (snapshot).
