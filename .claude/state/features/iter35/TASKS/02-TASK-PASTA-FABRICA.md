# 02-TASK-PASTA-FABRICA — Pasta da fábrica por alvo e trava de escrita

id: 02-TASK-PASTA-FABRICA
feature: iter35
tipo: CORRECAO
grupo: G1
agente: corretor
CA: CA-07, CA-08
depends: 01-TASK-ORACULO (o oráculo congelado é a régua)
status: PENDENTE
gate: PENDENTE

## Goal
Criar o resolvedor da pasta da fábrica (`~/.codebase-specialists/<nome>-<hash do caminho real>/`, `CS_FABRICA_DIR` para testes), marcar no mapa de zonas quais zonas são da fábrica, fazer o resolvedor mandar essas zonas para a pasta da fábrica e abrir a trava de escrita SÓ para ela. Inventário e grafo passam a `projeto/conhecimento/`; `brief-schema.json5` a `motor/harness/`; backups do motor a `copias/` da fábrica. NÃO mudar o formato de nenhum arquivo; NÃO abrir a trava para outro caminho.

## Contexto
CA-07, CA-08. Âncoras: `scripts/cslib/paths.py:146` (trava), `scripts/cslib/zonas.py:62` (swarm_path), `scripts/harness/engine/nomes.json5:169` (mapa), `scripts/harness/engine/hcore.py` (zpath do motor, backups).

## Subtasks
1. RED: TestCA07/TestCA08 do oráculo.
2. Resolvedor da pasta da fábrica + zonas marcadas no mapa.
3. Trava de escrita admite só a pasta da fábrica do alvo; testes da cslib.
4. GREEN nos 2 Pythons.

## Invariants
- Nenhum `def` removido.
- Zonas da árvore D-92 continuam resolvendo para dentro do alvo.

## Scope IN / OUT
IN: resolvedor, mapa, trava. OUT: os estágios (03–05), emit, install, upgrade.

## Arquivos permitidos
- `scripts/cslib/fabrica.py`
- `scripts/cslib/paths.py`
- `scripts/cslib/zonas.py`
- `scripts/cslib/evidence.py`
- `scripts/cslib/log.py`
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/engine/hcore.py`
- `scripts/team/_shared_tmp/common.py`
- `scripts/team/_shared_tmp/factsio.py`
- `scripts/team/_shared_tmp/cardtext.py`
- `scripts/cslib/tests/test_paths.py`
- `scripts/cslib/tests/test_zonas.py`
- `scripts/cslib/tests/test_iter35_fabrica.py`

## AC
- TestCA07 e TestCA08 verdes; suítes cslib e harness verdes.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA07 test_iter35.TestCA08
```

## Handoff
