<!-- resume-stamp
FEATURES: iter35
BRANCH: release/desenv-mac
HEAD: c6a0f1e
PRODUTO: 915c8868e48fdbaa2db9ccafa650c36113b082bb
ESTADO: 762f14db9ca66263eae94a06e1e71243d42da489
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
- Autorizado: executar a iter35 (B-123 + B-112 + B-130, D-92/D-99/D-101) no modo AUTÔNOMO ("sim nos dois,
  autônomo", D-102), com as ampliações D-103..D-108, parando só nos gates humanos. Nesta sessão (2026-12-27): a ideia
  do grafo de código virou o B-136 (P1), com a análise de encaixe; portão de valor da fase A decidido pelo founder:
  "20% menos chamadas, repetido em duas tarefas" (D-109).
- NÃO autorizado: abrir a feature do B-136 antes do fechamento da iter35 (pré-requisito e colisão de escopo) ou
  implementar qualquer peça dele (`cs-grafo`, SQLite, seção no brief) por fora de feature; ampliar o CA-07 além da
  fábrica (D-108: o resto é B-135); commitar `dist/`; publicar o pacote; `push`; commit de produto fora do
  /fechar-feature; rodar a aprovação humana pelo founder.
- Aguardando decisão: — (o próximo gate humano é a conferência do founder no /fechar-feature da iter35).

## Onde paramos
- iter35 9/13: review ciclo 4 CHANGES_REQUESTED (14:31) — CA-04 FAIL: comando da skill nova rodado ANTES do upgrade
  grava na fábrica e o upgrade dá conflito (ledger). Reabertas 02 (detector em `zonas.py`; mensagem da trava com `~`)
  e 04 (porteiro em `cs.py`); 11 QA a refazer depois delas; 12 REVIEW em aberto.
- Último portão VERDE nos 2 Pythons (`local/portao-iter35/portao.out`), anterior às reaberturas: refazer.

## Próximos passos
1. `/tech-lead iter35 --modo autonomo`: `python3 .claude/tools/tech_lead.py proxima --json` → corrigir 02 e 04 na
   cópia `local/work/iter35/`, revisor isolado, régua seletiva.
2. Portão de novo (`bash .claude/tools/portao.sh iter35 ... --lista local/portao-iter35.lista`, background) → 11 QA
   → 12 REVIEW (ciclo 5) → `/fechar-feature iter35`.
3. Depois da iter35: abrir a B-136 fase A (ou a B-135, conforme `ac.py overlap`) por `/criar-feature`.

## Estado do ambiente
- Fora do commit do save (trabalho da iter35, de sessões anteriores): `campanhas/iter27/oraculo/test_iter27.py` e
  `campanhas/iter31/oraculo/test_iter31.py` com as mudanças oficiais da D-107 aplicadas + os 4 arquivos
  `mudanca-oficial/` (patch e PORQUE) não rastreados; entram num commit de campanhas, não aqui.
- `local/work/iter35/` (cópia de trabalho), `local/portao-iter35/`, `local/tech-lead/iter35/`. Cópias antigas
  `local/work/iter27..iter34/` descartáveis pelo founder.
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- FEATURE/TASKS/HISTORICO iter35 · DECISIONS D-102..D-109 · BACKLOG B-133..B-136 · custo em logs/custo.jsonl
