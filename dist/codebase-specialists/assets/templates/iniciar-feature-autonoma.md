Conduz o toque único de aprovação do modo autônomo para a feature `$$0` (spec em `$$1`).

1. Leia a spec `$$1` e os testes de aceite que ela cita; rode-os e mostre que falham hoje.
2. Classifique a feature (pequena, feature, risco). Classe `risco` não entra no autônomo: pare e diga por quê.
3. Proponha o mandato pelo motor, que deriva o orçamento do tamanho do plano (você não propõe números):
   `.swarm/bin/cs-autonomo propor --feature $$0 --spec $$1 --objetivo "<objetivo>" --nos <N estimado> --criterio 'AC-1|<texto>|<test-id>' --regressao "<comando>"`.
   Recusa (exit 1) traz a guarda (critério já verde, spec ausente, classe fora do autônomo): mostre-a e pare.
4. Mostre a proposta por comando, não por prosa: `.swarm/bin/cs-autonomo status`. Peça uma única aprovação.
5. Só o humano aprova, no **terminal** dele (fora do chat), com a senha: `.swarm/bin/cs-autonomo aprovar --por <nome do humano>`; você nunca aprova.
   Recusado ou com ressalva, o humano emenda no terminal (`.swarm/bin/cs-autonomo emendar --por <nome do humano> --motivo "<motivo>"`), ou fique no modo assistido.
   Atos de decisão do mandato (só do humano, no **terminal** dele, nunca pelo modelo; o motor pede a senha):
   `cs-autonomo aprovar`, `cs-autonomo emendar`, `cs-autonomo resolver`, `cs-autonomo parar`, `cs-autonomo abortar`.
   Antes da primeira aprovação, a senha é definida só uma vez, também no terminal: `.swarm/bin/cs-autonomo senha definir`.
6. Aprovado, o loop é do motor: repita `.swarm/bin/cs-autonomo avancar` e execute só a ação que ele pedir
   (planejar, despachar, revisar). Pare em `ASK_HUMAN` e traga `por_que` e `opcoes`; relatório: `/relatorio-feature-autonoma`.
