# 07-TASK-VERSAO-DOCS — 0.23.0, migração e documentação

id: 07-TASK-VERSAO-DOCS
feature: iter37
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-10
depends: 03-TASK-CSHARP (documenta o comportamento final), 04-TASK-PACOTES (idem), 05-TASK-MODULOS (idem), 06-TASK-SONDAS (idem para a sonda)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
`VERSION` e `README.md` vão a 0.23.0; `references/migrations.json5` ganha a entrada `to: "0.23.0"` que refaz o mapa e o que sai dele no scan;
docs descrevem a regra, os ambíguos e os limites. NÃO refazer entrevista, time, cartões, memória nem board; NÃO mexer em entradas antigas.

## Contexto
CA-10. `references/migrations.json5:9` descreve `{kind: "scan", layers, no_exec}`, que nenhuma versão usou ainda: provar de ponta a ponta.
Execução em `scripts/upgrade/core.py:1624` e `:2457`. Mapa no `references/ARCHITECTURE.md:107`.

## Subtasks
1. Escolher as camadas da migração pelo que lê as ligações (L1, L2 e as que o teste mostrar) e escrever a entrada.
2. Atualizar docs: regra, `ambiguous`, limites (uso só por membro fora de C#, `.razor`, Windows não testado).
3. Escrever `test_iter37_upgrade.py`: alvo 0.22.0 com C# vai a 0.23.0 com o mapa novo; o que é do usuário fica igual byte a byte; segundo upgrade não muda nada.

## Invariants
- `eventos.jsonl` não é reescrito. Nenhum `def` existente some.

## Scope IN / OUT
IN: versão, catálogo, docs, teste de upgrade. OUT: código do scan e das sondas; `dist/`.

## Arquivos permitidos
- `VERSION`
- `README.md`
- `SKILL.md`
- `references/migrations.json5`
- `references/ARCHITECTURE.md`
- `docs/fases/02-scan.md`
- `docs/08-limites-e-defeitos-conhecidos.md`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter37_upgrade.py`

## AC
- TestCA10 e `test_iter37_upgrade` verdes; suítes `upgrade` e `doctests` verdes, nos 2 Pythons.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && for p in python3 /usr/bin/python3; do CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists $p -m unittest test_iter37.TestCA10 || exit 1; done
```

## Handoff
