# 04-TASK-PACOTES — Regras de Go, Java, Kotlin e PHP

id: 04-TASK-PACOTES
feature: iter37
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-03, CA-05, CA-06, CA-09
depends: 02-TASK-MOTOR (usa o contrato do motor)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Criar `ligacoes_go.py`, `ligacoes_jvm.py` (Java e Kotlin) e `ligacoes_php.py`: liga pelo tipo, função ou constante citados, no mesmo
pacote sem import e no pacote importado só pelo que é usado. NÃO inferir uso só por membro (fora do escopo); NÃO ligar ao pacote inteiro.

## Contexto
CA-03. Medido em `local/criar-iter37/lings/mede.py`: Go liga `caixa.go` a 3 arquivos quando usa 1; Java com `.*` acha 0 de 2; Kotlin e
PHP perdem o mesmo pacote. Hoje: `scripts/scan/l1_graph.py:262` (Go), `:268` (JVM), `:347` (PHP).

## Subtasks
1. Go: pacote pelo `go.mod`, apelido de import, import só por efeito, `_test.go` e pacote `x_test`.
2. Java e Kotlin: mesmo pacote, `.*`, import estático, função de topo em Kotlin.
3. PHP: mesmo namespace, `use` com apelido e em grupo, nome completo com `\\`.
4. Escrever `test_iter37_pacotes.py` e rodar o oráculo nos 2 Pythons.

## Invariants
- Só stdlib, Python 3.9+; nenhum processo externo novo no scan.
- Na dúvida entre dois destinos, não liga e conta como ambíguo.
- Mesma entrada, mesma saída nos 2 Pythons. Nenhum `def` existente some.

## Scope IN / OUT
IN: Go, Java, Kotlin, PHP. OUT: C#, Ruby, Rust, TypeScript.

## Arquivos permitidos
- `scripts/scan/ligacoes_go.py`
- `scripts/scan/ligacoes_jvm.py`
- `scripts/scan/ligacoes_php.py`
- `scripts/scan/tests/test_iter37_pacotes.py`

## AC
- TestCA03 verde nos 2 Pythons; no projeto real de Kotlin, 0 errada em 60 ligações sorteadas com semente fixa e conferidas por leitura.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && for p in python3 /usr/bin/python3; do CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists $p -m unittest test_iter37.TestCA03 || exit 1; done
```

## Handoff
