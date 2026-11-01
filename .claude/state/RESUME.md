<!-- resume-stamp
FEATURES: iter29
BRANCH: release/desenv-mac
HEAD: 1dcd789
PRODUTO: 3fcdf016c97ac92b488df42df17d5943026aea71
ESTADO: 23c42604e8de3d3e7b02ae6a673a92bd96a41489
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
- Autorizado: iter29 (0.17.0; B-50 + B-81(a) + B-48) em MODO AUTÔNOMO ("automomo", founder, 2026-10-30), depois de E1–E5
  "ok" e da aprovação da campanha pelo founder no script local ("aprovado", 2026-10-30). O tech-lead executa as tasks
  até o gate `aceite_humano`, parando só em gates humanos, IMPASSE ou decisão de desenho fora das tasks.
- NÃO autorizado: portar/commitar produto antes do aceite do founder; push (11+ commits à frente do `origin`); publicar o
  pacote (B-08); B-81(b), B-80, B-76 e stacks além de .NET; mudar o oráculo congelado (`497b1ef2b8ec`) fora de mudança
  oficial decidida pelo founder; rodar o portão dentro de subagente (B-70); editar `.claude/CLAUDE.md` direto; arquivo
  fora dos Arquivos permitidos; rodar o script de aprovação ou pedir a senha.
- Aguardando decisão: — (candidatos ao BACKLOG, para o fechamento: `cs-state autonomy start` da árvore sai "inexistente";
  teste inexistente em formato válido num alvo Python conta como vermelho; erro de build/coleta conta como execução;
  MENOR das revisões nos Handoffs).

## Onde paramos
- iter29 5/9 DONE/PASS: 01 oráculo (62 testes, congelado), 02 sessão, 03 lições, 04 consolidate, 05 teste no DoR (3 ciclos:
  2 CHANGES_REQUESTED com decisão técnica do tech-lead em `local/tech-lead/iter29/05-TASK-TESTE-DOR/findings-ciclo*.md`).
  Campanha na etapa `correcao` (intake → plano registrados na ABERTURA — B-17 aplicado).
- 06 textos IN_PROGRESS: executor DONE, revisor sonnet APPROVED com 1 MENOR a corrigir antes de marcar — `docs/02-harness.md:341`
  o parágrafo "Formatos do test-id" está no MEIO da tabela de DoR (entre as linhas 339 e 342) e quebra o Markdown; mover
  para depois da linha `story_dod`. Régua completa da cópia rodando (`local/tech-lead/iter29/regua-06/`).
- Oráculo iter29 na cópia: 56/62 (faltam CA-08 — feito pela 06, a medir — e CA-09 da 07).

## Próximos passos
1. Ler `local/tech-lead/iter29/regua-06/{suites,iter29,d35}.txt`; despachar o ajuste do `docs/02` (executor novo, só esse
   arquivo, na cópia); conferir; Handoff e `python3 .claude/tools/feature.py task marcar iter29 06-TASK-TEXTOS --status DONE --gate PASS --nota "…"`.
2. 07-TASK-VERSAO (VERSION 0.17.0, migração harness + emit, docs/09, teste de upgrade) → revisão → régua.
3. 08-TASK-QA: portão sob o tech-lead (`caffeinate -i bash .claude/tools/portao.sh iter29 --lista <arquivos> --oraculo campanhas/iter29/oraculo:test_iter29 …`), depois 09-TASK-REVIEW e o pacote de aceite ao founder.

## Estado do ambiente
- Git: `release/desenv-mac` @ 1dcd789 (+ commit de estado deste save). Fora dos commits: `campanhas/iter29/` (oráculo e
  ledger local), a linha da iter29 em `campanhas/README.md` e `.vscode/` (não é do harness). Produto vivo intacto: todo o
  produto está na cópia `local/work/iter29/codebase-specialists`.
- local/: `local/tech-lead/iter29/` (fichas, diffs, réguas, findings, `agentes.txt` com os ids para custo),
  `local/criar-iter29/` (E1/E2/E5 e as provas), cópias antigas iter27/iter28 apagáveis quando o founder quiser.
- Custo medido até aqui (`custo.py resumo`): opus 7 despachos/253 turnos, sonnet 8/110, NOT_RUN 0.

## Ponteiros
- features/iter29/ (FEATURE, TASKS com Handoffs, HISTORICO) · DECISIONS D-58, D-59 · campanhas/iter29/oraculo ·
  local/tech-lead/iter29/ · archive/iter28/iter28.md
