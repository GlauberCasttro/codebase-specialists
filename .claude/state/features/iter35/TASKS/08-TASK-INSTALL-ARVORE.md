# 08-TASK-INSTALL-ARVORE — Install e replace só com a árvore canônica

id: 08-TASK-INSTALL-ARVORE
feature: iter35
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-01, CA-05
depends: 07-TASK-EMIT-SEM-FONTE (o install lista o que o emit escreve)
status: PENDENTE
gate: PENDENTE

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
