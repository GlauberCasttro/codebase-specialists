<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: 386d111
PRODUTO: 0c2b10eccbd4888763e2ba1042db0ab335e276fa
ESTADO: 03daec1fe282541e88150f81c2ca8acbef05d8e0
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
- Autorizado: nada em execução. A autorização da iter29 (modo autônomo, D-61) TERMINOU com o commit da feature
  (`6ebc4d7`, 2026-11-19).
- NÃO autorizado: abrir feature sem o founder escolher (a recomendação abaixo é só recomendação); `push` (19 commits à
  frente do `origin`); publicar o pacote (B-08); `/install` ou `/package` por conta própria (são do founder); mexer no
  arquivo da senha (`~/.claude/auto-correcao/frase.json`) ou rodar o script de aprovação; tentar "completar" a
  conferência da iter29 (impossível depois da troca de senha, D-63); editar `.claude/CLAUDE.md` direto.
- Aguardando decisão: a próxima feature. Recomendação do tech-lead: guard — B-54 (hooks desligados por config de
  ambiente, segurança) + B-53 (guard bloqueia toda escrita sob caminho com symlink).

## Onde paramos
- iter29 ENTREGUE (0.17.0): `c533786` (mudança oficial D-62 no oráculo iter28) → `6ebc4d7` (feature, 25 arquivos
  idênticos ao portão VERDE) → `386d111` (linha em campanhas/README). Archive único em `archive/iter29/iter29.md`;
  estado IDLE. QA ACCEPT (portão 17 suítes + 14 oráculos × 2 Pythons; matriz 62/62); REVIEW opus APPROVED (3 MENOR).
- Campanha iter29: etapas até `remedicao` fechadas, decisão GO; `decisao` 0/2 PENDENTE para sempre — o founder esqueceu
  a senha e definiu outra (D-63), e as aprovações antigas não conferem com a nova.

## Próximos passos
1. Founder: `/install` (a skill instalada nesta máquina ainda é a 0.16.0).
2. Founder escolhe a próxima feature → `/criar-feature` (ex.: "B-54 + B-53"); E1–E5 com "ok" literal; ao gerar o
   script de aprovação, lembrar de guardar a senha nova num gerenciador (B-94).
3. Opcional, quando o founder quiser: `git push` (só ele); apagar as cópias antigas em `local/work/` (iter27..iter29).

## Estado do ambiente
- Git: `release/desenv-mac` @ 386d111 (+ o commit de estado deste save). Fora dos commits: `.vscode/` (do VS Code, não
  do harness).
- A extensão C# do VS Code faz restore em `evals/fixtures/py-billing/repo/tests/fixtures/legacy-dotnet/obj/` (ignorado
  pelo git; o guard de privacidade acusa 22 achados ali — B-95). Apagar a pasta é seguro.
- local/: `local/tech-lead/iter29/` (réguas, fichas, matriz, D-35, mudança oficial), `local/fechar-iter29/` (notas,
  relatório, frentes, mensagens), `local/portao-iter29/` (portão VERDE + cópia testada), `local/work/iter29/` (cópia de
  trabalho). Tudo apagável quando o founder quiser.
- Custo medido da iter29 (`custo.py resumo --feature iter29`): opus 8 despachos/290 turnos, sonnet 12/137, NOT_RUN 0.

## Ponteiros
- archive/iter29/iter29.md · LAST_DELIVERY.md · DECISIONS D-58..D-63 · BACKLOG B-89..B-96 (achados da iter29) ·
  campanhas/iter29/ · campanhas/iter28/oraculo/mudanca-oficial/
