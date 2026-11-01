# 07-TASK-VERSAO — 0.17.0: VERSION, migração (harness + emit) e docs do upgrade

id: 07-TASK-VERSAO
feature: iter29
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-09
depends: 02-TASK-SESSAO (motor da sessão entra na versão), 04-TASK-CONSOLIDATE (memória entra na versão; fim da série G2), 06-TASK-TEXTOS (textos entram na versão; fim da série G3)
status: IN_PROGRESS
gate: PENDENTE

## Goal
VERSION 0.17.0 e README; UMA entrada nova `to: "0.17.0"` no fim de `references/migrations.json5` (harness + emit, mesmo
formato da 0.16.0; sem item-status: nenhum arquivo de item muda); `docs/09-upgrade.md` com a seção "Migração 0.17.0"
(o que muda no alvo; config do alvo não precisa mudar para o runner .NET); teste de upgrade relativo à VERSION. NÃO
editar entradas antigas da migração, NÃO tocar código do motor.

## Contexto
CA-09. Âncoras: `references/migrations.json5` (entrada `to: "0.16.0"` da iter28 como modelo), `docs/09-upgrade.md`
(seção "Migração 0.16.0"), `scripts/upgrade/tests/test_iter28_upgrade.py` (modelo do teste relativo à VERSION); F10 da E2
(o runner .NET vem do motor, não do config).

## Subtasks
1. Rodar TestCA09 do oráculo congelado contra a cópia e ver os D falharem (RED).
2. VERSION, README, entrada 0.17.0 e a seção do docs/09.
3. Teste `scripts/upgrade/tests/test_iter29_upgrade.py`; oráculo INTEIRO e suítes upgrade/doctests/emit nos 2 Pythons.

## Invariants
- Histórico da migração intacto (diff só acrescenta); events.jsonl e lições do alvo iguais depois do upgrade.

## Scope IN / OUT
IN: versão, migração, docs do upgrade. OUT: motor, memória, textos de uso (06).

## Arquivos permitidos
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter29_upgrade.py`
- `scripts/upgrade/tests/test_iter28_upgrade.py`

Nota (2026-11-01): `test_iter28_upgrade.py` entrou por autorização do founder ("Autorizar", D-60): 2 testes comparavam com
a VERSION atual e quebram em qualquer subida de versão; o ajuste só os ancora na 0.16.0, sem mudar asserção.

## AC
- TestCA09 passa e o oráculo iter29 inteiro passa nos 2 Pythons.

## DoD
- Régua seletiva verde; diff só nos Arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../../local/work/iter29/codebase-specialists python3 -m unittest test_iter29
```

## Handoff
