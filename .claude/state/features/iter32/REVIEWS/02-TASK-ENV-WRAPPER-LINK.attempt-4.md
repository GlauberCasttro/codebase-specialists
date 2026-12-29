# Revisão pontual — 02-TASK-ENV-WRAPPER-LINK · ciclo 4

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia de trabalho do G1 · 2 arquivos examinados
(transcrição resumida pelo tech-lead; vereditos `HEAD->cópia`)

## MATRIZ
- CA-01 → PASS · CA-02 → PASS · CA-03 → PASS · CA-10 → PASS · RNF-02 → PASS · RNF-03 → PASS

## CICLO 3
Bloqueante resolvido: a isenção de pasta saiu sem resto morto. Com ela reintroduzida numa cópia temporária, a suíte nova dá 15 falhas.
Recusas do HEAD: 300 mil comandos aleatórios no scan e cerca de 135 no guard real, nenhuma recusa virou passagem.

## FINDINGS
1. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `bashscan.py:866` — argumento com `=` ou `://` em qualquer posição não conta como caminho do git: `caffeinate -i ./year=2024/../bin/git push --force …` e `setsid a=b/git push …` 00->00. Exige pasta com `=` no nome.
2. [MENOR] [REGRESSÃO] [CONFIRMADO] `bashscan.py:688` — a regra do git vem antes do reconhecimento do script do harness: `python3 .swarm/motor/harness/mem.py buscar git -k 5` e `sh .swarm/motor/comandos/cs-memoria buscar git -k 5` 00->22. A forma documentada (`cs-memoria buscar git -k 5`) segue 00->00.
3. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `TEXT_PROGS`/`NAME_LISTS` — `rg --pre git x push` executa `git push` (sem opções) se houver arquivo `push`; `if [[ … ]] comando` é forma curta do zsh.

VEREDITO: APPROVED
LIMITES: fuzz do scan em processo, não do guard inteiro; `setsid` não existe neste macOS (execução real com `caffeinate`, `nice` e git falso); TestCalibracao rodada só pelo tech-lead.
LACUNAS: `caffeinate -i GIT push …` e `for f in a; git push …` sem medição (o hook guard-git negou o lote; não contornado).

Tech-lead: findings 1 e 2 reproduzidos (`local/tech-lead/iter32/02-TASK-ENV-WRAPPER-LINK/sonda5.py`); o revisor não escreveu nada (snapshot). Régua harness do ciclo 4: 826 PASS nos 2 Pythons.
