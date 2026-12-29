# 01-TASK-ORACULO — Oráculo do guard que recusa o que não entende (CA-01..CA-10)

id: 01-TASK-ORACULO
feature: iter32
tipo: ORACULO
grupo: —
agente: oraculista (agente separado, contratado por `rh.py ficha`; nunca o corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: —
status: DONE
gate: PASS

## Goal
Escrever `campanhas/iter32/oraculo/ESPEC.md` e `test_iter32.py`: um teste por forma da E2, pelo guard REAL
(`scripts/harness/engine/guard.py pre-bash`/`pre-write` da skill sob teste, por subprocesso) nos 2 atores, que falha
no HEAD 2e98677 onde a forma passa e passa onde a feature recusa; mais os controles (forma direta recusada) e a lista de
uso legítimo do CA-10, com o veredito do HEAD gravado no oráculo. NÃO tocar o produto, NÃO ver a cópia do corretor,
NÃO depender de rede nem do HOME real.

## Contexto
CA-01..CA-10 do FEATURE.md. Base medida: `local/criar-iter32/medir.py` e `medicao-head.tsv` (57 formas + 11
controles; 50 passam). Âncoras: `bashscan.py:26`, `:32`, `:567`, `:587`, `:687`, `:822`, `:966`, `:980`, `:995`,
`:1015`; `guard.py:333`, `:347`, `:390`; `hcore.py:724`, `:735`.

## Subtasks
1. Ler o FEATURE.md e a E2; escrever a ESPEC (um teste por forma, tipo D = falha no HEAD, R = controle/legítimo verde
   no HEAD) com o comando e o veredito esperado por ator.
2. Escrever `test_iter32.py` (TestCalibracao + TestCA01..TestCA10) usando a skill de `CS_SKILL_DIR` (padrão: a raiz do
   projeto), repo temporário próprio, `HOME` em tempdir; CA-09 confere o disco (pula com motivo se diferenciar caixa).
3. Rodar no HEAD nos 2 Pythons e registrar: D vermelhos, R verdes, 0 ERROR; tempo de `pre-bash` medido (RNF-03).

## Invariants
- Só escreve em `campanhas/iter32/oraculo/`. Nenhum arquivo do produto muda.
- O oráculo decide pelo exit do hook (0 passa, 2 recusa), não pelo texto da mensagem.

## Scope IN / OUT
IN: ESPEC e testes do oráculo. OUT: produto, testes do produto, oráculos antigos.

## Arquivos permitidos
- `campanhas/iter32/oraculo/ESPEC.md`
- `campanhas/iter32/oraculo/test_iter32.py`

## AC
- No HEAD: todos os D vermelhos, todos os R verdes, 0 ERROR, nos 2 Pythons; uma linha da ESPEC por teste.

## DoD
- Tech-lead confere por snapshot que só os 2 arquivos mudaram e congela com `oracle freeze` (os 2 arquivos).

## Verificação
```bash
cd campanhas/iter32/oraculo && python3 -m unittest test_iter32 ; /usr/bin/python3 -m unittest test_iter32
```

## Handoff
- Executor: oraculista separado (general-purpose · opus), contratado por `rh.py ficha` (`local/tech-lead/iter32/01-TASK-ORACULO/ficha-oraculista.txt`). Não viu cópia do corretor.
- Contratado: oraculista (general-purpose, opus) · iter32 aberta sem oráculo congelado: quem testa não constrói · resultado: ESPEC + 589 testes, aceitos na conferência do tech-lead.
- Arquivos: `campanhas/iter32/oraculo/ESPEC.md` e `campanhas/iter32/oraculo/test_iter32.py` (TestCalibracao + TestCA01..TestCA10; guard real por subprocesso, 2 atores, HOME em tempdir).
- Base no HEAD df51edf (produto igual ao de 2e98677), rodada pelo tech-lead (`head-py3.txt`, `head-usrbin.txt` na pasta da ficha): `python3` 3.13 → RC 1, Ran 589, failures=411 (uma por ator), errors=0, 20 s; `/usr/bin/python3` 3.9 → RC 1, as mesmas contagens, 63 s. São 251 métodos D vermelhos e 338 R verdes, iguais nos 2 Pythons; nenhuma falha é de R.
- D por CA: CA01 13, CA02 18, CA03 8, CA04 16, CA05 68, CA06 70, CA07 16, CA08 11, CA09 31, CA10 0 (trava de uso legítimo, 151 R).
- Calibração repetida pelo tech-lead (`calibrar.sh`): guard que sempre sai 0 → 251 D e 200 R vermelhos; guard que sempre sai 2 → 193 R vermelhos, entre eles 151/151 do CA-10. O oráculo reprova "recusa tudo".
- Cobertura (`cobertura.py`): 68/68 linhas de `medicao-head.tsv` presentes, com o mesmo veredito por ator.
- Escopo por snapshot (`vivo.json`): só os 2 arquivos (mais `custo.jsonl`, do tech-lead); privacidade 0 achados.
- Congelado: `oracle freeze` 09525a57b476 (ESPEC.md + test_iter32.py); `oracle verify` intacto.
- Interpretações aceitas pelo tech-lead (ESPEC, "Contratos que o oráculo fixa"): flag de LISTA repetida segue como no HEAD, a recusa do CA-08 vale para flag de valor único; CA-07 pela letra (qualquer variável no caminho do script, inclusive `$HOME` e `for`); CA-02 vale para programa qualquer antes do git.
- Limites: motivo da recusa (RNF-02, "antes de julgar o id") e erro interno do guard (também sai 2) ficam para a revisão; RNF-04 fica para as suítes; D do CA-09 pulam em disco que diferencia maiúsculas; não provado por execução que os 251 D e os 338 R são satisfazíveis juntos.
- Pendência para o founder: formas vizinhas que passam no HEAD e nenhum CA cobre (ESPEC, seção própria).
