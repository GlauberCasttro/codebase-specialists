# 00 — Árvore arquitetural do alvo (depois da iter31)

Árvore aprovada pelo founder em 2026-11-24 (D-66), com os ajustes das decisões D-67 (pastas que a árvore não nomeava,
`INDICE.md` em `trabalho/`) e `bin/` → `motor/comandos/` (D-66 item 5). É o alvo de referência dos CA-09..CA-16 da iter31.

```
meu-projeto/
│
├── AGENTS.md                      ← único da raiz junto com o CLAUDE.md: curto, aponta para .swarm/LEIA-ME.md
├── CLAUDE.md                      ← idem (bloco gerado entre marcadores; o resto é do time)
├── Makefile                       ← SÓ com `cs.py harness install --makefile` (opt-in): `include .swarm/motor/atalhos.mk`
│
├── src/  tests/  …                ← PRODUTO LIMPO: nenhum arquivo do harness aqui dentro
│
├── .swarm/                        ← TUDO do codebase-specialists
│   ├── LEIA-ME.md                 ← mapa da pasta: o que é cada zona, o que é gerado, o que o time edita
│   ├── .gitignore                 ← interno: só o que a skill ignora de propósito (temporario/, copias/, índice da memória)
│   ├── .engine/                   ← runtime do motor (projeção, ledger do harness, trava) — não se edita
│   │
│   ├── motor/                     ← o que RODA (copiado da skill, versão fixada; protegido)
│   │   ├── harness/                 os 20 módulos .py (nomes de arquivo mantidos), machines.json5, routing.json5,
│   │   │   │                        config.json5, MANIFEST.json5, nomes.json5 (tabela de nomes pt↔en)
│   │   │   └── adaptadores/         só das plataformas em uso (cursor.md, copilot.md, codex.md)
│   │   ├── comandos/                INTERFACE ÚNICA de comandos (não é `bin/`: `[Bb]in/` do .gitignore .NET escondia)
│   │   │   ├── cs-estado            quadro: criar, fechar, mover, reabrir, proximo…        (era cs-state)
│   │   │   ├── cs-memoria           lições e busca na memória                               (era cs-mem)
│   │   │   ├── cs-sessao            salvar e carregar sessão                                (era cs-session)
│   │   │   ├── cs-rota              modelo recomendado por despacho                         (era cs-route)
│   │   │   ├── cs-autonomo          feature autônoma (atos humanos só no terminal)          (era cs-auto)
│   │   │   └── cs-pre-commit        trava do commit (alvo do .git/hooks/pre-commit)         (era cs-precommit)
│   │   └── atalhos.mk               alvos do make com os nomes das skills                   (era specialists.mk na raiz)
│   │
│   ├── projeto/                   ← o que o scan SABE do código (muda quando o código muda)
│   │   ├── fatos/                   regras, glossário, regras de negócio, stack, operações  (era facts/)
│   │   ├── conhecimento/            árvore, dependências, colisão, invariantes              (era knowledge/)
│   │   ├── contexto/                um .md por pasta do produto                             (era src/**/AGENTS.md)
│   │   │   └── territorios/         território por agente                                   (era territories/)
│   │   ├── aprovacoes/              registros HUMANOS, protegidos: aprovações, aprovações do time, aceite
│   │   ├── time.json5               roster de agentes                                       (era team.json5)
│   │   └── execucao.json5           execução da skill, versão, plataformas em uso           (era run.json5)
│   │
│   ├── trabalho/                  ← o que MUDA no dia a dia (só pelo cs-estado / cs-memoria / cs-sessao)
│   │   ├── estado/  backlog/  arquivo/   itens da árvore (o id de zona no dado continua state/backlog/archive)
│   │   ├── memoria/                 lições, episódios, promoções, rastro de busca, índice  (era memory/ + state/memory/)
│   │   ├── sessao/                  carimbos de sessão                                      (era session/ + state/sessoes/)
│   │   ├── temporario/              rascunhos de subagentes (ignorado pelo .gitignore interno; era tmp/)
│   │   ├── copias/                  cópias de segurança do install/upgrade (ignorado; era backups/)
│   │   ├── INDICE.md                índice gerado da árvore                                 (era INDEX.md)
│   │   └── eventos.jsonl            log de eventos, nunca reescrito                         (era events.jsonl)
│   │
│   ├── regeneracao/               ← só a skill relê ao rodar scan/upgrade/emit (o time não mexe)
│   │   ├── manifesto-emit.json5     o que o emit escreveu (e apaga ao renomear)            (era emit/manifest.json5)
│   │   ├── inventario.json5  grafo.json5                                                    (eram facts/inventory|graph)
│   │   ├── roteiros/                procedimentos por agente                                (era playbooks/)
│   │   └── sondas/  painel/  cartoes/  etapas/  evidencias/  entrevista.jsonl  …           (probes/, panel/, cards/…)
│   │
│   ├── docs/                      ← leitura humana
│   │   └── brief-schema.json5       (hoje citado mas ausente no alvo)
│   │
│   └── fonte/                     ← agentes, skills e regras escritos UMA vez
│       ├── agentes/  skills/  regras/   → o emit gera as pastas das plataformas a partir daqui
│
└── .claude/                       ← SÓ as plataformas que o time usa (Cursor, Copilot, Codex: só se escolhidas)
    ├── settings.json              ← hooks do guard (nome e lugar exigidos pela ferramenta)
    ├── hooks/cs-guarda.sh                                                                   (era cs-guard.sh)
    ├── orquestrador.md                                                                      (era orchestrator.md)
    ├── agents/   dev-<área>.md  qa.md  revisor.md                                          (era reviewer.md)
    ├── rules/    uma regra por agente (prefixo cs-)
    └── skills/                    ← SEM subpasta (D-65); geradas de .swarm/fonte/skills/
        │  sessão e memória
        ├── salvar-sessao/  carregar-sessao/  registrar-licao/
        │  quadro de trabalho
        ├── quadro-de-trabalho/
        ├── criar-epico/  criar-feature/  criar-sprint/  criar-historia/  criar-tarefa/
        ├── fechar-epico/ fechar-feature/ fechar-sprint/ fechar-historia/ fechar-tarefa/
        ├── planejar-sprint/  mover-item-do-quadro/  reabrir-item/  pausar-feature/
        │  feature autônoma (atos humanos — aprovar, emendar, resolver, parar, abortar — só no terminal)
        ├── iniciar-feature-autonoma/  status-feature-autonoma/
        ├── planejar-feature-autonoma/ avancar-feature-autonoma/
        ├── relatorio-feature-autonoma/
        │  por agente
        └── seguir-roteiros-do-<agente>/
```

