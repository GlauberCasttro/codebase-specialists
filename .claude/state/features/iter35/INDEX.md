# INDEX — feature iter35

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 0/12 · próxima: 01-TASK-ORACULO

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da árvore canônica (CA-01..CA-08) | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | — | PENDENTE |
| 02-TASK-PASTA-FABRICA | Pasta da fábrica por alvo e trava de escrita | CORRECAO | G1 | CA-07, CA-08 | 01-TASK-ORACULO (o oráculo congelado é a régua) | PENDENTE |
| 03-TASK-SONDAS-PAINEL | Sondas, exame e painel gravam na pasta da fábrica | CORRECAO | G1 | CA-02 | 02-TASK-PASTA-FABRICA (usa o resolvedor novo) | PENDENTE |
| 04-TASK-ESTAGIOS-FABRICA | Etapas, fatos, entrevista, sanitize, scan e time na fábrica | CORRECAO | G1 | CA-02 | 03-TASK-SONDAS-PAINEL (mesmo grupo, em série) | PENDENTE |
| 05-TASK-VEREDITO-APROVACOES | Veredito curto do exame e do painel em projeto/aprovacoes | CORRECAO | G1 | CA-02, CA-05 | 04-TASK-ESTAGIOS-FABRICA (mesmo grupo, em série; lê o rastro já movido) | PENDENTE |
| 06-TASK-INVENTARIO-MEMORIA | Inventário e grafo em projeto/conhecimento sem perda na busca | CORRECAO | G2 | CA-03 | 02-TASK-PASTA-FABRICA (o mapa novo leva inventário e grafo para projeto/conhecimento) | PENDENTE |
| 07-TASK-EMIT-SEM-FONTE | Emit sem fonte/ e com o manifesto na fábrica | CORRECAO | G2 | CA-06 | 06-TASK-INVENTARIO-MEMORIA (mesmo grupo, em série), 02-TASK-PASTA-FABRICA (resolvedor) | PENDENTE |
| 08-TASK-INSTALL-ARVORE | Install e replace só com a árvore canônica | CORRECAO | G2 | CA-01, CA-05 | 07-TASK-EMIT-SEM-FONTE (o install lista o que o emit escreve) | PENDENTE |
| 09-TASK-UPGRADE-LIMPA | Upgrade move o rastro, preserva o resto e não recria | CORRECAO | G3 | CA-04 | 08-TASK-INSTALL-ARVORE (o upgrade reinstala o harness), 05-TASK-VEREDITO-APROVACOES (o rastro já mora na fábrica) | PENDENTE |
| 10-TASK-DOCS-VERSAO | Docs e referências com a árvore nova; VERSION 0.20.0 | CORRECAO | G3 | CA-01 | 09-TASK-UPGRADE-LIMPA (a entrada do catálogo descreve a migração do upgrade) | PENDENTE |
| 11-TASK-QA | Portão, oráculos e CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | 10-TASK-DOCS-VERSAO (última correção) | PENDENTE |
| 12-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | 11-TASK-QA (revisa o que passou no portão) | PENDENTE |
