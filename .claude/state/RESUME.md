<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: ea1789b
PRODUTO: d142b83f78527e779c72b60175561061c86f3767
ESTADO: 793f3c63a261566c89a40028d7697854ebf5d434
GATE: —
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
- Autorizado (2026-12-29, "sim"): commit do pacote 0.22.0 em `dist/` (feito), registro do B-149 (feito) e a B-136 como
  próxima frente: criação da iter36 pelo `/criar-feature`, etapa por etapa.
- NÃO autorizado: pular o "ok" de cada etapa E1–E5; escrever na cobaia .NET ou rodar a medição da D-109 nela sem o founder
  confirmar o repositório, as duas tarefas e o custo (D-09); `push`; reordenar o BACKLOG.
- Aguardando decisão: a etapa pendente da criação da iter36 (`python3 .claude/tools/feature.py status`).

## Onde paramos
- iter32 entregue (0.22.0, `2de1e4f`), instalada, pacote commitado. IDLE, com a criação da iter36 (consulta de impacto) em curso.

## Próximos passos
1. Retomar a criação: `python3 .claude/tools/feature.py status --brief`; propostas em `local/criar-iter36/`.
2. Push é do founder.

## Estado do ambiente
- `local/work/iter32*`, `local/portao-iter32/`, `local/tech-lead/iter32/` e `local/fechar-iter32/` são descartáveis pelo
  founder. Ferramentas reaproveitáveis: `local/tech-lead/{regua_paralela,oraculo_paralelo}.py` (já isolam `CS_FABRICA_DIR`, B-147).
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- archive/iter32 · DECISIONS D-112 a D-114 · BACKLOG B-136 (próxima da fila), B-137, B-139 a B-148 (vizinhos do guard)
