<!-- resume-stamp
FEATURES: iter32
BRANCH: release/desenv-mac
HEAD: 2e98677
PRODUTO: f41a9d60948b15881c99e4b43a4205f6f04cfd02
ESTADO: dc8368aa2d8413a98a34f5d0f45a74363f8c4cf4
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
- Autorizado (2026-12-28): "pushei, abre a iter32". Criação completa pelo /criar-feature com E1–E5 aprovadas ("ok"
  em cada etapa, D-112); feature aberta (campanha `campanhas/iter32`, 9 tasks, 10 CAs). Antes: iter35 entregue e
  enviada pelo founder (`916904b`, `da484e3`, `f5c2d55`, `2e98677`).
- NÃO autorizado: rodar o script de aprovação da campanha ou pedir a senha (é do founder, no terminal dele); corrigir
  antes do oráculo congelado E da aprovação do founder (`ac.py check intake.3`); ampliar o escopo além dos 10 globs da
  E3 (teste antigo que quebrar volta ao founder); abrir a B-136 em paralelo sem `ac.py overlap` e aval; `push`;
  commit de produto fora do /fechar-feature.
- Aguardando decisão: seguir para o `/tech-lead iter32` (oráculo primeiro); depois, o modo do /tech-lead (autônomo ou
  iterativo) quando a correção começar.

## Onde paramos
- iter32 ABERTA, 0/9: "O guard recusa o que não entende" (B-106 P0, B-104, B-107, B-108, B-109). Base da E2 no HEAD
  2e98677: 50 de 57 formas passam (30 nos 2 atores, 20 só no principal); 11/11 controles recusados.
- Medição reprodutível: `local/criar-iter32/medir.py` → `medicao-head.tsv`; propostas em `local/criar-iter32/`.

## Próximos passos
1. `/tech-lead iter32`: task 01-TASK-ORACULO por agente separado (persona oraculista via `/rh`), só em
   `campanhas/iter32/oraculo/`; conferir por snapshot; `oracle freeze` dos 2 arquivos.
2. Gerar o script de aprovação (`bash .claude/tools/script-aprovacao.sh iter32`) e pedir ao founder que rode no
   terminal dele, com a senha.
3. Depois da aprovação: G1 (02→03→04) e G2 (05→06) em paralelo na cópia (`bash .claude/tools/copia.sh iter32`),
   G3 (07), portão, QA, Review, aceite do founder.

## Estado do ambiente
- Sujos: só o estado da criação da iter32 (features/, logs/, features.json, WORKFLOW, BACKLOG, DECISIONS, RESUME) e
  `campanhas/README.md` (linha da iter32); a campanha local `campanhas/iter32/.auto-correcao/` não é versionada.
- `local/work/iter35/`, `local/portao-iter35/`, `local/tech-lead/iter35/`, `local/fechar-iter35/` e as cópias antigas
  `local/work/iter27..iter34/` são descartáveis pelo founder.
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- features/iter32 (FEATURE, TASKS, INDEX, HISTORICO, CHECKLIST) · DECISIONS D-112 · BACKLOG B-104, B-106..B-109 ·
  archive/iter35
