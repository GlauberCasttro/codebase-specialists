<!-- resume-stamp
FEATURES: iter33
BRANCH: release/desenv-mac
HEAD: 8b2cee4
PRODUTO: 53ea99220fb180d2e024926805cdedfb4ddbdedb
ESTADO: fdb2a2a6e7d88b302027d65c5c1ece8c8fce2bfa
GATE: PENDENTE
-->

<!-- carimbo:inicio (gerado por tools/carimbo.sh --write; não edite à mão) -->
```
carimbo: 2026-10-06 16:17 -03 · branch master · HEAD 4dd7cf2 harness: /install instala o pacote dist validado (iter17)
skill: codebase-specialists · VERSION viva 0.9.0 (HEAD: 0.9.0) · último commit da skill: 4dd7cf2 2026-10-06 harness: /install instala o pacote dist validado (iter17)
campanhas ativas: nenhuma
arquivos sujos da skill: 4
  (lista: git status --porcelain)
```
<!-- carimbo:fim -->

# RESUME — codebase-specialists (desenvolvimento)

## Escopo autorizado e limites
- Autorizado: feature iter33 (B-111, fixes A/B/C) em modo AUTÔNOMO ("automomo", 2026-12-08); campanha aprovada
  pelo founder no terminal; tasks 02–06 pelo /tech-lead na cópia `local/work/iter33/`.
- NÃO autorizado: editar `scripts/probes/tests/test_probes.py` ou `synth.py` (fora do escopo de escrita — portão
  humano) sem o founder escolher a opção da task 03; abrir a iter34 (B-113..B-121) sem aval; mexer no patch do par
  em `dist/.../probes/exam.py` antes de ele terminar (D-91); B-112 antes de fechar a iter33; `push`.
- Aguardando decisão: (1) permissão para MEDIR a suíte completa na cópia (só leitura); (2) opção da 03 — git init
  na Base do test_probes (rec.) / adaptar 3 testes / git no synth.make_repo; (3) ressalvas da 02 (maiúsculas,
  commit inalcançável): corrigir antes do QA ou BACKLOG; (4) iter34 em paralelo (rec.) e forma do B-113.

## Onde paramos
- iter33 2/6: 01 e 02 DONE/PASS (revisor: APROVADO com ressalvas MENOR). 03 IN_PROGRESS e BLOQUEADA: oráculo verde
  (CA-01/03/04/05, 2 Pythons), mas 3 testes de `test_probes.py` caem (alvo sem git ⇒ sem sondas history, por CA-01).
- BACKLOG recebeu B-119 (complemento: `--rapida` sistêmico), B-120 (revisão de sessão pulável, P1), B-121
  (`git restore --staged` barrado, P2) — achados do par.

## Próximos passos
1. Com aval: medir a suíte do produto na cópia (`python3 -m unittest discover` em `local/work/iter33/codebase-specialists`).
2. Aplicar a opção escolhida na 03 → revisor → `feature.py task marcar iter33 03-TASK-EMISSAO-SEM-HISTORICO --status DONE --gate PASS`.
3. Task 04 (pontuação/ponteiro + VERSION 0.19.1) → 05 QA (portão) → 06 REVIEW → aceite → /fechar-feature.

## Estado do ambiente
- Patch do par em `dist/codebase-specialists/scripts/probes/exam.py` (D-91). Cópia de trabalho em `local/work/iter33/`;
  fichas em `local/tech-lead/iter33/`.
- Fora do estado, não commitados: `campanhas/iter33/`, `campanhas/README.md` (entram no commit da feature).

## Ponteiros
- FEATURE iter33 · DECISIONS D-89..D-91 · BACKLOG B-111..B-121 · local/criar-iter33/ · local/tech-lead/iter33/
