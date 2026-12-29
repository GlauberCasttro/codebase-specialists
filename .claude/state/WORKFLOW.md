# WORKFLOW — codebase-specialists

<!-- features:inicio (gerado por .claude/tools/feature.py; não edite à mão) -->
**Estado:** IN_PROGRESS
**Features ativas:** iter32 (criar-feature)
**Última entrega:** iter35 (2026-12-28T21:42:20-0300) — .claude/state/archive/iter35/iter35.md
<!-- features:fim -->

Feature = campanha no motor embutido, em `campanhas/<feature>/` (oráculo versionado; `.auto-correcao/` local).
O estado mecânico é do `feature.py status` e do `ac.py status`; aqui fica o porquê e a ordem.
Atualizado em 2026-12-27.

## Sequência de features

- [x] iter18 — 0.10.0 · `5e8f6b2` · iter20 — 0.10.1 · `97a1718` · iter19 — 0.11.0 · `c2b74ae` · iter21 — 0.12.0 ·
  `7fdb431` · iter22 — 0.12.1 · `da30e17`
- [x] iter24 — 0.12.2: hotfix de segurança do guard (B-44..B-47 parcial) · `b757d1f` · instalado nesta máquina
- [x] iter23 — 0.13.0: fluxo da árvore sem beco sem saída (D1–D6 da cobaia .NET) · `933012d` (+ `1d3d78d` oráculo iter10)
- [x] iter25 — 0.13.1: status canônico no arquivo do item (B-64) · `633a307` (+ `bac0e0f` oráculo iter23)
- [x] iter26 — 0.14.0: modelo de itens canônico, telemetria por tentativa, tokens no guard, B-49, B-67 · `8401adc`
  (+ oráculos `244006a`, `d12e026`, `58ebdc9`, `e920288`)
- [x] iter27 — 0.15.0: CLI e motor inteiros em inglês (B-72 + B-68 + B-71) · `362f3c7` (+ oráculos `eb78812`,
  `92bf0fc`, `f54dcc9`, `f5b2e51`) · instalado nesta máquina
- [x] iter28 — 0.16.0: ciclo de vida de story/feature/épico no modo árvore (B-79 + B-83) · `53a1034` (+ `bfa17b8`
  oráculo iter26) · instalado nesta máquina
- [x] iter29 — 0.17.0: sessão e lições sem perda no modo árvore, consolidate da árvore, teste .NET de verdade no DoR
  (B-50 + B-81(a) + B-48) · `6ebc4d7` (+ `c533786` oráculo iter28) · instalado nesta máquina (2026-11-24)
- [x] iter30 — 0.18.0: guard fecha as portas de config do git e o falso "fora do projeto" sob symlink (B-54 + B-53) ·
  `4a69380` (+ `30ae743` oráculo iter29) · NÃO instalado (founder: `/install` só depois da iter31)
- [x] iter31 — 0.19.0: harness do alvo em português e `.swarm/` em zonas (D-64..D-70, D-73, D-74) · `24fdea5`
  (+ `d6e0a49` oráculos iter10..iter30) · instalado nesta máquina
- [x] iter33 — 0.19.1: histórico das sondas sem lixo de outra ferramenta (B-111) · `c438bc0`
- [x] iter34 — 0.20.0: o pacote fecha o próprio ciclo sem furar o guard (B-113, B-115, B-116, B-118..B-122) · `3e1bb26`
  (+ `d13f971` dist 0.20.0)
- [x] iter35 — 0.21.0: árvore canônica do harness no alvo, o rastro da fábrica sai do repositório (B-112, B-123,
  B-130; D-92, D-99..D-108, D-110) · `916904b` (+ `da484e3` dist 0.21.0) · instalado nesta máquina
- [ ] 1. iter32 — 0.22.0: o guard recusa o que não entende (B-106 P0, B-104, B-107, B-108, B-109; D-72, D-77, D-112) ·
  ABERTA 2026-12-28, 7/9 em 2026-12-29 (faltam QA e REVIEW fecharem com o portão); P0 bloqueia entrega, por isso vem antes de qualquer feature nova
