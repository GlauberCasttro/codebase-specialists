# PORTE-WINDOWS — o que levar da `release/desenv-mac` para a branch Windows

Registro de TODA melhoria do produto feita nesta máquina (macOS) que precisa ir para a versão Windows.
Pedido do founder (2026-10-08). Atualizado a cada feature entregue (commit de produto) — quem fecha a feature
acrescenta a seção dela aqui antes do `/salvar-sessao`.

## Como portar (recomendação)

1. Uma versão por vez, na ordem abaixo (cada uma tem migração no `references/migrations.json5` que depende da
   anterior).
2. `git cherry-pick <commit>` SÓ dos commits de PRODUTO listados (nunca os `state:` nem `harness:` — `.claude/` é o
   harness de desenvolvimento desta máquina).
3. Conflito ⇒ resolva preservando a adaptação Windows; rode as suítes (`scripts/*/tests`, `evals/tests`) e o oráculo
   da campanha (`campanhas/<id>/oraculo/`) no Python da máquina Windows.
4. Confira os "riscos Windows" de cada item — o produto nunca foi testado em Windows; os pontos sensíveis estão
   marcados.

Pontos sensíveis gerais do produto em Windows (valem para todas as versões):
- lock por `fcntl` não existe (cai para execução em série: `hcore.py:302`, `mem.py:146`);
- `install.py` liga o pre-commit por **symlink** (`os.symlink`, `install.py:~386`) — em Windows exige modo
  desenvolvedor ou admin; sem isso, copiar o hook;
- hooks git são `#!/bin/sh` (`.swarm/bin/cs-precommit`) — funcionam no Git for Windows (bash embutido);
- caminhos: o motor normaliza para `/` (`hcore.norm_rel`); conferir onde há `os.sep`;
- scripts do harness de desenvolvimento (`.claude/tools/*.sh`, `/usr/bin/python3` como 2º Python) são desta máquina —
  não vão para o Windows.

---

## 0.10.0 — iter18 · commit `5e8f6b2` (2026-10-06) · origem: uso real na segunda cobaia .NET

| # | Melhoria | Arquivos |
|---|---|---|
| R1 | `tree_sha256` só sobre arquivos rastreados ou não ignorados (`git ls-files -co --exclude-standard`): bin/obj de uma task não invalidam o accept de outra | `scripts/harness/engine/engine.py`, `cmds.py` |
| R2 | `reverify` a partir de VERIFIED/REVIEWED quando a árvore mudou; reviews preservadas se os files_changed não mudaram | `machines.json5`, `engine.py`, `cmds.py`, `views.py`, `tests/test_cobertura_maquinas.py` |
| R3 | cartão do gate manda o gate registrar o próprio `cs-state review` | `scripts/emit/render.py` |
| R4 | kernel do orquestrador proíbe ditar o veredito ao gate | `assets/templates/orchestrator.md` |
| R5 | pre-commit (`--staged`) barra allowed_paths de task com delegação não ACCEPTED | `scripts/harness/engine/guard.py` |
| R6 | bashscan: `git check-ignore/ls-remote/count-objects` são somente leitura | `scripts/harness/engine/bashscan.py` |
| R7 | allowed_paths = território inteiro recusado no check/start; `amend` em item da árvore não iniciado | `engine.py`, `state.py`, `tree.py` |
| R8 | versão 0.10.0 + migração harness+emit | `VERSION`, `README.md`, `references/migrations.json5`, `docs/09-upgrade.md` |

Testes: `scripts/harness/tests/test_iter18_a_escopo.py`, `test_iter18_b_bashscan.py`, `test_iter18_b_precommit.py`;
oráculo `campanhas/iter18/oraculo/`.
Riscos Windows: R1 chama `git ls-files -z` (ok no Git for Windows); `git check-ignore` idem.

## 0.10.1 — iter20 · commit `97a1718` (2026-10-07) · B-13

| # | Melhoria | Arquivos |
|---|---|---|
| U1–U4 | pre-commit aceita o resultado do próprio `upgrade --apply`/`emit`/`harness install` por **atestado** (sha256 por arquivo escrito, ancorado no ledger encadeado); edição/remoção à mão continua barrada; `--no-renames` (remoção do motor não passa como renomeação para o backup) | `scripts/harness/engine/attest.py` (novo), `guard.py`, `scripts/harness/install.py`, `scripts/harness/cli.py`, `scripts/emit/apply.py`, `scripts/emit/cli.py` |
| — | install grava `.swarm/harness/.gitignore` com `__pycache__/` | `scripts/harness/install.py` |
| U5 | versão 0.10.1 (0.9.0 → 0.10.1 aplica as duas migrações) | `VERSION`, `README.md`, `references/migrations.json5`, `docs/09-upgrade.md` |

