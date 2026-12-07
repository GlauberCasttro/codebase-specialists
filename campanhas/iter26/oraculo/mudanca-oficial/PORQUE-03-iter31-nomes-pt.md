# PORQUÊ — mudança oficial 03 do oráculo iter26: nomes em português (iter31, fase 1)

Classe: **troca de nome e inversão de trava exigidas por evolução aprovada do produto** (D-65, D-67 itens 1 e 6, D-73,
D-74; processo D-76). Gerada pela tabela única (`nomes.json5`) e pelo mapa (§3, §5).

## Decisões

- D-65 / D-67 item 1: o nome documentado passa a ser o pt; o en é aceito por baixo, fora da ajuda e dos textos emitidos.
  A trava da iter26 "help e textos sem flag pt" se INVERTE para "sem flag en que tenha nome pt na tabela", com a mesma força.
- D-67 item 6: agente `reviewer` → `revisor` (o motor recusa `--by reviewer`: "'reviewer' não é agente gate em team.json5 (gates: revisor)"); `verified_by: reviewer` (dado) fica.
- D-77 item 3: só o valor CONFLITANTE en × pt volta a avisar; nada define aviso de depreciação para o en (ver "Não patcheado").

## Trocas (linhas do arquivo patcheado)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 62-65 | (novo) | `EN_FLAGS = --(type\|as-a\|i-want\|so-that\|reason)`, `EN_EPIC = (new\|criar) epic` — os en das MESMAS 5 flags e do mesmo valor de `PT_FLAGS`/`PT_EPIC` | `flags` `--type`→`--tipo`, `--as-a`→`--como`, `--i-want`→`--quero`, `--so-that`→`--para`, `--reason`→`--motivo`; `valores.cs-state.new` `epic`→`epico` |
| 509-514 | (novo) | `en_hits()` = `pt_hits()` com `EN_FLAGS`/`EN_EPIC` (mesma lista de arquivos, mesma exclusão de `cs-auto`) | idem |
| 793-796 | help reprova `PT_FLAGS` e `\bepico\b` | help reprova `EN_FLAGS` e `\bepic\b` | idem |
| 799-800 | `pt_hits(self.root)` | `en_hits(self.root)` | idem |
| 885 | `--by reviewer` | `--by revisor` | `agentes` `reviewer`→`revisor` |
| 1033-1034 | `pt_hits(r["root"])` | `en_hits(r["root"])` | idem `flags` |
| 1136 | `.claude/orchestrator.md` | `.claude/orquestrador.md` | `arquivos` (mapa §5) |
| 1144 | `--by reviewer` | `--by revisor` | `agentes` |

## Testes afetados

| Teste | Classe | Evidência |
|---|---|---|
| TestCA04.test_ca04_help_sem_flags_pt | TRAVA (invertida) | CONFIRMADO — :785; help traz `--como --motivo --para --quero --tipo` e `epico` |
| TestCA04.test_ca04_textos_emitidos_sem_flags_pt | TRAVA (invertida) | CONFIRMADO — :789; 25 linhas com flag pt |
| TestCA07.test_ca07_apply_reemite_textos_em_ingles | TRAVA (invertida) | CONFIRMADO — :1023; idem depois do upgrade |
| TestCA05.test_ca05_controle_reject_reason_continua | NOME | CONFIRMADO — :874 `--by reviewer` recusado (gates: revisor) |
| TestCA05.test_ca05_lista_de_gate_por_tentativa | NOME | CONFIRMADO — :874 idem |
| TestCA05.test_ca05_lista_de_rejeicoes | NOME | CONFIRMADO — :874 idem |
| TestCA05.test_ca05_ultimo_gate_report_igual_ao_ultimo_elemento | NOME | CONFIRMADO — :874 idem |
| TestCA05.test_ca05_ultimo_reject_reason_igual_ao_ultimo_elemento | NOME | CONFIRMADO — :874 idem |
| TestCA09.test_ca09_close_de_task_orienta_git_add | NOME | CONFIRMADO — :1133 idem |
| TestCA09.test_ca09_orquestrador_emitido_orienta_git_add | NOME | CONFIRMADO — :1125 FileNotFoundError `.claude/orchestrator.md` |
| TestCA04.test_ca04_flags_pt_avisam_depreciacao | TRAVA **não patcheada** | CONFIRMADO — :765; a inversão fiel ("flag en avisa depreciação") não é definida por tabela nem decisão |
| TestCA04.test_ca04_new_epico_avisa_depreciacao | TRAVA **não patcheada** | CONFIRMADO — :770; idem (`new epic` avisaria?) |

