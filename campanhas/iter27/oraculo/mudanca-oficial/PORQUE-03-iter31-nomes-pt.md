# PORQUÊ — mudança oficial 03 do oráculo iter27: a trava de flags se inverte para o português (iter31, fase 1)

Classe: **inversão de trava e troca de nome exigidas por evolução aprovada do produto** (D-65, D-67 itens 1 e 8, D-73,
D-74, D-77; processo D-76). A iter27 fixou "CLI em inglês, pt como alias depreciado"; a D-67 item 1 inverte: o pt é o
nome documentado (ajuda, textos, mensagens) e o en é aceito por baixo, sem documentar.

## Vocabulário invertido (literal, não importado do produto)

`EN_TO_PT` (linhas 91-99) = os 26 pares do vocabulário congelado (`STATE_TREE_FLAGS`, `AUTO_FLAGS`, `ROUTE_FLAGS`,
`ITER26_FLAGS`) cujo en tem exatamente esse pt em `nomes.json5` `flags` (conferido par a par). Fica de fora `--gate`
(`--portao` na iter27): `gate` é jargão (D-73), não está na tabela, segue en — a ajuda do `propose` continua tendo de
mostrar `--gate`. `EN_FLAG_RX` tem os mesmos limites de `PT_FLAG_RX` (`--node` ≠ `--nodes` ≠ `--no-settings`).

## Trocas (linhas do arquivo patcheado)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 88-99 (EN_TO_PT 91, EN_FLAG_RX 99) | (novo) | `EN_TO_PT`, `EN_NAMES`, `EN_FLAG_RX` | nomes.json5 `flags` (26 pares) |
| 749-797 | `_alias_row`, `line_hits`, `text_file_hits`, `tree_text_hits`, `emitted_hits` só pt | parâmetro `en=False` (padrão = comportamento antigo); `en=True` varre `EN_FLAG_RX` e isenta a linha de tabela que traz o par pt | idem |
| 819-861 | `code_string_hits`, `code_hits`, `scan_skill`, `_scan_skill` só pt | idem, `en=False` padrão; cache separado por direção | idem |
| 992-1003 | CA-01 help: exige en, reprova pt | exige o pt de cada en listado e reprova en (`EN_FLAG_RX`) | `flags` |
| 1162-1173 | CA-02 help: idem; rótulos `cs-auto`/`cs-route` | idem; rótulos `cs-autonomo`/`cs-rota`; `--gate` segue exigido | `flags`; `binarios` |
| 1359-1366, 1385-1390, 1403, 1431, 1437-1439 | `.claude/orchestrator.md` | `.claude/orquestrador.md` | `arquivos` (mapa §5) |
| 1364-1366, 1390 | `.claude/hooks/cs-guard.sh` | `.claude/hooks/cs-guarda.sh` | `arquivos` (mapa §5) |
| 1453-1474 | CA-05 `_none` + 6 varreduras pt | as 6 varreduras com `en=True`; mensagem "cita flag en" | `flags` |
| 1486-1490 | recusa do DoR exige `--criterion` e nenhuma pt | exige `--criterio` e nenhuma en | `flags` `--criterion`→`--criterio` |
| 1508-1514 | (novo) | 6 asserções de calibração do critério invertido no controle do critério | — |
| 1963-1964 | CA-09 `emitted_hits(root)` "flag pt" | `emitted_hits(root, en=True)` "flag en" | `flags` |

## Testes afetados

