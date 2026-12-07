Mostra o quadro (épicos, sprints, features, stories, tasks) pelo motor; não leia nem edite arquivos de estado.

1. Leitura humana: `.swarm/bin/cs-estado quadro $$ARGUMENTS`.
2. Leitura para decidir (ids, status, caminho de cada item): `.swarm/bin/cs-estado quadro --json` ou
   `.swarm/bin/cs-estado arvore --json`. Use o `id` e o `path` que o JSON traz; nunca monte caminho nem id.
3. Procurar um item (inclusive id antigo depois de `mover`): `.swarm/bin/cs-estado buscar <texto>`.
4. Responda com o que a saída mostra; para mudar estado, use as skills `/criar-epico`, `/criar-sprint`, `/criar-feature`, `/criar-historia`,
   `/criar-tarefa`, `/fechar-epico`, `/fechar-sprint`, `/fechar-feature`, `/fechar-historia`, `/fechar-tarefa`,
   `/mover-item-do-quadro`, `/pausar-feature`, `/reabrir-item` (o motor decide e grava).
