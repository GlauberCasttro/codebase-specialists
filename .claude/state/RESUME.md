<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: d4ce344
PRODUTO: eab74d42c636e2adf9cfbeed7c18255a18836a29
ESTADO: 1385232e678cb4e3b894fd58122fdd73a79ccc0a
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
- Autorizado (2026-12-30): encerrar a iter36 com commit local do estado (feito) e corrigir o mapa C# (B-150), meta de 100% das
  ligações corretas (D-115).
- NÃO autorizado: pular o "ok" de cada etapa E1–E5; escrever na cobaia .NET original; nova rodada de agentes sem o founder
  confirmar o custo (D-09); construir o `cs-grafo`; `push`.
- Aguardando decisão: as etapas da criação do B-150.

## Onde paramos
- iter32 entregue (0.22.0, `2de1e4f`) e instalada. iter36 encerrada na criação, não entregue: não passou na D-109 (archive/iter36).
- Próxima frente: B-150. Hoje o mapa C# tem 70% das ligações erradas e acha 72% das reais; o protótipo teve 4% e 89%.

## Próximos passos
1. Criar a feature do B-150 pelo `/criar-feature`. Protótipo, gabarito do compilador e comparador: `local/criar-iter36/`
   (`prototipo2/cs-grafo.py`, `verdade/`, `prototipo2/compara.py`).
2. Push é do founder.

## Estado do ambiente
- `local/work/iter32*`, `local/portao-iter32/`, `local/tech-lead/iter32/` e `local/fechar-iter32/` são descartáveis pelo
  founder. Ferramentas reaproveitáveis: `local/tech-lead/{regua_paralela,oraculo_paralelo}.py` (já isolam `CS_FABRICA_DIR`, B-147).
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- archive/iter32 · DECISIONS D-112 a D-114 · D-115 · archive/iter36 · BACKLOG B-150 (próxima), B-135, B-137, B-139 a B-149 (vizinhos do guard)

