<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: 97dae2c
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
- Autorizado e feito (2026-12-29): iter32 aceita ("sim", D-114), fechada, commitada (`2de1e4f`) e instalada (0.22.0).
  A autorização de execução autônoma terminou com a feature.
- NÃO autorizado: abrir a próxima feature sem o founder escolher; `push`; commitar `dist/` sem pedido explícito (D-111);
  reordenar o BACKLOG.
- Aguardando decisão: (1) commitar o pacote 0.22.0 em `dist/`; (2) confirmar a próxima frente (fila: B-136 fase A).

## Onde paramos
- IDLE. iter32 entregue: 9/9, oráculo 589/589, 0 das 57 formas passa (50 antes), portão VERDE, campanha GO (frase conferida).
- Pacote 0.22.0 gerado, validado e instalado nesta máquina; `dist/` alterado e fora do commit.

## Próximos passos
1. Com o ok do founder: commit só de `dist/` (precedente: `da484e3`).
2. Com a escolha do founder: `/criar-feature` da próxima frente. A B-136 fase A tem portão de valor na D-109 (20% menos
   chamadas em duas tarefas da cobaia .NET).
3. Push é do founder.

## Estado do ambiente
- `local/work/iter32*`, `local/portao-iter32/`, `local/tech-lead/iter32/` e `local/fechar-iter32/` são descartáveis pelo
  founder. Ferramentas reaproveitáveis: `local/tech-lead/{regua_paralela,oraculo_paralelo}.py` (já isolam `CS_FABRICA_DIR`, B-147).
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- archive/iter32 · DECISIONS D-112 a D-114 · BACKLOG B-136 (próxima da fila), B-137, B-139 a B-148 (vizinhos do guard)
