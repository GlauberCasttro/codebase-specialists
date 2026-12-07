# PORQUÊ — mudança oficial 03 do oráculo iter20: motor em `.swarm/motor/harness/` (iter31, fase 2)

Decisão: **iter31 fase 2 (CA-09..CA-13, 0.19.0)** — a `.swarm/` passa a ter UM layout, em zonas; o motor que a skill
grava (`upgrade`, `harness install`) mora em `.swarm/motor/harness/`. Fonte: `nomes.json5` chave `pastas`
(`harness` → `motor/harness`) e o mapa de renomeação §6. Só troca de caminho.

O alvo 0.9.0 construído pelo oráculo (skill 0.9.0 real) **continua no layout antigo**: é a entrada do `upgrade`. Mudam só
as constantes que nomeiam o RESULTADO gravado pela skill sob teste.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 53 `ENGINE_FILE` | `.swarm/harness/guard.py` | `.swarm/motor/harness/guard.py` | `harness` → `motor/harness` |
| 54 `ENGINE_FILE2` | `.swarm/harness/views.py` | `.swarm/motor/harness/views.py` | idem |
| 59 `ENGINE_NEW` | `.swarm/harness/extra.py` | `.swarm/motor/harness/extra.py` | idem |

| 280 `new_task_via_cs_state` | `.swarm/harness/state.py` | `.swarm/motor/harness/state.py` (chamado sempre DEPOIS do upgrade) | `harness` → `motor/harness` (rodada 2) |

| 439 (TestU4 atestado, rodada 3) | filtro `.swarm/backups/` | `.swarm/trabalho/copias/` | `backups` → `trabalho/copias` |
| 515 (TestU5, rodada 3) | `.swarm/run.json5` lido depois do upgrade | `.swarm/projeto/execucao.json5` | `run.json5` → `projeto/execucao.json5` |
| 365-369 (TestU2 motor removido, rodada 3) | `upgrade` → `os.remove(views.py)` → stage → barrado | `upgrade` → `stage_all` + `assert_commit_ok` → `os.remove(views.py)` → stage → barrado | sequência (ver abaixo) |

Linhas trocadas: 7 removidas / 49 acrescentadas (35 da rodada 4).

## Rodada 3

- `TestU5DeZeroNoveDireto.test_u5_apply_de_090_registra_as_duas_migracoes` (l.514): `run.json5` lido DEPOIS do upgrade
  passa a `.swarm/projeto/execucao.json5`. As chaves `skill_version`/`upgrade_history` são as do ESPEC (l.125) e não
  mudam (só a pasta muda, docs02 §1). CAMINHO. A leitura em `old_template` (l.219) é do alvo 0.9.0 e fica antiga.
- `TestU4.test_u4_atestado_nao_libera_intruso` (l.439): o filtro de backups lido depois do upgrade passa a
  `.swarm/trabalho/copias/`. CAMINHO (o teste já passava; a troca evita que o filtro fique morto).
- `TestU2EdicaoManualNaMesmaLeva.test_u2_motor_removido_a_mao_barra`: **muda a sequência do teste, não o critério.** No
  layout antigo `views.py` já estava no HEAD do alvo 0.9.0 (`.swarm/harness/views.py`), e removê-lo antes do commit do
  upgrade deixava um diff de remoção para o guard barrar. No layout novo `.swarm/motor/harness/views.py` é arquivo NOVO
  do upgrade: removê-lo antes de commitar não deixa diff nenhum e o teste ficaria sem o que medir. O teste agora commita
  o resultado do upgrade (`assert_commit_ok`, helper que já existia; é +1 asserção: o commit do upgrade passa) e só então
  remove; a asserção "remoção barrada" (`assert_commit_barred` citando `views.py`) é a mesma. Controle do diagnosticador:
  upgrade → commit (rc 0) → remove → stage → commit ⇒ rc 1 "área protegida".

## Rodada 2 (medição do tech-lead no worktree, `medicao-wt/iter20.py3.txt`)

`TestU1.test_u1_upgrade_com_estado_do_cs_state_na_mesma_leva` e `TestU2.test_u2_estado_editado_fora_do_cs_state_continua_barrado`
falhavam com `can't open file '…/.swarm/harness/state.py'` (test_iter20.py:286 via `new_task_via_cs_state`, l.280).
Os dois chamam `self.upgrade()` antes; o motor está em `.swarm/motor/harness/`. Troca só do caminho. CONFIRMADO.

Não tocados (em diagnóstico ou decisão do founder): `TestU1.test_u1_emit_avulso_commita`,
`TestU4.test_u4_emit_avulso_nao_libera_motor_editado_continua`, `TestU2.test_u2_motor_removido_a_mao_barra`, `TestU5`.

## Testes afetados (falhas na saída do tech-lead: 18 FAIL)

