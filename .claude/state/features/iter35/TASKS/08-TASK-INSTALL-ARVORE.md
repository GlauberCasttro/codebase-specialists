# 08-TASK-INSTALL-ARVORE — Install e replace só com a árvore canônica

id: 08-TASK-INSTALL-ARVORE
feature: iter35
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-01, CA-05
depends: 07-TASK-EMIT-SEM-FONTE (o install lista o que o emit escreve)
status: DONE
gate: PASS

## Goal
O install não escreve `LEIA-ME.md` nem `docs/`, grava `brief-schema.json5` em `motor/harness/`, manda os backups para a pasta da fábrica e usa a lista nova do que é desta skill; o selftest e o `cs-estado validar --strict` passam num alvo só com a árvore. NÃO mexer no guard nem nos hooks.

## Contexto
CA-01, CA-05. Âncoras: `scripts/harness/install.py:47,107-125,278-285,418-423,618-627`, `scripts/harness/replace.py:31`.

## Subtasks
1. RED: TestCA01 e TestCA05.
2. Install/replace na árvore nova.
3. Ajustar testes do harness.
4. GREEN nos 2 Pythons.

## Invariants
- Nenhum `def` removido; nenhum hook ou guard muda.

## Scope IN / OUT
IN: install, replace. OUT: motor (engine/*), upgrade.

## Arquivos permitidos
- `scripts/harness/install.py`
- `scripts/harness/replace.py`
- `scripts/harness/tests/fixture.py`
- `scripts/harness/tests/test_autonomy_install.py`
- `scripts/harness/tests/m5_cenarios.py`
- `scripts/harness/tests/test_iter19_estado.py`
- `scripts/harness/tests/test_iter20_atestado.py`
- `scripts/harness/tests/test_iter31_nomes.py`
- `scripts/harness/tests/test_iter31_zonas_instalador.py`
- `scripts/harness/tests/test_iter31_zonas_motor.py`
- `scripts/harness/tests/test_ledger_separado.py`
- `scripts/harness/tests/test_swarm_dir.py`
- `scripts/harness/tests/test_iter35_arvore.py`

## AC
- TestCA01 e TestCA05 verdes; suíte harness verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd scripts/harness && python3 -m unittest discover -s tests
```

## Handoff
- **Executores** (Claude Code · general-purpose):
  - **Ciclo 1 (sonnet):**
    - `scripts/harness/install.py`: sem `LEIA-ME.md` e sem `docs/`; `write_docs` (o nome ficou) só grava o `brief-schema.json5` em `motor/harness/`; backups do settings em `<fábrica>/copias/settings`, com o rótulo `fabrica:copias/...`; `_candidatos_gitignore` e `_sentinelas_das_zonas` sem as zonas da fábrica.
    - `scripts/harness/replace.py`: `BACKUP_REL` vira `fabrica:copias/harness-anterior`; `_swarm_entries` trata `motor/`, `projeto/`, `trabalho/` e `.engine/` como da skill.
    - `tests/fixture.py`: usa um `CS_FABRICA_DIR` temporário quando a variável falta.
    - Testes ajustados só no caminho esperado: `test_iter31_zonas_instalador` (o `_env_real` mantém `CS_FABRICA_DIR`), `test_autonomy_install`, `test_iter31_nomes`, `test_iter31_zonas_motor` (roteiros em `projeto/conhecimento/roteiros`), `test_ledger_separado`, `test_swarm_dir`.
    - Novo: `test_iter35_arvore.py`.
  - **Ciclo 2 (opus)**, para os 4 MENORES do revisor 1:
    - `replace.py` `_trava_backup`: recusa symlink na pasta da fábrica e em cada nível até o destino, depois aplica `cslib.fabrica.ensure_inside_fabrica`; roda antes de copiar e antes de remover; a recusa sai com exit 2 e nada é removido.
    - `gate`: `StateError` sai com exit 3, sem traceback.
    - Numa `.swarm/` inteiramente estranha, o que o replace poupa também é copiado para o backup, com sha conferido e entrada no MANIFEST (`_swarm_spared`, `plan["spared"]`). Decisão técnica do tech-lead: nada fica sem cópia, e o `veredito.md` continua no lugar.
    - Docstrings atualizadas em `replace.py` e `install.py`.
    - +4 testes (`TestReplaceTravas`). Cada um falhou antes da correção.
- **Arquivos alterados contra o HEAD:** `scripts/harness/{install,replace}.py`, `scripts/harness/tests/{fixture,test_autonomy_install,test_iter31_nomes,test_iter31_zonas_instalador,test_iter31_zonas_motor,test_ledger_separado,test_swarm_dir}.py` e o novo `scripts/harness/tests/test_iter35_arvore.py` (13 testes).
  - `m5_cenarios.py`, `test_iter19_estado.py` e `test_iter20_atestado.py` não mudaram.
  - O escopo foi conferido por snapshot nos 2 ciclos; o projeto vivo ficou intacto.
- **CA-01 / CA-05:** TestCA01 + TestCA05 com 8/8 nos 2 Pythons (o tech-lead rodou em `/usr/bin/python3`; o executor e o revisor, em python3).
  - O oráculo inteiro da iter35 contra a cópia, depois do ciclo 1, deu 37/44 nos 2 Pythons.
  - Os 7 vermelhos são do upgrade (task 09): 2 do CA-03 (mover inventário e grafo) e 5 do CA-04.
- **Obrigações herdadas, cumpridas:**
  - (02) os helpers que limpam `CS_*` mantêm `CS_FABRICA_DIR` (`fixture`, `_env_real`, `test_ledger_separado`, `test_swarm_dir`);
  - (06) `mem.py` e `nomes.json5` são instalados juntos por `DATA_FILES` (`test_iter35_arvore.test_mem_e_nomes_instalados_juntos`, byte a byte);
  - (05) o `veredito.md` é preservado ao reinstalar e no replace;
  - backups na fábrica, nunca em `.swarm/trabalho/copias`.
- **Régua do tech-lead** (`e2e.py rodar --suites harness`, com `CS_FABRICA_DIR` temporário e TMPDIR no scratchpad):
  - harness: **787 OK, 16 skips, em `python3` e em `/usr/bin/python3`**, RESULTADO VERDE; na base eram 774 testes com 4F + 3E, todos destes arquivos;
  - `comm -23` dos nomes `def`: vazio em todos os .py da lista;
  - guard-privacidade: 0, arquivo por arquivo;
  - `~/.codebase-specialists`: inexistente.
  - Os 16 skips (`test_swarm_dir`, que precisa de repo v8 real) foram editados sem execução; o revisor 1 leu as edições e concluiu que fazem sentido.
- **Suíte upgrade (fora da seleção, medida porque o upgrade reinstala o harness), com HOME temporário:**
  - 124 testes, 12 falhas, 7 skips, nos 2 Pythons.
  - **Atribuição:** numa cópia com `install.py`, `replace.py` e `fixture.py` de volta ao HEAD, as MESMAS 12 falhas aparecem. A 08 não causou nenhuma; elas vêm da mudança das zonas (tasks 02–07).
  - Todas estão em arquivos da task 09:
    - `test_iter19_upgrade.TestStateFormatUpgrade`, ×5;
    - `test_iter31_upgrade`: `TestCiclo2.test_f7…`, `TestGitignoreInternoAlvoReal` ×3, `TestGitignoreInternoUnidade` ×2, `TestMover.test_layout_antigo…`.
- **Revisão** (instâncias isoladas, opus, distintas dos executores; o snapshot confirmou que nenhuma escreveu):
  - **Revisor 1:** APPROVED com 4 MENORES confirmados, corrigidos no ciclo 2:
    - backup seguia symlink para fora da fábrica;
    - traceback com fábrica relativa;
    - `.swarm/` estranha deixava arquivos sem backup;
    - docstrings velhas.
  - **Revisor 2:** APPROVED, sem findings. Conferiu as 4 fugas por symlink e o irmão com timestamp, nenhuma recusa em caso legítimo (raiz ou HOME symlink, `..`), e mutantes que derrubam os testes novos.
- **Ressalvas:**
  - o backup do settings no install (`<fábrica>/copias/settings`) não passa pela trava nova;
  - um `trabalho/copias/` da era 0.20.0 numa `.swarm/` estranha seria copiado também. Duplica e não perde nada.
- **Para a task 09:**
  - as 12 falhas do upgrade acima;
  - o `_env()` de `scripts/upgrade/tests/test_iter31_upgrade.py:364` ainda tira o `CS_FABRICA_DIR`: com o HOME real, grava em `~/.codebase-specialists` (régua rodada com HOME temporário por isso; a pasta apareceu lá);
  - um alvo 0.20.0 com `regeneracao/`, `fonte/` ou `trabalho/copias` depende do upgrade para sair.
- **Para a task 10:** a docstring do install não cita mais LEIA-ME nem `docs/`; os textos de `references/`, `docs/` e `SKILL.md` não foram tocados.

### Reabertura pelo QA (portão)
- **Motivo:** o portão de 2026-12-25 (portao.sh do HEAD) deu VERMELHO. Os diagnosticadores atribuíram à 08 a falha do iter27 CA04: a mensagem do replace trazia o caminho absoluto do backup na fábrica, e não o rótulo portátil. Também os helpers de teste da lista que ainda limpavam `CS_FABRICA_DIR`.
- **Executor:** Claude Code · general-purpose · opus (`ad32db62054736d19`, ciclo de reabertura).
  - `replace.py`: `_backup_rotulo(root, backup_dir)`. As mensagens de plano, resultado e falha usam `fabrica:copias/harness-anterior[-ts]`; `plan["backup_dir"]` continua absoluto, para o código.
  - `test_iter35_arvore.py`: `TestReplaceMensagemPortatil`. O arquivo tem 15 testes.
  - Nenhum `def` do HEAD foi removido.
- **Revisor:** Claude Code · general-purpose · opus (`a013f5fa2c5b487f3`), instância isolada e distinta do executor; o snapshot confirmou que não escreveu. Veredito APPROVED, com 2 MENORES que foram para o BACKLOG (B-134 itens 6 e 7):
  - nenhum teste em processo trava o `ev_rel` `fabrica:`;
  - numa falha depois do backup, a mensagem traz só o rótulo.
- **Régua (tech-lead)**, `local/tech-lead/iter35/08/regua-qa.out`, com `CS_FABRICA_DIR` temporário:
  - harness: 789 OK / 16 skips no `python3` (721,9 s) e no `/usr/bin/python3` (802,3 s); RESULTADO VERDE, rc=0;
  - oráculo iter27 (com a mudança oficial 06): 84/84 no `python3` (167,8 s) e no `/usr/bin/python3` (322,8 s);
  - oráculo iter31 (com a mudança oficial 02): 82/82 no `python3` (117,7 s) e no `/usr/bin/python3` (138,8 s);
  - HOME temporário: vazio; `~/.codebase-specialists`: inexistente.
- **Executor viu ENOENT:** durante a reabertura, o executor relatou um ENOENT no `copytree` do template. Coincidiu com a remoção das 183 pastas do HOME (D-106) e não se repetiu na régua do tech-lead (B-131).

### Reabertura pela REVIEW da feature (CA-07), ciclos 2 a 4
- **Ciclo 2:** mesmo despacho de 05 e 07. Executor: Claude Code · general-purpose · opus.
  - O backup do settings passa pela trava antes de qualquer escrita. O `_write` da `.swarm/` e da fábrica, o `write_config` e o `memory/agents` também passam.
  - Se a recusa vier, sai `StateError` com exit 2, sem atestado.
  - Testes: `TestInstallTravaDaFabrica`, 4 testes.
- **Revisor ciclo 2** (opus, isolado): aprovou os 4 escritores. Abriu um [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO], com cenários medidos: num alvo sem `.git`, com symlink em `.swarm/.engine` ou em `.swarm/trabalho`, o caminho `install._apply` → `init_target_state` → `tree.init` gravava no outro alvo. Também pelo `emit`, via `refresh_engine`.
  - Havia duas correções possíveis: no motor (`tree.py`/`engine.py`, fora da lista) ou por pré-checagem no install (dentro da lista). O tech-lead escolheu a pré-checagem.
- **Ciclo 3:** executor opus.
  - Entram `_destinos_da_instalacao` e `_pre_checar`, chamada na primeira linha do `_apply`. Ela passa pela trava todos os destinos do install e do init do estado: motor, comandos, docs, config, atalhos, adapters, `.engine/`, as zonas de `hcore.TREE_ZONES`, eventos, INDICE e `memory/agents`.
  - Se a recusa vier, sai exit 2, nada escrito em nenhum dos alvos. O `--dry-run` recusa igual.
  - Testes: `TestInstallPreChecagemDoEstado`, 7 testes (A/B/C/CLI/dry/emit RED→GREEN; caminho normal verde).
- **Revisor ciclo 3** (opus, isolado): APPROVED.
  - 24 cenários com symlink (install e emit, incluindo reinstalação) recusam sem gravar.
  - Caminho normal idêntico ao portão anterior nos 2 Pythons: 55 e 57 arquivos, mesmas saídas.
  - Achado [MENOR·REGRESSÃO·CONFIRMADO]: a lista incluía o backup do `tree.migrate`, que o install nunca chama. Com board legado, isso criava a pasta da fábrica à toa e, com a raiz inutilizável, o install saía 2.
- **Ciclo 4:** executor opus.
  - Removeu essa entrada.
  - Testes: `TestInstallPreChecagemBoardLegado`, 3 testes RED→GREEN. Com eles, test_iter35_arvore, test_autonomy_install e test_iter19_estado dão 65 OK nos 2 Pythons.
- **Revisor ciclo 4** (opus, isolado): APPROVED, sem findings.
  - A entrada era inalcançável e nenhum destino alcançável saiu da lista.
  - O mutante falha os 3 testes.
  - Os experimentos com `.engine` e com board legado + `trabalho` em symlink recusam sem gravar.
- Nenhum `def` do HEAD removido. Privacidade: 0. Nenhum revisor escreveu (snapshots).
- **Régua:** o portão completo, rodado depois do ciclo 4 (ver task 11).
- **Para o BACKLOG** (B-134 item 11): a raiz no motor (`tree.py:347-357` init, `engine.py:1830` init_state) continua sem trava própria; a iter35 cobre esse caminho pela pré-checagem do install.
- **Portão final** (2026-12-27 00:27 → 01:57, depois do ciclo 4): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; emit 152, verify 38, harness 803/16 skips, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto. Guardado em `local/tech-lead/iter35/11/portao-4-verde.out`.
