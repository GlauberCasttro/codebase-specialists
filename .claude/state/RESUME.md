<!-- resume-stamp
FEATURES: iter28
BRANCH: release/desenv-mac
HEAD: 3c67a3b
PRODUTO: 143d37cd45f7595f206bec482ec377f6981ab8e6
ESTADO: d11ba31812d75a3ae07ad99628d8132f3f48c07c
GATE: VERDE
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
- Autorizado: nada em execução — iter28 10/10 (modo autônomo, founder 2026-10-28), aguardando o aceite do founder;
  depois, /fechar-feature. Campanha iter28 aprovada pelo founder no script local, oráculo e72dedcf2476.
- NÃO autorizado: push; portar/commitar antes do aceite; publicar o pacote (B-08); rodar o script de aprovação ou
  pedir a senha; mudar oráculo congelado fora de mudança oficial decidida pelo founder; rodar o portão dentro de
  subagente (B-70); editar `.claude/CLAUDE.md` direto; amend de commit publicado; arquivo fora de Arquivos permitidos.
- Aguardando decisão: (1) o ACEITE da iter28 — "sim" (→ /fechar-feature, 3 MENOR viram BACKLOG) ou "corrigir antes"
  (reabre a 03 para os MENOR 1–2, novo portão ~1 h e nova revisão); pacote apresentado em 2026-10-29. (2) BACKLOG pré-existentes achados pelo oraculista (`plan` de task fechada sai 0 e a tira do archive,
  `tree.py:1348-1352`; `reopen` com mensagem "pai fechado" enganosa, `tree.py:1258`) — candidatos, não adicionados.

## Onde paramos
- iter28 (B-79 + B-83, 0.16.0) 10/10 DONE/PASS em 2026-10-29, AGUARDANDO O ACEITE DO FOUNDER (gate aceite_humano).
- Portão `local/portao-iter28/portao.out` VERDE·FIM: 17 suítes e 13 oráculos inteiros × 2 Pythons (iter28 48/48;
  HEAD 27 FAIL); D-35 iter10/iter15 NOVAS 0; oracle verify intacto (iter28, iter26). QA sonnet ACCEPT; REVIEW opus
  APPROVED com 3 MENOR (dica contraditória close × "inicie cada task" em story planejada com tasks descartadas; dica do
  plan omite close/park da feature ativa; validate do alvo 0.15.0 antes do item-status diz "edição à mão?").
- D-57: mudança oficial 02 do oráculo iter26 (recongelado 2f3edd5eb35b) — entra em commit à parte no fechamento.
- Cópia `local/work/iter28/` com os 22 arquivos testados (lista em `local/portao-iter28/arquivos.txt`).

## Próximos passos
1. Founder: aceite ("sim") ou pedir correção dos MENOR antes de fechar.
2. `/fechar-feature`: portar.sh → gate → campanha.py fechar (o founder roda a frase conferir) → archive → LAST_DELIVERY
   → IDLE → commit SÓ da feature (+ commit à parte do oráculo iter26 e da linha do campanhas/README); PORTE-WINDOWS
   0.16.0; /install.
3. Candidatos ao BACKLOG: os 3 MENOR da REVIEW, `plan` de task fechada (tree.py, pré-existente), `reopen` com mensagem
   "pai fechado" enganosa, caixas de --help defasadas no docs/06 (B-84).

## Estado do ambiente
- Git: `release/desenv-mac` @ 3c67a3b, 7 à frente do `origin` (push é do founder). Sujos: só estado, campanhas
  (iter28 nova; iter26 mudança oficial 02) e `.vscode/` (não é do harness). Produto vivo intacto (tudo na cópia).
- local/: `local/work/iter28/` (cópia), `local/tech-lead/iter28/`, o script local da iter28 (já rodado), iter27
  (`local/work/iter27/`, `local/tech-lead/iter27/`, `local/fechar-iter27/`) apagável quando o founder quiser.

## Ponteiros
- features/iter28/ (FEATURE, TASKS, HISTORICO) · DECISIONS D-55..D-57 · campanhas/iter28/oraculo ·
  campanhas/iter26/oraculo/mudanca-oficial/ · archive/iter27/iter27.md
