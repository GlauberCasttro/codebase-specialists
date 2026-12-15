# INVENTÁRIO — oráculos antigos que a árvore canônica (iter35) quebra (D-102)

Levantamento do oraculista da task 01 da iter35, para UMA decisão do founder. Nada foi aplicado: cada oráculo tem um
rascunho `antigos/<iterNN>/NN-iter35-arvore.patch` + `PORQUE-NN-iter35-arvore.md` (NN = próximo número livre em
`campanhas/<iterNN>/oraculo/mudanca-oficial/`). Aprovado, cada par vai para a `mudanca-oficial/` do oráculo e entra pelo
`campanha.py mudanca-oficial`.

Base: HEAD 027af0b + a árvore de trabalho atual. Os oráculos congelados já trazem aplicadas as mudanças oficiais
anteriores (conferido: `git apply --check -R campanhas/iter10/oraculo/mudanca-oficial/05-iter31-zonas.patch` → RC 0),
então as linhas abaixo são as do arquivo congelado de hoje.

Legenda: **CERTA** = o teste afirma literalmente o que um CA da iter35 proíbe (ou abre um arquivo no lugar que a iter35
esvazia); **SUSPEITA** = depende de detalhe que a entrega ainda não fixou; **SEM EFEITO** = analisada, não quebra.
Nenhuma quebra foi REPRODUZIDA: a entrega não existe ainda (ver LACUNAS).

## O que muda na árvore (fonte: FEATURE.md CA-01..CA-06, E2 F1–F10, tasks 02/03/05/06/08)

| Antes (0.20.0, no alvo) | Depois (0.21.0) | CA |
|---|---|---|
| `.swarm/regeneracao/{sondas,painel,etapas,cartoes,roteiros,evidencias}/`, `entrevista.jsonl`, `team-*.json5`, `spotcheck.jsonl`, `ledger.jsonl`, `report.md`, `manifesto-emit.json5`; `trabalho/temporario`; `sanitize.json5` | pasta da fábrica `$CS_FABRICA_DIR/<nome>-<hash do caminho real>` (padrão `~/.codebase-specialists/`) | CA-02 |
| `trabalho/copias` (backups) | `copias/` da pasta da fábrica | CA-02, task 02 |
| `regeneracao/{inventario,grafo}.json5` | `projeto/conhecimento/` | CA-03 |
| `docs/brief-schema.json5` | `motor/harness/` | F4, task 08 |
| `fonte/` | sai (emit não escreve) | CA-06, D-91 (3) |
| `LEIA-ME.md` | sai (install não escreve) | CA-01, F8 |
| veredito do exame/painel | `projeto/aprovacoes/` (curto) | CA-02, CA-05 |

## Contrato mínimo que os patches supõem (o corretor precisa honrar; senão, nova mudança oficial)

1. A pasta da fábrica de um alvo é `$CS_FABRICA_DIR/<basename do caminho real do alvo>-<hash>` (achada por glob
   `<nome>-*`; com dois alvos de mesmo nome, vale o único que tem o rastro procurado; ambiguidade = falha alta).
2. Dentro da pasta da fábrica, os nomes das zonas ficam: `sondas/` (com `bank.json5`, `exams/`, `reports/`), `painel/`,
   `manifesto-emit.json5` — direto na pasta ou em QUALQUER subpasta (a estrutura interna é do produto).
3. Inventário e grafo: `projeto/conhecimento/inventario.json5` e `projeto/conhecimento/grafo.json5`.
4. Brief-schema: `motor/harness/brief-schema.json5`.
5. A mensagem de recusa do painel (`team card revise`) cita o caminho do painel na pasta da fábrica.

Em todo patch, `setUpModule` aponta `CS_FABRICA_DIR` para um temporário do oráculo e o `tearDownModule` o apaga e
restaura o ambiente: sem isso, cada rodada do portão gravaria o rastro no HOME real (RNF-03). Helpers comuns:
`fabricas_de(root)`, `na_fabrica(root, *parts)` (exatamente um achado, nunca dentro do alvo).

## Por oráculo

### iter10 — patch `06-iter35-arvore` · 1 asserção-fonte afetada (8 testes) · 1 arquivo analisado sem efeito

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_estado_arvore.py:80-81 (`PASTAS`, usado por `emit_target` l.1571-1572, setUpClass de TestSkillsEmitidas, 8 testes) | `regeneracao/{inventario,grafo}.json5` | `projeto/conhecimento/{inventario,grafo}.json5` | CA-03 | SUSPEITA (só quebra se o emit da 0.21.0 não ler mais o lugar antigo; `scripts/emit/knowledge.py:111` lê hoje a "zona de regeneração") |
| test_estado_arvore.py (novo, antes de `sd()` l.185) | — | `CS_FABRICA_DIR` isolado | CA-02 | proteção (o emit grava o manifesto na fábrica) |

