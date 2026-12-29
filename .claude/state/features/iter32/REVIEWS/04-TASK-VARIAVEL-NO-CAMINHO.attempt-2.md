# Revisão pontual — 04-TASK-VARIAVEL-NO-CAMINHO · ciclo 2

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia `iter32-g3` (tasks 02 a 06 unidas) · 6 arquivos examinados, em parte
(transcrição resumida pelo tech-lead; regra de bloqueio do founder de 2026-12-29)

## MATRIZ
- CA-07 → PASS · CA-10 → PASS · RNF-02 → PASS · RNF-03 → PASS

## CICLO 1
F1, F2, F4, F5 e F8 resolvidos. Cerca de 3.900 linhas comparadas com os interpretadores reais (bash, zsh, sh, ksh, dash, python3, perl, ruby, node 26, osascript): em nenhuma o parser novo pula o script que rodou por consumir valor a mais. Fuzz de 28.095 comandos contra o HEAD e o ciclo 1: nenhuma perda com efeito nas amostras lidas.

## FINDINGS
1. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] [REBUSCADA] `node --test tests/a.js $T/b.js` passa: só o primeiro arquivo é julgado.
2. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] [REBUSCADA] opções de node fora da tabela (`--max-old-space-size-percentage 50`, `--experimental-test-isolation none`) e `bash + $D/run.sh` passam.
3. [MENOR] [REGRESSÃO] [CONFIRMADO] 2 de 31 mutações sobrevivem em `test_iter32_variavel.py`: falta `node --env-file=.env $D/a.js` (o código está certo) e a forma colada de `zsh --rcfile`.

VEREDITO: APPROVED
LIMITES: php, lua, deno, bun, pwsh e fish não comparados com o programa real; alvo de fixture, não um `install` completo.
LACUNAS: formas com variável ou `cd` junto da palavra de aprovação retiradas do corpus (hook); `test_decisao_humana_segue` cobre `cs.py`.

Tech-lead: o revisor não escreveu nada (snapshot). Régua harness na cópia da 04: 928 testes, 2 falhas nos 2 Pythons, as duas em `test_iter24_guard.py` (conflito com o CA-07, decisão do founder pendente); por isso a task ainda não fecha.
