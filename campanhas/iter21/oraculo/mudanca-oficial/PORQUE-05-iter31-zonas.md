# PORQUÊ — mudança oficial 05 do oráculo iter21: caminhos da `.swarm/` nas zonas (iter31, fase 2, 0.19.0)

Classe: **troca de caminho pelo mapa único** (iter31, fase 2, task 15-TASK-QA-FASE2). Gerada por oraculista separado,
sem ver a cópia do corretor; só trocas cobertas pela seção `pastas` de `nomes.json5` / `01-MAPA-DE-RENOMEACAO.md` §6.

## Decisões

- **iter31 fase 2, CA-09..CA-13**: a `.swarm/` passa a ter zonas (`motor/`, `projeto/`, `trabalho/`, `regeneracao/`);
  o produto 0.19.0 tem UM layout só; só o `upgrade` (ação `mover-para-zonas`) lê o antigo.
- **D-76**: uma mudança oficial por oráculo, só com as trocas do mapa; o que seguir falhando depois sai do patch.
- O alvo construído pela skill **0.10.1** (template `old`, entrada do `upgrade` em `TestM6UpgradeDe0101`) continua no
  layout antigo: a fixture escreve `team.json5`/`facts/`/`knowledge/` e o motor é chamado em `.swarm/harness/` nesse
  alvo (mesmo critério da :456, que já escolhe `cs-pre-commit`/`cs-precommit` pela skill que construiu o alvo).

## Trocas (linha do congelado → antigo → novo → fonte: chave do mapa `pastas`)

| linha | antigo | novo | fonte |
|---|---|---|---|
| 72 (+7 linhas) | — | constantes `MOTOR` = `.swarm/motor/harness`, `COMANDOS` = `.swarm/motor/comandos/`, `MEM_INDEX` = `.swarm/trabalho/memoria/index`, `MEM_AGENTS` = `.swarm/trabalho/memoria/agents`; conjunto `_OLD_ROOTS` (alvos da 0.10.1) | `harness`, `bin`, `memory`, `state/memory` |
| 251-252 | `make_domain_repo(dest, extra_terms=0)` | `+ zonas=True` (docstring com o layout novo) | — (seleção de layout da fixture) |
| 257 | `.swarm/team.json5` | `.swarm/projeto/time.json5` (zonas) | `team.json5` |
| 259 | `.swarm/facts/<nome>` | `.swarm/projeto/fatos/<nome>`; `inventory.json5` → `.swarm/regeneracao/inventario.json5`; `graph.json5` → `.swarm/regeneracao/grafo.json5` (zonas) | `facts`, `facts/inventory.json5`, `facts/graph.json5` |
| 263 | `.swarm/knowledge/<nome>` | `.swarm/projeto/conhecimento/<nome>` (zonas) | `knowledge` |
| 322-323 | `os.path.join(root, SD, "harness", name + ".py")` | `os.path.join(harness_dir(root), name + ".py")` → `.swarm/motor/harness/` (alvo 0.10.1: `.swarm/harness/`) | `harness` |
| 370-373 | `copy_target` | a cópia de um alvo 0.10.1 herda a marca `_OLD_ROOTS`; novo helper `harness_dir(root)` | `harness` |
| 446 | `make_domain_repo(dest, extra_terms)` | `zonas=(skill == SKILL)`; alvo da skill antiga entra em `_OLD_ROOTS` | — (seleção de layout) |
| 533 | `os.path.join(root, SD, "harness", "guard.py")` | `os.path.join(harness_dir(root), "guard.py")` | `harness` |
| 553 | exclusão `.swarm/memory/index` / `.swarm/harness` (`trail_hits`) | `.swarm/trabalho/memoria/index` / `.swarm/motor/harness` | `memory`, `harness` |
| 675 | `.swarm/state/memory/agents` | `.swarm/trabalho/memoria/agents` | `state/memory` |
| 1078 | exclusão `.swarm/harness` (`gate_view`) | `.swarm/motor/harness` | `harness` |
| 1112 | `.swarm/state/memory/agents` (`lessons_of`) | `.swarm/trabalho/memoria/agents` | `state/memory` |
| 1157 | exclusão `.swarm/memory/index` / `.swarm/harness` (`jsonl_texts`) | `.swarm/trabalho/memoria/index` / `.swarm/motor/harness` | `memory`, `harness` |
| 1273 | regex `(?:\.swarm/bin/)?cs-memoria conferir…` | `(?:\.swarm/motor/comandos/)?cs-memoria conferir…` | `bin` |
| 1277 | prefixo `.swarm/bin/` do comando documentado | `.swarm/motor/comandos/` (`COMANDOS`) | `bin` |

Linhas trocadas: 16 removidas / 32 acrescentadas (7 de constantes, 6 de seleção de layout/`harness_dir`).

## Testes afetados (falhas na entrega: 64 FAIL)

- 63 falhas pela mesma linha (`build_target` :453, `cs.py emit --allow-outside → 2`, "emit: team.json5 ausente:
  …/.swarm/projeto/time.json5"): a fixture grava o time em `.swarm/team.json5` — **CAMINHO, CONFIRMADO** (linha da
  falha na saída + :257). Atrás do mesmo setUp, as trocas de :322/:533 (motor), :553/:1157 (exclusões das
  varreduras), :675/:1112 (lições por agente), :1078, :1273/:1277 (comando documentado, que continua EXECUTADO e tem de
  devolver a lição) — **CAMINHO, SUSPEITA** (sem linha de falha própria, mascarada pelo setUp). Classes: TestM1 ×5,
  M2 ×6, M3 ×1, M4 ×8, M5 ×3, M6Sobrevive ×1, M7 ×5, M8 ×2, M9 ×5, M10 ×7, M11 ×3, M12 ×5, M13 ×3, M14 ×6, M15 ×3.
- `TestM6UpgradeDe0101.test_m6_upgrade_gera_caderno_de_licao_existente_e_commita` — **UPGRADE** (não patcheado; em
  diagnóstico): `upgrade recusado (nada escrito): o estado do alvo não passa em harness validate --strict ANTES da
  migração de formato … board ausente: …/.swarm/trabalho/estado/board.json5`. O patch só garante que o alvo 0.10.1
  continua no layout antigo (fixture e motor em `.swarm/harness/`) antes do `upgrade`.
- Nada de TRAVA nem OUTRA.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (170 `self.assert*`/skip antes e depois); nenhum `def test_*` removido ou
  renomeado (65 antes e depois); nenhum skip novo.
- O alvo antigo (0.10.1) continua no layout antigo; os nomes de script do motor (`state.py`, `mem.py`, `guard.py`) e
  `.claude/agent-memory/` (fora da `.swarm/`) ficam.
- `prova_real.py` (medição real, não importado pelo oráculo) não é tocado: cita caminhos antigos da `.swarm/` e fica
  para a fase de quem o rodar.
