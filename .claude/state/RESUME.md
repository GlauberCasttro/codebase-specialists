<!-- resume-stamp
FEATURES: iter31
BRANCH: release/desenv-mac
HEAD: 520c8bb
PRODUTO: 5565a028c57742fb9123e930f6b5447228ac08c9
ESTADO: b46e8fa64011b48cce2b024bc60124d85676ce69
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
- Autorizado: iter31 (0.19.0: nomes em português + `.swarm/` em zonas + B-97/B-100/B-101/B-103) em **MODO AUTÔNOMO**
  ("autonomo", founder, 2026-11-26, depois de rodar `local/aprovar-iter31.sh` com a senha: gate stop, oracle:requisito
  e preauth commit registrados). Vai até o aceite passando pelos gates.
- NÃO autorizado: `push`; publicar o pacote; **`/install` antes de a iter31 fechar** (founder 2026-11-26: "quero rodar
  o install de novo depois que essa frente da arquitetura de pastas estiver toda corrigida" — instalar a 0.19.0 de uma
  vez); mudança de oráculo sem mudança oficial vista pelo founder; arquivo fora dos Arquivos permitidos; editar
  `.claude/CLAUDE.md` direto; rodar script de aprovação ou pedir a senha.
- Aguardando decisão (na QA da fase 1, task 08): nomes do 2º nível escolhidos pelo executor da 03 (`triage→triar`,
  `--quick→--rapida`, `--out→--fora`, `--after→--depois`, `--found-by→--achado-por`, `--reopens→--reabre`,
  `--fixes→--corrige`); `cs-autonomo gastar` × `cs-estado autonomia gasto`; valor pt conflitante (`--objective X
  --objetivo Y`) descartado sem aviso (o HEAD avisava) — volta o aviso?; flag repetida `--tarefa X --task Y` (guard lê a
  1ª, parser a última; pré-existente) — vai ao BACKLOG?; mudanças oficiais nos oráculos antigos que travam nomes em
  inglês (iter10/iter28/m5 e os outros do portão).

## Onde paramos
- **iter30 ENTREGUE** (0.18.0, `4a69380` + oráculo iter29 `30ae743`, 2026-11-26). Skill instalada nesta máquina ainda
  = 0.17.0 (por decisão do founder, `/install` só depois da iter31).
- **iter31 fase 1 (nomes em português), 2/16 DONE** (01 oráculo, 02 tabela). A régua completa `regua-fase1-c.txt`
  (2026-11-27 22:13) deu **VERMELHO** nos 2 Pythons: doctests (2/1 falhas), emit (3), upgrade (1). Daí (22:27):
  **04 REJEITADA ciclo 3** (`test_commit_pelo_hook_sem_no_verify`: `_remove` não remove os binários antigos e o
  pre-commit barra o commit de upgrade); **06 REABERTA ciclo 3** (textos emitidos com 2º nível antigo depois da D-74;
  test_iter23/test_iter21 esperam nomes antigos); 05 e 07 em ciclo 2 (mem.py na tabela única; regerar `docs/06`). 03
  segue IN_PROGRESS (aprovada pelo revisor, não marcada). O 03 ciclo 3 foi o último antes de escalar ao founder.
- **Rodada fase1-d despachada** (22:29, 4 executores opus: 04, 05, 06, 07 — `despachos-fase1-d.txt`); o escopo do que
  mudou na cópia está em `escopo-fase1-d.json` (22:40, 23 arquivos). **Sem conferência, revisão nem régua depois
  dela.** Os ciclos de 04 e 06 são o 3º (teto): se falharem de novo, escala ao founder.
- Commit `520c8bb ajustes` (founder, 2026-11-28): estado da iter31 + oráculo `campanhas/iter31/` + `.vscode/`.
  Campanha iter31 no motor: intake, oráculo e base fechados (base 25/82); diagnóstico e plano pendentes.
- Decisões do founder nesta fase: D-73 (termo técnico em inglês; 7 flags), D-74 (regra do 2º nível), D-75
  (`test_iter30_git.py` na 03). iter32 = B-104 + B-106 (guard), depois da iter31.

## Próximos passos
1. Conferir a rodada fase1-d na cópia (`tech_lead.py snap` contra `antes-fase1-d.json`; tocados ⊆ permitidos por
   task) e rodar a régua completa de novo, SEM executor escrevendo: `CS_DEV_SKILL_DIR=$PWD/local/work/iter31/codebase-specialists
   nohup python3 .claude/tools/e2e.py rodar --suites harness,harness-dev,cslib,doctests,emit,facts,interview,memory,panel,probes,sanitize,scan,stage,team,upgrade,verify,evals
   > local/tech-lead/iter31/regua-fase1-d.txt`.
2. Verde ⇒ revisão isolada (`/revisor`) de 04/05/06/07 → `feature.py task marcar` 03, 04, 05, 06, 07 (DONE/PASS com
   Handoff). Vermelho em 04 ou 06 ⇒ teto de 3 ciclos atingido: escalar ao founder com a falha.
3. 08 QA-FASE1: as decisões acima com o founder (mudanças oficiais vendo o diff) → portão com `nohup` → fase 2 (09–14,
   zonas) → 15 → 16 → `/fechar-feature` → `/install` (0.19.0).

## Estado do ambiente
- Git: `release/desenv-mac` @ 520c8bb (worktree limpo). `.vscode/` e `campanhas/iter31/` já entraram no `520c8bb`.
- Cópia de trabalho da iter31: `local/work/iter31/codebase-specialists` (02–07 aplicadas). Evidências, snapshots,
  permitidos/tocados por task e réguas em `local/tech-lead/iter31/`. Rascunho do oráculo em `local/rascunho-iter31/`.
- Custo medido da iter31 até aqui (`custo.py resumo --feature iter31`): opus 11 despachos/316 turnos, sonnet 8/433,
  NOT_RUN 0. Um despacho (03 ciclo 1) foi interrompido pelo limite de 5 h da API e retomado.
- Lições desta sessão: o `e2e.py` mede o projeto vivo, não o cwd — usar `CS_DEV_SKILL_DIR=<cópia>`; régua e
  executores na mesma cópia se contaminam (rodar régua só sem executor escrevendo); máx. 2 agentes por causa do limite.
- A extensão C# do VS Code faz restore em `evals/fixtures/py-billing/repo/tests/fixtures/legacy-dotnet/obj/` (ignorado
  pelo git; o guard de privacidade acusa 22 achados ali — B-95). Apagar a pasta é seguro.
- local/: `local/tech-lead/iter29/` (réguas, fichas, matriz, D-35, mudança oficial), `local/fechar-iter29/` (notas,
  relatório, frentes, mensagens), `local/portao-iter29/` (portão VERDE + cópia testada), `local/work/iter29/` (cópia de
  trabalho). Tudo apagável quando o founder quiser.
- Custo medido da iter29 (`custo.py resumo --feature iter29`): opus 8 despachos/290 turnos, sonnet 12/137, NOT_RUN 0.

## Ponteiros
- archive/iter30/iter30.md · features/iter31/ (FEATURE com a árvore, 16 TASKS com Handoffs de 01–04 e 06) ·
  frentes/frente-portugues/ · DECISIONS D-64..D-75 · BACKLOG B-97..B-106 · campanhas/iter31/oraculo (congelado
  `413497fb4f7d`) · local/tech-lead/iter31/ · local/fechar-iter30/

_contexto reconstruído do log_
