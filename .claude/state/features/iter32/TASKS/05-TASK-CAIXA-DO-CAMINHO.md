# 05-TASK-CAIXA-DO-CAMINHO — A caixa do caminho não abre a proteção

id: 05-TASK-CAIXA-DO-CAMINHO
feature: iter32
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-09, CA-10
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
As comparações de PROTEÇÃO (`protected`, `SESSION_PROTECTED`, `TREE_PROTECTED`, `protected_paths`, `frozen`) ignoram a
caixa; as de PERMISSÃO (`lead_write_allow`, `allowed_paths` do território) seguem exatas. Vale para Write/Edit
(`pre-write`) e para a escrita por Bash. NÃO trocar `matches_any` para todos os usos (alargaria o território num disco
que diferencia caixa); NÃO mudar caminhos sem regra.

## Contexto
CA-09, CA-10. Âncoras: `scripts/harness/engine/hcore.py:724` (`path_matches`), `:735` (`matches_any`);
`scripts/harness/engine/guard.py:231-241`, `:295`, `:297` (proteção) × `:269`, `:293` (permissão). E2: F10
(`.swarm/TRABALHO/estado/x.json` passa no principal por Write e Bash).

## Subtasks
1. Rodar TestCA09 e TestCA10 do oráculo na cópia e ver os D falharem (RED).
2. Criar a comparação de proteção sem caixa no `hcore.py` e usá-la só nos pontos de proteção do `guard.py`.
3. Escrever `test_iter32_caixa.py` (Write, Edit e Bash, por ator; território exato) e rodar oráculo + suíte `harness`
   nos 2 Pythons.

## Invariants
- Território do subagente não alarga (`src/BILLING/x.py` fora de `src/billing/**`). Nenhum `def` existente some.

## Scope IN / OUT
IN: comparação de caminho protegido. OUT: bashscan (G1), flag repetida (task 06), docs.

## Arquivos permitidos
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/tests/test_iter32_caixa.py`

## AC
- TestCA09 e TestCA10 verdes nos 2 Pythons; suíte `harness` verde.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists && (cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter32.TestCA09 test_iter32.TestCA10) && (cd scripts/harness/tests && python3 -m unittest test_iter32_caixa)
```

## Handoff
