<!-- resume-stamp
FEATURES: —
BRANCH: release/desenv-mac
HEAD: 65a4598
PRODUTO: 143d37cd45f7595f206bec482ec377f6981ab8e6
ESTADO: ec1a83f3bc58dfcbb527fb9b2351db851c758d8a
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
- Autorizado: nada em execução. A iter27 foi aceita pelo founder ("sim", 2026-10-27), fechada e instalada (0.15.0).
  A próxima feature (iter28: B-79 + B-83, D-48) só abre por `/criar-feature`, com as aprovações E1–E5 do founder.
- NÃO autorizado: abrir a iter28 ou qualquer feature sem o founder; implementar B-79..B-86 fora de feature; push;
  publicar o pacote (B-08); rodar o script de aprovação ou pedir a senha; mudar oráculo congelado fora de mudança
  oficial; `claude -p` sem confirmar custo (D-09); rodar o portão dentro de subagente (B-70); editar
  `.claude/CLAUDE.md` direto (o autor muda pelo B-82); amend de commit publicado.
- Aguardando decisão: (1) abrir a iter28 (B-79 P0 + B-83); (2) destino do B-80 (lixo/retenção no alvo) e do B-76;
  (3) quando corrigir as ressalvas MENOR da iter27 (B-85) e o harness do fechamento (B-86).

## Onde paramos
- iter27 ENTREGUE em 2026-10-27: `362f3c7` (0.15.0, 63 arquivos) + mudanças oficiais dos oráculos em commits à
  parte (`eb78812` iter10 D-52, `92bf0fc` iter19, `f54dcc9` iter25, `f5b2e51` iter26 — D-53). Portão VERDE nos 2
  Pythons (12 oráculos; iter27 84/84, base 22/84); D-35 NOVAS 0; QA ACCEPT; REVIEW opus APPROVED (3 MENOR → B-85).
  Campanha iter27 fechada com GO, depois da conferência do founder. Archive em `archive/iter27/iter27.md`. Instalado.
- No fechamento: `test_iter19_estado.py` saiu dos Arquivos permitidos da 03 (permitido e não alterado; o
  conferir-commit recusava); o `campanha.py fechar` apagava a nota de qualidade, e a remedição/decisão foram feitas
  direto no motor (B-86).
- Estado IDLE, 0 features ativas.

## Próximos passos
1. Perguntar ao founder se abre a iter28 (`/criar-feature`, B-79 + B-83; prova antiga em `local/b79-prova/`).
2. Alternativas no BACKLOG: B-86 (harness do fechamento), B-85 (MENOR da iter27), B-80/B-76 (cobaia .NET).
3. Avisar a cobaia .NET da 0.15.0 (upgrade com `--include-emitted`) quando o founder quiser medir uso real.

## Estado do ambiente
- Git: `release/desenv-mac` ahead 5 do `origin` e não está mais atrás (a divergência da sessão de 2026-10-19 não
  aparece mais no `git status`). Push é do founder. Autor = `user.email` global (D-49).
- Fora do commit do estado: `.vscode/` (não é do harness; intacto); `campanhas/README.md` (linha da iter27 → GO
  `362f3c7`) em commit à parte.
- local/: `local/work/iter27/` e `local/portao-iter27/` (cópia e portão da 0.15.0), `local/tech-lead/iter27/`
  (evidências), `local/fechar-iter27/` (notas, relatório, gradings, mensagens), o script local de aprovação da iter27,
  `local/frente-lixo-alvo/`, `local/b79-prova/`. Os da iter27 podem ser apagados quando o founder quiser.

## Ponteiros
- archive/iter27/iter27.md · LAST_DELIVERY.md · BACKLOG B-76..B-86 (B-79 P0) · DECISIONS D-50..D-54 ·
  PORTE-WINDOWS.md (0.15.0) · campanhas/README.md