## Regras da árvore
- Nenhuma pasta do harness tem nome que costuma estar no `.gitignore` (`bin`, `obj`, `build`, `dist`, `out`, `target`,
  `tmp`, `cache`, `logs`, `env`, `venv`); install e upgrade recusam (exit 3) se o `.gitignore` do projeto casar algo da
  `.swarm/` — o `.gitignore` interno é isento.
- Ficam em inglês só os nomes que a ferramenta exige: `.claude/`, `settings.json`, `agents/`, `skills/`, `rules/`,
  `hooks/`, `SKILL.md`; e os dados gravados (chaves JSON, status, tipos, ids de zona).
- `.swarm/instance.json` não existe nesta árvore: é o sinal do OUTRO harness (v8), usado só na detecção.

## Antes × depois (alvo de referência, só Claude Code)
| | Hoje | Depois |
|---|---|---|
| Arquivos do harness na raiz | 4 (`AGENTS.md`, `CLAUDE.md`, `Makefile`, `specialists.mk`) | 2 (+ `Makefile` só por opt-in) |
| Arquivos do harness dentro do produto | 3 (`src/**/AGENTS.md`) | 0 |
| Pastas de plataforma | 5 (129 arquivos com as 4) | só as em uso (`.claude/`) |
| Skills | 29 em inglês, 5 quebradas | 25 em português: ações com verbo + objeto, consultas só com o substantivo |
| Onde o time edita agentes e skills | repetido por plataforma | `.swarm/fonte/`, uma vez |
