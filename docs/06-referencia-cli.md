# 06 — Referência da CLI

Esta referência foi **gerada a partir do `--help` real** (argparse) de cada comando, percorrendo a árvore de
subcomandos de `scripts/cs.py` e os parsers de `cs-estado` (`scripts/harness/engine/state.py`), `cs-memoria`
(`scripts/memory/mem.py`), `cs-sessao` (`scripts/harness/engine/session.py`), `cs-rota`
(`scripts/harness/engine/router.py`) e `cs-autonomo` (`scripts/harness/engine/auto.py`). A região de comandos é
GERADA por `python3 scripts/doctests/gerar_referencia_cli.py --write` (entre os marcadores `cli:inicio` e
`cli:fim`, comentários HTML; não edite à mão; `--check` confere). Nomes em português; o inglês antigo segue aceito pelos
motores, mas a ajuda e esta referência só mostram o português. As linhas `-h, --help` foram omitidas. Para conferir uma flag, o próprio
`--help` é a fonte: `python3 ~/.claude/skills/codebase-specialists/scripts/cs.py <subcomando> --help`.

Para o **porquê** de cada comando, veja as fases ([fases/00-visao-geral.md](fases/00-visao-geral.md)) e os
documentos de harness, memória, roteador e sessão.

## Convenções e comportamento comum

- `cs.py` = `python3 ~/.claude/skills/codebase-specialists/scripts/cs.py`. Raiz do alvo: `--target` (aceito antes
  **ou** depois do subcomando; em vários subcomandos também como `--root`) > `$CLAUDE_PROJECT_DIR` > diretório
  atual. Nunca o diretório da skill.
- Erros da CLI saem como `erro: <mensagem>` + `como resolver: <dica>` e exit ≠ 0 (default 2). Erro de uso do
  argparse também sai com exit 2.
- `emit`: exit 0 ok · 1 validação falhou · 2 entrada inválida/orçamento estourado · 3 conflito com conteúdo humano
  ou escrita fora de `.swarm/` sem `--include-emitted`.
- `probes …`: exit ≠ 0 quando o gate reprova.
- Os bins do harness no alvo (`.swarm/motor/comandos/cs-estado|cs-memoria|cs-sessao|cs-rota|cs-autonomo`) são wrappers `sh` que
  chamam `python3 .swarm/motor/harness/<motor>.py --root <raiz>`; a raiz é `$CLAUDE_PROJECT_DIR`, senão o projeto
  onde o bin está instalado. `--root` e `cs-estado --actor <agente>` (simula o ator do payload em testes) são
  opções globais desses bins.
- Valores com espaço vão entre aspas; **globs sempre entre aspas**.

## Índice por tarefa

| Quero… | Comando |
|---|---|
| saber onde a execução está | `cs.py stage status` |
| retomar uma etapa | `cs.py stage load <etapa>` |
| marcar uma sub-etapa | `cs.py stage check <sub> [--answer "…" \| --note "…"]` |
| pular (só `--fast`) | `cs.py stage skip <sub> --reason "--fast (padrão)"` |
| fechar a etapa | `cs.py stage done <etapa>` |
| escanear | `cs.py scan` |
| corrigir um fato | `cs.py facts interpret … --corrects <id>` + `cs.py facts spotcheck record --verdict wrong …` |
| registrar lacuna | `cs.py interview record --id <q> --answer-unknown` |
| ajustar roster | `cs.py team roster move\|rename\|add\|remove\|set …` |
| aprovar roster | `cs.py team approve --by <quem>` |
| registrar cartão | `cs.py team card set <agente> --file <abs>` |
| medir orçamento | `cs.py emit budget` |
| emitir | `cs.py emit --dry-run` → `cs.py emit --include-emitted` |
| montar exame | `cs.py probes exam-pack <agente> --out <dir>` |
| pontuar exame | `cs.py probes check <agente> --answers <arq>` |
| instalar harness | `cs.py harness install --platforms … --git-hook --dry-run` → `… --include-emitted` |
| rodar gates | `cs.py verify` |
| decidir | `cs.py approve --by <quem> --decision GO\|NO-GO` |
| próximo passo no dia a dia | `.swarm/motor/comandos/cs-estado proximo` |
| buscar conhecimento | `.swarm/motor/comandos/cs-memoria buscar "<consulta>"` |
| corrigir um agente | `.swarm/motor/comandos/cs-memoria registrar-licao --agent <a> --errado "…" --certo "…" --porque "…"` |
| salvar/retomar sessão | `.swarm/motor/comandos/cs-sessao salvar --feito "…" --proximo "…"` · `.swarm/motor/comandos/cs-sessao carregar` |
| modelo para o despacho | `.swarm/motor/comandos/cs-rota recomendar <task>` |
| destravar delegação ESCALATED/ABSTAINED | retomar `cs-estado repetir --tarefa <t> --decisao "<decisão>"` · trocar de agente `cs-estado redirecionar --tarefa <t> --agent <a> --decisao "…"` · descartar `cs-estado descartar --tarefa <t> --motivo "…"` |
| verify falhou por ambiente | `cs-estado reverificar --tarefa <t>` · exceção (humano) `cs-estado dispensar-verificacao --tarefa <t> --por <humano> --motivo "…" --evidencia "…"` |
| harness hotfixado à mão → motor canônico | `cs-estado reconhecer-legado --motivo "…"` |
| destravar mandato autônomo ESCALATED | `cs-estado autonomia retomar --decisao "<decisão>"` · encerrar `cs-estado autonomia parar --motivo "…"` |

<!-- cli:inicio -->
## `cs.py` — CLI da skill

#### `cs.py`

```text
usage: cs.py [-h] [--target TARGET] <subcomando> ...

codebase-specialists CLI

positional arguments:
  <subcomando>
    init           cria .swarm/projeto/execucao.json5 (estado da execução)
    stage          etapas: status | load <etapa> | check <sub> | skip <sub> |
                   done <etapa>
    scan           escaneia o alvo (L0–L10) → .swarm/projeto/fatos/*.json5
                   (inventário e grafo em .swarm/projeto/conhecimento/;
                   evidências na pasta da fábrica)
    team           deriva e valida o roster (.swarm/projeto/time.json5)
    probes         sonda de maestria e gates G2/G3/G4/G8
    emit           emite agentes/regras/núcleo por plataforma; `emit validate`
                   = G7
    skills-guide   confere (--check) ou regenera (--write) a tabela de skills
                   do MODO-DE-USO.md a partir do código
    harness        instala/verifica o harness (estado, guards, hooks, memória)
    memory         cs-memoria: adicionar, registrar-licao, retirar, injetar,
                   arquivar, conferir, buscar, revalidar, consolidar,
                   estatisticas, caderno
    facts          conferência de fatos contra o código e correções
                   llm_interpretation
    interview      entrevista de lacunas: ask | record | status
    panel          mesa redonda: plan | record | status | consolidate | why
    sanitize       saneamento ao fim do init (approve.4): plano | --apply |
                   --check
    upgrade        atualiza o mecanismo de um alvo gerado (plano; --apply
                   aplica)
    verify         roda G1–G16 e grava
                   .swarm/projeto/aprovacoes/acceptance.json5
    report         relatório final (decisão, time, garantias por plataforma,
                   lacunas, pulos)
    approve        decisão do founder sobre
                   .swarm/projeto/aprovacoes/acceptance.json5 (ou --check)

options:
  --target TARGET  raiz do repositório-alvo (default: $CLAUDE_PROJECT_DIR ou
                   cwd)
```

#### `cs.py init`

```text
usage: cs.py init [-h] [--platforms PLATFORMS] [--force] [--check]
                  [--check-repo] [--replace-harness] [--include-emitted]

options:
  --platforms PLATFORMS
                        ex.: claude-code,cursor,copilot,codex
  --force               recria .swarm/projeto/execucao.json5 (perde o
                        progresso)
  --check               check de init.3: .swarm/projeto/execucao.json5 válido,
                        criado/mesclado por `cs.py init` explícito
  --check-repo          check de init.1: o alvo é a RAIZ de um repo git
  --replace-harness     substitui OUTRO harness detectado no alvo (backup fiel
                        em <pasta da fábrica>/copias/harness-anterior/; exige
                        --include-emitted)
  --include-emitted     autoriza escrita fora de .swarm/ (exigido por
                        --replace-harness)
```

#### `cs.py stage`

```text
usage: cs.py stage [-h] <ação> ...

positional arguments:
  <ação>
    status    etapa/sub-etapa atual e pendências
    load      pacote de entrada ≤2k tokens; retoma na sub-etapa pendente
    check     roda o check de uma sub-etapa e marca feito/falhou
    skip      pulo explícito de sub-etapa (caminho --fast), com motivo
              registrado
    done      roda todos os checks; sucesso grava handoff e avança

options:
```

#### `cs.py stage status`

```text
usage: cs.py stage status [-h]

options:
```

#### `cs.py stage load`

```text
usage: cs.py stage load [-h] stage

positional arguments:
  stage

options:
```

#### `cs.py stage check`

```text
usage: cs.py stage check [-h] [--answer ANSWER] [--note NOTE] substage

positional arguments:
  substage

options:
  --answer ANSWER  resposta literal do usuário (ctx: user)
  --note NOTE      registro manual para item sem check
```

#### `cs.py stage skip`

```text
usage: cs.py stage skip [-h] --reason REASON substage

positional arguments:
  substage

options:
  --reason REASON
```

#### `cs.py stage done`

```text
usage: cs.py stage done [-h] stage

positional arguments:
  stage

options:
```

#### `cs.py scan`

