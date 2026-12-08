# CHECKLIST — criação da feature iter34

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "iter34: achados do uso real (B-113..B-123)"

- [x] **E0 — Pré-condição** · OK 2026-12-08T15:27:02-0300
- [x] **E1 — Analisar a demanda** · OK 2026-12-08T15:31:27-0300 · sha d9b69784fe8e
- [x] **E2 — Investigação medida** · OK 2026-12-08T15:35:01-0300 · sha 618c2c838a40
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-12-08T17:35:16-0300 · sha 4f262ebff30f
- [x] **E4 — Tasks (Bloco B)** · OK 2026-12-08T17:38:08-0300 · sha ba69cae2db29
- [x] **E5 — Abertura** · OK 2026-12-08T17:42:30-0300 · sha c71116f5c910
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-12-08T17:42:30-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-12-08T15:27:02-0300
- Demanda: "iter34: achados do uso real (B-113..B-123)"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-08T15:31:27-0300
- Produzido: problema enunciado; FEATURE-ID iter34
- Itens aprovados: 3: B-118 faixa do bootstrap por atestado + CS_GUARD_OFF com registro
- Aprovação: "ok"
- Sha: d9b69784fe8e4ffed68a201ca5d84f586bc2a6b18d4c420b577868e5ee050484
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-08T15:35:01-0300
- Produzido: 8 itens com mecanismo localizado (F1–F9; F6 descarte parcial)
- Medido: 9 gates sem suíte no pacote; 9 arquivos a mudar; B-123 colide (exam.py:3-5 + 9 módulos)
- Aprovação: "ok"
- Sha: 618c2c838a4090d25fbd3ccff5f60164088ac1cf7de0589af9a8550364c98c3b
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-08T17:35:16-0300
- Produzido: FEATURE.md com CA-01..CA-08; contrato PASS
- Aprovação: "ok"
- Sha: 4f262ebff30faba0eddda68ed8e5b44ad9db34bdcd4289751a0e4581e4ed3bda
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-08T17:38:08-0300
- Produzido: 9 tasks; 3 grupos disjuntos; contrato PASS
- Aprovação: "ok"
- Sha: ba69cae2db290368588fbc010d305d302cd702486085f6de15ae7661ffb1ec18
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-08T17:42:30-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: c71116f5c91013e7500cdecea578241eeba3a0dc490148fd9ddae43b8c32d6ab
- Próxima: oráculo por agente separado

### Abertura · 2026-12-08T17:42:30-0300
- Campanha: campanhas/iter34
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
