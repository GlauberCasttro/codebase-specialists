# 10-TASK-DOCS-VERSAO — Docs e referências com a árvore nova; VERSION 0.21.0

id: 10-TASK-DOCS-VERSAO
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-01
depends: 09-TASK-UPGRADE-LIMPA (a entrada do catálogo descreve a migração do upgrade)
status: DONE
gate: PASS

## Goal
Docs, referências, SKILL.md e MODO-DE-USO descrevem a árvore canônica e a pasta da fábrica; VERSION 0.21.0 com entrada em `references/migrations.json5` e a linha "Versão: **0.21.0**" no README (a 0.20.0 é da iter34). NÃO reescrever seções que não falam das zonas. O B-130 é da task 13.

## Contexto
CA-01. Âncoras: 25 arquivos de docs/referências que citam `regeneracao`, `fonte/`, `LEIA-ME`, `temporario`, `copias`, `docs/brief-schema` (E2).

## Subtasks
1. Trocar as descrições das zonas.
2. VERSION, catálogo e README.
3. Suítes que leem docs/referências verdes.

## Invariants
- Só texto e versão; nenhum código.

## Scope IN / OUT
IN: docs, referências, versão. OUT: código; conferência do instalado (task 13).

## Arquivos permitidos
- `docs/01-conceitos.md`
- `docs/02-harness.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/08-limites-e-defeitos-conhecidos.md`
- `docs/09-upgrade.md`
- `docs/README.md`
- `docs/fases/00-visao-geral.md`
- `docs/fases/01-init.md`
- `docs/fases/02-scan.md`
- `docs/fases/03-specialize.md`
- `docs/fases/04-round-table.md`
- `docs/fases/05-validate.md`
- `docs/fases/06-approve.md`
- `docs/exemplos/walkthrough-py-billing.md`
- `references/ARCHITECTURE.md`
- `references/harness.md`
- `references/platforms.md`
- `references/probes.md`
- `references/team-schema.md`
- `references/prompts.json5`
- `references/stages.json5`
- `references/migrations.json5`
- `SKILL.md`
- `MODO-DE-USO.md`
- `README.md`
- `VERSION`
- `scripts/stage/tests/test_iter4_stages.py`
- `scripts/doctests/tests/test_commands_parse.py`

