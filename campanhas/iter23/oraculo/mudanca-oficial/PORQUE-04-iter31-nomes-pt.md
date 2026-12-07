# PORQUÊ — mudança oficial 04 do oráculo iter23: nomes em português (iter31, fase 1)

Classe: **troca de nome exigida por evolução aprovada do produto** (D-65, D-67 item 1, D-73, D-74; processo D-76).
Gerada pela tabela única (`nomes.json5`) e pelo mapa de renomeação (§1, §3, §5), só com troca de nome.

## Decisões

- D-65: skills, comandos e subcomandos em português; o inglês segue aceito por baixo, sem documentar.
- D-67 item 1 e D-73: flags em português na ajuda e nas mensagens (`--fixes`→`--corrige`, `--verify-cmd`→`--verificacao`).
- D-74: segundo nível (`sprint plan`→`sprint planejar`) e valores de `new`/`add` (`story`→`historia`, `task`→`tarefa`).
- D-76: oraculista separado, só trocas da tabela; o que seguir falhando depois da troca sai do patch como possível regressão.

## Trocas (linhas do arquivo patcheado)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 610 | palavra exigida na recusa `fixes` | `corrige` | nomes.json5 `flags` `--fixes`→`--corrige` |
| 625 | palavra exigida na recusa `verify` | `verificacao` | nomes.json5 `flags` `--verify-cmd`→`--verificacao` |
| 730 | regex `cs-state plan\b` na recusa do `sprint plan` | `cs-estado planejar\b` | `binarios` `cs-state`→`cs-estado`; `subcomandos.cs-state` `plan`→`planejar` |
| 740-741 | `CMD_RE` só `cs-state (add\|new\|sprint plan\|plan\|move)` | também `cs-estado (adicionar\|criar\|sprint planejar\|planejar\|mover)` | `binarios`; `subcomandos.cs-state` add/new/plan/move; `aninhados.cs-state.sprint` plan→planejar |
| 742 | `FORBIDDEN_RE` só `cs-state add epic\|feature\|story` | também `cs-estado adicionar epico\|feature\|historia` | `subcomandos` add→adicionar; `valores.cs-state.add` |
| 746 | `.claude/orchestrator.md` | `.claude/orquestrador.md` | `arquivos` (mapa §5) |
| 746 | `.claude/skills/plan-sprint/SKILL.md` | `.claude/skills/planejar-sprint/SKILL.md` | `skills` `plan-sprint` (mapa §1) |
| 761 | tipo só para `add`/`new` | também `adicionar`/`criar` | idem CMD_RE |
| 814-826 | comandos concretos só en | + `criar epico\|sprint\|feature\|tarefa\|historia`, `adicionar tarefa`, `planejar`, `mover`, `sprint planejar` (executados pelo nome pt; flags como antes) | `subcomandos`, `valores`, `aninhados` |

## Testes afetados

| Teste | Classe | Evidência |
|---|---|---|
| TestCA05.test_ca05_new_recusa_dor_estatico | NOME | CONFIRMADO — :647; a recusa cita `--corrige`/`--verificacao`, o teste procurava `fixes`/`verify` |
| TestCA05.test_ca05_new_dry_run_recusa_dor_estatico | NOME | CONFIRMADO — :652; idem |
| TestCA06.test_ca06_sprint_plan_na_arvore_funciona_ou_aponta_plan | NOME | CONFIRMADO — :730; a recusa aponta `cs-estado planejar <story\|task> --sprint` |
| TestCA07.test_ca07_todo_comando_citado_executa_na_arvore | NOME | CONFIRMADO — :778; a varredura achava 0 comandos (texto emitido cita `cs-estado criar …`, arquivos renomeados) |
| TestCA07.test_ca07_controle_new_citado_executa | NOME | CONFIRMADO — :830; idem |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip (41 defs, 85 asserções antes e depois).
- CA-07 continua exigindo achar comandos citados e EXECUTAR cada um num alvo em árvore; um citado sem forma concreta segue reprovando. Citação `cs-estado criar story|task` (valor en) não tem forma concreta e reprova.
- `FORBIDDEN_RE` só ganha a forma pt (reforço: sem ela o teste passaria vazio com o texto em pt).
- Execução: `st()` chama `.swarm/harness/state.py` (caminho da `.swarm/` fica, fase 2); flags executadas seguem en (compatibilidade).
- Não mexido (passa na cópia): TestCA08 (`cs-state drop|amend` junto do preso) e os comentários/docstring.
- `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter23/oraculo/mudanca-oficial/04-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 de `test_iter23.py`: ddd8b17a21e4852d0167fd1eaf248426802e5e97e3771672d1e3e197207fe943 →
  f3fb13454bcf830dc0437ae83ffc6d1d952b41cd275d55a0874cd7b24ee30762
- Aplicado numa cópia temporária do congelado (`patch -p1 --dry-run` e aplicação) e `python3 -m py_compile` OK.
  O oráculo patcheado NÃO foi rodado contra a cópia do corretor (fora do escopo do oraculista; é do tech-lead, D-76).
