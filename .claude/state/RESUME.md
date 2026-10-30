<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: a97ee91
PRODUTO: 3fcdf016c97ac92b488df42df17d5943026aea71
ESTADO: a233e09efcf542ed5bc71bf2586f539b4b269f88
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
- Autorizado: nada em execução — IDLE. A iter28 (0.16.0) foi aceita pelo founder ("sim", 2026-10-29), fechada,
  commitada e instalada. Próximo passo é do founder: escolher a próxima feature.
- NÃO autorizado: push (10+ commits à frente do `origin`; é do founder); publicar o pacote (B-08); abrir feature sem a
  escolha do founder; rodar o script de aprovação ou pedir a senha; editar `.claude/CLAUDE.md` direto; amend de commit
  publicado; apagar `local/work/iter27|iter28` sem o founder pedir.
- Aguardando decisão: a próxima feature. Candidatas P1 que dependem do founder: B-76 (+ B-77(a)) — `.swarm/state/` do
  alvo em arquivos-chave JSON; B-80 (+ B-81) — lixo de criação e crescimento sem limite no alvo. Harness: B-17 (4ª
  ocorrência — campanha chega ao fechamento parada no intake) e B-86(a) (`campanha.py fechar` sem `--grading`).

## Onde paramos
- iter28 entregue em 2026-10-29: `53a1034` (feature, 0.16.0), `bfa17b8` (oráculo iter26, mudança oficial 02, D-57),
  `a97ee91` (campanhas/README: iter28 GO). Campanha concluída (frase conferida pelo founder). Archive
  `archive/iter28/iter28.md`; LAST_DELIVERY → iter28; IDLE.
- `/install`: 0.16.0 instalada (link `~/.claude/skills/codebase-specialists` → `dist/codebase-specialists`, origem
  a97ee91), `--check` em dia.
- BACKLOG: B-79 e B-83 feitos; novos B-87 (3 MENOR do aceite) e B-88 (2 achados pré-existentes do oraculista);
  B-17, B-84 e B-86 atualizados. PORTE-WINDOWS com a seção 0.16.0.

## Próximos passos
1. Founder: escolher a próxima feature (topo do BACKLOG) → `/criar-feature`.
2. Founder, quando quiser: `git push` da `release/desenv-mac`.
3. Opcional: apagar `local/work/iter27`, `local/work/iter28`, `local/tech-lead/iter27|iter28`, `local/fechar-iter27`.

## Estado do ambiente
- Git: `release/desenv-mac` @ a97ee91 (+ commit de estado deste save). Fora dos commits: só `.vscode/` (não é do
  harness).
- local/: cópias `local/work/iter27|iter28`, `local/tech-lead/iter27|iter28`, `local/fechar-iter27|iter28`,
  `local/portao-iter28/` (VERDE) — apagáveis quando o founder quiser. Ledgers das campanhas em
  `campanhas/*/.auto-correcao/` são locais.

## Ponteiros
- archive/iter28/iter28.md · LAST_DELIVERY.md · DECISIONS D-55..D-57 · BACKLOG B-87, B-88, B-17, B-86 ·
  PORTE-WINDOWS 0.16.0 · local/fechar-iter28/ (relatório, notas, montar.py, etapas.py)
