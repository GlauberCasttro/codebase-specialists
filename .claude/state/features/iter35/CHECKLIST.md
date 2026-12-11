# CHECKLIST — criação da feature iter35

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "abre a feature da árvore: árvore canônica do alvo (B-123 + B-112, D-92) — qualquer coisa além disso é lixo"

- [x] **E0 — Pré-condição** · OK 2026-12-09T23:06:44-0300
- [x] **E1 — Analisar a demanda** · OK 2026-12-09T23:07:44-0300 · sha b7971ede2f6d
- [x] **E2 — Investigação medida** · OK 2026-12-09T23:10:35-0300 · sha 059f16ec694f
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-12-09T23:19:11-0300 · sha 75bddbfc4f70
- [x] **E4 — Tasks (Bloco B)** · OK 2026-12-09T23:25:03-0300 · sha 3036d8234849
- [x] **E5 — Abertura** · OK 2026-12-10T18:18:33-0300 · sha 605da16c35c0
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-12-10T21:39:15-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-12-09T23:06:44-0300
- Demanda: "abre a feature da árvore: árvore canônica do alvo (B-123 + B-112, D-92) — qualquer coisa além disso é lixo"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-09T23:07:44-0300
- Produzido: problema enunciado; FEATURE-ID iter35
- Itens aprovados: 1: rastro da fábrica num workspace fora do alvo, veredito curto em projeto/aprovacoes/; 2: upgrade move o rastro, remove do alvo e nunca recria; 3: fonte/ sai (D-91 item 3), oráculos antigos por mudança oficial
- Aprovação: "ok"
- Sha: b7971ede2f6d3d76eb3cd1d5cb53f0cd0ae3524d701c99928a49a817ece1820e
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-09T23:10:35-0300
- Produzido: investigação medida: 23 zonas fora da árvore (16 fábrica, 4 runtime, 1 Codex, 2 alheias) + LEIA-ME; F1–F10
- Medido: 20 zonas do mapa fora da árvore; 191 chamadas ao resolvedor + 66 sp_path; TestFonteUnica 6 testes; testes do produto: regeneracao 19, temporario 15, copias 5; 9 oráculos antigos
- Aprovação: "ok"
- Sha: 059f16ec694fbc0226269e2d57f7907287a8b3085da5c18f54c7e2ae31ee407e
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-09T23:19:11-0300
- Produzido: FEATURE.md com 8 CAs, contrato PASS
- Aprovação: "ok"
- Sha: 75bddbfc4f709a4be469e982d7f2c8e9af4a49ac6d3194f2dfe258a2372d1a6c
- Próxima: E4 — decompor em tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-09T23:25:03-0300
- Produzido: 12 tasks (1 oráculo, 9 correções em G1/G2/G3, QA, review); Escopo de escrita + 5 caminhos
- Aprovação: "ok"
- Sha: 3036d82348498073bcb026326ace6299b104f9419740ad9d62046b626f65abf4
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-10T18:18:33-0300
- Produzido: plano de abertura (abrir depois do fechamento da iter34)
- Aprovação: "ok na E5"
- Sha: 605da16c35c057d5fbb0436f7bbdda17c4ca3fffa0293022bc0d658affc116aa
- Próxima: abrir após o fechamento da iter34; oráculo por agente separado

### Abertura · 2026-12-10T21:39:15-0300
- Campanha: campanhas/iter35
- Tasks: 12 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
