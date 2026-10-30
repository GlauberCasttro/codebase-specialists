<!-- resume-stamp
FEATURES: iter29
BRANCH: release/desenv-mac
HEAD: 3031e73
PRODUTO: 3fcdf016c97ac92b488df42df17d5943026aea71
ESTADO: 341c326f2586ec4796ebeb75194c5da6bc617cb1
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
- Autorizado: iter29 (0.17.0; B-50 + B-81(a) + B-48), escolhida pelo founder ("Sigo com sua recomenacao", 2026-10-29)
  e aberta com E1–E5 aprovadas ("ok") em 2026-10-30. Em curso: 01-TASK-ORACULO pelo oraculista (agente separado, /rh,
  opus), escrevendo só em `campanhas/iter29/oraculo/`.
- NÃO autorizado: corrigir produto antes da aprovação do founder na campanha (`ac.py check intake.3`); rodar o script
  de aprovação ou pedir a senha; push (11+ commits à frente do `origin`); publicar o pacote (B-08); B-81(b), B-80, B-76
  e outras stacks no runner (fora da iter29); editar `.claude/CLAUDE.md` direto; rodar o portão dentro de subagente.
- Aguardando decisão: — (o modo do /tech-lead — autônomo ou iterativo — será perguntado depois da aprovação).

## Onde paramos
- iter29 aberta 0/9 tasks; campanha `campanhas/iter29/` na etapa intake. D-58 (escolha + E1) e D-59 (desenho da E3) no
  DECISIONS; B-50, B-48 e B-81(a) "em feature iter29" no BACKLOG.
- Oraculista despachado em 2026-10-30 (ficha `local/tech-lead/iter29/ficha-oraculista.txt`).

## Próximos passos
1. Conferir o retorno do oraculista (snapshot: só os 3 arquivos), reproduzir o base.txt nos 2 Pythons e congelar:
   `python3 .claude/tools/ac/ac.py --work campanhas/iter29 oracle freeze --file campanhas/iter29/oraculo/ESPEC.md --file campanhas/iter29/oraculo/test_iter29.py --file campanhas/iter29/oraculo/base.txt`
2. `bash .claude/tools/script-aprovacao.sh iter29` → o founder roda `local/aprovar-iter29.sh` no terminal dele.
3. Registrar intake → plano na campanha (B-17) e `/tech-lead` (pergunta o modo).

## Estado do ambiente
- Git: `release/desenv-mac` @ 3031e73. Fora dos commits: estado da iter29 (features/iter29, DECISIONS, BACKLOG,
  WORKFLOW, features.json, campanhas/README, campanhas/iter29) e `.vscode/` (não é do harness).
- local/: `local/criar-iter29/` (E1, E2, E5 e as 5 provas), `local/tech-lead/iter29/`; cópias antigas iter27/iter28
  apagáveis quando o founder quiser.

## Ponteiros
- features/iter29/ (FEATURE, TASKS, CHECKLIST, propostas) · DECISIONS D-58, D-59 · archive/iter28/iter28.md
