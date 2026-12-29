# 04-TASK-VARIAVEL-NO-CAMINHO — Ato humano não se esconde atrás de variável de shell

id: 04-TASK-VARIAVEL-NO-CAMINHO
feature: iter32
tipo: CORRECAO
grupo: G1
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-07, CA-10
depends: 03-TASK-CONFIG-AMBIENTE (mesmo arquivo, bashscan.py: em série)
status: DONE
gate: PASS
complexidade: normal

## Goal
Chamada de script (interpretador + caminho) cujo caminho depende de variável de shell (`python3 $HP/state.py …`,
com a atribuição antes na mesma linha por `;` ou `&&`, ou sem ela) ⇒ não analisável (recusa com motivo), nos 2 atores.
NÃO tentar expandir variáveis (fail-closed, decisão da E1); NÃO mudar o veredito de caminho literal.

## Contexto
CA-07, CA-10. Âncora: `scripts/harness/engine/bashscan.py:587` recusa variável no PROGRAMA mas não no caminho do
script; a detecção da chamada ao harness (`harness_calls`) compara caminho real. E2: F8 (`$S` no subcomando já é
recusado — não regredir).

## Subtasks
1. Rodar TestCA07 e TestCA10 do oráculo na cópia e ver os D falharem (RED).
2. Recusar caminho de script com `$` quando o programa é interpretador (ou o próprio caminho é o programa).
3. Escrever `test_iter32_variavel.py` (por ator) e rodar oráculo + suíte `harness` nos 2 Pythons.

## Invariants
- `python3 scripts/x.py` e `python3 .swarm/motor/harness/state.py <leitura>` mantêm o veredito do HEAD (CA-10).
- Nenhum `def` existente some.

## Scope IN / OUT
IN: variável no caminho de script no `bashscan.py`. OUT: config/ambiente do git, caixa, flag repetida, docs.

## Arquivos permitidos
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/tests/test_iter32_variavel.py`

## AC
- TestCA07 e TestCA10 verdes nos 2 Pythons; suíte `harness` verde.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists && (cd campanhas/iter32/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter32.TestCA07 test_iter32.TestCA10) && (cd scripts/harness/tests && python3 -m unittest test_iter32_variavel)
```

## Handoff
- **Executores** (Claude Code · general-purpose; `model` passado pelo tech-lead): ciclo 1 sonnet; ciclo 2 opus; ciclo 3 opus (só testes). Instâncias distintas.
- **Onde:** cópia separada `local/work/iter32-g3/codebase-specialists` (paralelo com a 03, autorizado pelo founder em 2026-12-29), integrada à cópia oficial `local/work/iter32/codebase-specialists`; as duas ficaram idênticas.
- **Arquivos:**
  - `scripts/harness/engine/bashscan.py`: caminho de script com variável de shell é não analisável, nos 2 atores; tabelas de opções com valor por interpretador (`INTERP_VALOR`, `INTERP_CARREGA`, `_opcao_valor`, `SHELL_RC`) para achar o script certo.
  - `scripts/harness/tests/test_iter32_variavel.py` (novo).
  - `scripts/harness/tests/test_iter24_guard.py`: 5 casos com variável no caminho passaram de 0 para 2, e os equivalentes literais seguem em 0. Fora da lista original; decisão do founder em 2026-12-29 ("sim, autorizo manter o critério e ajustar o teste antigo").
- **CA-07, CA-10:** oráculo da iter32 inteiro, RC 0, 589 testes em `python3` e em `/usr/bin/python3`; iter30 35 e iter31 82 verdes; `oracle verify` intacto (tech-lead).
- **Régua (tech-lead, versão final):** harness 929 testes, 0 falhas, 0 erros, 16 skips nos 2 Pythons. A 03, no mesmo arquivo, ainda vai mudar: o conjunto é medido de novo depois dela.
- **Escopo por snapshot:** só os arquivos acima; privacidade 0; nenhum `def` do HEAD removido.
- **Revisões isoladas** (general-purpose · opus, instâncias distintas): ciclo 1 CHANGES_REQUESTED, ciclo 2 APPROVED (`REVIEWS/04-TASK-VARIAVEL-NO-CAMINHO.attempt-{1,2}.md`). O ciclo 3 só mexeu em testes, depois do parecer: diff conferido pelo tech-lead, sem revisor novo; a REVIEW da feature o cobre.
- **Ressalvas (MENOR, pré-existentes):** `node --test a.js $T/b.js` e opções de node fora da tabela passam; `zsh --rcfile rc $D/run.sh` passa no guard, mas o zsh 5.9 recusa a opção e não roda o script (relato do executor).
- **Para a 03:** o comentário em `_script_content` (`bash $PWD/x.sh` "segue como antes (opaco)") ficou desatualizado.
- **Para a 07 (docs):** `SKILL.md`, `docs/07-evals-e-qualidade.md` e `evals/README.md` ensinam `$CS`/`$SK` no caminho do script, forma agora recusada; escrever o caminho por extenso ou com `~/`. O `SKILL.md` está fora dos globs da E3 e pede ok do founder.
