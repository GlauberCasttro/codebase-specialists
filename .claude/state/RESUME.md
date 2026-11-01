<!-- resume-stamp
FEATURES: iter29
BRANCH: release/desenv-mac
HEAD: af7a657
PRODUTO: 3fcdf016c97ac92b488df42df17d5943026aea71
ESTADO: 33352e26f7c656f3cf5e168219fcfae993bb35fb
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
  "ok" e da aprovação da campanha pelo founder no script local ("aprovado", 2026-10-30). Mudança de plano autorizada:
  `scripts/upgrade/tests/test_iter28_upgrade.py` na task 07 ("Autorizar", 2026-11-01, D-60).
- NÃO autorizado: portar/commitar produto antes do aceite do founder; push (12+ commits à frente do `origin`); publicar o
  pacote (B-08); B-81(b), B-80, B-76 e stacks além de .NET; mudar o oráculo congelado (`497b1ef2b8ec`) fora de mudança
  oficial; rodar o portão dentro de subagente (B-70); editar `.claude/CLAUDE.md` direto; outro arquivo fora dos
  permitidos (cada um pede o founder, como na D-60); rodar o script de aprovação ou pedir a senha.
- Aguardando decisão: — (candidatos ao BACKLOG, para o fechamento: `cs-state autonomy start` da árvore sai "inexistente";
  teste inexistente em formato válido num alvo Python conta como vermelho; erro de build/coleta conta como execução; o
  padrão "teste de versão relativo à VERSION atual" quebra na próxima versão; MENOR das revisões nos Handoffs).

## Onde paramos
- iter29 6/9 DONE/PASS (01 oráculo, 02 sessão, 03 lições, 04 consolidate, 05 teste no DoR em 3 ciclos, 06 textos com ajuste
  do docs/02). Campanha na etapa `correcao` (intake → plano registrados na abertura — B-17).
- 07 versão IN_PROGRESS: executor DONE + ajuste dos testes de versão (D-60); revisor sonnet APPROVED sem findings; oráculo
  iter29 62/62 nos 2 Pythons (relato do executor); régua completa rodando (`local/tech-lead/iter29/regua-07/`).

## Próximos passos
1. Ler `local/tech-lead/iter29/regua-07/{suites,iter29,d35}.txt`; Handoff da 07 e
   `python3 .claude/tools/feature.py task marcar iter29 07-TASK-VERSAO --status DONE --gate PASS --nota "…"`.
2. 08-TASK-QA: lista = Arquivos permitidos das CORRECAO que mudaram (26 caminhos); portão sob o tech-lead em background:
   `caffeinate -i bash .claude/tools/portao.sh iter29 --lista local/tech-lead/iter29/08-TASK-QA/lista.txt --oraculo campanhas/iter29/oraculo:test_iter29 --oraculo campanhas/iter13/oraculo:test_menores --oraculo campanhas/iter16/oraculo:test_uso_real --oraculo campanhas/iterNN/oraculo:test_iterNN …` (iter18..iter28); D-35 de iter10/iter15; QA sonnet isolada.
3. 09-TASK-REVIEW (opus, instância nova) → pacote de aceite ao founder → `/fechar-feature`.

## Estado do ambiente
- Git: `release/desenv-mac` @ af7a657 (+ commit de estado deste save). Fora dos commits: `campanhas/iter29/` (oráculo e
  ledger local), a linha da iter29 em `campanhas/README.md` e `.vscode/` (não é do harness). Produto vivo intacto: todo o
  produto está na cópia `local/work/iter29/codebase-specialists`.
- local/: `local/tech-lead/iter29/` (fichas, diffs, réguas, findings, `agentes.txt`, `escopo-d60.py`),
  `local/criar-iter29/`; cópias antigas iter27/iter28 apagáveis quando o founder quiser.
- Custo medido (`custo.py resumo`): opus 7 despachos/253 turnos, sonnet 12/137, NOT_RUN 0.

## Ponteiros
- features/iter29/ (FEATURE, TASKS com Handoffs, HISTORICO) · DECISIONS D-58..D-60 · campanhas/iter29/oraculo ·
  local/tech-lead/iter29/ · archive/iter28/iter28.md