```text
usage: cs.py scan [-h] [--layers LAYERS] [--no-exec] [--no-introspect]
                  [--timeout TIMEOUT] [--max-commits MAX_COMMITS]
                  [--max-deps MAX_DEPS] [--max-exec MAX_EXEC] [--check]

`cs.py scan` — roda camadas L0–L10 e grava
<alvo>/.swarm/projeto/fatos/<camada>.json5 + index.json5. Tudo é computado
ANTES de qualquer escrita: se uma camada falha, nada é gravado (exceto blobs
de evidência de comandos executados, que são endereçados por conteúdo e
idempotentes).

options:
  --layers LAYERS       camadas separadas por vírgula (default: todas). Ex.:
                        L0,L1,L5
  --no-exec             não executa comandos do alvo (L7 fica declared; L8 sem
                        introspecção)
  --no-introspect       L8 sem introspecção de API
  --timeout TIMEOUT     timeout por comando executado (s)
  --max-commits MAX_COMMITS
                        commits lidos em L5/L6
  --max-deps MAX_DEPS   dependências críticas introspectadas (L8)
  --max-exec MAX_EXEC   máximo de comandos executados (L7)
  --check               não escaneia: confere que as camadas pedidas já
                        existem, válidas e indexadas
```

#### `cs.py team`

```text
usage: cs.py team [-h]
                  {derive,validate,maps,approve,approved,card,facts,card-status,roster,core} ...

positional arguments:
  {derive,validate,maps,approve,approved,card,facts,card-status,roster,core}
    derive              propõe o roster a partir dos fatos
    validate            aplica as 8 regras do team-schema.md
    maps                deps.json5 (matriz/ciclos) e collision.json5 (não
                        paralelizar)
    approve             grava a aprovação do roster atual (sha256)
    approved            check: aprovação gravada e roster inalterado desde
                        então
    card                grava/revisa cartão devolvido por subagente
    facts               fatos de um agente calculados NA LEITURA (território +
                        reads + citados)
    card-status         estado dos cartões; check com --all-drafted|--all-
                        revised
    roster              ajusta o roster (revalida e invalida a aprovação)
    core                grava core.lines (S0): set --file | from-panel | pack
                        --out

options:
```

#### `cs.py team derive`

```text
usage: cs.py team derive [-h] [--target TARGET] [--force]

options:
  --target, --root TARGET
  --force               sobrescreve .swarm/projeto/time.json5 com cartões
```

#### `cs.py team validate`

```text
usage: cs.py team validate [-h] [--target TARGET]
                           [--stage {auto,derive,final}]

options:
  --target, --root TARGET
  --stage {auto,derive,final}
```

#### `cs.py team maps`

```text
usage: cs.py team maps [-h] [--target TARGET] [--threshold THRESHOLD]

options:
  --target, --root TARGET
  --threshold THRESHOLD
```

#### `cs.py team approve`

```text
usage: cs.py team approve [-h] --by BY [--note NOTE] [--simulated]
                          [--target TARGET]

options:
  --by BY
  --note NOTE
  --simulated           sem humano (eval/CI): registra approval=simulated
                        (como `cs.py approve --simulated`)
  --target, --root TARGET
```

#### `cs.py team approved`

```text
usage: cs.py team approved [-h] [--target TARGET]

options:
  --target, --root TARGET
```

#### `cs.py team card`

```text
usage: cs.py team card [-h] <set|revise> ...

positional arguments:
  <set|revise>
    set         valida o cartão contra o schema e grava em
                .swarm/projeto/time.json5
    revise      marca a revisão única do autor após o painel

options:
```

#### `cs.py team card set`

```text
usage: cs.py team card set [-h] --file FILE [--by BY] [--force]
                           [--target TARGET]
                           agent

positional arguments:
  agent

options:
  --file, --from FILE   saída do subagente ({card, camadas, ...}) ou só o
                        card; relativo ao alvo
  --by BY
  --force               grava mesmo rascunho mais velho que o registrado
  --target, --root TARGET
```

#### `cs.py team card revise`

```text
usage: cs.py team card revise [-h] [--file FILE] [--note NOTE]
                              [--target TARGET]
                              agent

positional arguments:
  agent

options:
  --file, --from FILE
  --note NOTE
  --target, --root TARGET
```

#### `cs.py team facts`

```text
usage: cs.py team facts [-h] [--out OUT] [--target TARGET] agent

positional arguments:
  agent

options:
  --out OUT             grava o pacote (JSON5) neste caminho (em temporario/
                        da pasta da fábrica)
  --target, --root TARGET
```

#### `cs.py team card-status`

```text
usage: cs.py team card-status [-h] [--all-drafted | --all-revised]
                              [--target TARGET]

options:
  --all-drafted
  --all-revised
  --target, --root TARGET
```

#### `cs.py team roster`

```text
usage: cs.py team roster [-h] <move|rename|add|remove|set> ...

positional arguments:
  <move|rename|add|remove|set>
    move                move os arquivos de um glob para o território de um
                        agente
    rename              renomeia um agente
    add                 cria agente (território tirado de quem tinha os
                        arquivos)
    remove              remove agente (--to herda o território)
    set                 substitui o roster inteiro por um JSON5
                        {agents:[{name,kind,territory,reads}]}

options:
```

#### `cs.py team roster move`

```text
usage: cs.py team roster move [-h] --to TO [--target TARGET] glob

positional arguments:
  glob

options:
  --to TO
  --target, --root TARGET
```

#### `cs.py team roster rename`

```text
usage: cs.py team roster rename [-h] [--target TARGET] old new

positional arguments:
  old
  new

options:
  --target, --root TARGET
```

#### `cs.py team roster add`

```text
usage: cs.py team roster add [-h] --kind {dev,gate,design,product,ops}
                             [--territory [TERRITORY ...]]
                             [--reads [READS ...]] [--target TARGET]
                             name

positional arguments:
  name

options:
  --kind {dev,gate,design,product,ops}
  --territory [TERRITORY ...]
  --reads [READS ...]
  --target, --root TARGET
```

#### `cs.py team roster remove`

```text
usage: cs.py team roster remove [-h] [--to TO] [--target TARGET] name

positional arguments:
  name

options:
  --to TO
  --target, --root TARGET
```

#### `cs.py team roster set`

```text
usage: cs.py team roster set [-h] --file FILE [--target TARGET]

options:
  --file, --from FILE
  --target, --root TARGET
```

#### `cs.py team core`

```text
usage: cs.py team core [-h] <set|from-panel|pack> ...

positional arguments:
  <set|from-panel|pack>
    set                 grava core.lines de um JSON5 {lines:[{text, facts}]}
                        (≤40)
    from-panel          core = atual + candidatas do painel + camadas.s0_core
                        dos cartões
    pack                pacote de entrada do core (atual + candidatas com
                        fatos); não grava estado

options:
```

#### `cs.py team core set`

```text
usage: cs.py team core set [-h] --file FILE [--target TARGET]

options:
  --file, --from FILE
  --target, --root TARGET
```

#### `cs.py team core from-panel`

```text
usage: cs.py team core from-panel [-h] [--target TARGET]

options:
  --target, --root TARGET
```

#### `cs.py team core pack`

```text
usage: cs.py team core pack [-h] --out OUT [--target TARGET]

options:
  --out OUT             arquivo JSON5 (em temporario/ da pasta da fábrica ou
                        fora do alvo)
  --target, --root TARGET
```

#### `cs.py probes`

```text
usage: cs.py probes [-h]
                    {generate,exam-pack,check,anticola,baseline-filter,existence,antitemplate,memory-recall} ...

positional arguments:
  {generate,exam-pack,check,anticola,baseline-filter,existence,antitemplate,memory-recall}
    generate            gera <pasta da fábrica>/regeneracao/sondas/bank.json5
                        a partir dos fatos
    exam-pack           pacote do exame SEM respostas (--out: cópia isolada do
                        alvo sem .swarm/)
    check               pontua respostas e decide G4 (<agente> ou --all
                        [--final])
    anticola            resposta canônica literal em
                        .swarm/projeto/time.json5/cartões reprova
    baseline-filter     marca sondas acertadas pelo baseline sem cartão
                        (<agente> | --check)
    existence           Existence Ratio (G2)
    antitemplate        similaridade com cartões do repo de controle (G3)
    memory-recall       recall@5 e p95 da busca de memória (G8)

options:
```

#### `cs.py probes generate`

```text
usage: cs.py probes generate [-h] [--target TARGET] [--seed SEED_EXPLICIT]
                             [--rotate] [--agent AGENT]

options:
  --target, --root TARGET
  --seed SEED_EXPLICIT  semente (default cs-probes-v1; rotação: <semente>-rN)
  --rotate              refino: troca só as sondas de --agent por sondas novas
  --agent AGENT
```

#### `cs.py probes exam-pack`

```text
usage: cs.py probes exam-pack [-h] [--target TARGET] [--out OUT] agent

positional arguments:
  agent

options:
  --target, --root TARGET
  --out OUT             diretório fora do alvo (recomendado:
                        temporario/exam/<agente> da pasta da fábrica):
                        <out>/repo/ (clone local com histórico, sem .swarm/) +
                        <out>/questions.json5
```

#### `cs.py probes check`

```text
usage: cs.py probes check [-h] [--target TARGET] [--answers ANSWERS] [--all]
                          [--final] [--allow-non-specialist] [--reason REASON]
                          [--closed] [--examined]
                          [agent]

positional arguments:
  agent

options:
  --target, --root TARGET
  --answers ANSWERS
  --all                 todos os agentes do banco
  --final               aplica a regra de 2 refinos (nao-especialista)
  --allow-non-specialist
                        aceita o(s) nao-especialista(s) sem refino possível —
                        ciclos esgotados, validate.4 pulado (--fast) ou
                        rotação esgotada; por agente ou com --all --final
                        (exige --reason; registrado)
  --reason REASON
  --closed              pontua o exame em MODO FECHADO (só cartão, sem repo):
                        sinal em report.json5 closed_mode, fora do G4
  --examined            com --all: check de validate.3 — todo agente examinado
                        nas sondas atuais (reprovado vai ao refino)
```

#### `cs.py probes anticola`

