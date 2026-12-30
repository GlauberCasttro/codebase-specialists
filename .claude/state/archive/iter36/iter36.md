# iter36 — Consulta de impacto `cs-grafo` (B-136, fase A): ENCERRADA NA CRIAÇÃO, NÃO ENTREGUE

## Resumo
A criação parou na E2 porque o comando não passou no portão de valor (D-109: pelo menos 20% menos chamadas de ferramenta,
repetido em duas tarefas). Nada do produto mudou; não houve campanha, oráculo nem tasks. Encerrada pelo founder em 2026-12-30:
"sim, pode encerrar a iter36 e fazer o commit".

## Medições (2026-12-29, protótipo descartável, cópias locais da cobaia .NET, agentes sonnet, 3 execuções com e 3 sem)

| rodada | tarefa | com (média) | sem (média) | chamadas | tokens lidos | acertos com / sem |
|---|---|---|---|---|---|---|
| 1 | A | 13,0 | 16,0 | -19% | -18% | 3/3 · 3/3 |
| 1 | B | 8,7 | 15,0 | -42% | -36% | 3/3 · 3/3 |
| 2 | C (conferir o prazo da regra) | 16,7 | 21,3 | -22% | -20% | 3/3 · 3/3 |
| 2 | D (ler pelo nome do domínio) | 18,7 | 18,3 | +2% | +18% | 2/3 · 2/3 |

A rodada 2 usou o protótipo corrigido (interface → implementação, rota HTTP → teste) e tarefas escolhidas por regra escrita
antes. As 2 reprovações da D têm a mesma causa: o relógio falso do teste escondido só cobre `GetUtcNow`.

## Decisões técnicas
- Nenhuma das duas rodadas teve 20% nas duas tarefas: a fase A não é construída e a fase B não abre.
- Leitura (hipótese, não medida): o comando ajuda menos quando a mudança é mais código novo do que achar quem usa o antigo.

## Aprendizados
- O mapa C# que o produto já gera (`scripts/scan/l1_graph.py`, ligação por `using`) erra: contra o compilador, na cobaia .NET,
  1692 das 2408 ligações não existem (70%) e ele acha 716 das 996 reais (72%). Ligando por nome de tipo, o protótipo teve 34
  erradas (4%) e achou 891 (89%). Virou o B-150.
- O `feature.py` não tem comando para encerrar uma criação: a pasta `features/iter36/` foi movida à mão para `local/`, com o
  conteúdo preservado abaixo.

## Eventos da criação (cópia literal de eventos.jsonl)
```
{"tipo": "inicio", "etapa": "E0", "demanda": "sim: B-136 (consulta de impacto no harness instalado, fase A) como próxima frente", "seq": 1, "ts": "2026-12-29T21:38:25-0300"}
{"tipo": "proposta", "etapa": "E1", "sha": "8a81b0399892c7ab95c9055426650b43f7e33109d88317b748bc905cc6acec21", "seq": 2, "ts": "2026-12-29T21:38:25-0300"}
{"tipo": "aprovacao", "etapa": "E1", "sha": "8a81b0399892c7ab95c9055426650b43f7e33109d88317b748bc905cc6acec21", "palavra": "ok, pode seguir assim", "produzido": "problema enunciado; FEATURE-ID iter36", "proxima": "E2 — investigação medida, com protótipo descartável", "itens": "1: medir a D-109 já na E2 com protótipo em local/; 2: ligação por nome de tipo em C# na fase A; 3: repositório, tarefas e custo adiados para a E2, sem rodar antes da confirmação do founder", "seq": 3, "ts": "2026-12-29T21:40:27-0300"}
```

## E1 aprovada (cópia literal)
~~~
# E1 — Análise da demanda

Demanda (literal): "sim", em 2026-12-29, à pergunta "confirma a B-136 como próxima frente?". A B-136 é a spec do founder de
2026-12-27: consulta de impacto no harness instalado, "pergunte antes de varrer".

Problema por trás: antes de mudar um arquivo, o agente do time precisa saber quem depende dele e que testes o cobrem. Hoje ele
descobre abrindo e pesquisando arquivo por arquivo: gasta chamadas de ferramenta e pode não ver um lugar afetado. O projeto já
tem um mapa de dependências (`projeto/conhecimento/grafo.json5`, feito por `scripts/scan/l1_graph.py`), mas nenhum comando
responde "se eu mexer aqui, o que é afetado?"; o mapa só aparece como texto na busca da memória.

O que NÃO é: não é a fase B da B-136 (símbolos e chamadas por linguagem, guarda de paralelismo), que só abre se a D-109 for
cumprida; não é banco de dados, servidor MCP nem grafo entre repositórios; não muda o guard, o despacho nem a escolha de
agentes; não promete os números do Google.

Perguntas abertas (máx. 3, só as que mudam o desenho):
1. Quando medir se vale a pena (D-109: 20% menos chamadas, em duas tarefas da cobaia .NET)?
   → recomendo: já na E2, com um protótipo descartável em `local/`, antes de escrever a feature. Se não der 20%, a frente
     para sem ter tocado no produto. Motivo: hipótese de custo; é a parte mais barata de errar cedo.
     alternativa: construir a fase A inteira e medir no fim, se você quiser o comando mesmo com ganho menor.
2. O mapa atual serve para C#, que é a linguagem da cobaia?
   → recomendo: não como está; incluir na fase A a ligação por nome de tipo em C#. Medido em 2026-12-29 num mini-projeto de 5
     arquivos: `using Loja.Pedidos` liga o arquivo aos 3 do namespace, inclusive um que ele não usa, e um arquivo que usa um
     tipo do mesmo namespace fica sem ligação (`scripts/scan/l1_graph.py:27` e `:483`). Impacto que omite dependente engana.
     alternativa: manter o mapa e avisar que em C# a resposta é aproximada, se a prioridade for as outras linguagens.
3. Que repositório e que duas tarefas entram na medição?
   → sem recomendação para as tarefas: a escolha é sua. Para o método, recomendo cópia local da cobaia, sem escrever no
     repositório dela, e a mesma tarefa 3 vezes com e 3 sem o comando (12 execuções de agente). Motivo: hipótese; uma execução
     só varia demais.
     alternativa: 1 vez de cada (4 execuções), mais barato e menos confiável.

FEATURE-ID: iter36
~~~
