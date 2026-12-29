# Revisão pontual — 02-TASK-ENV-WRAPPER-LINK · ciclo 3

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia de trabalho do G1 · 8 arquivos examinados
(transcrição resumida pelo tech-lead; vereditos `HEAD->cópia`)

## MATRIZ
- CA-01 → PASS · CA-03 → PASS · CA-10 → PASS · RNF-02 → PASS
- CA-02 → FAIL (finding 1) · RNF-03 → FAIL na parte fail-closed (finding 1); tempo linear

## CICLOS 1 e 2
Todos os bloqueantes resolvidos. Fuzz próprio da marcação de comentário (bash 3.2, bash 5, zsh; cerca de 15,5 mil comandos executados em cada): nenhuma falha.

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO: lacuna do Goal, aberta pela isenção de pasta] [CONFIRMADO] `bashscan.py:873-879` — o caminho calculado é pasta, mas o shell executa outro arquivo: `cd /usr/bin; (cd <raiz>/internal); setsid ./git -C <raiz> push --force …`, `false && cd …`, `pushd`, `env -C`, e `..` depois de symlink: 00->00. Provado com um git de mentira em bash 3.2 e zsh.
2. [MENOR] [REGRESSÃO: mesma isenção] [CONFIRMADO] `bashscan.py:425-436`, `:879` — pasta trocada pelo próprio comando sem `_escrito_antes` ver (função, laço, caixa do nome no macOS).
3. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `_tokenize` — continuação de linha separa o comando: `doas -u \⏎ id git push --force …` passa.
4. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] separador dentro de subscrito: `a[;ls ]=1 git push --force …` passa (bash 3.2 executa).

VEREDITO: CHANGES_REQUESTED
LIMITES: só macOS; wrappers reais não executados; zsh interativo não testado; não rodou a suíte `harness`.
LACUNAS: atos humanos dentro de script ficaram fora do diferencial do revisor (hook negou o corpus); cobertos por TestScriptAninhado e pela suíte.

Tech-lead: finding 1 reproduzido (`local/tech-lead/iter32/02-TASK-ENV-WRAPPER-LINK/sonda4.py`); a isenção de pasta foi decisão do tech-lead no ciclo 3, não do executor; o revisor não escreveu nada (snapshot). Régua harness do ciclo 3: 824 PASS nos 2 Pythons.