```text
usage: cs.py probes anticola [-h] [--target TARGET] [--cards CARDS]

options:
  --target, --root TARGET
  --cards CARDS         arquivo/diretório de cartões emitidos
```

#### `cs.py probes baseline-filter`

```text
usage: cs.py probes baseline-filter [-h] [--target TARGET] [--answers ANSWERS]
                                    [--check]
                                    [agent]

positional arguments:
  agent

options:
  --target, --root TARGET
  --answers ANSWERS
  --check               check: todo agente com baseline e sondas classificadas
```

#### `cs.py probes existence`

```text
usage: cs.py probes existence [-h] [--target TARGET] [--feed]

options:
  --target, --root TARGET
  --feed                check de rt.2: antes da revisão do autor, falta medida
                        e entregue ao autor (consolidado) basta; depois de
                        rt.4 vale o G2 (ratio 1,0)
```

#### `cs.py probes antitemplate`

```text
usage: cs.py probes antitemplate [-h] [--target TARGET] [--control CONTROL]
                                 [--threshold THRESHOLD]

options:
  --target, --root TARGET
  --control CONTROL     team.json5, repo ou dir de cartões .md (default:
                        evals/reference/generic-cards da skill)
  --threshold THRESHOLD
```

#### `cs.py probes memory-recall`

```text
usage: cs.py probes memory-recall [-h] [--target TARGET] [--mem MEM]

options:
  --target, --root TARGET
  --mem MEM
```

#### `cs.py emit`

```text
usage: cs.py emit [-h] [--platforms PLATFORMS] [--dry-run] [--diff] [--force]
                  [--json] [--include-emitted] [--require-core]
                  [{run,validate,budget}]

cs.py emit — gera os artefatos nativos por plataforma a partir de .swarm/projeto/time.json5.

    cs.py emit [--platforms claude-code,cursor,copilot,codex] [--dry-run] [--diff] [--force] [--include-emitted]
    cs.py emit validate [--platforms ...] [--json]        # gate G7
    cs.py emit budget [--platforms ...] [--json]          # orçamento por camada (specialize.4); não escreve

Executável direto: python3 scripts/emit/cli.py [validate] --target <repo> ...
Exit: 0 ok · 1 validação falhou · 2 entrada inválida/orçamento estourado · 3 conflito com conteúdo humano,
      escrita fora de .swarm/ sem --include-emitted (o plano lista o bloco `outside`) ou alvo no layout anterior à
      0.19.0 (rode `cs.py upgrade`; nada é lido nem escrito — D-85).

positional arguments:
  {run,validate,budget}
                        run (padrão) emite; validate confere os artefatos
                        (gate G7); budget mede as camadas

options:
  --platforms PLATFORMS
                        lista separada por vírgula (padrão:
                        team.json.platforms ou todas)
  --dry-run             mostra o plano sem escrever
  --diff                inclui diff unificado no plano
  --force               sobrescreve arquivo humano no caminho de um artefato
                        (com backup + diff)
  --json                saída JSON (validate)
  --include-emitted     autoriza escrever FORA de .swarm/ (.claude/, .cursor/,
                        .github/, AGENTS.md, CLAUDE.md…)
  --require-core        budget: falha se core.lines está vazio (specialize.4)
```

#### `cs.py skills-guide`

```text
usage: cs.py skills-guide [-h] [--check | --write]

`cs.py skills-guide --check|--write` — a tabela de skills do MODO-DE-USO.md é
GERADA do código. Fonte: `platforms.skills_catalog()` (as tabelas de skills de
`scripts/emit/platforms.py`). Destino: o bloco entre `<!-- skills:begin -->` e
`<!-- skills:end -->` do `MODO-DE-USO.md` da própria skill (não depende de
alvo). `--check` sai 0 se o bloco é igual ao gerado; senão sai 1 e nomeia cada
skill divergente. `--write` regenera só o bloco (idempotente; o resto do
arquivo fica byte a byte).

options:
  --check     sai ≠0 nomeando a skill se o guia diverge (padrão)
  --write     regenera só o bloco entre os marcadores
```

#### `cs.py harness`

```text
usage: cs.py harness [-h] <install|selftest|validate|status> ...

positional arguments:
  <install|selftest|validate|status>
    install             instala motor, comandos, hooks e estado no alvo
                        (Makefile só com --makefile)
    selftest            gate G6: sondas negativas contra os guards instalados

options:
```

#### `cs.py harness install`

```text
usage: cs.py harness install [-h] [--platforms PLATFORMS] [--no-settings]
                             [--makefile] [--path-env] [--git-hook]
                             [--dry-run] [--include-emitted] [--target TARGET]
                             [--replace-harness]

options:
  --platforms PLATFORMS
                        adapters advisory: cursor,copilot,codex
  --no-settings
  --makefile            cria/mescla o Makefile da raiz com `include
                        .swarm/motor/atalhos.mk` (opt-in; os atalhos ficam em
                        .swarm/motor/atalhos.mk de qualquer jeito)
  --path-env            grava env.PATH com .swarm/motor/comandos no
                        settings.json (desligado por padrão)
  --git-hook            liga .git/hooks/pre-commit → cs-pre-commit
  --dry-run             só lista o que seria escrito, com o bloco `outside`
                        (escritas fora de .swarm/)
  --include-emitted     permite escrever fora de .swarm/ (.claude/, Makefile,
                        .git/hooks); mostre a lista do --dry-run ao usuário
                        antes
  --target TARGET
  --replace-harness     substitui OUTRO harness detectado no alvo (backup fiel
                        em <pasta da fábrica>/copias/harness-anterior/; exige
                        --include-emitted)
```

#### `cs.py harness selftest`

```text
usage: cs.py harness selftest [-h] [--drift] [--target TARGET]

options:
  --drift
  --target TARGET
```

#### `cs.py harness validate`

```text
usage: cs.py harness validate [-h] [--strict] [--allow-empty]
                              [--target TARGET]

options:
  --strict
  --allow-empty
  --target TARGET
```

#### `cs.py harness status`

```text
usage: cs.py harness status [-h] [--target TARGET]

options:
  --target TARGET
```

#### `cs.py memory`

```text
usage: cs.py memory [-h] ...

positional arguments:
  mem_args

options:
```

#### `cs.py facts`

```text
usage: cs.py facts [-h] <spotcheck|interpret|check> ...

positional arguments:
  <spotcheck|interpret|check>
    spotcheck           check: --min N; registro: spotcheck record ...
    interpret           grava fato llm_interpretation (ex.: correção de fato
                        errado)
    check               check de scan.1–4: camadas presentes, válidas e
                        FRESCAS (código não mudou)

options:
```

#### `cs.py facts spotcheck`

```text
usage: cs.py facts spotcheck [-h] [--min MIN] [record|pack] ...

positional arguments:
  [record|pack]
    record       registra a conferência de um fato
    pack         pacote de entrada (JSON5) com N fatos a conferir; --batch K/M
                 divide em lotes

options:
  --min MIN      mínimo de fatos conferidos (check)
```

#### `cs.py facts spotcheck record`

```text
usage: cs.py facts spotcheck record [-h] --fact FACT --verdict {ok,wrong}
                                    --note NOTE [--by BY]

options:
  --fact FACT
  --verdict {ok,wrong}
  --note NOTE
  --by BY
```

#### `cs.py facts spotcheck pack`

```text
usage: cs.py facts spotcheck pack [-h] --out OUT [--n N] [--batch BATCH]

options:
  --out OUT      arquivo JSON5 (em temporario/ da pasta da fábrica ou fora do
                 alvo)
  --n N          fatos no pacote inteiro (default 10; scan.5 confere 5–10)
  --batch BATCH  K/M: só o lote K de M (lotes disjuntos; união = pacote)
```

#### `cs.py facts interpret`

```text
usage: cs.py facts interpret [-h] --id ID --claim CLAIM --supports SUPPORTS
                             --evidence EVIDENCE [--corrects CORRECTS]
                             [--scope SCOPE] [--confidence {high,medium,low}]

options:
  --id ID
  --claim CLAIM
  --supports SUPPORTS   ids mecânicos (vírgula ou repetido)
  --evidence EVIDENCE   arquivo[:linha] conferido no código
  --corrects CORRECTS
  --scope SCOPE
  --confidence {high,medium,low}
```

#### `cs.py facts check`

```text
usage: cs.py facts check [-h] --layers LAYERS

options:
  --layers LAYERS  ex.: L0,L1,L2,L3
```

#### `cs.py interview`

```text
usage: cs.py interview [-h] <ask|record|status> ...

positional arguments:
  <ask|record|status>
    ask                registra pergunta de lacuna (lote ≤8 pendentes)
    record             registra a resposta literal (ou --answer-unknown)
    status             perguntas, respostas e pendências
    sync               regrava .swarm/projeto/fatos/interview.json5 e
                       .swarm/projeto/fatos/gaps.json5 a partir do log

options:
```

#### `cs.py interview ask`

```text
usage: cs.py interview ask [-h] --id ID --question QUESTION
                           [--context CONTEXT] [--scope SCOPE]

options:
  --id ID
  --question QUESTION
  --context CONTEXT
  --scope SCOPE
```

#### `cs.py interview record`

```text
usage: cs.py interview record [-h] --id ID (--answer ANSWER |
                              --answer-unknown) [--by BY]
                              [--question QUESTION] [--context CONTEXT]
                              [--scope SCOPE]

options:
  --id ID
  --answer ANSWER
  --answer-unknown
  --by BY
  --question QUESTION  cria a pergunta se ainda não existe
  --context CONTEXT
  --scope SCOPE
```

#### `cs.py interview status`

```text
usage: cs.py interview status [-h] [--no-pending] [--json]

options:
  --no-pending  check: falha se há pergunta sem resposta
  --json
```

#### `cs.py interview sync`

```text
usage: cs.py interview sync [-h]

options:
```

#### `cs.py panel`

