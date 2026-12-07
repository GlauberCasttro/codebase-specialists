Cria uma task pelo motor. Você não monta caminho nem id e não cria arquivo à mão.

DoR por tipo (o texto orienta; a DECISÃO é do `cs-estado conferir`):
- US: `--como --quero --para` (as a / I want / so that) e ao menos um critério:
  `--criterio 'AC-1|Dado…Quando…Então…|<test-id>'`.
- BUG: `--repro <steps>` e `--reproducao <test-id>`: o teste de reprodução precisa FALHAR hoje.
- FIX: `--corrige <id do BUG>` (corrige) e `--teste <test-id>`; o close exige o teste do BUG verde.
  Formatos de `<test-id>`: pytest `tests/test_x.py::test_total`; unittest pontilhado `tests.test_x.XTest.test_total`;
  .NET pontilhado (só em alvo .NET; roda `dotnet test --filter`) `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo`;
  ou `cmd:<comando>`. O teste tem de executar (não resolvido, exit 127/126 ou "nenhum caso" recusam).
- CHORE: manutenção sem valor de usuário: `--motivo "<why>"` e `--verificacao "<cmd>"`; sem as-a/i-want/so-that.
Todos: `--agent <agente> --titulo "<título>" --caminho-permitido <glob>... --verificacao "<cmd>"` e UM pai:
`--feature <FEA>` | `--sprint <SPR>` | `--historia <US>` | `--avulsa` | `--backlog`.

1. Contexto: `.swarm/bin/cs-estado quadro --json` (pais e agentes com ids reais).
2. Extraia tipo, pai e dados do DoR de: $$ARGUMENTS. Faltou dado → pergunte ao usuário; não invente.
3. Mostre antes, por script:
   `.swarm/bin/cs-estado criar tarefa --tipo <US|BUG|FIX|CHORE> <flags acima> --dry-run`
   e apresente `ids` e `criar` do JSON ao usuário.
4. Confirmado, rode o mesmo comando sem a flag de simulação:
   `.swarm/bin/cs-estado criar tarefa --tipo <US|BUG|FIX|CHORE> <flags acima>`
5. Confira o DoR pelo script: `.swarm/bin/cs-estado conferir <id criado>`.
   Exit 1 lista o que falta (`critério`, `passa`, `fixes`, `motivo`, `verify`) → mostre; não contorne.
6. Começar é outro passo: `.swarm/bin/cs-estado iniciar <id>` (o motor reconfere o DoR e calcula a wave).