## AC
- 0 citação a zona antiga como zona do alvo (fora a nota de migração); suítes doctests e upgrade verdes.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
grep -rnE 'regeneracao/|\.swarm/fonte|LEIA-ME|trabalho/temporario|trabalho/copias' docs references SKILL.md MODO-DE-USO.md | grep -v migr; cd scripts/doctests && python3 -m unittest discover -s tests
```

## Handoff
- **Executores** (Claude Code · general-purpose):
  - **Ciclo 1 (sonnet)**, 29 arquivos:
    - `VERSION` 0.21.0; a linha "Versão: **0.21.0**" do `README.md` (D-96);
    - `references/migrations.json5`: `version: "0.21.0"` e a entrada `to: "0.21.0"` com `actions: [{kind: "harness"}]`. `mover-para-fabrica` não foi listada: ela entra sozinha no plano;
    - a árvore canônica D-92 e a pasta da fábrica em `docs/02`, `references/{ARCHITECTURE,harness}.md`, `SKILL.md`, `MODO-DE-USO.md`, `docs/README.md`, `docs/01`;
    - `veredito.md` e G4 NOT_RUN em `docs/01` e `docs/02`;
    - `--out` dentro do alvo dá rc 2 e o destino é `{tmp}`: `SKILL.md`, `references/{probes.md,prompts.json5,stages.json5}`, `docs/08`, `docs/fases/05`;
    - `docs/09-upgrade.md`: backup em `fabrica:copias/upgrade-<de>-<para>/`, a ação `mover-para-fabrica`, uma nota de que a tabela da 0.19.0 é histórica e a seção nova "Migração 0.21.0", que é a única onde as zonas antigas aparecem como alvo;
    - troca de caminho em `docs/05`, `docs/fases/00..04,06`, `docs/exemplos/walkthrough-py-billing.md`, `references/{platforms,team-schema}.md`;
    - `scripts/stage/tests/test_iter4_stages.py` e `scripts/doctests/tests/test_commands_parse.py`: só o caminho esperado (D-105).
  - **Ciclo 2 (opus):**
    - `docs/06-referencia-cli.md` regenerado só pelo gerador (`scripts/doctests/gerar_referencia_cli.py --write`), depois das reaberturas de texto da 05 e da 09;
    - 3 ajustes de texto (F-2, F-3, F-4) em `docs/fases/05-validate.md`, `docs/exemplos/walkthrough-py-billing.md` e `docs/09-upgrade.md:81`.
- **Escopo:** conferido por snapshot nos 2 ciclos, todos os arquivos dentro da lista de 29; projeto vivo intacto. Nenhum código, fora os 2 testes.
- **CA-01 (texto):** TestCA01 4/4. Varredura do AC rodada pelo tech-lead (`grep -rnE 'regeneracao/|\.swarm/fonte|LEIA-ME|trabalho/temporario|trabalho/copias' docs references SKILL.md MODO-DE-USO.md`). O que sobra é só:
  - (a) `fabrica:regeneracao/...` e `<pasta da fábrica>/regeneracao/...`, a subpasta real DENTRO da fábrica (esta segunda forma vem do help de probes e panel);
  - (b) a tabela histórica da Migração 0.19.0 (`docs/09-upgrade.md:527-559`, com a nota da l.564);
  - (c) a seção "Migração 0.21.0" (`docs/09-upgrade.md:637-652`);
  - (d) negações ("o install não grava LEIA-ME/docs; o emit não grava fonte/");
  - (e) `references/harness.md:22`, que lista o conteúdo da pasta da fábrica.
- **Régua do tech-lead** (`e2e.py rodar --suites doctests,upgrade,emit,stage`, com `CS_FABRICA_DIR` temporário), VERDE nos 2 Pythons:

  | Suíte | `python3` | `/usr/bin/python3` |
  |---|---|---|
  | doctests | 26 OK | 26 OK, 1 skip (região do docs/06 só vale em ≥3.10, como no HEAD) |
  | upgrade | 139 OK, 7 skips | 139 OK, 7 skips |
  | emit | 147 OK | 147 OK |
  | stage | 54 OK | 54 OK |

  - Gerador `--check`: rc 0 no 3.13. No 3.9 dá rc 1, só por formatação do argparse; o tech-lead confirmou que o HEAD também dá rc 1 no 3.9.
  - `comm -23` nos 2 testes: vazio.
  - guard-privacidade: 0 nos 29 arquivos, arquivo por arquivo.
  - `~/.codebase-specialists`: inexistente.
- **Revisão** (instâncias isoladas, sonnet; o snapshot confirma que nenhuma escreveu):
  - revisor 1: CHANGES_REQUESTED. F-1 (o `docs/06` divergia do help, por depender das reaberturas de texto da 05 e da 09) e 3 MENORES de texto. O conteúdo foi julgado certo: entrada e nota 0.21.0 batem com a ação real do upgrade, e nenhuma seção foi reescrita fora das zonas;
  - revisor 2, sobre o ciclo 2: APPROVED, sem findings.
- **Conferência do tech-lead que reabriu outras tasks:** mensagens de código ao usuário com zona antiga, em `scripts/verify/cli.py` (05) e `scripts/upgrade/cli.py` (09). Foram corrigidas nas reaberturas de texto, aprovadas, e só então o `docs/06` foi regenerado.
- **Ressalvas:**
  - 2 linhas do help do `panel` e do `probes` usam o rótulo `<pasta da fábrica>/regeneracao/...` em vez de `fabrica:`. Está correto, só não é uniforme;
  - limite conhecido, que já estava no HEAD e foi atualizado em `docs/08`, `probes.md` §11 e `docs/fases/05`: a cópia do exame em `{tmp}` é irmã de `fabrica:regeneracao/`, então o banco de sondas fica alcançável por caminho relativo. Para certificação estrita, use um `--out` fora do alvo e da fábrica.
