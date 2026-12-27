# 07-TASK-EMIT-SEM-FONTE — Emit sem fonte/ e com o manifesto na fábrica

id: 07-TASK-EMIT-SEM-FONTE
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-06
depends: 06-TASK-INVENTARIO-MEMORIA (mesmo grupo, em série), 02-TASK-PASTA-FABRICA (resolvedor)
status: DONE
gate: PASS

## Goal
O emit deixa de escrever `fonte/` (D-91 item 3), grava o manifesto na pasta da fábrica, mantém as pastas nativas de cada plataforma e `projeto/contexto/` só para o Codex; `emit validate` sem a camada fonte. `TestFonteUnica` muda junto (D-66 emendada). NÃO mudar o conteúdo dos artefatos das plataformas.

## Contexto
CA-06. Âncoras: `scripts/emit/platforms.py:20-22,125-157`, `scripts/emit/validate.py:433`; `TestFonteUnica` em `scripts/emit/tests/test_iter31_emit_zonas.py`.

## Subtasks
1. RED: TestCA06.
2. Tirar a camada fonte; manifesto pelo resolvedor.
3. Ajustar testes do emit.
4. GREEN nos 2 Pythons (G7 verde nas 4 plataformas).

## Invariants
- Artefatos das plataformas byte a byte iguais (fora os ponteiros para fonte/); nenhum `def` removido.

## Scope IN / OUT
IN: emit. OUT: install, upgrade.

## Arquivos permitidos
- `scripts/emit/apply.py`
- `scripts/emit/cli.py`
- `scripts/emit/knowledge.py`
- `scripts/emit/platforms.py`
- `scripts/emit/render.py`
- `scripts/emit/team.py`
- `scripts/emit/validate.py`
- `scripts/emit/tests/fixture.py`
- `scripts/emit/tests/test_emit.py`
- `scripts/emit/tests/test_emit_iter1.py`
- `scripts/emit/tests/test_iter31_emit_zonas.py`
- `scripts/emit/tests/test_iter3_emit.py`
- `scripts/emit/tests/test_iter35_emit.py`
- `scripts/harness/engine/nomes.json5`

