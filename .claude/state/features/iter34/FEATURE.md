# iter34 — O pacote instalado fecha o próprio ciclo sem furar o guard

FEATURE-ID: iter34
Nome: O pacote instalado fecha o próprio ciclo sem furar o guard

## História
Como dono de um alvo que instalou o codebase-specialists, quero instalar, validar, commitar e trabalhar no fluxo do
harness sem `--no-verify`, kill-switch ou gate que não mede, para que o harness proteja o projeto em vez de ser
contornado no primeiro dia.

## Problema / Contexto
Uso real do pacote 0.19.0 num alvo .NET (8 achados, E2 F1–F9):
- o verify do pacote instalado roda `unittest discover -s tests` (`scripts/verify/gates.py:60`), mas o pacote tira
  todo `*/tests/*` (`.claude/tools/package.sh:50`) e não leva `evals/` (`scripts/probes/antitemplate.py:18`) ⇒ 9 gates
  + G3 sem medição (B-113);
- o pre-agent exige id BRIEFED (`scripts/harness/engine/guard.py:487`) também para baseline/exame do validate (B-116);
- o primeiro commit pós-init é barrado: aprovações são zona de estado nunca atestável (`attest.py:35`), docs semeados
  ficam fora de ATTESTABLE_PREFIXES (`attest.py:31`) e o `check-diff` ignora `CS_GUARD_OFF` (`guard.py:890`) (B-118;
  no alvo o dono commitou com `--no-verify`);
- task `--rapida` não cria item de árvore (`cmds.py:295`) ⇒ `_accepted_still_open` (`guard.py:770`) nunca abre a
  janela de commit nem o fechar acha o item (B-119);
- `revisar` recusado não deixa rastro e o relatório da sessão não alerta (`engine.py:746`; fechar sem review em
  classe trivial/pequena é o desenho) (B-120);
- `git restore --staged` é tratado como reescrita da árvore (`bashscan.py:34`, `:576`) (B-121);
- o fechar orienta `git add .swarm` "antes do commit" (`state.py:474`), invertendo a ordem aceitar → commit → fechar
  (B-122);
- o architect só reivindica arquivos existentes (`scripts/team/derive.py:102`): repo sem `docs/` ⇒ architect sem
  território e só leitura (`derive.py:436`); o founder decidiu que o arquiteto escreve ADRs (B-115).

## Valor de negócio
Cada contorno do guard no primeiro dia ensina o dono a contornar sempre; um gate que não mede aprova qualquer coisa.
Fechar estes 8 itens é a diferença entre harness instalado e harness usado.

## Personas / Stakeholders
- dono do alvo (instala, commita, aprova)
- agente principal do alvo (conduz o fluxo; recebe recusa ou orientação)
- architect do alvo (passa a escrever ADRs sempre)
- founder (decide a fábrica)

## Critérios de Aceitação
- **CA-01 — verify do pacote mede.** DADO o pacote gerado por `package.sh` instalado num alvo sintético, QUANDO roda o
  verify, ENTÃO G3, G9–G12 e G14–G16 executam suítes reais (nenhum "no tests"/ausente) e o pacote leva
  `scripts/*/tests/` e `evals/reference/`.
  Prova: `python3 -m unittest test_iter34.TestCA01`
- **CA-02 — baseline/exame do validate despacha sem furar o guard.** DADO um alvo com o guard instalado em validate,
  QUANDO o principal despacha o baseline/exame pela faixa da fábrica, ENTÃO o pre-agent libera com registro próprio no
  ledger; despacho de agente do time sem BRIEFED segue barrado.
  Prova: `python3 -m unittest test_iter34.TestCA02`
- **CA-03 — primeiro commit pós-init passa sem kill-switch.** DADO um alvo recém-instalado, QUANDO o commit leva só o
  harness emitido + aprovações + docs semeados atestados, ENTÃO o `check-diff --staged` passa; commit que mistura
  produto segue barrado; `CS_GUARD_OFF=1` no `check-diff` libera e registra no ledger (fora do modo autônomo).
  Prova: `python3 -m unittest test_iter34.TestCA03`
