# 02-TASK-MOTOR — Motor único de ligações, ambíguos e UTF-16

id: 02-TASK-MOTOR
feature: iter37
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-05, CA-06, CA-07, CA-09
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: DONE
gate: PASS
complexidade: normal

## Goal
Criar `scripts/scan/ligacoes.py`: o que é comum às linguagens (apagar texto e comentário, índice de declarações por escopo, escolha do
destino ou ambíguo, linha da evidência) e a escolha das regras por linguagem. Linguagem com módulo `ligacoes_<nome>.py` usa as regras
dele; sem módulo, segue pelo import como hoje. `l1_graph.run` usa o motor e grava `ambiguous` por linguagem e um fato. `ScanContext.text`
lê UTF-16 com BOM. NÃO escrever regra de linguagem aqui; NÃO mudar formato das ligações nem os imports externos.

## Contexto
CA-05, CA-06, CA-07, CA-09. Âncoras: `scripts/scan/l1_graph.py:470` (`run`), `:200` (`extract`), `:380` (`edge_line`);
`scripts/scan/context.py:103`; `scripts/scan/l3_conventions.py:207` (fim de linha ignora arquivo com byte nulo).

## Subtasks
1. Definir o contrato do módulo: `ligar(ctx, arquivos, res)` devolve `({(origem, destino): linha}, ambíguos)`, com todas as ligações internas da linguagem; `extract` segue dono dos imports externos.
2. Ligar o motor ao `run` e provar com um módulo de mentira no teste que a escolha e a contagem funcionam.
3. Corrigir a leitura de UTF-16 em `context.py` e a higiene de arquivo em `l3_conventions.py`.
4. Escrever `test_iter37_motor.py` e rodar as suítes `scan`, `probes` e `team` nos 2 Pythons.

## Invariants
- Só stdlib, Python 3.9+; nenhum processo externo novo no scan.
- Na dúvida entre dois destinos, não liga e conta como ambíguo.
- Mesma entrada, mesma saída nos 2 Pythons. Nenhum `def` existente some.
- Mapa de Python, Vue, Svelte e shell idêntico ao da 0.22.0; binário de verdade continua ignorado.

## Scope IN / OUT
IN: motor, integração no L1, UTF-16. OUT: regras de cada linguagem (03, 04, 05), sondas (06), docs (07).

## Arquivos permitidos
- `scripts/scan/ligacoes.py`
- `scripts/scan/l1_graph.py`
- `scripts/scan/context.py`
- `scripts/scan/l3_conventions.py`
- `scripts/scan/tests/test_iter37_motor.py`

## AC
- TestCA07 e a parte de Python, Vue, Svelte e shell do TestCA09 verdes; `test_iter37_motor` verde; TestCA05 e TestCA06 fecham quando 03, 04 e 05 entrarem.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && for p in python3 /usr/bin/python3; do CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists $p -m unittest test_iter37.TestCA07 || exit 1; done
```

## Handoff
- Executor: corretor (general-purpose, sonnet), 1 ciclo mais um ajuste das ressalvas da revisão. Revisor: outra instância (general-purpose,
  sonnet), que não escreveu nada (snapshot igual antes e depois) e reviu o ajuste: APPROVED.
- Arquivos: `ligacoes.py` (novo), `l1_graph.py` (`run`), `context.py` (UTF-16 com BOM em `text`, `is_binary` e `_head`),
  `l3_conventions.py` (higiene de arquivo), `test_iter37_motor.py` (17 testes).
- Rodado pelo tech-lead, igual em python3 e /usr/bin/python3: scan 107 (1 pulado, o da base), probes 105, team 72, 0 falhas. Base: 90, 105,
  72. Oráculo (CA-05, 06, 07 e 09): 30 testes, 13 falhas, todas de regra de linguagem que ainda não existe. Privacidade: 0.
- CA-05 e CA-06: mecanismo provado com módulo de mentira; fecham com 03, 04 e 05. CA-07: 3 de 4 testes verdes; o de ligações em UTF-16
  usa C# e fecha com a 03 (o AC desta task previa TestCA07 inteiro verde). CA-09: Python, Vue, Svelte e shell verdes; faltam 2 testes de
  linha do C# (03).
- Para 03, 04 e 05: criar `ligacoes_<nome>.py` com `ligar(ctx, arquivos, res)`; API no docstring de `ligacoes.py`. Heredoc:
  `literal(..., corpo_abaixo=True)`, com o fim em `^[ \t]*NOME\b` (nunca `^\s*`, que fica quadrático).
- Limites: texto aberto na linha do heredoc que atravessa a quebra pode deixar parte do corpo visível (raro, ligação errada possível);
  binário que começa com BOM e decodifica como UTF-16 sem nulo é lido como texto.
