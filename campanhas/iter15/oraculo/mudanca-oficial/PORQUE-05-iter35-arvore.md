# PORQUÊ — mudança oficial 05 do oráculo iter15: manifesto do emit na pasta da fábrica (iter35)

Decisões: **D-92** (o rastro da fábrica, inclusive o manifesto do emit, sai do alvo), **D-102** (mudanças oficiais dos
oráculos antigos numa decisão só). CA da iter35: CA-01 (não existe `regeneracao/` no alvo), CA-02 (o manifesto vai
para `$CS_FABRICA_DIR/<nome>-<hash>/`).

Arquivo: `campanhas/iter15/oraculo/test_iter15.py`.

## Trocas (linha do congelado → antigo → novo)

| Linha | Antigo | Novo |
|---|---|---|
| 31 | — | `import glob` (busca na pasta da fábrica) |
| 358 | `MANIFEST_REL = .swarm/regeneracao/manifesto-emit.json5` | `MANIFEST_FAB = "manifesto-emit.json5"` (nome do rastro dentro da pasta da fábrica) |
| 362-363 | `manifest_paths(target, rel=MANIFEST_REL)`: `os.path.join(target, rel)` | `manifest_paths(target, rel=None)`: `na_fabrica(target, MANIFEST_FAB)` sem `rel`; com `rel` (o alvo 0.8.x pristino, `MANIFEST_REL_08`), o caminho antigo explícito, como antes |
| antes de `tearDownModule` (l.368) | — | `setUpModule` (CS_FABRICA_DIR num temporário), `_fabrica_fim`, `fabricas_de`, `na_fabrica`; `tearDownModule` chama `_fabrica_fim()` |

`na_fabrica(alvo, rel)`: acha `rel` na pasta da fábrica do alvo (`$CS_FABRICA_DIR/<basename do caminho real>-*`),
direto ou num único `**/rel` (a estrutura DENTRO da pasta da fábrica é do produto); exige exatamente um; nunca olha o
alvo. Zero ou dois achados = AssertionError com os candidatos.

## Testes afetados (2; CONFIRMADO por leitura: `read()` (l.149-151) abre o arquivo e levanta FileNotFoundError quando o manifesto não está no alvo)

| Teste | Linha | Antes | Depois |
|---|---|---|---|
| TestR2UpgradeDe08.test_apply_emit_validate_verde_sem_orfao_e_sem_nome_antigo | 612 | manifesto em `.swarm/regeneracao/` depois do upgrade | manifesto na pasta da fábrica depois do upgrade (CA-04 move o rastro) |
| TestR4InvariantesAlemDoOrcamento.test_linha_mais_n_aponta_arquivo_gerado_completo | 955 | arquivo citado está no manifesto em `.swarm/regeneracao/` | o mesmo, no manifesto da pasta da fábrica |

## O que o teste continua provando

O manifesto do emit lista os artefatos gerados, sem nome antigo nem obsoleto, e todo arquivo "Mais N invariante(s)"
citado é gerado e listado. As mesmas 67 asserções, os mesmos 88 `def`/classes (+4 novos, nenhum removido), os mesmos
skips. O alvo 0.8.x pristino (entrada do upgrade, l.532) continua lido no caminho antigo.

## Suposições (contrato mínimo que o corretor precisa honrar)

- A pasta da fábrica de um alvo começa com o basename do caminho real dele (`<nome>-<hash>`).
- O manifesto conserva o nome `manifesto-emit.json5` dentro da pasta da fábrica (em qualquer subpasta).
- R2 cria dois alvos com o mesmo basename `t` (l.351: `plan_t` e `t`); se o PLANO do upgrade (sem `--apply`) também
  gravar `manifesto-emit.json5` na fábrica, `na_fabrica` falha por ambiguidade (falha alta, nunca passa errado).

`git apply --check` deste patch: RC 0.
