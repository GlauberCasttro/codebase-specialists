# PORQUÊ — mudança oficial 02 do oráculo iter16: nomes em português (iter31, fase 1)

Decisões: **D-65** (nomes do produto em português; inglês aceito por baixo pela CLI), **D-67** (sugestões do motor em
pt), **D-73/D-74** (jargão fica; palavra comum vai a pt), **D-76** (uma mudança oficial por oráculo, só troca de nome
pela tabela única; o que seguir falhando depois da troca sai do patch e vira possível regressão).

Fonte única: `nomes.json5` (chaves `arquivos`, `binarios`, `subcomandos`) e mapa §2/§3/§5.

## Trocas (linha do congelado → antigo → novo → fonte)

| Linha | Antigo | Novo | Fonte |
|---|---|---|---|
| 849 | `.claude/orchestrator.md` | `.claude/orquestrador.md` | nomes.json5 `arquivos` / mapa §5 |
| 865 | `"cs-state close" in st` | `"cs-estado fechar" in st` | `binarios.cs-state`, `subcomandos.cs-state.close` / mapa §2-§3 |
| 867 | mensagem `` `cs-state close` `` | `` `cs-estado fechar` `` | idem |
| 869 | `st.index("cs-state close")` | `st.index("cs-estado fechar")` | idem |
| 870 | mensagem `` `cs-state close` `` | `` `cs-estado fechar` `` | idem |

Linhas trocadas: 5.

## Testes afetados (falhas na cópia: 1 ERROR)

| Teste | Classe | Evidência |
|---|---|---|
| TestU5OrchestratorInstruiCommitAntesDoClose (setUpClass → test_fluxo_manda_commitar_allowed_paths_depois_do_pass_e_antes_do_close) | NOME | ERROR FileNotFound `<T>/cs-emit-…/.claude/orchestrator.md` (linha 849) — CONFIRMADO para o arquivo; o texto `cs-estado fechar` no passo do fluxo é SUSPEITA (não li o kernel emitido pela cópia) |

## O que NÃO muda

- A asserção continua igual em força: um passo de "Como o fluxo anda" manda commitar os `allowed_paths` depois do
  PASS e ANTES do fechamento da task, agora pelo comando que o texto emitido cita (`cs-estado fechar`).
- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip novo.
- A seção `## Como o fluxo anda` (já pt) e os testes U5 de check-diff (rodam `state.py` com subcomandos/flags em
  inglês, compatibilidade; time da fixture com o próprio `reviewer`) não mudam. `ESPEC.md`, `base.txt` e `medir.py`
  não mudam.

## Conferência

- Patch: `campanhas/iter16/oraculo/mudanca-oficial/02-iter31-nomes-pt.patch` (aplicar da raiz com `patch -p1`).
- sha256 `test_uso_real.py`: 3093c67cca55a911ea69b24069837bc4cde402109fdd17f8c897b6951dcb5620 →
  17157a6202ed2ce25ed7a1c5bb90853a8ff4ed71656bb92946ef781c564ed1f3
- Conferido: `patch -p1 --dry-run` e aplicação numa cópia temporária do congelado + `python3 -m py_compile` OK.
  Ainda NÃO rodado contra a cópia do corretor (o tech-lead roda, D-76).
