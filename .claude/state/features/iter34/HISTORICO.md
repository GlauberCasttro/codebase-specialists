# HISTORICO — feature iter34

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-12-08T17:42:30-0300 — Abertura da feature iter34
- campanha: campanhas/iter34 (ac.py init; escopo: .claude/tools/package.sh, scripts/verify/gates.py, scripts/harness/engine/guard.py, scripts/harness/engine/attest.py, scripts/harness/engine/cmds.py, scripts/harness/engine/engine.py, scripts/harness/engine/bashscan.py, scripts/harness/engine/state.py, scripts/harness/engine/session.py, scripts/team/derive.py, scripts/harness/tests/test_iter34_*.py, scripts/team/tests/test_iter34_*.py)
- tasks: 9 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    Inventário (universo: os 8 itens da E1 — B-113, B-115, B-116, B-118, B-119, B-120, B-121, B-122 — no produto
    `scripts/`; harness de desenvolvimento fora):
    - B-113: `scripts/verify/gates.py` — 1 função `suite()` (:60) chamada por 9 gates (:153, :172–181: G9, G10×3, G11,
      G12, G14, G15, G16); `scripts/probes/antitemplate.py:18` usa `evals/reference/generic-cards`; `.claude/tools/package.sh:50`
      exclui `*/tests/*` e o pacote não leva `evals/` (`dist/codebase-specialists/evals` não existe).
    - B-116: `scripts/harness/engine/guard.py:470–490` (pre-agent: despacho sem id BRIEFED ⇒ bloqueio; só
      `readonly_agents` escapa).
    - B-118: `scripts/harness/engine/attest.py:30–45` (ATTESTABLE_PREFIXES/FILES; STATE_PREFIXES nunca atestáveis) e
      `guard.py:788–846` (`check_diff`); kill-switch `CS_GUARD_OFF` só em `guard.py:890` (PRE_MODES).
    - B-119: `scripts/harness/engine/cmds.py:274–303` (`--rapida`) × `guard.py:765` (`_accepted_still_open` procura item
      de árvore).
    - B-120: `scripts/harness/engine/engine.py:740–750` (fechamento de sessão exige review final só se a classe tem
      `final_review`).
    - B-121: `scripts/harness/engine/bashscan.py:30,34,567–576` (`restore` fora de GIT_READONLY/GIT_LEAD_OK ⇒ "tree").
    - B-122: `scripts/harness/engine/state.py:474` (orientação do fechar).
    - B-115: `scripts/team/derive.py:101–107` (`claim` só pega arquivos existentes), `:206` (architect), `:436`
      (território vazio ⇒ READ_TOOLS).
    
    Classificação: 8 de 8 itens com mecanismo localizado. Muda: gates.py, package.sh (é harness de dev — ver Exclusões),
    guard.py, attest.py, cmds.py e/ou tree, engine.py, bashscan.py, state.py, derive.py (9 arquivos). Não muda: o motor
    embutido `.claude/tools/ac/`, `scripts/probes/exam.py` e `generate.py` (iter33). Congelado: oráculos iter10..iter33.
    
    Exclusões: B-117, B-114 e B-123 ficaram fora por decisão da E1. Medido agora: B-123 toca `scripts/probes/exam.py:3–5`
    (caminho `.swarm/regeneracao/sondas/…`) e mais 9 módulos (`upgrade/core.py`, `probes/{existence,final,cli}.py`,
    `memory/mem.py`, `panel/{cli,core}.py`, `verify/cli.py`, `cslib/paths.py`) ⇒ colide com a iter33 e confirma a feature
    própria. B-114 não foi medido (fora). Não foi rodado nenhum alvo real: os mecanismos vêm do código + relato do par.
    
    Achados:
    - F1 (B-113): `scripts/verify/gates.py:60` roda `unittest discover -s tests` em `scripts/<pkg>/` da skill instalada;
      `.claude/tools/package.sh:50` tira todo `*/tests/*` ⇒ 9 gates sem suíte no alvo. Mecanismo confirmado.
    - F2 (B-113): `scripts/probes/antitemplate.py:18` aponta `evals/reference/generic-cards`, ausente do pacote ⇒ G3 sem
      controle. Confirmado.
    - F3 (B-116): `scripts/harness/engine/guard.py:487–490` exige id BRIEFED para todo `subagent_type` fora de
      `readonly_agents`; baseline/exame do validate não são tarefa do quadro ⇒ não há como briefar. Confirmado.
    - F4 (B-118): `scripts/harness/engine/attest.py:35` põe as zonas de estado (inclui `projeto/aprovacoes/`) em
      STATE_PREFIXES ⇒ nunca atestáveis; docs semeados (ex. `docs/adr/`) não estão em ATTESTABLE_PREFIXES (:31) ⇒ "FORA"
      no primeiro commit. `guard.py:890` honra `CS_GUARD_OFF` só nos PRE_MODES, não no `check-diff`. Confirmado.
    - F5 (B-119): `scripts/harness/engine/guard.py:770–774` devolve False sem item de árvore; o `--rapida`
      (`cmds.py:295`) não cria item ⇒ janela de commit nunca abre e o `fechar` não acha o item. Confirmado (o par
      reproduziu T-1 e T-2; o fluxo completo fecha).
    - F6 (B-120): `scripts/harness/engine/engine.py:746` só exige review final se a classe tem `final_review`.
      DESCARTE PARCIAL: na classe trivial/pequena, fechar sem review é o desenho; o defeito real é o `revisar` RECUSADO
      não deixar rastro nem alerta no relatório. A medir no oráculo pela classe da sessão do par.
    - F7 (B-121): `scripts/harness/engine/bashscan.py:34` — `restore` não está em GIT_LEAD_OK ⇒ `git_effect` (:576)
      devolve "tree" mesmo com `--staged` só. Confirmado.
    - F8 (B-122): `scripts/harness/engine/state.py:474` orienta `git add .swarm` "antes do commit", invertendo a ordem
      aceitar → commit → fechar que `guard.py:765` (U5) exige. Confirmado; é texto (P2).
    - F9 (B-115): `scripts/team/derive.py:102` reivindica só arquivos existentes; sem `docs/` o architect fica sem
      território e `derive.py:436` dá READ_TOOLS. Os testes não pegam (`synth.py:44` sempre cria `docs/adr/0001-money.md`).
    
    Enforcement existente: `scripts/harness/tests` (test_guards, test_machines, selftest) cobre o pre-agent e o
    check-diff, mas não o primeiro commit pós-init, o `--rapida` até o commit, nem `restore --staged`; nenhum teste roda
    o verify no PACOTE instalado (a régua roda da árvore do projeto, que tem tests/). Oráculos iter10..iter33 não tocam
    estes mecanismos (iter33 = sondas history). Após o portão da iter33 a régua precisa seguir verde.

## [PASS] 01-TASK-ORACULO — 2026-12-08T18:07:45-0300
- status: DONE · gate: PASS

## [PASS] 03-TASK-ARCHITECT-ADR — 2026-12-08T19:45:21-0300
- status: DONE · gate: PASS

## [PASS] 06-TASK-RAPIDA-ARVORE — 2026-12-08T19:47:59-0300
- status: DONE · gate: PASS

## [PASS] 07-TASK-SESSAO-ORIENTACAO — 2026-12-08T19:47:59-0300
- status: DONE · gate: PASS

## [PASS] 04-TASK-GUARD-VALIDATE-RESTORE — 2026-12-08T20:01:22-0300
- status: DONE · gate: PASS
