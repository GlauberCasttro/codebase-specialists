# 07-TASK-VERSAO-DOCS — 0.22.0, catálogo de migração e documentação do guard

id: 07-TASK-VERSAO-DOCS
feature: iter32
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: 04-TASK-VARIAVEL-NO-CAMINHO (última do G1: a doc descreve o comportamento final do bashscan), 06-TASK-FLAG-REPETIDA (última do G2: idem para guard/hcore)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
`VERSION` e a linha "Versão" do `README.md` vão a 0.22.0; `references/migrations.json5` ganha a entrada `to: "0.22.0"`
com `{kind: "harness"}` (reinstala o motor; o `why` lista o que o guard passa a recusar e o que fica fora) e o campo
`version`; `docs/09-upgrade.md` ganha a nota da 0.22.0; a seção de guards de `references/harness.md` descreve a regra
"não analisável ⇒ recusa". NÃO mudar código do guard; NÃO reescrever entradas antigas do catálogo.

## Contexto
CA-01..CA-09 (documentados) e RNF-04. Precedente: iter30 (0.18.0) — `references/migrations.json5:171` (`to:
"0.18.0"`, `{kind: "harness"}`), `README.md:10` (`Versão: **0.21.0**`), `references/harness.md:159` (`## 4. Guards`).

## Subtasks
1. Bump de versão e entrada do catálogo; nota no `docs/09-upgrade.md`; seção de guards.
2. Escrever `scripts/upgrade/tests/test_iter32_upgrade.py`: um alvo 0.21.0 vai a 0.22.0 com o motor reinstalado
   (guard novo no alvo), `eventos.jsonl` intacto, segundo upgrade sem mudança.
3. Rodar suítes `upgrade`, `doctests` e `harness` nos 2 Pythons.

## Invariants
- Entradas antigas do catálogo intactas; `eventos.jsonl` do alvo não reescrito. Nenhum `def` existente some.

## Scope IN / OUT
IN: versão, catálogo, docs do guard, teste de upgrade. OUT: código do guard (G1/G2).

## Arquivos permitidos
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `references/harness.md`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter32_upgrade.py`

## AC
- `test_iter32_upgrade` verde nos 2 Pythons; suítes `upgrade`, `doctests` e `harness` verdes.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists/scripts/upgrade/tests && python3 -m unittest test_iter32_upgrade && /usr/bin/python3 -m unittest test_iter32_upgrade
```

## Handoff
