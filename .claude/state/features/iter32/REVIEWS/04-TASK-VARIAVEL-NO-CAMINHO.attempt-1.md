# Revisão pontual — 04-TASK-VARIAVEL-NO-CAMINHO · ciclo 1

REVISOR: Claude Code · general-purpose · model: opus (passado pelo tech-lead) · instância isolada, nova
BASE: df51edf + cópia unida (tasks 02 a 06) · 7 arquivos examinados, em parte
(transcrição resumida pelo tech-lead; regra de bloqueio do founder de 2026-12-29)

## MATRIZ
- CA-07 → FAIL (F1, F2) · CA-10 → PASS · RNF-02 → PASS · RNF-03 → PASS

221 formas pelo guard real, HEAD × cópia, 2 atores: nenhuma recusa do HEAD se perdeu.

## FINDINGS
1. [BLOQUEANTE] [PRÉ-EXISTENTE no parser] [CONFIRMADO] [SIMPLES] `_shell_script_arg` — `bash -euo pipefail $D/run.sh` passa, e com `$HP/cs-estado legacy-ack` o ato humano passa: `pipefail` é tomado como o script. Com caminho literal também.
2. [BLOQUEANTE] [PRÉ-EXISTENTE no parser] [CONFIRMADO] [SIMPLES] `_parse_interp` — valor separado de opção tomado pelo script: `node --env-file .env $D/a.js`, `--import tsx`, `--require`, `--loader`, `php -d`, `ruby -I`, `perl -I`, `osascript -l`.
3. [MENOR] [PRÉ-EXISTENTE] [CONFIRMADO] [REBUSCADA] lançador desconhecido antes do interpretador: `uv run python $HP/state.py …`, `poetry run`, `python3 -m cProfile`, `cd -P $D`, `pushd`. Com caminho literal também passa no HEAD.
4. [MENOR] [REGRESSÃO] [CONFIRMADO] [USO COMUM] falso positivo com variável em valor de opção: `perl -I $LIB t.pl`, `php -d memory_limit=$M …`, `bun run --filter $P build`.
5. [MENOR] [REGRESSÃO] [CONFIRMADO] [USO COMUM] `cd "$CLAUDE_PROJECT_DIR" && .swarm/motor/comandos/cs-estado status` recusado sem necessidade.
6. [MENOR] [REGRESSÃO] [CONFIRMADO] [USO COMUM] script rastreado com `python3 "$DIR/x.py"` e a palavra `approve` (`terraform apply -auto-approve`) recusado pela política antiga.
7. [MENOR] [REGRESSÃO] [CONFIRMADO] [USO COMUM] `php -l $F`, `node --check $F`, `node --test $T` recusados.
8. [MENOR] [REGRESSÃO] [CONFIRMADO] 2 mutações sobreviventes: `os.path.isabs` em `_script_opaco`; `_variavel(a)` em `_run_script_arg`.

VEREDITO: CHANGES_REQUESTED
LIMITES: só python3 3.13; alvo de fixture, não um `install` completo; `deno`, `bun`, `pwsh` só pelo guard.
LACUNAS: cerca de 30 formas retiradas do corpus depois de o hook negar um heredoc; afeta só a amplitude.

Tech-lead: findings 1, 2, 4 e 5 reproduzidos (`local/tech-lead/iter32/04-TASK-VARIAVEL-NO-CAMINHO/sonda2.py`); o revisor não escreveu nada (snapshot). Régua harness da versão unida: 917 testes, 2 falhas nos 2 Pythons, as duas em `test_iter24_guard.py` (conflito com o CA-07, decisão do founder pendente).
