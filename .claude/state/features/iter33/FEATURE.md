# iter33 — Sondas de histórico só quando a cópia do exame tem histórico

FEATURE-ID: iter33
Nome: Sondas de histórico só quando a cópia do exame tem histórico

## História
Como dono de um alvo cujo histórico git já teve um `.swarm/` de outra ferramenta, quero que o exame guiado só cobre
sha de commit quando a cópia do exame tiver histórico, e que um `.swarm/` alheio não tire esse histórico, para que o
G4 reprove por falta de conhecimento e nunca por uma sonda impossível.

## Problema / Contexto
Uso real (B-111, 2026-12-07): 5 de 6 agentes reprovaram no G4 (território 0,60–0,80 contra 0,85), com 3 a 4 perdas
"sha errado" em 20 sondas por agente; validate.3 `--fast` ⇒ NO-GO. Evidência da E2:
- F1 `scripts/probes/exam.py:60`: qualquer arquivo de `.swarm/`, de qualquer ferramenta, em qualquer commit, desliga
  o histórico da cópia.
- F2 `scripts/probes/generate.py:237`: sondas `history` saem sem saber se a cópia terá histórico.
- F3 `scripts/probes/exam.py:410` e `:512`: a sonda impossível pontua no território (o baseline também erra, então
  não sai como não discriminativa).
- F4 `scripts/probes/generate.py:384-424`: o `pick` já repõe as vagas com os outros tipos.
- F5 `scripts/probes/exam.py:170-175`: o manifesto do exame fica fora do alvo; o ponteiro na `.swarm/` é lido pelo `check`.
- F6: reescrever o histórico do clone muda os shas ⇒ descartado.
- F7 `scripts/harness/engine/nomes.json5` (`pastas`): o layout desta skill (legado e zonas) é a fonte única do que
  entrega resposta.

## Valor de negócio
O veredito GO/NO-GO do `verify` volta a medir os cartões. Um NO-GO falso faz o dono descartar um time bom ou perder
tempo refazendo cartões que já estavam certos.

## Personas / Stakeholders
- dono do alvo (recebe o veredito do verify)
- agente examinado (deixa de ser cobrado pelo impossível)
- founder (mantém o isolamento: o gabarito nunca alcançável por git na cópia)

## Critérios de Aceitação
- **CA-01 — banco sem sonda de histórico quando a cópia não terá histórico (A).** DADO um alvo git em que algum
  commit tocou um caminho do layout desta skill em `.swarm/` (ou um alvo sem git), QUANDO `probes generate` roda,
  ENTÃO o banco não tem sonda `type: history`, cada agente mantém o total de sondas que teria sem o defeito (repostas
  por outros tipos quando há fatos), e o banco grava o motivo (`history_probes: {emitted: false, reason: ...}`).
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA01`
- **CA-02 — sonda de histórico fora do score quando o exame foi sem histórico (B).** DADO um banco antigo com sondas
  `history` e um exame cujo pacote saiu com `history.mode == none`, QUANDO `probes check` pontua, ENTÃO as sondas
  `history` não entram em `score_territory` nem em `score_cross`, o relatório as conta em `excluded_no_history` e
  cita o motivo; o modo é lido do ponteiro na `.swarm/`, nunca do manifesto fora do alvo.
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA02`
- **CA-03 — `.swarm/` de outra ferramenta não tira o histórico (C).** DADO um alvo git cujo histórico tem
  `.swarm/` só com caminhos fora do layout desta skill (ex.: `.swarm/fabrica/plano.md`), QUANDO `exam-pack --out`
  roda, ENTÃO a cópia tem o histórico do alvo (`history.mode == clone`), o `git log` da cópia responde, e o banco
  gerado tem sondas `history` quando há commits de correção.
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA03`
- **CA-04 — o isolamento continua (C).** DADO um alvo git com qualquer caminho do layout desta skill no histórico
  — no nome legado (`.swarm/probes/bank.json5`, `.swarm/facts/…`, `.swarm/team.json5`, `.swarm/cards/…`) ou no
  nome de zona (`.swarm/regeneracao/sondas/…`, `.swarm/projeto/fatos/…`, `.swarm/projeto/time.json5`) — ou com
  nome que coincide com o desta skill, QUANDO `exam-pack --out` roda, ENTÃO `history.mode == none` e a cópia não tem
  nenhum commit.
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA04`
- **CA-05 — uma regra só.** DADO o critério de histórico, QUANDO `generate` e `exam-pack` decidem, ENTÃO os dois
  chamam a mesma função, e a lista de caminhos sai de `nomes.json5` (nenhum caminho de zona copiado no código).
  Prova: `cd campanhas/iter33/oraculo && python3 -m unittest test_iter33.TestCA05`

## RNFs
- RNF-01: Python 3.9+ stdlib; verde em `python3` e `/usr/bin/python3` (o portão roda os dois).
- RNF-02: nenhuma escrita no alvo além do que o fluxo já escreve; o histórico do alvo nunca é reescrito.
- RNF-03: banco gerado antes desta versão continua legível; sem `history_probes` ⇒ tratado como antes.
- RNF-04: VERSION 0.19.1 (correção).

## Edge cases
- alvo sem git: CA-01 (sem sondas history, motivo "alvo sem histórico git").
- `git log` falha no alvo: lado seguro (sem histórico, sem sonda history, motivo gravado).
- caminho de `.swarm/` com nome que coincide com o desta skill, vindo de outra ferramenta: recusa (lado seguro).
- `.swarm` como arquivo (não pasta) no histórico: recusa.
- pool de fatos pequeno: o banco pode ficar curto; o aviso "banco curto" já existente continua.

## Dependências
- nenhuma feature bloqueante (iter31 entregou as zonas e o `nomes.json5`).

## Escopo IN
- critério de histórico (`exam.py`), emissão (`generate.py`), pontuação (`exam.py`), testes do pacote `probes`,
  VERSION.

## Escopo OUT
- limiares do G4, tipos de sonda, reescrita de histórico, guard, motor embutido `.claude/tools/ac/`.

## Escopo de escrita
- `scripts/probes/exam.py`
- `scripts/probes/generate.py`
- `scripts/probes/tests/test_iter33_historico.py`
- `VERSION`
- `scripts/probes/tests/test_probes.py`

## Critério de parada
oráculo iter33 5/5 CAs verdes em python3 e /usr/bin/python3; suítes do produto verdes; 0 `def` removido.

## Métrica de sucesso
No cenário do achado (`.swarm/` de outra ferramenta no histórico): 0 sondas impossíveis no score (hoje 3 a 4 por
agente) e histórico na cópia (hoje nenhum).

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
