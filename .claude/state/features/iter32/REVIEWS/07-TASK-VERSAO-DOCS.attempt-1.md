# Revisão pontual — 07-TASK-VERSAO-DOCS · ciclo 1

REVISOR: Claude Code · general-purpose · model: sonnet (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia `iter32-g3` · 9 arquivos examinados
(transcrição resumida pelo tech-lead; regra de bloqueio do founder de 2026-12-29)

## MATRIZ (a doc bate com o guard da cópia, sondado num alvo temporário)
- CA-01 a CA-09 → PASS · RNF-04 → PASS
- CA-05: 14 variáveis × 3 portas × 2 atores, todas recusadas. CA-06: 8 chaves × 4 portas × 2 atores, todas recusadas.

## TESTE
9 testes OK nos 2 Pythons; sem a ação `harness` no catálogo, 2 falham; com o catálogo do HEAD, 3 falham e 1 dá erro.

## FINDINGS
1. [MENOR] [CONFIRMADO] a lista do que passa a ser recusado está incompleta (módulo ou pasta vindos de variável, opção global do git desconhecida).
2. [MENOR] [CONFIRMADO] "Comandos que só citam uma pasta `git`" generaliza demais: `ls tests/git -l` passa.
3. [MENOR] [CONFIRMADO] `GIT_AUTHOR_NAME=Ana git commit` no "segue": ao subagente o commit continua recusado pela regra antiga.
4. [MENOR] [CONFIRMADO] `test_entradas_antigas_intactas` só confere o `kind` da 0.21.0 (o diff confirma as demais).
5. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] git entre aspas como argumento de outro programa passa no HEAD e na cópia.

VEREDITO: APPROVED
LIMITES: não rodou as suítes inteiras nem o oráculo; CA-10 e RNF-01 a 03 fora do pacote.
LACUNAS: —

Tech-lead: o revisor não escreveu nada (snapshot). Os findings 1, 2 e 3 voltaram ao executor como ajuste de texto.
