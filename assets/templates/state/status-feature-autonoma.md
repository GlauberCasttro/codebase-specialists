Mostra o estado do mandato autônomo pelo motor; não leia nem edite arquivos de estado.

1. Resumo: `.swarm/bin/cs-autonomo status --brief $$ARGUMENTS` (objetivo, estado e o comando do primeiro passo).
2. Para decidir (orçamento, aceite, plano, escaladas): `.swarm/bin/cs-autonomo status --json`; use os ids que ele traz.
3. Proposta ou plano: mostre a saída do comando ao usuário; não a reescreva em prosa.
4. Sem mandato (`mandato: null`): diga isso e pare.
5. Agir: `/avancar-feature-autonoma` (modelo). Os atos de decisão do mandato são só do humano e rodam no **terminal** dele (nunca pelo modelo; o motor pede a senha):
   `.swarm/bin/cs-autonomo aprovar --por <nome do humano>`, `.swarm/bin/cs-autonomo emendar --por <nome do humano> --motivo "<motivo>"`,
   `.swarm/bin/cs-autonomo resolver --escolha <opção> --por <nome do humano> --decisao "<decisão>"`,
   `.swarm/bin/cs-autonomo parar --por <nome do humano> --motivo "<motivo>"`, `.swarm/bin/cs-autonomo abortar --por <nome do humano> --motivo "<motivo>"`.
