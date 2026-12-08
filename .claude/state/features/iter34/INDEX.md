# INDEX — feature iter34

<!-- gerado por .claude/tools/feature.py a partir dos cabeçalhos das tasks; não edite à mão -->

Progresso: 5/9 · próxima: 02-TASK-PACOTE-MEDE

| id | entrega | tipo | grupo | CAs | depends | status |
|---|---|---|---|---|---|---|
| 01-TASK-ORACULO | Oráculo da iter34 (8 CAs), por agente separado | ORACULO | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | — | DONE |
| 02-TASK-PACOTE-MEDE | Pacote leva tests/ e evals/reference; verify mede no alvo | CORRECAO | G2 | CA-01 | 01-TASK-ORACULO (o oráculo congelado vem antes da correção) | PENDENTE |
| 03-TASK-ARCHITECT-ADR | Architect sempre com docs/adr/** e escrita | CORRECAO | G1 | CA-08 | 01-TASK-ORACULO (o oráculo congelado vem antes da correção) | DONE |
| 04-TASK-GUARD-VALIDATE-RESTORE | Faixa da fábrica no pre-agent e restore --staged no pre-bash | CORRECAO | G2 | CA-02, CA-06 | 01-TASK-ORACULO (o oráculo congelado vem antes da correção) | DONE |
| 05-TASK-COMMIT-BOOTSTRAP | Primeiro commit pós-init por atestado; CS_GUARD_OFF registrado no check-diff | CORRECAO | G2 | CA-03 | 04-TASK-GUARD-VALIDATE-RESTORE (mesmo arquivo guard.py: serializa), 02-TASK-PACOTE-MEDE (mesmo arquivo gates.py: serializa; D-94) | PENDENTE |
| 06-TASK-RAPIDA-ARVORE | Task --rapida nasce com item de árvore | CORRECAO | G3 | CA-04 | 01-TASK-ORACULO (o oráculo congelado vem antes da correção) | DONE |
| 07-TASK-SESSAO-ORIENTACAO | Revisão recusada com rastro; orientação aceitar → commit → fechar | CORRECAO | G3 | CA-05, CA-07 | 06-TASK-RAPIDA-ARVORE (mesmo grupo; o teste do fechar usa a faixa rápida) | DONE |
| 08-TASK-QA | Portão e oráculo, CA a CA | QA | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | 02-TASK-PACOTE-MEDE (correção G1), 03-TASK-ARCHITECT-ADR (correção G1), 05-TASK-COMMIT-BOOTSTRAP (última do G2), 07-TASK-SESSAO-ORIENTACAO (última do G3) | PENDENTE |
| 09-TASK-REVIEW | Revisão isolada da feature | REVIEW | — | CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08 | 08-TASK-QA (revisa o que passou no portão) | PENDENTE |
