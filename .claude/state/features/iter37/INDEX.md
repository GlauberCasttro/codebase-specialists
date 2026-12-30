# INDEX — feature iter37

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 2/9 · próxima: 03-TASK-CSHARP

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo das ligações por linguagem (CA-01..CA-10) | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10 | — | DONE |
| 02-TASK-MOTOR | Motor único de ligações, ambíguos e UTF-16 | CORRECAO | G1 | CA-05, CA-06, CA-07, CA-09 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | DONE |
| 03-TASK-CSHARP | Regras de C#, inclusive uso sem escrever o tipo | CORRECAO | G1 | CA-01, CA-02, CA-05, CA-06, CA-09 | 02-TASK-MOTOR (usa o contrato do motor) | PENDENTE |
| 04-TASK-PACOTES | Regras de Go, Java, Kotlin e PHP | CORRECAO | G2 | CA-03, CA-05, CA-06, CA-09 | 02-TASK-MOTOR (usa o contrato do motor) | PENDENTE |
| 05-TASK-MODULOS | Regras de Ruby, Rust e TypeScript/JavaScript | CORRECAO | G3 | CA-04, CA-05, CA-06, CA-09 | 02-TASK-MOTOR (usa o contrato do motor) | PENDENTE |
| 06-TASK-SONDAS | A sonda de dependência ensina a regra nova | CORRECAO | G2 | CA-08 | 03-TASK-CSHARP (o gabarito da sonda vem do mapa de C#), 04-TASK-PACOTES (idem para Go, Java, Kotlin e PHP), 05-TASK-MODULOS (idem para Ruby, Rust e TypeScript) | PENDENTE |
| 07-TASK-VERSAO-DOCS | 0.23.0, migração e documentação | CORRECAO | G1 | CA-10 | 03-TASK-CSHARP (documenta o comportamento final), 04-TASK-PACOTES (idem), 05-TASK-MODULOS (idem), 06-TASK-SONDAS (idem para a sonda) | PENDENTE |
| 08-TASK-QA | Portão, oráculos, cobaia e projetos reais | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10 | 06-TASK-SONDAS (fim das sondas), 07-TASK-VERSAO-DOCS (fim da cadeia de correção) | PENDENTE |
| 09-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10 | 08-TASK-QA (revisa o que passou no portão) | PENDENTE |
