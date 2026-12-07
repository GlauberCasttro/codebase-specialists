Monta o plano do mandato em PLANNING/REPLANNING. O motor valida; você só descreve os nós.

1. Contexto: `.swarm/bin/cs-autonomo avancar` (traz feature, critérios a cobrir e lições; use o que ele imprime).
2. Para cada nó: `.swarm/bin/cs-autonomo planejar adicionar-no --id <ID> --tipo <US|BUG|FIX> --agent <A> --titulo "<T>" --caminho <P>... --cobre AC-1[,AC-2] [--deps a,b]`.
3. Ajustar: `.swarm/bin/cs-autonomo planejar editar-no --id <ID> ...`; recomeçar: `.swarm/bin/cs-autonomo planejar reiniciar`.
4. Entregar: `.swarm/bin/cs-autonomo planejar submeter` (replano: `--motivo "<M>" --evidencia <REF>`).
5. Exit 1 = recusa com `guarda X:`; mostre a mensagem do motor, corrija o nó e submeta de novo. Não contorne.
6. Mostre o plano aceito por comando: `.swarm/bin/cs-autonomo status --json`; depois `/avancar-feature-autonoma`.
