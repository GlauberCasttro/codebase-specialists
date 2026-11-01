# 06-TASK-TEXTOS — Textos e docs ensinam o formato do test-id e o save da árvore

id: 06-TASK-TEXTOS
feature: iter29
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-08
depends: 05-TASK-TESTE-DOR (os textos citam os formatos e as recusas que a 05 entrega), 02-TASK-SESSAO (os textos dizem onde o load mostra did/next na árvore)
status: DONE
gate: PASS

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
- Executor: Claude Code `general-purpose` · sonnet (ciclo 1, roteamento), 2026-11-01, na cópia `local/work/iter29/`.
  Ajuste do MENOR da revisão: instância NOVA `general-purpose` · sonnet, só `docs/02-harness.md`.
- Mudou (snapshot conferido: só estes 9; produto vivo intacto): `assets/templates/product-process.md` (linha com os 4
  formatos após o exemplo FIX), `assets/templates/state/new-story.md` e `new-task.md` (3 linhas de formatos sob o FIX),
  `assets/templates/session-save.md` (+1 linha: na árvore did/next/blocked/decision aparecem no `load`),
  `references/harness.md` (formatos de `<test>`), `docs/02-harness.md` (parágrafo de formatos, stack, ambíguo ⇒ `cmd:` e
  recusas, DEPOIS da tabela de DoR), `docs/05-sessao-e-retomada.md` (save da árvore), `docs/06-referencia-cli.md` (formatos
  em `new story`; parágrafo da árvore em `cs-session save`; caixas de `--help` intactas — a CLI não mudou),
  `docs/10-arvore-de-estado.md`. `orchestrator.md` não tocado.
- Resultado por CA: CA-08 PASS (TestCA08 4/4 nos 2 Pythons). RED observado (2 D FAIL: 20 problemas nos 7 textos; seção do
  save sem árvore/load).
- Régua completa (tech-lead, `local/tech-lead/iter29/regua-06/`): 17 suítes × 2 Pythons VERDE (harness 536, emit 78,
  doctests 19, upgrade 68, harness-dev 76, evals 10…); oráculo iter29 58/62 (restam só os 4 D do CA-09, da 07); D-35: 15
  oráculos antigos IGUAIS ao HEAD. Depois do ajuste: TestCA08 4/4 e doctests 19 nos 2 Pythons; diff do `docs/02` × HEAD =
  só a inserção do parágrafo depois da tabela. Privacidade 0.
- Revisor: Claude Code `general-purpose` · sonnet (texto; área não sensível), instância isolada → APPROVED; conferiu na CLI
  da cópia num alvo em árvore: save/load com fez/próximo antes dos 8 blocos (também no `--brief`); BUG com id não resolvido
  e com `cmd:` inexistente (127) recusando com os formatos; flags citadas existem. MENOR (CORRIGIDO no ajuste): o parágrafo
  do `docs/02` estava no meio da tabela de DoR. Snapshot pós-revisor: nada escrito.
- Observação do revisor (PRÉ-EXISTENTE, candidato ao BACKLOG): num alvo Python, teste inexistente em formato válido
  (`tests.test_nada.X.y`, `tests/test_nada.py::t`) é aceito como vermelho no DoR (o import/arquivo ausente executa e falha);
  nenhum texto promete recusar isso.
- Para a 07: a 0.17.0 troca os textos emitidos (`new-story`/`new-task` SKILL.md com os formatos; `session-save` com a linha
  da árvore) — a migração leva a ação `emit` (CA-09 `test_ca09_textos_emitidos_novos`).
