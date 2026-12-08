# 01-TASK-ORACULO — Oráculo da iter34 (8 CAs), por agente separado

id: 01-TASK-ORACULO
feature: iter34
tipo: ORACULO
grupo: —
agente: oraculista (agente separado; nunca o corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: —
status: DONE
gate: PASS

## Goal
Escrever `campanhas/iter34/oraculo/ESPEC.md` e `campanhas/iter34/oraculo/test_iter34.py` com uma classe por CA
(`TestCA01`..`TestCA08`), que falham no HEAD e passam com a feature certa. NÃO tocar em `scripts/` nem `.claude/tools/`.

## Contexto
CA-01..CA-08 do FEATURE.md; âncoras F1–F9 da E2 (`gates.py:60`, `package.sh:50`, `antitemplate.py:18`, `guard.py:487`,
`attest.py:31,35`, `guard.py:770,890`, `cmds.py:295`, `engine.py:746`, `bashscan.py:34,576`, `state.py:474`,
`derive.py:102,436`). Alvo sintético: `scripts/team/tests/synth.py`; skill sob teste por `CS_SKILL_DIR` (como na iter33).

## Subtasks
1. ESPEC com os 8 CAs, cenários positivos e o negativo de cada um (o que segue barrado).
2. `test_iter34.py` pelo CLI/hooks do alvo instalado em diretório temporário; CA-01 sobre o pacote de `package.sh` (dist temporário, não o `dist/` do projeto).
3. Rodar no HEAD: classes vermelhas pelo motivo certo (anotar no Handoff).

## Invariants
- Python 3.9 stdlib; nada de rede; privacidade (pessoa = "Ana", alvo = "cobaia .NET").
- Cada negativo (o que segue barrado) é afirmado, não só o positivo.

## Scope IN / OUT
IN: `campanhas/iter34/oraculo/`. OUT: produto, testes do pacote.

## Arquivos permitidos
- `campanhas/iter34/oraculo/ESPEC.md`
- `campanhas/iter34/oraculo/test_iter34.py`

## AC
- 8 classes; no HEAD todas vermelhas pelo motivo do CA (CA-07/08 inclusive).

## DoD
- Oráculo congelado pelo tech-lead (`oracle freeze` com os 2 arquivos); Handoff com o vermelho por CA.

## Verificação
```bash
cd campanhas/iter34/oraculo && python3 -m unittest test_iter34 -v 2>&1 | tail -20
```

## Handoff
- Entregue por oraculista separado (general-purpose, opus; 78 turnos, custo registrado): `campanhas/iter34/oraculo/ESPEC.md`
  + `test_iter34.py`, 8 classes, 23 testes (11 D = medem a entrega; 12 R = negativos/calibração).
- Conferência do tech-lead (2026-12-08): sem skip/expectedFailure; HEAD em python3 e /usr/bin/python3 → Ran 23,
  FAILED (failures=11), 0 ERROR — exatamente os 11 D, cada um pelo motivo do CA.
- Congelado: 845e536a299d.
- Lacunas declaradas: CA-01 por `package.sh --dry-run --worktree` + cópias da skill (não gera dist/); CA-02 marcador
  da faixa = general-purpose + `validate.2|3` na description + `current_stage == validate` (decisão do oráculo, no
  ESPEC); CA-03 sem docs semeados (nenhum semeador encontrado); G10 TestM2M3 errors=1 em 3.9 numa cópia (não investigado).

