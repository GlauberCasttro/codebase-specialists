# Revisão pontual — 02-TASK-ENV-WRAPPER-LINK · ciclo 1

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, distinta do executor
BASE: df51edf + cópia de trabalho · 8 arquivos examinados · cerca de 220 formas × 2 atores × 2 guards
(transcrição resumida pelo tech-lead; vereditos `HEAD -> cópia`, principal e subagente)

## MATRIZ
- CA-01 → PASS (7 formas 00->22 com motivo; `env LANG=C git log` 00->00)
- CA-02 → FAIL (as 7 formas literais recusam; `setsid git --no-advice push --force origin master` passa, a direta não)
- CA-03 → PASS (`link` igual ao `ln` em 9 pares)
- CA-10 → FAIL (lista do oráculo verde; comentário de shell que cita comando git, 00->22)
- RNF-02 → PASS, com ressalvas de texto

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO: lacuna do Goal] [CONFIRMADO] `bashscan.py:49-58`, `:817-834` — `_runs_git` só recusa quando reconhece as opções globais E o subcomando; o desconhecido passa (`--no-advice`, `--no-lazy-fetch`, `--attr-source HEAD`; `subtree push`, `init-db`, `svn dcommit`, `meualias`, `pus{h,}`, `-c alias.x=push x`).
2. [BLOQUEANTE] [REGRESSÃO] [CONFIRMADO] `bashscan.py:643-646` — o `return` novo vem antes do ramo de shells: script rastreado que chama `bash <interno> git status` deixou de propagar o ato humano e o motivo do interno (22->00).
3. [BLOQUEANTE] [REGRESSÃO] [CONFIRMADO] `bashscan.py:643` (com `:88`) — comentário de shell conta como argumento (`# conferir o git status` + `ls`; `npm test # depois git commit`: 00->22).
4. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] formas sem token `git` literal: `flock /tmp/l -c '…'`, `setsid sh -c '…'`, `setsid $G push`, `setsid {git,push}`, `g?t`, `GIT`, `git-push`, `sudo A-B=1 …`, `env -a foo …` (candidatas ao B-137).
5. [MENOR] [REGRESSÃO] [CONFIRMADO] `bashscan.py:643-645` — falso positivo em programa que não executa os argumentos (`brew install git grep`, `for c in git status`, `read git status`); a orientação "chame o git direto" não serve para ssh/docker/python3.

VEREDITO: CHANGES_REQUESTED
LIMITES: não rodou a suíte `harness` nem CA-04..CA-09; só macOS com git 2.54.
LACUNAS: —

Tech-lead: findings 1, 2, 3 e 5 reproduzidos por `local/tech-lead/iter32/02-TASK-ENV-WRAPPER-LINK/reproduz.py`; o revisor não escreveu nada (snapshot).
