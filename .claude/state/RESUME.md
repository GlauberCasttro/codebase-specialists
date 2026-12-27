<!-- resume-stamp
FEATURES: iter35
BRANCH: release/desenv-mac
HEAD: 4b01129
PRODUTO: 915c8868e48fdbaa2db9ccafa650c36113b082bb
ESTADO: 5b19734e8852694550cd65603e6e98a35aab8243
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
- Autorizado: executar a iter35 (B-123 + B-112 + B-130, D-92/D-99/D-101) no modo AUTÔNOMO ("sim nos dois,
  autônomo", D-102), com as ampliações D-103..D-108, parando só nos gates humanos. Nesta sessão (2026-12-27): corrigir
  ANTES do aceite o vazamento de pastas da fábrica no HOME (B-134 item 14): "corrige o vazamento antes, segue
  autônomo" (D-110). Depois o founder PAUSOU: "pare essa revisao, voltamos depois" e "para tudo".
- NÃO autorizado: retomar o loop sem o founder pedir (está PAUSADO); aceitar a iter35 por ele; ampliar a correção
  além do isolamento da fábrica nos testes e no `suite()` (o resto do B-134 e o B-135 ficam fora); abrir a feature do
  B-136 antes do fechamento da iter35; commitar `dist/`; publicar o pacote; `push`; commit de produto fora do
  /fechar-feature; rodar a aprovação humana pelo founder.
- Aguardando decisão: quando retomar ("voltamos depois"); depois, o aceite final da iter35.

## Onde paramos
- iter35 11/13: 04 e 05 reabertas (D-110). Executor (opus, ciclo 3) DONE na cópia: `verify/gates.py::suite()` dá
  fábrica temporária própria a cada suíte (removida no `finally`) + `SuiteIsolaFabrica`; 7 módulos de teste do
  stage/sanitize com `setUpModule`/`tearDownModule`. Conferido pelo tech-lead: escopo OK, verify 41 / stage 54 /
  sanitize 12 OK nos 2 Pythons, pastas órfãs no HOME 11 → 0, privacidade 0.
- Revisor pontual PARADO antes do parecer (cópia conferida intacta por snapshot); portão da 8ª rodada PARADO no meio
  (`portao.out` sem FIM ⇒ GATE PENDENTE). Nada rodando. Notas: `local/tech-lead/iter35/b14/PAUSA.md`.

## Próximos passos
1. `/tech-lead iter35 --modo autonomo`: revisor pontual NOVO com `local/tech-lead/iter35/b14/prompt-revisor.txt`
   (sonnet; snapshot `b14/pre-revisor.json` antes) → Handoff das 04/05 (retorno em `b14/retorno-executor.txt`) →
   `feature.py task marcar` DONE/PASS das duas.
2. Portão do zero: `bash local/tech-lead/iter35/11/rodar-portao.sh` (background; vigia `11/vigia.sh` com
   `vigia.estado` zerado) + conferência D-106 (`11/conferencia-apart.sh`) → QA (ciclo 7) → REVIEW (ciclo 6) → pacote
   de aceite ao founder → `/fechar-feature iter35`.
3. Depois da iter35, pela fila do WORKFLOW: iter32 (guard, B-106 P0) e, se o `ac.py overlap` provar disjunção e o
   founder aprovar, a B-136 fase A em paralelo; a B-135 depois das duas.

## Estado do ambiente
- Fora do commit do save (trabalho da iter35, de sessões anteriores): `campanhas/iter27/oraculo/test_iter27.py` e
  `campanhas/iter31/oraculo/test_iter31.py` com as mudanças oficiais da D-107 aplicadas + os 4 arquivos
  `mudanca-oficial/` (patch e PORQUE) não rastreados; entram num commit de campanhas, não aqui.
- `local/work/iter35/` (cópia com a correção do item 14), `local/portao-iter35/` (portão incompleto),
  `local/tech-lead/iter35/` (b14/ = esta reabertura). Cópias antigas
  `local/work/iter27..iter34/` descartáveis pelo founder.
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- FEATURE/TASKS/HISTORICO iter35 · DECISIONS D-102..D-110 · BACKLOG B-133..B-136 · custo em logs/custo.jsonl
