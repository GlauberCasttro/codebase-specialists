# 04-TASK-VERSAO — 0.18.0: VERSION, migração harness e docs do upgrade

id: 04-TASK-VERSAO
feature: iter30
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-08
depends: 02-TASK-GIT-CONFIG (o guard corrigido do git entra na versão), 03-TASK-SYMLINK (o guard corrigido do symlink entra na versão)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Subir a VERSION para 0.18.0 e levar o guard corrigido aos alvos: entrada `to: "0.18.0"` em
`references/migrations.json5` com a ação `harness` (reinstala o motor; sem refazer entrevista, roster, cartões,
memória nem board; sem reescrever `.swarm/events.jsonl`), `version` do catálogo = 0.18.0, seção
`## Migração 0.18.0` em `docs/09-upgrade.md` (o que fecha: as portas de config do git e o falso "fora do projeto"
sob symlink; o que NÃO cobre: chaves que executam comando, B-97) e a versão no README. NÃO mudar entradas antigas do
catálogo, NÃO tocar código do motor (G1/G2), NÃO escrever teste relativo à VERSION atual além de "maior que 0.17.0"
(lição D-60).

## Contexto
CA-08. Precedentes: entrada 0.17.0 (`references/migrations.json5:159`) e a do hotfix do guard da iter24
(`references/migrations.json5:111`); `docs/09-upgrade.md:262`; `README.md:10` (`Versão: **0.17.0**`);
`scripts/upgrade/tests/test_iter29_upgrade.py` (padrão de teste do catálogo ancorado na versão antiga).

## Subtasks
1. Rodar TestCA08 do oráculo congelado e ver falhar (RED).
2. VERSION, README, entrada 0.18.0 e `version` do catálogo, seção do docs.
3. `test_iter30_upgrade.py` ancorado na 0.17.0; oráculo, suítes de upgrade e os oráculos de versões anteriores nos 2
   Pythons (GREEN).

## Invariants
- Entradas 0.16.0 e 0.17.0 do catálogo intactas; os testes de upgrade da iter28/iter29 seguem verdes sem edição.
- Nenhum `def` existente some.

## Scope IN / OUT
IN: versão, catálogo, docs do upgrade, README. OUT: código do motor, outras seções do docs.

## Arquivos permitidos
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter30_upgrade.py`

## AC
- TestCA08 passa e o oráculo iter30 inteiro passa nos 2 Pythons.

## DoD
- Régua da task verde (e2e-loop seletivo); diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter30/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter30 2>&1 | tail -5
```

## Handoff