Testes: `scripts/harness/tests/test_iter20_atestado.py`; oráculo `campanhas/iter20/oraculo/`.
Riscos Windows: o atestado mora em `<git-dir>/codebase-specialists/atestado.json` (usa `git rev-parse --git-dir`);
sha256 é sobre BYTES — **atenção a `core.autocrlf`**: se o Git converter CRLF no checkout/stage, o sha do blob staged
pode divergir do que a ferramenta gravou ⇒ o commit do upgrade seria barrado. Recomendado no alvo Windows:
`git config core.autocrlf false` (ou `.gitattributes` com `* -text` para `.swarm/**` e artefatos emitidos) e testar o
U1 do oráculo iter20 lá.

## 0.11.0 — iter19 · commit `c2b74ae` (2026-10-11) · B-14

Estado de entidades em JSON padrão (ordem de leitura, indent 2, chaves em inglês com aliases pt na leitura,
`_generated_by`), `amend` refletido no arquivo no mesmo evento (`history` com before/after/reason), `cs-state show`,
`cs-state migrate state-format [--dry-run]` (um evento `arvore.format` com o mapa de caminhos; idempotente) e a ação
`state-format` no `cs.py upgrade --apply` (validate --strict antes/depois, backup restaurado em falha).
Arquivos para cherry-pick (23): `scripts/harness/engine/{auto,autonomy,cmds,hcore,selftest,session,state,tree,validate}.py`,
`scripts/harness/tests/{test_iter19_estado,test_iter20_atestado}.py`, `scripts/upgrade/{core,version}.py`,
`scripts/upgrade/tests/test_iter19_upgrade.py`, `VERSION`, `README.md`, `references/{migrations.json5,ARCHITECTURE.md}`,
`docs/{01-conceitos,05-sessao-e-retomada,06-referencia-cli,09-upgrade,10-arvore-de-estado}.md`.
Riscos Windows: escrita de `.json` com `\n` explícito (conferir que não vira CRLF com `core.autocrlf`); renomeação
`.json5`→`.json` em disco (arquivo aberto no editor pode travar o rename); oráculos iter18 R8 / iter20 U5 fixam versão
(B-32) — rodar só R1–R7 e U1–U4.

## 0.12.0 — iter21 · commit `7fdb431` (2026-10-12) · B-22, B-23, B-24, B-27

