# Frente "português e harness organizado" (B-100 + B-99 + B-98) — documentação de base

Prioridade máxima depois da iter30 (D-66). Decisões de base: D-65 (nomes em português, verbo + objeto, sem subpasta),
D-66 (árvore em zonas, `bin/`→`motor/comandos/`, mapa único, oráculos por mudança oficial, duas fases).

| Documento | Para quê |
|---|---|
| [00-ARVORE-DO-ALVO.md](00-ARVORE-DO-ALVO.md) | **a árvore arquitetural do alvo depois da frente** (D-66 + D-67) — a referência de tudo |
| [01-MAPA-DE-RENOMEACAO.md](01-MAPA-DE-RENOMEACAO.md) | antigo → novo: skills, binários, subcomandos, atalhos make, arquivos emitidos, pastas |
| [02-PONTOS-CRITICOS.md](02-PONTOS-CRITICOS.md) | onde um esquecimento abre porta no guard ou quebra o alvo (vira CA) |
| [03-INVENTARIO-POR-CAMADA.md](03-INVENTARIO-POR-CAMADA.md) | o que muda em cada camada, com `arquivo:linha` e contagens |
| [04-ORACULOS-E-TESTES.md](04-ORACULOS-E-TESTES.md) | quais oráculos quebram em cada fase e o que travam |
| [05-DECISOES-PENDENTES.md](05-DECISOES-PENDENTES.md) | 14 decisões do founder, com recomendação |
| [06-PLANO-DE-EXECUCAO.md](06-PLANO-DE-EXECUCAO.md) | proposta de tasks e ordem para a E4 |
| `dados/` | dados brutos: itens do emit (143), testes por arquivo (114), universo mecânico (454 arquivos) |

## Como foi produzido (2026-11-24)
- 6 exploradores em paralelo (somente leitura, sonnet), fatias disjuntas: motor, instalador, emissor+templates,
  demais scripts, docs, testes+oráculos. O 6º (instalador) foi despachado depois que a consolidação achou o buraco
  entre as fatias.
- Universo de referência montado por script (454 arquivos) para conferir cobertura.
- Âncoras conferidas mecanicamente contra o arquivo real: **60 de 61 batem** (1 número de linha deslocado num item
  válido: o gate de install do `cs.py` está na linha 157, não 232).
- Lacunas fechadas na consolidação: `evals/harness_scenarios.json`, `references/stages.json5`.

## Limites
- Contagens são por regex: palavras comuns (`board`, `move`, `reviewer`) inflam os números de nomes.
- Nenhuma suíte foi rodada nesta etapa (é inventário, não medição de comportamento); a classificação de 80+ testes do
  produto é heurística por script (os oráculos do portão foram conferidos à mão pelo explorador).
- Os relatórios completos de 4 exploradores (motor, instalador, scripts, docs) estão resumidos aqui; os itens
  integrais estão no histórico desta sessão.

## Uso
Este material alimenta a E1/E2 do `/criar-feature` (a E2 cita esta pasta em vez de re-medir) e o mapa da seção 01
vira o arquivo de dados que o script de troca e as mudanças oficiais consomem.