| Teste | Classe | Evidência |
|---|---|---|
| TestCA01.test_ca01_help_so_en | TRAVA (invertida) | CONFIRMADO — :985; help mostra pt (`--devolver --avulsa --objetivo …`), sem en |
| TestCA02.test_ca02_help_so_en | TRAVA (invertida) | CONFIRMADO — :1154; 12 comandos, help em pt; `--gate` presente |
| TestCA05.test_ca05_textos_emitidos_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1442; 81 citações pt |
| TestCA05.test_ca05_skill_e_modo_de_uso_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1445; 17 |
| TestCA05.test_ca05_references_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1448; 44 |
| TestCA05.test_ca05_docs_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1451; 221 |
| TestCA05.test_ca05_templates_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1454; 79 |
| TestCA05.test_ca05_dicas_e_recusas_do_codigo_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1457; 142 |
| TestCA05.test_ca05_recusa_do_dor_cita_criterion | TRAVA (invertida) | CONFIRMADO — :1469; a recusa cita `--criterio`, `--como`… |
| TestCA09.test_ca09_textos_emitidos_sem_flag_pt | TRAVA (invertida) | CONFIRMADO — :1940; 81 |
| TestCA04.test_ca04_emit_include_emitted_igual_alias | NOME | CONFIRMADO — :1342 FileNotFoundError `orchestrator.md` |
| TestCA04.test_ca04_harness_install_include_emitted_igual_alias | NOME | CONFIRMADO — :1347 FileNotFoundError `cs-guard.sh` |
| TestCA04.test_ca04_recusa_do_emit_cita_include_emitted | NOME | CONFIRMADO — :1368 |
| TestCA04.test_ca04_recusa_do_harness_install_cita_include_emitted | NOME | CONFIRMADO — :1373 |
| TestCA04.test_ca04_allow_outside_avisa_depreciacao | NOME | CONFIRMADO — :1386 (depois da troca o teste chega à exigência do aviso do `--allow-outside`, que não é nome da tabela: SUSPEITA de que passe) |
| TestCA04.test_ca04_controle_par_allow_allow_e_deterministico | NOME | CONFIRMADO — :1414 |
| TestCA04.test_ca04_controle_allow_outside_continua_escrevendo | NOME | CONFIRMADO — :1420 |
| TestCA01.test_ca01_pt_avisa_depreciacao | TRAVA **não patcheada** | CONFIRMADO — :973; inversão ("en avisa") não definida |
| TestCA02.test_ca02_pt_avisa_depreciacao | TRAVA **não patcheada** | CONFIRMADO — :1142; idem |
| TestCA03.test_ca03_uma_linha_para_n_flags_pt_no_cs_state | TRAVA **não patcheada** | CONFIRMADO — :1224; idem |
| TestCA03.test_ca03_uma_linha_para_n_flags_pt_no_cs_auto | TRAVA **não patcheada** | CONFIRMADO — :1232; idem |
| TestCA03.test_ca03_flag_pt_com_igual | TRAVA **não patcheada** | CONFIRMADO — :1258; idem |
| TestCA03.test_ca03_no_do_escalate_vira_node | TRAVA **não patcheada** | CONFIRMADO — :1266; idem |
| TestCA03.test_ca03_en_vence_no_cs_state | TRAVA **não patcheada** (conflito en × pt) | CONFIRMADO — :1241; D-77 item 3 cobre só "avisar"; não define quem vence nem o texto (`deprec`, `ignorad`) |
| TestCA03.test_ca03_en_vence_no_cs_auto | TRAVA **não patcheada** (conflito en × pt) | CONFIRMADO — :1249; idem |

## Não patcheado (decisão do founder)

8 testes exigem aviso de DEPRECIAÇÃO no stderr quando se usa o nome não documentado (hoje o pt). A inversão fiel
seria "o en avisa depreciação, numa linha só, `en → pt`", e nada a define: nomes.json5 diz "compatibilidade não
documentada" e a D-77 item 3 só manda o valor CONFLITANTE en × pt voltar a avisar, sem dizer quem vence nem o texto. A
cópia hoje não imprime nada (`stderr=''`). Opções: (a) o en avisa depreciação (o produto muda; patch inverte os 8
com a mesma força); (b) en silencioso — mudança oficial que troca a exigência por "en aceito, exit 0, stderr sem
aviso" (outra garantia, mais fraca no que avisa); (c) vermelho conhecido. Para os 2 de conflito, além disso: quem
vence (pt, por ser o canônico?) e se a linha diz `ignorad`.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo (84 defs; asserções 125 → 131, as 6 a mais são calibração do critério invertido).
- As funções de varredura mantêm o padrão `en=False`: os controles que provam que a varredura acha flag pt na 0.14.0
  (`test_ca05_controle_varredura_acha_flag_pt_na_0140`, `test_ca09_controle_legado_tem_epico_e_texto_pt`) e a calibração antiga ficam intactos.
  Não-vácuo da varredura invertida, medido no HEAD (0.18.0, en): acha 41/58/255/81/157 citações en nas 5 categorias (e 0 pt).
