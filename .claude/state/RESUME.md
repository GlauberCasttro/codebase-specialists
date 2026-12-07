<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: 307fb19
PRODUTO: 74f0267c5e3747a8b312cf952f7b7825891cc317
ESTADO: 38c947c60da4ef8f0c9488fffc5bb20a5333ad17
GATE: —
-->

<!-- carimbo:inicio (gerado por tools/carimbo.sh --write; não edite à mão) -->
```
carimbo: 2026-10-06 16:17 -03 · branch master · HEAD 4dd7cf2 harness: /install instala o pacote dist validado (iter17)
skill: codebase-specialists · VERSION viva 0.9.0 (HEAD: 0.9.0) · último commit da skill: 4dd7cf2 2026-10-06 harness: /install instala o pacote dist validado (iter17)
campanhas ativas: nenhuma
arquivos sujos da skill: 4
  (lista: git status --porcelain)
```
<!-- carimbo:fim -->

# RESUME — codebase-specialists (desenvolvimento)

## Escopo autorizado e limites
- Autorizado: criar a feature iter33 (B-111: sondas `history` impossíveis quando `.swarm/` aparece no histórico do
  alvo), correções A, B e C — founder 2026-12-07: "ok, abre a feature com A, B e C". E1–E4 aprovadas ("ok").
- NÃO autorizado: abrir (E5) sem o "ok" do founder; mexer em `dist/` (inclusive desfazer o patch de terceiros em
  `dist/codebase-specialists/scripts/probes/exam.py`) sem pedido; `push`; rodar script de aprovação ou pedir senha;
  código de produto antes do oráculo congelado e aprovado.
- Aguardando decisão: (1) "ok" da E5 (proposta em `features/iter33/propostas/E5.md`); (2) desfazer ou não o patch
  em `dist/` (furo de isolamento: não cobre o layout legado `.swarm/probes`, `facts`, `team.json5`, `cards`).

## Onde paramos
- Criação da iter33 na E5: E1–E4 aprovadas (FEATURE.md com 5 CAs, 6 tasks, G1 serial); E5 proposta, sem aprovação.
- B-111 registrado no BACKLOG (P0). Estado IDLE (0/2 ativas).

## Próximos passos
1. Founder diz "ok" à E5 ⇒ `python3 .claude/tools/feature.py criar aprovar iter33 --etapa E5 --sha b863ced36e3bcd34fe0dd138b1539266a8726e1f5ca85f7d9210d2c17b9af956 --palavra "<fala>" --produzido "plano de abertura" --proxima "oráculo por agente separado"` e `feature.py criar abrir iter33 --json`.
2. Depois: DECISIONS (C pela lista do layout desta skill, F6/F7), BACKLOG B-111 "em feature iter33", oráculo 01 por
   agente separado (/rh oraculista) → oracle freeze → `script-aprovacao.sh iter33`.

## Estado do ambiente
- Patch de TERCEIROS em `dist/codebase-specialists/scripts/probes/exam.py` (versão rápida da correção C, só nomes
  de zona), ativo na skill instalada; intacto, fora do commit.
- Rascunhos da criação em `local/criar-iter33/`. Worktrees `local/tech-lead/iter31/medicao-wt*` seguem em disco.

## Ponteiros
- archive/iter31/iter31.md · LAST_DELIVERY.md · DECISIONS D-76..D-88 · BACKLOG B-104, B-106, B-110 ·
  local/fechar-iter31/ · local/tech-lead/iter31/
