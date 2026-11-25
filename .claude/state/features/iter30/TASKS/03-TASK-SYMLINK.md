# 03-TASK-SYMLINK — Mesmo veredito de "dentro do projeto" para raiz e caminho lexical ou real

id: 03-TASK-SYMLINK
feature: iter30
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-06, CA-07
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: DONE
gate: PASS
complexidade: normal

## Goal
`hcore.resolve_target` passa a reconhecer como dentro do projeto o caminho lexical cujo diretório, resolvido, fica
sob a raiz resolvida — com o mesmo veredito nas 4 combinações (raiz lexical/real × caminho lexical/real) e por Bash
com cwd lexical. NÃO afrouxar: escrita para fora (symlink interno que aponta para fora, absoluto de outro diretório
sob o mesmo symlink, `..`) segue recusada, o hardlink e o X-01 (symlink para dentro) seguem como hoje, e as regras de
dono (principal não escreve produto) seguem valendo. NÃO mexer em `guard.py` nem em `bashscan.py` (são do G1): se a
correção exigir, pare e devolva ao tech-lead.

## Contexto
CA-06, CA-07. Âncoras da E2: `scripts/harness/engine/guard.py:843` (raiz sempre resolvida), 
`scripts/harness/engine/hcore.py:707-725` (`lex` relativo a `root_rp`/`raw_root`, que coincidem — F6),
`guard.py:193-194` (recusa se `lex` ou `real` é None). Descartados: post-edit (`guard.py:706`, só usa o real — F8) e
escrita para fora (recusada nas 4 combinações hoje — F9, tem de continuar). Controles: `test_guards.py:67` (X-01),
`test_iter23_arvore.py:340` (symlink da auto-memória para fora).

## Subtasks
1. Rodar TestCA06 e TestCA07 do oráculo congelado e ver os D falharem (RED).
2. Em `resolve_target`, resolver o diretório do caminho lexical (folha intacta) antes de comparar com a raiz
   resolvida; manter o `real` como hoje.
3. Testes do produto em `test_iter30_symlink.py`; oráculo, `test_guards.py`, `test_iter23_arvore.py` e suítes do
   harness nos 2 Pythons (GREEN).

## Invariants
- Escrita para fora segue recusada em 100% dos casos do oráculo; nenhuma recusa existente vira permissão.
- Nenhum `def` existente some; a assinatura de `resolve_target` não muda.

## Scope IN / OUT
IN: a decisão "dentro do projeto" em `hcore.py`. OUT: git config (G1), versão e docs (G3), Windows.

## Arquivos permitidos
- `scripts/harness/engine/hcore.py`
- `scripts/harness/tests/test_iter30_symlink.py`

## AC
- TestCA06 e TestCA07 do oráculo passam nos 2 Pythons; `test_guards.py` e `test_iter23_arvore.py` seguem verdes.

## DoD
- Régua da task verde (e2e-loop seletivo); diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter30/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest test_iter30.TestCA06 test_iter30.TestCA07
```

## Handoff
- Executor real: general-purpose, model sonnet (ciclo 1); custo medido 7 turnos.
- Arquivos (snapshot do tech-lead, só estes da task): `scripts/harness/engine/hcore.py` (+5 linhas em `resolve_target`:
  quando o lexical não casa com a raiz resolvida nem com a crua, resolve o DIRETÓRIO do caminho lexical com a folha
  intacta e compara de novo; assinatura igual), `scripts/harness/tests/test_iter30_symlink.py` (novo, 3 testes).
  Projeto vivo intocado (`snap --comparar vivo.json`).
- Régua (tech-lead, na cópia, com G1 junto): suíte `scripts/harness/tests` 545 OK / 16 skips (linha de base) em python3
  e /usr/bin/python3; oráculo iter30 32/35 nos 2 Pythons — as 3 falhas são só do CA-08 (task 04, não feita);
  TestCA06 e TestCA07 verdes. Privacidade: 0 achados.
- Revisão pontual: instância isolada general-purpose/opus (independente do executor), APPROVED; não escreveu
  (`snap --comparar pre-revisor.json` vazio). Rodou 10 escritas para fora × 4 combinações × 2 atores, todas recusadas;
  o `real` segue decidindo "fora". Findings: MENOR·REGRESSÃO (só mensagem: folha symlink para produto agora recusa com
  "não escreve produto" em vez de "fora do projeto"; exit 2 igual) e MENOR·PRÉ-EXISTENTE (hardlink de produto fora da
  auto-memória passa pelo principal — já passava pelo caminho real; vai para o BACKLOG, B-103).
- Limites: TOCTOU, Windows/junction e filesystem sem caixa não testados.