## AC
- TestCA06 verde; suíte emit verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd scripts/emit && python3 -m unittest discover -s tests
```

## Handoff
- **Executores (3 despachos, todos Claude Code · general-purpose):**
  - 1º, sonnet (ciclo 1):
    - `scripts/emit/apply.py`: o manifesto e o `emit_dir` vão para a pasta da fábrica, por `zonas.swarm_path`;
    - `scripts/emit/platforms.py`: não grava mais `ctx.fonte`;
    - `scripts/emit/tests/fixture.py`: usa um `CS_FABRICA_DIR` temporário próprio quando a variável falta;
    - `test_iter31_emit_zonas._env_real` mantém `CS_FABRICA_DIR`;
    - `TestFonteUnica` reescrito; ajustados `test_emit.py`, `test_iter3_emit.py`; novo `test_iter35_emit.py`.
  - 2º, opus, depois da D-105:
    - `scripts/harness/engine/nomes.json5`: só `playbooks: "regeneracao/roteiros"` vira `"projeto/conhecimento/roteiros"`;
    - `scripts/emit/validate.py` (`_orphans`): sem SHARED em uso, não varre os roteiros pela raiz dos mapas. Preserva o comportamento anterior; sem isso, `validate --platforms claude-code` depois de emitir as 4 plataformas acusava os roteiros como órfãos (RC 1);
    - +2 testes em `test_iter35_emit.py`; caminho esperado dos roteiros atualizado em `test_iter31_emit_zonas.py`.
  - 3º, opus (ciclo 3): só `scripts/emit/tests/test_iter31_emit_zonas.py`. Os 7 nomes `def` do HEAD voltaram, com o corpo novo e uma docstring com o porquê. Os conjuntos de agentes e skills por plataforma voltaram a ser exatos. Saiu o `--force` desnecessário.
- **Arquivos da 07 alterados contra o HEAD:** `scripts/emit/{apply,platforms,validate}.py`, `scripts/emit/tests/{fixture,test_emit,test_iter3_emit,test_iter31_emit_zonas,test_iter35_emit}.py` e a linha `playbooks` de `scripts/harness/engine/nomes.json5`. Escopo conferido por snapshot a cada despacho; nenhum arquivo fora da lista; projeto vivo intacto.
- **CA-06:** TestCA06 4/5 nos 2 Pythons. O único vermelho é `fora da árvore: .swarm/LEIA-ME.md`, do install (task 08). `.swarm/regeneracao` e `.swarm/fonte` não aparecem mais no alvo. Comparação byte a byte HEAD × cópia feita pelo revisor: só mudam os 3 ponteiros dos roteiros nos cartões de Cursor, Copilot e Codex (D-105).
- **Régua do tech-lead** (`e2e.py rodar --suites emit,harness` com `CS_FABRICA_DIR` temporário):
  - emit: 147 OK em `python3` e em `/usr/bin/python3`, rodado também depois do ciclo 3;
  - harness: 774 testes, 4 falhas, 3 erros, 16 skips nos 2 Pythons. É o mesmo conjunto da base antes da D-105, com o diff vazio medido pelo executor em python3; em `/usr/bin/python3`, confirmei rodando só os módulos da 08, que somam exatamente 4F + 3E. Os 7 estão em arquivos da task 08: `test_iter31_zonas_instalador` (2E + 2F), `test_autonomy_install` (1E), `test_iter31_nomes.test_pastas_prefixo_mais_longo_vence`, `test_ledger_separado.test_validate_strict_after_cs_commands`. Aceito pela D-104; o QA e o portão exigem tudo verde;
  - `comm -23` dos nomes `def`: vazio nos 7 arquivos .py da 07;
  - guard-privacidade: 0 achados;
  - `~/.codebase-specialists`: inexistente.
- **Oráculo iter19:** RC 0, 39 testes OK, antes e depois da D-105. A cópia do mapa `pastas` no oráculo (`"playbooks": FORA + "roteiros"`) ficou velha, mas nenhum teste exercita os roteiros. É candidata a mudança oficial (decisão do founder) e não bloqueia.
- **Revisão** (instâncias isoladas, distintas dos executores; o snapshot confirmou que nenhuma escreveu):
  - revisor 1, opus: CHANGES_REQUESTED com 1 BLOQUEANTE (7 `def` de teste renomeados; o portão reprovaria) e 3 MENORES;
  - revisor 2, opus, sobre o ciclo 3: APPROVED, sem findings. Rodou mutações: agente ou skill a mais, ou faltando, reprova.
- **Ressalvas** (MENOR, candidatas ao BACKLOG, não adicionadas):
  - o manifesto agora mora na pasta da fábrica, que não é versionada. Num clone novo ou em outra máquina, tirar um agente do time e emitir de novo não poda os arquivos dele. O emit avisa (G7, RC 1, lista os órfãos; não falha mudo), mas a dica "rode `cs.py emit`" entra em laço. Vem da D-91/D-103;
  - resíduo inócuo: `- {"maps", "fonte"}` em `TestSoPlataformasEmUso`.
- **Para a task 08:**
  - `scripts/harness/install.py:117` (tabela do LEIA-ME cita `regeneracao/ … roteiros/`);
  - `scripts/harness/tests/test_iter31_zonas_motor.py:237` (caminho `.swarm/regeneracao/roteiros/novo.md`);
  - um alvo da 0.20.0 com `.swarm/regeneracao/roteiros/` depende do upgrade (09) ou da poda pelo manifesto.
- **Para a task 10:** `references/platforms.md:40`, `docs/01-conceitos.md:150`, `docs/09-upgrade.md:545`.
- **Ciclos:** a reabertura da 06 (o mesmo defeito de nome `def`) foi achada aqui. A lição vai para o prompt da 08: renomear `def` conta como remoção.

### Reabertura pela REVIEW da feature (CA-07)
- **Motivo:** com `<fábrica>/regeneracao` como symlink para outro alvo, o `cs.py emit` gravava o manifesto, o `_backup` (`.bak`/`.diff`) e os conflitos (`.proposed`) no outro alvo e saía com "G7: ok", exit 0. Classificação: [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO], mas o CA-07 promete recusar.
- **Executor:** Claude Code · general-purpose · opus, o mesmo despacho de 05, 07 e 08.
  - Em `scripts/emit/apply.py`, entram `_trava`, `_backup_base` e `_trava_apply`. O `apply()` confere todos os destinos da fábrica e da `.swarm/` antes da primeira escrita. Conflitos e manifesto gravam no caminho travado. O `safe_dest` dos arquivos do alvo fica intacto.
  - Se a recusa vier, sai `CsError` com exit 2, nenhum artefato é gravado e não aparece "G7: ok".
  - Testes: `test_iter35_emit.TestCA07TravaDoEmit`, 5 testes (RED→GREEN).
- **Revisor:** isolado, opus, veredito APPROVED. Testou symlink em `regeneracao`, `regeneracao/emit` (backup com `--force` e conflito), no arquivo do manifesto, no `.bak` e em `.swarm/projeto/contexto`: o outro alvo ficou intacto em todos. Caminho normal idêntico.
- **Régua:** suíte emit com 152 OK nos 2 Pythons (executor) e 152 OK no python3 (tech-lead); portão completo depois do ciclo 4 (ver task 11).
- **Nota:** o `_refresh_team_maps` regrava `deps`/`collision` do próprio alvo antes de recusar. Isso já era assim no HEAD, fica dentro da `.swarm/` e grava por `team/_shared_tmp/common.write_json`, que trava o destino antes de criar pasta.
- **Portão final** (2026-12-27 00:27 → 01:57, depois do ciclo 4): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; emit 152, verify 38, harness 803/16 skips, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto. Guardado em `local/tech-lead/iter35/11/portao-4-verde.out`.
