# INDEX — feature iter30

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 2/6 · próxima: 02-TASK-GIT-CONFIG

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter30: CA-01..CA-08 que falham no HEAD | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | — | DONE |
| 02-TASK-GIT-CONFIG | Uma lista de chaves perigosas por todas as portas de config do git | CORRECAO | G1 | CA-01, CA-02, CA-03, CA-04, CA-05 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | IN_PROGRESS |
| 03-TASK-SYMLINK | Mesmo veredito de "dentro do projeto" para raiz e caminho lexical ou real | CORRECAO | G2 | CA-06, CA-07 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | DONE |
| 04-TASK-VERSAO | 0.18.0: VERSION, migração harness e docs do upgrade | CORRECAO | G3 | CA-08 | 02-TASK-GIT-CONFIG (o guard corrigido do git entra na versão), 03-TASK-SYMLINK (o guard corrigido do symlink entra na versão) | PENDENTE |
| 05-TASK-QA | QA da iter30: portão completo e matriz CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | 04-TASK-VERSAO (a última correção; transitivamente todas as outras) | PENDENTE |
| 06-TASK-REVIEW | Revisão isolada da iter30 | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | 05-TASK-QA (revisa o que a QA aceitou, com as evidências do portão) | PENDENTE |
