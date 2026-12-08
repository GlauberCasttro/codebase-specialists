# CHECKLIST — criação da feature iter33

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "B-111: sondas history impossíveis quando .swarm/ aparece no histórico do alvo — A, B e C"

- [x] **E0 — Pré-condição** · OK 2026-12-07T16:55:35-0300
- [x] **E1 — Analisar a demanda** · OK 2026-12-07T16:56:02-0300 · sha 57242700617f
- [x] **E2 — Investigação medida** · OK 2026-12-07T16:58:47-0300 · sha 3c9dd6e9feaf
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-12-07T16:59:43-0300 · sha b816c3f72b1b
- [x] **E4 — Tasks (Bloco B)** · OK 2026-12-07T17:07:27-0300 · sha bf179717d6f9
- [x] **E5 — Abertura** · OK 2026-12-07T20:18:12-0300 · sha b863ced36e3b
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-12-07T20:18:12-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-12-07T16:55:35-0300
- Demanda: "B-111: sondas history impossíveis quando .swarm/ aparece no histórico do alvo — A, B e C"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-07T16:56:02-0300
- Produzido: problema enunciado; FEATURE-ID iter33
- Itens aprovados: P1: lista de arquivos fail-closed (C); P2: repor total com outros tipos e gravar motivo (A)
- Aprovação: "ok"
- Sha: 57242700617f39d9111bec1bef0abc36149fc0f0885cc21aec51084fa12dea67
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-07T16:58:47-0300
- Produzido: investigação: F1–F8, 25 ocorrências classificadas
- Medido: 25 ocorr. (6 muda, 17 não muda, 2 congelado); filter-branch descartado (muda sha); C = lista do layout desta skill via nomes.json5
- Itens aprovados: C ajustada: recusa só caminhos do layout desta skill (legado+zonas), F6 descarta reescrita
- Aprovação: "ok"
- Sha: 3c9dd6e9feafaa487babef00b1d2b52cf7fc7c097ed89d72a8d0821fc5b3ea23
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-07T16:59:43-0300
- Produzido: FEATURE.md: 5 CAs, escopo 4 arquivos
- Aprovação: "ok"
- Sha: b816c3f72b1b2762fb04f77c3d4cd27f5fe850cbbc82bd2115bbeca7498cba8d
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-07T17:07:27-0300
- Produzido: 6 tasks, 5/5 CAs cobertos, G1 serial
- Aprovação: "ok"
- Sha: bf179717d6f9204260248a42d749f7de2a124a4aad33ad1d678f7decc90ef403
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-07T20:18:12-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: b863ced36e3bcd34fe0dd138b1539266a8726e1f5ca85f7d9210d2c17b9af956
- Próxima: oráculo por agente separado

### Abertura · 2026-12-07T20:18:12-0300
- Campanha: campanhas/iter33
- Tasks: 6 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
