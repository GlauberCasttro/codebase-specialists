# 10-TASK-DOCS-VERSAO — Docs e referências com a árvore nova; VERSION 0.21.0

id: 10-TASK-DOCS-VERSAO
feature: iter35
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-01
depends: 09-TASK-UPGRADE-LIMPA (a entrada do catálogo descreve a migração do upgrade)
status: PENDENTE
gate: PENDENTE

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

## AC
- 0 citação a zona antiga como zona do alvo (fora a nota de migração); suítes doctests e upgrade verdes.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
grep -rnE 'regeneracao/|\.swarm/fonte|LEIA-ME|trabalho/temporario|trabalho/copias' docs references SKILL.md MODO-DE-USO.md | grep -v migr; cd scripts/doctests && python3 -m unittest discover -s tests
```

## Handoff