```text
usage: cs.py panel [-h] <plan|record|status|consolidate|why|pack> ...

positional arguments:
  <plan|record|status|consolidate|why|pack>
    plan                2 revisores adjacentes (deps.json5) + 1 cético por
                        agente
    record              grava objeções JSON5 de um revisor
    status              revisões gravadas × plano
    consolidate         confirma objeções mecanicamente; grava <pasta da
                        fábrica>/regeneracao/painel/<agente>.json5
    why                 mérito de sonda POR-QUÊ: <agente> --probe --verdict |
                        pack | tally
    pack                cópia isolada do alvo sem .swarm/ + cartão como dado
                        (cético)

options:
```

#### `cs.py panel plan`

```text
usage: cs.py panel plan [-h]

options:
```

#### `cs.py panel record`

```text
usage: cs.py panel record [-h] [--card CARD] [--revisor REVISOR] [--role ROLE]
                          --file FILE
                          [agent]

positional arguments:
  agent

options:
  --card CARD          agente revisado (alternativa ao posicional)
  --revisor REVISOR    o revisor que gravou as objeções (obrigatório)
  --role ROLE          cetico|adjacente (conferido contra o plano)
  --file, --from FILE  JSON5 do revisor (schema do prompt rt.1 ou o interno);
                       relativo ao alvo
```

#### `cs.py panel status`

```text
usage: cs.py panel status [-h] [--all-reviewed]

options:
  --all-reviewed  check: falha se falta alguma revisão
```

#### `cs.py panel consolidate`

```text
usage: cs.py panel consolidate [-h] [--check] [--core]

options:
  --check     check: consolidado presente e fresco
  --core      com --check: exige também a promoção ao core registrada (`team
              core from-panel`)
```

#### `cs.py panel why`

```text
usage: cs.py panel why [-h] [--probe PROBE] [--verdict {PASS,FAIL}]
                       <agente|pack|tally> ...

cs.py panel why <agente> --probe <id> --verdict PASS|FAIL  (um veredito)
cs.py panel why pack <agente> --out <dir>   (pacote dos 3 juízes)
cs.py panel why tally <agente> --from <dir> (maioria → <pasta da fábrica>/regeneracao/sondas/panel/)

positional arguments:
  <agente|pack|tally>
    verdict             (forma antiga, sem a palavra `verdict`) um veredito de
                        juiz
    pack                pacote dos juízes: sondas why do agente + resposta do
                        exame + gabarito_fonte
    tally               maioria dos juízes (<dir>/j*.json5, ≥3 e ímpar) →
                        <pasta da
                        fábrica>/regeneracao/sondas/panel/<agente>.json5

options:
  --probe PROBE         id da sonda (forma `panel why <agente>`)
  --verdict {PASS,FAIL}
```

#### `cs.py panel why verdict`

```text
usage: cs.py panel why verdict [-h] [--probe PROBE] [--verdict {PASS,FAIL}]
                               agent

positional arguments:
  agent

options:
  --probe PROBE         id da sonda (forma `panel why <agente>`)
  --verdict {PASS,FAIL}
```

#### `cs.py panel why pack`

```text
usage: cs.py panel why pack [-h] --out OUT agent

positional arguments:
  agent

options:
  --out OUT   diretório fora do alvo (recomendado: temporario/ da pasta da
              fábrica)
```

#### `cs.py panel why tally`

```text
usage: cs.py panel why tally [-h] --from SRC agent

positional arguments:
  agent

options:
  --from SRC  diretório do `panel why pack` com os j*.json5
```

#### `cs.py panel pack`

```text
usage: cs.py panel pack [-h] --role {cetico,adjacente} --out OUT
                        [--revisor REVISOR]
                        agent

positional arguments:
  agent

options:
  --role {cetico,adjacente}
  --out OUT             fora do alvo (recomendado: temporario/ da pasta da
                        fábrica)
  --revisor REVISOR     adjacente: inclui o cartão do revisor
```

#### `cs.py sanitize`

```text
usage: cs.py sanitize [-h] [--apply] [--check] [--json]

options:
  --apply     apaga o rascunho da pasta da fábrica (temporario/) inteiro e
              todo __pycache__ da pasta da skill, grava .gitignore (scripts
              deixados em temporario/ da fábrica saem no relatório como
              DEFEITO antes de apagar)
  --check     check de approve.4: temporario/ da fábrica vazio, .gitignore
              completo, nenhum .git aninhado fora dele
  --json      relatório em JSON (plano ou --apply)
```

#### `cs.py upgrade`

```text
usage: cs.py upgrade [-h] [--apply] [--dry-run] [--include-emitted]

`cs.py upgrade [--apply [--include-emitted]]` — atualiza o MECANISMO de um
alvo já gerado para a versão da skill. Sem flags = PLANO (não escreve nada):
versão do alvo × da skill, migrações no intervalo, o que muda, o que é
preservado e o que fica fora de .swarm/. `--apply`: backup na pasta da
fábrica, fora do alvo (fabrica:copias/upgrade-<de>-<para>/), roda só as ações
necessárias, verifica (harness selftest, harness validate --strict --allow-
empty, emit validate) e, se algo falhar, restaura o backup e sai com 1.
Sucesso grava skill_version e upgrade_history no run.json5. Alvo no diretório
legado (.specialists/): a migração rename-dir o move para .swarm/ antes das
demais ações. Roster que declara ao mesmo tempo `reviewer` e `revisor`: recusa
já no plano e no --apply (exit 3, nada escrito). Exit: 0 ok/nada a fazer · 1
falhou e restaurou · 2 entrada inválida · 3 recusado sem escrever
(fora/conflito).

options:
  --apply            aplica: backup → ações das migrações → verificação →
                     restauração em falha
  --dry-run          só mostra o plano (é o padrão sem --apply); nada é
                     escrito
  --include-emitted  permite escrever fora de .swarm/ (.claude/, AGENTS.md,
                     Makefile...); mostre o plano ao usuário antes
```

#### `cs.py verify`

```text
usage: cs.py verify [-h] [--control CONTROL] [--json] [--recorded]

options:
  --control CONTROL  team.json5 (ou repo) de controle para G3
  --json
  --recorded         check de validate.6: verify já rodou sobre o estado atual
                     (GO ou NO-GO); não roda os gates
```

#### `cs.py report`

```text
usage: cs.py report [-h] [--check]

options:
  --check     check de approve.1: fabrica:regeneracao/report.md gerado sobre o
              acceptance atual
```

#### `cs.py approve`

```text
usage: cs.py approve [-h] [--by BY] [--decision {GO,NO-GO}] [--note NOTE]
                     [--check] [--simulated] [--recorded]

options:
  --by BY
  --decision {GO,NO-GO}
  --note NOTE
  --check
  --simulated           sem humano (eval/CI): registra approval=simulated; o
                        relatório mostra `GO (simulado)`
  --recorded            com --check (approve.2): decisão GO|NO-GO registrada
                        sobre o acceptance atual
```

## `.swarm/motor/comandos/cs-estado` — estado, máquinas e processo

#### `cs-estado`

```text
usage: cs-estado [-h] [--root ROOT] [--actor ACTOR]
                 {inicializar,adicionar,epico,feature,historia,criar,iniciar,promover,planejar,mover,pausar,fechar,reabrir,buscar,mostrar,arvore,conferir,migrar,sprint,sessao,preparar,despachar,entregar,devolver,verificar,revisar,aceitar,rejeitar,repetir,escalar,bloquear,redirecionar,abster,delegar,emendar,instruir,descartar,reverificar,dispensar-verificacao,versao,reconhecer-legado,perguntar,consultar,status,quadro,proximo,validar,porque,autonomia} ...

cs-estado — único dono das transições (épico, feature, sprint, story, sessão
M1, delegação M2, task M3, consulta M4).

positional arguments:
  {inicializar,adicionar,epico,feature,historia,criar,iniciar,promover,planejar,mover,pausar,fechar,reabrir,buscar,mostrar,arvore,conferir,migrar,sprint,sessao,preparar,despachar,entregar,devolver,verificar,revisar,aceitar,rejeitar,repetir,escalar,bloquear,redirecionar,abster,delegar,emendar,instruir,descartar,reverificar,dispensar-verificacao,versao,reconhecer-legado,perguntar,consultar,status,quadro,proximo,validar,porque,autonomia}
    criar               cria item da árvore (saída: `criado <ID> em
                        <caminho>`)
    mostrar             SÓ LEITURA: Markdown do item (id ou id anterior):
                        título, agente, escopo, critérios, estado, histórico
    conferir            SÓ LEITURA: DoR/pré-condições do item (exit 0 pronto,
                        1 lista o que falta)
    migrar              state-tree: board plano → árvore; state-format: estado
                        .json5 → .json (um evento); item-status: grava o
                        status derivado em cada item (sem evento)
    versao              SÓ LEITURA: versão do harness instalado
                        (MANIFEST.json5) e da skill que o gerou (run.json5)
    reconhecer-legado   HUMANO: reconhece na cadeia o histórico de motor
                        antigo/hotfix (validate --strict)
    perguntar           faixa consulta: delegação SÓ LEITURA a um
                        especialista, sem task/story
    validar             SÓ LEITURA: o mesmo validador de cs-harness validate
                        (exit 1 se reprovar)

options:
  --root ROOT
  --actor ACTOR
```

#### `cs-estado inicializar`

```text
usage: cs-estado inicializar [-h]

options:
```

#### `cs-estado adicionar`

```text
usage: cs-estado adicionar [-h] {epico,feature,sprint,historia,tarefa} ...

positional arguments:
  {epico,feature,sprint,historia,tarefa}

options:
```

#### `cs-estado adicionar epico`

```text
usage: cs-estado adicionar epico [-h] --titulo TITULO --objetivo OBJETIVO
                                 [--metrica METRICA]

options:
  --titulo TITULO
  --objetivo OBJETIVO
  --metrica METRICA
```

#### `cs-estado adicionar feature`

