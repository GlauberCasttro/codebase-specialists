# 01-TASK-ORACULO — Oráculo da iter29: CA-01..CA-09 que falham no HEAD

id: 01-TASK-ORACULO
feature: iter29
tipo: ORACULO
grupo: —
agente: oraculista (persona via /rh; agente SEPARADO de qualquer corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09
depends: —
status: DONE
gate: PASS

## Goal
Escrever a ESPEC e os testes que provam CA-01..CA-09 contra a CLI do alvo (como as provas da E2), com defeitos (D) que
falham no HEAD por asserção e controles (R) que passam no HEAD e precisam continuar passando (alvo Python, board plano,
8 blocos, save sem argumentos). NÃO corrigir o produto, NÃO escrever fora de `campanhas/iter29/oraculo/`, NÃO depender do
`dotnet` instalado (use um `dotnet` falso no PATH, criado pelo próprio teste num diretório temporário).

## Contexto
CA-01..CA-09 do FEATURE.md; achados F1–F11 da E2 e as provas em `local/criar-iter29/prova_*.py` (reproduzem F1, F2, F4,
F6, F7/F8). Skill sob teste por `$CS_SKILL_DIR`; skill antiga (0.16.0, para o CA-09) por `$CS_OLD_SKILL_DIR` ou
`git archive a97ee91` rodado da RAIZ do projeto (lição da iter28: de subdiretório sai tar vazio). Pessoa nos fixtures:
"Ana". Restrição F3: os 8 blocos do carimbo seguem travados pelos oráculos iter10/iter19.

## Subtasks
1. ESPEC.md: cenário, motivo e classe (D/R) de cada teste, por CA; formato do `dotnet` falso (o que ele recebe e devolve
   para "teste vermelho", "nenhum caso" e "verde").
2. test_iter29.py: TestCA01..TestCA09, um alvo temporário por classe; asserções sobre saída, exit code e bytes em disco.
3. Rodar no HEAD nos 2 Pythons e gravar base.txt (D FAIL por asserção, 0 ERROR; R ok), com caminhos saneados.

## Invariants
- Quem testa não constrói: nenhuma escrita fora de `campanhas/iter29/oraculo/`.
- D falha por asserção (FAIL), nunca por ERROR de fixture; R passa no HEAD.

## Scope IN / OUT
IN: ESPEC, testes e base do oráculo. OUT: produto, testes do produto, congelamento (é do tech-lead).

## Arquivos permitidos
- `campanhas/iter29/oraculo/ESPEC.md`
- `campanhas/iter29/oraculo/test_iter29.py`
- `campanhas/iter29/oraculo/base.txt`

## AC
- Cada CA tem ≥ 1 D e os controles R pedidos no Goal; base.txt igual teste a teste nos 2 Pythons.

## DoD
- Os 3 arquivos escritos; o tech-lead reproduz o base.txt e congela (`oracle freeze` com os 3 arquivos).

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter29 2>&1 | tail -5
```

## Handoff
- Oraculista: Claude Code `general-purpose` · opus, contratado pelo /rh (ficha `local/tech-lead/iter29/ficha-oraculista.txt`,
  conferida), 2026-10-30; agente separado de qualquer corretor. Escreveu só os 3 arquivos permitidos (snapshot: `git
  status` só com `campanhas/iter29/` novo e a linha da abertura no `campanhas/README.md`; produto sem diff).
- Arquivos: `ESPEC.md` (cenário/motivo/classe por teste; formato do `dotnet` falso: vermelho exit 1, "No test matches"
  exit 0, verde exit 0), `test_iter29.py` (TestCA01..TestCA09, 62 testes; alvos emitidos em árvore + board plano pelo
  fixture; PATH sem nenhum `dotnet` real), `base.txt`.
- Medida no HEAD (reprodução do tech-lead, `local/tech-lead/iter29/01-TASK-ORACULO/verif-*.txt`): `python3` 3.13 → Ran 62,
  failures=40, 0 ERROR; `/usr/bin/python3` 3.9 → Ran 62, failures=40, 0 ERROR; os 40 FAIL são os mesmos nos 2 Pythons e
  iguais aos 40 D do base.txt; 22 R ok.
- Congelado pelo tech-lead com os 3 arquivos → `497b1ef2b8ec`; `oracle verify` intacto.
- Achados do oraculista (CONFIRMADOS por ele):
  1. CA-01 × medida: o board plano NÃO recusa quebra de linha — `_one_line` (`session.py:112-118`) junta as linhas; só
     recusa vazio/ausente e > 240 caracteres. O teste trava "mesmo RC do board plano, medido ao vivo" (a frase "recusa"
     do CA-01 vale como "igual ao board plano").
  2. CA-02 × medida: na árvore, `cs-state autonomy start --feature|--story` sai RC 1 "inexistente" (`autonomy.py:60`); o
     checkpoint (`engine.py:1659-1662`) só dispara com `.swarm/.engine/autonomy.json` ativo, que nenhuma CLI cria na
     árvore. O D do checkpoint usa o mandato escrito à mão na forma do `autonomy.start` (o F2 se reproduz pela CLI do
     accept). Candidato ao BACKLOG: o `autonomy start` da árvore.
  3. CA-04: nenhum código grava `applied: true` (só `applied: False`, `mem.py:884`); cobertas as 3 escritas da E2.
  4. PRÉ-EXISTENTE (CA-05): o `backfill_episodes` passa o evento cru ao `episode_from_event`, que só reconhece a forma de
     episódio — mesmo no board plano, sem `episodes.jsonl`, o backfill reconstrói 0. O D da árvore exige > 0 quando faltam
     (a correção precisa converter o evento como o `_episode_view`).
  5. Os textos emitidos `.claude/skills/new-task|new-story/SKILL.md` repetem a linha `--failing-test` dos templates.
  6. PRÉ-EXISTENTE fora do escopo: `guard-privacidade.sh` do projeto acusa 22 achados em
     `evals/fixtures/py-billing/repo/tests/fixtures/legacy-dotnet/obj/` (gitignored, não versionados).
- Limites e lacunas declarados: os D verdes com uma entrega correta são desenho, não medida; a saída do `dotnet test` real
  não foi medida (MTP pode sair 8 em "nenhum caso"); o CA-08 exige os formatos nos 7 textos do Escopo, inclusive o
  `docs/06` (dump do `--help`); o alvo .NET "sem marcador Python" apaga os `.py` fora de `.swarm/` e `.claude/`.
- Custo: `custo.py registrar` → 79 turnos (opus).
