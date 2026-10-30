# CHECKLIST — criação da feature iter29

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "Sigo com sua recomendação: B-50 (perda de dados) + B-81(a) (consolidate no modo árvore) + B-48 (falso verde do teste .NET no DoR)"

- [x] **E0 — Pré-condição** · OK 2026-10-29T23:01:00-0300
- [x] **E1 — Analisar a demanda** · OK 2026-10-29T23:02:49-0300 · sha caa6cc50810b
- [x] **E2 — Investigação medida** · OK 2026-10-29T23:12:57-0300 · sha d1fba3d8fe09
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-10-29T23:18:21-0300 · sha 0d0d5788fa27
- [x] **E4 — Tasks (Bloco B)** · OK 2026-10-30T13:05:28-0300 · sha 8b90e8b1c434
- [x] **E5 — Abertura** · OK 2026-10-30T13:06:48-0300 · sha 89e7f709df7f
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-10-30T13:06:51-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-10-29T23:01:00-0300
- Demanda: "Sigo com sua recomendação: B-50 (perda de dados) + B-81(a) (consolidate no modo árvore) + B-48 (falso verde do teste .NET no DoR)"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-10-29T23:02:49-0300
- Produzido: problema enunciado; FEATURE-ID iter29
- Itens aprovados: 1: lições ilegíveis ⇒ recusa exit 1 sem escrever; 2: 127/runner inexistente nunca vermelho + dotnet test --filter em alvo .sln/.csproj + textos com o formato; 3: did/next/blocked/decision no carimbo da sessão da árvore, mostrados no load
- Aprovação: "ok"
- Sha: caa6cc50810b6eddc44e72126d4c7516efa3c33cc4847b1208daed24e62bcb6b
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-10-29T23:12:57-0300
- Produzido: investigação medida: F1–F11 (F12 descartado), 5 provas reproduzíveis
- Medido: sessão 5 pontos (muda 3); lições 7+3 escritas (muda 10); consolidate 3 leitores (muda 3); teste no DoR 7 pontos (muda 5); textos test-id 4 (muda 4); provas: 4 marcas perdidas, 5→1 lições, consolidate 0/0/0, BUG inventado BRIEFED
- Aprovação: "ok"
- Sha: d1fba3d8fe09f2d84077a940be4109aea31a80a2255975a8cb4c8c7f62124388
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-10-29T23:18:21-0300
- Produzido: FEATURE.md: 9 CAs, 5 RNFs, escopo 23 caminhos, versão 0.17.0
- Aprovação: "ok"
- Sha: 0d0d5788fa27620290859e92c895a9c8548bc441be95285d2b10a6eeaf94f6a4
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-10-30T13:05:28-0300
- Produzido: 9 tasks (1 ORACULO, 6 CORRECAO em G1..G3, QA, REVIEW); contrato completo PASS; sonda OK
- Aprovação: "ok"
- Sha: 8b90e8b1c434e4353a9e77c0bc553d5ece68ff9d94f49be9930d5cdd822a530c
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-10-30T13:06:48-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: 89e7f709df7f27e4b4a628e3c38b0ccf2a460ef70423754e536f7ea097fd67d5
- Próxima: oráculo por agente separado

### Abertura · 2026-10-30T13:06:51-0300
- Campanha: campanhas/iter29
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