```text
usage: cs-estado adicionar feature [-h] --epico EPICO --titulo TITULO
                                   [--spec SPEC] [--aceite ACEITE]
                                   [--arquivo-aceite ARQUIVO_ACEITE]

options:
  --epico EPICO
  --titulo TITULO
  --spec SPEC
  --aceite ACEITE
  --arquivo-aceite ARQUIVO_ACEITE
```

#### `cs-estado adicionar sprint`

```text
usage: cs-estado adicionar sprint [-h] --meta META [--orcamento ORCAMENTO]

options:
  --meta META
  --orcamento ORCAMENTO
```

#### `cs-estado adicionar historia`

```text
usage: cs-estado adicionar historia [-h] --tipo {us,bug,fix}
                                    [--feature FEATURE] --titulo TITULO
                                    [--como COMO] [--quero QUERO]
                                    [--para PARA] [--reproducao REPRODUCAO]
                                    [--severidade SEVERIDADE]
                                    [--ambiente AMBIENTE] [--corrige CORRIGE]
                                    [--teste TESTE] [--regressao REGRESSAO]
                                    [--reabre REABRE] [--criterio CRITERIO]
                                    [--repro REPRO]

options:
  --tipo {us,bug,fix}
  --feature FEATURE
  --titulo TITULO
  --como COMO
  --quero QUERO
  --para PARA
  --reproducao REPRODUCAO
  --severidade SEVERIDADE
  --ambiente AMBIENTE
  --corrige CORRIGE
  --teste TESTE
  --regressao REGRESSAO
  --reabre REABRE
  --criterio CRITERIO
  --repro REPRO
```

#### `cs-estado adicionar tarefa`

```text
usage: cs-estado adicionar tarefa [-h] [--rapida]
                                  [--tipo-de-trabalho {us,bug,fix}]
                                  [--from FROM] [--id ID]
                                  [--historia HISTORIA] [--agent AGENT]
                                  [--titulo TITULO] [--meta META]
                                  [--tipo TIPO] [--sprint SPRINT]
                                  [--sessao SESSAO] [--classe CLASSE]
                                  [--onda ONDA] [--depende-de DEPENDE_DE]
                                  [--caminho-permitido CAMINHO_PERMITIDO]
                                  [--caminho-protegido CAMINHO_PROTEGIDO]
                                  [--verificacao VERIFICACAO] [--ac AC]
                                  [--ref REF] [--fora FORA]
                                  [--subtarefa SUBTAREFA]
                                  [--premissa PREMISSA] [--hot-path]
                                  [--security-gate] [--somente-leitura]
                                  [--pronto]

options:
  --rapida              faixa avulsa: sessão trivial|pequena, story implícita
                        STORY-AVULSA-<sessão>, já BRIEFED
  --tipo-de-trabalho {us,bug,fix}
                        tipo da task avulsa (padrão us)
  --from FROM           brief em JSON5 (brief-schema.json5)
  --id ID
  --historia HISTORIA
  --agent AGENT
  --titulo TITULO
  --meta META
  --tipo TIPO
  --sprint SPRINT
  --sessao SESSAO
  --classe CLASSE
  --onda ONDA
  --depende-de DEPENDE_DE
  --caminho-permitido CAMINHO_PERMITIDO
  --caminho-protegido CAMINHO_PROTEGIDO
  --verificacao VERIFICACAO
  --ac AC               'AC-
                        n|critério|verification_command|test:<id>|reviewer'
  --ref REF
  --fora FORA
  --subtarefa SUBTAREFA
  --premissa PREMISSA
  --hot-path
  --security-gate
  --somente-leitura
  --pronto
```

#### `cs-estado epico`

```text
usage: cs-estado epico [-h] --id ID [--motivo MOTIVO] [--dry-run]
                       {ativar,concluir,descartar}

positional arguments:
  {ativar,concluir,descartar}

options:
  --id ID
  --motivo MOTIVO
  --dry-run
```

#### `cs-estado feature`

```text
usage: cs-estado feature [-h] --id ID [--motivo MOTIVO] [--dry-run]
                         {pronto,iniciar,concluir,descartar}

positional arguments:
  {pronto,iniciar,concluir,descartar}

options:
  --id ID
  --motivo MOTIVO
  --dry-run
```

#### `cs-estado historia`

```text
usage: cs-estado historia [-h] --id ID [--motivo MOTIVO] [--dry-run]
                          {pronto,iniciar,revisar,concluir,rejeitar,reenfileirar}

positional arguments:
  {pronto,iniciar,revisar,concluir,rejeitar,reenfileirar}

options:
  --id ID
  --motivo MOTIVO
  --dry-run
```

#### `cs-estado criar`

```text
usage: cs-estado criar [-h] {epico,sprint,feature,tarefa,historia} ...

positional arguments:
  {epico,sprint,feature,tarefa,historia}

options:
```

#### `cs-estado criar epico`

```text
usage: cs-estado criar epico [-h] --titulo TITULO --objetivo OBJETIVO
                             [--metrica METRICA] [--dry-run]

options:
  --titulo TITULO
  --objetivo OBJETIVO
  --metrica METRICA
  --dry-run            mostra {ids, criar, mover, eventos} em JSON e não
                       escreve nada
```

#### `cs-estado criar sprint`

```text
usage: cs-estado criar sprint [-h] --meta META [--epico EPICO] [--dry-run]

options:
  --meta META
  --epico EPICO
  --dry-run      mostra {ids, criar, mover, eventos} em JSON e não escreve
                 nada
```

#### `cs-estado criar feature`

```text
usage: cs-estado criar feature [-h] --titulo TITULO [--sprint SPRINT]
                               [--backlog] --aceite ACEITE [--dry-run]

options:
  --titulo TITULO
  --sprint SPRINT
  --backlog
  --aceite ACEITE
  --dry-run        mostra {ids, criar, mover, eventos} em JSON e não escreve
                   nada
```

#### `cs-estado criar tarefa`

```text
usage: cs-estado criar tarefa [-h] --tipo {US,BUG,FIX,CHORE} --titulo TITULO
                              [--caminho-permitido CAMINHO_PERMITIDO]
                              [--verificacao VERIFICACAO] [--como AS_A]
                              [--quero I_WANT] [--para SO_THAT]
                              [--repro REPRO] [--reproducao FAILING_TEST]
                              [--motivo REASON] [--corrige CORRIGE]
                              [--teste TESTE] [--criterio CRITERIO]
                              --agent AGENT [--feature FEATURE]
                              [--sprint SPRINT] [--historia HISTORIA]
                              [--avulsa] [--backlog] [--dry-run]

options:
  --tipo {US,BUG,FIX,CHORE}
  --titulo TITULO
  --caminho-permitido CAMINHO_PERMITIDO
  --verificacao VERIFICACAO
  --como AS_A
  --quero I_WANT
  --para SO_THAT
  --repro REPRO
  --reproducao FAILING_TEST
  --motivo REASON
  --corrige CORRIGE
  --teste TESTE
  --criterio CRITERIO
  --agent AGENT
  --feature FEATURE
  --sprint SPRINT
  --historia HISTORIA
  --avulsa
  --backlog
  --dry-run             mostra {ids, criar, mover, eventos} em JSON e não
                        escreve nada
```

#### `cs-estado criar historia`

```text
usage: cs-estado criar historia [-h] --tipo {US,BUG,FIX,CHORE} --titulo TITULO
                                [--caminho-permitido CAMINHO_PERMITIDO]
                                [--verificacao VERIFICACAO] [--como AS_A]
                                [--quero I_WANT] [--para SO_THAT]
                                [--repro REPRO] [--reproducao FAILING_TEST]
                                [--motivo REASON] [--corrige CORRIGE]
                                [--teste TESTE] [--criterio CRITERIO]
                                --feature FEATURE --agents AGENTS [--dry-run]

options:
  --tipo {US,BUG,FIX,CHORE}
  --titulo TITULO
  --caminho-permitido CAMINHO_PERMITIDO
  --verificacao VERIFICACAO
  --como AS_A
  --quero I_WANT
  --para SO_THAT
  --repro REPRO
  --reproducao FAILING_TEST
  --motivo REASON
  --corrige CORRIGE
  --teste TESTE
  --criterio CRITERIO
  --feature FEATURE
  --agents AGENTS
  --dry-run             mostra {ids, criar, mover, eventos} em JSON e não
                        escreve nada
```

Formatos do test-id de `--reproducao`/`--teste` (vale também em `criar tarefa`; resolvido pela stack do alvo; só vale teste que EXECUTOU): pytest `tests/test_x.py::test_total`, unittest pontilhado `tests.test_x.XTest.test_total`, .NET pontilhado `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` (só em alvo .NET, com `.sln`/`.csproj`; roda `dotnet test --filter FullyQualifiedName~<id>`) ou `cmd:<comando>`. Se o alvo tem as duas stacks o id pontilhado é ambíguo e o DoR pede `cmd:`.

#### `cs-estado iniciar`

```text
usage: cs-estado iniciar [-h] [--dry-run] id

positional arguments:
  id

options:
  --dry-run
```

#### `cs-estado promover`

```text
usage: cs-estado promover [-h] [--dry-run] id

positional arguments:
  id

options:
  --dry-run
```

#### `cs-estado planejar`

```text
usage: cs-estado planejar [-h] --sprint SPRINT [--dry-run] id

positional arguments:
  id

options:
  --sprint SPRINT
  --dry-run
```

#### `cs-estado mover`

```text
usage: cs-estado mover [-h] [--to TO] [--avulsa] [--dry-run] id

positional arguments:
  id

options:
  --to TO
  --avulsa
  --dry-run
```

#### `cs-estado pausar`

```text
usage: cs-estado pausar [-h] --motivo MOTIVO [--dry-run] id

positional arguments:
  id

options:
  --motivo MOTIVO
  --dry-run
```

#### `cs-estado fechar`

