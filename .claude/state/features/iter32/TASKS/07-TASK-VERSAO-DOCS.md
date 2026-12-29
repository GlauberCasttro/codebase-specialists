# 07-TASK-VERSAO-DOCS — 0.22.0, catálogo de migração e documentação do guard

id: 07-TASK-VERSAO-DOCS
feature: iter32
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: 04-TASK-VARIAVEL-NO-CAMINHO (última do G1: a doc descreve o comportamento final do bashscan), 06-TASK-FLAG-REPETIDA (última do G2: idem para guard/hcore)
status: DONE
gate: PASS
complexidade: normal

## Goal
`VERSION` e a linha "Versão" do `README.md` vão a 0.22.0; `references/migrations.json5` ganha a entrada `to: "0.22.0"`
com `{kind: "harness"}` (reinstala o motor; o `why` lista o que o guard passa a recusar e o que fica fora) e o campo
`version`; `docs/09-upgrade.md` ganha a nota da 0.22.0; a seção de guards de `references/harness.md` descreve a regra
"não analisável ⇒ recusa". NÃO mudar código do guard; NÃO reescrever entradas antigas do catálogo.

## Contexto
CA-01..CA-09 (documentados) e RNF-04. Precedente: iter30 (0.18.0) — `references/migrations.json5:171` (`to:
"0.18.0"`, `{kind: "harness"}`), `README.md:10` (`Versão: **0.21.0**`), `references/harness.md:159` (`## 4. Guards`).

## Subtasks
1. Bump de versão e entrada do catálogo; nota no `docs/09-upgrade.md`; seção de guards.
2. Escrever `scripts/upgrade/tests/test_iter32_upgrade.py`: um alvo 0.21.0 vai a 0.22.0 com o motor reinstalado
   (guard novo no alvo), `eventos.jsonl` intacto, segundo upgrade sem mudança.
3. Rodar suítes `upgrade`, `doctests` e `harness` nos 2 Pythons.

## Invariants
- Entradas antigas do catálogo intactas; `eventos.jsonl` do alvo não reescrito. Nenhum `def` existente some.

## Scope IN / OUT
IN: versão, catálogo, docs do guard, teste de upgrade. OUT: código do guard (G1/G2).

## Arquivos permitidos
- `VERSION`
- `README.md`
- `references/migrations.json5`
- `references/harness.md`
- `docs/09-upgrade.md`
- `scripts/upgrade/tests/test_iter32_upgrade.py`

## AC
- `test_iter32_upgrade` verde nos 2 Pythons; suítes `upgrade`, `doctests` e `harness` verdes.

## DoD
- Régua seletiva verde; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd local/work/iter32/codebase-specialists/scripts/upgrade/tests && python3 -m unittest test_iter32_upgrade && /usr/bin/python3 -m unittest test_iter32_upgrade
```

## Handoff
- **Executor** (Claude Code · general-purpose · sonnet, passado pelo tech-lead): ciclo 1 e dois ajustes de texto.
- **Onde:** cópia `local/work/iter32-g3/codebase-specialists`, em paralelo com a 03 (parada, à espera do founder); integrada depois à cópia oficial `local/work/iter32/codebase-specialists`, as duas idênticas.
- **Arquivos:** `VERSION` e `README.md` (0.22.0); `references/migrations.json5` (entrada `to: "0.22.0"`, só `harness`); `docs/09-upgrade.md` (§ Migração 0.22.0); `references/harness.md` (§ 4, "não analisável ⇒ recusa"); `scripts/upgrade/tests/test_iter32_upgrade.py` (novo, 9 testes).
- **CA-01 a CA-09 (documentados) e RNF-04:** PASS; o revisor comparou a doc com o guard num alvo temporário.
- **Régua (tech-lead, versão final, 2 Pythons, 0 falhas e 0 erros):** harness 929 (16 skips); upgrade 166 (7 skips; base 157 + 9); doctests 26 (1 skip só no 3.9, igual à base). O mapa pede a régua completa por causa do `VERSION`: fica para o QA (08).
- **Escopo por snapshot:** só os 6 arquivos; privacidade 0; entradas antigas do catálogo iguais às do HEAD.
- **Correção pedida pelo tech-lead antes do parecer:** a doc dizia que o kill-switch só vale em terminal humano (é o B-127, não feito) e limitava o `env` inválido ao git.
- **Revisão isolada** (general-purpose · sonnet, instância distinta): APPROVED (`REVIEWS/07-TASK-VERSAO-DOCS.attempt-1.md`). Os ajustes de texto que ela sugeriu entraram depois, conferidos pelo tech-lead; a REVIEW da feature os cobre.
- **Limites:** o motor antigo do teste é simulado por sobrescrita, não é o 0.21.0 real; `test_entradas_antigas_intactas` só confere o `kind` da 0.21.0.
- **`SKILL.md`, l. 36-38 (autorizado pelo founder em 2026-12-29, fora dos globs da E3; executor em opus):** `$CS` é só abreviação; no comando, caminho por extenso ou com `~/`. Medido no guard: a forma com variável é recusada, as duas recomendadas passam. doctests 26 PASS; iter27 e iter31 inteiros PASS.
- **Depois da 03 final:** nenhum comportamento documentado mudou.
