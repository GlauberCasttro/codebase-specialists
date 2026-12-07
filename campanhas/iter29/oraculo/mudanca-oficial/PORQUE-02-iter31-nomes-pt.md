# PORQUÊ — mudança oficial 02 do oráculo iter29: nomes em português (iter31, fase 1)

Classe: **troca de nome por decisão do founder**: D-65 (nomes do produto em português; inglês aceito por baixo),
D-67 item 1 e item 6 (flags em português; agente `reviewer` → `revisor`, `verified_by: reviewer` fica no dado),
D-73/D-74 (flags), D-76 (uma mudança oficial por oráculo, só com a tabela única). Tabela: `nomes.json5`
(chaves `binarios`, `subcomandos`, `flags`, `templates`, `skills`, `agentes`) e o mapa de renomeação (§1, §2, §3).

## O que quebrou (saída do oráculo contra a entrega, python3: 8 falhas e 1 erro)

- `cs-state review … --by reviewer` (árvore) → 1: "'reviewer' não é agente gate em team.json5 (gates: revisor)".
- `assets/templates/state/new-story.md` não existe (agora `state/criar-historia.md`).
- `assets/templates/product-process.md` não mostra `--failing-test/--proving-test` (agora `--reproducao/--teste`).
- `docs/06-referencia-cli.md` não tem `#### \`cs-session save\`` (agora `cs-sessao salvar`).
- O upgrade não traz `.claude/skills/new-task|new-story/SKILL.md` (agora `criar-tarefa`, `criar-historia`).

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 852 | `--by reviewer` (review na árvore) | `--by revisor` | agentes.reviewer (D-67 item 6) |
| 1116 | `--by reviewer` (review na árvore) | `--by revisor` | agentes.reviewer |
| 1454–1455 | `assets/templates/state/new-story.md`, `state/new-task.md` | `state/criar-historia.md`, `state/criar-tarefa.md` | templates |
| 1457 | `TEST_FLAG = --failing-test\|--proving-test` | `--reproducao(?![\w-])\|--teste(?![\w-])` | flags.--failing-test, flags.--proving-test |
| 1476–1477 | `#### \`cs-session save\`` (seção e docstring) | `#### \`cs-sessao salvar\`` | binarios.cs-session; subcomandos.cs-session.save |
| 1481 | `\bload\b` na seção | `\bcarregar\b` | subcomandos.cs-session.load |
| 1498, 1508 | mensagens `--failing-test/--proving-test` | `--reproducao/--teste` | flags |
| 1502–1503 | mensagem `cs-session save` … `load` | `cs-sessao salvar` … `carregar` | binarios + subcomandos.cs-session |
| 1509 | calibração `` `--failing-test` aceita `` | `` `--reproducao` aceita `` | flags.--failing-test |
| 1514–1515, 1517 | calibrações `#### \`cs-session save\``/`load` | `#### \`cs-sessao salvar\``/`carregar` | binarios + subcomandos.cs-session |
| 1617 | `.claude/skills/new-task/SKILL.md`, `new-story/SKILL.md` | `.claude/skills/criar-tarefa/SKILL.md`, `criar-historia/SKILL.md` | skills.new-task, skills.new-story |

Por que `TEST_FLAG` muda junto com a lista de textos: o teste dos formatos só examina os textos em que a sonda acha a
flag; com a sonda presa ao nome antigo ele passaria por vácuo. A sonda nova exige o nome NOVO, com a mesma força
(o `(?![\w-])` só impede casar prefixo de outra palavra).

Execução: as reviews do board PLANO (linhas 921 e 1198, testes de controle que passam contra a entrega) e todos os
subcomandos/flags executados em inglês ficam — testam a compatibilidade da D-65.

## Testes afetados

| Teste | Classe | Evidência |
|---|---|---|
| TestCA02.test_ca02_checkpoint_grava_carimbo_da_arvore | NOME | CONFIRMADO: 852 → "'reviewer' não é agente gate (gates: revisor)" |
| TestCA02.test_ca02_checkpoint_nao_grava_resume_do_board_plano | NOME | CONFIRMADO: idem (852); depois roda a review do board plano com `reviewer` (921) — SUSPEITA se o board plano também exigir `revisor` (o controle 902 com a mesma chamada passa) |
| TestCA05.test_ca05_backfill_le_o_log_da_arvore | NOME | CONFIRMADO: 1116, mesma recusa |
| TestCA05.test_ca05_consolidate_aprende_a_licao_da_task_rejeitada | NOME | CONFIRMADO: idem |
| TestCA05.test_ca05_controle_premissa_da_arvore | NOME | CONFIRMADO: idem |
| TestCA08.test_ca08_textos_do_test_id_ensinam_os_formatos | NOME | CONFIRMADO: FileNotFoundError `state/new-story.md` |
| TestCA08.test_ca08_controle_textos_existem_e_sonda_reconhece | NOME | CONFIRMADO: `product-process.md não mostra --failing-test/--proving-test` |
| TestCA08.test_ca08_referencia_do_save_na_arvore | NOME | SUSPEITA: a falha é o cabeçalho `cs-session save`; a seção nova pode citar as marcas só como `--feito/--proximo/--bloqueado/--decisao` (flags da tabela) — o teste mantém as palavras `did/next/blocked/decision` (são também as chaves do carimbo, dado que não muda); se seguir falhando por isso, é decisão do founder, não troca de nome |
| TestCA09.test_ca09_textos_emitidos_novos | NOME | CONFIRMADO: `.claude/skills/new-task/SKILL.md ausente` |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida (134 `self.assert*` antes e depois); nenhum `def test_*` removido ou
  renomeado (63 antes e depois); nenhum skip novo.
- Caminhos dentro da `.swarm/` (fase 2: `.swarm/harness/<mod>.py`, `session/resume.json5`), chaves do carimbo
  (`did/next/blocked/decision`), `verified_by`, formatos de test-id, comentários e docstring de cabeçalho.
- `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter29/oraculo/mudanca-oficial/02-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`;
  gerado sobre o arquivo ATUAL, já com a mudança 01).
- sha256 de `test_iter29.py`: bb1887e2cfdbb7d4f987b2be09311d9c8318c0c54a3416f0a1d328744cea81dc →
  1661d64bcad1c9d88f7b27576bcf607641d1227ed138137723306936d02202b2
- Conferido pelo oraculista: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado, `python3 -m
  py_compile` OK. NÃO rodado contra a entrega (fica com o tech-lead, D-76).
