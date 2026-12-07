Pede ao motor a próxima ação do mandato e executa só ela. Integrar, verificar, aceitar e fechar são do script.

1. `.swarm/bin/cs-autonomo avancar --json $$ARGUMENTS` e leia `acao`, `alvo`, `agente`, `model`, `comando`.
2. PLAN/REPLAN: use `/planejar-feature-autonoma`. DISPATCH: ferramenta Agent com `agente` e `model` do tick, e o `alvo` na description.
3. REVIEW/FINAL_REVIEW: despache o gate indicado; veredito com `cs-autonomo revisao-final`. REFLECT: `cs-autonomo refletir`
   com `evidencia` do tick. ANSWER_ORPHAN: `cs-autonomo orfao <task>`. RESUME: `cs-autonomo retomar`.
4. Nunca rode verify, escreva brief nem edite a pasta do mandato à mão: o motor faz.
5. ASK_HUMAN: mostre `por_que` e `opcoes` do tick e pare; a decisão é só do humano (só no terminal dele: `cs-autonomo aprovar`, `emendar`, `resolver`, `parar`, `abortar`).
6. REPORT: `/relatorio-feature-autonoma`. FIM: encerre. Depois de cada ação, rode o tick de novo.
