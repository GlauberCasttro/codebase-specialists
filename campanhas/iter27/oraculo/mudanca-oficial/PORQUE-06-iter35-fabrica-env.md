# PORQUÊ — mudança oficial 06 do oráculo iter27: CS_FABRICA_DIR chega ao produto (iter35)

Decisões: **D-106** (completa a mudança oficial da D-103), **D-103** (o rastro da fábrica sai do alvo para a pasta da
fábrica: `$CS_FABRICA_DIR` absoluto, senão `~/.codebase-specialists`, + `/<basename(realpath do alvo)>-<sha256(realpath)[:12]>`),
**D-92**/**D-102** (mudança oficial 05). CA da iter35: **CA-02**, **CA-06**; RNF da pasta da fábrica (o oráculo não toca
o HOME real).

Arquivo: `campanhas/iter27/oraculo/test_iter27.py` (já com as mudanças oficiais 01–05 aplicadas).

## O defeito (diagnóstico isolado, confirmado)

A mudança oficial 05 pôs, no `setUpModule`, `CS_FABRICA_DIR` num temporário próprio, mas `_env` (usado por `_run`,
`run_tty` e todo subprocesso do oráculo) tira TODO `CS_*` do ambiente. O produto não recebe a variável e grava a pasta
da fábrica em `$HOME/.codebase-specialists` — o isolamento que a mudança 05 prometia não acontece, e cada rodada deixa
pastas no HOME real.

## Troca (linha do oráculo atual → antigo → novo → motivo)

| Linha | Antigo | Novo | Motivo |
|---|---|---|---|
| 166 (`_env`) | `if k.startswith("CS_") or k in ("CLAUDE_PROJECT_DIR", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):` | `if (k.startswith("CS_") and k != "CS_FABRICA_DIR") or k in (…mesma tupla…):` (+ 2 linhas de comentário) | o temporário do `setUpModule` chega ao produto: o rastro vai para o temporário (apagado no `tearDownModule`) e o HOME fica intocado (CA-02, RNF) |

## Testes afetados

Todos os que rodam o produto (init/harness install/emit/upgrade): o rastro da fábrica passa do HOME real para o
temporário do oráculo. Nenhum resultado de asserção depende de onde a pasta da fábrica fica.

`TestCA04.test_ca04_init_replace_harness_include_emitted_igual_alias` compara a saída de dois alvos gêmeos; com o
backup na pasta da fábrica, a saída trazia o caminho absoluto (diferente por alvo). Isso se resolve NO PRODUTO, que
passa a imprimir o rótulo portátil `fabrica:copias/harness-anterior`; esta mudança NÃO normaliza caminho no oráculo.

## O que NÃO muda

- Nenhuma asserção enfraquecida, removida ou trocada: 150 `self.assert*` antes e depois; 208 `def`/classes antes e
  depois; mesmos skips; nenhum teste renomeado.
- `_env` continua tirando todo outro `CS_*` (`CS_SKILL_DIR`, `CS_OLD_SKILL_DIR`, `CS_OLDER_SKILL_DIR`, `CS_ORACLE_*`…),
  `CLAUDE_PROJECT_DIR`, `GIT_DIR`, `GIT_WORK_TREE` e `GIT_INDEX_FILE`; `extra` (ex.: `CS_SENHA_FILE`) continua entrando.
- `clone()` não muda: nenhum teste do iter27 procura rastro na pasta da fábrica.

`git apply --check` deste patch: RC 0.
