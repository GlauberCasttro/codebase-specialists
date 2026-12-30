# 06-TASK-SONDAS — A sonda de dependência ensina a regra nova

id: 06-TASK-SONDAS
feature: iter37
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-08
depends: 03-TASK-CSHARP (o gabarito da sonda vem do mapa de C#), 04-TASK-PACOTES (idem para Go, Java, Kotlin e PHP), 05-TASK-MODULOS (idem para Ruby, Rust e TypeScript)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Trocar o critério escrito na pergunta de dependência (`IMPORT_CRITERION`) por um que diga, por linguagem, o que conta e o que não conta,
igual à regra do mapa; ajustar a pergunta de existência entre territórios se ela contradisser a regra. NÃO mudar os outros tipos de sonda.

## Contexto
CA-08. `scripts/probes/generate.py:44` diz "mesmo sem usar o símbolo"; a pergunta nasce em `:176` e a de existência em `:300`. O oráculo da
iter16 exige as palavras "critério", "import" e "string" ou "coment" no texto.

## Subtasks
1. Escrever o critério por linguagem, curto, coerente com o mapa.
2. Atualizar `references/probes.md` na linha de `dependency`.
3. Escrever `test_iter37_sondas.py` e rodar as suítes `probes` e o oráculo da iter16 nos 2 Pythons.

## Invariants
- Formato da sonda e do gabarito inalterado. Nenhum `def` existente some.

## Scope IN / OUT
IN: texto do critério e sua doc. OUT: mapa (02 a 05), correção de respostas.

## Arquivos permitidos
- `scripts/probes/generate.py`
- `references/probes.md`
- `scripts/probes/tests/test_iter37_sondas.py`

## AC
- TestCA08 verde nos 2 Pythons; suíte `probes` verde; oráculo da iter16 sem falha nova.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && for p in python3 /usr/bin/python3; do CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists $p -m unittest test_iter37.TestCA08 || exit 1; done
```

## Handoff
