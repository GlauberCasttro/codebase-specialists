# INDEX — feature iter31

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 2/16 · próxima: 03-TASK-MOTOR-PT

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter31: CA-01..CA-17 que falham no HEAD | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17 | — | DONE |
| 02-TASK-TABELA-NOMES | Mapa único de renomeação e tabela de sinônimos no motor | CORRECAO | G1 | CA-03, CA-04 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | DONE |
| 03-TASK-MOTOR-PT | Motor em português: parser, 5 pontes do guard, B-97 e mensagens | CORRECAO | G1 | CA-03, CA-04, CA-05, CA-06, CA-17 | 02-TASK-TABELA-NOMES (as 5 pontes e o parser consultam a tabela que a 02 cria) | IN_PROGRESS |
| 04-TASK-INSTALADOR-PT | Instalador em português: binários, hook, atalhos do make | CORRECAO | G1 | CA-07 | 03-TASK-MOTOR-PT (o instalador grava os binários e hooks do motor em português da 03) | IN_PROGRESS |
| 05-TASK-SCRIPTS-PT | Demais scripts em português: memória, etapas, time, painel, sondas | CORRECAO | G2 | CA-03, CA-07 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | IN_PROGRESS |
| 06-TASK-EMIT-PT | Emissor e templates em português + B-100 + links por plataforma | CORRECAO | G3 | CA-01, CA-02, CA-06, CA-07 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | IN_PROGRESS |
| 07-TASK-DOCS-PT | Documentação em português + gerador da referência da CLI + README da raiz (B-101) | CORRECAO | G3 | CA-08 | 06-TASK-EMIT-PT (a documentação cita os nomes que a 06 emite; o guia de skills é gerado dela) | IN_PROGRESS |
| 08-TASK-QA-FASE1 | QA da fase 1: mudanças oficiais aprovadas, portão completo e matriz CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-17 | 04-TASK-INSTALADOR-PT (fim do G1 na fase 1), 05-TASK-SCRIPTS-PT (fim do G2 na fase 1), 07-TASK-DOCS-PT (fim do G3 na fase 1) | PENDENTE |
| 09-TASK-MOTOR-ZONAS | Motor nas zonas: mapa de zonas, proteções e detecção de estado | CORRECAO | G1 | CA-09, CA-12, CA-13 | 08-TASK-QA-FASE1 (a fase 2 só começa com a fase 1 verde no portão) | PENDENTE |
| 10-TASK-INSTALADOR-ZONAS | Instalador nas zonas: motor/comandos, raiz dos binários, git check-ignore, Makefile opt-in, hook do git | CORRECAO | G1 | CA-09, CA-11, CA-13 | 09-TASK-MOTOR-ZONAS (o instalador copia o motor para as zonas que a 09 define) | PENDENTE |
| 11-TASK-SCRIPTS-ZONAS | Demais scripts nas zonas: resolvedores, fatos, memória, time, sondas, sanitize | CORRECAO | G2 | CA-09, CA-15 | 08-TASK-QA-FASE1 (a fase 2 só começa com a fase 1 verde no portão) | PENDENTE |
| 12-TASK-UPGRADE | Upgrade dos alvos existentes: kind mover-para-zonas | CORRECAO | G2 | CA-11, CA-14 | 11-TASK-SCRIPTS-ZONAS (o upgrade move para as zonas que os resolvedores da 11 leem) | PENDENTE |
| 13-TASK-EMIT-ZONAS | Emissor nas zonas: fonte única, só plataformas em uso, contexto fora do produto | CORRECAO | G3 | CA-09, CA-10 | 08-TASK-QA-FASE1 (a fase 2 só começa com a fase 1 verde no portão) | PENDENTE |
| 14-TASK-DOCS-VERSAO | Documentação da fase 2, catálogo e VERSION 0.19.0 | CORRECAO | G3 | CA-08, CA-16 | 13-TASK-EMIT-ZONAS (a documentação descreve a árvore que a 13 emite; versão fecha a série G3) | PENDENTE |
| 15-TASK-QA-FASE2 | QA da fase 2: mudanças oficiais, portão completo, upgrade real e matriz CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17 | 10-TASK-INSTALADOR-ZONAS (fim do G1), 12-TASK-UPGRADE (fim do G2), 14-TASK-DOCS-VERSAO (fim do G3) | PENDENTE |
| 16-TASK-REVIEW | Revisão isolada da iter31 | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10, CA-11, CA-12, CA-13, CA-14, CA-15, CA-16, CA-17 | 15-TASK-QA-FASE2 (revisa o que a QA aceitou, com as evidências do portão) | PENDENTE |
