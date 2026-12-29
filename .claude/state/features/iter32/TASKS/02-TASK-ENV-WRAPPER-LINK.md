# 02-TASK-ENV-WRAPPER-LINK — `env` com nome inválido, programa desconhecido antes do git e `link`

id: 02-TASK-ENV-WRAPPER-LINK
feature: iter32
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-01, CA-02, CA-03, CA-10
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Depois de `env` (e de `env --`), todo token com `=` antes do programa é atribuição; nome que não é identificador ⇒
não analisável (recusa com motivo). Programa fora de `WRAPPERS` que recebe `git` como argumento ⇒ não analisável.
`link` entra em `WRITE_DEST` com a semântica de `ln`. NÃO mexer em config/ambiente do git (task 03) nem em variável
no caminho (task 04); NÃO enfraquecer recusa existente.

## Contexto
CA-01, CA-02, CA-03, CA-10. Âncoras: `scripts/harness/engine/bashscan.py:567` (só reconhece
`^[A-Za-z_][A-Za-z0-9_]*=`), `:587` (`prog_tok`), `:903` (`_skip_wrapper_opts`), `:26` (`WRAPPERS`), `:32`
(`WRITE_DEST`). E2: F1, F2, F3.

## Subtasks
1. Rodar TestCA01..03 e TestCA10 do oráculo na cópia e ver os D falharem (RED).
2. Corrigir a leitura de atribuições depois de `env`, a regra do programa desconhecido antes do git e o `link`.
3. Escrever `test_iter32_env.py` (por ator, com git real onde couber) e rodar oráculo + suíte `harness` nos 2 Pythons.

## Invariants
- `env LANG=C`, `env -i`, `env -u NOME`, `nice git status` mantêm o veredito do HEAD (CA-10).
- Nenhum `def` existente some.

## Scope IN / OUT
IN: leitura de prefixo/wrapper/`link` no `bashscan.py`. OUT: chaves e variáveis do git, caixa, flag repetida, docs.

## Arquivos permitidos
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter32_env.py`

## AC
- TestCA01, TestCA02, TestCA03 e TestCA10 verdes nos 2 Pythons; suíte `harness` verde.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists && (cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter32.TestCA01 test_iter32.TestCA02 test_iter32.TestCA03 test_iter32.TestCA10) && (cd scripts/harness/tests && python3 -m unittest test_iter32_env)
```

## Handoff
