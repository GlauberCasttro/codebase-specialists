# 03-TASK-CSHARP — Regras de C#, inclusive uso sem escrever o tipo

id: 03-TASK-CSHARP
feature: iter37
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-01, CA-02, CA-05, CA-06, CA-09
depends: 02-TASK-MOTOR (usa o contrato do motor)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Criar `scripts/scan/ligacoes_csharp.py`: liga por tipo citado, extensão e membro usado, inferindo o tipo por `var`, retorno, genérico,
herança, `await`, LINQ e lambda. NÃO chamar `dotnet`; NÃO ligar por `using` sem uso.

## Contexto
CA-01, CA-02. Protótipo medido: `local/criar-iter37/texto3.py` e `texto4.py` (970 de 991 na cobaia, 6 erradas); conferência:
`local/criar-iter37/cmp4.py`. As 6 erradas são nome de método, enum ou tipo aninhado igual a outro. Hoje: `scripts/scan/l1_graph.py:284`.

## Subtasks
1. Portar o protótipo para o contrato do motor, em funções pequenas e com nomes claros.
2. Resolver tipo aninhado pelo dono e pelo arquivo, membro de enum e método com nome de tipo, tipo repetido no mesmo projeto.
3. Usar a linha do `using` do namespace de destino como evidência quando ele existe; senão, a do primeiro uso.
4. Medir na cobaia: 0 erradas e pelo menos 970 de 991; escrever `test_iter37_csharp.py`.

## Invariants
- Só stdlib, Python 3.9+; nenhum processo externo novo no scan.
- Na dúvida entre dois destinos, não liga e conta como ambíguo.
- Mesma entrada, mesma saída nos 2 Pythons. Nenhum `def` existente some.
- Oráculo da iter16 (U6, U7, U12) segue verde.

## Scope IN / OUT
IN: C#. OUT: outras linguagens, `.razor`, `.cshtml`.

## Arquivos permitidos
- `scripts/scan/ligacoes_csharp.py`
- `scripts/scan/tests/test_iter37_csharp.py`

## AC
- TestCA01 e TestCA02 verdes nos 2 Pythons; na cobaia, 0 erradas e >= 970 de 991, com o L1 em até 15 s.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && for p in python3 /usr/bin/python3; do CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists $p -m unittest test_iter37.TestCA01 test_iter37.TestCA02 || exit 1; done
```

## Handoff
