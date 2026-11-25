# 05 — Decisões (do founder), com recomendação

**DECIDIDO em 2026-11-24: "ok" do founder às 14 recomendações → D-67.** O texto abaixo fica como registro do que foi
proposto.

Formato de `.claude/skills/tech-lead/references/aprovacao-com-recomendacao.md`. `ok` aceita todas as recomendações;
ou responda só os itens que quer mudar. Viram decisão travada nos CAs da feature (E1/E3).

1. **Flags da CLI** (`--title`, `--objective`, `--summary`, `--as-a`, `--reviewer`…; 132 citações só nos docs).
   → recomendo: **português também**, com o inglês aceito por baixo (mesmo mecanismo dos subcomandos). Motivo: a fala
     do founder "toda a terminologia que puder usar em português"; sem isso o texto emitido fica misturado
     (`cs-estado criar --objective`). Custo: mudança oficial na trava da iter27 (`test_iter27.py:81-94`) e em
     `scripts/emit/tests/test_iter27_textos.py:20-23`; ~25 flags por binário.
   alternativa: flags em inglês nesta frente e português numa frente seguinte — menor, mas o texto fica misturado.

2. **Sugestões do motor** (`proximo`, recusas, `views.py`, `brief.py`, `tree.py`): mostrar o comando em português.
   → recomendo: **sim** (D-65). Custo: regexes da iter28 (`:444-684`) e `test_iter23_emit.py` na mudança oficial.
   alternativa: manter as sugestões em inglês (passa nos oráculos, contradiz a D-65).

3. **Zonas internas `state/backlog/archive` no dado** (caminho do item gravado na projeção, ~145 pontos).
   → recomendo: **mudar só a pasta física por um mapa** e manter o id lógico no dado (regra D-65 "dado interno não
     muda"); o usuário vê `trabalho/estado/`, o código continua comparando `"state"`.
   alternativa: renomear também no dado — +145 pontos e migração da projeção, sem ganho para quem usa.

4. **Pastas sem zona na árvore aprovada** — proposta em `01-MAPA-DE-RENOMEACAO.md §6`:
   `session/`+`state/sessoes/` → `trabalho/sessao/`; `memory/`+`state/memory/` → `trabalho/memoria/` (unificadas);
   registros humanos (`approvals.jsonl`, `team-approvals.jsonl`, `acceptance.json5`) → `projeto/aprovacoes/`
   (protegidos); `probes/ panel/ cards/ stages/ team-derivation team-validation interview.jsonl spotcheck.jsonl
   evidence/ ledger.jsonl report.md` → `regeneracao/`; `territories/` → `projeto/contexto/territorios/`;
   `tmp/`, `backups/` → `trabalho/temporario/`, `trabalho/copias/`; **`INDEX.md` da árvore → `trabalho/INDICE.md`**
   (muda o que a árvore aprovada dizia: `docs/INDICE.md`).
   → recomendo: **aceitar a proposta**.

5. **`.gitignore` interno × trava `git check-ignore`** (`sanitize/core.py:23,146` ignora `tmp/`, `memory/index/`,
   `backups/` de propósito).
   → recomendo: a trava **isenta exatamente o que o `.gitignore` interno da própria `.swarm/` declara** e recusa
     qualquer regra de FORA (o `.gitignore` do projeto) que case algo da `.swarm/`. Alvo sem git: pular.
   alternativa: mover essas regras para o `.gitignore` da raiz — mexe num arquivo do usuário.

6. **Agente `reviewer` → `revisor`**: são 3 usos. → recomendo: **nome do agente** muda (arquivos emitidos, roster,
   memória por agente — migrados no upgrade); **flag `--reviewer`** do `cs.py panel` vira `--revisor` com alias;
   **`verified_by: reviewer`** fica (é valor de dado).

7. **Ator `orchestrator`** (`--by orchestrator` no mandato; `m5_cenarios.py:354`, `test_senha_mandato.py:565`).
   → recomendo: exibir `orquestrador` e **aceitar os dois** no motor; o dado gravado fica.

8. **Nomes antigos dos binários e do hook depois da fase 2**: `cs-guard.sh` e `cs-precommit`.
   → recomendo: o upgrade **reescreve e apaga** os antigos (settings.json, hook do git recriado, Makefile) e o
     reconhecimento de "este harness" aceita os dois nomes para sempre (`install.py:241`, `replace.py:114,144,480`,
     `hcore.py:490`). Sem shims dentro de `motor/comandos/` (a pasta fica limpa).
   alternativa: manter shims com o nome antigo por uma versão — menos risco para scripts do usuário, mais lixo.

9. **Makefile da raiz opcional**. → recomendo: `--makefile` opt-in no install; no upgrade, se o bloco gerenciado já
   existe, reescrever o `include` para `.swarm/motor/atalhos.mk` (não remover: o usuário já usa).

10. **Oráculos fora do portão** (iter9, 11, 12, 14, 17, m5).
    → recomendo: **mudança oficial só para iter10 e iter15** (rodam na D-35); os outros ficam como "vermelho conhecido"
      registrado no BACKLOG — já não rodam em lugar nenhum.
    alternativa: mudança oficial em todos (mais 6 campanhas).

11. **`docs/06-referencia-cli.md`** (~1.140 linhas de `--help` sem gerador; sem seção do `cs-auto`).
    → recomendo: criar o gerador nesta frente (script que roda o `--help` real e escreve o arquivo) e cobrir o
      `cs-autonomo`. Sem isso a referência apodrece de novo.

12. **Versão**: 0.18.0 é da iter30 → esta frente é **0.19.0**, kind de upgrade novo **`mover-para-zonas`**.
    → recomendo: assim (uma versão para as duas fases; cada fase com portão verde).

13. **Bugs pré-existentes achados** (13 links `/skill` não adaptados às outras plataformas; plataforma removida não é
    podada; `brief-schema.json5` ausente no alvo; `team.json` × `team.json5` no template de roteiros).
    → recomendo: **entram na frente** (estão nos mesmos arquivos que ela já toca).

14. **`README.md` da raiz** (harness de desenvolvimento, já defasado: `/load-session`, `/new-front`).
    → recomendo: **fora desta frente** — item novo no BACKLOG (não é produto).
