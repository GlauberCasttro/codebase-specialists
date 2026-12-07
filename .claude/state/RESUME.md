<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: 24fdea5
PRODUTO: 4b9a40165a0a3927cf030d09fe245c350d78571b
ESTADO: 79bd5dd33b34c6053152977b7638a58dfafa2edc
GATE: —
-->

<!-- carimbo:inicio (gerado por tools/carimbo.sh --write; não edite à mão) -->
```
carimbo: 2026-10-06 16:17 -03 · branch master · HEAD 4dd7cf2 harness: /install instala o pacote dist validado (iter17)
skill: codebase-specialists · VERSION viva 0.9.0 (HEAD: 0.9.0) · último commit da skill: 4dd7cf2 2026-10-06 harness: /install instala o pacote dist validado (iter17)
campanhas ativas: nenhuma
arquivos sujos da skill: 4
  (lista: git status --porcelain)
```
<!-- carimbo:fim -->

# RESUME — codebase-specialists (desenvolvimento)

## Escopo autorizado e limites
- Autorizado: nada em execução. A iter31 foi aceita pelo founder ("ok, aceito e pode adicionar ao backlog", D-87),
  fechada e commitada (`24fdea5`, 0.19.0) e instalada nesta máquina a pedido dele (2026-12-07).
- NÃO autorizado: `push`; publicar o pacote; abrir a próxima feature sem o founder escolher (iter32 = B-104 + B-106 é
  só a ordem prevista); apagar as cópias `local/tech-lead/iter31/medicao-wt*` sem pedido; rodar script de aprovação ou
  pedir a senha.
- Aguardando decisão: o founder vai testar a 0.19.0 manualmente num init em outro projeto; achados voltam como
  BACKLOG ou feature. Depois disso, escolher a próxima feature.

## Onde paramos
- **iter31 ENTREGUE** (0.19.0: harness gerado em português e organizado por zonas, com upgrade). 16/16 tasks,
  QA ACCEPT, REVIEW APPROVED (F1–F4 pré-existentes → B-104, B-106, B-110). Portão final VERDE em 392 arquivos
  (`local/portao-iter31/portao.out`). Commit `24fdea5`; `/install` conferido (0.19.0, origem 24fdea5).
- Estado IDLE. Campanha iter29 ainda aparece ativa no carimbo (etapa decisao, 8/9) — legado a conferir.

## Próximos passos
1. Esperar o resultado do teste manual do founder com a 0.19.0 (init em outro projeto).
2. Founder escolhe a próxima feature (`/criar-feature`); candidata: iter32 = B-104 + B-106 (guard) + B-110.
3. Conferir a campanha iter29 pendente: `python3 .claude/tools/ac/ac.py --work campanhas/iter29 status`.

## Estado do ambiente
- Fora dos commits: arquivos sujos de antes (alheios à feature) seguem intactos; nada descartado.
- Cópia de QA `15-TASK-QA-FASE2/wt` removida (pedido do founder, 2026-12-07). Restam os worktrees
  `local/tech-lead/iter31/medicao-wt` e `medicao-wt3` (detached em 520c8bb, com sujeira de medição).
- `local/work/iter31/` (cópia de trabalho) e `local/portao-iter31/` continuam em disco.

## Ponteiros
- archive/iter31/iter31.md · LAST_DELIVERY.md · DECISIONS D-76..D-88 · BACKLOG B-104, B-106, B-110 ·
  local/fechar-iter31/ · local/tech-lead/iter31/
