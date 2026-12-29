# INDEX — feature iter32

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 7/9 · próxima: 08-TASK-QA

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo do guard que recusa o que não entende (CA-01..CA-10) | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10 | — | DONE |
| 02-TASK-ENV-WRAPPER-LINK | `env` com nome inválido, programa desconhecido antes do git e `link` | CORRECAO | G1 | CA-01, CA-02, CA-03, CA-10 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | DONE |
| 03-TASK-CONFIG-AMBIENTE | Config do git e variáveis de ambiente que mudam ou executam o git | CORRECAO | G1 | CA-04, CA-05, CA-06, CA-10 | 02-TASK-ENV-WRAPPER-LINK (mesmo arquivo, bashscan.py: em série) | DONE |
| 04-TASK-VARIAVEL-NO-CAMINHO | Ato humano não se esconde atrás de variável de shell | CORRECAO | G1 | CA-07, CA-10 | 03-TASK-CONFIG-AMBIENTE (mesmo arquivo, bashscan.py: em série) | DONE |
| 05-TASK-CAIXA-DO-CAMINHO | A caixa do caminho não abre a proteção | CORRECAO | G2 | CA-09, CA-10 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | DONE |
| 06-TASK-FLAG-REPETIDA | Flag repetida com valores diferentes é recusada | CORRECAO | G2 | CA-08, CA-10 | 05-TASK-CAIXA-DO-CAMINHO (mesmo arquivo, guard.py: em série) | DONE |
| 07-TASK-VERSAO-DOCS | 0.22.0, catálogo de migração e documentação do guard | CORRECAO | G3 | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | 04-TASK-VARIAVEL-NO-CAMINHO (última do G1: a doc descreve o comportamento final do bashscan), 06-TASK-FLAG-REPETIDA (última do G2: idem para guard/hcore) | DONE |
| 08-TASK-QA | Portão, oráculos e CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10 | 04-TASK-VARIAVEL-NO-CAMINHO (fim do G1), 06-TASK-FLAG-REPETIDA (fim do G2), 07-TASK-VERSAO-DOCS (fim do G3 e da cadeia) | IN_PROGRESS |
| 09-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10 | 08-TASK-QA (revisa o que passou no portão) | PENDENTE |
