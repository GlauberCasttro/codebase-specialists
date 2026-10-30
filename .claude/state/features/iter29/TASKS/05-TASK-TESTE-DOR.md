# 05-TASK-TESTE-DOR — Teste que não roda nunca é vermelho; runner .NET pela stack; FIX roda o proving-test

id: 05-TASK-TESTE-DOR
feature: iter29
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-06, CA-07
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE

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
