# 12-TASK-REVIEW — Revisão isolada da feature

id: 12-TASK-REVIEW
feature: iter35
tipo: REVIEW
grupo: —
agente: revisor isolado (/revisor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: 11-TASK-QA (revisa o que passou no portão)
status: DONE
gate: PASS

## Goal
Revisar o diff contra os CAs, com foco em perda de informação (CA-03/CA-04) e na trava de escrita (CA-07). Parecer APPROVED ou CHANGES_REQUESTED. NÃO escrever código.

## Contexto
CA-01..CA-09; E2 F1–F10.

## Subtasks
1. Ler o diff e os Handoffs.
2. Tentar perder dado num upgrade e escrever fora da pasta da fábrica.
3. Emitir o parecer.

## Invariants
- Revisor sem escrita.

## Scope IN / OUT
IN: parecer. OUT: correção.

## Arquivos permitidos
- `.claude/state/features/iter35/TASKS/12-TASK-REVIEW.md`

## AC
- Parecer com achados classificados e provados.

## DoD
- Handoff com o parecer.

## Verificação
```bash
cd campanhas/iter35/oraculo && CS_SKILL_DIR=<cópia> python3 -m unittest test_iter35.TestCA04 test_iter35.TestCA07
```

## Handoff

### Ciclo 1 — CHANGES_REQUESTED
- **Revisor:** Claude Code · general-purpose · opus, instância isolada que nunca executou nada na feature.
  - Base: HEAD c6a0f1e + cópia; 30 arquivos lidos.
  - Snapshots antes e depois (cópia e projeto vivo): o revisor não escreveu. `~/.codebase-specialists` continua inexistente.
- **Matriz:**
  - CA-01, 02, 03, 05, 06, 08, 09: PASS (portão nos 2 Pythons + oráculo rodado pelo revisor).
  - CA-04: PASS, com três experimentos num alvo 0.19.1:
    - conflito na fábrica: exit 3 e nada mudou;
    - falha no meio do mover-para-fabrica: backup restaurado e 0 sha perdido;
    - symlink em `projeto/conhecimento`: recusado no plano.
  - **CA-07: FAIL.** O TestCA07 passa, mas três escritores gravam em OUTRO alvo por symlink, com exit 0: `cs.py emit` grava o manifesto e `cs.py report` grava `report.md` e `veredito.md`. Os escritores que já tinham a trava recusam certo.
- **Findings:**
  - [BLOQUEANTE·REGRESSÃO·CONFIRMADO] `scripts/verify/report.py:95-115` `write_veredito`: grava e atesta `veredito.md` por symlink de `.swarm/projeto/aprovacoes`. **Reabre a 05.**
  - [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO, mas CA-07 FAIL]:
    - `scripts/emit/apply.py` (manifesto, `_backup`, conflitos) e `scripts/verify/report.py:184-193` (`report.md`) gravam pelo symlink `<fábrica>/regeneracao`;
    - o backup do settings no install (B-134 item 5) é da mesma classe.
    - O CA-07 promete justamente recusar symlink: **reabre a 05, a 07 e a 08.**
  - [MENOR·REGRESSÃO·CONFIRMADO] `hcore.zpath("backups")` manda o backup do `migrate state-tree` para a fábrica. Dois efeitos:
    - o evento `arvore.migrate` grava, no `eventos.jsonl` versionado, um `data.backup` com o caminho relativo da máquina até a fábrica;
    - o backup vai sem trava, porque `tree.py` está fora da lista.
    - Vai para o BACKLOG (B-134 item 8).
  - [MENOR·REGRESSÃO·CONFIRMADO] `upgrade/core.py`: com `mover-para-fabrica` em EXPLICIT_KINDS, a conferência `preserved_violations` deixa de rodar nos upgrades 0.19/0.20 → 0.21. Além disso, `PRESERVED_PATHS` lê `interview.jsonl` e `cards/status.json5` no lugar antigo. Vai para o BACKLOG (B-134 item 9).
- **Destino:** um executor opus (ciclo de reabertura) para 05, 07 e 08 juntas. Os arquivos são disjuntos e o defeito é o mesmo: falta passar cada destino por `paths.ensure_inside_specialists`. Prompt: `local/tech-lead/iter35/r12/prompt-executor.txt`.

### Ciclo 2 — CHANGES_REQUESTED
- **Revisor:** Claude Code · general-purpose · opus. Instância isolada e nova: não fez a revisão do ciclo 1 nem executou nada.
  - Base: HEAD c6a0f1e + cópia, 24 arquivos lidos.
  - A cópia do portão de 00:27 é idêntica à cópia de trabalho nos 153 arquivos (`cmp`).
  - Snapshots antes e depois: o revisor não escreveu.
- **Matriz:**
  - CA-01, 02, 03, 05, 06, 08 e 09: PASS.
  - CA-04: PASS. Rodou TestCA04+TestCA07 nos 2 Pythons. Também provocou três falhas e em nenhuma perdeu dado:
    - conflito entre o inventário antigo e o novo: exit 3, nada escrito;
    - symlink em `trabalho/copias`: backup restaurado;
    - pasta `copias` da fábrica como symlink: exit 2.
  - **CA-07: FAIL.** Os ataques às correções do ciclo 1 foram todos recusados: report, verify, emit, install (com e sem git), backup do settings e upgrade com `copias` da fábrica. Mas o upgrade grava em outro alvo.
- **Finding:** [BLOQUEANTE·REGRESSÃO·CONFIRMADO] em `scripts/upgrade/core.py:1295-1296` (`do_fabrica`).
  - Cenário: alvo 0.19 sem `.git`, com `.swarm/projeto/conhecimento` como symlink para o de outro alvo.
  - O que acontece: `cs.py upgrade --apply --include-emitted` sai com 0 e cria `inventario.json5` e `grafo.json5` no outro alvo. A `regeneracao/` do alvo some.
  - Causa: o destino do move "conhecimento" não passa por `ensure_inside_specialists`.
  - Destino: **reabre a 09.**
- **Ressalvas B-134 1–11:** o revisor as conferiu e não considera nenhuma BLOQUEANTE.
- **Contratados neste ciclo** (decisão do tech-lead, para não haver uma quarta rodada do mesmo tipo):
  - executor da 09 (opus), com varredura de todos os escritores do upgrade;
  - explorador somente leitura (sonnet), varrendo todos os 51 arquivos de produto da feature atrás de escritores sem trava. Motivo: três revisões seguidas acharam escritores do mesmo tipo.

### Ciclo 3 — CHANGES_REQUESTED
- **Revisor:** Claude Code · general-purpose · opus. Instância isolada e nova, que não fez as revisões anteriores. Leu 34 arquivos e varreu por grep todo `rmtree`/`remove`/`unlink`/`open-w`/`replace`/`makedirs` em `scripts/**`, fora dos testes. Snapshots: não escreveu.
- **Matriz:** CA-01, 02, 03, 04, 05, 06, 08 e 09 dão PASS. TestCA04 e TestCA07 rodados nos 2 Pythons. **CA-07 dá FAIL.**
- **Findings:**
  - [BLOQUEANTE·PRÉ-EXISTENTE·CONFIRMADO] `scripts/probes/existence.py:247-250` (`author_feedback`). Com `<fábrica>/regeneracao/sondas/existence-fix` (ou `sondas`) em symlink, o `probes existence` APAGA arquivos na fábrica de outro alvo. É a mesma classe que a D-108 pôs na iter35. O mesmo caminho roda no `verify` (G2). **Reabre a 03.**
  - [MENOR·REGRESSÃO·CONFIRMADO] `scripts/probes/cli.py:34`. O aviso do `probes generate` imprime o caminho absoluto; deveria usar o rótulo `fabrica:`. Entra na reabertura da 03.
  - [MENOR·PRÉ-EXISTENTE·CONFIRMADO] `team/_shared_tmp/factsio.py:58`. A mensagem cita a pasta errada. Vai para o BACKLOG (B-134 item 13).

### Ciclo 4 — CHANGES_REQUESTED

- **Revisor:** Claude Code · general-purpose · opus. Instância isolada e nova. Leu 24 arquivos de diff e rodou o oráculo inteiro (44) nos 2 Pythons. O snapshot do projeto vivo só mostrou as escritas do tech-lead.
- **Matriz:** CA-01, 02, 03, 05, 06, 08 e 09 deram PASS.
  - **CA-07: PASS.** O revisor fez cerca de 45 ataques com symlink na fábrica e na `.swarm/`: probes, report, interview, panel, team, emit (com conflito e com `--force`), sanitize, stage, verify, harness install e upgrade 0.19.1. O alvo B ficou intacto em todos. A varredura por grep própria não achou escritor sem trava no recorte da D-108.
  - **CA-04: FAIL.**
- **Findings:**
  - [BLOQUEANTE·REGRESSÃO·CONFIRMADO] Num alvo 0.19/0.20 com rastro na `.swarm/`, um comando da skill nova rodado antes do upgrade grava na fábrica: `sanitize --apply` grava `fabrica:regeneracao/ledger.jsonl` e `fabrica:sanitize.json5`.
    - Depois disso, o `upgrade --apply` dá conflito, sai com exit 3 e pede para resolver à mão. Antes da iter35, a mesma sequência terminava em exit 0.
    - Antes do upgrade, os comandos ainda leem uma fábrica vazia.
    - O que foi decidido: o tech-lead escolheu a opção (a), estender o porteiro único `_layout_gate` (D-85) para alvo com rastro na `.swarm/`. Todo subcomando, menos `upgrade`, recusa antes de escrever. **Reabre a 04 (`cs.py`) e a 02 (detector em `zonas.py`).**
  - [MENOR·REGRESSÃO·CONFIRMADO] `cslib/fabrica.py:90-94`: a recusa da trava mostra o caminho absoluto sem `~`. Entra na reabertura da 02.
- **Observado** (não é finding do CA-07): com `regeneracao/` de A em symlink para a de B, o `verify`/`report` lê o rastro de B pelo link e regrava o `veredito.md` de A com os dados de B, dentro da `.swarm/` de A.

### Ciclo 5: APPROVED
- **Revisor:** Claude Code · general-purpose · opus, instância isolada e nova (nenhuma revisão anterior).
  - Leu 17 arquivos do diff. Nos 153 da lista conferiu, por script, privacidade, `def` removido e testes ou asserts a menos.
  - Snapshot do projeto vivo: só as escritas do tech-lead. O revisor não escreveu na cópia nem em `campanhas/`.
- **Matriz:** CA-01 a CA-09 PASS. Oráculo inteiro (44) nos 2 Pythons; `oracle verify` intacto.
- **CA-04 num alvo 0.20.0 real**, gerado pela skill do HEAD, com fábrica completa:
  - antes do upgrade, 15 subcomandos saem com exit 3 e nada é escrito; `harness validate` sai com 0;
  - `upgrade --apply` sai com 0, e o 2º upgrade não tem nada a fazer;
  - depois do upgrade, 15 comandos de uso rodam sem bloqueio e sem trazer rastro de volta;
  - falha provocada no meio do mover-para-fabrica sai com exit 1, restaura o backup e deixa o alvo byte a byte igual; o rerun sai com 0.
- **CA-07:** 8 variantes de symlink na fábrica de A apontando para a de B, cada uma rodada contra 31 subcomandos, mais o `verify` e o backup do settings. O snapshot de B ficou intacto em todas.
- **Finding:** [MENOR·REGRESSÃO·CONFIRMADO] em `scripts/stage/tests/test_check_audit.py:110,136,409` e `scripts/sanitize/tests/test_sanitize.py:75`.
  - Esses testes criam alvos temporários sem isolar `CS_FABRICA_DIR`.
  - O `cs.py verify` roda a suíte do stage (G16, `verify/gates.py:61-67`), e os testes entram no pacote. Cada `verify` num alvo real deixa 5 pastas órfãs em `~/.codebase-specialists`.
  - O portão não vê isso: ele exporta `CS_FABRICA_DIR` antes de comparar o HOME.
  - Não bate em CA. Vai para o BACKLOG (B-134 item 14).
- **Observado, não é finding:** o porteiro da D-85 também bloqueia subcomandos que não tocam o alvo (`skills-guide`) num alvo 0.19/0.20 com rastro.
