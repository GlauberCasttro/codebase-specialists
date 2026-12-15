# PORQUÊ — mudança oficial 01 do oráculo iter31: as zonas viram a árvore canônica (iter35)

Decisões: **D-92** (árvore canônica no alvo: `.swarm/{motor/,.engine/,projeto/{time.json5,fatos/,conhecimento/,
aprovacoes/,execucao.json5},trabalho/{…}}`; "qualquer coisa além disso é lixo" — `fonte/` (B-112) e `regeneracao/`
(B-123) saem), **D-91 item (3)** (emenda da D-66: a camada `fonte/` sai — nenhuma plataforma a lê), **D-102**.
CA da iter35: CA-01, CA-02, CA-03, CA-04, CA-06.

A iter31 criou as zonas `regeneracao/`, `docs/`, `fonte/` e o `LEIA-ME.md` da `.swarm/`; a iter35 as tira do alvo.
Os testes abaixo afirmam o oposto do que os CAs da iter35 exigem: a quebra é CERTA (contradição literal entre o
oráculo e o CA), não suposta. Nenhum foi reproduzido (a entrega não existe ainda).

Arquivo: `campanhas/iter31/oraculo/test_iter31.py`.

## Trocas (linha do congelado → antigo → novo → CA)

| Linha | Antigo | Novo | CA |
|---|---|---|---|
| 25 | — | `import glob` | — |
| 109 | `ZONAS = ("LEIA-ME.md", "motor", "projeto", "trabalho", "regeneracao", "docs", "fonte")` | `ZONAS = ("motor", "projeto", "trabalho")`; `SWARM_TOP_OK` (l.110) segue a fórmula: `ZONAS ∪ {.gitignore, .engine}` | CA-01 |
| 1133-1135 (ca09) | exige `regeneracao/manifesto-emit.json5`, `regeneracao/inventario.json5`, `regeneracao/grafo.json5`, `docs/brief-schema.json5` | exige `projeto/conhecimento/inventario.json5`, `projeto/conhecimento/grafo.json5`, `motor/harness/brief-schema.json5` | CA-01, CA-03, F4 |
| 1138-1141 (ca09) | exige a pasta `fonte/skills`; mensagem "com LEIA-ME.md" | sem `fonte/skills`; exige o manifesto do emit NA PASTA DA FÁBRICA (`na_fabrica(root, "manifesto-emit.json5")`); mensagem "sem LEIA-ME.md, com o manifesto do emit na pasta da fábrica" | CA-01, CA-02, CA-06 |
| 1181-1195 (ca10) | exige `.swarm/fonte/{agentes,skills,regras}` com conteúdo e uma fonte para cada skill/agente | exige que `.swarm/fonte/` NÃO exista e que as skills (`.claude/skills/`) e os agentes (`.claude/agents/`) saiam na pasta nativa | CA-06, D-91 (3) |
| 1517 (ca15) | `regeneracao/inventario.json5`, `regeneracao/grafo.json5` | `projeto/conhecimento/inventario.json5`, `projeto/conhecimento/grafo.json5` | CA-03 |
| 1604-1605 (ca16) | `.swarm/docs/brief-schema.json5` | `.swarm/motor/harness/brief-schema.json5` (mesma comparação byte a byte com `references/brief-schema.json5`) | F4, CA-01 |
| antes de `tearDownModule` (l.140) | — | `setUpModule` (CS_FABRICA_DIR num temporário), `_fabrica_fim`, `fabricas_de`, `na_fabrica`; `tearDownModule` chama `_fabrica_fim()` | CA-02, RNF-03 |

## Testes afetados (5)

| Teste | Por quê quebra hoje com a entrega |
|---|---|
| TestCA09.test_ca09_swarm_segue_as_zonas | exige `regeneracao/`, `docs/`, `fonte/`, `LEIA-ME.md` (l.1129) que o CA-01 proíbe |
| TestCA10.test_ca10_artefatos_saem_de_fonte | exige `.swarm/fonte/` que o CA-06 proíbe |
| TestCA14.test_ca14_tudo_vai_para_as_zonas | exige as mesmas zonas no alvo atualizado (l.1403) que o CA-04 tira |
| TestCA15.test_ca15_scan_e_team_gravam_nas_zonas | exige inventário/grafo em `regeneracao/` (CA-03 os põe em `projeto/conhecimento/`) |
| TestCA16.test_ca16_brief_schema_instalado_em_swarm_docs | exige `docs/brief-schema.json5` (F4: vai para `motor/harness/`) |

## O que o teste continua provando

- ca09/ca14: a `.swarm/` tem as zonas obrigatórias e NADA fora delas — com a lista nova, `regeneracao/`, `docs/`, `fonte/`
  e `LEIA-ME.md` passam a ser acusados como "fora das zonas"/"resto do layout antigo" (a regra fica mais estrita pelo
  mesmo mecanismo, não mais frouxa). O manifesto do emit continua exigido — na pasta da fábrica.
- ca10: MUDANÇA DE SENTIDO autorizada pela D-91 (3): a "fonte única" deixa de ser `.swarm/fonte/` e passa a ser o
  artefato nativo; o teste prova a ausência da camada e a presença das skills/agentes gerados. A paridade
  "toda skill tem fonte" deixa de existir porque a camada deixa de existir (o `emit validate` da plataforma em uso
  continua provado em `test_ca10_controle_emit_validate_da_plataforma_em_uso`).
- ca15/ca16: o mesmo arquivo, no lugar novo, com a mesma comparação.
- Os nomes dos `def` não mudam (o `test_ca16_brief_schema_instalado_em_swarm_docs` mantém o nome; a mensagem diz o lugar
  novo). 159 `def`/classes antes, 163 depois (nenhum removido); 54 `self.assert*` antes e depois; mesmos skips.

## O que NÃO muda (analisado, sem efeito)

- l.464 (`find_named` pula `backups`/`copias`): as cópias saem do alvo; o filtro fica sem objeto.
- l.1446: aprovações em `projeto/aprovacoes/` — ficam (D-92).
- l.65, 525: `seguir-roteiros-do-` é nome de skill gerada, não a zona `regeneracao/roteiros`.
- `.gitignore` interno da `.swarm/` continua TOLERADO (não exigido) em `SWARM_TOP_OK`, como antes; se o oráculo da iter35
  o proibir, a decisão é dele (CA-01), não desta mudança.

## Suposições

Inventário e grafo conservam os nomes `inventario.json5`/`grafo.json5` em `projeto/conhecimento/`; o brief-schema vai para
`motor/harness/brief-schema.json5` (F4: "o lugar natural é `motor/harness/`"); o manifesto conserva o nome
`manifesto-emit.json5` na pasta da fábrica (`<basename do alvo>-<hash>`, em qualquer subpasta).

`git apply --check` deste patch: RC 0.
