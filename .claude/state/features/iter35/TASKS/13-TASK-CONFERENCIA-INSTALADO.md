# 13-TASK-CONFERENCIA-INSTALADO — Conferência do instalado com a regra do pacote e varredura de nomes internos (B-130)

id: 13-TASK-CONFERENCIA-INSTALADO
feature: iter35
tipo: CORRECAO
grupo: G3
agente: corretor
CA: CA-09
depends: 01-TASK-ORACULO (o oráculo congelado é a régua)
status: DONE
gate: PASS

## Goal
A conferência do instalado em `.claude/tools/_comum.sh` passa a aceitar e recusar exatamente o que `package_validar.py` aceita e recusa (aceita `scripts/<pkg>/tests` e `evals/reference`; recusa `.claude`, `campanhas`, `local`, `tests/` na raiz, `evals/tests` e `evals/` solto). `test_harness_dev.py` ganha o teste dessa regra e um teste que roda a varredura de nomes internos sobre a árvore empacotada. Além disso (D-103), `portao.sh` exporta `CS_FABRICA_DIR` para um temporário dentro de `local/portao-<feature>/` (apagado no fim), para que nenhum oráculo nem suíte grave a fábrica no HOME real. NÃO mexer em `publicar_regras.py` nem `package.sh` (mecanismo do pacote: se precisar, BLOCKED e escalar); NÃO tocar o produto.

## Contexto
CA-09 (D-101, D-102). Âncoras: `.claude/tools/_comum.sh:79-80` (find por nomes `tests`/`evals` em qualquer nível), `.claude/tools/package_validar.py:26-38` (a regra certa, da iter34/B-113). Sintoma: `instalar.sh --check` sai 1 com a 0.20.0 correta; a limpeza real (PACOTE_INTERNOS) só acusou `scripts/doctests/tests/test_iter31_docs.py:27` no /install.

## Subtasks
1. Trocar o `find` de `_comum.sh:79-80` por uma conferência com a mesma regra do `package_validar.py` (de preferência chamando-o, para não haver duas fontes).
2. Teste em `test_harness_dev.py`: árvore sintética de pacote aceita `scripts/x/tests` e `evals/reference`, recusa os 6 casos internos — pela conferência do instalado e pelo `package_validar.py`, com o mesmo veredito.
3. Teste em `test_harness_dev.py`: a varredura de nomes internos roda sobre uma árvore empacotada sintética e acusa um teste que cita documento interno.
4. `portao.sh`: `export CS_FABRICA_DIR=<portao-dir>/fabrica` antes de rodar suítes e oráculos, e remoção no fim; teste em `test_harness_dev.py` que roda o portão de um repo temporário com um oráculo que grava em `$CS_FABRICA_DIR` e confere que a escrita caiu sob `portao-<f>/` (e não no HOME).
5. `scripts/doctests/tests/test_iter31_docs.py`: reconhecer os documentos históricos numerados pelo prefixo `docs/12-`, sem escrever o nome do arquivo, para que a árvore empacotada não cite nome interno (D-104), sem mudar o comportamento do teste. Fecha com a suíte harness-dev verde nos 2 Pythons, a suíte doctests verde e o oráculo TestCA09 verde.

## Invariants
- Uma regra só para "pasta interna" (o `package_validar.py`); a conferência do instalado não diverge dela.
- Sem efeito no produto nem no pacote gerado.

## Scope IN / OUT
IN: conferência do instalado, isolamento da fábrica no portão e seus testes; o teste `scripts/doctests/tests/test_iter31_docs.py`, que é o único arquivo do produto que cita um documento numerado pelo nome (D-104). OUT: o resto do produto; `publicar_regras.py`; `package.sh`; `dist/`.

## Arquivos permitidos
- `.claude/tools/_comum.sh`
- `.claude/tools/tests/test_harness_dev.py`
- `.claude/tools/portao.sh`
- `scripts/doctests/tests/test_iter31_docs.py`

