# 05-TASK-CAIXA-DO-CAMINHO — A caixa do caminho não abre a proteção

id: 05-TASK-CAIXA-DO-CAMINHO
feature: iter32
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-09, CA-10
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: DONE
gate: PASS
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
- **Executor** (Claude Code · general-purpose · sonnet, passado pelo tech-lead): ciclo 1 e um ajuste depois do parecer.
- **Onde:** cópia própria do G2, `local/work/iter32-g2/codebase-specialists` (o `guard.py` importa `bashscan` e `hcore`; numa cópia só, um executor veria a edição parcial do outro). A junção com a cópia do G1 é do tech-lead, antes da 07.
- **Arquivos:**
  - `scripts/harness/engine/hcore.py`: `matches_protected` = comparação exata OU sem caixa (casefold dos dois lados); só para recusar. `matches_any` segue exata (permissão).
  - `scripts/harness/engine/guard.py`: proteção sem caixa em `decide_write` (registros do humano, hardlink, `protected`, sessão, árvore, pasta que contém área protegida, `protected_paths`, `frozen`) e em `check_diff`; `_as_protected` dá o nome canônico do aceite e da spec do mandato.
  - `scripts/harness/tests/test_iter32_caixa.py` (novo, 14 testes).
- **Permissão, exata:** `lead_write_allow`, `allowed_paths`, auto-memória, `engine_owned` e `in_flight` no `check_diff`.
- **CA-09 e CA-10:** TestCalibracao + TestCA09 + TestCA10 → RC 0, 267 testes em `python3` e em `/usr/bin/python3` (rodados pelo tech-lead sobre a versão final).
- **Régua (tech-lead, versão final, `local/tech-lead/regua_paralela.py`):** harness 817 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons (base 803 + 14; mesmos 16 skips).
- **Escopo por snapshot:** só os 3 arquivos; privacidade 0; nenhum `def` removido.
- **Revisão isolada** (general-purpose · opus, instância distinta): APPROVED, com 1 MENOR·REGRESSÃO (`?` × `ß`), corrigida depois do parecer exatamente como ele indicou; o tech-lead conferiu o diff, e o revisor não reviu essa mudança (a REVIEW da feature a cobre). Parecer: `REVIEWS/05-TASK-CAIXA-DO-CAMINHO.attempt-1.md`.
- **Limites:** não rodou em disco que diferencia maiúsculas; `engine.py:1082` e `cmds.py:851` (`protected_paths` no verify e na entrega) seguem exatos, fora dos arquivos permitidos.
- **Pré-existentes (candidatos ao BACKLOG, decisão do founder):** nome protegido em NFC gravado em NFD; `rm -rf` de pasta listada em `protected_paths`.