SEM EFEITO: `test_upgrade_u1_u2.py:112-123` (`sd("backups")`, `tmp/`) — os alvos `iteration-4/` não existem no
repositório (`ls campanhas/iteration-4` → ausente), a classe pula no setUpClass; o arquivo já está no layout pré-iter31
(`sd("run.json5")`) e não entrou na mudança oficial da iter31 pelo mesmo motivo.

### iter11 — SEM patch · 0 afetadas · 18 citações analisadas sem efeito

Citações: `test_pacotes_entrada.py:5-27` (docstring), 85-86, 170, 186, 190, 241-242, 260, 273-274, 289 (`.swarm/probes/…`,
`.swarm/tmp/…`); `test_sanitize_init_completo.py:21` (`.gitignore` com `tmp/`, `backups/`), 51-52, 91-92, 110-115.
Todas estão em testes que já não rodam no HEAD: CONFIRMADO (`CS_SKILL=<raiz> python3 -m unittest test_pacotes_entrada
test_sanitize_init_completo` → `Ran 9 tests … FAILED (failures=2, errors=5)`): os setUpClass de TestPacotesNoAlvo e
TestCaminhoUnicoRespostas e os 3 TestSanitizeProxyIter4 dão ERROR ao copiar `iteration-4/` (ausente); os 2 de
TestSanitizeInitCompletoCampanha falham com "nenhuma execução completa para conferir" (sem `runs/`). Além disso o
oráculo está no layout pré-iter31 (`probes/`, `tmp/`, `team.json5`, `facts/`) e a iter31 não o patcheou. Mesmo
critério da D-35/iter31: só entra o teste que passa no HEAD e quebraria com a entrega. Recomendo não patchear.
`test_evals_4_6.py`: sem citação de zona (grep), não rodado.

### iter15 — patch `05-iter35-arvore` · 2 afetadas · 5 analisadas sem efeito

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_iter15.py:358/362 → l.612 (TestR2UpgradeDe08.test_apply_emit_validate_verde_sem_orfao_e_sem_nome_antigo) | `.swarm/regeneracao/manifesto-emit.json5` | `manifesto-emit.json5` na pasta da fábrica | CA-01, CA-02, CA-04 | CERTA (`read()` l.149-151 abre o arquivo: FileNotFoundError) |
| test_iter15.py:358/362 → l.955 (TestR4InvariantesAlemDoOrcamento.test_linha_mais_n_aponta_arquivo_gerado_completo) | idem | idem | CA-02 | CERTA |

SEM EFEITO: l.532/359 (`MANIFEST_REL_08`, o alvo 0.8.x pristino é entrada); l.966-969 (`projeto/contexto/` — o teste
emite para as 4 plataformas, com Codex; CA-06/F10 mantêm `projeto/contexto/` quando o Codex é escolhido); l.84-85
(`motor/harness`), l.645 (`projeto/execucao.json5`), l.900/908 (`projeto/time.json5`, `projeto/fatos/`): ficam na árvore.

### iter16 — patch `04-iter35-arvore` · 4 asserções-fonte afetadas (17 testes) · 10 analisadas sem efeito

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_uso_real.py:147 (setUpClass de TestU1BomGrafoDoScan, 9 testes) | `.swarm/regeneracao/grafo.json5` | `.swarm/projeto/conhecimento/grafo.json5` | CA-03 | CERTA (abre o caminho literal antigo) |
| test_uso_real.py:897 (setUpClass de TestU12NamespaceEmStringCSharp, 2 testes) | idem | idem | CA-03 | CERTA |
| test_uso_real.py:382 (`assert_refused_panel`, 5 testes de TestU3RefinoNoFastSemPainel) | mensagem cita `.swarm/regeneracao/painel/<agente>.json5` | mensagem cita `<nome>-<hash>/…/painel/<agente>.json5` da pasta da fábrica (regex exato) | CA-02 | CERTA (o painel sai do alvo; a mensagem do produto acompanha o lugar) |
| test_uso_real.py:652 (TestU11CopiaDoExameComPainelPendente, 1 teste) | `.swarm/regeneracao/sondas/reports/<agente>.json5` | `sondas/reports/<agente>.json5` na pasta da fábrica | CA-02 | CERTA |

