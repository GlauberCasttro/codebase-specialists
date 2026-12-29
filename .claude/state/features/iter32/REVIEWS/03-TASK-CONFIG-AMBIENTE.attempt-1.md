# Revisão pontual — 03-TASK-CONFIG-AMBIENTE · ciclo 1

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia de trabalho do G1 · 2 arquivos examinados
(transcrição resumida pelo tech-lead)

## MATRIZ
- CA-04 → FAIL (F2) · CA-05 → FAIL (F3) · CA-06 → FAIL (F1) · CA-10 → PASS · RNF-02 → PASS · RNF-03 → PASS

Diferencial próprio HEAD × cópia: 120 mil comandos git e 300 mil chaves, nenhuma recusa do HEAD virou passagem.

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-06] [CONFIRMADO] `_is_listing` — valor de opção ou texto depois da chave lido como flag de consulta: `git config --comment --list url.http://evil/.insteadOf x`, `git config set core.hooksPath --list` passam e o git grava.
2. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-04/CA-06] [CONFIRMADO] `_is_listing`/`_config_human_act` — expansão em opção ou no único posicional: `git config {--edit,--local}`, `git config {url.…insteadOf,x}`, `E=edit; git config --$E` passam.
3. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-05] [CONFIRMADO] `_note_git_config_names` — `unset` que não vale para o shell limpa o registro: `export HOME=/x; (unset HOME); git status`, `unset -f`, `false && unset`, `unset | cat`.
4. [MENOR] [REGRESSÃO] [CONFIRMADO] nome com expansão em `export`/`declare` e opção global do git com expansão (`--exec-path{=/x,=/x}`).
5. [MENOR] [REGRESSÃO] [CONFIRMADO] `HOME+=/x; git status` passa.
6. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] subagente grava com `git config --comment --list user.name x` (mesma causa do 1).
7. [MENOR] [REGRESSÃO] [CONFIRMADO] recusas novas em uso raro, com contorno: `git config user.signature '-e'`, `git config foo.note "remote.pushDefault"`, `read -p HOME X; git status`, `export -n HOME; git status`.
8. [MENOR] [REGRESSÃO] [CONFIRMADO] `test_iter32_config.py`: 4 de 13 mutações passam (`[^=]*` em `diff.*` e em `filter.*`, valor de opção abreviada, `return` no ramo git).

VEREDITO: CHANGES_REQUESTED
LIMITES: só git 2.54 e o bash/zsh desta máquina.
LACUNAS: —

Tech-lead: findings 1 a 5 reproduzidos (`local/tech-lead/iter32/03-TASK-CONFIG-AMBIENTE/sonda2.py`) e o 1 no git real (ele para de ler opções no primeiro posicional); o revisor não escreveu nada (snapshot). Régua harness do ciclo 1: 839 PASS nos 2 Pythons.
