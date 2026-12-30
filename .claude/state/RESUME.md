<!-- resume-stamp
FEATURES: iter37
BRANCH: release/desenv-mac
HEAD: ebdf19c
PRODUTO: eab74d42c636e2adf9cfbeed7c18255a18836a29
ESTADO: 00731e1bb48bc4e934db002169135bf2b4eb1930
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
- Autorizado (2026-12-30): iter37 aberta ("ok" em E1–E5) e correção liberada (o founder disse "rodei"; `intake.3` ok).
- NÃO autorizado: programa externo no produto; escrever nos projetos reais do founder; commit de produto antes do aceite; `push`.
- Aguardando: o founder escolher o modo (seguir direto ou parar a cada tarefa). Ainda não respondeu.

## Onde paramos
- iter37 (B-150) 2/9: oráculo congelado (132 testes) e motor comum (02) DONE/PASS, na cópia `local/work/iter37/`.
- C# hoje na cobaia: 716 de 991 certas e 1692 erradas; meta 0 erradas e pelo menos 970 (medir: `local/tech-lead/iter37/real.py`).

## Próximos passos
1. Com o modo escolhido: despachar 03, 04 e 05 em paralelo; prompts prontos em `local/tech-lead/iter37/<task>/prompt-executor.md`,
   snapshot da cópia e do projeto antes. Suítes e oráculo em paralelo: `local/tech-lead/iter37/suites.py`.
2. Depois: 06 → 07 → 08 (QA) → 09 (REVIEW) → aceite do founder.

## Estado do ambiente
- `local/work/iter32*`, `local/portao-iter32/`, `local/tech-lead/iter32/` e `local/fechar-iter32/` são descartáveis pelo
  founder. Ferramentas reaproveitáveis: `local/tech-lead/{regua_paralela,oraculo_paralelo}.py` (já isolam `CS_FABRICA_DIR`, B-147).
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- archive/iter32 · DECISIONS D-112 a D-114 · D-115 · archive/iter36 · BACKLOG B-150 (próxima), B-135, B-137, B-139 a B-149 (vizinhos do guard)