SEM EFEITO: l.342-343, 376, 419, 444, 446, 455 (cartões de ENTRADA gravados pelo teste em `.swarm/trabalho/temporario/`
e passados por `--file`: `scripts/team/cards.py:275-280` lê de qualquer caminho — SUSPEITA só se o corretor criar trava
de leitura); l.353, 364, 371 (`sp_path` do produto segue o resolvedor); docstrings l.11, 26, 139, 335.

### iter19 — patch `06-iter35-arvore` · 2 testes afetados (via mapa) · 3 analisadas sem efeito

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_iter19.py:63 (`PASTAS`, usado por `mover_para_zonas` l.108-133 em TestCA02, 2 testes) | `regeneracao/{inventario,grafo}.json5` | `projeto/conhecimento/…` | CA-03 | SUSPEITA |
| test_iter19.py:70-76 | 13 chaves → `regeneracao/…`, `tmp` → `trabalho/temporario`, `backups` → `trabalho/copias` | prefixo `FORA`: `mover_para_zonas` tira o arquivo do alvo (para `<alvo>.fabrica/`) | CA-01, CA-02 | SUSPEITA (o alvo 0.10.1 real tem `emit/manifest.json5` — CONFIRMADO construindo o `template("old")` da 0.10.1) |
| test_iter19.py:76 | `docs/brief-schema.json5` | `motor/harness/brief-schema.json5` | F4 | SUSPEITA (nenhum arquivo do template cai nessa chave) |
| test_iter19.py (novo, antes de `tearDownModule` l.265) | — | `CS_FABRICA_DIR` isolado | CA-04, RNF-03 | proteção (o `upgrade --apply` da 0.21.0 sobre o alvo 0.10.1, l.599, move o manifesto para a fábrica) |

SEM EFEITO: l.593 e l.1028 (filtro `.swarm/backups/` — as cópias saem do alvo, o filtro fica sem objeto); l.1131-1138
(os `.jsonl` do alvo 0.10.1, CONFIRMADO no template: `events.jsonl`, `memory/episodes.jsonl`, `state/ledger.jsonl`,
`.engine/*.jsonl` — nenhum é rastro da fábrica).

### iter21 — patch `06-iter35-arvore` · 1 afetada (fixture de todos os alvos de domínio) · 4 analisadas sem efeito

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_iter21.py:267 (`make_domain_repo(zonas=True)`) | fixture grava `regeneracao/{inventario,grafo}.json5` | `projeto/conhecimento/{inventario,grafo}.json5` | CA-03 | SUSPEITA (a task 06 promete fallback "durante a migração" no `mem.py`) |
| test_iter21.py (novo, antes de `tearDownModule` l.290) | — | `CS_FABRICA_DIR` isolado | RNF-03 | proteção |

SEM EFEITO: `zonas=False` (alvo 0.10.1, entrada); l.566 e l.1171 (rastro do `cs-mem` em `trabalho/memoria`, fica);
`src/painel`, "grafo de etapas" (palavras do domínio inventado); `prova_real.py` (texto; fora do unittest).

### iter27 — patch `05-iter35-arvore` (só proteção) · 0 afetadas · 4 analisadas sem efeito

SEM EFEITO: l.142, l.146 (nomes de comando da CLI), l.790-797 (`.swarm/emit` não existe desde a iter31 e continua não
existindo), l.1605 (prosa). O patch só isola `CS_FABRICA_DIR` (o oráculo emite e roda `upgrade --apply` com a skill sob
teste: sem isso, grava no HOME real). Recusável se o founder preferir `CS_FABRICA_DIR` no `portao.sh`.

