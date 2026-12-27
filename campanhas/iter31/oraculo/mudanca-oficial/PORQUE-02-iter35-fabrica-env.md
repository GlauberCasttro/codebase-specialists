# PORQUÊ — mudança oficial 02 do oráculo iter31: CS_FABRICA_DIR chega ao produto e o clone leva a pasta da fábrica (iter35)

Decisões: **D-106** (completa a mudança oficial da D-103), **D-103** (o rastro da fábrica sai do alvo para a pasta da
fábrica: `$CS_FABRICA_DIR` absoluto, senão `~/.codebase-specialists`, + `/<basename(realpath do alvo)>-<sha256(realpath)[:12]>`),
**D-92**/**D-102** (mudança oficial 01). CA da iter35: **CA-02**, **CA-06**; RNF da pasta da fábrica (o oráculo não toca
o HOME real).

Arquivo: `campanhas/iter31/oraculo/test_iter31.py` (já com a mudança oficial 01 aplicada).

## O defeito (diagnóstico isolado, confirmado)

1. A mudança oficial 01 pôs, no `setUpModule`, `CS_FABRICA_DIR` num temporário próprio, mas `_clean_env` (usado por
   `_env`/`run`/`cs`/`git` e pela sonda do guard) tira TODO `CS_*` do ambiente do subprocesso. O produto não recebe a
   variável e grava a pasta da fábrica em `$HOME/.codebase-specialists` (o HOME real de quem roda o oráculo), enquanto
   `na_fabrica` procura em `$CS_FABRICA_DIR/<nome>-*`: `TestCA09.test_ca09_swarm_segue_as_zonas` não acha o manifesto
   do emit, e cada rodada deixa pastas no HOME.
2. `clone()` copia só a árvore do alvo. O manifesto do emit agora mora na pasta da fábrica, cuja chave depende do
   caminho real do alvo: o clone nasce sem manifesto, o `emit --platforms claude-code` não sabe o que foi emitido para
   as outras plataformas e não as poda (`TestCA10.test_ca10_plataformas_fora_de_uso_podadas`: 7 órfãos).

## Trocas (linha do oráculo atual → antigo → novo → motivo)

| Linha | Antigo | Novo | Motivo |
|---|---|---|---|
| 196 (`_clean_env`) | `if k.startswith("CS_") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR":` | `if (k.startswith("CS_") and k != "CS_FABRICA_DIR") or k.startswith("GIT_") or k == "CLAUDE_PROJECT_DIR":` (+ 2 linhas de comentário) | o temporário do `setUpModule` chega ao produto: o rastro vai para onde `na_fabrica` olha e o HOME fica intocado (CA-02, RNF) |
| 310 (`clone`, depois do `copytree`) | — | se `$CS_FABRICA_DIR/<chave(src)>` existir, copia para `$CS_FABRICA_DIR/<chave(dst)>` (apaga antes o destino, se houver); `chave(root)` = `<basename(realpath)>-<sha256(realpath)[:12]>` | o clone é o mesmo alvo noutro caminho: leva o rastro da fábrica junto, como levava quando o manifesto morava na `.swarm/` (CA-06, D-103) |

A fórmula da chave é a MESMA do produto (`scripts/cslib/fabrica.py`, `nome_da_pasta`), replicada com `hashlib` e
`os.path.realpath` — o oráculo não importa o produto. Diferenças só formais: o produto faz `rstrip` de barra e usa
`raiz` para basename vazio; os clones são sempre `<tmp>/t-<tag>-<n>`, sem barra final e nunca a raiz. A raiz das pastas
é a do `setUpModule` (já `realpath`). Sem `CS_FABRICA_DIR` ou sem a pasta da origem, o clone faz exatamente o que fazia.

## Testes afetados

| Teste | Antes | Depois |
|---|---|---|
| TestCA09.test_ca09_swarm_segue_as_zonas | o manifesto ia para o HOME; `na_fabrica` não achava | o manifesto está em `$CS_FABRICA_DIR/<nome>-<hash>/…` |
| TestCA10.test_ca10_plataformas_fora_de_uso_podadas | clone sem manifesto: 7 órfãos | o clone leva o manifesto; o emit poda as outras plataformas |
| todos os que rodam o produto | rastro no HOME real | rastro no temporário do oráculo (apagado no `tearDownModule`) |

## O que NÃO muda

- Nenhuma asserção enfraquecida, removida ou trocada: 54 `self.assert*` antes e depois; mesmos skips; nenhum teste
  renomeado; 163 `def`/classes antes, 164 depois (só a função interna `chave` em `clone`).
- `_clean_env` continua tirando todo outro `CS_*` (`CS_SKILL_DIR`, `CS_OLD_SKILL_DIR`, `CS_ORACLE_*`…), `GIT_*` e
  `CLAUDE_PROJECT_DIR`.
- `fabricas_de`/`na_fabrica` (mudança oficial 01) não mudam: continuam exigindo exatamente um rastro, nunca no alvo.
- A cópia da pasta da fábrica não cria rastro onde não havia: só copia o que o produto já gravou para a origem.

`git apply --check` deste patch: RC 0.
