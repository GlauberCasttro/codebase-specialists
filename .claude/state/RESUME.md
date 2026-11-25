<!-- resume-stamp
FEATURES: iter30
BRANCH: release/desenv-mac
HEAD: 8fcc3d2
PRODUTO: b33ac8d3ad23d8a6b85d6ce1eb4d36947baa764f
ESTADO: dda16d7954d712696fde46be23afc0f88bd37d67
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
- Autorizado: iter30 (0.18.0; B-54 + B-53) em **MODO AUTÔNOMO** ("aprovado, autônomo", founder, 2026-11-24, depois de
  rodar `local/aprovar-iter30.sh` com a senha; `ac.py check intake.3` ok). Vai até o fechamento passando pelos gates.
  iter31 (0.19.0): criação E1–E5 aprovadas por "ok" literal; abrir quando a iter30 fechar.
- NÃO autorizado: `push` (19+ commits à frente do `origin`); publicar o pacote (B-08); `/install`/`/package` por conta
  própria; abrir a iter31 antes de fechar a iter30; mexer em `fixture.py`; arquivo fora dos Arquivos permitidos; editar
  `.claude/CLAUDE.md` direto; rodar script de aprovação ou pedir a senha; apagar `local/work/iter30`.
- Aguardando decisão: —

## Onde paramos
- iter29 ENTREGUE (0.17.0, `6ebc4d7`); skill instalada nesta máquina = 0.17.0 (`/install` 2026-11-24, origem 8fcc3d2).
- **iter30 2/6**: 01 ORÁCULO DONE (congelado `202ec9af376b`, 18 D FAIL / 17 R ok no HEAD); 03 SYMLINK DONE/PASS
  (revisor opus APPROVED, 2 MENOR → B-103). 02 GIT-CONFIG IN_PROGRESS: ciclo 1 passou o oráculo, mas a sonda do
  tech-lead achou 6 portas abertas (`set -a`, `declare/typeset -x`, `export NOME` depois de atribuir, `env -u` que
  esconde o programa) → **ciclo 2 em opus despachado** (sonda em `local/tech-lead/iter30/02-TASK-GIT-CONFIG/`). Régua da
  cópia com G1+G2: harness 545 OK nos 2 Pythons; oráculo 32/35 (só CA-08 = task 04).
- **iter31** (frente português + harness organizado, prioridade máxima D-66): inventário de 6 exploradores em
  `.claude/state/frentes/frente-portugues/` (árvore em `00-ARVORE-DO-ALVO.md`); E1–E5 aprovadas; 16 tasks, 17 CAs.
  Decisões D-64..D-70; BACKLOG B-97..B-103.

## Próximos passos
1. Ciclo 2 da 02 voltar → conferir escopo (`tech_lead.py snap --comparar local/tech-lead/iter30/02-TASK-GIT-CONFIG/antes-c2.json
   --dir local/work/iter30/codebase-specialists`), rodar a sonda das portas e a régua da cópia nos 2 Pythons → revisor
   isolado opus (`references/revisor-prompt.md`) → Handoff → `feature.py task marcar iter30 02-TASK-GIT-CONFIG`.
2. 04-TASK-VERSAO (0.18.0) → 05 QA (portão sob o tech-lead, caffeinate) → 06 REVIEW → `/fechar-feature`.
3. **iter31 com E1–E5 APROVADAS** (D-66..D-70; B-100+B-99+B-98+B-97+B-101+B-103; 16 tasks, 17 CAs, 0.19.0;
   documentação em `.claude/state/frentes/frente-portugues/`, árvore em `00-ARVORE-DO-ALVO.md`). Falta só o
   `python3 .claude/tools/feature.py criar abrir iter31`, que hoje recusa por colisão de escopo com a iter30 (esperado):
   rodar logo depois do `/fechar-feature` da iter30. Em seguida: oráculo por agente separado → freeze → script de
   aprovação (founder, senha) → fase 1.

## Estado do ambiente
- Git: `release/desenv-mac` @ 8fcc3d2 (+ o commit de estado deste save). Fora do commit do save: `.vscode/` (do VS
  Code), `campanhas/iter30/` e a linha da iter30 em `campanhas/README.md` (são da campanha; entram com a feature).
- Cópia de trabalho da iter30: `local/work/iter30/codebase-specialists` (G1 `bashscan.py` + `test_iter30_git.py` em
  ciclo 2; G2 `hcore.py` + `test_iter30_symlink.py` aprovados). Evidências em `local/tech-lead/iter30/`.
- Custo iter30 até aqui (`custo.py resumo --feature iter30`): opus 2 despachos/42 turnos, sonnet 2/18, NOT_RUN 0 (os
  exploradores do inventário da iter31 não foram registrados por feature).
- A extensão C# do VS Code faz restore em `evals/fixtures/py-billing/repo/tests/fixtures/legacy-dotnet/obj/` (ignorado
  pelo git; o guard de privacidade acusa 22 achados ali — B-95). Apagar a pasta é seguro.
- local/: `local/tech-lead/iter29/` (réguas, fichas, matriz, D-35, mudança oficial), `local/fechar-iter29/` (notas,
  relatório, frentes, mensagens), `local/portao-iter29/` (portão VERDE + cópia testada), `local/work/iter29/` (cópia de
  trabalho). Tudo apagável quando o founder quiser.
- Custo medido da iter29 (`custo.py resumo --feature iter29`): opus 8 despachos/290 turnos, sonnet 12/137, NOT_RUN 0.

## Ponteiros
- features/iter30/ (FEATURE, TASKS com Handoffs) · features/iter31/ (FEATURE com a árvore, 16 TASKS, CHECKLIST) ·
  frentes/frente-portugues/ · DECISIONS D-64..D-70 · BACKLOG B-97..B-103 · campanhas/iter30/oraculo ·
  local/tech-lead/iter30/ · local/criar-iter30/, local/criar-iter31/ (propostas e gerador das tasks)