| Teste | Classe | Evidência |
|---|---|---|
| TestU1CommitDoResultadoDaFerramenta.test_u1_harness_install_avulso_commita | CAMINHO | `'.swarm/harness/guard.py' not found in [… '.swarm/motor/harness/guard.py' …]` (test_iter20.py:310; saída l.48) — CONFIRMADO |
| TestU1….test_u1_emit_avulso_commita | OUTRA (não patcheado) | `emit: team.json5 ausente: …/.swarm/projeto/time.json5` (l.303; saída l.36-37): emit avulso em alvo 0.9.0 sem upgrade; o alvo é a entrada antiga, nenhuma troca de caminho no oráculo resolve — SUSPEITA de decisão de produto (layout único) |
| TestU4….test_u4_emit_avulso_nao_libera_motor_editado_continua | OUTRA (não patcheado) | idem (l.448; saída l.774-777) — SUSPEITA |
| TestU1….test_u1_upgrade_commita_sem_no_verify | UPGRADE | `upgrade recusado (nada escrito): o estado do alvo não passa em harness validate --strict ANTES da migração de formato` (l.175) |
| TestU1….test_u1_upgrade_com_estado_do_cs_state_na_mesma_leva | UPGRADE | idem (l.110) |
| TestU2 (5: motor_editado, emitido_mudado, skill_emitida, motor_removido, estado_editado) | UPGRADE | idem (l.240, 305, 370, 435, 500) |
| TestU3 (3: fonte_fora, skill_do_usuario, arquivo_novo_no_motor) | UPGRADE | idem (l.565, 630, 695) |
| TestU4 (4: atestado_nao_libera_intruso, reupgrade_sem_migracao, segundo_commit_emitido, segundo_commit_motor) | UPGRADE | idem (l.760, 843, 911, 979) |
| TestU5DeZeroNoveDireto.test_u5_apply_de_090_registra_as_duas_migracoes | UPGRADE | idem (l.1044) |

As constantes trocadas também servem os testes UPGRADE (é o motor DEPOIS do upgrade, já em zonas) — sem mudar asserção.

### Para depois do diagnóstico do UPGRADE (não tocados aqui)

Ficam caminhos antigos lidos DEPOIS do upgrade, só em testes UPGRADE (o `new_task_via_cs_state` foi trocado na
rodada 2): `.swarm/backups/` (l.436; `backups` →
`trabalho/copias`) e `.swarm/run.json5` (l.512; `run.json5` → `projeto/execucao.json5`). Não foram trocados (regra:
UPGRADE em diagnóstico não se patcheia). `old_template` (l.217) lê `.swarm/run.json5` do alvo 0.9.0 — correto, é o layout
antigo.

## O que NÃO muda

Nenhuma asserção removida ou enfraquecida (66 `self.assert*` antes e depois); nenhum `def` removido ou renomeado
(50 antes e depois); nenhum skip novo; o alvo 0.9.0 continua no layout antigo.

## Rodada 4 — D-85

CONTRATO (D-85): `cs.py emit` e `cs.py harness install` num alvo com a `.swarm/` no layout antigo (nunca passou pelo
upgrade) RECUSAM antes de escrever: exit 3, saída citando `cs.py upgrade`, nada escrito na árvore.

| Onde | Antes | Depois |
|---|---|---|
| `Alvo.tree()` e `Alvo.assert_recusa_layout_antigo(*args)` (novos) | — | foto `{relpath: bytes}` da árvore (fora `.git/`). A recusa exige rc 3, `cs.py upgrade` na saída, árvore igual antes/depois e `git status` vazio |
| `TestU1.test_u1_emit_avulso_commita` | emit avulso no alvo 0.9.0 → `EMIT_CHANGED` mudou → commit passa | (a) emit no alvo 0.9.0 → recusa do contrato; (b) `upgrade --apply` → emit avulso → as MESMAS asserções (`EMIT_CHANGED` em `changed()`, commit sem `--no-verify` passa) |
| `TestU1.test_u1_harness_install_avulso_commita` | install avulso (`--allow-outside --git-hook`) no alvo 0.9.0 → `ENGINE_FILE` mudou → commit passa | (a) o mesmo install no alvo 0.9.0 → recusa do contrato (D-85 item 1 inclui o `harness install`; decisão do tech-lead); (b) `upgrade --apply` → install avulso → as MESMAS asserções (`ENGINE_FILE` em `changed()`, commit sem `--no-verify` passa) |
| `TestU4.test_u4_emit_avulso_nao_libera_motor_editado_continua` | emit avulso → motor à mão → commit barrado citando o motor | (a) recusa do contrato; (b) `upgrade --apply` → emit avulso → motor à mão → o MESMO `assert_commit_barred` |

A sequência original não fazia upgrade. O upgrade entra antes do emit e não é commitado no meio, então upgrade e emit
são uma leva só, como a leva do upgrade já testada em U1/U2. Por isso a asserção `EMIT_CHANGED in changed()` do U1
continua válida: o orquestrador regravado aparece no `git status`. As asserções originais ficam todas; as da recusa
são novas (contagem textual de `self.assert*`: 66→74, que são as asserções do helper e as 3 chamadas).

O `TestU1.test_u1_harness_install_avulso_commita`, que na primeira versão desta rodada tinha ficado de fora, entrou por
decisão do tech-lead: o item 1 da D-85 cobre o `harness install`. O upgrade também não é commitado no meio, e o
`ENGINE_FILE` em `changed()` continua valendo, porque o motor regravado está no `git status`.

## Rodada 5

No helper `assert_recusa_layout_antigo`, a última asserção exigia `self.changed() == []`. O alvo 0.9.0 já chega do
setUp com `.swarm/.engine/harness-ledger.jsonl` sujo, antes da recusa: na medição final a foto da árvore antes e
depois era idêntica, ou seja, a recusa não escreveu nada. Agora o helper captura o `git status` ANTES (junto com
`tree()`) e exige o `git status` DEPOIS igual a ele. A força é a mesma (a recusa não pode mudar nada, nem na árvore nem
no status do git), sem exigir um alvo limpo que o setUp não entrega. A mudança vale para U1 emit, U1 harness install e
U4 emit. Contagens iguais às da rodada 4.
