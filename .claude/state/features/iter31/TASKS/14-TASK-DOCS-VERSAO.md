# 14-TASK-DOCS-VERSAO — Documentação da fase 2, catálogo e VERSION 0.19.0

id: 14-TASK-DOCS-VERSAO
feature: iter31
tipo: CORRECAO
grupo: G3
agente: corretor (papel; executor real e model no Handoff)
CA: CA-08, CA-16
depends: 13-TASK-EMIT-ZONAS (a documentação descreve a árvore que a 13 emite; versão fecha a série G3)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Reescrever as seções de estrutura (árvore do alvo, zonas, migração 0.19.0 com a tabela inglês→português), entrada `to: "0.19.0"` com `mover-para-zonas`, `harness` e `emit` em `references/migrations.json5` (entradas antigas intactas), VERSION 0.19.0, `evals/harness_scenarios.json` e `references/stages.json5` nos nomes e caminhos novos, regenerar a referência da CLI.

## Contexto
CA-08, CA-16. Pontos: `.claude/state/frentes/frente-portugues/`/03-INVENTARIO §6 §7; docs/02 10-37 e 413-486; docs/09; docs/10; references/ARCHITECTURE.md 52-73 e 361-375; platforms.md; harness.md §1.

## Subtasks
1. Ver os D de CA-16 falharem (RED).
2. Seções de estrutura e migração 0.19.0.
3. Catálogo, VERSION, cenários de eval, etapas; regenerar referência (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Entradas antigas do catálogo intactas (história).

## Scope IN / OUT
IN: docs, references, SKILL.md, MODO-DE-USO.md, README.md, doctests, VERSION, cenários de eval. OUT: código.

## Arquivos permitidos
- `docs/01-conceitos.md`
- `docs/02-harness.md`
- `docs/03-memoria-e-licoes.md`
- `docs/04-roteador-de-modelos.md`
- `docs/05-sessao-e-retomada.md`
- `docs/06-referencia-cli.md`
- `docs/07-evals-e-qualidade.md`
- `docs/08-limites-e-defeitos-conhecidos.md`
- `docs/09-upgrade.md`
- `docs/10-arvore-de-estado.md`
- `docs/11-modo-autonomo.md`
- `docs/README.md`
- `docs/exemplos/walkthrough-py-billing.md`
- `docs/fases/00-visao-geral.md`
- `docs/fases/01-init.md`
- `docs/fases/02-scan.md`
- `docs/fases/03-specialize.md`
- `docs/fases/04-round-table.md`
- `docs/fases/05-validate.md`
- `docs/fases/06-approve.md`
- `references/ARCHITECTURE.md`
- `references/brief-schema.json5`
- `references/harness.md`
- `references/migrations.json5`
- `references/platforms.md`
- `references/probes.md`
- `references/prompts.json5`
- `references/stages.json5`
- `references/team-schema.md`
- `scripts/doctests/__init__.py`
- `scripts/doctests/tests/__init__.py`
- `scripts/doctests/tests/test_commands_parse.py`
- `scripts/doctests/tests/test_guia_de_uso.py`
- `scripts/doctests/tests/test_version_migrations.py`
- `SKILL.md`
- `MODO-DE-USO.md`
- `README.md`
- `scripts/doctests/gerar_referencia_cli.py`
- `scripts/doctests/tests/test_iter31_docs.py`
- `VERSION`
- `evals/harness_scenarios.json`

## AC
- TestCA16 e TestCA08 verdes; doctests e test_version_migrations sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA16 test_iter31.TestCA08
```

## Handoff
