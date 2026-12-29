<!-- resume-stamp
FEATURES: iter32
BRANCH: release/desenv-mac
HEAD: 29b572c
PRODUTO: f1614977e22e26e47c363d41cd1805d97b9ea860
ESTADO: aac0e5e5f50fbb6e99edb1e0e3a2502a2bb8246d
GATE: PENDENTE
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
- Autorizado: `/tech-lead iter32` em modo AUTÔNOMO ("pode ser em modo autonomo") até a feature fechar; respostas do
  founder de 2026-12-29 na D-113 (ciclos 5 e 6 da 03, regra de bloqueio, `SKILL.md`, limitações aceitas, B-144 a B-148,
  apagar as 930 pastas de teste de `~/.codebase-specialists` depois do portão). Este checkpoint: "comite apenas para nao
  correr risco".
- NÃO autorizado: commit de PRODUTO fora do /fechar-feature (o código está em `local/work/iter32/`, não no git); aceitar a
  feature pelo founder; pedir a senha ou rodar script de aprovação/conferência; abrir a próxima feature; 7º ciclo da 03;
  `push`.
- Aguardando decisão: aceite final da iter32, depois do portão VERDE e do QA ACCEPT.

## Onde paramos
- iter32, 7/9: tasks 01 a 07 DONE/PASS. QA (08) com a parte 1 feita: oráculo 589/589 nos 2 Pythons, 0 das 57 formas da E2
  passa (50 no HEAD), upgrade real 0.21.0 → 0.22.0 ok. REVIEW (09) já APPROVED, condicionada ao portão e ao QA.
- 2ª rodada do portão em curso em `local/portao-iter32/portao.out`. A 1ª deu VERMELHO só por pastas criadas no HOME por
  rodadas paralelas do tech-lead (B-147); todos os testes estavam OK.

## Próximos passos
1. Ler o fim de `local/portao-iter32/portao.out`. Se parou no meio: `bash local/tech-lead/iter32/portao.sh`, em background
   e sem suíte paralela sem `CS_FABRICA_DIR`.
2. VERDE: veredito final do QA, fechar a 08 e a 09 (`feature.py task marcar`), pacote de aceite ao founder.
3. Com o aceite: `/fechar-feature` (portar, conferir-commit, a conferência da campanha é do founder no terminal dele),
   depois `/install`. Próxima da fila: B-136 fase A, a confirmar com o founder.

## Estado do ambiente
- Produto da iter32: só em `local/work/iter32/codebase-specialists` (16 arquivos em `local/portao-iter32.lista`), com cópia
  idêntica em `local/portao-iter32/codebase-specialists`. `local/` não é versionado: não apagar antes do /fechar-feature.
- Evidências, sondas e o script do portão: `local/tech-lead/iter32/`. `iter32-g2` e `iter32-g3` já foram integradas.
- Carimbo pode acusar `produto-mudou` falso por `.DS_Store`/`obj/` ignorados (B-132).

## Ponteiros
- features/iter32 (FEATURE, TASKS com Handoff, REVIEWS, HISTORICO) · DECISIONS D-112, D-113 · BACKLOG B-137 a B-148 ·
  archive/iter35
