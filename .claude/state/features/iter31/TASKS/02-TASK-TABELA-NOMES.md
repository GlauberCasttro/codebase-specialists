# 02-TASK-TABELA-NOMES — Mapa único de renomeação e tabela de sinônimos no motor

id: 02-TASK-TABELA-NOMES
feature: iter31
tipo: CORRECAO
grupo: G1
agente: corretor (papel; executor real e model no Handoff)
CA: CA-03, CA-04
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: DONE
gate: PASS
complexidade: normal

## Goal
Criar a fonte única de nomes (D-66 item 2): `nomes.json5` (binários, subcomandos, flags, skills, atalhos, arquivos emitidos, pastas — antigo → novo, conforme o mapa aprovado) e `nomes.py` (consulta: pt→canônico en e en→pt, normalização de binário por basename e de subcomando/flag) no motor, copiável ao alvo. NÃO trocar ainda os nomes no resto do motor (task 03), NÃO criar segunda tabela em outro lugar.

## Contexto
CA-03, CA-04. Mapa: `.claude/state/frentes/frente-portugues/`/01-MAPA-DE-RENOMEACAO.md. Precedentes: `state.py:866-884` (`_deprecated_aliases`, `PT_NEW_FLAGS`) e `hcore.py:1040` (`rewrite_pt_flags`) — mecanismo inverso hoje (pt→en com aviso).

## Subtasks
1. Escrever `nomes.json5` a partir do mapa aprovado (1 entrada por nome; sem duplicata).
2. Escrever `nomes.py` com a API de consulta e testes em `test_iter31_nomes.py`.
3. Rodar a suíte do harness nos 2 Pythons (nada muda de comportamento ainda).

## Invariants
- Fail-closed: nenhuma recusa existente vira permissão (RNF-02).
- Nenhum `def` existente some.
- Dados gravados não mudam de formato (chaves JSON, status, tipos, ids de zona e de guarda) — D-65/D-67.
- A tabela é a única fonte de nomes; ninguém mais declara lista de sinônimos.

## Scope IN / OUT
IN: dados e consulta de nomes. OUT: usar a tabela nas pontes (03), instalador (04), emissor (06).

## Arquivos permitidos
- `scripts/harness/engine/nomes.json5`
- `scripts/harness/engine/nomes.py`
- `scripts/harness/tests/test_iter31_nomes.py`

## AC
- `test_iter31_nomes.py` verde nos 2 Pythons; toda entrada do mapa aprovado presente.

## DoD
- Régua da task verde (e2e-loop seletivo); diff só nos arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd scripts/harness/tests && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -q test_iter31_nomes
```

## Handoff
- Executores reais (instâncias distintas, general-purpose): ciclo 1 sonnet (14 turnos), ciclo 2 opus (11). Custo
  medido por `custo.py`.
- Arquivos (snapshot do tech-lead, só os 3 permitidos; projeto vivo intocado): `scripts/harness/engine/nomes.json5`
  (tabela única antigo→novo: binários 6, subcomandos por binário, aninhados, valores de `criar`, atos humanos, flags 23
  + booleanas, skills 23 + removidas 5 + por agente, templates, atalhos 27, arquivos, agentes, pastas da fase 2),
  `scripts/harness/engine/nomes.py` (consulta; desconhecido → None; skill por agente só `[a-z0-9-]`),
  `scripts/harness/tests/test_iter31_nomes.py` (25 testes). Nenhum `def` existente tocado (arquivos novos).
- Ciclo 1 → revisor opus CHANGES_REQUESTED: BLOQUEANTE·REGRESSÃO·CONFIRMADO (reproduzido pelo tech-lead) — `senha` e
  `conferir` fora de `atos_humanos` (auto.py:53 os recusa hoje; a 03 consultaria a tabela ⇒ recusa viraria permissão);
  MENORes: teste de colisão incompleto, skill por agente aceitava `x/../y`. Ciclo 2 corrigiu os 3 e acrescentou as 7
  flags da D-73 (`--titulo --resumo --verificacao --caminho-permitido --pedido --errado --certo`) e o teste de termo
  técnico não traduzido.
- Régua (tech-lead, cópia): test_iter31_nomes 25 OK em python3 3.13 e /usr/bin/python3 3.9; suíte harness (seleção do
  e2e) — ver `local/tech-lead/iter31/02-TASK-TABELA-NOMES/regua-harness.txt`; privacidade 0; `oracle verify` intacto.
- Revisão ciclo 2: instância opus NOVA, APPROVED (9 atos humanos = motor atual; 17 EN_FLAGS com par pt; desconhecido
  nunca True); não escreveu (snapshot). MENORes: `emit/backups`/`emit/conflicts` sem destino na tabela (o mapa §6 diz
  "+ subpastas" sem nome) → decidir na 09/12 (fase 2); alerta para a 03: o guard não pode liberar só porque
  `ato_humano` deu False (binário não reconhecido = "não sei").
- Para a 03: normalizar com `nomes.binario_en`, `subcomando_en`, `ato_humano`, `flag_en`; ajuda com `subcomandos_pt`;
  aplicar a D-74 (segundo nível: transições, sessão, autonomia, flags secundárias) acrescentando à tabela; `auto.py`
  /`python3 -m auto` não estão na tabela (o guard atual os reconhece por outro caminho).
