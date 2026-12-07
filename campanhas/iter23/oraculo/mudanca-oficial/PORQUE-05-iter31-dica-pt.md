# PORQUÊ — mudança oficial 05 do oráculo iter23: dica dos itens presos em português (iter31, fase 1)

Classe: **troca de nome exigida por evolução aprovada do produto** (D-80; processo D-76; aplicada sobre a 04, D-81).
Só o regex da trava do CA-08 (`TestCA08._lists_stuck`) e a mensagem de falha que o acompanha.

## Decisões

- D-80: a dica de itens presos do upgrade (`scripts/upgrade/core.py`) passa de
  `cs-state drop <ID> --reason ...  |  emendar: cs-state amend <ID> --field ... --after ... --reason ...` para
  `cs-estado descartar <ID> --motivo '<motivo>'  |  emendar: cs-estado emendar <ID> --campo <campo> --depois '<valor>' --motivo '<motivo>'`.
  Sem mudança de comportamento.
- D-76: oraculista separado, só a troca de nome; nenhuma asserção afrouxada.
- Mesmo padrão da 04 (`CMD_RE` aceita `cs-(?:state|estado)`): aceita o par en OU o par pt.

## Troca (linhas do arquivo patcheado)

| Linha | Antes | Depois | Motivo |
|---|---|---|---|
| 871 | `re.search(r"cs-state (drop\|amend) " + re.escape(iid), near)` | `re.search(r"(?:cs-state (?:drop\|amend)\|cs-estado (?:descartar\|emendar)) " + re.escape(iid), near)` | D-80: a dica do upgrade cita `cs-estado descartar\|emendar <ID>`; o par en segue aceito (o inglês segue aceito por baixo, D-65) |
| 872-873 | mensagem cita só `` `cs-state drop\|amend <ID> ...` `` | cita `` `cs-state drop\|amend <ID> ...` ou `cs-estado descartar\|emendar <ID> ...` `` | acompanha o regex |

## Testes afetados

| Teste | Classe | Evidência |
|---|---|---|
| TestCA08.test_ca08_plano_lista_itens_presos_com_comando | NOME | falha medida pelo tech-lead (dado): "SPR-001/01 (fix) sem o comando `cs-state drop\|amend SPR-001/01 ...` junto" |
| TestCA08.test_ca08_apply_relata_itens_presos_sem_alterar | NOME | idem |

## O que NÃO muda

- Nenhuma asserção removida ou enfraquecida; nenhum `def test_*` removido ou renomeado; nenhum skip
  (43 `def test_*`, 85 `self.assert*`, 0 `skip` antes e depois).
- O ID continua obrigatório logo depois do comando e escapado (`re.escape`); a janela (linha do ID −1 a +3) não muda.
- Mistura de pares segue reprovando: `cs-estado drop <ID>` e `cs-state descartar <ID>` não casam.
- O resto do CA-08 (item preso no mesmo caminho, JSON igual sem `status`/`_generated_by`, vocabulário canônico) não muda.
- `ESPEC.md` e `base.txt` não mudam.

## Conferência

- Patch: `campanhas/iter23/oraculo/mudanca-oficial/05-iter31-dica-pt.patch` (aplicar da raiz com `patch -p1`, depois da 04).
- sha256 do patch: 792332be54949553a1d3fa2ad2c4075076d73242c0e1f0e5c45d458c3c1aa740
- sha256 de `test_iter23.py`: f3fb13454bcf830dc0437ae83ffc6d1d952b41cd275d55a0874cd7b24ee30762 →
  f710a069bf59adf8929a3fd88a16b4570367e61a7268b4d4c6be7aff97e43687
- Aplicado numa cópia temporária do congelado (`patch -p1 --dry-run` e aplicação) e `py_compile` OK em `python3`
  e `/usr/bin/python3`. Prova do regex com a própria `_lists_stuck` extraída do arquivo patcheado, ID `SPR-001/01`:
  casa a dica en e a pt; não casa `cs-estado drop <ID>`, `cs-state descartar <ID>`, a dica sem o ID, outro ID nem
  o ID com `/` trocado (escape). O regex antigo reprova a dica pt (reprodução da falha).
  O oráculo patcheado NÃO foi rodado contra a cópia do corretor (fora do escopo do oraculista; é do tech-lead, D-76).
