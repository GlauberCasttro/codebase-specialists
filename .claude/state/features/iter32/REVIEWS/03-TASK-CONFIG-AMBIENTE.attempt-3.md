# Revisão pontual — 03-TASK-CONFIG-AMBIENTE · ciclo 3 (dois revisores)

REVISORES: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · duas instâncias isoladas, novas: A (ambiente) e B (git config e opções globais)
BASE: df51edf + cópia de trabalho do G1 · 2 arquivos examinados
(transcrição resumida pelo tech-lead)

## MATRIZ
- CA-04 → PASS (B) · CA-05 → FAIL (A1) · CA-06 → FAIL na porta do ambiente (A1), PASS nas outras (B) · CA-10 → PASS (A, B) · RNF-02 → PASS (A, B) · RNF-03 → PASS (A, B)

## CICLO 2
Findings 1, 2, 3, 7 e 8 resolvidos. A: 3.959 sequências que o guard deixa passar executadas em bash 3.2, bash 5 e zsh, nenhum valor trocado com efeito. B: 6.730 execuções de opções globais e 8.061 de `git config` no git 2.54, nenhuma edição nem chave perigosa. Recusas perdidas contra o HEAD: nenhuma com efeito perigoso.

## FINDINGS — revisor A
1. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-05/CA-06; já passava no HEAD] [CONFIRMADO] [SIMPLES] `_tokenize` — continuação de linha (`\` no fim) vira separador: `GIT_SSH=/x \⏎ git status` e `env \⏎ HOME=/x \⏎ git status` passam nos 2 atores. Mesma causa fora da task: `git push \⏎ --force …`, `git commit \⏎ --no-verify …`, `git config \⏎ core.hooksPath /x` passam para o principal.
2. [MENOR] [REGRESSÃO: lacuna do CA-05] [CONFIRMADO] [REBUSCADA] `HOME=/x exec; git status`, `time if HOME=/x; then …`, `UID=0; unset HOME`, `set -k; git status HOME=/x`, e formas só do zsh (`noglob export`, `print -v`, `read "HOME?p"`).
3. [MENOR] [REGRESSÃO] [CONFIRMADO] [REBUSCADA] `_env_grava` reavalia o valor ruim a cada reatribuição: 0,76 s com 100 KB (HEAD 0,08 s).
4. [MENOR] [REGRESSÃO] [CONFIRMADO] [REBUSCADA] falta teste para o `\n` de `_separador_incerto`.

## FINDINGS — revisor B
1. [MENOR] [REGRESSÃO] [CONFIRMADO] [SIMPLES] `git config --file "$HOME/.gitconfig" user.name` passou a ser recusado; passam `--get`, `~/.gitconfig` e o caminho por extenso.
2. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] [REBUSCADA] `N='x config --edit'; git --namespace=$N` (valor colado) passa.
3. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] [REBUSCADA] hooks por config do git 2.54 (`hook.*.command`) não estão na lista de chaves.
4. [MENOR] [REGRESSÃO] [CONFIRMADO] [SIMPLES] falta teste com flag de escrita abreviada (`git config --rem foo`); o código está certo.

VEREDITO: CHANGES_REQUESTED (A: finding 1; B: APPROVED)
LIMITES: só git 2.54, bash 3.2, bash 5 e zsh desta máquina; diferenciais julgados em processo, com amostra pelo guard real.
LACUNAS: —

Tech-lead: finding A1 reproduzido (`local/tech-lead/iter32/03-TASK-CONFIG-AMBIENTE/sonda6.py`). Régua harness do ciclo 3: 869 PASS nos 2 Pythons.
