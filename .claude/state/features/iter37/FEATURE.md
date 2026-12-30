# iter37 — O scan acha sozinho as ligações certas, em qualquer linguagem

FEATURE-ID: iter37
Nome: O scan acha sozinho as ligações certas, em qualquer linguagem (B-150)

## História
Como dono de um projeto em qualquer linguagem que o scan lê, quero que o mapa de dependências mostre só ligações que existem no
código, sem precisar instalar nada, para que o time de agentes não decida em cima de dependência inventada.

## Problema / Contexto
O L1 decide a ligação pelo import. Onde o import nomeia um pacote ou namespace, e não um arquivo, ele erra
(`scripts/scan/l1_graph.py:284` em C#). Medido em 2026-12-30:
- C#, cobaia .NET: 1692 das 2408 ligações não existem (70%) e só 72% das reais aparecem; em outros três repositórios, de 50% a 77%
  são erradas.
- Mini-projetos com resposta escrita à mão: Go liga ao pacote inteiro; Go, Java, Kotlin, PHP, Ruby e Rust perdem o uso sem import;
  TypeScript para no arquivo que só reexporta; Python acerta.
- Arquivo em UTF-16 é lido vazio (`scripts/scan/context.py:105`): 177 de 230 num repositório.
- Protótipo só em Python, sem programa externo: 970 das 991 ligações da cobaia (97,9%), 6 erradas, 5 s.

Decisões travadas (founder, 2026-12-30): "A questao é o scan que faz as ligacoes serem autosufucuiente para qualquer linguegem" e
"simmm" para: nenhum programa externo no produto; um motor único com regras por linguagem; as oito linguagens juntas; UTF-16 junto.
Substituem as decisões da E1 e da E2 de usar o compilador do SDK, inclusive com `--no-exec`. O compilador fica só como conferência no
desenvolvimento.

Regra de ligação, igual para todas: A → B existe quando o texto de A cita ou usa algo declarado em B.
- Import que nomeia um arquivo ou um tipo já é citação. Import de pacote ou namespace inteiro, sozinho, não é.
- Na dúvida entre dois destinos, o scan não liga e conta o caso como ambíguo.

## Valor de negócio
Arquivos centrais, componentes, territórios dos agentes e sondas saem deste mapa. Ligação falsa ou ausente entorta tudo isso.

## Personas / Stakeholders
- founder e dono do projeto analisado (lê o mapa e aprova o time)
- agentes do time gerado (consultam o mapa e respondem às sondas)

## Critérios de Aceitação
- **CA-01 — C#: só ligação real.** DADO um projeto C# com gabarito escrito à mão (tipo do mesmo namespace, tipo aninhado, nome igual em
  dois namespaces ou em dois tipos aninhados, extensão, membro de enum com nome de tipo, `using` sem uso, nome igual a um pedaço do
  namespace, dois projetos com `Program.cs`), QUANDO o scan roda, ENTÃO as ligações C# são exatamente as do gabarito.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA01`
- **CA-02 — C#: uso sem escrever o tipo.** DADO um projeto C# em que o arquivo usa membros por `var`, retorno de método, genérico,
  herança, `await`, LINQ e lambda, QUANDO o scan roda, ENTÃO essas ligações aparecem e nenhuma fora do gabarito.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA02`
- **CA-03 — Go, Java, Kotlin e PHP.** DADO um projeto de cada com gabarito (mesmo pacote sem import, import de pacote inteiro com um só
  tipo usado, nome repetido em dois pacotes, nome só em texto ou comentário), QUANDO o scan roda, ENTÃO as ligações são exatamente as do
  gabarito.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA03`
- **CA-04 — Ruby, Rust e TypeScript.** DADO um projeto de cada com gabarito (constante Ruby sem `require`, caminho `crate::` sem `use`,
  importação que passa por um ou dois arquivos que reexportam, nome repetido), QUANDO o scan roda, ENTÃO as ligações são exatamente as do
  gabarito; em TypeScript o arquivo que reexporta continua ligado.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA04`
- **CA-05 — Autossuficiente.** DADO um PATH sem nenhum compilador ou SDK e, em outra rodada, com imitações que deixam rastro se forem
  chamadas, QUANDO o scan roda com `--no-exec`, ENTÃO o mapa é o mesmo nas duas, nenhum rastro aparece e nada no projeto muda por causa
  do mapa.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA05`
- **CA-06 — Dúvida é declarada.** DADO um nome que pode ser de dois arquivos sem como decidir, QUANDO o scan roda, ENTÃO nenhuma das duas
  ligações é criada e o mapa e um fato dizem quantos casos ficaram ambíguos, por linguagem.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA06`
- **CA-07 — UTF-16 é lido.** DADO arquivos de código em UTF-16 (LE e BE, com BOM) e um binário de verdade, QUANDO o scan roda, ENTÃO os
  UTF-16 entram no mapa como a versão UTF-8 deles e o binário continua ignorado.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA07`
