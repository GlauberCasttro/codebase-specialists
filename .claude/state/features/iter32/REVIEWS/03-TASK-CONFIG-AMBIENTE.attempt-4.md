# Revisão pontual — 03-TASK-CONFIG-AMBIENTE · ciclo 4

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia unida (tasks 02 a 06) · 5 arquivos examinados
(transcrição resumida pelo tech-lead; regra de bloqueio do founder de 2026-12-29)

## MATRIZ
- CA-04 → PASS · CA-05 → PASS · CA-06 → PASS (3.016 variantes quebradas em linhas, 0 passam; no HEAD passavam 1.270)
- CA-10 → PASS · RNF-02 → PASS · RNF-03 → FAIL (finding 1)

Comando direto: 60 mil comandos gerados, 4.942 rodados em bash 3.2, bash 5 e zsh, nenhuma recusa perdida; furos vistos são todos o B-138.

## FINDINGS
1. [BLOQUEANTE] [REGRESSÃO] [CONFIRMADO] [PERDIDA] `_script_content` — comentário com aspa logo depois de uma linha terminada em `\`, dentro de script: a linha é mantida e a aspa dela esconde o que vem até a próxima aspa. `bash x.sh` com kill-switch entre dois comentários assim: exit 2 no HEAD, 0 na cópia. Mesma raiz do B-138.
2. [MENOR] [REGRESSÃO] [CONFIRMADO] [USO COMUM, com saída] script com `npm test \⏎  # don't cache` recusado por "tokenização falhou"; a correção do 1 resolve.
3. [MENOR] [REGRESSÃO] [CONFIRMADO] [USO COMUM, com saída] `\⏎` depois de ponto incerto (`$'\t'`, `((`, `!(a)`, comentário dentro de `(`) recusado, com a mensagem "escreva o comando numa linha só".
4. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] [REBUSCADA] `setsid =rm -rf .swarm` (zsh) passa; vizinho do B-137 (1).

VEREDITO: CHANGES_REQUESTED
LIMITES: finding 1 confirmado pelo revisor só no ator principal; zsh interativo não testado.
LACUNAS: —

Tech-lead: finding 1 reproduzido nos 2 atores (`local/tech-lead/iter32/03-TASK-CONFIG-AMBIENTE/sonda8.py`); o revisor não escreveu nada (snapshot). Oráculo iter32 inteiro na versão unida: 589 PASS nos 2 Pythons.
