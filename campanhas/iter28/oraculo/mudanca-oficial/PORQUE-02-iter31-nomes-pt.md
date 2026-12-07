# PORQUÊ — mudança oficial 02 do oráculo iter28: nomes em português (iter31, fase 1)

Classe: **troca de nome por decisão do founder**. O produto passou a emitir e a citar os nomes em português:
D-65 (nomes do produto em português, inglês aceito por baixo como compatibilidade não documentada), D-67 item 1
(flags em português), D-73 (`--summary`→`--resumo`), D-74 (2º nível; jargão como `--to` fica) e D-76 (uma mudança
oficial por oráculo, só com a tabela única, gerada por um oraculista separado). Tabela: `nomes.json5`
(chaves `binarios`, `subcomandos`, `aninhados`, `valores`, `flags`, `templates`) e o mapa de renomeação (§2, §3, §5).

## O que quebrou (saída do oráculo contra a entrega, python3: 13 falhas e 3 erros)

O `next` e as recusas do motor citam agora `cs-estado fechar <id> --resumo …`, `cs-estado mover FEA-001 --to SPR-001`,
`cs-estado iniciar FEA-001`, `cs-estado criar sprint`, `cs-estado planejar`; os templates passaram a
`assets/templates/orquestrador.md`, `state/fechar-*.md`, `state/mover-item-do-quadro.md`. O oráculo procurava os
nomes em inglês nesses textos e lia os templates pelo nome antigo.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 444 | `cs-state close (\S+?)…--summary` (CLOSE_RX) | `cs-estado fechar (\S+?)…--resumo` | binarios.cs-state; subcomandos.cs-state.close; flags.--summary (D-73) |
| 445 | `` `(cs-state close [^`]+)` `` (CLOSE_CMD_RX) | `` `(cs-estado fechar [^`]+)` `` | idem |
| 449 | docstring `cs-state close <id> --summary` | `cs-estado fechar <id> --resumo` | idem |
| 457 | `ln.index("cs-state close")` | `ln.index("cs-estado fechar")` | idem |
| 467–469 | `["cs-state","close"]`, `"--summary"` (validação e fallback do comando sugerido) | `["cs-estado","fechar"]`, `"--resumo"` | idem |
| 567–568 | mensagem `cs-state close %s --summary …` | `cs-estado fechar %s --resumo …` | idem |
| 574–575 | calibração `cs-state close US-009 --summary` | `cs-estado fechar US-009 --resumo` | idem |
| 620 | `MOVE_RX = cs-state move %s --to %s` | `cs-estado mover %s --to %s` | subcomandos.cs-state.move; `--to` é jargão, fora do mapa (D-74) |
| 621 | `START_RX = cs-state start %s…` | `cs-estado iniciar %s…` | subcomandos.cs-state.start |
| 642, 644, 650 | `cs-state start %s/`, `cs-state start (\S+?)`, mensagem | `cs-estado iniciar …` | subcomandos.cs-state.start |
| 680, 684 | calibrações `cs-state move …`/`cs-state start …` | `cs-estado mover …`/`cs-estado iniciar …` | idem |
| 696 | `ANY_TREE = cs-state (?:new\|start\|close\|park\|drop\|reopen\|move\|plan\|check\|show\|feature drop)` | `cs-estado (?:criar\|iniciar\|fechar\|pausar\|descartar\|reabrir\|mover\|planejar\|conferir\|mostrar\|feature descartar)` | subcomandos.cs-state (new, start, close, park, drop, reopen, move, plan, check, show); aninhados.cs-state.feature.drop |
| 698, 702, 705, 710 | `cs-state start\b` | `cs-estado iniciar\b` | subcomandos.cs-state.start |
| 699, 703, 707, 712 | `cs-state close\b` | `cs-estado fechar\b` | subcomandos.cs-state.close |
| 820 | `cs-state new sprint` | `cs-estado criar sprint` | subcomandos.cs-state.new; valores.cs-state.new.sprint |
| 821 | `cs-state plan\b` | `cs-estado planejar\b` | subcomandos.cs-state.plan |
| 1354–1357 | `orchestrator.md`, `state/close-{epic,feature,sprint,story,task}.md`, `state/move.md` (TEXTS) | `orquestrador.md`, `state/fechar-{epico,feature,sprint,historia,tarefa}.md`, `state/mover-item-do-quadro.md` | templates |
| 1360–1361 | ROLLUP_IN: `orchestrator.md`, `state/close-story.md` | `orquestrador.md`, `state/fechar-historia.md` | templates |
| 1362 | PATH_IN: `orchestrator.md`, `state/move.md` | `orquestrador.md`, `state/mover-item-do-quadro.md` | templates |
| 1364 | PATH_MOVE `move\s+…--to` | `mover\s+…--to` | subcomandos.cs-state.move |
| 1365 | PATH_START `start\s+FEA` | `iniciar\s+FEA` | subcomandos.cs-state.start |
| 1366 | PLAN_STORY `plan\s+<story\|plan\s+<id>…\|plan\s+US-` | `(?:plan\|planejar)\s+…` (os três ramos de comando) | subcomandos.cs-state.plan — alternativa ACRESCENTADA: a sonda passa a reconhecer os dois nomes, logo exige o caminho em MAIS textos, nunca em menos |
| 1368 | CONTRADICTIONS `plan <story\|task>…(move para a sprint` | `(?:plan\|planejar) <story\|task>…` | idem — proibição vale para os dois nomes |
| 1413 | mensagem `cs-state move …` + `cs-state start …` | `cs-estado mover …` + `cs-estado iniciar …` | idem |
| 1437–1438 | calibração do texto bom | `cs-estado mover FEA-001 --to SPR-001` e `cs-estado iniciar FEA-001` | idem |

Execução: os comandos que o oráculo RODA no alvo (`st_ok(root, "close", …, "--summary", …)`, a sequência do board
plano em inglês) ficam em inglês — testam a compatibilidade que a D-65 mantém. O close sugerido pelo `next` passa a
ser executado no nome português (é o texto emitido pelo motor).

## Testes afetados

| Teste | Classe | Evidência |
|---|---|---|
| TestCA02.test_ca02_story_pronta_sugere_close | NOME | CONFIRMADO: CLOSE_RX (444) não casa; `sugestões: {}` |
| TestCA02.test_ca02_controle_feature_pronta_ja_sugere_close | NOME | CONFIRMADO: idem |
| TestCA02.test_ca02_sprint_pronta_sugere_close | NOME | CONFIRMADO: idem |
| TestCA02.test_ca02_epico_pronto_sugere_close | NOME | CONFIRMADO: idem |
| TestCA03.test_ca03_next_nomeia_move_e_start_da_feature | NOME | CONFIRMADO: saída traz `cs-estado mover FEA-001 --to SPR-001` e `cs-estado iniciar FEA-001` |
| TestCA03.test_ca03_recusa_do_start_da_task_cita_o_passo | NOME | CONFIRMADO: idem na recusa |
| TestCA03.test_ca03_seguir_a_dica_inicia_a_task | NOME | CONFIRMADO: idem |
| TestCA03.test_ca03_next_nao_manda_iniciar_task_recusada | NOME (passava por VÁCUO) | as regex 642/644 não achavam mais nada em pt; trocadas para não perder a força |
| TestCA04.test_ca04_controle_sprint_plan_ja_desvia | NOME | CONFIRMADO: `cs-estado criar sprint` / `cs-estado planejar` na recusa |
| TestCA04.test_ca04_epic_activate_done_drop_apontam_a_arvore | NOME | CONFIRMADO: recusas citam `cs-estado iniciar|fechar` |
| TestCA04.test_ca04_feature_ready_start_done_apontam_a_arvore | NOME | CONFIRMADO: `cs-estado conferir|iniciar|fechar` |
| TestCA04.test_ca04_story_6_transicoes_apontam_a_arvore | NOME | CONFIRMADO nas linhas visíveis (`iniciar`, `fechar`, `conferir`); SUSPEITA para review/reject/requeue (a linha da saída vem truncada: `revisar`/`rejeitar` não estão no ANY_TREE nem antes nem depois; se a recusa não citar outro comando da lista, é comportamento, não nome) |
| TestCA04.test_ca04_sprint_start_review_close_apontam_a_arvore | NOME | CONFIRMADO para start/close; SUSPEITA para review (mesmo motivo) |
| TestCA08.test_ca08_rollup_da_story_descrito | NOME | CONFIRMADO: FileNotFoundError `assets/templates/orchestrator.md` |
| TestCA08.test_ca08_caminho_move_e_start_da_feature | NOME | CONFIRMADO: idem |
| TestCA08.test_ca08_sem_contradicao_com_o_fluxo | NOME | CONFIRMADO: idem |
| TestCA08.test_ca08_controle_textos_existem_e_sonda_reconhece | NOME | CONFIRMADO: `False is not true : assets/templates/orchestrator.md` |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (101 `self.assert*` antes e depois); nenhum `def test_*` removido ou
  renomeado (48 antes e depois); nenhum skip novo.
- Caminhos dentro da `.swarm/` (fase 2), dados (`TODO/ACTIVE`, tipos, zonas, `tree_transitions`, `TREE_CMDS` da
  machines.json5), a sequência executada do board plano, comentários e docstrings de cabeçalho.
- `--to` (jargão, fora do mapa). `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter28/oraculo/mudanca-oficial/02-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 de `test_iter28.py`: b0d938ac163539861672c2c885b318281b4a74353639776b6e527fbb0df7bbbe →
  c91086a0c26b9e3821b8c84f5d75f1044fdd830503d73e7bcc36ef0b633beb53
- Conferido pelo oraculista: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado, `python3 -m
  py_compile` OK. NÃO rodado contra a entrega (fica com o tech-lead, D-76): teste que seguir falhando sai do patch.

## 2ª rodada (D-78)

Resíduo medido pelo tech-lead (2 testes; CONFIRMADO: asserções :1407 e :1413 lidas + a linha da falha na saída
completa):

- `TestCA08.test_ca08_rollup_da_story_descrito` → `['assets/templates/state/fechar-historia.md']`: a sonda
  `describes_rollup` só reconhecia `story`/`task` em inglês; o template renomeado (`close-story.md` →
  `fechar-historia.md`) é texto emitido em português (`história`, `tarefa`; nomes.json5 `valores`: story → historia,
  task → tarefa). **P**.
- `TestCA08.test_ca08_caminho_move_e_start_da_feature` → `['docs/09-upgrade.md']`: o arquivo entra em `need` por citar
  "plan de story" e reprova porque a 1ª rodada trocou `move`/`start` por `mover`/`iniciar` em `PATH_MOVE`/`PATH_START`;
  `docs/09-upgrade.md` é o histórico de upgrade (a entrada da 0.16.0 diz `move <FEA> --to <SPR>` e `start <FEA>` com o
  nome da época) e não é reescrito. **P**.

| linha (patcheado) | antes (1ª rodada) | depois | motivo |
|---|---|---|---|
| 1366-1370 | (novo) | `HISTORY = {"docs/09-upgrade.md"}`; `PATH_MOVE_HIST`/`PATH_START_HIST` aceitam `move\|mover` e `start\|iniciar` | P — histórico não reescrito |
| 1396-1398 | `\bstor(?:y\|ies)\b` … `\btasks?\b` | `\bstor(?:y\|ies)\b\|\bhist[oó]rias?\b` … `\btasks?\b\|\btarefas?\b` (os outros 3 requisitos do parágrafo ficam) | P — redação pt do texto emitido |
| 1418-1419 | `PATH_MOVE`/`PATH_START` para todo arquivo | os `_HIST` SÓ para `docs/09-upgrade.md`; os demais textos seguem exigindo `mover … --to` + `iniciar` | P |

Nada afrouxado fora do histórico: `PATH_IN` e os demais `TEXTS` seguem exigindo o nome novo; o rollup segue exigindo
os 5 elementos no mesmo parágrafo. SUSPEITA a conferir pelo tech-lead: o texto da entrega para
`fechar-historia.md` não foi lido (fora do escopo: cópia do corretor); a troca segue o que o brief e a tabela dizem
(`história`/`tarefa`), e só a rodada contra a entrega prova que o parágrafo passa.

- Nenhum `def test_*` removido/renomeado (51); asserções 101 → 101; nenhum skip novo.
- sha256 de `test_iter28.py` (congelado → patch completo desta rodada):
  b0d938ac163539861672c2c885b318281b4a74353639776b6e527fbb0df7bbbe →
  76b9a1e2344425b3e62c731910495c97f8441495fbc48d9cb989ff5fe208ed58
- Patch regenerado a partir do congelado ORIGINAL; `patch -p1 --dry-run` e aplicação limpos; `py_compile` OK (python3 e
  3.9).
