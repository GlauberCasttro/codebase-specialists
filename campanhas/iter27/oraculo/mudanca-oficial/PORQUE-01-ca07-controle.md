# Mudança oficial 01 do oráculo iter27 — controle de calibração do CA-07

## O erro do oráculo (classe `oraculo`, não `sistema`)

`TestCA07.test_ca07_controle_criterio_do_item` é um CONTROLE: deveria passar antes e depois da correção. Mas a
primeira asserção (`test_iter27.py:1600`) aplica o critério à saída VIVA do produto sob teste (`_dry("task")`) e
exige que ela reprove ("a saída de hoje, sem o item"). Isso só é verdade no HEAD (0.14.0): com o CA-07 implementado
como o próprio oráculo pede, o dry-run traz o item, o critério devolve `[]` e o controle falha — sempre, nos dois
Pythons. O mesmo vício está, sem ninguém ter notado, em `bad = dict(dry)` (linha 1606): com o CA-07 implementado, a
saída viva já contém o item correto, e o "item com chave pt" deixa de reprovar.

## A correção

A "saída de hoje" passa a ser SINTÉTICA: a saída viva reduzida às chaves do contrato `{ids, criar, mover, eventos}`
(exatamente o que a 0.14.0 devolve). `good` e `bad` partem dela. Nenhuma asserção D muda; o critério
`dry_item_problems` não muda; o controle continua provando que saída sem item reprova, saída vazia reprova, saída boa
passa e item com chave pt reprova.

## Conferência à mão

- Contestado pelo executor da 02-TASK-FLAGS-EN (sonnet, ciclo 1), com a falha `AssertionError: [] is not true` nos 2
  Pythons; confirmado pelo tech-lead lendo `test_iter27.py:1596-1606` e `dry_item_problems` (`:1572-1587`).
- Prova do patch (cópia descartável do oráculo): o controle corrigido passa contra o HEAD 0.14.0
  (`CS_SKILL_DIR` = raiz) E contra a cópia de trabalho com o CA-07 implementado, em `python3` 3.13 e
  `/usr/bin/python3` 3.9; o `TestCA07` inteiro passa na cópia nos 2 Pythons.
