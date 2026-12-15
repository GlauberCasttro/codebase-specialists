# INDEX — feature iter35

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 1/13 · próxima: 02-TASK-PASTA-FABRICA

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da árvore canônica (CA-01..CA-09) | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | — | DONE |
| 02-TASK-PASTA-FABRICA | Pasta da fábrica por alvo e trava de escrita | CORRECAO | G1 | CA-07, CA-08 | 01-TASK-ORACULO (o oráculo congelado é a régua) | PENDENTE |
| 03-TASK-SONDAS-PAINEL | Sondas, exame e painel gravam na pasta da fábrica | CORRECAO | G1 | CA-02 | 02-TASK-PASTA-FABRICA (usa o resolvedor novo) | PENDENTE |
| 04-TASK-ESTAGIOS-FABRICA | Etapas, fatos, entrevista, sanitize, scan e time na fábrica | CORRECAO | G1 | CA-02 | 03-TASK-SONDAS-PAINEL (mesmo grupo, em série) | PENDENTE |
| 05-TASK-VEREDITO-APROVACOES | Veredito curto do exame e do painel em projeto/aprovacoes | CORRECAO | G1 | CA-02, CA-05 | 04-TASK-ESTAGIOS-FABRICA (mesmo grupo, em série; lê o rastro já movido) | PENDENTE |
| 06-TASK-INVENTARIO-MEMORIA | Inventário e grafo em projeto/conhecimento sem perda na busca | CORRECAO | G2 | CA-03 | 02-TASK-PASTA-FABRICA (o mapa novo leva inventário e grafo para projeto/conhecimento) | PENDENTE |
| 07-TASK-EMIT-SEM-FONTE | Emit sem fonte/ e com o manifesto na fábrica | CORRECAO | G2 | CA-06 | 06-TASK-INVENTARIO-MEMORIA (mesmo grupo, em série), 02-TASK-PASTA-FABRICA (resolvedor) | PENDENTE |
| 08-TASK-INSTALL-ARVORE | Install e replace só com a árvore canônica | CORRECAO | G2 | CA-01, CA-05 | 07-TASK-EMIT-SEM-FONTE (o install lista o que o emit escreve) | PENDENTE |
| 09-TASK-UPGRADE-LIMPA | Upgrade move o rastro, preserva o resto e não recria | CORRECAO | G3 | CA-04 | 08-TASK-INSTALL-ARVORE (o upgrade reinstala o harness), 05-TASK-VEREDITO-APROVACOES (o rastro já mora na fábrica) | PENDENTE |
| 10-TASK-DOCS-VERSAO | Docs e referências com a árvore nova; VERSION 0.21.0 | CORRECAO | G3 | CA-01 | 09-TASK-UPGRADE-LIMPA (a entrada do catálogo descreve a migração do upgrade) | PENDENTE |
| 11-TASK-QA | Portão, oráculos e CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | 10-TASK-DOCS-VERSAO (última correção da cadeia principal), 13-TASK-CONFERENCIA-INSTALADO (correção do B-130, fora da cadeia) | PENDENTE |
| 12-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | 11-TASK-QA (revisa o que passou no portão) | PENDENTE |
| 13-TASK-CONFERENCIA-INSTALADO | Conferência do instalado com a regra do pacote e varredura de nomes internos (B-130) | CORRECAO | G3 | CA-09 | 01-TASK-ORACULO (o oráculo congelado é a régua) | PENDENTE |