- **CA-04 — task `--rapida` fecha e commita.** DADO uma sessão trivial com task `--rapida` aceita, QUANDO commita o
  allowed_path e depois fecha, ENTÃO o commit passa e o `fechar` encontra o item.
  Prova: `python3 -m unittest test_iter34.TestCA04`
- **CA-05 — revisão recusada aparece.** DADO uma sessão em que `sessao revisar` foi recusado, QUANDO gera o relatório,
  ENTÃO a recusa consta no ledger e o relatório alerta "revisão tentada e recusada"; classe com `final_review` segue
  exigindo PASS.
  Prova: `python3 -m unittest test_iter34.TestCA05`
- **CA-06 — `restore --staged` liberado só no índice.** DADO o principal, QUANDO roda `git restore --staged X`, ENTÃO
  o pre-bash libera; `git restore X` ou `--staged --worktree` segue barrado; subagente segue sem git.
  Prova: `python3 -m unittest test_iter34.TestCA06`
- **CA-07 — orientação na ordem certa.** DADO uma task aceita, QUANDO o `aceitar` e o `fechar` imprimem orientação,
  ENTÃO o aceitar diz "commite o produto agora, depois feche" e cita `--resumo` obrigatório; o fechar diz que o commit
  seguinte leva só o estado movido; nenhuma das duas manda commitar o produto depois do fechar.
  Prova: `python3 -m unittest test_iter34.TestCA07`
- **CA-08 — architect sempre escreve ADRs.** DADO um repo sem `docs/`, QUANDO o time é derivado, ENTÃO o architect tem
  território `docs/adr/**` e tools de escrita (Write, Edit).
  Prova: `python3 -m unittest test_iter34.TestCA08`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3`.
- RNF-02: nenhuma faixa nova libera produto: toda liberação é por atestado sha, por estado do quadro ou registrada no
  ledger.
- RNF-03: modo autônomo segue ignorando `CS_GUARD_OFF`.

## Edge cases
- atestado forjado (sha diferente do staged) ⇒ barra.
- `restore --staged` com pathspec fora do índice ⇒ continua sendo só índice.
- `--rapida` em sessão de classe não trivial ⇒ segue recusado (`cmds.py:282`).
- pacote sem `evals/reference` (versão antiga) ⇒ G3 NOT_RUN, nunca PASS.

## Dependências
- iter33 ativa: a iter34 NÃO toca `scripts/probes/exam.py`, `generate.py` nem `VERSION` (o bump é da iter33; o desta sai no fechamento, depois dela).
- B-117, B-114, B-123 (+B-112) fora (E1); B-123/B-112 seguem para feature própria (D-92).

## Escopo IN
- os 8 itens B-113, B-115, B-116, B-118, B-119, B-120, B-121, B-122 e seus testes.

## Escopo OUT
- `scripts/probes/**`, poda do alvo (B-123/B-112, D-92), B-117, B-114, o motor embutido `.claude/tools/ac/`,
  reescrever guard ou modelo em árvore.

## Escopo de escrita
- `.claude/tools/package.sh`
- `.claude/tools/package_validar.py`
- `scripts/verify/gates.py`
- `scripts/harness/engine/guard.py`
- `scripts/harness/engine/attest.py`
- `scripts/harness/engine/cmds.py`
- `scripts/harness/engine/engine.py`
- `scripts/harness/engine/bashscan.py`
- `scripts/harness/engine/state.py`
- `scripts/harness/engine/session.py`
- `scripts/team/derive.py`
- `scripts/harness/tests/test_iter34_*.py`
- `scripts/team/tests/test_iter34_*.py`

## Critério de parada
oráculo 8/8 CAs verdes em python3 e /usr/bin/python3; suítes do produto e harness-dev verdes; 0 `def` removido.

## Métrica de sucesso
8 de 8 contornos do relato real eliminados (hoje 0 de 8); 9 gates + G3 medindo no pacote instalado (hoje 0 de 10).

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
