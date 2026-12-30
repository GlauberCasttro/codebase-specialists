# 01-TASK-ORACULO — Oráculo das ligações por linguagem (CA-01..CA-10)

id: 01-TASK-ORACULO
feature: iter37
tipo: ORACULO
grupo: —
agente: oraculista (agente separado, contratado por `rh.py ficha`; nunca o corretor)
CA: CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-09, CA-10
depends: —
status: DONE
gate: PASS

## Goal
Escrever `campanhas/iter37/oraculo/ESPEC.md` e `test_iter37.py`: mini-projetos por linguagem com gabarito escrito à mão, rodados pelo
`cs.py scan --no-exec` real da skill sob teste, com as ligações comparadas como conjunto exato. NÃO tocar o produto, NÃO ler
`local/criar-iter37/` (tem o protótipo) nem a cópia do corretor, NÃO depender de rede, compilador ou HOME real.

## Contexto
CA-01..CA-10 e a "Regra de ligação" do FEATURE.md. Falham no HEAD: C# liga pelo namespace (`scripts/scan/l1_graph.py:284`), UTF-16 é
lido vazio (`scripts/scan/context.py:105`), a sonda ensina a regra antiga (`scripts/probes/generate.py:44`).

## Subtasks
1. Escrever a ESPEC: uma linha por teste, tipo D (falha no HEAD) ou R (controle verde no HEAD), com o gabarito e o porquê de cada ligação e de cada ausência.
2. Escrever `test_iter37.py` (TestCalibracao + TestCA01..TestCA10) com a skill de `CS_SKILL_DIR` (padrão: raiz do projeto), repositório temporário e `CS_FABRICA_DIR` próprios; em CA-09, o mapa da 0.22.0 fica gravado no oráculo.
3. Onde a linguagem tem ferramenta na máquina, conferir à parte que o mini-projeto compila, e anotar na ESPEC onde não deu para conferir.
4. Rodar no HEAD nos 2 Pythons e registrar: D vermelhos, R verdes, 0 ERROR.

## Invariants
- Só escreve em `campanhas/iter37/oraculo/`.
- Nenhum teste é pulado; o oráculo decide pelo conjunto de ligações e pelos campos do mapa, não pelo texto de mensagem.
- O nome do campo que conta os ambíguos é fixado na ESPEC: `ambiguous` no mapa, um número por linguagem.

## Scope IN / OUT
IN: ESPEC e testes. OUT: produto, testes do produto, oráculos antigos.

## Arquivos permitidos
- `campanhas/iter37/oraculo/ESPEC.md`
- `campanhas/iter37/oraculo/test_iter37.py`

## AC
- No HEAD: todos os D vermelhos, todos os R verdes, 0 ERROR, 0 pulado, nos 2 Pythons; cada linguagem com ao menos um caso de nome repetido e um de nome só em texto ou comentário.

## DoD
- O tech-lead confere por snapshot que só os 2 arquivos mudaram e congela com `oracle freeze` (os 2 arquivos).

## Verificação
```bash
cd campanhas/iter37/oraculo && python3 -m unittest test_iter37 ; /usr/bin/python3 -m unittest test_iter37
```

## Handoff
- Executor: oraculista (general-purpose, opus), agente separado; não abriu `local/criar-iter37/`, `local/criar-iter36/` nem
  `local/work/` (conferido no registro de chamadas dele).
- Arquivos: `campanhas/iter37/oraculo/ESPEC.md` e `test_iter37.py`; snapshot do tech-lead: só esses 2 mudaram.
- No HEAD ebdf19c, rodado pelo tech-lead: 132 testes, 100 D vermelhos, 32 R verdes, 0 erro, 0 pulado, em python3 (6,6 s) e
  /usr/bin/python3 (12,5 s). Privacidade: 0.
- Conferência independente do tech-lead: gabaritos C# iguais aos da ferramenta própria com o compilador (34/34 e 48/48); Go, Kotlin,
  PHP, Ruby e Rust lidos linha a linha (Go, Kotlin e PHP sem compilador na máquina).
- Decisões do tech-lead sobre as contestações: (1) arquivo do meio de uma cadeia de reexportação não ganha ligação; (2) dois
  `export *` com o mesmo nome é o caso ambíguo de TS/JS; (3) import dentro de comentário não liga também em JavaScript: a regra de
  ligação vence o "idêntico" do CA-09 nesse caso, que o oráculo não testa em JS (o corretor da 05 testa); (4) caso ambíguo = par
  (arquivo que cita, nome); (5) C# usa o projeto (`.csproj`) para decidir nome repetido; (6) declaração sob `#if` conta; (7) Rust:
  `pub use` e segmentos do meio ficam livres.
- Limites: tempo na cobaia e projetos reais não são medidos pelo oráculo; igualdade entre os 2 Pythons também não (o corretor testa);
  os 3 testes de linha da evidência em C# não tiveram a viabilidade provada por execução.
- Correção posterior do oraculista (relato dele, não repetido pelo tech-lead): o Kotlin foi conferido com o compilador 2.4.21 achado no
  cache do Gradle; os projetos compilam e o `jdeps` dá as 13 ligações do gabarito. A linha 307 da ESPEC diz "não conferido" e fica
  assim: é só texto, e o oráculo está congelado. Sem compilador seguem Go e PHP.
