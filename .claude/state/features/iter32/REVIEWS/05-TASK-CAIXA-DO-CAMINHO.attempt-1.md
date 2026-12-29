# Revisão pontual — 05-TASK-CAIXA-DO-CAMINHO · ciclo 1

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, distinta do executor
BASE: df51edf + cópia de trabalho do G2 · 3 arquivos alterados examinados · 269 sondas próprias HEAD × cópia
(transcrição resumida pelo tech-lead)

## MATRIZ
- CA-09 → PASS (oráculo 267 testes OK nos 2 Pythons; `test_iter32_caixa` 12 OK; 272 pares minúscula × outra caixa com 0 divergência; permissão segue exata)
- CA-10 → PASS (todo 0→2 é outra grafia de caminho protegido; renomear só a caixa por `mv` segue passando onde passava)
- RNF-02 → PASS (mensagens iguais às atuais; nenhuma "erro interno")
- RNF-03 → PASS (`pre-write` 0,102 s no HEAD × 0,105 s na cópia; `autonomy` corrompido sai 2)

## FINDINGS
1. [MENOR] [REGRESSÃO] [CONFIRMADO] `hcore.py:740-743` — `protected_paths` com `?` e nome cujo caractere cresce no casefold (`ß`→`ss`, `ﬁ`→`fi`): `stra?e.py` deixou de proteger `straße.py` (2→0). Corrigir com `matches_any(rel, patterns) or …`.
2. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `hcore.py:740` — `protected_paths` em NFC, escrita em NFD: passa no HEAD e na cópia.
3. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] `guard.py:302-307` — `protected_paths` = `…/sub/**` e `rm -rf …/sub` do subagente: passa no HEAD e na cópia (a regra "contém área protegida" só vale para `protected`).

Sobre o executor: `_as_protected` correto; a limitação de `notebook_owner` estava errada (`NOTEBOOK_RE` já ignora a caixa).

VEREDITO: APPROVED (supõe a suíte `harness` verde, que é do tech-lead)
LIMITES: não rodou em disco que diferencia maiúsculas; `engine.py:1082` e `cmds.py:851` seguem exatos, lidos e não testados.
LACUNAS: —

Tech-lead: finding 1 devolvido ao executor para corrigir antes do fechamento; o revisor não escreveu nada (snapshot).
