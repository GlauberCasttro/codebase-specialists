# 02-TASK-TABELA-NOMES — Mapa único de renomeação e tabela de sinônimos no motor

id: 02-TASK-TABELA-NOMES
feature: iter31
tipo: CORRECAO
grupo: G1
agente: corretor (papel; executor real e model no Handoff)
CA: CA-03, CA-04
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Criar a fonte única de nomes (D-66 item 2): `nomes.json5` (binários, subcomandos, flags, skills, atalhos, arquivos emitidos, pastas — antigo → novo, conforme o mapa aprovado) e `nomes.py` (consulta: pt→canônico en e en→pt, normalização de binário por basename e de subcomando/flag) no motor, copiável ao alvo. NÃO trocar ainda os nomes no resto do motor (task 03), NÃO criar segunda tabela em outro lugar.

## Contexto
CA-03, CA-04. Mapa: `.claude/state/frentes/frente-portugues/`/01-MAPA-DE-RENOMEACAO.md. Precedentes: `state.py:866-884` (`_deprecated_aliases`, `PT_NEW_FLAGS`) e `hcore.py:1040` (`rewrite_pt_flags`) — mecanismo inverso hoje (pt→en com aviso).

## Subtasks
1. Escrever `nomes.json5` a partir do mapa aprovado (1 entrada por nome; sem duplicata).
2. Escrever `nomes.py` com a API de consulta e testes em `test_iter31_nomes.py`.
3. Rodar a suíte do harness nos 2 Pythons (nada muda de comportamento ainda).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- A tabela é a única fonte de nomes; ninguém mais declara lista de sinônimos.

## Scope IN / OUT
IN: dados e consulta de nomes. OUT: usar a tabela nas pontes (03), instalador (04), emissor (06).

## Arquivos permitidos
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/engine/nomes.py`
- `scripts/harness/tests/test_iter31_nomes.py`

## AC
- `test_iter31_nomes.py` verde nos 2 Pythons; toda entrada do mapa aprovado presente.

## DoD
- Régua da task verde (e2e-loop seletivo); diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd scripts/harness/tests && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -q test_iter31_nomes
```

## Handoff