```text
usage: cs-estado fechar [-h] --resumo RESUMO [--devolver] [--motivo MOTIVO]
                        [--dry-run]
                        id

positional arguments:
  id

options:
  --resumo RESUMO
  --devolver
  --motivo MOTIVO
  --dry-run
```

#### `cs-estado reabrir`

```text
usage: cs-estado reabrir [-h] --motivo MOTIVO [--dry-run] id

positional arguments:
  id

options:
  --motivo MOTIVO
  --dry-run
```

#### `cs-estado buscar`

```text
usage: cs-estado buscar [-h] text

positional arguments:
  text

options:
```

#### `cs-estado mostrar`

```text
usage: cs-estado mostrar [-h] id

positional arguments:
  id

options:
```

#### `cs-estado arvore`

```text
usage: cs-estado arvore [-h] [--json]

options:
  --json
```

#### `cs-estado conferir`

```text
usage: cs-estado conferir [-h] id

positional arguments:
  id

options:
```

#### `cs-estado migrar`

```text
usage: cs-estado migrar [-h] [--dry-run] {state-tree,state-format,item-status}

positional arguments:
  {state-tree,state-format,item-status}

options:
  --dry-run             state-format/item-status: lista o que muda e não
                        escreve nada
```

#### `cs-estado sprint`

```text
usage: cs-estado sprint [-h] [--id ID] [--meta META] [--orcamento ORCAMENTO]
                        [--historias HISTORIAS] [--adicionar ADICIONAR]
                        [--motivo MOTIVO]
                        {planejar,iniciar,revisar,fechar}

positional arguments:
  {planejar,iniciar,revisar,fechar}

options:
  --id ID
  --meta META
  --orcamento ORCAMENTO
  --historias HISTORIAS
  --adicionar ADICIONAR
  --motivo MOTIVO
```

#### `cs-estado sessao`

```text
usage: cs-estado sessao [-h] [--pedido PEDIDO] [--modo {assistido,autonomo}]
                        [--classe CLASSE] [--porque PORQUE]
                        [--premissa PREMISSA] [--nota NOTA] [--por POR]
                        [--veredito VEREDITO] [--achados ACHADOS]
                        {iniciar,triar,confirmar,responder,planejar,executar,replanejar,verificar,revisar,relatorio,fechar,status}

positional arguments:
  {iniciar,triar,confirmar,responder,planejar,executar,replanejar,verificar,revisar,relatorio,fechar,status}

options:
  --pedido PEDIDO
  --modo {assistido,autonomo}
  --classe CLASSE
  --porque PORQUE
  --premissa PREMISSA
  --nota NOTA
  --por POR
  --veredito VEREDITO
  --achados ACHADOS
```

#### `cs-estado preparar`

```text
usage: cs-estado preparar [-h] [--tarefa TAREFA] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
```

#### `cs-estado despachar`

```text
usage: cs-estado despachar [-h] [--tarefa TAREFA] [--modelo MODELO]
                           [--tool-use-id TOOL_USE_ID] [--manual]
                           [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --modelo MODELO
  --tool-use-id TOOL_USE_ID
                        id do tool_use do Agent que lançou o subagente (o hook
                        pre-agent passa); sem ele (e sem --manual) o CLI
                        recusa: despache pela ferramenta Agent com o id da
                        delegação na description
  --manual              plataforma SEM hook pre-agent (Cursor, Copilot,
                        Codex): declara a execução do subagente; grava
                        tool_use_id manual:<timestamp> e dispatch_origin
                        manual (no Claude Code o guard bloqueia: use a
                        ferramenta Agent)
```

#### `cs-estado entregar`

```text
usage: cs-estado entregar [-h] [--tarefa TAREFA]
                          [--arquivos-alterados ARQUIVOS_ALTERADOS]
                          [--check CHECK] [--risco RISCO]
                          [--handoff-notes HANDOFF_NOTES] [--from FROM]
                          [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --arquivos-alterados ARQUIVOS_ALTERADOS
  --check CHECK
  --risco RISCO
  --handoff-notes HANDOFF_NOTES
  --from FROM
```

#### `cs-estado devolver`

```text
usage: cs-estado devolver [-h] [--tarefa TAREFA] [--motivo MOTIVO] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --motivo MOTIVO
```

#### `cs-estado verificar`

```text
usage: cs-estado verificar [-h] [--tarefa TAREFA] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
```

#### `cs-estado revisar`

```text
usage: cs-estado revisar [-h] [--tarefa TAREFA] --por POR --veredito VEREDITO
                         [--achados ACHADOS]
                         [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --por POR
  --veredito VEREDITO
  --achados ACHADOS
```

#### `cs-estado aceitar`

```text
usage: cs-estado aceitar [-h] [--tarefa TAREFA] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
```

#### `cs-estado rejeitar`

```text
usage: cs-estado rejeitar [-h] [--tarefa TAREFA] [--motivo MOTIVO] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --motivo MOTIVO
```

#### `cs-estado repetir`

```text
usage: cs-estado repetir [-h] [--tarefa TAREFA] [--achados ACHADOS]
                         [--decisao DECISAO]
                         [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --achados ACHADOS
  --decisao DECISAO  decisão do humano ao retomar/trocar de agente uma
                     delegação ESCALATED/ABSTAINED
```

#### `cs-estado escalar`

```text
usage: cs-estado escalar [-h] [--tarefa TAREFA] [--motivo MOTIVO] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --motivo MOTIVO
```

#### `cs-estado bloquear`

```text
usage: cs-estado bloquear [-h] [--tarefa TAREFA] [--motivo MOTIVO] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --motivo MOTIVO
```

#### `cs-estado redirecionar`

```text
usage: cs-estado redirecionar [-h] [--tarefa TAREFA] [--motivo MOTIVO]
                              [--decisao DECISAO] --agent AGENT
                              [--caminho-permitido CAMINHO_PERMITIDO]
                              [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --motivo MOTIVO
  --decisao DECISAO     decisão do humano ao retomar/trocar de agente uma
                        delegação ESCALATED/ABSTAINED
  --agent AGENT
  --caminho-permitido CAMINHO_PERMITIDO
```

#### `cs-estado abster`

```text
usage: cs-estado abster [-h] [--tarefa TAREFA] [--motivo MOTIVO] [--kind KIND]
                        [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --motivo MOTIVO
  --kind KIND
```

#### `cs-estado delegar`

```text
usage: cs-estado delegar [-h] [--tarefa TAREFA] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
```

#### `cs-estado emendar`

```text
usage: cs-estado emendar [-h] [--tarefa TAREFA] --campo CAMPO --depois DEPOIS
                         --motivo MOTIVO [--achado-por ACHADO_POR]
                         [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --campo CAMPO
  --depois DEPOIS       valor em JSON5 (ou texto simples)
  --motivo MOTIVO
  --achado-por ACHADO_POR
```

#### `cs-estado instruir`

```text
usage: cs-estado instruir [-h] [--tarefa TAREFA]
                          [--fase {implement,verify,review}] [--agent AGENT]
                          [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --fase {implement,verify,review}
  --agent AGENT
```

#### `cs-estado descartar`

```text
usage: cs-estado descartar [-h] [--tarefa TAREFA] [--id ID] [--motivo MOTIVO]
                           [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --id ID          id da task ou da delegação (sinônimo de --task)
  --motivo MOTIVO
```

#### `cs-estado reverificar`

```text
usage: cs-estado reverificar [-h] [--tarefa TAREFA] [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
```

#### `cs-estado dispensar-verificacao`

```text
usage: cs-estado dispensar-verificacao [-h] [--tarefa TAREFA] [--por POR]
                                       [--evidencia EVIDENCIA]
                                       [--motivo MOTIVO]
                                       [task_pos]

positional arguments:
  task_pos

options:
  --tarefa TAREFA
  --por POR             o HUMANO que assume a exceção (nunca o orquestrador
                        nem um agente do time)
  --evidencia EVIDENCIA
                        saída do verify mostrando a falha de AMBIENTE
                        (ferramenta/módulo ausente)
  --motivo MOTIVO
```

#### `cs-estado versao`

```text
usage: cs-estado versao [-h]

options:
```

#### `cs-estado reconhecer-legado`

```text
usage: cs-estado reconhecer-legado [-h] --motivo MOTIVO

options:
  --motivo MOTIVO
```

#### `cs-estado perguntar`

```text
usage: cs-estado perguntar [-h] [--caminhos CAMINHOS [CAMINHOS ...]]
                           agent question

positional arguments:
  agent
  question

options:
  --caminhos CAMINHOS [CAMINHOS ...]
                        globs onde o especialista deve olhar
```

#### `cs-estado consultar`

```text
usage: cs-estado consultar [-h] --id ID [--motivo MOTIVO] {cancelar}

positional arguments:
  {cancelar}

options:
  --id ID
  --motivo MOTIVO
```

#### `cs-estado status`

```text
usage: cs-estado status [-h] [--tarefa TAREFA]

options:
  --tarefa TAREFA
```

#### `cs-estado quadro`

```text
usage: cs-estado quadro [-h] [--json]

options:
  --json      JSON puro (todo item é um dict com id)
```

#### `cs-estado proximo`

```text
usage: cs-estado proximo [-h]

options:
```

#### `cs-estado validar`

```text
usage: cs-estado validar [-h] [--estrito] [--permitir-vazio]

options:
  --estrito
  --permitir-vazio
```

#### `cs-estado porque`

```text
usage: cs-estado porque [-h] id

positional arguments:
  id

options:
```

#### `cs-estado autonomia`

```text
usage: cs-estado autonomia [-h] [--feature FEATURE] [--historia HISTORIA]
                           [--spec SPEC] [--aceite ACEITE]
                           [--arquivo-aceite ARQUIVO_ACEITE] [--classe CLASSE]
                           [--orcamento ORCAMENTO] [--usd USD]
                           [--motivo MOTIVO] [--decisao DECISAO]
                           {iniciar,status,parar,relatorio,gasto,retomar}

positional arguments:
  {iniciar,status,parar,relatorio,gasto,retomar}

options:
  --feature FEATURE
  --historia HISTORIA
  --spec SPEC
  --aceite ACEITE
  --arquivo-aceite ARQUIVO_ACEITE
  --classe CLASSE
  --orcamento ORCAMENTO
  --usd USD
  --motivo MOTIVO
  --decisao DECISAO     resume: a decisão do humano que destrava o mandato
                        ESCALATED
```