## Não patcheado (decisão do founder)

Os dois testes "pt avisa depreciação" seguem como estão e seguem vermelhos: a inversão com a mesma força exigiria que a
flag en (`--type …`) e `new epic` imprimissem aviso de depreciação, o que nenhuma decisão define (nomes.json5: "inglês
aceito por baixo, compatibilidade não documentada"; D-77 item 3 só fala do valor conflitante). Opções para o founder:
(a) o en avisa depreciação (o produto muda e o patch inverte o teste); (b) o en é silencioso (mudança oficial que
troca a exigência por "en aceito, exit 0, sem aviso", que é outra garantia); (c) manter vermelho conhecido.

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip (51 defs, 87 asserções antes e depois).
- `pt_hits`, `PT_FLAGS`, `PT_EPIC` ficam: o controle `test_ca07_controle_fixture_legada_tem_texto_pt` continua provando que o alvo 0.13.1 tem texto antigo que o upgrade precisa reemitir.
- Testes que executam flags en/pt (`test_ca04_flags_en_criam_task_us`, `test_ca04_pt_e_en_gravam_igual`…) ficam: são a compatibilidade.
- `test_ca08_controle_outro_arquivo_do_claude_continua_acusado` (passa) grava em `.claude/orchestrator.md`, que agora é arquivo novo em `.claude/` — continua acusado; não mexido.
- `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter26/oraculo/mudanca-oficial/03-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 de `test_iter26.py`: 691fb67aad7d5739b03d507a3449e4e2f342e73599ac825c7fb6e46bb60cde6d →
  7202fd5b2e77ff9e281f87984acc1b7d28f308b518fa3fe3b956fac52fd3e333
- Aplicado numa cópia temporária do congelado e `python3 -m py_compile` OK. Não rodado contra a cópia do corretor (é do tech-lead, D-76).

## 2ª rodada (D-78)

A seção "Não patcheado (decisão do founder)" acima foi decidida: D-78 item 1 = opção (b) da 1ª rodada na forma "o pt é
o nome oficial — aceito, exit 0, SEM aviso de depreciação, efeito correto" (o inglês é compatibilidade silenciosa).
Resíduo medido pelo tech-lead: os 2 testes abaixo, ambos com `stderr=''` (CONFIRMADO: asserções :776 e :781 lidas + a
linha da falha na saída completa).

| linha (patcheado) | antes | depois | motivo |
|---|---|---|---|
| 774-782 `test_ca04_flags_pt_avisam_depreciacao` | exit 0 + `assertRegex(err, DEPREC)` | exit 0 + `assertNotRegex(err, DEPREC)` + `criado <ID>` impresso + o item gravado com `type/as_a/i_want/so_that` = `US/cliente/cupom/pagar menos` | F-1 |
| 785-792 `test_ca04_new_epico_avisa_depreciacao` | exit 0 + `assertRegex(err, DEPREC)` | exit 0 + `assertNotRegex(err, DEPREC)` + `criado <ID>` + o item gravado com `kind: "epic"` e `objective: "x"` | F-1 |

A única asserção trocada é a autorizada pela D-78 item 1 (exige aviso → exige ausência); as de efeito são novas
(o teste antigo só olhava o exit). Os nomes dos testes ficam (o portão reprova `def` renomeado).

- Nenhum `def test_*` removido/renomeado (53); asserções 87 → 91; nenhum skip novo.
- sha256 de `test_iter26.py` (congelado → patch completo desta rodada):
  691fb67aad7d5739b03d507a3449e4e2f342e73599ac825c7fb6e46bb60cde6d →
  4ee160dfa5c2f5dc79058916a20e9b8dfb3f270cca747b8f56917feee487452a
- Patch regenerado a partir do congelado ORIGINAL; `patch -p1 --dry-run` e aplicação limpos; `py_compile` OK (python3 e
  3.9). Não rodado contra a entrega (é do tech-lead).
