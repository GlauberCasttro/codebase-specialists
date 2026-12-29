# Revisão pontual — 03-TASK-CONFIG-AMBIENTE · ciclo 5

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia unida (tasks 02 a 07) · 4 arquivos examinados
(transcrição resumida pelo tech-lead; regra de bloqueio do founder de 2026-12-29)

## MATRIZ
- CA-04, CA-05, CA-06, CA-10 → NOT_RUN pelo revisor (Prova rodada pelo tech-lead: oráculo iter32 589 PASS nos 2 Pythons); nenhum escape no comando direto em 4.149 textos
- RNF-02 → PASS · RNF-03 → PASS (script de 500 KB: 0,58 → 1,26 s de CPU; timeout do hook 30 s)
- B-138 (comando direto) → PASS · cs-autonomo → PASS · conteúdo de script → FAIL (finding 1)

## DIFERENCIAL
6.000 comandos diretos e 6.000 scripts em bash 5.3, bash 3.2 e zsh. Direto: 0 escapes. Script com ponto incerto antes de texto de várias linhas: 23 escapes (novo) e 78 (rastreado); 15 deles eram recusados no HEAD.

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO] [CONFIRMADO] [PERDIDA] `_script_content`: depois do primeiro ponto incerto (`((`, comentário dentro de parênteses), a linha `#` que fecha um texto entre aspas é apagada e esconde as linhas seguintes. HEAD 22, cópia 00, 2 atores (o HEAD recusava por contagem ímpar de aspas, não por ver o ato). A forma irmã, com aspas pares, já passava no HEAD.
2. [MENOR] [REGRESSÃO] [CONFIRMADO] [SIMPLES] comentário com apóstrofo dentro de `( )`, de array ou depois de `((` passou a ser recusado (00 → 22), com mensagem que ensina a saída.
3. [MENOR] [REGRESSÃO] [CONFIRMADO] [REBUSCADA] `echo 'cs-autonomo' \⏎ aprovar`, que só imprime, passou a ser recusado.

VEREDITO: CHANGES_REQUESTED
LIMITES: geradores sintéticos; nada em `/usr/bin/python3`.
LACUNAS: provas dos CAs dependem da saída do tech-lead.

Tech-lead: findings 1 e 2 reproduzidos nos 2 atores (`local/tech-lead/iter32/03-TASK-CONFIG-AMBIENTE/sonda9.py`); o revisor não escreveu nada (snapshot). Protótipo descartável resolve os dois.
