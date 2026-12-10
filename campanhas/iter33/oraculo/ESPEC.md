# Oráculo iter33 — sondas de histórico só quando a cópia do exame tem histórico (B-111)

Lei: CA-01..CA-05 de `.claude/state/features/iter33/FEATURE.md`. Teste: `test_iter33.py` (mesma pasta), uma classe por
CA. Tudo pela CLI real (`scripts/cs.py --target <alvo> probes generate|exam-pack|check`); o alvo é o fixture sintético
do produto (`scripts/team/tests/synth.py` + `team.derive`), montado num subprocesso; CA-05 por `ast`. Skill sob teste:
`$CS_SKILL_DIR`, senão a raiz do projeto. Temporários por `tempfile`. Pessoa nos fixtures: Ana. Python 3.9+ stdlib.

Rodar: `cd campanhas/iter33/oraculo && python3 -m unittest -v test_iter33`

## Cenários (fixtures)

- **alvo git limpo**: `.gitignore` com `.swarm/`, commit `init` + commit `fix rounding in tax`.
- **caminho no histórico**: `git add -f <.swarm/...>` num commit e `git rm --cached` no seguinte (só no histórico; o
  working tree volta ao layout de antes, pastas criadas são removidas).
- **`.swarm` arquivo**: a pasta sai do alvo, `.swarm` vira arquivo num commit, sai do índice, a pasta volta.
- **alvo sem git**: `.git` e `.gitignore` removidos.
- **caminhos do layout**: TODAS as entradas de `pastas` de `scripts/harness/engine/nomes.json5` (chave = legado,
  valor = zona; pasta ganha `item-da-ana.md`) + `.swarm/probes/bank.json5`, `.swarm/regeneracao/sondas/bank.json5`,
  `.swarm/facts/history.json5`, `.swarm/cards/dev-billing.md`, `.swarm/projeto/fatos/history.json5`,
  `.swarm/regeneracao/cartoes/dev-billing.md`, `.swarm/probes/exams/x.answers.json5`.
- **`.swarm/` alheio**: `.swarm/fabrica/plano.md` e `.swarm/fabrica/fila/tarefa-1.json`.

## CA → teste → o que prova

| CA | Teste | Prova |
|---|---|---|
| CA-01 | `TestCA01.test_layout_path_in_history_no_history_probes_same_totals` | `.swarm/probes/bank.json5` no histórico ⇒ 0 sondas `history`, total por agente = o do alvo limpo, `history_probes.emitted == false` com `reason` |
| CA-01 | `TestCA01.test_zone_path_in_history_no_history_probes` | idem com `.swarm/regeneracao/sondas/bank.json5` |
| CA-01 | `TestCA01.test_non_git_target_no_history_probes_reason` | alvo sem git ⇒ 0 `history`, mesmo total, motivo cita git |
| CA-02 | `TestCA02.test_exam_without_history_excludes_history_probes` | banco antigo com `history`; exame com `mode == none`; manifesto fora do alvo adulterado para `clone`; só as `history` respondidas certas ⇒ `excluded_no_history == n`, `score_territory`/`score_cross` ∈ {0, None}, relatório cita o motivo |
| CA-02 | `TestCA02.test_exam_with_history_counts_history_probes` | exame `clone`, manifesto adulterado para `none` ⇒ `excluded_no_history == 0` e a `history` certa pontua (modo vem do ponteiro na `.swarm/`) |
| CA-03 | `TestCA03.test_foreign_swarm_keeps_clone_and_history_probes` | `.swarm/fabrica/...` no histórico ⇒ banco com `history`, `emitted` ≠ false, `mode == clone`, `git log` da cópia = shas do alvo, cópia sem `.swarm` |
| CA-04 | `TestCA04.test_every_layout_path_legacy_and_zone` | cada caminho do layout (legado e zona) no histórico ⇒ `mode == none` e cópia com 0 commits (subTest por caminho) |
| CA-04 | `TestCA04.test_swarm_as_file` | `.swarm` como arquivo no histórico ⇒ `mode == none`, 0 commits |
| CA-05 | `TestCA05.test_same_function_both_sides` | a função de critério (`*hist*`) chamada em `copy_for_exam` também é chamada em `generate.py` |
| CA-05 | `TestCA05.test_no_zone_path_literal_in_criterion` | nenhum literal da definição contém valor de zona de `pastas`; o módulo deriva de `nomes`/`pastas` |

## Natureza dos testes

- D (vermelho no HEAD, verde com a entrega): CA-01, CA-02, CA-03, CA-05.
- R (controle, verde no HEAD e depois): CA-04 — segura o isolamento contra afrouxamento (critério só por zonas, por
  exemplo, deixa vazar os nomes legados).
- Calibração do total (CA-01): no HEAD, o fixture sem a camada `history` gera 20 sondas por agente, igual ao fixture
  com ela — o pool repõe as vagas, então "total mantido" é exigível.
