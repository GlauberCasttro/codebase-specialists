# CHECKLIST — criação da feature iter37

<!-- gerado por .claude/tools/feature.py a partir de eventos.jsonl; não edite à mão (o hook nega; `feature.py checklist` detecta adulteração) -->

Demanda: "ja corrija o mapa do c# pra mim, deveria ser 100% da ligacoes estarem corretas"

- [x] **E0 — Pré-condição** · OK 2026-12-30T10:35:46-0300
- [x] **E1 — Analisar a demanda** · OK 2026-12-30T10:42:11-0300 · sha 227c62d0197c
- [x] **E2 — Investigação medida** · OK 2026-12-30T10:50:05-0300 · sha 595120085f48
- [x] **E3 — FEATURE.md (Bloco A)** · OK 2026-12-30T10:59:32-0300 · sha 49d07390a81e
- [x] **E4 — Tasks (Bloco B)** · OK 2026-12-30T11:09:48-0300 · sha 637c737bd705
- [x] **E5 — Abertura** · OK 2026-12-30T11:10:08-0300 · sha 1e932f9680c3
- [x] **Abertura** (ac.py init, INDEX, HISTORICO, WORKFLOW) · 2026-12-30T11:10:09-0300

## Handoffs
<!-- APPEND-ONLY: uma entrada por decisão; nunca reescrita -->

### E0 — Pré-condição · CONCLUÍDA 2026-12-30T10:35:46-0300
- Demanda: "ja corrija o mapa do c# pra mim, deveria ser 100% da ligacoes estarem corretas"
- Próxima: E1 — Analisar a demanda

### E1 — REJEITADA 2026-12-30T10:39:04-0300 · motivo: retirada pelo tech-lead antes de apresentar ao founder: a pergunta 2 citava 0,2% de erradas no modo texto; medido 2,3% com UTF-16 corrigido
- Sha rejeitado: fbacdc17e2b5d016009f25dbd5450f1e364076d58694ad024698c200d6c2e351

### E1 — Analisar a demanda · CONCLUÍDA 2026-12-30T10:42:11-0300
- Produzido: problema enunciado; FEATURE-ID iter37
- Itens aprovados: 1: compilador do SDK do .NET como fonte; 2: sem SDK, leitura de texto com aviso de mapa parcial; 3: correção do UTF-16 junto
- Aprovação: "ok"
- Sha: 227c62d0197c741d0b6d70a2de34526c4db33ecee624ecc76b1f0ffbba508ab1
- Próxima: E2 — investigação medida, com prova independente do compilador

### E2 — Investigação medida · CONCLUÍDA 2026-12-30T10:50:05-0300
- Produzido: investigação medida; protótipo em local/criar-iter37
- Medido: compilador: 991/991 confirmadas, 0 erradas; sem pacotes 984/991; texto 89% com 0,2% a 2,3% erradas; hoje 72% com 70% erradas
- Itens aprovados: compilador do SDK também com --no-exec
- Aprovação: "ok, pode seguir para a especificação"
- Sha: 595120085f482a8e6adb3662812c79513a44c4dfb9553839831f24de26469391
- Próxima: E3 — FEATURE.md

### E3 — REJEITADA 2026-12-30T10:52:30-0300 · motivo: founder: 'A questao é o scan que faz as ligacoes serem autosufucuiente para qualquer linguegem' — a especificação dependia do SDK do .NET e só cobria C#
- Sha rejeitado: 439987a1ce45b268cb0106a97d50f941b2f8560085ad48ae98ac583b9fac9952

### E3 — FEATURE.md (Bloco A) · CONCLUÍDA 2026-12-30T10:59:32-0300
- Produzido: FEATURE.md com 10 CAs; contrato PASS
- Itens aprovados: scan sem programa externo; motor único; C#, Go, Java, Kotlin, PHP, Ruby, Rust e TypeScript juntas; UTF-16; dúvida não liga e é contada; limite: fora de C#, uso só por membro pode faltar
- Aprovação: "ok"
- Sha: 49d07390a81e942236aafe388f38ecf7b3397d37038f57315494e8d12637d010
- Próxima: E4 — tasks

### E4 — Tasks (Bloco B) · CONCLUÍDA 2026-12-30T11:09:48-0300
- Produzido: 9 tasks (1 ORACULO, 6 CORRECAO em 3 grupos, QA, REVIEW); 10/10 CAs cobertos; contrato completo PASS
- Itens aprovados: 03, 04 e 05 em paralelo depois da 02; duas amostras de 60 por projeto real; custo de ~15 execuções ou mais
- Aprovação: "ok"
- Sha: 637c737bd7053bb61890525b9f88c6e492d22f1449868892539bc8c57f5cc692
- Próxima: E5 — abertura

### E5 — Abertura · CONCLUÍDA 2026-12-30T11:10:08-0300
- Produzido: plano de abertura
- Itens aprovados: abrir a iter37; despachar o oraculista da task 01; congelar e gerar o script de aprovação
- Aprovação: "ok"
- Sha: 1e932f9680c3033f798b9024a28f121daf8bb1d795b758fe899f52c60435747c
- Próxima: oráculo por agente separado

### Abertura · 2026-12-30T11:10:09-0300
- Campanha: campanhas/iter37
- Tasks: 9 · primeira: 01-TASK-ORACULO
- Próxima: oráculo pelo agente separado → oracle freeze → script-aprovacao.sh (founder)
