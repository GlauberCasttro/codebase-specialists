<!-- resume-stamp
FEATURES: iter35
BRANCH: release/desenv-mac
HEAD: 3e1bb26
PRODUTO: 3d45d064e0c305d42dc186211b401980bf898c48
ESTADO: 9cc20a254641eab5cdc2cf3a1afefc608b3350ed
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
- Autorizado: iter35 (B-123 + B-112, D-92) aberta com E5 "ok na E5" (D-99), 0/12 tasks; próximo é o oráculo
  (task 01) por agente separado. iter34 entregue e commitada (3e1bb26, 0.20.0, GO com frase conferida).
- NÃO autorizado: corrigir `.claude/tools/_comum.sh` (B-130) sem a decisão do founder; commitar `dist/` ou os zips
  (decisão do founder); publicar o pacote; `push`; commit de produto fora do /fechar-feature.
- Aguardando decisão: B-130 — incluir `_comum.sh` + 2 testes em test_harness_dev.py na iter35/task 10 (recomendado)
  ou feature própria.

## Onde paramos
- /install da 0.20.0: pacote gerado e validado, link aponta para `dist/codebase-specialists` (0.20.0, origem 3e1bb26);
  a conferência final (`instalar.sh --check`) reprova por B-130 — a skill instalada funciona.
- iter35 aberta, campanha em intake (0/9); iter29 segue como legado na decisão.

## Próximos passos
1. Founder decide B-130 (A: iter35/task 10 · B: feature própria).
2. `/tech-lead iter35` → task 01 ORACULO por agente separado → `oracle freeze` →
   `bash .claude/tools/script-aprovacao.sh iter35` (o founder roda no terminal dele).
3. Depois da correção do B-130: `bash .claude/tools/instalar.sh --check` exit 0.

## Estado do ambiente
- Fora do commit de estado: `dist/` (0.20.0) e `dist/codebase-specialists-0.19.1.zip`/`-0.20.0.zip` (founder decide);
  `campanhas/README.md` (linha da iter34 com sha e GO, ajustada depois do commit da feature — entra no próximo commit
  de feature).
- Cópia `local/work/iter34/` e `local/portao-iter34/` podem ser descartadas pelo founder; backup
  `local/regras-privadas.json5.bak-0.20.0`; log `local/install-0.20.0.log`.

## Ponteiros
- archive/iter34 · FEATURE iter35 · DECISIONS D-95..D-100 · BACKLOG B-126..B-130 · custo em logs/custo.jsonl
