# 11-TASK-QA — Portão, oráculos e CA a CA

id: 11-TASK-QA
feature: iter35
tipo: QA
grupo: —
agente: QA
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: 10-TASK-DOCS-VERSAO (última correção da cadeia principal), 13-TASK-CONFERENCIA-INSTALADO (correção do B-130, fora da cadeia)
status: DONE
gate: PASS

## Goal
Rodar o portão (cópia limpa = HEAD + arquivos da feature, 2 Pythons, oráculo iter35 e os oráculos antigos afetados depois das mudanças oficiais, `def` removido) e conferir CA a CA. NÃO corrigir nada.

## Contexto
CA-01..CA-09; Critério de parada do FEATURE.md.

## Subtasks
1. Montar a lista = união dos Arquivos permitidos das CORRECAO.
2. Rodar o portão e ler `RESULTADO:`.
3. Registrar CA a CA e o tamanho da `.swarm` antes/depois no Handoff.

## Invariants
- Só o que o portão testou entra no commit.

## Scope IN / OUT
IN: execução e registro. OUT: código.

## Arquivos permitidos
- `.claude/state/features/iter35/TASKS/11-TASK-QA.md`

## AC
- `RESULTADO: VERDE`; 9/9 CAs verdes nos 2 Pythons; oráculos antigos verdes.

## DoD
- Handoff com o caminho de `local/portao-iter35/portao.out` e o resultado por CA.

## Verificação
```bash
bash .claude/tools/portao.sh iter35 --oraculo campanhas/iter35/oraculo:test_iter35 --lista local/portao-iter35.lista
```

## Handoff

### Ciclo 1 — REJECT (QA interrompido)
- QA: Claude Code · general-purpose · sonnet.
- O agente morreu com o sono da máquina e foi encerrado a pedido, sem novos comandos.
- O portão dele (portao.sh do HEAD) ficou VERMELHO, sem FIM:
  - iter10: 20 falhas + 1 erro;
  - iter16: 6 falhas;
  - iter27: 1 falha (3.13) / 2 falhas (3.9);
  - iter31: 2 falhas;
  - cslib: SEM RESULTADO.
- Diagnóstico por 2 diagnosticadores, depois as reaberturas 02/03/04/08 e as decisões D-106/D-107 (ver HISTORICO).
- Retorno guardado em `local/tech-lead/iter35/11/retorno-qa-1.txt`.

### Ciclo 2 — ACCEPT
- **Portão** rodado pelo tech-lead com o portao.sh da cópia (task 13), via `local/tech-lead/iter35/11/rodar-portao.sh`.
  - 2026-12-26 21:01 → 22:42, HEAD c6a0f1e, 154 arquivos, 2 Pythons (3.13.3 e 3.9.6).
  - `local/portao-iter35/portao.out`: **RESULTADO: VERDE · FIM**, rc=0, 83 resultados OK, 0 FAIL/ERROR/SEM RESULTADO.
  - Nenhum `def` removido. Sem "FABRICA NO HOME" (home-antes = home-depois = vazio).
  - Suítes, todas OK nos 2 Pythons: cslib 61, doctests 26, emit 147, facts 6, harness 789/16 skips, interview 8, memory 96, panel 13, probes 89, sanitize 8, scan 90/1 skip, stage 54, team 72, upgrade 139/7 skips, verify 34, evals 10, harness-dev 85.
  - Oráculos, OK nos 2 Pythons: iter35 44/44, iter15 28, iter19 39, iter21 64, iter27 84, iter31 82, iter33 10, iter16 por classe (U1×2, U2, U3, U4, U8–10, U11, U5-orchestrator, U12) e os 5 testes do U5CheckDiff (sem o guard_off).
  - Portão anterior interrompido por erro do tech-lead: no zsh, `$O16:t…` é modificador de histórico, e as classes do iter16 apontaram para um diretório inexistente. Guardado em `portao-2-interrompido.out`; o comando passou para um script bash que confere os diretórios antes de rodar.
- **D-106 (conferência à parte, HEAD × cópia limpa do portão, 2 Pythons)**, `local/tech-lead/iter35/11/apart.out`:

  | Oráculo | Falhas no HEAD | Falhas na cópia | Novas |
  |---|---|---|---|
  | iter10 `test_estado_arvore` | 29 | 21 | 0 |
  | iter16 U5 guard_off | 1 | 1 | 0 |
  | iter11 | 10 | 10 | 0 |

  - HOME temporário vazio nos 12 logs.
  - Defeito de rótulo do script: `/usr/bin/python3` também sai como `python3`, então os `.falhas` guardam só o bloco do 3.9. A comparação de cada bloco foi feita ao fim dele.
