# Revisão pontual — 03-TASK-CONFIG-AMBIENTE · ciclo 2

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia de trabalho do G1 · 2 arquivos examinados
(transcrição resumida pelo tech-lead)

## MATRIZ
- CA-04 → FAIL (2) · CA-05 → FAIL (3) · CA-06 → FAIL (1, 2) · CA-10 → PASS · RNF-02 → PASS · RNF-03 → PASS

## CICLO 1
F1, F2, F4, F6 e F8 resolvidos (24 mil formas de `git config` no git real, nenhuma gravação ou renomeação perigosa passou). F3 não (sobra: finding 3). F5 resolvido no prefixo, não em `export NOME+=` de `GIT_CONFIG_KEY_n` (finding 1b).

## RECUSAS PERDIDAS
570 em 850 mil formas, todas executadas em bash e zsh com valores hostis: só uma classe permite chave perigosa (finding 1a).

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-06, com uma recusa perdida] [CONFIRMADO] valor de `GIT_CONFIG_KEY_n` trocado por atribuição que não vale para o shell: `export … KEY_0=url.a.insteadOf; false && KEY_0=user.name; git status` (também subshell, pipe, `KEY_0=… :`, `||`, `if`, função); e `export KEY_0+=eadOf` mantém o valor antigo.
2. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-04/CA-06; já passava no HEAD] [CONFIRMADO] opção global do git com valor separado fora da lista: `git --namespace log config --edit`, `--attr-source`, `--shallow-file`.
3. [BLOQUEANTE] [REGRESSÃO: lacuna do CA-05] [CONFIRMADO em bash] `unset HOME && true & git status`: o `unset` roda no fundo e o registro é limpo.
4. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `GIT config --edit` (caixa do programa no macOS).
5. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] leitura linear: função chamada depois com prefixo, laço que exporta no fim, `trap … DEBUG`.
6. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO só no guard] `…/git-core/git-config --edit`.
7. [MENOR] [REGRESSÃO] [CONFIRMADO] leitura recusada com contorno: `git config "branch.$B.remote"`; a mensagem do `--edit` aconselha ao subagente uma forma que o guard recusa para ele.
8. [MENOR] [REGRESSÃO] [CONFIRMADO] mutações sobreviventes com efeito real: `CONFIG_WRITE_FLAGS` em `_is_listing`; o `break` "até a chave"; `+=` em export.

VEREDITO: CHANGES_REQUESTED
LIMITES: só git 2.54, bash 3.2, bash 5 e zsh desta máquina; `N='x -c chave=v'; git -c user.name=$N …` não se distingue de `"$N"` (o teste da iter30 exige que passe).
LACUNAS: segunda rodada de mutações parou no limite de tempo; não afeta CA.

Tech-lead: findings 1 a 3 reproduzidos (`local/tech-lead/iter32/03-TASK-CONFIG-AMBIENTE/sonda5.py`); o revisor não escreveu nada (snapshot). Régua harness do ciclo 2: 857 PASS nos 2 Pythons.