Caderno `.claude/agent-memory/<agente>/MEMORY.md` (bloco gerado pelo cs-mem + área livre), guard/pre-commit do caderno
(só o dono, só fora do bloco; bloco aceito só se igual ao render do cs-mem), brief com memória reservada e termos por
relevância, rastro de buscas com dono, `consultei:` conferido, `/correct` com "quem errou", prévia e confirmação,
supersede/retract, upgrade que regenera os cadernos. Oráculos de versão relativos (B-32).
Arquivos para cherry-pick (24): `scripts/memory/mem.py` + `scripts/memory/tests/{test_iter21_ciclo2,test_iter21_memoria,test_iter21_r1,test_mem}.py`,
`scripts/harness/engine/{brief,cmds,guard,hcore,state,views}.py`, `scripts/harness/tests/test_iter21_motor.py`,
`scripts/upgrade/core.py`, `scripts/upgrade/tests/test_iter19_upgrade.py`, `scripts/emit/platforms.py`,
`scripts/emit/tests/test_iter21_emit.py`, `assets/templates/{correct,memory}.md`, `docs/{03-memoria-e-licoes,06-referencia-cli,09-upgrade}.md`,
`references/migrations.json5`, `VERSION`, `README.md`; e os oráculos `campanhas/iter18..21`.
Riscos Windows: CRLF no caderno é normalizado no pre-commit (testado por bytes, não com `core.autocrlf` real);
NOTEBOOK_RE case-insensitive e symlink divergente recusado (no Windows conferir junction/`\`); `--paths` com globs usa
`/`; a prova real chama `claude -p` (conferir o binário e o stream-json).

## 0.12.1 — iter22 · commit `da30e17` (2026-10-12) · B-35

`cs-state show` liberado no guard (STATE_SUB main e any) + varredura argparse × guard (subcomando sem regra reprova).
Arquivos para cherry-pick: `scripts/harness/engine/guard.py`, `scripts/harness/tests/test_iter22_*.py`,
`scripts/emit/tests/test_iter21_emit.py`, `references/migrations.json5`, `docs/09-upgrade.md`, `VERSION`, `README.md`;
oráculo `campanhas/iter22`. Riscos Windows: nenhum novo (só lista de subcomandos).

## 0.12.2 — iter24 · commit `b757d1f` (2026-10-13) · B-44, B-45, B-46, B-47 (parcial)

Hotfix de segurança do guard: harness por `sh|bash`, `python3 -m`, `-W/-X`, `cd .swarm/harness` e caminho por
variável/`~` (normpath antes do regex); `ln`/`cp -l` e escrita por hardlink (nlink>1) de protegido; registros humanos
(approvals.jsonl, team-approvals.jsonl, acceptance.json5, run.json5, team.json5) não graváveis; destinos de `--output=`,
`-o`, `-O`, `-C`, `-d`; inline com flags combinadas e stdin fail-closed; git que desliga hooks / push forçado ou
protegido / branch -D protegida / remote set-url|add / reflog expire.
Arquivos para cherry-pick (10): `scripts/harness/engine/{bashscan,guard,hcore,auto}.py`,
`scripts/harness/tests/{test_iter24_guard,test_guards}.py`, `references/migrations.json5`, `docs/09-upgrade.md`,
`VERSION`, `README.md`; oráculo `campanhas/iter24`.
Riscos Windows (o bashscan modela shell POSIX): `os.path.normpath` no Windows troca `/` por `\` — o regex
`\.swarm/(harness|bin)/` precisa de `posixpath.normpath` ou de casar os dois separadores; hardlink no NTFS existe
(`st_nlink` funciona em Python 3.9+), mas `os.walk` com junctions pode laçar; FS case-insensitive (B-55: `.SWARM`,
`:MAIN`) é o padrão no Windows — tratar caixa antes de portar; comandos PowerShell (`Copy-Item`, `New-Item
-ItemType HardLink`, `Out-File`) não são modelados.

## 0.13.0 — iter23 · commit `933012d` (+ `1d3d78d` oráculo iter10) (2026-10-14) · B-19, B-28, B-39..B-43, B-59, B-60

Fluxo da árvore: `drop`/`amend` de task não iniciada, sprint fecha com DROPPED, uma sprint aberta por épico, DoR
estático no `new task`, `plan <story> --sprint`, textos emitidos e Makefile com `new`/`plan`/`drop` (`new-epic`),
auto-memória do Claude Code liberada ao principal, `cs-state version` + `version` no MANIFEST, upgrade que aponta
itens presos.
Arquivos para cherry-pick (26): `scripts/harness/engine/{tree,state,guard,hcore,validate}.py`,
`scripts/harness/tests/{test_iter23_arvore,test_iter19_estado}.py`, `scripts/harness/install.py`,
`scripts/emit/{render,platforms}.py`, `scripts/emit/tests/test_iter23_emit.py`,
`assets/templates/{orchestrator,product-process,plan-sprint}.md`, `docs/{02-harness,06-referencia-cli,09-upgrade}.md`,
`references/{harness.md,ARCHITECTURE.md,migrations.json5}`, `scripts/upgrade/core.py`,
`scripts/upgrade/tests/test_iter23_upgrade.py`, `VERSION`, `README.md`; oráculos `campanhas/iter23` e a mudança
oficial em `campanhas/iter10`.
Riscos Windows: o slug da auto-memória é derivado do realpath com todo [^A-Za-z0-9] → '-' (no Windows o caminho tem
`C:\` — conferir como o Claude Code nomeia a pasta lá antes de portar o `in_auto_memory`); `os.lstat().st_nlink`
funciona no NTFS (Python 3.9+); `stuck_items` roda `sys.executable -I -c` com o caminho do alvo em argv (sem shell —
ok com espaços); `HOME` vs `USERPROFILE` para achar `~/.claude/projects/`.

## 0.13.1 — iter25 · commit `633a307` (+ `bac0e0f` oráculo iter23) (2026-10-17) · B-64

Cada item da árvore grava o `status` canônico em inglês (TODO/BACKLOG/ACTIVE/DONE/DROPPED e o par M2), derivado de
`tree.status_code`; validate confere; upgrade com a ação `item-status` (`cs-state migrate item-status`).
Arquivos para cherry-pick: `scripts/harness/engine/{tree,hcore,engine,state}.py`,
`scripts/harness/tests/test_iter25_status.py`, `scripts/upgrade/{core,version}.py`,
`scripts/upgrade/tests/test_iter25_upgrade.py`, `references/migrations.json5`, `docs/{09-upgrade,10-arvore-de-estado}.md`,
`VERSION`, `README.md`; oráculo `campanhas/iter25` e a mudança oficial 02 em `campanhas/iter23`.
Riscos Windows: regravação de arquivos de item (fim de linha CRLF vs LF no texto comparado para "só regrava se mudou").

## 0.14.0 — iter26 · commit `8401adc` (+ oráculos `244006a`, `d12e026`, `58ebdc9`, `e920288`) (2026-10-19) · B-49, B-67

Sem campos mortos nas tasks; `kind: "epic"`; `repro_steps`; CLI/templates/docs em inglês com aliases pt depreciados;
`rejections`/`gate_history` por tentativa; `delegation.usage` (tokens do transcript) no guard; verify aceita o caderno
regravado pelo harness; `close` e orquestrador citam o `git add .swarm`.
Arquivos para cherry-pick (39): lista em `.claude/state/archive/iter26/iter26.md` (seção Arquivos da feature).
Riscos Windows: o guard lê o transcript do subagente inteiro linha a linha (caminho com `\` e encoding UTF-8 explícito);
o verify compara a área livre do caderno com `git show HEAD:<caminho>` (separador `/` no pathspec do git);
`git add -A .swarm` no texto emitido vale igual no Windows.

## 0.15.0 — iter27 · commit `362f3c7` (+ oráculos `eb78812`, `92bf0fc`, `f54dcc9`, `f5b2e51`) (2026-10-27) · B-68, B-71, B-72

Flags en em todos os subcomandos de `cs-state`, `cs-auto` e `cs-route` (pt como alias, um aviso por chamada; en vence);
`--include-emitted` no lugar de `--allow-outside` (alias escondido); textos emitidos/docs sem flag pt; doctest cobre o
`cs-auto`; `--dry-run` do `new` mostra o item; memória interna do item e da sessão em en (entrada única
`hcore.item_in`/`session_in`; disco byte a byte igual ao da 0.14.0); migração 0.15.0 (harness, item-status, emit)
normaliza `kind: "epico"` → `"epic"`.
Arquivos para cherry-pick (63): lista em `.claude/state/archive/iter27/iter27.md` (seção Arquivos da feature).
Riscos Windows: o invariante "bytes iguais" do arquivo do item depende de gravar com `\n` (conferir `newline` nas
escritas e `core.autocrlf` no alvo, senão a `item-status` regrava todos os itens); o aviso de depreciação sai num único
`stderr.write` com acentos (console cp1252 — conferir `PYTHONIOENCODING`); o plano do upgrade cita
`.swarm/events.jsonl` com `/`; os testes novos extraem o id com `criado (\S+) em` da saída do `new`.

## 0.16.0 — iter28 · commit `53a1034` (+ oráculo `bfa17b8`) (2026-10-29) · B-79, B-83

Rollup da story composta (TODO até a 1ª task iniciar, ACTIVE depois; feature/sprint/épico seguem ACTIVE; sem código de
status novo); o `next` sugere `close` de story/feature/sprint/épico prontos (`ready_to_close`); o `plan` de story numa
sprint deixa de ser beco (`planned_step` citado pelo `next` e pela recusa do `start`); os 15 comandos de nível do board
plano num alvo em árvore recusam apontando o comando da árvore (`LEGACY_LEVEL_TO_TREE`, RC 1); `tree_transitions` na
`machines.json5` (24 + 11) com teste de guardas por `ast`/`tokenize`; `new story` com DoR (`dor_us`); migração 0.16.0
(harness, item-status, emit) regrava o status das stories.
Arquivos para cherry-pick (22): lista em `.claude/state/archive/iter28/iter28.md` (seção Arquivos da feature).
Riscos Windows: a `item-status` regrava o arquivo da story quando o status derivado muda — gravar com `\n` (conferir
`newline` e `core.autocrlf`, senão todos os itens parecem divergentes no `validate --strict`); `test_iter28_rollup.py`
monta o caminho do item com `"/"` (`tree_root(root) + "/" + it["path"]`) e os testes casam ids com `sid + "/"` (id da
task, não caminho — ok); `test_iter28_transicoes.py` lê `tree.py` com `encoding="utf-8"` e tokeniza linhas unidas por
`"\n"` (CRLF no checkout muda o texto do segmento, não o token — conferir); `aceite.ok` aberto sem `encoding`; as dicas
e recusas novas têm acentos e crases (console cp1252 — `PYTHONIOENCODING`).

## 0.21.0 — iter35 · em andamento (commit no fechamento) · B-123, B-112, B-130 (D-92, D-103..D-106)

Árvore canônica do alvo: o rastro da fábrica (sondas, painel, etapas, cartões, entrevista, ledger, relatório, manifesto
do emit, `sanitize.json5`, cópia do exame, backups) sai do alvo para a PASTA DA FÁBRICA, `$CS_FABRICA_DIR` (absoluto) ou
`~/.codebase-specialists`, + `/<basename(realpath)>-<sha256(realpath)[:12]>` (`scripts/cslib/fabrica.py`,
`scripts/cslib/zonas.py`, seção `fabrica` de `scripts/harness/engine/nomes.json5`); inventário, grafo e roteiros em
`.swarm/projeto/conhecimento/`; install sem `LEIA-ME.md`/`docs/`; emit sem `.swarm/fonte/`; upgrade com a ação
`mover-para-fabrica`; trava de escrita fora do alvo (`ensure_inside_fabrica`: recusa `..`, outro alvo e symlink).
Arquivos para cherry-pick: lista em `.claude/state/archive/iter35/iter35.md` (seção Arquivos da feature), depois do fechamento.
Riscos Windows: (1) a chave da pasta é o sha256 do `realpath` — no Windows o caminho real muda com letra de unidade e
caixa (`C:\` × `c:\`), e dois caminhos do mesmo alvo podem dar pastas diferentes: normalizar (`os.path.normcase`) antes
do hash; (2) `~` vem de `expanduser` (USERPROFILE/HOMEDRIVE no Windows); `zonas._abrevia_home` compara com caixa
(revisor da iter35): no Windows não abrevia se a caixa diferir — usar `normcase` na comparação (falha segura: só deixa
de abreviar); (3) a trava e o replace recusam symlink em cada nível (`os.path.islink`) — junction/reparse point do
Windows não é `islink`: conferir `os.path.realpath` + comparação de prefixo como segunda barreira; (4) o portão confere
`~/.codebase-specialists` antes/depois e os testes usam `CS_FABRICA_DIR` temporário — no Windows o HOME dos testes é
`USERPROFILE`, que os helpers que trocam `HOME` não cobrem; (5) mensagens com o caminho real da fábrica (erro de
conserto) mostram `\` — os oráculos casam `/` em regex (iter16 U3): conferir.

## 0.22.0 — iter32 · 2026-12-29 · `2de1e4f` · B-104, B-106..B-109, B-138 (D-112..D-114)

O guard recusa o que não consegue analisar: `scripts/harness/engine/{bashscan,guard,hcore}.py`. Leitura do texto como o
shell lê (continuação de linha, aspa de comentário, script em duas leituras), git por ambiente e por config, programa
desconhecido antes do git, variável no caminho do script, flag repetida, proteção de caminho sem caixa. Catálogo só com
`{kind: "harness"}`. Arquivos para cherry-pick: `.claude/state/archive/iter32/iter32.md` (seção Arquivos da feature).
Riscos Windows: (1) a leitura segue bash e zsh; PowerShell e cmd têm outra sintaxe (crase é continuação de linha no
PowerShell, `%VAR%` e `^` no cmd) e nada disso é analisado; (2) `git.exe`, `python.exe` e caminhos com `\` precisam casar nas
listas de programas e em "caminho terminado em `/git`"; (3) a proteção já ignora a caixa, o que serve ao NTFS, mas a
permissão é exata: `SRC\x` pode ser recusado ao dono do território; (4) CRLF em script é tratado (`\r` antes da quebra),
conferir com `core.autocrlf`; (5) os testes de efeito real usam `bash`, `zsh` e `git` do sistema.

## Pendentes no BACKLOG que também afetarão o Windows

B-19 (descarte de task não iniciada), B-21 (chaves do mandato em inglês), B-25, B-26, B-27, B-28 (`cs-state add` →
`new` nos textos emitidos).
