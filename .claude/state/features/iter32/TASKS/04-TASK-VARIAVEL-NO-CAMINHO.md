# 04-TASK-VARIAVEL-NO-CAMINHO — Ato humano não se esconde atrás de variável de shell

id: 04-TASK-VARIAVEL-NO-CAMINHO
feature: iter32
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-07, CA-10
depends: 03-TASK-CONFIG-AMBIENTE (mesmo arquivo, bashscan.py: em série)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Chamada de script (interpretador + caminho) cujo caminho depende de variável de shell (`python3 $HP/state.py …`,
com a atribuição antes na mesma linha por `;` ou `&&`, ou sem ela) ⇒ não analisável (recusa com motivo), nos 2 atores.
NÃO tentar expandir variáveis (fail-closed, decisão da E1); NÃO mudar o veredito de caminho literal.

## Contexto
CA-07, CA-10. Âncora: `scripts/harness/engine/bashscan.py:587` recusa variável no PROGRAMA mas não no caminho do
script; a detecção da chamada ao harness (`harness_calls`) compara caminho real. E2: F8 (`$S` no subcomando já é
recusado — não regredir).

## Subtasks
1. Rodar TestCA07 e TestCA10 do oráculo na cópia e ver os D falharem (RED).
2. Recusar caminho de script com `$` quando o programa é interpretador (ou o próprio caminho é o programa).
3. Escrever `test_iter32_variavel.py` (por ator) e rodar oráculo + suíte `harness` nos 2 Pythons.

## Invariants
- `python3 scripts/x.py` e `python3 .swarm/motor/harness/state.py <leitura>` mantêm o veredito do HEAD (CA-10).
- Nenhum `def` existente some.

## Scope IN / OUT
IN: variável no caminho de script no `bashscan.py`. OUT: config/ambiente do git, caixa, flag repetida, docs.

## Arquivos permitidos
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter32_variavel.py`

## AC
- TestCA07 e TestCA10 verdes nos 2 Pythons; suíte `harness` verde.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists && (cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter32.TestCA07 test_iter32.TestCA10) && (cd scripts/harness/tests && python3 -m unittest test_iter32_variavel)
```

## Handoff
