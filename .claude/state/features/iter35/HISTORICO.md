# HISTORICO — feature iter35

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-12-10T21:39:15-0300 — Abertura da feature iter35
- campanha: campanhas/iter35 (ac.py init; escopo: scripts/cslib/*.py, scripts/harness/engine/nomes.json5, scripts/harness/install.py, scripts/harness/replace.py, scripts/memory/*.py, scripts/emit/*.py, scripts/upgrade/*.py, scripts/probes/*.py, scripts/panel/*.py, scripts/stage/*.py, scripts/team/*.py, scripts/team/_shared_tmp/*.py, scripts/facts/*.py, scripts/interview/*.py, scripts/sanitize/*.py, scripts/verify/*.py, scripts/scan/*.py, scripts/harness/engine/hcore.py, scripts/cs.py, scripts/*/tests/*.py, docs/*.md, docs/fases/*.md, docs/exemplos/*.md, references/*.md, references/migrations.json5, references/prompts.json5, references/stages.json5, SKILL.md, MODO-DE-USO.md, README.md, VERSION)
- tasks: 12 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    ## Inventário
    - Mapa único das zonas: `scripts/harness/engine/nomes.json5:169-210` (`pastas`, 39 entradas) + `pastas_fixas`
      (`.engine`, `instance.json`) + duas zonas fora do mapa no emit: `fonte/` (`scripts/emit/platforms.py:22`) e
      `projeto/contexto/` (`scripts/emit/platforms.py:24`). Mais o `LEIA-ME.md` da `.swarm` (`scripts/harness/install.py:107`).
    - Zonas do mapa FORA da árvore canônica (D-92): 20 — `regeneracao/{inventario,grafo,manifesto-emit,roteiros,sondas,
      painel,cartoes,etapas,evidencias,entrevista.jsonl,team-derivation,team-validation,spotcheck.jsonl,ledger.jsonl,
      report.md}` (15), `trabalho/temporario`, `trabalho/copias`, `docs/brief-schema.json5`, `projeto/contexto/territorios`,
      `instance.json`; mais `fonte/`, `sanitize.json5` e `LEIA-ME.md`.
    - Citações por zona (literal entre aspas, `.py/.sh/.mk` fora de `tests/`; `local/criar-iter35/medir.py`): sondas 75
      (probes 50), painel 26, etapas 25 (stage 20), temporario 21, roteiros 18, copias 16, cartoes 15, territorios 9,
      entrevista 5, inventario 4, grafo 2, manifesto-emit 3, team-derivation 3, team-validation 2, ledger 2, spotcheck 1,
      report 1, brief-schema 1, fonte 1 (+ 6 usos de `FONTE_DIR`), sanitize 1.
    - Resolvedor: 191 chamadas a `swarm_path/zpath/zp/pasta_pt/zonas.pasta` em 29 arquivos (upgrade/core.py 51,
      engine/tree.py 26, memory/mem.py 20, engine/hcore.py 19); 66 chamadas a `sp_path` nos estágios da fábrica.
    
    ## Classificação
    - Runtime (o motor no alvo LÊ — fica): `motor/`, `.engine/`, `projeto/{time,fatos,conhecimento,aprovacoes,execucao}`,
      `trabalho/{backlog,estado,arquivo,eventos,memoria,sessao,INDICE}` — a árvore D-92.
    - Runtime fora da árvore (decisão na E3): 4 — `regeneracao/{inventario,grafo}` (lidos pelo `mem.py`, que é instalado
      no motor), `docs/brief-schema.json5` (escrito pelo install, citado pelo motor), `trabalho/copias` (backups do
      install/replace/settings).
    - Só da fábrica (scan/entrevista/derivação/sondas/painel/emit/upgrade — sai do alvo): 16 — os outros 13 de
      `regeneracao/`, `trabalho/temporario`, `sanitize.json5`, `fonte/`.
    - Plataforma nativa (fica quando a plataforma foi escolhida): 1 — `projeto/contexto/<pasta>.md` (só Codex).
    - Não é desta skill: 2 — `instance.json` (placa do v8, só detectada) e `projeto/contexto/territorios` (zona sem
      escritor: só o `dirname` é usado). Mais `LEIA-ME.md` (decisão na E3). Soma: 4 + 16 + 1 + 2 = 23 fora da árvore,
      + LEIA-ME.
    
    ## Exclusões
    - Não medido: o tamanho por zona num alvo real (uso o número do par no alvo .NET: `.swarm` 12,9 MB → 3,9 MB, com
      `cs-estado validar --strict`, o quadro e `cs-memoria buscar` verdes); leituras indiretas por subprocesso; o texto das
      docs (`docs/`, `references/`) que descreve as zonas — conta como consequência, não como leitor.
    - Fora: `.claude/agent-memory/` e as pastas das outras plataformas (`.cursor/`, `.github/`, `.codex/`, `.agents/`);
      o motor do harness de desenvolvimento (`.claude/tools/`); a iter34 (guard/gates/pacote/sessão).
    
    ## Achados
    - F1 — `scripts/cslib/paths.py:146-157` — a escrita da fábrica é travada em `<alvo>/.swarm/**`
      (`ensure_inside_specialists`): um workspace fora do alvo exige abrir essa trava só para ele, nunca para "qualquer
      caminho".
    - F2 — `scripts/cslib/zonas.py:62-65` — `swarm_path` sempre junta `<alvo>/.swarm/<zona>`: as 66 chamadas de `sp_path`
      e as 191 do resolvedor seguem o mapa; mudar o DESTINO das zonas da fábrica num ponto só cobre a maior parte dos
      escritores sem tocar cada estágio.
    - F3 — `scripts/memory/mem.py:64-75` (`fact_files`) — o runtime de memória lê `regeneracao/{inventario,grafo}` como
      camadas de fatos: tirá-los do alvo sem levá-los para `projeto/conhecimento/` (ou `projeto/fatos/`) empobrece o
      `cs-memoria buscar`.
    - F4 — `scripts/harness/install.py:47,278-285` — o install escreve `docs/brief-schema.json5` no alvo ("citado pelo
      motor"); `docs/` não está na árvore D-92 — o lugar natural é `motor/harness/` (dado do motor, como `nomes.json5`).
    - F5 — `scripts/harness/install.py:418-423` e `scripts/harness/replace.py:31` — backups do runtime (settings.json, harness
      anterior) vão para `trabalho/copias`, fora da árvore; o upgrade também (`scripts/upgrade/core.py`, 6 citações).
    - F6 — `scripts/emit/platforms.py:20-22,125-157` — o emit escreve `fonte/{agentes,skills,regras}` como "fonte única"
      (D-66) e `scripts/emit/validate.py:433` valida a camada; nenhuma plataforma lê `fonte/` (B-112).
    - F7 — `scripts/harness/install.py:618-627` — a lista do que é "desta skill" no alvo cita `emit/manifest`, inventário,
      grafo, `roteiros/dev.md`, `ledger.jsonl` e `fonte/*`: precisa seguir a árvore nova, senão o install/selftest acusa
      ou recria.
    - F8 — `scripts/harness/install.py:107-125` — o `LEIA-ME.md` documenta `regeneracao/`, `docs/`, `fonte/` e
      `temporario/`/`copias/` como zonas do alvo: muda junto.
    - F9 (DESCARTADO por medição) — suspeita de que o selftest do runtime lê `regeneracao/etapas`:
      `scripts/harness/engine/selftest.py:204-226` lê só `projeto/execucao.json5` (`run.json5`); o "stages" é chave dentro dele.
    - F10 — `scripts/emit/platforms.py:515-541` — `projeto/contexto/<pasta>.md` é artefato do Codex (apontado nos
      cartões `.codex/agents/*.toml`): fica fora da árvore D-92 só quando o Codex não foi escolhido.
    
    ## Enforcement existente
    - Teste que trava `fonte/`: `TestFonteUnica` em `scripts/emit/tests/test_iter31_emit_zonas.py` (6 testes; D-66).
    - Testes do produto que citam as zonas que saem: `regeneracao/` 19 arquivos, `trabalho/temporario` 15,
      `trabalho/copias` 5, `fonte/` 2, `docs/brief-schema` 2.
    - Oráculos de campanhas antigas que citam essas zonas (rodados no portão só quando passados): iter10 (2), iter11 (18),
      iter15 (1), iter16 (17), iter19 (7), iter21 (1), iter27 (1), iter31 (5), iter33 (13) — mudam só por mudança oficial.
    - Nenhum teste prova hoje que install/upgrade deixam SÓ a árvore canônica no alvo, nem que o upgrade não recria o que
      o dono apagou.

## [NOTA] 01-TASK-ORACULO — 2026-12-14T21:45:04-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 01-TASK-ORACULO — 2026-12-14T22:19:37-0300
- status: DONE · gate: PASS
- oráculo congelado 5d1fd2adfc0a; base 27 FAIL/0 ERROR nos 2 Pythons
