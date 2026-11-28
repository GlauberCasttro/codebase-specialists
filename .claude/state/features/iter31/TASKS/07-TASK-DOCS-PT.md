# 07-TASK-DOCS-PT — Documentação em português + gerador da referência da CLI + README da raiz (B-101)

id: 07-TASK-DOCS-PT
feature: iter31
tipo: CORRECAO
grupo: G3
agente: corretor (papel; executor real e model no Handoff)
CA: CA-08
depends: 06-TASK-EMIT-PT (a documentação cita os nomes que a 06 emite; o guia de skills é gerado dela)
status: IN_PROGRESS
gate: PENDENTE
complexidade: normal

## Goal
Reescrever as seções da fase 1 (lista em `.claude/state/frentes/frente-portugues/`/03-INVENTARIO §6), regenerar o bloco do guia de skills (`cs.py skills-guide --write`), criar o gerador da `docs/06-referencia-cli.md` a partir do `--help` real (incluindo `cs-autonomo`), declarar a regra D-65, corrigir o README da raiz (B-101). NÃO reescrever histórico (entradas antigas de migrations.json5, ROADMAP-*, etc. — fora da lista). NÃO tocar caminhos (14).

## Contexto
CA-08. Seções: SKILL.md 36-39,122-129,177-213; MODO-DE-USO.md 141-288 (bloco 189-221 é gerado); docs/01,02,03,05,06,10,11, README, fases; references/harness.md §3; README.md:32-37 (B-101).

## Subtasks
1. Ver os D de CA-08 falharem (RED).
2. Gerador da referência da CLI; regenerar docs/06 e o guia de skills.
3. Reescrever as seções da fase 1 e o README da raiz.
4. doctests (`test_commands_parse`) verdes nos 2 Pythons (GREEN).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- Todo comando citado na documentação parseia na CLI real.

## Scope IN / OUT
IN: docs, references, SKILL.md, MODO-DE-USO.md, README.md, doctests. OUT: história; caminhos (14).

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

## AC
- TestCA08 verde; doctests sem regressão.

## DoD
- Régua da task verde; diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter31/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter31.TestCA08
```

## Handoff
