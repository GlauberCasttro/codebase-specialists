# 05-TASK-TESTE-DOR — Teste que não roda nunca é vermelho; runner .NET pela stack; FIX roda o proving-test

id: 05-TASK-TESTE-DOR
feature: iter29
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-06, CA-07
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: DONE
gate: PASS

## Goal
Resolução de teste com a stack do alvo: id pontilhado em alvo .NET (`.sln`/`.csproj`, sem marcador Python) →
`dotnet test --filter FullyQualifiedName~<id>`; as duas stacks ⇒ ambíguo (pede `cmd:`); `cmd:` explícito vence; alvo
Python igual a hoje — tudo no motor, sem depender do `config.json5` do alvo (F10). Id sem runner nunca roda cru como
shell. O DoR do BUG (árvore e plano) só aceita vermelho de teste que EXECUTOU: não resolvido, exit 127/126 e "nenhum
caso executado" recusam com o motivo e os formatos aceitos; o DoR do FIX roda o `proving_test` e recusa nos mesmos
casos. NÃO mudar o `DEFAULT_CONFIG.test_runners` dos alvos Python, NÃO exigir o `dotnet` instalado nos testes.

## Contexto
CA-06, CA-07. Âncoras: `scripts/harness/engine/hcore.py:955-959` (runners, F8), `scripts/harness/engine/engine.py:154-163`
(`resolve_test`), `:1351-1358` (DoR do BUG no plano), `:699-702` (`test:<id>` do plano), `:110-121` (`run_cmd`: OSError
→ 127); `scripts/harness/engine/tree.py:92-94` (`run_test` com id cru, F7), `:633-640` (DoR BUG), `:657-658` (FIX, F9);
`scripts/harness/install.py:197-199` (F10, não muda).

## Subtasks
1. Rodar TestCA06/TestCA07 do oráculo congelado contra a cópia e ver os D falharem (RED).
2. Detecção de stack e runner .NET na resolução; id não resolvido sem shell cru; classificação "executou?" do resultado.
3. DoR do BUG (árvore e plano) e do FIX com a classificação; mensagens com os formatos aceitos.
4. Teste do produto `test_iter29_teste_dor.py` com `dotnet` falso; oráculo TestCA06/07 e suítes nos 2 Pythons (GREEN).

## Invariants
- Alvo Python: mesmos comandos de teste e mesmo DoR de hoje (controles do oráculo e das suítes).
- Nenhum `def` removido; nenhum teste depende do `dotnet` real.

## Scope IN / OUT
IN: resolução de teste e DoR do BUG/FIX. OUT: textos (06), migração (07), outras stacks.

## Arquivos permitidos
- `scripts/harness/engine/hcore.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/tree.py`
- `scripts/harness/tests/test_iter29_teste_dor.py`

## AC
- TestCA06 e TestCA07 do oráculo passam nos 2 Pythons; controles Python seguem verdes.

## DoD
- Régua seletiva verde; diff só nos Arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../../local/work/iter29/codebase-specialists python3 -m unittest test_iter29.TestCA06 test_iter29.TestCA07
```

## Handoff
- Ciclo 1: Claude Code `general-purpose` · sonnet, 2026-10-30 → `TEST_FORMATS`, `detect_stack`, `resolve_test_why`,
  `not_executed_problem`, `cfg["_root"]` em `load_config`; `run_test` sem id cru; DoR do BUG/FIX classifica "executou?".
  Revisor opus → CHANGES_REQUESTED: F1 BLOQUEANTE (regex "nenhum caso" casando saída com teste executado: dotnet
  multi-projeto e "Subtotal: 0" Python), F2 BLOQUEANTE (ambíguo rebaixando o AC da US a `verification_command` em
  silêncio), F3/F4 MENOR (`auto.py` com id cru no ambíguo; `detect_stack` sem cache). `[REJECT]`.
- Ciclo 2: instância NOVA · opus, 2026-10-31 → decisão do tech-lead (`local/tech-lead/iter29/05-TASK-TESTE-DOR/
  findings-ciclo1.md`): fora do DoR o ambíguo devolve o comando de hoje (wrapper `resolve_test`; F3 sem tocar `auto.py`),
  no DoR pede `cmd:` (BUG, FIX, US da árvore, story do plano); `_EXECUTED_RX`; memo do `detect_stack`. RED observado
  (7 F + 1 E). Revisor opus (instância nova) → CHANGES_REQUESTED: R1 BLOQUEANTE (prova de execução só nos últimos 1500
  bytes: dotnet com 4+ projetos volta a "nenhum caso"), R2/R3 MENOR (pytest `-k` sem caso; `.csproj` de fixture deixava a
  fixture Python canônica `py-billing` ambígua). `[REJECT]`.
- Ciclo 3: instância NOVA · opus, 2026-10-31 → decisão do tech-lead (`findings-ciclo2.md`): classificação sobre a saída
  INTEIRA no `run_cmd` (chaves novas `cases_ran`/`no_case`; `tail` de 1500 bytes inalterado); pytest exit 5/"0 selected"
  = nenhum caso; a varredura de stack ignora fixtures/terceiros/exemplos e só aceita marcadores fortes de Python. RED
  observado (6 F + 3 E). 2 expectativas do teste do ciclo 1 invertidas pela decisão R3 (conferidas pelo revisor).
- Arquivos finais (snapshot conferido: só os permitidos; produto vivo intacto): `scripts/harness/engine/hcore.py`,
  `scripts/harness/engine/engine.py`, `scripts/harness/engine/tree.py`, `scripts/harness/tests/test_iter29_teste_dor.py`
  (33 testes).
- Resultado por CA: CA-06 PASS (TestCA06 11/11), CA-07 PASS (TestCA07 10/10), nos 2 Pythons.
- Régua (tech-lead, `local/tech-lead/iter29/regua-05c3/`): harness 536 OK (16 skip) nos 2 Pythons; oráculo iter29 56/62
  (restam só CA-08/09, das tasks 06/07); D-35: 15 oráculos antigos IGUAIS ao HEAD. Privacidade 0; nenhum `def` removido.
- Revisor do ciclo 3: Claude Code `general-purpose` · opus, instância nova → APPROVED: R1 medido com 3/10/50 assemblies e
  94 MB de saída; chaves novas não chegam a nenhuma evidência gravada (todos os consumidores fazem whitelist) e o
  `output_sha256` é o mesmo; F1–F4 não desfeitos. Snapshot pós-revisor: nada escrito.
- MENOR (ressalvas): (1) PRÉ-EXISTENTE — erro de build .NET ("1 Error(s)") ou de coleta pytest ("1 error") conta como
  execução e o BUG é aceito com vermelho falso (no HEAD qualquer exit ≠ 0 era aceito; mudar exige decisão de produto);
  (2) REGRESSÃO de custo — a classificação da saída inteira entra no `duration_s` gravado (~1 s por 10 MB de saída).
- Limites: sem `dotnet` real (RNF-03); alvo só com `.py` solto e um `.csproj` fora das pastas ignoradas vira "net" (desenho
  decidido, sem teste); `_STACK_CACHE` pode envelhecer dentro de um processo longo (a CLI é um processo por comando).
- Para a 06: mensagens de recusa terminam em `engine.TEST_FORMATS`; regra de stack: .NET = `.sln`/`.csproj`; Python =
  pyproject/setup.py/setup.cfg/requirements*.txt/Pipfile ou `__init__.py`/`test_*.py`/`*_test.py`; pastas de fixture,
  terceiros e exemplos ignoradas; as duas stacks = ambíguo ⇒ o DoR pede `cmd:`.
