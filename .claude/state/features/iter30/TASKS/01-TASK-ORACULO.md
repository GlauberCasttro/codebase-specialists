# 01-TASK-ORACULO — Oráculo da iter30: CA-01..CA-08 que falham no HEAD

id: 01-TASK-ORACULO
feature: iter30
tipo: ORACULO
grupo: —
agente: oraculista (persona via /rh; agente SEPARADO de qualquer corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08
depends: —
status: DONE
gate: PASS

## Goal
Escrever a ESPEC e os testes que provam CA-01..CA-08 chamando o guard REAL (`scripts/harness/engine/guard.py pre-bash`
e `pre-write`, com `CLAUDE_PROJECT_DIR` e o payload JSON do Claude Code), com defeitos (D) que falham no HEAD por
asserção e controles (R) que passam no HEAD e precisam continuar passando (git perigoso já recusado, controles livres,
escrita para fora por symlink recusada, principal não escreve produto). NÃO corrigir o produto, NÃO escrever fora de
`campanhas/iter30/oraculo/`, NÃO usar `scripts/harness/tests/fixture.py:make_repo` para o CA-06/CA-07 (ela resolve a
raiz com realpath — F7): monte a raiz sob um symlink criado pelo próprio teste.

## Contexto
CA-01..CA-08 do FEATURE.md; achados F1–F9 da E2 e a tabela da sonda (15 comandos git; 12 casos de escrita). Skill sob
teste por `$CS_SKILL_DIR` (padrão: a raiz do projeto, `../../..` a partir da pasta do oráculo). Raiz lexical portável:
`mkdtemp` + `os.symlink(real, link)` num diretório temporário (não depender de /var → /private/var, que só existe no
macOS). Pessoa nos fixtures: "Ana". O CA-08 lê `VERSION`, `references/migrations.json5` e `docs/09-upgrade.md`
(ancorado na 0.17.0 como versão antiga — lição D-60: nada relativo à VERSION atual além de "maior que 0.17.0").

## Subtasks
1. ESPEC.md: cenário, motivo e classe (D/R) de cada teste, por CA; a matriz das 4 combinações (raiz × caminho) do
   CA-06/CA-07; os comandos exatos do CA-01..CA-05, principal e subagente.
2. test_iter30.py: TestCA01..TestCA08, um alvo temporário por classe; asserções sobre exit code e motivo do guard.
3. Rodar no HEAD nos 2 Pythons e gravar base.txt (D FAIL por asserção, 0 ERROR; R ok), com caminhos saneados.

## Invariants
- Quem testa não constrói: nenhuma escrita fora de `campanhas/iter30/oraculo/`.
- D falha por asserção (FAIL), nunca por ERROR de fixture; R passa no HEAD; nenhum teste depende da máquina
  (symlink criado pelo teste, git do PATH).

## Scope IN / OUT
IN: ESPEC, testes e base do oráculo. OUT: produto, testes do produto, congelamento (é do tech-lead).

## Arquivos permitidos
- `campanhas/iter30/oraculo/ESPEC.md`
- `campanhas/iter30/oraculo/test_iter30.py`
- `campanhas/iter30/oraculo/base.txt`

## AC
- Cada CA tem ≥ 1 D (exceto o CA-05, só R) e os controles R pedidos no Goal; base.txt igual teste a teste nos 2
  Pythons.

## DoD
- Os 3 arquivos escritos; o tech-lead reproduz o base.txt e congela (`oracle freeze` com os 3 arquivos).

## Verificação
```bash
cd campanhas/iter30/oraculo && CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter30 2>&1 | tail -5
```

## Handoff
- Executor real: oraculista via /rh (general-purpose, model opus, agente separado; nunca viu cópia de corretor).
  Ficha conferida por `rh.py ficha` (`local/tech-lead/iter30/01-TASK-ORACULO/ficha-oraculista.txt`). Custo medido:
  20 turnos (`custo.py registrar`).
- Arquivos: `campanhas/iter30/oraculo/ESPEC.md`, `test_iter30.py` (TestCA01..TestCA08, 35 testes pelo guard REAL;
  CA-06/CA-07 com raiz sob symlink criado pelo próprio teste), `base.txt` (saneado).
- Conferência do tech-lead (não do oraculista):
  - escopo: `tech_lead.py snap --comparar vivo.json` → só os 3 arquivos do oráculo (+ estado escrito pelo tech-lead);
  - reprodução: `PYTHONDONTWRITEBYTECODE=1 CS_SKILL_DIR=../../.. python3 -m unittest -v test_iter30` → RC 1 ·
    18 FAIL · 0 ERROR · 17 ok; idem `/usr/bin/python3` → RC 1 · 18 FAIL · 0 ERROR · 17 ok; status teste a teste
    igual entre os 2 Pythons e igual ao `base.txt` (saídas em `local/tech-lead/iter30/01-TASK-ORACULO/run-*.txt`);
  - privacidade: `guard-privacidade.sh` nos 3 arquivos → 0 achados;
  - leitura por amostra: portas do CA-02 (prefixo/env/export &&/export ;), opacas do CA-03, chaves em caixa mista
    do CA-04, raiz lexical por symlink (test_iter30.py:311-327), motivo "não escreve produto" no CA-07.
- Congelado: `ac.py --work campanhas/iter30 oracle freeze` com os 3 arquivos → `202ec9af376b`; `oracle verify` →
  intacto.
- Limites (LACUNAS do oraculista, aceitas): calibração positiva só no CA-08 (skill falsa 0.18.0 → OK); CA-01..CA-07
  calibrados só negativamente (D falham pelo motivo certo + R verdes). Texto do motivo é contrato: CA-01 exige a
  chave e "desliga os hooks ou reaponta o remoto"; CA-03 exige "analis"; CA-07 exige "não escreve produto". CA-08
  mede catálogo e docs, não executa upgrade real de um alvo.
