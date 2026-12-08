<!-- resume-stamp
FEATURES: iter33,iter34
BRANCH: release/desenv-mac
HEAD: 1219362
PRODUTO: 53ea99220fb180d2e024926805cdedfb4ddbdedb
ESTADO: 94b2361e795acc3a62bf703defeec821ebc06031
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
- Autorizado: iter33 (B-111) e iter34 (B-113, B-115, B-116, B-118..B-122) em paralelo, /tech-lead autônomo
  ("automomo"; "abre a iter34 em paralelo"; E1–E5 "ok"; campanha iter34 aprovada no terminal). Ampliações D-94 ("ok
  nas três"): package_validar.py (iter34/02), gates.py (iter34/05, depois da 02), test_probes.py (iter33/03).
- NÃO autorizado: editar `.claude/tools/tests/test_harness_dev.py` (pedido ao founder, sem resposta); B-117, B-114,
  B-123/B-112 (feature própria depois da iter33, D-92/D-93); mexer no patch do par em `dist/.../probes/exam.py` (D-91);
  `push`; commit de produto fora do /fechar-feature.
- Aguardando decisão: ok para incluir `test_harness_dev.py` na iter34/02 (2 testes que exigem tests/ e evals/ fora do
  pacote).

## Onde paramos
- iter33 4/6: correções 02–04 DONE (oráculo 10/10, suíte probes 89 OK nos 2 Pythons). Portão (05-QA) disparado em
  background → `local/portao-iter33/portao.out` (risco: `_history_unsafe` virou alias — o "def removido" pode acusar).
- iter34 5/9: 01, 03, 04, 06, 07 DONE (revisões isoladas aprovadas). 02 implementada, BLOQUEADA no test_harness_dev.py;
  05 parcial (kill-switch pronto; falta atestado das aprovações em gates.py, depois da 02).

## Próximos passos
1. Ler `tail -25 local/portao-iter33/portao.out` (RESULTADO:). VERDE ⇒ Handoff da 05-TASK-QA e 06-REVIEW (revisor
   isolado) ⇒ aceite ⇒ /fechar-feature iter33. VERMELHO por def ⇒ restaurar `def _history_unsafe` delegando.
2. Com o ok: executor da iter34/02 ajusta os 2 testes de test_harness_dev.py → revisor → marcar; depois retomar a 05
   (gates.py: approve/verify atestam aprovações por sha) → revisor opus.
3. iter34: 08-QA (portão com `--lista local/portao-iter34.lista`) → 09-REVIEW → aceite.

## Estado do ambiente
- Cópias de trabalho: `local/work/iter33/` e `local/work/iter34/` (logs dos executores dentro delas).
- Patch do par em `dist/codebase-specialists/scripts/probes/exam.py` (D-91). Fora do estado, não commitados:
  `campanhas/iter33/`, `campanhas/iter34/`, `campanhas/README.md` (entram no commit de cada feature).
- Fichas e scripts do tech-lead em `local/tech-lead/iter33/`, `local/tech-lead/iter34/`; rascunhos E1–E5 em
  `local/criar-iter34/`.

## Ponteiros
- FEATURE iter33/iter34 · DECISIONS D-89..D-94 · BACKLOG B-111..B-125 · oráculos iter33 (c28ae13f5a0d) e iter34
  (845e536a299d) · custo em logs/custo.jsonl
