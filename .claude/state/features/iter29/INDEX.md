# INDEX — feature iter29

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 0/9 · próxima: 01-TASK-ORACULO

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter29: CA-01..CA-09 que falham no HEAD | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | — | PENDENTE |
| 02-TASK-SESSAO | Save da árvore guarda did/next/blocked/decision; commit e checkpoint na árvore | CORRECAO | G1 | CA-01, CA-02 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | PENDENTE |
| 03-TASK-LICOES | Lições e promoções ilegíveis recusam em vez de virar lista vazia | CORRECAO | G2 | CA-03, CA-04 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | PENDENTE |
| 04-TASK-CONSOLIDATE | cs-mem consolidate e backfill leem o log e as tasks da árvore | CORRECAO | G2 | CA-05 | 03-TASK-LICOES (mesmo arquivo `scripts/memory/mem.py`: serializar) | PENDENTE |
| 05-TASK-TESTE-DOR | Teste que não roda nunca é vermelho; runner .NET pela stack; FIX roda o proving-test | CORRECAO | G3 | CA-06, CA-07 | 01-TASK-ORACULO (o oráculo congelado é a régua da correção) | PENDENTE |
| 06-TASK-TEXTOS | Textos e docs ensinam o formato do test-id e o save da árvore | CORRECAO | G3 | CA-08 | 05-TASK-TESTE-DOR (os textos citam os formatos e as recusas que a 05 entrega), 02-TASK-SESSAO (os textos dizem onde o load mostra did/next na árvore) | PENDENTE |
| 07-TASK-VERSAO | 0.17.0: VERSION, migração (harness + emit) e docs do upgrade | CORRECAO | G1 | CA-09 | 02-TASK-SESSAO (motor da sessão entra na versão), 04-TASK-CONSOLIDATE (memória entra na versão; fim da série G2), 06-TASK-TEXTOS (textos entram na versão; fim da série G3) | PENDENTE |
| 08-TASK-QA | QA da iter29: portão completo e matriz CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | 07-TASK-VERSAO (a última correção; transitivamente todas as outras) | PENDENTE |
| 09-TASK-REVIEW | Revisão isolada da iter29 | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09 | 08-TASK-QA (revisa o que a QA aceitou, com as evidências do portão) | PENDENTE |
