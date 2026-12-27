# 09-TASK-UPGRADE-LIMPA — Upgrade move o rastro, preserva o resto e não recria

id: 09-TASK-UPGRADE-LIMPA
feature: iter35
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-04
depends: 08-TASK-INSTALL-ARVORE (o upgrade reinstala o harness), 05-TASK-VEREDITO-APROVACOES (o rastro já mora na fábrica)
status: DONE
gate: PASS

## Goal
O upgrade de um alvo 0.19.x move o rastro para a pasta da fábrica (com backup), leva inventário e grafo a `projeto/conhecimento/`, deixa memória/arquivo/sessão/fatos/aprovações idênticos byte a byte, é idempotente e não recria nada num alvo podado. NÃO mover o que não é desta skill.

## Contexto
CA-04. Âncora: `scripts/upgrade/core.py` (24 citações, 51 chamadas ao resolvedor).

## Subtasks
1. RED: TestCA04.
2. Migração 0.19.x → árvore canônica (com backup antes de remover).
3. Ajustar testes do upgrade.
4. GREEN nos 2 Pythons.

## Invariants
- Nada removido sem backup; nenhum `def` removido.

## Scope IN / OUT
IN: upgrade. OUT: docs (10).

## Arquivos permitidos
- `scripts/upgrade/cli.py`
- `scripts/upgrade/core.py`
- `scripts/upgrade/version.py`
- `scripts/upgrade/tests/test_iter19_upgrade.py`
- `scripts/upgrade/tests/test_iter31_upgrade.py`
- `scripts/upgrade/tests/test_upgrade.py`
- `scripts/upgrade/tests/test_iter35_upgrade.py`

