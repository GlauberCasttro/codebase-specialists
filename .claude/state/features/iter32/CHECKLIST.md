# CHECKLIST — criação da feature iter32

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "pushei, abre a iter32"

- [x] **E0 — Pré-condição** · OK 2026-12-28T21:53:02-0300
- [x] **E1 — Analisar a demanda** · OK 2026-12-28T21:54:17-0300 · sha 447d138bdcbf
- [x] **E2 — Investigação medida** · OK 2026-12-28T21:59:34-0300 · sha 4555e9d17317
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-12-28T22:02:56-0300 · sha c1f7d44712a5
- [x] **E4 — Tasks (Bloco B)** · OK 2026-12-28T22:05:59-0300 · sha 6551e2c2459a
- [x] **E5 — Abertura** · OK 2026-12-28T22:06:42-0300 · sha 0339059a3da5
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-12-28T22:06:47-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-12-28T21:53:02-0300
- Demanda: "pushei, abre a iter32"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-28T21:54:17-0300
- Produzido: problema enunciado (guard deixa passar o que não entende: B-106, B-104, B-107, B-108, B-109); FEATURE-ID iter32
- Itens aprovados: 1: os cinco itens entram juntos; 2: não analisável ⇒ recusa com motivo, lista explícita só para chaves/variáveis de efeito conhecido; 3: B-109 compara sem diferenciar maiúsculas sempre
- Aprovação: "ok"
- Sha: 447d138bdcbf3f364a8a5fb8f67902152d01dc779cf8782e9f9b989eb8449ef3
- Próxima: E2 — investigação medida

### E2 — Investigação medida · CONCLUÍDA 2026-12-28T21:59:34-0300
- Produzido: investigação medida no HEAD 2e98677: 57 formas + 11 controles pelo guard real, 2 atores; achados F1..F11
- Medido: 50/57 formas passam (30 nos 2 atores, 20 só no principal), 7 já recusadas; controles 11/11 recusados; B-107 por leitura (guard.py:333); 0 testes/oráculos cobrem as formas
- Aprovação: "ok"
- Sha: 4555e9d173178c416590c91b6c86dedb9826714a8fe6e31e8f85e44b51f2ddaa
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-28T22:02:56-0300
- Produzido: FEATURE.md: 10 CAs (CA-01..CA-10), escopo de 10 globs, parada 10/10, versão 0.22.0
- Itens aprovados: CA-09: proteção ignora a caixa, permissão (território) exata; Escopo OUT: git chamado por dentro de outro programa
- Aprovação: "ok"
- Sha: c1f7d44712a561e70c92ed829b44911387cb93caba5c64c8519131ba0aa9c0eb
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-28T22:05:59-0300
- Produzido: 9 tasks: oráculo, G1 (02→03→04, bashscan), G2 (05→06, hcore+guard), G3 (07, versão/docs), QA, REVIEW; 14 arquivos de correção
- Aprovação: "ok"
- Sha: 6551e2c2459aa0ba4758a01fc143ae0979055ca16f9cb125c567841c55daffda
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-28T22:06:42-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: 0339059a3da52c4c5b03baa001060fd681ff26135bc6af4d6e89ec17544f1fa6
- Próxima: oráculo por agente separado

### Abertura · 2026-12-28T22:06:47-0300
- Campanha: campanhas/iter32
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
