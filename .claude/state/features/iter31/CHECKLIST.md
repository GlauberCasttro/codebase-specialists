# CHECKLIST — criação da feature iter31

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "frente português e harness organizado: B-100 + B-99 + B-98 (D-65, D-66, D-67), prioridade máxima"

- [x] **E0 — Pré-condição** · OK 2026-11-24T22:07:18-0300
- [x] **E1 — Analisar a demanda** · OK 2026-11-24T22:08:12-0300 · sha f5006e419146
- [x] **E2 — Investigação medida** · OK 2026-11-24T22:10:14-0300 · sha 5cca2361786a
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-11-24T22:12:49-0300 · sha f4cb70a28234
- [x] **E4 — Tasks (Bloco B)** · OK 2026-11-24T22:21:15-0300 · sha 372eddfabdbe
- [x] **E5 — Abertura** · OK 2026-11-24T22:23:17-0300 · sha 0af28c5b525d
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-11-26T21:42:34-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-11-24T22:07:18-0300
- Demanda: "frente português e harness organizado: B-100 + B-99 + B-98 (D-65, D-66, D-67), prioridade máxima"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-11-24T22:08:12-0300
- Produzido: problema enunciado; FEATURE-ID iter31; sem perguntas abertas (D-65/D-66/D-67)
- Aprovação: "ok"
- Sha: f5006e4191466434501440f73973057b270aae172dbb1c1e5ba8acd7f0aee64b
- Próxima: E2 — investigação medida (inventário da frente)

### E2 — REJEITADA 2026-11-24T22:08:56-0300 · motivo: founder (2026-11-24): 'achara alguns bugs no caminho, coloque tudo na sprint a evolucao e os bugs encontrados' — incluir B-97 e B-101 no escopo
- Sha rejeitado: 5a86cb2182f6b9238414b46a56d5faf695678b81ac3b33ee0b2fd1d70aa9135a

### E2 — Investigação medida · CONCLUÍDA 2026-11-24T22:10:14-0300
- Produzido: investigação medida: 454 arquivos; F1–F19 (+2 descartados); inclui B-97 e B-101 (D-68)
- Medido: 454 arquivos no universo; motor cs-state 263; emit .swarm/bin 155; docs .swarm 478; 114 arquivos de teste (26 oráculos); 60/61 âncoras
- Aprovação: "ok"
- Sha: 5cca2361786a668269ab284b72261b878b992b07a0f186027b44efb2c3ca9c00
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-11-24T22:12:49-0300
- Produzido: FEATURE.md com CA-01..CA-16 em duas fases; contrato PASS
- Aprovação: "ok"
- Sha: f4cb70a28234fb7da1b33d216155c79466d12225816480898355307a17ed5695
- Próxima: E4 — decompor em tasks

### E4 — REJEITADA 2026-11-24T22:19:13-0300 · motivo: founder: consultas sem o verbo 'ver' no início (status-da-feature-autonoma, relatorio-da-feature-autonoma, quadro-de-trabalho) — 'para ficar menos amador'
- Sha rejeitado: 817422c477f5270f5f145aed8e9d82121f3ce2e792512cc14b3cfb031a0af8a0

### E4 — REJEITADA 2026-11-24T22:20:24-0300 · motivo: founder: menos formal, sem 'da' — status-feature-autonoma, relatorio-feature-autonoma, status-autonomia
- Sha rejeitado: 1ef304569e8f64a028ebac3402fbff85314c34650ccee17e48e86dd3849102c5

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-11-24T22:21:15-0300
- Produzido: 16 tasks (ORACULO; fase 1: 02-07 + QA 08; fase 2: 09-14 + QA 15; REVIEW 16); G1 harness, G2 scripts, G3 emit/docs; contrato PASS
- Itens aprovados: nomes com preposição mantidos: quadro-de-trabalho, mover-item-do-quadro, seguir-roteiros-do-<agente>
- Aprovação: "ok"
- Sha: 372eddfabdbe7585f66d8aecb3101e301493f30d46f4fa3b47b302e393982158
- Próxima: E5 — abrir a feature (depois do fechamento da iter30)

### E5 — Abertura · CONCLUÍDA 2026-11-24T22:23:17-0300
- Produzido: plano de abertura (abre depois do fechamento da iter30)
- Aprovação: "ok"
- Sha: 0af28c5b525d9c7bff2b7b6c5654d49dcbb71d46fb8d457ce5f728108b1448b1
- Próxima: abrir depois da iter30 → oráculo por agente separado

### Abertura · 2026-11-26T21:42:34-0300
- Campanha: campanhas/iter31
- Tasks: 16 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
