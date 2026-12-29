# Revisão da feature — 09-TASK-REVIEW · tentativa 1

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, modo feature, nunca executou nada na feature
BASE: df51edf + cópia unida · 16 arquivos examinados
(transcrição resumida pelo tech-lead; regra de bloqueio do founder de 2026-12-29)

## MATRIZ
- CA-01 a CA-10 → PASS (oráculo 589/589 lido da saída do QA + sondas próprias pelo guard real, 2 atores)
- RNF-01 → NOT_RUN até o portão VERDE (parcial: 161 testes OK nos 2 Pythons) · RNF-02, RNF-03, RNF-04 → PASS

## MEDIÇÕES
- 139 formas adversariais que combinam tasks: 134 recusadas; as outras 5 passam também no HEAD (4 sem ato proibido, 1 do B-137).
- 345 comandos legítimos (Python, Node, Go, .NET, docker, git): 331 com veredito igual, 12 que o HEAD recusava e agora passam, 2 recusas novas (`act -j git --list`, efeito documentado do CA-02, e a do finding 3).
- Diferencial de 20.000 comandos e 2.500 scripts: scripts, 0 escapes; diretos, 4, todos da forma do finding 4.
- 95 formas que os documentos dizem recusadas foram recusadas.

## FINDINGS
1. [MENOR] [REGRESSÃO: lacuna de teste] [CONFIRMADO] `guard.py:998`: a proteção sem caixa no `check_diff` está certa, mas sem teste.
2. [MENOR] [CONFIRMADO] `bashscan.py:828` e `:1543`: comentário e docstring desatualizados.
3. [MENOR] [REGRESSÃO] [REBUSCADA] `pytest …::test_a[a/b] \⏎ -q`: recusada, passava no HEAD; família da limitação de continuação.
4. [MENOR] [PRÉ-EXISTENTE] [REBUSCADA] `m[1]=2 <ato>` com ato que não é git passa no HEAD e na cópia.

VEREDITO: APPROVED, condicionado ao portão VERDE e ao QA ACCEPT
LIMITES: alvo de fixture; disco que diferencia maiúsculas não testado; oráculo, tempo e upgrade aceitos pela evidência do QA.
LACUNAS: —

Tech-lead: o revisor não escreveu nada (snapshot).
