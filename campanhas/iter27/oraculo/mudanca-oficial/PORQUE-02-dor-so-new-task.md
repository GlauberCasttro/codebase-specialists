# Mudança oficial 02 do oráculo iter27 — a recusa do DoR é medida só no `new task`

## O erro do oráculo (classe `oraculo`)

`TestCA05.test_ca05_recusa_do_dor_cita_criterion` exigia que `new task` E `new story` de US sem critério nem
história RECUSASSEM pelo DoR estático, e a ESPEC (linhas 82-83 e a tabela, linha 170) afirmava que no HEAD a recusa
"cita `--criterio`, `--como`…" para os dois. É falso para o `new story`: na 0.14.0, `new story` de US sem critério
sai RC 0 e cria o item (só o `new task` tem DoR estático na criação). A perna `new story` do teste, portanto, não
media o CA-05 ("a recusa do DoR cita `--criterion`") — exigia um comportamento NOVO (DoR na criação da story) que
nenhum CA da iter27 pede. Para fazê-la passar, o executor da 02 (ciclo 2) criou um `_story_dor`, que quebrou o teste
de produto `scripts/emit/tests/test_iter26_textos.test_exemplos_do_processo_executam` (o exemplo FIX do
product-process cita um BUG fictício, agora recusado).

## A correção

O teste mede só o `new task` (o DoR que existe); a docstring e a ESPEC dizem por quê. Nenhum outro teste muda. O
DoR na criação da story vira item de BACKLOG (com o ciclo de vida da story, B-79), por decisão do founder (D-51).

## Conferência à mão

- Prova do HEAD aceitando `new story` sem critério (RC 0, item criado) e da cópia recusando (RC 1, `_story_dor`):
  `local/b79-prova/story_dor_head.py`, rodado contra a raiz e contra a cópia de trabalho.
- Prova do patch (oráculo corrigido numa cópia descartável): contra o HEAD 0.14.0 o teste FALHA pelo motivo certo
  (`--criterion` ausente; a recusa do `new task` cita `--criterio`), nos 2 Pythons; contra a cópia de trabalho PASSA
  nos 2 Pythons.
- Decisão do founder: opção (a), "siga então com a" (2026-10-20).
