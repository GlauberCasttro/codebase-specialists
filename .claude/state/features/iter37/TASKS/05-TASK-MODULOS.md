# 05-TASK-MODULOS — Regras de Ruby, Rust e TypeScript/JavaScript

id: 05-TASK-MODULOS
feature: iter37
tipo: CORRECAO
grupo: G3
agente: corretor (papel; o executor real e o model passado vão para o Handoff)
CA: CA-04, CA-05, CA-06, CA-09
depends: 02-TASK-MOTOR (usa o contrato do motor)
status: PENDENTE
gate: PENDENTE
complexidade: normal

## Goal
Criar `ligacoes_ruby.py`, `ligacoes_rust.py` e `ligacoes_ts.py`: constante Ruby sem `require`, caminho `crate::`, `super::` e `self::` sem
`use`, e nome importado que passa por arquivos que reexportam até o arquivo que declara. NÃO tirar a ligação com o arquivo que
reexporta; NÃO mudar JavaScript sem reexportação.

## Contexto
CA-04. Medido em `local/criar-iter37/lings/mede.py`: Ruby e Rust perdem o uso sem import; TypeScript para no `index.ts`. Hoje:
`scripts/scan/l1_graph.py:296` (Ruby), `:313` (Rust), `scripts/scan/tests/test_precision.py:402` (workspaces e reexportação).

## Subtasks
1. Ruby: constante com e sem módulo; classe aberta em dois arquivos conta como ambígua.
2. Rust: caminho completo no código, `use` em grupo, `pub use` que reexporta, `mod` em linha.
3. TypeScript/JavaScript: `export *`, `export { x } from`, apelido, `import type`, círculo e workspaces.
4. Escrever `test_iter37_modulos.py` e rodar o oráculo nos 2 Pythons.

## Invariants
- Só stdlib, Python 3.9+; nenhum processo externo novo no scan.
- Na dúvida entre dois destinos, não liga e conta como ambíguo.
- Mesma entrada, mesma saída nos 2 Pythons. Nenhum `def` existente some.
- `test_precision` segue verde sem mudança.

## Scope IN / OUT
IN: Ruby, Rust, TypeScript, JavaScript. OUT: C#, Go, Java, Kotlin, PHP, Vue, Svelte.

## Arquivos permitidos
- `scripts/scan/ligacoes_ruby.py`
- `scripts/scan/ligacoes_rust.py`
- `scripts/scan/ligacoes_ts.py`
- `scripts/scan/tests/test_iter37_modulos.py`

## AC
- TestCA04 verde nos 2 Pythons; nos projetos reais de Rust e de TypeScript, 0 errada em 60 ligações sorteadas com semente fixa e conferidas por leitura.

## DoD
- Régua seletiva verde nos 2 Pythons; diff só nos arquivos permitidos; revisão isolada APPROVED; Handoff preenchido.

## Verificação
```bash
cd campanhas/iter37/oraculo && for p in python3 /usr/bin/python3; do CS_SKILL_DIR=../../../local/work/iter37/codebase-specialists $p -m unittest test_iter37.TestCA04 || exit 1; done
```

## Handoff
