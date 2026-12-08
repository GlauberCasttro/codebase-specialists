<!-- resume-stamp
FEATURES: iter33
BRANCH: release/desenv-mac
HEAD: 2a83843
PRODUTO: 74f0267c5e3747a8b312cf952f7b7825891cc317
ESTADO: c2e3651f2705f4c025a9c4bd8589cf71802d5ad1
GATE: PENDENTE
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
- Autorizado: feature iter33 (B-111) aberta (E1–E5 "ok", 2026-12-07); oráculo congelado (c28ae13f5a0d) e campanha
  aprovada pelo founder no terminal ("aprovado"; `ac.py check intake.3` ok). Execução das tasks 02–06 pelo /tech-lead.
- NÃO autorizado: executar sem o founder escolher o modo (autônomo/iterativo — pergunta feita, sem resposta);
  mexer no patch da sessão do alvo em `dist/.../probes/exam.py` antes de ela terminar o exame (D-91); B-112
  (`.swarm/fonte/`, emenda da D-66) antes de fechar a iter33; `push`; commit de produto fora do /fechar-feature.
- Aguardando decisão: modo de execução do /tech-lead (recomendado: autônomo).

## Onde paramos
- iter33 aberta, 0/6 no INDEX: a 01-TASK-ORACULO está feita (oraculista opus, 21 turnos, custo registrado; 8 falhas
  no HEAD em CA-01/02/03/05; CA-04 verde no HEAD como controle) mas AINDA NÃO marcada DONE (Handoff a preencher).
- D-89, D-90, D-91 e B-112 registrados.

## Próximos passos
1. `/tech-lead` → responder o modo → Handoff da 01 e `feature.py task marcar iter33 01-TASK-ORACULO --status DONE --gate PASS`.
2. `bash .claude/tools/copia.sh iter33` → ciclo A–F da 02-TASK-CRITERIO-HISTORICO.

## Estado do ambiente
- Patch da sessão do alvo em `dist/codebase-specialists/scripts/probes/exam.py` (mantido por D-91; desfazer depois
  do exame dela ou sobrescrever no /package da iter33). Rascunhos e cópia do patch em `local/criar-iter33/`.
- Fora do estado, não commitados: `campanhas/iter33/`, `campanhas/README.md` (entram no commit da feature).
- Worktrees `local/tech-lead/iter31/medicao-wt*` seguem em disco.

## Ponteiros
- archive/iter31/iter31.md · LAST_DELIVERY.md · DECISIONS D-76..D-88 · BACKLOG B-104, B-106, B-110 ·
  local/fechar-iter31/ · local/tech-lead/iter31/
