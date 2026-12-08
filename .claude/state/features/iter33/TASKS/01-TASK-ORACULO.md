# 01-TASK-ORACULO — Oráculo da iter33 (5 CAs), por agente separado

id: 01-TASK-ORACULO
feature: iter33
tipo: ORACULO
grupo: —
agente: oraculista (agente separado; nunca o corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05
depends: —
status: DONE
gate: PASS

## Goal
Escrever `campanhas/iter33/oraculo/ESPEC.md` e `campanhas/iter33/oraculo/test_iter33.py` com uma classe por CA
(`TestCA01`..`TestCA05`), que falham no HEAD e passam quando a feature estiver certa. NÃO tocar em `scripts/`; NÃO
afrouxar o isolamento (o CA-04 é o teste que segura o gabarito fora da cópia).

## Contexto
CA-01..CA-05 do FEATURE.md. Âncoras: `scripts/probes/exam.py:57` (`_history_unsafe`), `:96`, `:169`, `:410`, `:512`;
`scripts/probes/generate.py:237`, `:384-424`, `:571`; `scripts/harness/engine/nomes.json5` (`pastas`). Modelo de
alvo git com `.swarm/` no histórico: `scripts/probes/tests/test_iter4.py:131`.

## Subtasks
1. ESPEC com os 5 CAs, os cenários (alvo com `.swarm/` desta skill em nome legado e de zona; `.swarm/` de outra
   ferramenta; alvo sem git; banco antigo com `history`) e o que cada teste prova.
2. `test_iter33.py` pelo CLI (`cs.py --target … probes generate|exam-pack|check`), com fixtures em diretório
   temporário; CA-05 por leitura do código (nenhum caminho de zona literal no critério; mesma função nos dois lados).
3. Rodar no HEAD: todas as classes vermelhas pelo motivo certo (anotar no Handoff).

## Invariants
- O oráculo não importa nada de `campanhas/` de outra feature; Python 3.9 stdlib; nomes de pessoa/alvo seguem a regra de privacidade.

## Scope IN / OUT
IN: `campanhas/iter33/oraculo/`. OUT: código do produto, testes do pacote.

## Arquivos permitidos
- `campanhas/iter33/oraculo/ESPEC.md`
- `campanhas/iter33/oraculo/test_iter33.py`

## AC
- 5 classes, cada uma vermelha no HEAD pelo motivo do CA; nenhum teste trivial (assert True, só existência de arquivo).

## DoD
- Handoff com a saída vermelha no HEAD; o tech-lead confere e congela com `oracle freeze` (todos os arquivos).

## Verificação
```bash
cd campanhas/iter33/oraculo && python3 -m unittest -v test_iter33 2>&1 | tail -20
```

## Handoff
- Executor: rh-oraculista-01-TASK-ORACULO-1 (general-purpose, model opus; ficha `local/tech-lead/iter33/ficha-01.md`, conferida por `rh.py conferir`). Custo registrado (custo.jsonl: 21 turnos).
- Arquivos: `campanhas/iter33/oraculo/ESPEC.md`, `campanhas/iter33/oraculo/test_iter33.py` (5 classes, 10 testes; CLI real sobre o fixture synth+derive em tempdir; CA-05 por ast).
- No HEAD (relato do oraculista, CONFIRMADO por ele com `git archive HEAD scripts`): FAILED (failures=8), 0 erros — CA-01 banco com history; CA-02 `excluded_no_history` None; CA-03 `none != clone`; CA-05 generate não chama o critério. CA-04 verde no HEAD: controle do isolamento (desvio do AC aceito pelo founder, D-91). Contra o patch de terceiros na árvore: 56 falhas (48 do CA-04) — o oráculo pega o furo.
- Congelado pelo tech-lead: `oracle freeze` c28ae13f5a0d (2 arquivos). Aprovado pelo founder no terminal; `ac.py check intake.3` ok.
- Limites: CA-02 aceita o motivo por texto frouxo ("sem histórico"/"no_history"); CA-05 heurística textual ("nomes"/"pastas") pode reprovar implementação indireta; só `python3` rodado pelo oraculista.