## AC
- Oráculo `test_iter35.TestCA09` verde; `test_harness_dev.py` verde nos 2 Pythons; contra o `dist/` 0.20.0, a conferência do instalado aceita; um portão de teste não cria nada em `~/.codebase-specialists`.

## DoD
- Régua seletiva verde; revisor APPROVED; Handoff preenchido.

## Verificação
```bash
python3 -m unittest .claude/tools/tests/test_harness_dev.py && /usr/bin/python3 -m unittest .claude/tools/tests/test_harness_dev.py && cd campanhas/iter35/oraculo && python3 -m unittest test_iter35.TestCA09
```

## Handoff
- **Executores** (Claude Code · general-purpose; o `model` foi passado pelo tech-lead):
  - ciclo 1, sonnet: subtasks 1–4. Parou BLOCKED porque o oráculo acusou `scripts/doctests/tests/test_iter31_docs.py:27`, que estava fora da lista de arquivos. A D-104 pôs esse arquivo na task.
  - rodada 2, sonnet: subtask 5, o prefixo `docs/12-`.
  - rodada 3, sonnet: o portão acusa pasta nova em `~/.codebase-specialists` e fica VERMELHO. Isso entra no Goal: nenhuma suíte grava a fábrica no HOME.
  - rodada 4, sonnet: corrigiu os MENORES 1 e 2 do revisor. Mesmo assim, introduziu a regressão do `grep -E 'skipped='"$OUT"`, que o tech-lead achou no diff.
  - ciclo 2, opus: restaurou a linha e acrescentou um teste que falha sem ela.
- **Arquivos:**
  - `.claude/tools/_comum.sh`: a conferência do instalado usa `package_validar.vazamentos`, uma fonte só, e falha alto se o python falhar.
  - `.claude/tools/portao.sh`: `CS_FABRICA_DIR="$G/fabrica"`, apagado no fim. Compara `~/.codebase-specialists` antes e depois e mostra `FABRICA NO HOME` quando aparece pasta nova ou quando a pasta não se deixa listar. Nunca apaga nada no HOME.
  - `.claude/tools/tests/test_harness_dev.py`: 5 testes novos, de 80 para 85.
  - `scripts/doctests/tests/test_iter31_docs.py`: `HISTORICO_PREFIXOS = ("docs/12-",)`. O nome do documento interno saiu do produto.
- **CA-09 PASS:**
  - oráculo `test_iter35.TestCA09` 4/4 em `python3` e em `/usr/bin/python3`;
  - `instalar.sh --check` da cópia contra o `dist/` 0.20.0 sai 0 ("instalação em dia");
  - com o `_comum.sh` do HEAD, a mesma conferência sai 1 e acusa `./evals ./scripts/doctests/tests ...`, que é o sintoma do B-130.
- **Régua (tech-lead, na cópia, `e2e.py rodar`):**
  - harness-dev: 85 OK em `python3` e em `/usr/bin/python3`;
  - doctests: 26 OK, com 1 skip no `/usr/bin/python3`, igual à base;
  - guard-privacidade: 0 achados nos 4 arquivos.
- **Revisão:**
  - revisor isolado (sonnet) sobre a rodada 3: APPROVED, com 3 MENORES. O 1 e o 2 foram corrigidos; o 3 fica como ressalva: o `rm -rf "$CS_FABRICA_DIR"` só roda no fim normal, e numa saída antecipada sobra uma pasta em `local/portao-<f>/fabrica`.
  - revisor isolado (sonnet) sobre o delta das rodadas 4–5: APPROVED, sem findings.
  - Os dois revisores são instâncias distintas dos executores, e o snapshot confirmou que nenhum escreveu.
- **Limites:**
  - o ramo "não consegui listar `~/.codebase-specialists`" está certo por leitura, mas nenhum teste o executa;
  - a detecção só vê entradas de primeiro nível de `~/.codebase-specialists`;
  - **o portão da feature fica VERMELHO** enquanto as tasks 07, 08 e 09 não corrigirem o `_env()` dos três testes do produto que tiram o `CS_FABRICA_DIR` (ver o Handoff da 02). É o comportamento esperado.