## AC
- TestCA04 verde; suíte upgrade verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA04
```

## Handoff
- **Executor:** Claude Code · general-purpose · model sonnet (ciclo 1).
  - `scripts/upgrade/core.py` ganhou a ação `mover-para-fabrica` (`do_fabrica`, `fabrica_plano`, `_com_fabrica`). Ela entra sozinha no plano quando há rastro ou layout antigo, sem depender do catálogo, e roda depois do `mover-para-zonas` e antes de schema/scan/harness/emit.
  - Leva `regeneracao/`, `trabalho/{temporario,copias}`, `fonte/`, `docs/`, `LEIA-ME.md` e `sanitize.json5`, todos dentro de `.swarm/`, para a pasta da fábrica, com sha conferido por arquivo. Leva `regeneracao/{inventario,grafo}.json5` e `regeneracao/roteiros/**` para `projeto/conhecimento/`, pelo mapa (`zonas.pasta`).
  - Destino existente com conteúdo diferente é conflito e o upgrade recusa; destino idêntico descarta a origem.
  - Backup do upgrade em `fabrica:copias/upgrade-<de>-<para>` (`backup_abs`; `make_backup` e `restore_backup` adaptados).
  - O plano simula com uma fábrica temporária (`_FAB_SIM`).
  - O `verify` pula o `emit validate`, com aviso, quando falta o inventário (alvo podado à mão).
  - O `.gitignore` interno só troca `memory/index/`; `tmp/` e `backups/` saíram do alvo.
  - `scripts/upgrade/version.py`: `mover-para-fabrica` entra em KINDS.
  - Testes:
    - o `_env()` de `test_iter31_upgrade` mantém `CS_FABRICA_DIR` (obrigação da 02); `test_iter19_upgrade.temp_env` e `test_upgrade.cs` também;
    - os testes mudaram só no caminho esperado;
    - novo: `test_iter35_upgrade.py` (15 testes).
- **Arquivos alterados contra o HEAD:** `scripts/upgrade/{core,version}.py`, `scripts/upgrade/tests/{test_iter19_upgrade,test_iter31_upgrade,test_upgrade}.py` e o novo `test_iter35_upgrade.py`. `cli.py` não mudou. Escopo conferido por snapshot; projeto vivo intacto.
- **CA-04:** TestCA04 7/7. **CA-03 (parte do upgrade):** TestCA03 3/3.
  - O **oráculo iter35 inteiro contra a cópia dá 44/44 em `python3` e em `/usr/bin/python3`** (o tech-lead rodou depois da 09).
  - Antes da 09 eram 37/44, e os 7 vermelhos eram todos do upgrade.
- **Régua do tech-lead** (`e2e.py rodar --suites upgrade`, com `CS_FABRICA_DIR` temporário e **SEM HOME temporário**):
  - upgrade: 139 OK, 7 skips, nos 2 Pythons, RESULTADO VERDE. A base era 124 testes com 12 falhas, todas das zonas (tasks 02–07), atribuídas na Handoff da 08;
  - `~/.codebase-specialists` não foi criado, o que prova a correção do `_env()`;
  - `comm -23` dos nomes `def`: vazio nos 5 .py que existem no HEAD;
  - guard-privacidade: 0, arquivo por arquivo.
  - Os 7 skips são de `test_upgrade.py` (sem `CS_UPGRADE_LEGACY_TARGET`), e a edição desse arquivo não foi executada.
- **Revisão:** revisor isolado sonnet, APPROVED. É uma instância distinta do executor, e o snapshot confirma que não escreveu. Ele conferiu:
  - nenhum caminho remove arquivo sem backup ou fábrica com sha conferido;
  - `docs/` e `LEIA-ME.md` são os de dentro de `.swarm/` (`RASTRO_FORA_DAS_ZONAS` resolvido contra `state_root`); o `docs/` do projeto do usuário não é tocado;
  - `.swarm/outra-ferramenta/` e o `veredito.md` ficam intactos;
  - idempotência e alvo podado;
  - a mudança do `.gitignore` interno vem do desenho, não é teste enfraquecido;
  - nenhum caminho absoluto em arquivo versionado.
- **Ressalvas** (3 MENORES do revisor, candidatas ao BACKLOG, não adicionadas e não corrigidas porque nenhuma perde dado nem quebra garantia de CA):
  - (1) `core.py:2429`: o pulo do `emit validate` sem inventário aparece só em stdout, e não fica registrado no `upgrade_history`. Um inventário ausente por outro motivo que não a poda passa com exit 0 sem o G7;
  - (2) `core.py:1262`: se o upgrade falhar depois do `do_fabrica`, `trabalho/temporario` e as cópias antigas ficam só na fábrica, sem perda e com sha conferido, e o aviso de falha não diz isso;
  - (3) SUSPEITA, não executada, `core.py:1281`: um rerun depois de falha no meio, com symlink já copiado ao destino, faz a trava recusar em vez de descartar a origem idêntica.
- **Para a task 10:**
  - a entrada da 0.21.0 em `references/migrations.json5` (`{kind: "harness"}`) é necessária para um alvo 0.20.0 migrar; `{kind: "mover-para-fabrica"}` é aceita, mas é opcional;
  - os textos de `docs/09-upgrade.md` e `references/*` sobre o backup em `.swarm/trabalho/copias/` ficaram velhos;
  - o plano do upgrade imprime `fabrica:copias/…`.

### Reabertura (só texto) — 2026-12-25
- **Motivo:** na conferência da task 10, o tech-lead achou a docstring e o help de `scripts/upgrade/cli.py:4`, que vira o `cs.py upgrade --help` e entra no `docs/06` gerado, dizendo "backup em .swarm/trabalho/copias/upgrade-<de>-<para>/". Desde o ciclo 1 o backup é `fabrica:copias/upgrade-<de>-<para>/`.
- **Executor:** Claude Code · general-purpose · model opus. Mudou só texto: o help de `cli.py` e o comentário de `core.py:~104`.
- **Régua do tech-lead:**
  - upgrade: 139 OK, 7 skips, em `python3` e em `/usr/bin/python3`;
  - `comm -23`: vazio;
  - guard-privacidade: 0;
  - `~/.codebase-specialists`: inexistente;
  - escopo: só os 2 arquivos.
- **Revisão:** revisor isolado sonnet, APPROVED. Conferiu `FAB_BK`, `backup_rel` e `backup_abs` → `<fábrica>/copias/upgrade-…`. A mesma instância revisou a reabertura da 05, com matriz separada.
- **Ressalvas** (texto velho que não engana, porque as pastas citadas já não existem depois do upgrade):
  - `core.py:903-904`: aviso quando o `.gitignore` interno não é arquivo comum ("confira que trabalho/copias/ e trabalho/temporario/ ficam fora do commit");
  - `core.py:~1110`: comentário;
  - `core.py:1564/1770`: a mensagem do migrate state-tree cita `.swarm/backups/`. É PRÉ-EXISTENTE e descreve o layout antigo.

### Reabertura pela REVIEW da feature, ciclo 2 (CA-07)
- **Motivo:** a review isolada (opus, ciclo 2) achou um [BLOQUEANTE·REGRESSÃO·CONFIRMADO] em `do_fabrica`: o conteúdo de `plano["conhecimento"]` era levado sem trava. Num alvo 0.19 sem `.git`, com `.swarm/projeto/conhecimento` em symlink para outro alvo, o `upgrade --apply` saía 0 e criava `inventario.json5` e `grafo.json5` no outro alvo.
- **Executor:** Claude Code · general-purpose · opus.
  - Nova seção "trava de escrita do upgrade" em `scripts/upgrade/core.py`, com travas puras que não criam nada (`_recusa_swarm`, `_recusa_fab`, …).
  - `fabrica_plano` passa a conferir, antes de qualquer escrita, destinos, origens, topos e topo em symlink. Uma recusa vira conflito, que gera BLOQUEIO no plano, exit 3 e nada escrito. O `do_fabrica` levanta erro antes do `garantir`.
  - A mesma classe foi corrigida no `mover-para-zonas` e em 6 escritores no ponto da escrita: rename, `translate_emit_data`, `_escreve_texto`, `_migra_agente`, `_apaga_antigos` e a restauração.
  - Testes: `TestTravaDeEscrita` (18 testes, 17 de RED para GREEN). Suíte upgrade: 157 OK / 7 skips nos 2 Pythons.
- **Revisor:** Claude Code · general-purpose · opus, instância isolada, sem escrita (snapshot). Veredito: APPROVED.
  - Testou symlink em 17 pontos (conhecimento, regeneracao, trabalho, copias, temporario, fonte, projeto, `.swarm`, roteiros, fábrica, copias/regeneracao da fábrica, arquivo de destino). Em todos, o `--dry-run` deu BLOQUEIO e o `--apply` saiu 3, e as fotos ficaram idênticas.
  - CA-04 sem regressão contra o portão anterior: 0.19 e 0.20, com e sem `.git`, saída idêntica, 2º upgrade sem mudança, falha injetada com backup restaurado.
  - O exit 2/1 → 3 em "fábrica symlink" não quebra contrato (`docs/09-upgrade.md`).
  - Os testes falham num mutante.
- **Ressalva:** MENOR·PRÉ-EXISTENTE. Com `copias/` da fábrica em symlink e sem backups antigos, a recusa só acontece no `make_backup`, com exit 2 e nada escrito. Vai para o BACKLOG (B-134 item 12).
- **Fora do escopo** (D-108 / B-135): as raízes fora da `.swarm/` que a restauração regrava.
- **Portão final** (2026-12-27 09:57 → 11:54, depois das reaberturas 03/04/09): `local/portao-iter35/portao.out` **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas; upgrade 157/7 skips, probes 98, sanitize 12, harness 803, oráculo iter35 44/44 nos 2; nenhum `def` removido; sem FABRICA NO HOME; oracle verify intacto (cópia em `local/tech-lead/iter35/11/portao-5-verde.out`).