- Os pares en × pt executados (CA-01/CA-02 `*_en_igual_pt`, controles pt × pt) ficam: são a compatibilidade.
- `propose_args` segue passando `--portao reviewer` (passa na cópia; `--portao` e o valor não estão na tabela).
- CA-06 (`inject` em `assets/templates/state/auto-plan.md`, passa) não mexido: o arquivo foi renomeado (`planejar-feature-autonoma.md`), e o `inject` cria um arquivo novo; vale o tech-lead conferir se o doctest ainda o lê (fora deste patch).
- `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter27/oraculo/mudanca-oficial/03-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 de `test_iter27.py`: eaa89e18a4700a552d4eade050658cfa6377a4387ed3ff181810ce9dda7160c7 →
  d353fadd6693684ba912572c6da358c1c41884b4f007b7b0a7dbc6bccf0098ba
- Aplicado numa cópia temporária do congelado; `python3 -m py_compile` OK; `TestCA05.test_ca05_controle_criterio_da_tabela_de_alias` (puro, sem alvo) OK no patcheado. Não rodado contra a cópia do corretor (é do tech-lead, D-76).

## 2ª rodada (D-78)

Resíduo medido pelo tech-lead: 12 testes. Classificação (CONFIRMADO: asserção lida + linha da falha na saída
completa `iter27.completo.txt`):

**F-1 (D-78 item 1: o pt é o nome oficial — aceito, exit 0, SEM aviso de depreciação, efeito correto)**, 6 testes, todos
com `stderr=''` na entrega: `TestCA01.test_ca01_pt_avisa_depreciacao`, `TestCA02.test_ca02_pt_avisa_depreciacao`,
`TestCA03.test_ca03_uma_linha_para_n_flags_pt_no_cs_state`, `TestCA03.test_ca03_uma_linha_para_n_flags_pt_no_cs_auto`,
`TestCA03.test_ca03_flag_pt_com_igual`, `TestCA03.test_ca03_no_do_escalate_vira_node`.

**P (conflito en × pt, D-77 item 3)**, 2 testes: `TestCA03.test_ca03_en_vence_no_cs_state` e
`test_ca03_en_vence_no_cs_auto`. O efeito (en vence: `objective = nota-en`; mandato com o objetivo do en) já passava; a
linha emitida hoje é `cs-estado: aviso: --objetivo e --objective dados juntos; vale --objective, --objetivo ignorado`
(e `cs-autonomo: …` igual), lida na saída completa. A trava passa a exigir EXATAMENTE UMA linha nesse formato
(`<prog>: aviso: <pt> e <en> dados juntos; vale <en>, <pt> ignorado`) e nenhuma linha de depreciação — a mesma força
do original (uma linha, cita o pt e diz que foi ignorado).

**P (CA-05: superfície da tabela)**, 4 testes: `test_ca05_skill_e_modo_de_uso_sem_flag_pt`,
`test_ca05_references_sem_flag_pt`, `test_ca05_docs_sem_flag_pt`, `test_ca05_dicas_e_recusas_do_codigo_sem_flag_pt`.
A trava invertida da 1ª rodada acusava também flags da CLI do PRODUTO (`cs.py facts interpret --evidence`, `cs.py
stage skip --reason`, `cs.py probes check --allow-non-specialist --reason`, `{CS}` dos prompts) e de ferramentas de
fora (`ac.py oracle change --why --evidence`, `rg --type`), que a tabela única não renomeia (ela cobre a CLI do motor do
alvo: `cs-estado`, `cs-autonomo`, `cs-rota`, `cs-memoria`, `cs-sessao`). A correção restringe SÓ a direção en.
**Depois dela os 4 seguem vermelhos por OUTRA** (ver abaixo).

| linha (patcheado) | antes (1ª rodada) | depois | motivo |
|---|---|---|---|
| 100-110 | (novo) | `PRODUCT_CLI_RX` (`cs.py`, `{CS}`, `cs stage\|probes\|facts`, `stage skip`, `probes check\|generate`, `facts interpret\|spotcheck`, `--allow-non-specialist`, `ac.py`, `rg -`), `MOTOR_BIN_RX`, `PRODUCT_CLI_DIRS` (`scripts/facts`, `scripts/probes`, `scripts/stage`) | P (CA-05) |
| 779-801 | (novo) | `product_cli_lines(lines)`: a linha que cita a CLI do produto; a linha de prosa sem binário do motor logo depois de uma que cita a CLI do produto sem binário do motor (comando quebrado); o bloco cercado `usage: cs.py …` | P (CA-05) |
| 808-812 | `text_file_hits` varre toda linha | com `en=True`, pula as linhas de `product_cli_lines` (`en=False` inalterado) | P (CA-05) |
| 859-860 | `code_string_hits` | com `en=True`, pula a string que cita a CLI do produto | P (CA-05) |
| 876-877 | `code_hits` | com `en=True`, pula os módulos `scripts/facts|probes|stage` (a CLI do produto) | P (CA-05) |
| 1013-1014, 1026-1029 | CA-01: exige linha de depreciação citando cada flag pt | exige exit 0, flags pt usadas e NENHUMA linha de depreciação | F-1 |
| 1191-1193, 1197-1199 | CA-02: idem (`cs-auto`, `cs-route outcome --procedencia`) | idem; rótulos `cs-autonomo`/`cs-rota` | F-1 |
| 1272-1280 | (novo) | `_no_dep_line`: nenhuma linha de depreciação e nenhum `aviso` citando as flags pt usadas | F-1 |
| 1283-1298 | (novo) | `conflict_line_problems(err, pt, en)` | P (D-77 item 3) |
| 1307-1310 | `_one_dep_line` com 6 pares | `_no_dep_line` + efeito: item com `type/as_a/i_want/so_that` = `US/cliente/cupom/pagar menos` | F-1 |
| 1318-1321 | `_one_dep_line` com 6 pares | `_no_dep_line` + efeito: mandato com `objetivo = Desconto da Ana`, `classe = feature` | F-1 |
| 1330-1331, 1339-1340 | `_one_dep_line(..., ignored="--objetivo")` (exigia `deprec`) | `conflict_line_problems(err, "--objetivo", "--objective")` == [] | P |
| 1349, 1356 | `_one_dep_line` com os pares | `_no_dep_line` (as checagens de efeito — `objective/metric`, `escaladas[-1].no` — ficam) | F-1 |
| 1373-1382 | (novo) | calibração do `conflict_line_problems` (linha boa passa; vazia, duplicada, en/pt invertidos e com depreciação reprovam) | P |
| 1598-1612 | (novo) | calibração do `product_cli_lines`/`code_string_hits` (CLI do produto isenta; `cs-estado …`/`cs-state drop … --reason` seguem contando) | P |

Conferido no HEAD (skill 0.18.0, documentada em en): a varredura en da 1ª rodada × a desta rodada; as citações que
saem são SÓ da CLI do produto/ferramentas de fora (SKILL.md 3, references 5, docs 27, código 12; templates 0), nenhuma
do motor.

### OUTRA (não patcheado): os 4 do CA-05 seguem vermelhos

Aplicando o critério desta rodada às citações listadas na saída completa, sobram citações de flag do MOTOR em inglês no
texto do produto (não são nome do oráculo nem decisão; é texto não traduzido, como o ciclo de texto da D-78 item 5):
- `test_ca05_skill_e_modo_de_uso_sem_flag_pt`: ~21 (MODO-DE-USO.md:130-135, 148, 151, 154, 274; SKILL.md:143);
- `test_ca05_references_sem_flag_pt`: ~9 (references/harness.md:54, 59, 61, 142; references/ARCHITECTURE.md:355);
- `test_ca05_docs_sem_flag_pt`: ~65 (docs/02-harness.md, docs/10-arvore-de-estado.md, docs/11-modo-autonomo.md,
  docs/04-roteador-de-modelos.md; e históricos: docs/09-upgrade.md, ROADMAP-*.md, PONTOS-DO-FOUNDER.md,
  AUTONOMIA-DESENHO.md — se o histórico fica isento é decisão do founder, não deste patch);
- `test_ca05_dicas_e_recusas_do_codigo_sem_flag_pt`: 3 (scripts/upgrade/core.py:716, 718 — `cs-state drop … --reason`,
  `cs-state amend … --reason`).
(Contagem estimada sobre a saída medida; só a rodada do tech-lead contra a entrega dá o número.)

- Nenhum `def test_*` removido/renomeado (87); asserções 125 → 150 (as únicas trocadas são as "exige aviso de
  depreciação" → "exige ausência", D-78 item 1, e a do conflito pelo formato da D-77 item 3); nenhum skip novo.
- sha256 de `test_iter27.py` (congelado → patch completo desta rodada):
  eaa89e18a4700a552d4eade050658cfa6377a4387ed3ff181810ce9dda7160c7 →
  eb127034769bea680f853164a6b6e8e8594bb2c74be5610476f4d67eba5f59ab
- Patch regenerado a partir do congelado ORIGINAL; `patch -p1 --dry-run` e aplicação limpos; `py_compile` OK (python3 e
  3.9); `test_ca05_controle_criterio_da_tabela_de_alias` e `test_ca03_controle_criterio_da_linha_unica` (puros, sem alvo)
  OK em python3 e 3.9. Não rodado contra a entrega (é do tech-lead).

## 3ª rodada (D-79)

Decisão do founder (D-79 item 1): os documentos HISTÓRICOS registram o que se digitava em cada versão e não são
reescritos (precedente: o patch do iter28 já trata o `docs/09-upgrade.md` como histórico). A varredura do CA-05 na
direção en (flag do motor em inglês no texto do produto) passa a isentá-los por LISTA FECHADA de caminhos exatos
relativos à skill. Nada de glob, prefixo ou pasta: um documento novo fora da lista continua travado. A direção pt
(controle `test_ca05_controle_varredura_acha_flag_pt_na_0140`, skill 0.14.0) não muda.

Lista fechada (5 caminhos, igualdade exata com `os.path.relpath(arquivo, skill)` em `tree_text_hits`, o mesmo critério
que já isenta `references/migrations.json5`):
- `docs/09-upgrade.md`
- `docs/ROADMAP-proxima-rodada.md`
- `docs/ROADMAP-rodada-seguinte.md`
- `docs/PONTOS-DO-FOUNDER.md`
- `docs/AUTONOMIA-DESENHO.md`

| linha (patcheado) | antes | depois | motivo |
|---|---|---|---|
| 111-116 | (novo) | constante `HISTORICAL_DOCS` = os 5 caminhos acima (`os.path.join("docs", …)`) | D-79 item 1: lista fechada |
| 902 | `"docs (*.md)": tree_text_hits(skill, ["docs"], exts=(".md",), en=en)` | `… exts=(".md",), skip=HISTORICAL_DOCS if en else (), en=en)` | isenção só na direção en; pt intacta |

O texto vivo (`docs/02`, `04`, `10`, `11`, `MODO-DE-USO.md`, `SKILL.md`, `references/*`, `scripts/upgrade/core.py:716,718`)
NÃO é isento: é traduzido pelo executor do ciclo de texto (D-79 item 2). Os 4 testes do CA-05 continuam exigindo isso.

- Interdiff 2ª → 3ª: só as 6 linhas da constante e a linha 902 (mais o deslocamento +6 nos cabeçalhos `@@` seguintes).
- Nenhum `def test_*` removido/renomeado (87); nenhuma asserção removida; nenhum skip novo.
- sha256 de `test_iter27.py` (congelado → patch completo desta rodada):
  eaa89e18a4700a552d4eade050658cfa6377a4387ed3ff181810ce9dda7160c7 →
  9c22bfa7329e69ccdd4758e8c7788450791c31b989bc1d99835d69eb9b1bbda4
- sha256 do patch `03-iter31-nomes-pt.patch` (3ª rodada):
  b107496bed274f0adccb39235b057a943012733ff13a413bd984ba707f391b2f
- Patch regenerado a partir do congelado ORIGINAL; `patch -p1 --dry-run` e aplicação limpos; `py_compile` OK (python3 e
  3.9); `test_ca05_controle_criterio_da_tabela_de_alias` (puro) OK em python3 e 3.9. Conferido no HEAD do projeto (não
  na entrega): docs com a varredura en, 228 → 198 citações, e nenhuma dos 5 históricos; uma linha
  `cs-estado park <FEA> --reason x` em `docs/X-novo.md` segue contando. Não rodado contra a entrega (é do tech-lead).
