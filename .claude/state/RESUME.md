<!-- resume-stamp
FEATURES: iter35
BRANCH: release/desenv-mac
HEAD: 6f5c4ac
PRODUTO: 915c8868e48fdbaa2db9ccafa650c36113b082bb
ESTADO: ab505ba8a17f7693fd0b03ca12010028c20f0aba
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
  autônomo", D-102, 2026-12-14): tasks 02..13 na cópia de trabalho, parando só nos gates humanos.
- NÃO autorizado: aplicar os 8 patches dos oráculos antigos antes do "ok" do founder; tocar `.claude/tools/portao.sh`
  sem o "sim" dele (fora dos Arquivos permitidos); commitar `dist/` ou os zips; publicar o pacote; `push`; commit de
  produto fora do /fechar-feature; mexer em `publicar_regras.py`/`package.sh` sem escalar; rodar o script de aprovação.
- Aguardando decisão: (1) o founder roda `sh local/aprovar-iter35.sh` com a senha (campanha em intake 0/3);
  (2) aprova as 8 mudanças oficiais (iter10, 15, 16, 19, 21, 27, 31, 33 — inclusive a inversão do ca10 da iter31,
  D-91) e deixa a iter11 sem patch (já falha no HEAD)? (3) inclui `.claude/tools/portao.sh` na task 13
  (`CS_FABRICA_DIR` num temporário em `local/portao-*`, para 16 oráculos não escreverem no HOME)?

## Onde paramos
- iter35 1/13: task 01 DONE — oráculo `campanhas/iter35/oraculo/` congelado (5d1fd2adfc0a, 44 testes; no HEAD
  27 falhas nos 2 Pythons, todas dos CA-01..09); patches dos oráculos antigos em `oraculo/mudanca-oficial/` de cada
  campanha (`git apply --check` rc=0 nos 8), não aplicados. `local/aprovar-iter35.sh` gerado.
- Linha de base na cópia `local/work/iter35/` (HEAD 027af0b): suítes do produto verdes nos 2 Pythons; harness 774 OK
  (skip 16) rodando sozinha — a 1 falha da rodada concorrente não reproduziu (B-131).

## Próximos passos
1. Com a aprovação: `python3 .claude/tools/ac/ac.py --work campanhas/iter35 check intake.3` exit 0; registrar a
   decisão das mudanças oficiais (D-103), `git apply` dos 8 patches, `campanha.py mudanca-oficial` em iter19, 21, 27,
   31 e 33; se "sim" ao portao.sh, ampliar task 13 + FEATURE + `ac.py set scope`.
2. `/tech-lead iter35 --modo autonomo`: `tech_lead.py proxima --json` deve dar 02 e 13 em paralelo; depois G1
   (03→04→05) e G2 (06→07→08), 09 → 10 → 11 QA → 12 REVIEW. Executor da 02: preservar o formato da lista `pastas` do
   `nomes.json5` (o oráculo da iter33 lê por regex).

## Estado do ambiente
- Worktree limpo e publicado (o founder fez o push; origin = HEAD). `dist/` 0.20.0 + zips commitados (d13f971);
  oráculo iter35 + patches/PORQUE dos oráculos antigos commitados como PROPOSTAS NÃO APLICADAS (17b981b) — patch
  recusado pelo founder sai num commit seguinte.
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132): HEAD e worktree iguais = nada mudou.
- `local/work/iter35/` (cópia de trabalho), `local/tech-lead/iter35/` (fichas, prompts, saídas da base),
  `local/aprovar-iter35.sh`. Cópias antigas `local/work/iter34/`, `local/portao-iter34/` descartáveis pelo founder.

## Ponteiros
- FEATURE/TASKS iter35 · `campanhas/iter35/oraculo/antigos/INVENTARIO.md` · DECISIONS D-99..D-102 ·
  BACKLOG B-130..B-132 · custo em logs/custo.jsonl
