<!-- resume-stamp
FEATURES: iter31
BRANCH: release/desenv-mac
HEAD: 30ae743
PRODUTO: b23170dcb97c2a890b4ea25a58f93eefaafdb00e
ESTADO: d0470d54f14c858ee73ad8ade86a248a43fc94ba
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
- **iter31 fase 1 (nomes em português), 3/16 marcadas DONE** (01 oráculo, 02 tabela, 06 emissor). **03 MOTOR-PT e 04
  INSTALADOR-PT aprovadas** pela revisão final opus (Handoffs escritos), falta só marcar depois da régua completa. 05
  SCRIPTS-PT aprovada, aberta para um ciclo curto (mem.py na tabela única + teste de igualdade). 07 DOCS-PT entregue,
  aberta para um ciclo curto (regerar `docs/06` com `gerar_referencia_cli.py --write` depois da 03/04) + revisão.
- Régua completa da cópia (`local/tech-lead/iter31/regua-fase1-c.txt`) estava rodando ao salvar: se não tiver
  `RESULTADO:`, rode de novo. Campanha iter31 no motor: intake, oráculo e base fechados (base 25/82); diagnóstico e
  plano pendentes (DEFEITOS.json5/PLANO.json5 da E2, como na iter30).
- Decisões do founder nesta fase: D-73 (termo técnico em inglês; 7 flags), D-74 (regra do 2º nível), D-75
  (`test_iter30_git.py` na 03). iter32 = B-104 + B-106 (guard), depois da iter31.

## Próximos passos
1. Régua: `CS_DEV_SKILL_DIR=$PWD/local/work/iter31/codebase-specialists nohup python3 .claude/tools/e2e.py rodar
   --suites harness,harness-dev,cslib,doctests,emit,facts,interview,memory,panel,probes,sanitize,scan,stage,team,upgrade,verify,evals
   > local/tech-lead/iter31/regua-fase1-c.txt` (o `CS_DEV_SKILL_DIR` é obrigatório: sem ele o e2e mede o projeto vivo).
   Verde (fora doctests/memória da 05/07) ⇒ `feature.py task marcar iter31 03-TASK-MOTOR-PT|04-TASK-INSTALADOR-PT
   --status DONE --gate PASS`.
2. Ciclo 2 da 05 (mem.py consulta/iguala a tabela única; flags `--texto/--caminhos/--escopo/--tarefa/--fato/--porque`)
   e da 07 (regerar `docs/06`, conferir doctests nos 2 Pythons) → revisões → DONE.
3. 08 QA-FASE1: as decisões acima com o founder (mudanças oficiais vendo o diff) → portão com `nohup` → fase 2 (09–14,
   zonas) → 15 → 16 → `/fechar-feature` → `/install` (0.19.0).

## Estado do ambiente
- Git: `release/desenv-mac` @ 30ae743 (+ o commit de estado deste save). Fora do commit do save: `.vscode/` (do VS
  Code) e `campanhas/iter31/` + a linha da iter31 em `campanhas/README.md` (são da campanha; entram com a feature).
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