- **QA ciclo 2:** Claude Code · general-purpose · sonnet, instância nova.
  - Conferiu o portão e o apart, e rodou `test_iter35 -v` (3.13) contra a cópia limpa: 44 OK em 310 s.
  - Matriz: CA-01 4 · CA-02 5 · CA-03 3 · CA-04 7 · CA-05 4 · CA-06 5 · CA-07 5 · CA-08 4 · CA-09 4 testes, todos PASS em 3.13 (verboso) e 3.9 (agregado do portão). TestCalibracao 3 PASS.
  - **SWARM** (alvo-fixture, `full_factory()`):

    | Árvore | `.swarm` | Pasta da fábrica | Raiz do `.swarm` |
    |---|---|---|---|
    | HEAD | 124 arquivos / 1.063.516 B | — | `.engine .gitignore LEIA-ME.md docs fonte motor projeto regeneracao sanitize.json5 trabalho` |
    | Cópia | 59 arquivos / 940.085 B | 31 arquivos / 64.001 B | `.engine .gitignore motor projeto trabalho` |

  - `oracle verify`: oráculo intacto.
  - Snapshots antes e depois do QA (cópia, cópia limpa do portão, projeto vivo): `mudou` vazio. `~/.codebase-specialists` inexistente.
- **Limites:**
  - por-CA no 3.9 só pelo agregado (44/44);
  - a régua não mede qualidade de uso real.

### Ciclo 3 — ACCEPT (depois da reabertura CA-07 de 05/07/08)
- **Por que houve ciclo 3:** a review da feature (ciclo 1, CHANGES_REQUESTED) encontrou o CA-07 aberto. As tasks 05, 07 e 08 foram reabertas e o código mudou, então o ACCEPT do ciclo 2 deixou de valer.
- **Portão** rodado pelo tech-lead (`rodar-portao.sh`): 2026-12-27 00:27 → 01:57, HEAD c6a0f1e, 154 arquivos.
  - Resultado: **RESULTADO: VERDE · FIM**, 2 Pythons, 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
  - Suítes: harness 803/16 skips (+14 testes do CA-07), emit 152, verify 38, e as demais iguais às do ciclo 2.
  - Oráculos: iter35 44/44, 15, 16 (por classe, sem o guard_off), 19, 21, 27, 31 e 33, todos verdes nos 2 Pythons.
  - Cópia guardada em `portao-4-verde.out`.
- **D-106** (`apart.out`, rótulos com versão py313/py39):

  | Oráculo | HEAD | Cópia | Falhas novas |
  |---|---|---|---|
  | iter10 | 29 | 21 | 0 |
  | iter16-U5 guard_off | 1 | 1 | 0 |
  | iter11 | 10 | 10 | 0 |

  Os resultados foram idênticos nos 2 Pythons, e o HOME temporário ficou vazio.
- **QA ciclo 3:** Claude Code · general-purpose · sonnet, instância nova.
  - Execução própria: `test_iter35 -v` em python3, 44/44 em 179 s. Matriz por CA igual à do ciclo 2, todos PASS (o 3.9 vem do agregado do portão).
  - CA-07: inclui as classes novas `TravaDaFabrica` (4), `TestCA07TravaDoEmit` (5), `TestInstallTravaDaFabrica` (4), `TestInstallPreChecagemDoEstado` (7) e `TestInstallPreChecagemBoardLegado` (3), todas verdes nas suítes do portão.
  - SWARM: HEAD com 124 arquivos / 1.063.506 B; cópia com 59 arquivos / 940.083 B, mais a pasta da fábrica com 31 arquivos / 64.001 B.
  - `oracle verify`: intacto.
  - Snapshots da cópia e da cópia limpa do portão: o QA não escreveu nada.

### Ciclo 4: ACCEPT (depois das reaberturas 03, 04 e 09, D-108)