- **CA-08 — A sonda ensina a regra nova.** DADO um projeto em cada linguagem corrigida, QUANDO as sondas de dependência são geradas,
  ENTÃO o critério escrito diz o que conta e o que não conta como ligação e o gabarito segue essa regra.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA08`
- **CA-09 — O resto não muda.** DADO projetos em Python, JavaScript sem reexportação, Vue, Svelte e shell, QUANDO o scan roda, ENTÃO o
  mapa deles é idêntico ao da 0.22.0; em todas as linguagens o formato das ligações e os imports externos seguem os mesmos, e em C# a
  linha da evidência é a do `using` do namespace de destino quando ele existe, ou a do primeiro uso.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA09`
- **CA-10 — Quem já usa recebe o mapa novo.** DADO um alvo gerado pela 0.22.0, QUANDO o upgrade para a 0.23.0 é aplicado, ENTÃO o mapa é
  refeito pela regra nova e entrevista, time, cartões, memória, board e eventos ficam intactos.
  Prova: `cd campanhas/iter37/oraculo && python3 -m unittest test_iter37.TestCA10`

## RNFs
- RNF-01: só Python 3.9+ stdlib, verde em `python3` e `/usr/bin/python3`; nenhum processo externo novo no scan.
- RNF-02: na cobaia (272 arquivos C#), o L1 inteiro em até 15 s (hoje 2,4 s; protótipo 5 s).
- RNF-03: mesma entrada, mesma saída byte a byte, nos 2 Pythons.
- RNF-04: arquivo com sintaxe quebrada ou enorme não derruba nem trava o scan.

## Edge cases
- Tipo `partial` em vários arquivos: citar o tipo liga a todos; usar um membro liga ao arquivo do membro.
- Import só pelo efeito (`import _` em Go, `require` em Ruby, `import "x"` em TypeScript): segue ligando como hoje.
- Reexportação em círculo: termina e não duplica.
- Go com arquivos `_test.go` e pacote `x_test`: enxergam o pacote pelo que usam.
- Monkey patch em Ruby (mesma classe aberta em dois arquivos): ambíguo, não liga; conta.

## Dependências
- nenhuma feature bloqueante. Oráculos anteriores que leem o mapa (iter10, 16, 19, 21, 31 e 35) têm de seguir como estão. Se um deles
  fixar uma ligação que esta regra diz não existir, a correção para e a mudança oficial é decidida pelo founder. A falha que a iter16 já
  tem no HEAD (`test_guard_off_nao_afeta_o_check_diff`) é anterior e não entra aqui.

## Escopo IN
- motor de ligações no scan, regras de C#, Go, Java, Kotlin, PHP, Ruby, Rust e TypeScript/JavaScript; contagem de ambíguos; UTF-16;
  critério da sonda; versão 0.23.0, migração e docs.

## Escopo OUT
- fora de C#: uso só por membro, sem citar o tipo, a função ou a constante no arquivo. Fica declarado nos docs.
- comando `cs-grafo` (B-136), guard, motor instalado, `.razor`/`.cshtml`, código gerado no build, reflexão, configuração e injeção por
  texto; ligação que só se descobre conhecendo o código de uma biblioteca de fora.
- Windows: não testado nesta máquina, declarado nos docs.

## Escopo de escrita
- `scripts/scan/l1_graph.py`
- `scripts/scan/ligacoes*`
- `scripts/scan/context.py`
- `scripts/scan/l3_conventions.py`
- `scripts/scan/tests/test_iter37*.py`
- `scripts/probes/generate.py`
- `scripts/probes/tests/test_iter37*.py`
- `scripts/upgrade/tests/test_iter37*.py`
- `references/migrations.json5`
- `references/probes.md`
- `references/ARCHITECTURE.md`
- `docs/fases/02-scan.md`
- `docs/08-limites-e-defeitos-conhecidos.md`
- `docs/09-upgrade.md`
- `README.md`
- `SKILL.md`
- `VERSION`

## Critério de parada
Oráculo da iter37 100% verde em python3 e /usr/bin/python3, 0 teste pulado; suítes do produto e oráculos anteriores sem falha nova;
0 `def` removido. Na cobaia .NET, contra a lista de 991: 0 ligação errada e pelo menos 970 achadas. Em um projeto real de Kotlin, um
de Rust e um de TypeScript: 0 errada em 60 ligações sorteadas com semente fixa e conferidas por leitura (todas, se houver menos de 60).

## Métrica de sucesso
Ligações C# erradas na cobaia .NET: de 1692 (70%) para 0; reais achadas: de 72% para pelo menos 97%. Linguagens com gabarito exato no
mini-projeto: de 1 em 9 (só Python) para 9 em 9.

## Aceite da Feature
### Aceite QA — PENDENTE
### Aceite Review — PENDENTE
