<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: f5c2d55
PRODUTO: f41a9d60948b15881c99e4b43a4205f6f04cfd02
ESTADO: 877a12b1a31b9a566458d403fe5d193814cdd42f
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
- Autorizado (2026-12-28): retomar e concluir a iter35 ("sim" ao briefing). O founder aceitou ("aceito sim"), fez a
  conferência da campanha no terminal dele e pediu "siga com o commit e push" e depois "Commitar os dois" (dist/ e
  estado). Feitos: `/fechar-feature iter35` (commit `916904b`), `/install` 0.21.0, commit do pacote (`da484e3`),
  `campanhas/README.md` (`f5c2d55`) e este save.
- NÃO autorizado: `push` (é do founder; o hook bloqueia); publicar o pacote; abrir a próxima feature (iter32, B-136
  fase A ou B-135) sem o founder escolher; promover item do BACKLOG a P0; abrir duas features em paralelo sem o
  `ac.py overlap` e o aval do founder.
- Aguardando decisão: o push dos commits locais; qual feature vem agora; alinhar o autor dos commits (o CLAUDE.md
  pede o e-mail noreply, a decisão do founder pede o e-mail global; `guard-privacidade --git-log` acusa 66 vezes).

## Onde paramos
- iter35 ENTREGUE (0.21.0): 13/13, QA ciclo 7 ACCEPT, Review ciclo 6 APPROVED, portão VERDE (2026-12-28, 44/44 nos 2
  Pythons), campanha concluída com GO. Archive em `.claude/state/archive/iter35/iter35.md`. Estado IDLE.
- Skill instalada nesta máquina = pacote 0.21.0 (origem `916904b`); `instalar.sh --check` em dia; nenhuma pasta da
  fábrica no HOME depois do install.

## Próximos passos
1. Founder: `git push origin release/desenv-mac` (commits locais: `916904b`, `da484e3`, `f5c2d55` e o deste save).
2. Founder escolhe a próxima feature pela fila do WORKFLOW: iter32 (guard, B-106 P0) é a 1ª; a B-136 fase A só em
   paralelo se `ac.py overlap` provar escopos disjuntos e o founder aprovar; a B-135 depois das duas. Então
   `/criar-feature <id>`.
3. B-128 (o `campanha.py fechar` grava `run record` sem nota e reprova a remedição; contornado na iter34 e na iter35
   com um 2º registro com o grading) entra no lote do harness de fechamento (último item da fila).

## Estado do ambiente
- Árvore limpa depois deste save (o `custo.jsonl` entra nele).
- `local/work/iter35/`, `local/portao-iter35/`, `local/tech-lead/iter35/` e `local/fechar-iter35/` ficam como
  evidência; cópias antigas `local/work/iter27..iter34/` descartáveis pelo founder.
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- archive/iter35 · LAST_DELIVERY · DECISIONS D-102..D-110 · BACKLOG B-128, B-133..B-136 · custo em logs/custo.jsonl
