# iter35 — Árvore canônica do harness no alvo

FEATURE-ID: iter35
Nome: Árvore canônica do harness no alvo (o rastro da fábrica sai do repositório)

## História
Como dono de um projeto com o time instalado, quero que o repositório tenha só a árvore que o harness usa (D-92),
com o rastro da fábrica guardado fora dele, para não versionar lixo, não ver o lixo voltar a cada upgrade e não
perder nada do que os agentes leem.

## Problema / Contexto
A fábrica escreve no alvo 23 zonas fora da árvore canônica, mais o `LEIA-ME.md` (E2): 16 só da fábrica
(`regeneracao/{sondas,painel,etapas,cartoes,roteiros,evidencias,entrevista,spotcheck,ledger,team-derivation,
team-validation,manifesto-emit,report}`, `trabalho/temporario` com uma cópia do repositório, `sanitize.json5`,
`fonte/`), 4 que o runtime lê mas estão fora do lugar (`regeneracao/{inventario,grafo}` lidos pelo `mem.py`,
`docs/brief-schema.json5`, `trabalho/copias`), 1 do Codex (`projeto/contexto/`) e 2 alheias. No alvo .NET o par
apagou à mão: `.swarm` 12,9 MB → 3,9 MB, com tudo verde. Mecanismos (E2): a escrita é travada em `<alvo>/.swarm/`
(`scripts/cslib/paths.py:146`); quase todo escritor passa pelo resolvedor de zonas (`scripts/cslib/zonas.py:62`,
191 + 66 chamadas); o emit escreve `fonte/` como fonte única (`scripts/emit/platforms.py:20-22`, D-66, emendada na
D-91); o install lista e documenta as zonas antigas (`scripts/harness/install.py:107-125,618-627`).

## Valor de negócio
O repositório do dono fica com o que ele precisa versionar (cerca de 1/3 do tamanho no caso medido), sem cópia do
próprio código dentro dele, e o upgrade deixa de recriar o que ele apagou. Nenhuma informação que os agentes usam se
perde: o que o runtime lê continua no projeto; o rastro da fábrica continua na máquina que a rodou.

## Personas / Stakeholders
- dono do alvo (versiona `.swarm/` e decide o que entra no git)
- agentes do time (leem memória, fatos, conhecimento, aprovações — não podem perder nada)
- colega que clona o repositório (recebe o time e a certidão de aprovação, sem os rascunhos)
- founder (definiu a árvore canônica na D-92)

## Critérios de Aceitação
- **CA-01 — Alvo novo só com a árvore canônica.** DADO um alvo sintético sem `.swarm/`, QUANDO roda o fluxo da
  fábrica até `emit` e `harness install` para claude-code, ENTÃO todo caminho sob `.swarm/` pertence à árvore D-92
  (`motor/`, `.engine/`, `projeto/{time.json5,execucao.json5,fatos/,conhecimento/,aprovacoes/}`,
  `trabalho/{backlog,estado,arquivo,memoria,sessao,eventos.jsonl,INDICE.md}`) e não existem `regeneracao/`, `fonte/`,
  `docs/`, `trabalho/temporario`, `trabalho/copias`, `sanitize.json5` nem `LEIA-ME.md`.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA01`
- **CA-02 — O rastro da fábrica vai para a pasta da fábrica.** DADO o mesmo fluxo, QUANDO a fábrica grava sondas,
  painel, etapas, cartões, roteiros, entrevista, derivação, manifesto, `sanitize.json5`, a cópia do exame e os
  backups, ENTÃO eles existem em `~/.codebase-specialists/<nome>-<hash>/` (ou em `CS_FABRICA_DIR`), nada disso existe no
  alvo, e `projeto/aprovacoes/` tem o veredito curto do exame e do painel (agente, nota, decisão, data).
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA02`
- **CA-03 — Nenhuma inteligência perdida.** DADO um alvo com inventário e grafo, QUANDO `cs-memoria buscar` roda com as
  mesmas consultas antes e depois da mudança de lugar (inventário e grafo em `projeto/conhecimento/`), ENTÃO devolve
  os mesmos resultados, na mesma ordem.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA03`
- **CA-04 — Upgrade limpa sem perder nada e não recria.** DADO um alvo no layout 0.19.x com o rastro dentro, QUANDO
  roda `cs.py upgrade`, ENTÃO o rastro é movido para a pasta da fábrica (com backup), inventário e grafo vão para
  `projeto/conhecimento/`, `trabalho/{memoria,arquivo,sessao}`, `projeto/{fatos,aprovacoes}` e o resto da árvore ficam
  idênticos byte a byte, o exit é 0, um segundo upgrade não muda nada, e um upgrade sobre alvo já podado à mão sai com
  exit 0 sem recriar nada.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA04`
