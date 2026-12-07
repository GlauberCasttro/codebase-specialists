Fecha uma história composta pelo motor: ele confere o DoD, move o item e grava o evento. Você não move arquivo.

1. Contexto: `.swarm/bin/cs-estado quadro --json` (id real e status; não leia arquivos de estado).
2. Extraia o id e o resumo de: $$ARGUMENTS. Sem resumo do que foi entregue → pergunte ao usuário.
3. Mostre antes, por script:
   `.swarm/bin/cs-estado fechar <US|BUG|FIX id> --resumo "<resumo>" --dry-run`
   e apresente `mover` e `eventos` do JSON ao usuário.
4. Confirmado, rode o mesmo comando sem a flag de simulação:
   `.swarm/bin/cs-estado fechar <US|BUG|FIX id> --resumo "<resumo>"`
5. Exit 1 = recusa: o motor lista o que falta (cada tarefa da história ainda pendente). Mostre a lista e pare; não contorne.
6. A história só fecha com todas as suas tarefas fechadas: feche-as antes com `/fechar-tarefa`.
7. O status da história composta vem das tarefas dela: `TODO` ("a fazer") enquanto nenhuma tarefa foi iniciada nem fechada; `ACTIVE` ("ativo") quando uma tarefa inicia ou fecha. `.swarm/bin/cs-estado proximo` sugere este `fechar` quando a história não tem tarefa aberta.
