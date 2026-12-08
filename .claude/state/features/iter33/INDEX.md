# INDEX — feature iter33

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 2/6 · próxima: 03-TASK-EMISSAO-SEM-HISTORICO

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter33 (5 CAs), por agente separado | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05 | — | DONE |
| 02-TASK-CRITERIO-HISTORICO | Recusar o histórico só pelo layout desta skill | CORRECAO | G1 | CA-03, CA-04, CA-05 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | DONE |
| 03-TASK-EMISSAO-SEM-HISTORICO | generate não emite sonda history sem histórico na cópia | CORRECAO | G1 | CA-01, CA-05 | 02-TASK-CRITERIO-HISTORICO (usa a função única do critério e o mesmo arquivo de teste) | IN_PROGRESS |
| 04-TASK-PONTUACAO-SEM-HISTORICO | check tira sonda history do score quando o exame foi sem histórico | CORRECAO | G1 | CA-02 | 03-TASK-EMISSAO-SEM-HISTORICO (mesmo arquivo de teste; serializa), 02-TASK-CRITERIO-HISTORICO (mesmo exam.py) | PENDENTE |
| 05-TASK-QA | Portão e oráculo, CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05 | 04-TASK-PONTUACAO-SEM-HISTORICO (última correção) | PENDENTE |
| 06-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05 | 05-TASK-QA (revisa o que passou no portão) | PENDENTE |
