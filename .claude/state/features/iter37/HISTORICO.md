# HISTORICO — feature iter37

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-12-30T11:10:09-0300 — Abertura da feature iter37
- campanha: campanhas/iter37 (ac.py init; escopo: scripts/scan/l1_graph.py, scripts/scan/ligacoes*, scripts/scan/context.py, scripts/scan/l3_conventions.py, scripts/scan/tests/test_iter37*.py, scripts/probes/generate.py, scripts/probes/tests/test_iter37*.py, scripts/upgrade/tests/test_iter37*.py, references/migrations.json5, references/probes.md, references/ARCHITECTURE.md, docs/fases/02-scan.md, docs/08-limites-e-defeitos-conhecidos.md, docs/09-upgrade.md, README.md, SKILL.md, VERSION)
- tasks: 9 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida (2026-12-30, HEAD ebdf19c, protótipo descartável em `local/criar-iter37/`)
    
    ## Inventário
    - O mapa C# nasce em um lugar: `scripts/scan/l1_graph.py` (`CS_USING`, `CS_NAMESPACE`, ramo `csharp` de `extract`, `run`).
    - Quem consome o mapa: 9 arquivos do produto. `scripts/scan/{l2_architecture,coverage,represent,stack_graph}.py`,
      `scripts/team/{derive,maps}.py` com `scripts/team/_shared_tmp/factsio.py`, `scripts/probes/generate.py`, `scripts/emit/maps.py`. A busca
      da memória também indexa o arquivo do mapa.
    - Leitura de arquivo: `ScanContext.text` (`scripts/scan/context.py:103`), usada por todas as camadas.
    
    ## Classificação
    - muda: 3 (`l1_graph.py`, `context.py`, texto do critério em `probes/generate.py`), mais um arquivo novo para o programa C# e
      um para a leitura de texto · não muda: 8 consumidores (só recebem ligações melhores; formato igual) · congelado: mapa das outras linguagens.
    
    ## Resultado (ligações arquivo → arquivo em C#)
    | método | cobaia .NET: achadas de 991 | cobaia: erradas | outros 3 repositórios: erradas |
    |---|---|---|---|
    | mapa de hoje | 72% | 70% | 50% a 77% |
    | leitura de texto (protótipo) | 89% | 0,2% | 0% a 2,3% |
    | compilador do SDK, sem pacotes instalados | 984 (99,3%) | 0 | sem referência independente em 2 deles |
    | compilador do SDK, com pacotes | 991 | 0 | não medido |
    
    As porcentagens das duas primeiras linhas usaram a lista de 994, antes de F5 tirar 3.
    
    ## Prova independente das ligações do compilador
    - Precisão: cada ligação A → B foi testada alterando B e exigindo erro novo em A. Cobaia: 928 de 994 quebram ao apagar B; das
      63 restantes dentro da regra, 63 quebram ao renomear os membros de B. Total 991 de 991.
    - Falta: o programa já compilado (IL + PDB, lido sem o compilador) tem 730 ligações; 729 estão no mapa. A outra é um array que o
      compilador cria sozinho para `params`: nada no texto do arquivo cita ou usa o destino.
    - Segundo repositório (.NET público, sem pacotes): 576 de 583 confirmadas por alteração; as outras 7 conferidas por leitura,
      todas reais (4 citam o destino pelo nome, 3 usam o operador `==` dele).
    
    ## Achados
    - F1 — `scripts/scan/l1_graph.py:284` — liga pelo namespace do `using`: 1692 ligações que não existem; tipo do mesmo namespace
      nunca é ligado.
    - F2 — `scripts/scan/context.py:105` — arquivo com byte nulo é tido como binário e lido vazio; UTF-16 cai aí (177 de 230 arquivos
      num repositório).
    - F3 — `scripts/probes/generate.py:44` — a sonda de dependência ensina a regra antiga ("mesmo sem usar o símbolo"). O gabarito dela
      vem do mapa, então o texto muda junto; senão a sonda reprova resposta certa.
    - F4 — `scripts/scan/l1_graph.py:480` — o programa C# monta com o `csc` do SDK em 1,4 s, sem MSBuild, sem rede e sem rodar código
      do projeto. Rodar na cobaia (272 arquivos) leva de 9 a 15 s; o L1 inteiro de hoje leva 2,4 s.
    - F5 — `scripts/scan/l1_graph.py:284` — regra de "ligação": A usa no texto, pelo nome ou por um membro, algo declarado em B. `var` que
      só repassa o valor não conta (tirou 3 das 994).
    - F6 — `scripts/upgrade/core.py:1625` — o upgrade refaz o scan com `--no-exec`, que promete não executar comandos DO ALVO
      (`docs/fases/02-scan.md:41`). Se esse modo caísse na leitura de texto, todo upgrade pioraria o mapa. O programa C# só lê
      arquivos e não roda código, analisador nem gerador do projeto. Decisão do founder: usá-lo também com `--no-exec`.
    - F7 (DESCARTADO por medição) — suspeita de que o oráculo da iter16 teria de mudar: mantendo como linha da evidência a do `using`
      quando ele existe, `campanhas/iter16/oraculo/test_uso_real.py:237` segue verde.
    
    ## Exclusões
    - `.razor`, `.cshtml`, código gerado no build, reflexão, configuração, injeção por texto.
    - Não testado: SDK do .NET 8 ou 9, Windows, projeto antigo (.NET Framework), `#if` com símbolos próprios. Só há o SDK 10 aqui.
    - 5 repositórios C# menores da máquina não foram medidos.
    
    ## Enforcement existente
    - Com a leitura de texto e o UTF-16 aplicados numa cópia: suítes `scan` (90), `team` (72) e `probes` (105) verdes em `python3`; não
      rodei em `/usr/bin/python3` nem o caminho do compilador pelas suítes.
    - Oráculo da iter16: 47 de 48. A falha (`test_guard_off_nao_afeta_o_check_diff`) já existe no HEAD sem a mudança.
    - Nenhum teste de hoje reprova ligação C# errada: por isso os 70% passaram.

## [NOTA] 01-TASK-ORACULO — 2026-12-30T11:10:26-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 01-TASK-ORACULO — 2026-12-30T11:33:11-0300
- status: DONE · gate: PASS
- oráculo congelado: 100 D vermelhos, 32 R verdes, 0 erro, 0 pulado nos 2 Pythons; gabaritos conferidos pelo tech-lead. Contratado: oraculista (general-purpose, opus) · quem testa não constrói · resultado: entregue

## [NOTA] 02-TASK-MOTOR — 2026-12-30T14:39:51-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 02-TASK-MOTOR — 2026-12-30T14:52:43-0300
- status: DONE · gate: PASS
- suítes sem falha nos 2 Pythons; revisor isolado APPROVED (3 ressalvas corrigidas, 1 limite raro declarado)