- **Portão** (`rodar-portao.sh`, 2026-12-27 09:57 → 11:54, HEAD c6a0f1e, 154 arquivos)
  - Resultado: **RESULTADO: VERDE · FIM** nos 2 Pythons. 83 OK, 0 falhas.
  - Nenhum `def` removido. Sem FABRICA NO HOME.
  - Suítes: harness 803, emit 152, verify 38, upgrade 157/7, probes 98, sanitize 12.
  - Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
  - Saída guardada em `portao-5-verde.out`.
- **D-106** (`apart.out`): falhas iguais no HEAD e na cópia, nada novo. Idêntico nos 2 Pythons. HOME temporário vazio nas 12 execuções.
  - iter10: 29 no HEAD × 21 na cópia, 0 novas.
  - iter16-U5 guard_off: 1 × 1, 0 novas.
  - iter11: 10 × 10, 0 novas.
- **QA ciclo 4:** Claude Code · general-purpose · sonnet, instância nova.
  - `test_iter35 -v` em python3: 44/44 em 267,7 s.
  - Matriz CA-01 a CA-09: toda PASS. O 3.9 vem do agregado do portão.
  - CA-07: oráculo (5) mais as classes de trava em 6 suítes.
  - SWARM:
    - HEAD: 124 arquivos / 1.063.681 B.
    - Cópia: 59 arquivos / 940.119 B, mais a pasta da fábrica com 31 / 64.001 B.
  - `oracle verify`: intacto.
  - Snapshots: o QA não escreveu nada.

### Ciclo 5: ACCEPT (depois da reabertura da 03, `probes existence`)

**Portão** (`rodar-portao.sh`, 2026-12-27 12:31 → 13:59, HEAD c6a0f1e, 154 arquivos)
- **RESULTADO: VERDE · FIM** nos 2 Pythons.
- 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
- Suítes: harness 803, emit 152, verify 38, upgrade 157, probes 105, sanitize 12.
- Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
- Saída guardada em `portao-6-verde.out`.

**D-106** (`apart.out`): idêntico nos 2 Pythons, nada novo. HOME temporário vazio.

| Oráculo | HEAD | Cópia | Novas |
|---|---|---|---|
| iter10 | 29 | 21 | 0 |
| iter16-U5 guard_off | 1 | 1 | 0 |
| iter11 | 10 | 10 | 0 |

**QA ciclo 5:** Claude Code · general-purpose · sonnet, instância nova.
- `test_iter35 -v` em python3: 44/44 em 182 s.
- Matriz CA-01..CA-09: toda PASS. O 3.9 vem do agregado do portão.
- SWARM:
  - HEAD: 124 arquivos / 1.063.502 B.
  - Cópia: 59 arquivos / 940.083 B, mais a pasta da fábrica com 31 arquivos / 64.001 B.
- `oracle verify`: intacto.
- Snapshots: o QA não escreveu.

### Ciclo 6: ACCEPT (depois da reabertura de 02 e 04, porteiro do rastro, CA-04)

**Portão** (`rodar-portao.sh`, de 2026-12-27 15:07 a 15:44)
- HEAD 4b01129, que é c6a0f1e mais um commit que só mexe em `.claude/state/`; 154 arquivos.
- **RESULTADO: VERDE · FIM** nos 2 Pythons: 83 OK, 0 falhas, nenhum `def` removido, sem FABRICA NO HOME.
- Suítes: cslib 76, harness 803, emit 152, verify 38, upgrade 157, probes 105, sanitize 12.
- Oráculos: iter35 44/44, iter15, iter16 (por classe, sem o guard_off), iter19, iter21, iter27, iter31 e iter33.
- Saída guardada em `portao-7-verde.out`.

**D-106** (`apart.out`): idêntico nos 2 Pythons, nenhuma falha nova. HOME temporário vazio nas 12 execuções.

| Oráculo | HEAD | Cópia | Novas |
|---|---|---|---|
| iter10 | 29 | 21 | 0 |
| iter16-U5 guard_off | 1 | 1 | 0 |
| iter11 | 10 | 10 | 0 |

**QA ciclo 6:** Claude Code · general-purpose · sonnet, instância nova.
- `test_iter35` em python3: 44/44 em 79 s.
- Matriz CA-01 a CA-09: toda PASS. O 3.9 vem do agregado do portão.
- SWARM: o HEAD tem 124 arquivos / 1.063.652 B. A cópia tem 59 arquivos / 940.114 B, mais a pasta da fábrica com 31 arquivos / 64.001 B.
- `oracle verify`: intacto.
- Snapshots: o QA não escreveu nada.