## `.swarm/motor/comandos/cs-memoria` — memória e lições

#### `cs-memoria`

```text
usage: cs-memoria [-h] [--root ROOT]
                  {adicionar,registrar-licao,retirar,injetar,arquivar,conferir,buscar,revalidar,consolidar,estatisticas,caderno} ...

memória do harness (BM25, stdlib)

positional arguments:
  {adicionar,registrar-licao,retirar,injetar,arquivar,conferir,buscar,revalidar,consolidar,estatisticas,caderno}
    adicionar           entrada semântica (--texto) ou lição de agente
                        (--agent --rule)
    registrar-licao     correção humana → lição de quem errou (--fault
                        agent|brief)
    retirar             retrata uma lição (exige --motivo; nunca mais
                        injetada)
    injetar             lições do agente para o escopo (≤5, ≤1.500 chars; sem
                        archived/stale)
    arquivar            aplica decaimento e teto (idempotente)
    conferir            lições × arquivos alterados → checklist ≤5; executa
                        checks
    caderno             regenera o bloco do caderno (.claude/agent-
                        memory/<agente>/MEMORY.md) ou, com --check, confere
                        (desatualizado = aviso; adulterado/ausente = exit 1)

options:
  --root ROOT
```

#### `cs-memoria adicionar`

```text
usage: cs-memoria adicionar [-h] [--kind {fact,lesson,decision,term,rule}]
                            [--texto TEXT] [--rule RULE] [--porque WHY]
                            [--check CHECK] [--escopo SCOPE]
                            [--caminhos PATHS] [--tag TAG]
                            [--evidence-file EVIDENCE_FILE] [--tarefa TASK]
                            [--fato FACT] [--commit COMMIT]
                            [--founder FOUNDER] [--agent AGENT]
                            [--source {human,review,reject,brief}] [--promote]

options:
  --kind {fact,lesson,decision,term,rule}
  --texto TEXT
  --rule RULE
  --porque WHY
  --check CHECK         comando que prova a lição (executado no verify)
  --escopo SCOPE
  --caminhos PATHS
  --tag TAG
  --evidence-file EVIDENCE_FILE
  --tarefa TASK
  --fato FACT
  --commit COMMIT
  --founder FOUNDER
  --agent AGENT
  --source {human,review,reject,brief}
  --promote
```

#### `cs-memoria registrar-licao`

```text
usage: cs-memoria registrar-licao [-h] --agent AGENT --errado WRONG
                                  --certo RIGHT --porque WHY
                                  [--caminhos PATHS] [--check CHECK]
                                  [--evidencia EVIDENCE]
                                  [--fault {agent,brief}] [--supersedes ID]
                                  [--dry-run]

options:
  --agent AGENT         o agente que executou a task
  --errado WRONG
  --certo RIGHT
  --porque WHY
  --caminhos PATHS
  --check CHECK
  --evidencia EVIDENCE  arquivo:linha (fingerprint p/ obsolescência)
  --fault {agent,brief}
                        quem errou: agent (a task mandou X e o agente fez Y ⇒
                        lição e caderno do agente; padrão) | brief (a task
                        mandou X e o agente fez X ⇒ lição do lead,
                        source=brief)
  --supersedes ID       refina a lição ID (ela vira superseded e nunca mais é
                        injetada)
  --dry-run             prévia: mostra a lição formulada e NÃO grava nada
```

#### `cs-memoria retirar`

```text
usage: cs-memoria retirar [-h] [--motivo REASON] [--agent AGENT] id

positional arguments:
  id

options:
  --motivo REASON
  --agent AGENT
```

#### `cs-memoria injetar`

```text
usage: cs-memoria injetar [-h] --agent AGENT [--caminhos PATHS]
                          [--titulo TITLE] [--json]

options:
  --agent AGENT
  --caminhos PATHS
  --titulo TITLE
  --json
```

#### `cs-memoria arquivar`

```text
usage: cs-memoria arquivar [-h]

options:
```

#### `cs-memoria conferir`

```text
usage: cs-memoria conferir [-h] --agent AGENT [--files FILES] [--no-run]

options:
  --agent AGENT
  --files FILES
  --no-run
```

#### `cs-memoria buscar`

```text
usage: cs-memoria buscar [-h] [-k K] [--caminhos PATHS] [--kind KIND]
                         [--agent AGENT] [--include-stale] [--json]
                         query

positional arguments:
  query

options:
  -k K
  --caminhos PATHS
  --kind KIND
  --agent AGENT
  --include-stale
  --json
```

#### `cs-memoria revalidar`

```text
usage: cs-memoria revalidar [-h]

options:
```

#### `cs-memoria consolidar`

```text
usage: cs-memoria consolidar [-h] [--tarefa TASK] [--agent AGENT]

options:
  --tarefa TASK
  --agent AGENT
```

#### `cs-memoria estatisticas`

```text
usage: cs-memoria estatisticas [-h]

options:
```

#### `cs-memoria caderno`

```text
usage: cs-memoria caderno [-h] [--agent AGENT] [--check] [--json]

options:
  --agent AGENT  só este agente (padrão: todo agente do time com lição ou
                 caderno)
  --check        só confere; não grava
  --json
```

## `.swarm/motor/comandos/cs-sessao` — sessão

#### `cs-sessao`

```text
usage: cs-sessao [-h] [--root ROOT] {salvar,carregar} ...

positional arguments:
  {salvar,carregar}

options:
  --root ROOT
```

#### `cs-sessao salvar`

```text
usage: cs-sessao salvar [-h] [--feito DID] [--proximo NEXT_]
                        [--bloqueado BLOCKED] [--decisao DECISION] [--commit]
                        [--check]

options:
  --feito DID
  --proximo NEXT_
  --bloqueado BLOCKED
  --decisao DECISION
  --commit
  --check              só confere se o save existe e o carimbo bate (exit 0/1)
```

Na árvore de estado, `--feito`/`--proximo`/`--bloqueado`/`--decisao` ficam no carimbo da sessão (campos did, next, blocked e decision) e o `carregar` mostra did, next, blocked e decision antes dos 8 blocos.

#### `cs-sessao carregar`

```text
usage: cs-sessao carregar [-h] [--brief]

options:
  --brief     saída JSON para o hook SessionStart
```

## `.swarm/motor/comandos/cs-rota` — roteador de modelos

#### `cs-rota`

```text
usage: cs-rota [-h] [--root ROOT]
               {recomendar,sobrepor,resultado,anular,estatisticas} ...

positional arguments:
  {recomendar,sobrepor,resultado,anular,estatisticas}
    resultado           registra outcome manual (sem procedência não treina)

options:
  --root ROOT
```

#### `cs-rota recomendar`

```text
usage: cs-rota recomendar [-h] [--act ACT] id

positional arguments:
  id

options:
  --act ACT
```

#### `cs-rota sobrepor`

```text
usage: cs-rota sobrepor [-h] --modelo MODEL --motivo REASON id

positional arguments:
  id

options:
  --modelo MODEL
  --motivo REASON
```

#### `cs-rota resultado`

```text
usage: cs-rota resultado [-h] [--sucesso] [--procedencia PROCEDENCIA] id

positional arguments:
  id

options:
  --sucesso
  --procedencia PROCEDENCIA
```

#### `cs-rota anular`

```text
usage: cs-rota anular [-h] --at AT --motivo MOTIVO

options:
  --at AT
  --motivo MOTIVO
```

#### `cs-rota estatisticas`

```text
usage: cs-rota estatisticas [-h]

options:
```

## `.swarm/motor/comandos/cs-autonomo` — modo autônomo (atos humanos só no terminal)

#### `cs-autonomo`

```text
usage: cs-autonomo [-h] [--root ROOT] [--actor ACTOR]
                   {propor,senha,conferir,aprovar,emendar,abortar,parar,resolver,avancar,status,planejar,refletir,orfao,revisao-final,escalar,pausar,retomar,gastar,relatorio} ...

piloto do modo autônomo (mandato M5)

positional arguments:
  {propor,senha,conferir,aprovar,emendar,abortar,parar,resolver,avancar,status,planejar,refletir,orfao,revisao-final,escalar,pausar,retomar,gastar,relatorio}

options:
  --root ROOT
  --actor ACTOR
```

#### `cs-autonomo propor`

```text
usage: cs-autonomo propor [-h] [--feature FEATURE] [--sprint SPRINT]
                          [--spec SPEC] [--objetivo OBJETIVO] [--nos NOS]
                          [--criterio CRITERIO] [--regressao REGRESSAO]
                          [--classe CLASSE] [--gate GATE]
                          [--rigor {lean,standard,paranoid}]

options:
  --feature FEATURE
  --sprint SPRINT
  --spec SPEC
  --objetivo OBJETIVO
  --nos NOS
  --criterio CRITERIO
  --regressao REGRESSAO
  --classe CLASSE
  --gate GATE
  --rigor {lean,standard,paranoid}
```

#### `cs-autonomo senha`

```text
usage: cs-autonomo senha [-h] {definir}

positional arguments:
  {definir}

options:
```

#### `cs-autonomo conferir`

```text
usage: cs-autonomo conferir [-h]

options:
```

#### `cs-autonomo aprovar`

```text
usage: cs-autonomo aprovar [-h] [--por POR] [--orcamento ORCAMENTO]

options:
  --por POR
  --orcamento ORCAMENTO
```

#### `cs-autonomo emendar`

