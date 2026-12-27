# 06-TASK-INVENTARIO-MEMORIA — Inventário e grafo em projeto/conhecimento sem perda na busca

id: 06-TASK-INVENTARIO-MEMORIA
feature: iter35
tipo: CORRECAO
grupo: G2
agente: corretor
CA: CA-03
depends: 02-TASK-PASTA-FABRICA (o mapa novo leva inventário e grafo para projeto/conhecimento)
status: DONE
gate: PASS

## Goal
O `mem.py` lê inventário e grafo em `projeto/conhecimento/` (e ainda acha no lugar antigo durante a migração), com os mesmos resultados de busca. NÃO mudar ranking, tokenização nem o índice além da versão.

## Contexto
CA-03. Âncora: `scripts/memory/mem.py:64-75` (`fact_files`).

## Subtasks
1. RED: TestCA03.
2. `fact_files` pelo lugar novo; índice refeito se o caminho mudou.
3. Ajustar testes da memória.
4. GREEN nos 2 Pythons.

## Invariants
- Mesmas consultas → mesmos resultados, mesma ordem; nenhum `def` removido.

## Scope IN / OUT
IN: memory. OUT: emit, install, upgrade.

## Arquivos permitidos
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter21_ciclo2.py`
- `scripts/memory/tests/test_iter21_memoria.py`
- `scripts/memory/tests/test_iter31_memoria.py`
- `scripts/memory/tests/test_mem.py`
- `scripts/memory/tests/test_iter35_conhecimento.py`

## AC
- TestCA03 verde; suíte memory verde.

## DoD
- Régua seletiva verde; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA03
```

## Handoff
- **Executor:** Claude Code · general-purpose · sonnet (passado pelo tech-lead), ciclo 1.
- **Arquivos:**
  - `scripts/memory/mem.py`: `fact_files` lê inventário e grafo do lugar novo (`projeto/conhecimento/`, pelo mapa `nomes`) e cai para o antigo (`regeneracao/`, pela constante `_FATOS_LUGAR_ANTIGO`) quando o novo não existe. Se o fato existe nos dois lugares, vale o novo, sem resultado duplicado. Ranking, tokenização e `INDEX_VERSION` (3) não mudaram. O índice se refaz pela assinatura por fonte.
  - `scripts/memory/tests/test_iter31_memoria.py`:
    - um teste renomeado: troca do caminho esperado, mesma asserção, mais o grafo;
    - um teste novo para o fallback;
    - o `stale` passa a gravar no lugar novo.
- **CA-03:**
  - a parte desta task passa: a suíte memory dá 96 OK em `python3` e em `/usr/bin/python3` (a base tinha 95; o teste a mais é o do fallback);
  - o controle do oráculo (`test_ca03_controle_busca_antes_acha_inventario_e_grafo`) passa.
  - **PENDENTE DA 09:**
    - `test_ca03_inventario_e_grafo_lidos_de_projeto_conhecimento` falha, porque o inventário ainda é lido de `.swarm/regeneracao/` (o fallback funciona e o arquivo não foi movido);
    - `test_ca03_mesmos_resultados_na_mesma_ordem` falha, porque o `upgrade --apply` sai 1 com "emit: `.swarm/projeto/conhecimento/inventario.json5` ausente".
    - O tech-lead mediu as duas causas, e o revisor isolado confirmou que nada no `mem.py` faria esses casos falharem depois do movimento.
  - Mesmo tratamento da D-104: o vermelho intermediário depende de uma task seguinte, e o QA (11) e o portão exigem tudo verde. Segurar a 06 travaria a cadeia 06 → 07 → 08 → 09.
- **Régua (tech-lead, `e2e.py rodar`, 2 Pythons):**
  - memory: 96 OK;
  - guard-privacidade: 0 achados;
  - `~/.codebase-specialists` continuou inexistente.
- **Revisão:** revisor isolado sonnet, APPROVED. Uma instância distinta do executor, e o snapshot confirmou que não escreveu. Deixou 1 MENOR como SUSPEITA: um alvo com o `mem.py` novo e o `nomes.json5` antigo não acharia o arquivo já movido. Não ocorre se o install copiar os dois juntos (08).
- **PARA A TASK 09:** mover `regeneracao/inventario.json5` para `projeto/conhecimento/inventario.json5` e `regeneracao/grafo.json5` para `projeto/conhecimento/grafo.json5` antes do `emit validate`, e rodar de novo `test_iter35.TestCA03`. **Para a 08:** instalar o `mem.py` e o `nomes.json5` juntos.

### Ciclo 2 — reabertura pelo tech-lead (2026-12-25)
- **Motivo:** na conferência da 07, o tech-lead comparou os nomes `def` do HEAD com a cópia em toda a feature. `test_inventario_e_grafo_em_regeneracao_entram_na_memoria` tinha sumido de `scripts/memory/tests/test_iter31_memoria.py`, porque o ciclo 1 o renomeou. O portão reprova nome `def` que some.
- **Executor:** Claude Code · general-purpose · model opus (ciclo 2). O teste do lugar antigo voltou a ter o nome do HEAD, com uma docstring; o corpo não mudou. Arquivo: só `scripts/memory/tests/test_iter31_memoria.py` (conferido por snapshot).
- **Régua do tech-lead:**
  - memory: 96 OK em `python3` e em `/usr/bin/python3`;
  - `comm -23` dos `def`: vazio em `mem.py` e no teste;
  - guard-privacidade: 0;
  - `~/.codebase-specialists`: inexistente.
- **Revisão:** revisor isolado (sonnet), APPROVED, sem findings; o snapshot confirma que ele não escreveu.
