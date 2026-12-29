# Revisão pontual — 02-TASK-ENV-WRAPPER-LINK · ciclo 2

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia de trabalho do G1 · 7 arquivos examinados · cerca de 140 formas × 2 atores, mais fuzz contra bash 3.2, bash 5 e zsh
(transcrição resumida pelo tech-lead; vereditos `HEAD->cópia`)

## MATRIZ
- CA-01 → PASS · CA-03 → PASS · RNF-02 → PASS (ressalva de texto) · RNF-03 → PASS (tempo linear)
- CA-02 → FAIL (finding 1)
- CA-10 → PASS pela Prova do CA, com ressalva (findings 2 e 3); nenhum 2->0

## CICLO 1
Findings 1, 2 e 3 resolvidos nas formas citadas; 4 pré-existente; 5 resolvido.

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO: lacuna do Goal] [CONFIRMADO] `bashscan.py:113`, `:121-125` — `_marca_comentarios` toma por comentário um `#` que o shell trata como dado: subscrito de array (`a[x #y]=1 setsid git push …`) e quebra de linha dentro de parênteses (`((1 +⏎ #x)); setsid git push …`, `[[ x =~ (x|⏎ #b) ]] && …`, `case … in⏎(x|⏎ #b) …`): 00->00.
2. [MENOR] [REGRESSÃO] [CONFIRMADO] `bashscan.py:887` — `basename(a) == "git"` recusa pasta (`go test ./internal/git -v`), URL (`curl http://localhost:3000/git -s`), `NOME=/x/git` (`make PREFIX=/opt/git install`) e nomes (`brew link git --overwrite`, `pkill git -9`): 00->22.
3. [MENOR] [REGRESSÃO] [CONFIRMADO] `bashscan.py:121` — comentário real dentro de `(` depois de `then` conta como argumento (lado seguro).
4. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `while [[ -n x ]] { git push --force …; break }` (forma curta do zsh): 00->00 (candidata ao BACKLOG).

VEREDITO: CHANGES_REQUESTED
LIMITES: só macOS; zsh interativo não testado; fuzz amostral; não rodou a suíte `harness`.
LACUNAS: —

Tech-lead: findings 1, 2 e 3 reproduzidos (`local/tech-lead/iter32/02-TASK-ENV-WRAPPER-LINK/sonda3.py`); o revisor não escreveu nada (snapshot); régua harness do ciclo 2: 819 PASS nos 2 Pythons.
