Cria uma feature pelo motor. Você não monta caminho nem id e não cria arquivo à mão.

DoR da feature: título, pai (`--sprint <SPR>` ou `--backlog`) e `--aceite <cmd>`: o comando do teste de
aceite, que precisa FALHAR hoje. Quem decide se o DoR passa é o `cs-estado conferir`, não você.

1. Contexto: `.swarm/bin/cs-estado quadro --json` (sprints e features existentes, ids reais).
2. Extraia título, sprint e comando de aceite de: $$ARGUMENTS. Faltou o aceite → pergunte; não invente.
3. Mostre antes, por script:
   `.swarm/bin/cs-estado criar feature --titulo "<título>" (--sprint <SPR> | --backlog) --aceite "<cmd>" --dry-run`
   e apresente `ids` e `criar` do JSON ao usuário.
4. Confirmado, rode o mesmo comando sem a flag de simulação:
   `.swarm/bin/cs-estado criar feature --titulo "<título>" (--sprint <SPR> | --backlog) --aceite "<cmd>"`
5. Confira o DoR pelo script: `.swarm/bin/cs-estado conferir <id criado>`.
   Exit 1 lista o que falta (ex.: `aceite` quando o teste já passa) → mostre e resolva com o usuário.
6. Iniciar é outro passo: `.swarm/bin/cs-estado iniciar <id>` (o motor reconfere o mesmo DoR).
