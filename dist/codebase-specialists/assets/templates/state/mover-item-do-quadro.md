Troca o pai de um item pelo motor: ele move, mantém o id antigo resolvendo em `buscar` e grava o evento.
Você não move arquivo nem calcula id.

1. Contexto: `.swarm/bin/cs-estado quadro --json` (ids reais do item e do novo pai).
2. Extraia o id e o destino (novo pai, ou avulsa) de: $$ARGUMENTS.
3. Mostre antes, por script:
   `.swarm/bin/cs-estado mover <id> (--to <pai> | --avulsa) --dry-run`
   e apresente `mover` e `eventos` do JSON ao usuário.
4. Confirmado, rode o mesmo comando sem a flag de simulação:
   `.swarm/bin/cs-estado mover <id> (--to <pai> | --avulsa)`
5. Exit 1 = recusa (ex.: sprint para dentro de feature, épico para dentro de sprint): mostre e pare.
6. Story planejada (`.swarm/bin/cs-estado planejar <story> --sprint <SPR>` só vincula por referência) com a feature no backlog: mova a feature e inicie-a, nesta ordem: `.swarm/bin/cs-estado mover <FEA> --to <SPR>` e `.swarm/bin/cs-estado iniciar <FEA>` (se a sprint ainda está no backlog, antes `.swarm/bin/cs-estado iniciar <SPR>`). Se a feature já está em outra sprint, o motor aponta o conflito: replanejar a story ou mover a feature.
