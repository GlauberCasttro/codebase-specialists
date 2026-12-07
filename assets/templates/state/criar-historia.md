Cria uma story pelo motor (1 agente → task tipada; 2+ agentes → story composta, uma task por agente).
Você não monta caminho nem id e não cria arquivo à mão.

DoR por tipo (o texto orienta; a DECISÃO é do `cs-estado conferir`):
- US: `--como --quero --para` (as a / I want / so that) e ao menos um critério:
  `--criterio 'AC-1|Dado…Quando…Então…|<test-id>'`.
- BUG: `--repro <steps>` e `--reproducao <test-id>`: o teste de reprodução precisa FALHAR hoje.
- FIX: `--corrige <id do BUG>` (corrige) e `--teste <test-id>`.
  Formatos de `<test-id>`: pytest `tests/test_x.py::test_total`; unittest pontilhado `tests.test_x.XTest.test_total`;
  .NET pontilhado (só em alvo .NET; roda `dotnet test --filter`) `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo`;
  ou `cmd:<comando>`. O teste tem de executar (não resolvido, exit 127/126 ou "nenhum caso" recusam).
Todos: `--titulo "<título>" --feature <FEA> --agents <a>[,<b>] --verificacao "<cmd>"`.

1. Contexto: `.swarm/bin/cs-estado quadro --json` (features e agentes com ids reais).
2. Extraia tipo, feature, agentes e dados do DoR de: $$ARGUMENTS. Faltou dado → pergunte; não invente.
3. Mostre antes, por script:
   `.swarm/bin/cs-estado criar historia --tipo <US|BUG|FIX> <flags acima> --dry-run`
   e apresente `ids` e `criar` do JSON ao usuário.
4. Confirmado, rode o mesmo comando sem a flag de simulação:
   `.swarm/bin/cs-estado criar historia --tipo <US|BUG|FIX> <flags acima>`
5. Confira o DoR pelo script: `.swarm/bin/cs-estado conferir <id criado>` (para cada id da saída).
   Exit 1 lista o que falta (`critério`, `passa`, `fixes`) → mostre ao usuário; não contorne.
6. Começar é outro passo: `.swarm/bin/cs-estado iniciar <id>`.
