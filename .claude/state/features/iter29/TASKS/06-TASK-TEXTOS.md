# 06-TASK-TEXTOS — Textos e docs ensinam o formato do test-id e o save da árvore

id: 06-TASK-TEXTOS
feature: iter29
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-08
depends: 05-TASK-TESTE-DOR (os textos citam os formatos e as recusas que a 05 entrega), 02-TASK-SESSAO (os textos dizem onde o load mostra did/next na árvore)
status: IN_PROGRESS
gate: PENDENTE

## Goal
Os textos que mostram `--failing-test`/`--proving-test` dizem os formatos aceitos (pytest `arq.py::nome`, unittest
pontilhado, .NET pontilhado em alvo .NET, `cmd:<comando>`) com um exemplo .NET; o `session-save.md` e as docs de sessão
dizem que, na árvore, did/next/blocked/decision aparecem no `load`. Conferir cada afirmação pela CLI da cópia. NÃO
reescrever seções inteiras, NÃO mudar textos fora da lista, NÃO prometer stack além de .NET.

## Contexto
CA-08. Âncoras (E2, F11): `assets/templates/product-process.md:5,7`, `assets/templates/state/new-story.md:7-8`,
`assets/templates/state/new-task.md:6-7`, `references/harness.md:108,130`, `assets/templates/session-save.md:4`;
docs `docs/02-harness.md`, `docs/05-sessao-e-retomada.md`, `docs/06-referencia-cli.md`, `docs/10-arvore-de-estado.md`.
Teto de linhas dos textos emitidos (lição da iter28: `orchestrator.md` no teto de 80) — não tocar o orchestrator.

## Subtasks
1. Rodar TestCA08 do oráculo congelado contra a cópia e ver os D falharem (RED).
2. Editar os 4 textos de test-id e o `session-save.md`; conferir as afirmações pela CLI da cópia.
3. Docs 02/05/06/10 alinhadas (caixas de `--help` tocadas regeradas do real).
4. Oráculo TestCA08 e as suítes emit/doctests nos 2 Pythons (GREEN).

## Invariants
- Nenhuma afirmação sem conferência na CLI; flags e chaves en (D-07); nenhum texto emitido passa do teto de linhas.

## Scope IN / OUT
IN: os textos e docs listados. OUT: código, migração (07), README/VERSION (07).

## Arquivos permitidos
- `assets/templates/product-process.md`
- `assets/templates/session-save.md`
- `assets/templates/state/new-story.md`
- `assets/templates/state/new-task.md`
- `references/harness.md`
- `docs/02-harness.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/10-arvore-de-estado.md`

## AC
- TestCA08 do oráculo passa nos 2 Pythons; suítes emit e doctests verdes.

## DoD
- Régua seletiva verde; diff só nos Arquivos permitidos (permitido não alterado sai da lista antes do portão, B-86b);
  Handoff preenchido.

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../../local/work/iter29/codebase-specialists python3 -m unittest test_iter29.TestCA08
```

## Handoff