### iter31 — patch `01-iter35-arvore` · 5 afetadas · 3 analisadas sem efeito

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_iter31.py:109 → l.1129-1130 (test_ca09_swarm_segue_as_zonas) e l.1403-1404 (test_ca14_tudo_vai_para_as_zonas) | exige `LEIA-ME.md`, `regeneracao/`, `docs/`, `fonte/` no topo da `.swarm/` | topo = `motor/`, `projeto/`, `trabalho/` (+ `.engine`, `.gitignore` tolerado); o resto é acusado | CA-01, CA-04 | CERTA (contradição literal) |
| test_iter31.py:1133-1135, 1138, 1141 (test_ca09) | `regeneracao/{manifesto-emit,inventario,grafo}.json5`, `docs/brief-schema.json5`, `fonte/skills/` | `projeto/conhecimento/{inventario,grafo}.json5`, `motor/harness/brief-schema.json5`; manifesto na pasta da fábrica; sem `fonte/` | CA-01, CA-02, CA-03, CA-06 | CERTA |
| test_iter31.py:1181-1195 (test_ca10_artefatos_saem_de_fonte) | exige `.swarm/fonte/{agentes,skills,regras}` | exige que `.swarm/fonte/` NÃO exista e que skills/agentes saiam em `.claude/` | CA-06, D-91 (3) | CERTA (mudança de sentido autorizada pela D-91 (3)) |
| test_iter31.py:1517 (test_ca15_scan_e_team_gravam_nas_zonas) | `regeneracao/{inventario,grafo}.json5` | `projeto/conhecimento/…` | CA-03 | CERTA |
| test_iter31.py:1604-1605 (test_ca16_brief_schema_instalado_em_swarm_docs) | `.swarm/docs/brief-schema.json5` | `.swarm/motor/harness/brief-schema.json5` | F4, CA-01 | CERTA |

SEM EFEITO: l.464 (`find_named` pula `copias`), l.1446 (`projeto/aprovacoes/` fica), l.65/525 (nome de skill).

### iter33 — patch `01-iter35-arvore` · 1 asserção-fonte afetada (8 testes) · 2 analisadas sem efeito · 1 risco

| arquivo:linha | zona antiga | passa a valer | CA | classe |
|---|---|---|---|---|
| test_iter33.py:87-91 (`probes_dir`, usado por `generate()` e `TestCA02._scenario`: TestCA01 3, TestCA02 2, TestCA03 1, TestCA04 2) | `.swarm/regeneracao/sondas` ou `.swarm/probes` no alvo | `sondas/` da pasta da fábrica | CA-01, CA-02 | CERTA (sem as duas pastas no alvo, `probes_dir` levanta) |

SEM EFEITO: l.212, 223, 327-331 (caminhos legados desta skill postos no HISTÓRICO git do alvo — a regra B-111 continua);
TestCA05 (ast). RISCO (SUSPEITA, sem troca): l.182-193, 327-328 e 383-386 dependem do FORMATO e dos VALORES da seção
`pastas` de `nomes.json5`; se a task 02 mudar o formato/valor das entradas da fábrica, quebram — a troca depende do formato
real (nova mudança oficial nesse caso).

## Fora da lista da D-102 (achado no caminho)

- `campanhas/iter20/oraculo/test_iter20.py:477`: exclui `.swarm/trabalho/copias/` de "changed" — as cópias saem do alvo,
  o filtro fica sem objeto: SEM EFEITO.
- 16 oráculos fora da lista (iter9, iter12, iter13, iter17, iter18, iter20, iter22–26, iter28–30, iter34,
  harness-dev) rodam estágios da fábrica (grep por `"emit"`/`"scan"`/`"upgrade"`/`"probes"`/`"install"`): na 0.21.0,
  sem `CS_FABRICA_DIR`, gravariam no HOME real. Não analisados teste a teste (LACUNA); a proteção barata para todos é
  `CS_FABRICA_DIR` no `portao.sh` (`.claude/tools/`, fora do escopo de escrita da iter35 — decisão do founder).

## Conferências feitas

- `git apply --check` dos 8 patches na raiz: RC 0 em todos.
- Cópias patcheadas: `ast.parse` OK em python3 3.13.3 e /usr/bin/python3 3.9.6; nenhum `def`/classe removido;
  `self.assert*`/`self.fail` iguais antes e depois (iter10 299, iter15 67, iter16 126, iter19 184, iter21 170, iter27
  150, iter31 54, iter33 36); `skip` iguais.
- `na_fabrica`/`fabricas_de`/`setUpModule`/`_fabrica_fim` exercitados nos 2 Pythons sobre uma pasta da fábrica sintética
  (acha direto e em subpasta, recusa ausente, ignora outra pasta de mesmo nome sem o rastro, restaura o ambiente, apaga o
  temporário); regex da mensagem do painel (iter16) aceita caminho absoluto e com `~`, recusa `.swarm/regeneracao/`.
- `mover_para_zonas` patcheado (iter19) sobre alvo sintético: rastro para `<alvo>.fabrica/`, inventário/grafo para
  `projeto/conhecimento/`, nenhuma pasta de zona da fábrica nasce no alvo.
- iter33 patcheado no HEAD (`TestCA01.test_non_git_target_no_history_probes_reason`): FALHA "rastro sondas … esperado 1,
  veio []" — o HEAD grava as sondas no alvo (vermelho esperado até a entrega); `~/.codebase-specialists` não criado.
