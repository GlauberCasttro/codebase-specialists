# HISTORICO — feature iter33

<!-- APPEND-ONLY: [NOTA] | [PASS] | [REJECT]; escrito pelo feature.py e pelo tech-lead, em série -->

## [NOTA] 2026-12-07T20:18:12-0300 — Abertura da feature iter33
- campanha: campanhas/iter33 (ac.py init; escopo: scripts/probes/exam.py, scripts/probes/generate.py, scripts/probes/tests/test_iter33_historico.py, VERSION)
- tasks: 6 · primeira: 01-TASK-ORACULO
- investigação aprovada (E2):

    # E2 — Investigação medida
    
    Inventário (grep -c "history", 2026-12-07): `scripts/probes/exam.py` 4 · `scripts/probes/generate.py` 6 · `scripts/probes/tests/test_iter4.py` 5 · `scripts/probes/tests/test_probes.py` 2 · `campanhas/iter16/oraculo/test_uso_real.py` 8 = 25. Chamadas de `_history_unsafe`/`copy_for_exam` fora da definição: 2 (ambas em `scripts/probes/exam.py`). Camadas de nomes da `.swarm/`: `scripts/harness/engine/nomes.json5` seção `pastas` (33 entradas legado → zona).
    
    Classificação (25): muda 6 — `exam.py:57` (critério do histórico), `exam.py:96` (uso), `exam.py:169` (manifesto: motivo + modo também no ponteiro), `exam.py:410` (pontuação da sonda history), `generate.py:237` (emissão), `generate.py:571` (gerar consulta o critério; conta como linha de `generate`, fora do grep). Não muda 17 — `generate.py:4/5/18/49` (lista de tipos), `test_probes.py` 2, `test_iter4.py` 5 (os testes existentes continuam valendo; ganham irmãos), `test_uso_real.py` 8. Congelado 2 — o oráculo iter16 (U4) só lê sondas `history` de um repo SEM `.swarm/` no histórico: continua valendo.
    
    Exclusões: não medi o alvo real do achado (fora desta máquina; só o relato: commit `110a70c`, `.swarm/` da fábrica v8). Não varri o `evals/` (o `HIST` do `check_run.py:1427` mede o texto dos agentes, não as sondas). Não medi o custo de `git log --all --name-only -- .swarm` em repositório grande (hipótese: proporcional ao número de commits que tocam `.swarm/`, não ao repo inteiro).
    
    Achados:
    - F1 `scripts/probes/exam.py:60`: `_history_unsafe` usa `git log --all -1 -- .swarm`: qualquer arquivo em `.swarm/`, de qualquer ferramenta, em qualquer commit, desliga o histórico.
    - F2 `scripts/probes/generate.py:237`: sondas `history` saem de `fix_commits()` sem saber se a cópia terá histórico; `generate.py:571` não consulta o alvo para isso.
    - F3 `scripts/probes/exam.py:410`: `history` pontua por sha no texto; `exam.py:512` só exclui `discriminative is False`, e o baseline também erra ⇒ a sonda impossível fica no score do território.
    - F4 `scripts/probes/generate.py:384-424` (`pick`): o preenchimento já é round-robin por tipo até `TOTAL`; pool `history` vazio ⇒ as vagas vão para os outros tipos SEM código novo. A reposição da E1 (P2) sai de graça; só falta o motivo no banco.
    - F5 `scripts/probes/exam.py:170-175`: o manifesto `exam.json5` (com `history.mode`) fica FORA do alvo (`--out`), mas o ponteiro `<agente>.exam-copy.json5` fica na `.swarm/` e é lido no `check`/sanitize (`exam.py:180-195`). Para B, gravar o `history` no ponteiro: o `check` sabe o modo sem confiar num arquivo que o examinado pode escrever.
    - F6 (descarta a alternativa da E1, P1): reescrever o histórico do clone (`filter-repo`, ausente nesta máquina; `filter-branch`, presente no git 2.54 com aviso) MUDA o sha de todo commit depois do primeiro com `.swarm/` ⇒ o gabarito das sondas `history` (sha do alvo, `generate.py:240`) deixa de bater. Medido: descartada.
    - F7 `scripts/harness/engine/nomes.json5` (`pastas`): quase tudo que esta skill grava na `.swarm/` entrega resposta — `facts`/`projeto/fatos` (a fonte do gabarito), `knowledge`, `probes`/`regeneracao/sondas`, `panel`, `cards`, `evidence`, `team.json5`. Uma lista "do que é inofensivo" nunca liberaria o `.swarm/` de outra ferramenta (o caso real). Proposta para C: recusar o histórico quando algum commit tocou um caminho de `.swarm/` que casa com o layout DESTA skill, nos dois nomes (legado e zona, tirados do `nomes.json5`, fonte única), mais `.swarm/` com caminho não analisável; qualquer outro caminho (outra ferramenta) libera o clone. Colisão de nome com outra ferramenta ⇒ recusa (lado seguro). Isto ajusta a recomendação da E1 (P1): "lista do que entrega resposta, derivada do mapa de nomes" no lugar de "tudo que não for inofensivo".
    - F8 (risco de C): a cópia clona TODO o histórico (`--all`); um `.swarm/` de outra ferramenta liberado aparece no `git log`/`git show` da cópia. Não entrega gabarito (não é desta skill), mas é ruído; aceitar e registrar no manifesto quais caminhos foram vistos.
    
    Enforcement existente: `scripts/probes/tests/test_iter4.py:131` (`test_specialists_in_history_never_reaches_the_copy`) prova que `.swarm/` desta skill no histórico ⇒ `history.mode == none` — continua obrigatório. `test_iter4.py:95` prova o clone sem `.swarm/`. Nada prova: (a) banco sem `history` quando a cópia não terá histórico; (b) `check` sem `history` no score nesse caso; (c) `.swarm/` de outra ferramenta liberando o clone. O oráculo da iter16 (U4) cobre só a forma da pergunta `history`.

## [PASS] 01-TASK-ORACULO — 2026-12-08T10:13:14-0300
- status: DONE · gate: PASS
- oráculo congelado c28ae13f5a0d; aprovado pelo founder

## [NOTA] 02-TASK-CRITERIO-HISTORICO — 2026-12-08T10:13:24-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 02-TASK-CRITERIO-HISTORICO — 2026-12-08T10:23:00-0300
- status: DONE · gate: PASS
- régua PASS 2 Pythons; revisor APPROVED com 5 ressalvas MENOR

## [NOTA] 03-TASK-EMISSAO-SEM-HISTORICO — 2026-12-08T10:23:14-0300
- status: IN_PROGRESS · gate: PENDENTE

## [PASS] 03-TASK-EMISSAO-SEM-HISTORICO — 2026-12-08T19:49:23-0300
- status: DONE · gate: PASS

## [PASS] 04-TASK-PONTUACAO-SEM-HISTORICO — 2026-12-08T19:59:14-0300
- status: DONE · gate: PASS
