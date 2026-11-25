# CHECKLIST — criação da feature iter30

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "B-54 + B-53"

- [x] **E0 — Pré-condição** · OK 2026-11-24T20:47:05-0300
- [x] **E1 — Analisar a demanda** · OK 2026-11-24T20:48:13-0300 · sha 69b2fb0d1b0c
- [x] **E2 — Investigação medida** · OK 2026-11-24T20:51:16-0300 · sha 2d7661f13e45
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-11-24T20:52:59-0300 · sha 7c400fb26282
- [x] **E4 — Tasks (Bloco B)** · OK 2026-11-24T20:56:43-0300 · sha 92720c5007c0
- [x] **E5 — Abertura** · OK 2026-11-24T20:57:16-0300 · sha 206b97dbe40d
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-11-24T20:57:19-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-11-24T20:47:05-0300
- Demanda: "B-54 + B-53"
- Próxima: E1 — Analisar a demanda

### E1 — Analisar a demanda · CONCLUÍDA 2026-11-24T20:48:13-0300
- Produzido: problema enunciado; FEATURE-ID iter30
- Itens aprovados: 1: config-env e GIT_CONFIG_* cobrem a mesma família de chaves perigosas (core.hooksPath e remote.*.url); 2: recusa para qualquer ator, na git_problem (a confirmar na E2); 3: mesmo veredito nas 4 combinações raiz×caminho lexical/real
- Aprovação: "ok"
- Sha: 69b2fb0d1b0c86347ad372f0c3827f842e9efed9247ed5ae385e82d7bb4e17a8
- Próxima: E2 — investigação medida

### E2 — REJEITADA 2026-11-24T20:50:49-0300 · motivo: retirada pelo autor antes de apresentar: âncoras de linha F2 (359-362) e F4 (104) corrigidas
- Sha rejeitado: c9a51a705138c57e809a0f6cc8b8c1a59cab935f248412a7b3e1992f4bcc095c

### E2 — Investigação medida · CONCLUÍDA 2026-11-24T20:51:16-0300
- Produzido: investigação medida: B-54 9/15 passagens indevidas + 1 motivo errado; B-53 3/12 recusas indevidas; F1–F7 + F8/F9 descartados; exec-config (fsmonitor/pager) excluído → B-97
- Medido: B-54: 9 passam indevidamente de 15 (4 portas provadas no git 2.54); B-53: 3 de 12 recusados indevidamente, 6/6 recusas para fora corretas
- Aprovação: "ok"
- Sha: 2d7661f13e45f4710499f2f518ee2e3f0096f2a1bbb99fbd6d2e031b17ff4a6a
- Próxima: E3 — FEATURE.md

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-11-24T20:52:59-0300
- Produzido: FEATURE.md com CA-01..CA-08; contrato PASS
- Itens aprovados: 1: CA-03 recusa por variável (GIT_CONFIG_PARAMETERS/GLOBAL/SYSTEM/GIT_CONFIG), sem ler arquivo; 2: GIT_CONFIG_* perigoso recusado em qualquer subcomando, inclusive status; 3: fixture.py fora do escopo, testes novos montam raiz lexical própria
- Aprovação: "ok"
- Sha: 7c400fb26282f953c78b2cf2f4592f5c0e868658a57557f2d868ec7065fac6cd
- Próxima: E4 — decompor em tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-11-24T20:56:43-0300
- Produzido: 6 tasks (ORACULO, G1 git-config, G2 symlink, G3 versão, QA, REVIEW); contrato completo PASS; sonda OK
- Itens aprovados: 1: G2 só hcore.py, parar e devolver se precisar de guard.py; 2: oráculo cria o próprio symlink (portável); 3: revisão com ≥3 portas e ≥3 escritas para fora extras; 4: nenhuma task baixa
- Aprovação: "ok"
- Sha: 92720c5007c07bf6f0c3a7d9571cf4229fff1c9cd58a6a167d2c32808c636c8f
- Próxima: E5 — abrir a feature

### E5 — Abertura · CONCLUÍDA 2026-11-24T20:57:16-0300
- Produzido: plano de abertura
- Aprovação: "ok"
- Sha: 206b97dbe40dccd90533bdf1d49a363e1754eaafdc2cfa2e10af23fb6bef7b03
- Próxima: oráculo por agente separado

### Abertura · 2026-11-24T20:57:19-0300
- Campanha: campanhas/iter30
- Tasks: 6 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
