# Mudança oficial 03 do oráculo iter10 — os nomes en da iter27 valem pelos pt (mesmo princípio da 02, D-45)

## O que o oráculo faz hoje

- `HINTS` (linha 60) aceita a dica mínima do guard só como `cs-state new task --tipo FIX --avulsa` ou
  `--type FIX --avulsa` (a forma en da iter26).
- `FLAG_EN` (linhas 62-63) é a tabela de equivalência pt → en que `test_new_task_cita_chore_e_seu_dor` e
  `test_skills_de_criacao_carregam_o_dor_do_tipo` (`DOR_FLAGS`: `--objetivo`, `--meta`, `--aceite`, `--criterio`,
  `--teste`…) consultam quando o nome pt não está no texto da skill emitida. Só tem os 5 pares da iter26.

## Por que muda

A iter27 (0.15.0) dá nome en a todas as flags da árvore (CA-01) e manda que dicas e textos citem só o nome en
(CA-05); o pt segue aceito como alias depreciado. Sem esta mudança, o oráculo iter10 passa a reprovar o que o CA-05
manda fazer: a dica do guard com `--standalone` (já reprova na cópia: revisão isolada da 02) e, quando a task 05
trocar os textos, as skills de criação citando `--objective`, `--goal`, `--accept-cmd`, `--criterion`,
`--proving-test`. É o mesmo princípio da mudança oficial 02 (D-45, iter26): "a flag en equivalente vale pela pt".

## A mudança (aditiva)

`HINTS` ganha `cs-state new task --type FIX --standalone`; `FLAG_EN` ganha os 9 pares fixados na FEATURE.md da iter27
(`--objetivo→--objective`, `--metrica→--metric`, `--meta→--goal`, `--epico→--epic`, `--aceite→--accept-cmd`,
`--teste→--proving-test`, `--criterio→--criterion`, `--avulsa→--standalone`, `--devolver→--return`). Nenhuma
asserção sai; o mapa só é consultado quando o nome pt não está no texto.

## Conferência

- Finding da revisão isolada da 02 (BLOQUEANTE · REGRESSÃO · CONFIRMADO): `test_alteracao_de_produto_sem_task_
  bloqueada_com_a_dica` passa no HEAD e falha na cópia (dica com `--standalone`).
- Prova (oráculo iter10 corrigido numa pasta descartável completa, `local/mo-iter10-03/`): contra o HEAD, o conjunto
  e o status das falhas são IDÊNTICOS ao original (20 FAIL + 1 ERROR pré-existentes, D-35); contra a cópia da iter27
  (02+04), em `python3` 3.13 e `/usr/bin/python3` 3.9, o mesmo conjunto — 0 falhas novas, e o teste da dica passa.
