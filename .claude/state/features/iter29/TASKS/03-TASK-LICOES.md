# 03-TASK-LICOES — Lições e promoções ilegíveis recusam em vez de virar lista vazia

id: 03-TASK-LICOES
feature: iter29
tipo: CORRECAO
grupo: G2
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-03, CA-04
depends: 01-TASK-ORACULO (o oráculo congelado é a régua da correção)
status: PENDENTE
gate: PENDENTE

## Goal
`load_lessons` e `_load_promotions` distinguem arquivo AUSENTE (lista vazia) de arquivo ILEGÍVEL (erro com o caminho e o
motivo do parse, inclusive 0 bytes); os comandos do `cs-mem` saem com exit 1 e não regravam nada. NÃO mudar o formato
dos arquivos, NÃO tocar o `_read_json` de team/run/facts/manifest (leitores sem escrita, fora do escopo), NÃO mudar o
JSONL tolerante (`read_jsonl`).

## Contexto
CA-03, CA-04. Âncoras: `scripts/memory/mem.py:209-216` (`_read_json` engole `ValueError`), `:798-802`
(`load_lessons`, F4), `:888-890` (`_load_promotions`, F5); as 7 escritas de lições (`:1021`, `:1049`, `:1220`,
`:1241`, `:1314`, `:1370`, `:2138`) e as 3 de promoções (`:885`, `:925`, `:938`); captura automática no
`engine.after_commit` já engole exceção e registra aviso (`engine.py:1640-1647`) — não pode passar a apagar.

## Subtasks
1. Rodar TestCA03/TestCA04 do oráculo congelado contra a cópia e ver os D falharem (RED).
2. Leitura estrita para lições e promoções (erro nomeando arquivo e parse); o `main` do `cs-mem` converte em exit 1.
3. Teste do produto `scripts/memory/tests/test_iter29_licoes.py` (truncado, 0 bytes, ausente; bytes iguais depois).
4. Oráculo TestCA03/04 e as suítes memory/harness nos 2 Pythons (GREEN).

## Invariants
- Recusa nunca escreve: arquivo ilegível byte a byte igual depois de qualquer comando.
- Arquivo ausente segue lista vazia; nenhum `def` removido.

## Scope IN / OUT
IN: leitura estrita de lições e promoções. OUT: consolidate (04), sessão (02), textos.

## Arquivos permitidos
- `scripts/memory/mem.py`
- `scripts/memory/tests/test_iter29_licoes.py`

## AC
- TestCA03 e TestCA04 do oráculo passam nos 2 Pythons; controles R seguem verdes.

## DoD
- Régua seletiva verde; diff só nos Arquivos permitidos; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter29/oraculo && CS_SKILL_DIR=../../../local/work/iter29/codebase-specialists python3 -m unittest test_iter29.TestCA03 test_iter29.TestCA04
```

## Handoff