```text
usage: cs-autonomo emendar [-h] [--por POR] [--orcamento ORCAMENTO]
                           [--motivo MOTIVO]

options:
  --por POR
  --orcamento ORCAMENTO
  --motivo MOTIVO
```

#### `cs-autonomo abortar`

```text
usage: cs-autonomo abortar [-h] [--por POR] [--motivo MOTIVO]

options:
  --por POR
  --motivo MOTIVO
```

#### `cs-autonomo parar`

```text
usage: cs-autonomo parar [-h] [--por POR] [--motivo MOTIVO]

options:
  --por POR
  --motivo MOTIVO
```

#### `cs-autonomo resolver`

```text
usage: cs-autonomo resolver [-h] --escolha ESCOLHA [--por POR]
                            [--decisao DECISAO] [--agent AGENT]
                            [--escalada ESCALADA]

options:
  --escolha ESCOLHA
  --por POR
  --decisao DECISAO
  --agent AGENT
  --escalada ESCALADA
```

#### `cs-autonomo avancar`

```text
usage: cs-autonomo avancar [-h] [--json]

options:
  --json
```

#### `cs-autonomo status`

```text
usage: cs-autonomo status [-h] [--json] [--brief]

options:
  --json
  --brief
```

#### `cs-autonomo planejar`

```text
usage: cs-autonomo planejar [-h]
                            {adicionar-no,editar-no,reiniciar,submeter} ...

positional arguments:
  {adicionar-no,editar-no,reiniciar,submeter}

options:
```

#### `cs-autonomo planejar adicionar-no`

```text
usage: cs-autonomo planejar adicionar-no [-h] --id ID [--tipo {US,BUG,FIX}]
                                         [--agent AGENT] [--titulo TITULO]
                                         [--caminho CAMINHO] [--deps DEPS]
                                         [--cobre COBRE]
                                         [--verificacao VERIFICACAO]
                                         [--teste TESTE]

options:
  --id ID
  --tipo {US,BUG,FIX}
  --agent AGENT
  --titulo TITULO
  --caminho CAMINHO
  --deps DEPS
  --cobre COBRE
  --verificacao VERIFICACAO
  --teste TESTE
```

#### `cs-autonomo planejar editar-no`

```text
usage: cs-autonomo planejar editar-no [-h] --id ID [--tipo {US,BUG,FIX}]
                                      [--agent AGENT] [--titulo TITULO]
                                      [--caminho CAMINHO] [--deps DEPS]
                                      [--cobre COBRE]
                                      [--verificacao VERIFICACAO]
                                      [--teste TESTE]

options:
  --id ID
  --tipo {US,BUG,FIX}
  --agent AGENT
  --titulo TITULO
  --caminho CAMINHO
  --deps DEPS
  --cobre COBRE
  --verificacao VERIFICACAO
  --teste TESTE
```

#### `cs-autonomo planejar reiniciar`

```text
usage: cs-autonomo planejar reiniciar [-h]

options:
```

#### `cs-autonomo planejar submeter`

```text
usage: cs-autonomo planejar submeter [-h] [--motivo MOTIVO]
                                     [--evidencia EVIDENCIA]

options:
  --motivo MOTIVO
  --evidencia EVIDENCIA
```

#### `cs-autonomo refletir`

```text
usage: cs-autonomo refletir [-h] [--texto TEXTO] [--evidencia EVIDENCIA] task

positional arguments:
  task

options:
  --texto TEXTO
  --evidencia EVIDENCIA
```

#### `cs-autonomo orfao`

```text
usage: cs-autonomo orfao [-h] task

positional arguments:
  task

options:
```

#### `cs-autonomo revisao-final`

```text
usage: cs-autonomo revisao-final [-h] --por POR --veredito VEREDITO
                                 [--achados ACHADOS]

options:
  --por POR
  --veredito VEREDITO
  --achados ACHADOS
```

#### `cs-autonomo escalar`

```text
usage: cs-autonomo escalar [-h] --condicao CONDICAO [--evidencia EVIDENCIA]
                           [--no NO]

options:
  --condicao CONDICAO
  --evidencia EVIDENCIA
  --no NO
```

#### `cs-autonomo pausar`

```text
usage: cs-autonomo pausar [-h] [--motivo MOTIVO]

options:
  --motivo MOTIVO
```

#### `cs-autonomo retomar`

```text
usage: cs-autonomo retomar [-h]

options:
```

#### `cs-autonomo gastar`

```text
usage: cs-autonomo gastar [-h] --usd USD

options:
  --usd USD
```

#### `cs-autonomo relatorio`

```text
usage: cs-autonomo relatorio [-h] [--json]

options:
  --json
```
<!-- cli:fim -->

## `.swarm/motor/comandos/cs-pre-commit`

Script `sh` sem argumentos (template em `scripts/harness/templates/bin/`), instalado como hook
`pre-commit` do git com `cs.py harness install --git-hook`. Roda o validador do estado
(`.swarm/motor/harness/validate.py --root <raiz>`) e depois `guard.py check-diff --staged` (arquivos staged ×
território). É o enforcement **E2** (depois do fato) para plataformas sem hook.

## Alvos `make` (`.swarm/motor/atalhos.mk`)

Camada fina: cada alvo chama o script e nada mais. Variáveis: `ID=<task>`, `FEAT=<feature>`, `Q=<consulta>`,
`ARGS='<flags>'`. Alvo cujo nome já existe no Makefile do alvo ganha prefixo `cs-` (o `Makefile` da raiz só recebe o `include` com `harness install --makefile`; sem ele, `make -f .swarm/motor/atalhos.mk <alvo>`).

| Alvo | Executa |
|---|---|
| `proximo-passo` | `cs-estado proximo` |
| `quadro-de-trabalho` | `cs-estado quadro` |
| `criar-epico` / `criar-sprint` / `criar-feature` / `criar-historia` / `criar-tarefa` | `cs-estado criar epico $(ARGS)` / `cs-estado criar sprint $(ARGS)` / `cs-estado criar feature $(ARGS)` / `cs-estado criar historia $(ARGS)` / `cs-estado criar tarefa $(ARGS)` |
| `planejar-item-na-sprint` | `cs-estado planejar $(ARGS)` (`ARGS='<id> --sprint SPR-nnn'`) |
| `iniciar-sprint` / `revisar-sprint` / `fechar-sprint` | `cs-estado sprint iniciar $(ARGS)` / `cs-estado sprint revisar $(ARGS)` / `cs-estado sprint fechar $(ARGS)` |
| `gerar-instrucao-da-tarefa ID=` | `cs-estado instruir --tarefa $(ID) $(ARGS)` |
| `despachar-tarefa ID=` | `cs-estado despachar --tarefa $(ID) --manual $(ARGS)` (plataforma sem hook `pre-agent`; no Claude Code despache pela ferramenta Agent) |
| `verificar-tarefa ID=` | `cs-estado verificar --tarefa $(ID)` |
| `revisar-tarefa ID=` | `cs-estado revisar --tarefa $(ID) $(ARGS)` |
| `aceitar-tarefa ID=` | `cs-estado aceitar --tarefa $(ID)` |
| `rejeitar-tarefa ID=` | `cs-estado rejeitar --tarefa $(ID) $(ARGS)` |
| `abster-se-da-tarefa ID=` | `cs-estado abster --tarefa $(ID) $(ARGS)` |
| `salvar-sessao` / `carregar-sessao` | `cs-sessao salvar $(ARGS)` / `cs-sessao carregar` |
| `buscar-na-memoria Q=` | `cs-memoria buscar "$(Q)"` |
| `iniciar-autonomia FEAT=` | `cs-estado autonomia iniciar --feature $(FEAT) $(ARGS)` |
| `status-autonomia` | `cs-estado autonomia status` |
| `rodar-autoteste` | `python3 .swarm/motor/harness/selftest.py --root .` |
| `validar-estado` | `python3 .swarm/motor/harness/validate.py --strict --allow-empty --root .` |
| `conferir-integridade-do-motor` | `python3 .swarm/motor/harness/selftest.py --drift --root .` |
| `ajuda` | lista os alvos |

## Scripts de avaliação (só na skill)

Detalhe em [07-evals-e-qualidade.md](07-evals-e-qualidade.md).

```text
usage: check_run.py [-h] [--mode {setup,autonomous,escalation,bugfix}]
                    [--feature FEATURE] [--platforms PLATFORMS]
                    [--skill SKILL] [--only ONLY] [--no-scenarios] [--out OUT]
                    [--verify-ground-truth VERIFY_GROUND_TRUTH]
                    [target] [ground_truth]
```

```text
usage: summarize.py [-h] [--out-dir OUT_DIR] runs_dir
```

```text
usage: build.sh <nome> <destino>          (evals/fixtures/build.sh — repo git com histórico realista)
usage: install_feature.sh refund-percent|accept-float-amounts|bug-late-fee <alvo>   (evals/fixtures/install_feature.sh)
```

## Observações sobre o próprio `--help`

Divergências encontradas ao gerar esta referência (o código é a fonte; a lista é para quem mantém a skill):

- O resumo de `cs.py --help` diz `interview … ask | record | status`, mas existe também `interview sync`; e
  `panel … plan | record | status | consolidate | why`, mas existe também `panel pack`.
- `cs.py harness --help` só descreve `install` e `selftest`; `validate` e `status` existem, sem texto de ajuda.
- `cs.py harness install --platforms` diz "adapters advisory: cursor,copilot,codex", enquanto o SKILL.md e o
  `references/harness.md` passam `claude-code,cursor,copilot,codex`. O valor `claude-code` é aceito e
  ignorado na geração de adapters (os hooks do Claude Code são instalados de qualquer forma, salvo
  `--no-settings`).
- `cs-rota --help` só descreve `resultado`; `recomendar`, `sobrepor`, `anular` e `estatisticas` não têm texto de ajuda.
- Vários parâmetros de `cs-estado` não têm texto de ajuda; o significado está em `references/harness.md` §3 e em
  [02-harness.md](02-harness.md).