- [ ] 2. B-136 fase A — consulta de impacto `cs-grafo` sobre o `grafo.json5` (portão de valor D-109) · depende da
  iter35, que leva o grafo para `projeto/conhecimento/`; escopo provável (`engine/grafo.py`, `brief.py`, `install.py`,
  `emit/render.py`, `templates/bin/`) fora do guard: candidata a abrir EM PARALELO à iter32 (2ª vaga) se o
  `ac.py overlap` provar escopos disjuntos e o founder aprovar a abertura paralela
- [ ] 3. B-135 — trava universal de escrita (P1) · colide com a iter32 no motor e com a B-136 no `install.py`: só
  depois das duas
- [ ] 4. depois: harness do fechamento (B-93 + B-17 + B-92 + B-96, B-105, B-128); B-127 (kill-switch só em terminal
  humano); lixo/estado do alvo (B-80, B-76, B-81(b)); B-114, B-117; task melhor; métricas.

## Últimas entregas

| commit | data | o quê |
|---|---|---|
| `916904b` | 2026-12-28 21:42 | 0.21.0: árvore canônica do harness no alvo (iter35); `da484e3` dist 0.21.0 |
| `3e1bb26` | 2026-12-10 21:39 | 0.20.0: o pacote fecha o próprio ciclo sem furar o guard (iter34); `d13f971` dist 0.20.0 |
| `c438bc0` | 2026-12-09 23:02 | 0.19.1: histórico das sondas sem lixo de outra ferramenta (iter33) |
| `24fdea5` | 2026-12-07 15:45 | 0.19.0: harness gerado em português e organizado por zonas, com upgrade (iter31); `d6e0a49` oráculos |
| `4a69380` | 2026-11-26 | 0.18.0: guard fecha portas de config do git e falso "fora do projeto" sob symlink (iter30); `30ae743` oráculo iter29 |
| `6ebc4d7` | 2026-11-19 20:15 | 0.17.0: sessão e lições sem perda no modo árvore, teste .NET no DoR (iter29); `c533786` oráculo iter28 |
| `53a1034` | 2026-10-29 22:56 | 0.16.0: ciclo de vida de story/feature/épico no modo árvore (iter28); `bfa17b8` oráculo iter26 |
| `362f3c7` | 2026-10-27 20:18 | 0.15.0: CLI e motor inteiros em inglês (iter27); oráculos iter10/19/25/26 em commits à parte |
| `8401adc` | 2026-10-19 | 0.14.0: modelo de itens canônico (iter26); oráculos iter10/13/19/23 em commits à parte |
| `633a307` | 2026-10-17 | 0.13.1: status canônico no arquivo do item (iter25); `bac0e0f` oráculo iter23 |
| `933012d` | 2026-10-14 20:02 | 0.13.0: fluxo da árvore sem beco sem saída (iter23); `1d3d78d` oráculo iter10 |
| `b757d1f` | 2026-10-13 19:03 | 0.12.2: guard sem portas laterais (iter24) |
| `da30e17` | 2026-10-12 16:58 | 0.12.1: cs-state show liberado no guard e varredura subcomandos x guard (iter22) |
| `7fdb431` | 2026-10-12 14:28 | 0.12.0: memória dos agentes que não esquece (iter21) |
| `c2b74ae` | 2026-10-11 21:04 | 0.11.0: estado legível em JSON, chaves em inglês, cs-state show (iter19) |
| `97a1718` | 2026-10-07 10:57 | 0.10.1: pre-commit aceita o resultado do próprio upgrade (B-13, iter20) |
| `b2498c5` | 2026-10-06 22:51 | harness: frente vira feature (criar-feature, fechar-feature, feature.py) |
| `5e8f6b2` | 2026-10-06 22:02 | 0.10.0: correções de uso real na segunda cobaia .NET (iter18) |
| `2ad9e03` | 2026-10-06 21:25 | harness: harness de desenvolvimento completo (harness-dev) |
| `4dd7cf2` | 2026-10-06 | harness: /install instala o pacote dist validado (iter17) |

Tabela completa por campanha: `campanhas/README.md`.