- **CA-05 — O runtime funciona sem o rastro.** DADO um alvo só com a árvore canônica, QUANDO rodam `cs.py harness
  selftest`, `cs-estado validar --strict`, o relatório de sessão e `cs.py verify`, ENTÃO todos passam lendo só a
  árvore (aprovações em `projeto/aprovacoes/`) e nenhum recria zona fora dela.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA05`
- **CA-06 — Emit sem `fonte/`.** DADO um time derivado, QUANDO `emit` e `emit validate` rodam para as 4 plataformas,
  ENTÃO o G7 fica verde, `fonte/` não é escrita, as pastas nativas de cada plataforma escolhida saem como hoje e
  `projeto/contexto/` só existe quando o Codex foi escolhido.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA06`
- **CA-07 — A escrita fora do alvo só vai para a pasta da fábrica.** DADO a trava de escrita da fábrica, QUANDO um
  estágio tenta gravar fora de `<alvo>/.swarm/` e fora da pasta da fábrica daquele alvo (outro alvo, `..`, symlink),
  ENTÃO recusa com erro e não grava.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA07`
- **CA-08 — Uma pasta da fábrica por alvo.** DADO dois alvos com o mesmo nome em caminhos diferentes, QUANDO a fábrica
  roda nos dois, ENTÃO cada um tem a sua pasta (`<nome>-<hash do caminho real>`) e um nunca lê o rastro do outro.
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA08`
- **CA-09 — O instalado e o pacote conferem pela mesma regra (B-130).** DADO o pacote que leva `scripts/<pkg>/tests`
  e `evals/reference` (B-113), QUANDO a conferência do instalado (`.claude/tools/_comum.sh`, usada por `instalar.sh
  --check`) e a validação do pacote (`package_validar.py`) olham a mesma árvore, ENTÃO as duas aceitam e recusam o
  mesmo (aceitam `scripts/<pkg>/tests` e `evals/reference`; recusam `.claude`, `campanhas`, `local`, `tests/` na
  raiz, `evals/tests` e `evals/` solto), e a varredura de nomes internos do pacote roda num teste do harness-dev
  sobre a árvore empacotada (um teste empacotado que cita documento interno é acusado no portão, não só no /install).
  Prova: `cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA09`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3` (o portão roda os dois).
- RNF-02: nada é apagado do alvo sem cópia antes (backup na pasta da fábrica); escrita atômica como hoje.
- RNF-03: a pasta da fábrica sai de `os.path.expanduser("~")` (funciona no Windows: registrar no PORTE-WINDOWS).
- RNF-04: sem rede; nenhum dado do alvo sai da máquina.

## Edge cases
- HOME não gravável: a fábrica recusa com mensagem clara e não cai para dentro do alvo.
- alvo movido ou renomeado: vira outra pasta da fábrica (o hash é do caminho real); a fábrica roda de novo; o time no
  alvo não é afetado.
- dois clones do mesmo repositório na mesma máquina: pastas distintas.
- alvo com `.swarm/` de outra ferramenta: o upgrade não move o que não é desta skill.
- upgrade interrompido no meio: rodar de novo termina (idempotente); o backup existe antes de qualquer remoção.

## Dependências
- iter34 fechada antes da abertura (E5): as duas mudam `VERSION`, `references/migrations.json5` e `README.md`, e
  arquivos de `scripts/team/` e `scripts/verify/`.
- D-92 (árvore canônica) e D-91 item (3) (emenda da D-66: `fonte/` sai).

## Escopo IN
- pasta da fábrica fora do alvo e a trava de escrita que a admite; resolvedor de zonas com destino por zona.
- inventário e grafo para `projeto/conhecimento/`; `brief-schema.json5` para `motor/harness/`; backups para a fábrica.
- veredito curto do exame e do painel em `projeto/aprovacoes/`.
- emit sem `fonte/`; install sem `LEIA-ME.md` e com a lista nova do que é desta skill.
- upgrade que move o rastro, preserva o resto e não recria; textos de docs/referências que descrevem as zonas.
- mudança oficial dos oráculos antigos e do `TestFonteUnica` que exigem as zonas antigas; VERSION 0.21.0.
- conferência do instalado alinhada à validação do pacote e varredura de nomes internos no portão (B-130, D-101).

## Escopo OUT
- o formato e o conteúdo de memória, fatos, conhecimento, aprovações, time e execução.
- as pastas nativas das plataformas (`.cursor/`, `.github/`, `.codex/`, `.agents/`, `AGENTS.md`) e `.claude/agent-memory/`.
- o método da fábrica (scan, entrevista, derivação, sondas, painel continuam iguais, só mudam de lugar).
- guard, gates, pacote e sessão (iter34); o motor do harness de desenvolvimento (`.claude/tools/`).

## Escopo de escrita
- `scripts/cslib/*.py`
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/install.py`
- `scripts/harness/replace.py`
- `scripts/memory/*.py`
- `scripts/emit/*.py`
- `scripts/upgrade/*.py`
- `scripts/probes/*.py`
- `scripts/panel/*.py`
- `scripts/stage/*.py`
- `scripts/team/*.py`
- `scripts/team/_shared_tmp/*.py`
- `scripts/facts/*.py`
- `scripts/interview/*.py`
- `scripts/sanitize/*.py`
- `scripts/verify/*.py`
- `scripts/scan/*.py`
- `scripts/harness/engine/hcore.py`
- `scripts/cs.py`
- `scripts/*/tests/*.py`
- `docs/*.md`
- `docs/fases/*.md`
- `docs/exemplos/*.md`
- `references/*.md`
- `references/migrations.json5`
- `references/prompts.json5`
- `references/stages.json5`
- `SKILL.md`
- `MODO-DE-USO.md`
- `README.md`
- `VERSION`
- `.claude/tools/_comum.sh`
- `.claude/tools/tests/test_harness_dev.py`
- `.claude/tools/portao.sh`

## Critério de parada
oráculo iter35 9/9 CAs verdes em python3 e /usr/bin/python3; oráculos antigos afetados (iter10, 11, 15, 16, 19, 21,
27, 31, 33) verdes depois das mudanças oficiais; suítes do produto e harness-dev verdes; 0 `def` removido; teto de 3
ciclos de correção por task antes de escalar ao founder.

## Métrica de sucesso
Zonas fora da árvore canônica num alvo novo depois da fábrica completa: 0 (hoje 23 + `LEIA-ME.md`); tamanho da
`.swarm/` do alvo sintético medido antes e depois; resultados do `cs-memoria buscar` iguais antes e depois (100%).

## Aceite da Feature
### Aceite QA — ACCEPT
- **QA:** Claude Code · general-purpose · sonnet, instância isolada.
  - Ciclo 6, em 2026-12-27. Veio depois das reaberturas pedidas pela review:
    - CA-07 (D-108): 05/07/08, 03/04/09 e 03 (`probes existence`);
    - CA-04: 02/04, com o porteiro do rastro antes do upgrade.
  - O ciclo 1 deu REJECT. Os ciclos 2 a 5 deram ACCEPT, mas ficaram superados.
- **Portão:** `local/portao-iter35/portao.out` (2026-12-27 15:07, HEAD 4b01129 = c6a0f1e + commit só de estado, 154 arquivos) deu **RESULTADO: VERDE · FIM**.
  - 2 Pythons, 83 OK, 0 falhas.
  - 0 `def` removido, sem "FABRICA NO HOME".
  - Suítes: cslib 76, harness 803, emit 152, verify 38, upgrade 157, probes 105, sanitize 12.
  - Oráculos verdes: iter35, 15, 16 (por classe, sem o U5 guard_off), 19, 21, 27, 31 e 33.
- **Matriz** (oráculo iter35; 3.13 em modo verboso, 3.9 pelo agregado do portão):

  | CA | Testes | 3.13 | 3.9 |
  |---|---|---|---|
  | CA-01 | TestCA01 (4) | PASS | PASS |
  | CA-02 | TestCA02 (5) | PASS | PASS |
  | CA-03 | TestCA03 (3) | PASS | PASS |
  | CA-04 | TestCA04 (7) + porteiro do rastro (`PorteiroRastroCLI` 6, `DetectorRastro` 5) | PASS | PASS |
  | CA-05 | TestCA05 (4) | PASS | PASS |
  | CA-06 | TestCA06 (5) | PASS | PASS |
  | CA-07 | TestCA07 (5) + travas novas em 6 suítes (61 testes) | PASS | PASS |
  | CA-08 | TestCA08 (4) | PASS | PASS |
  | CA-09 | TestCA09 (4) | PASS | PASS |

- **D-106** (fora do portão; HEAD × cópia; 2 Pythons):

  | Oráculo | Falhas no HEAD | Falhas na cópia | Novas |
  |---|---|---|---|
  | iter10 | 29 | 21 | 0 |
  | iter16 U5 guard_off | 1 | 1 | 0 |
  | iter11 | 10 | 10 | 0 |

- **`.swarm` do alvo-fixture:**

  | | Arquivos | Bytes | O que há |
  |---|---|---|---|
  | HEAD | 124 | 1.063.652 | com LEIA-ME, docs, fonte, regeneracao, sanitize.json5 |
  | Cópia | 59 | 940.114 | só `.engine .gitignore motor projeto trabalho` |
  | Pasta da fábrica (fora do repositório) | 31 | 64.001 | |

- **`oracle verify`:** intacto.

### Aceite Review — APPROVED
- **Revisor:** Claude Code · general-purpose · opus. Ciclo 5, 2026-12-27, instância isolada que nunca executou nada na feature.
- **Ciclos anteriores** (todos CHANGES_REQUESTED, cada um com as reaberturas que gerou):
  - ciclo 1: CA-07 em report, emit e install → 05/07/08;
  - ciclo 2: upgrade `do_fabrica`. Com o explorador e a D-108, entraram também sanitize e probes → 03/04/09;
  - ciclo 3: `probes existence` → 03;
  - ciclo 4: CA-04, comando antes do upgrade → 02/04.
- **Matriz:** CA-01 a CA-09 PASS. Oráculo iter35 44/44 nos 2 Pythons.
  - CA-04 num alvo 0.20.0 real, antes e depois do upgrade, com falha provocada e restauração byte a byte.
  - CA-07 com 8 variantes de symlink × 31 subcomandos: o outro alvo ficou intacto em todas.
- **Ressalvas:**
  - MENOR: testes do stage e do sanitize deixam pastas órfãs em `~/.codebase-specialists` quando rodam pelo `cs.py verify` (B-134 item 14).
  - Itens B-134 1–13 e B-135, fora desta feature por decisão do founder (D-108).
- **Independência:** revisão por instância isolada, não humana.
