# PORQUÊ — mudança oficial 02 do oráculo iter20: nomes em português (iter31, fase 1)

Decisões: **D-65** (skills e arquivos emitidos em português), **D-67** item 8 (upgrade reescreve e apaga os nomes
antigos), **D-76** (uma mudança oficial por oráculo, só troca de nome pela tabela única; o que seguir falhando depois
da troca sai do patch e vira possível regressão).

Fonte única: `nomes.json5` (chaves `skills`, `arquivos`) e mapa §1/§5.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 55 | `EMIT_CHANGED = ".claude/orchestrator.md"` | `".claude/orquestrador.md"` | `arquivos` / mapa §5 |
| 56 | `EMIT_SAME = ".claude/skills/board/SKILL.md"` | `".claude/skills/quadro-de-trabalho/SKILL.md"` | `skills.board` / mapa §1 |

Linhas trocadas: 2.

## Testes afetados (falhas na cópia: 2 ERROR)

| Teste | Classe | Evidência |
|---|---|---|
| TestU2EdicaoManualNaMesmaLeva.test_u2_skill_emitida_editada_a_mao_continua_barrada | NOME | ERROR FileNotFound `<T>/…/t9/.claude/skills/board/SKILL.md` (linha 359, `append(EMIT_SAME)`) — CONFIRMADO |
| TestU4AtestadoNaoReutilizavel.test_u4_segundo_commit_emitido_a_mao_barra | NOME | ERROR FileNotFound `<T>/…/t16/.claude/skills/board/SKILL.md` (linha 421) — CONFIRMADO |

`EMIT_CHANGED` (linha 55) não causava falha: o upgrade 0.9.0 → atual apaga o `.claude/orchestrator.md` antigo, o que
ainda aparece em `git status` (linhas 298/304) e a edição à mão (linhas 353/420) recriava um arquivo solto que o
pre-commit barra. Mantê-lo deixaria os testes U1/U2/U4 vigiando um arquivo que o produto não emite mais; a troca faz
eles vigiarem o kernel que o upgrade/emit escreve hoje (mesma intenção: "emitido que o upgrade muda").

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- A fixture da skill 0.9.0 (linhas 187-215) continua exigindo o hook ligado a `cs-precommit`: é o nome que a skill
  ANTIGA instala (e que o upgrade tem de reescrever), não um nome do produto novo.
- `ENGINE_FILE`/`ENGINE_FILE2`/`ENGINE_NEW` (`.swarm/harness/…`) ficam (pastas da `.swarm/` são fase 2).
- `USER_SKILL` (`minha-skill`) fica. `ESPEC.md`, `base.txt` e `medir.py` não mudam.

## Conferência

- Patch: `campanhas/iter20/oraculo/mudanca-oficial/02-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 `test_iter20.py`: bac3c2d0ebe07a209ee4ff07402b825e9ab1b9afc102bacd0c804f42c1bf0d40 →
  6a9895b9d36f0987d118381884723cf6c1917a4bd9660cfa9073f96269486c7b
- Conferido: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado + `python3 -m py_compile` OK.
  Ainda NÃO rodado contra a cópia do corretor (o tech-lead roda, D-76).
