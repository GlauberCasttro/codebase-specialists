#!/usr/bin/env python3
"""Gera a região de comandos de docs/06-referencia-cli.md a partir do `--help` REAL (argparse) — Python 3.9+ stdlib.

Percorre a árvore de subcomandos de `cs.py` e dos parsers de cs-estado, cs-memoria, cs-sessao, cs-rota e cs-autonomo
(os motores em scripts/harness/engine/ e scripts/memory/mem.py) e reescreve SÓ o trecho entre os marcadores
`<!-- cli:inicio -->` e `<!-- cli:fim -->`; o resto do documento é texto humano e fica byte a byte. Os nomes dos
binários saem em português (tabela única nomes.json5), mesmo que o parser ainda carregue o nome antigo no `prog`.

Uso:
  python3 scripts/doctests/gerar_referencia_cli.py --write    # regrava a região
  python3 scripts/doctests/gerar_referencia_cli.py --check    # exit 1 se o documento diverge do --help real
  python3 scripts/doctests/gerar_referencia_cli.py --stdout   # imprime a região sem gravar
A região é gerada com Python >= 3.10: o argparse do 3.9 formata usage e opções de outro jeito.
Exit: 0 ok · 1 diverge (--check) · 3 uso.
"""
import argparse
import importlib.util
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(AQUI)
SKILL = os.path.dirname(SCRIPTS)
DOC = os.path.join(SKILL, "docs", "06-referencia-cli.md")
INI, FIM = "<!-- cli:inicio -->", "<!-- cli:fim -->"
os.environ["COLUMNS"] = "80"   # largura fixa: a saída tem de ser reprodutível

# (nome novo, nome antigo, módulo relativo a scripts/, como obter o parser, título da seção)
BINS = (
    ("cs-estado", "cs-state", "harness/engine/state.py", "build", "estado, máquinas e processo"),
    ("cs-memoria", "cs-mem", "memory/mem.py", "capture", "memória e lições"),
    ("cs-sessao", "cs-session", "harness/engine/session.py", "capture", "sessão"),
    ("cs-rota", "cs-route", "harness/engine/router.py", "capture", "roteador de modelos"),
    ("cs-autonomo", "cs-auto", "harness/engine/auto.py", "build", "modo autônomo (atos humanos só no terminal)"),
)


# Notas que o --help não carrega (o argparse não tem texto de ajuda nessas flags): o gerador as acrescenta logo depois
# do bloco do comando, dentro da região gerada. Chave = `prog` já com o nome novo.
NOTAS = {
    "cs-estado criar historia": (
        "Formatos do test-id de `--reproducao`/`--teste` (vale também em `criar tarefa`; "
        "resolvido pela stack do alvo; só vale teste que EXECUTOU): pytest `tests/test_x.py::test_total`, unittest "
        "pontilhado `tests.test_x.XTest.test_total`, .NET pontilhado `Contoso.Billing.Tests.DiscountTests.TotalNuncaNegativo` "
        "(só em alvo .NET, com `.sln`/`.csproj`; roda `dotnet test --filter FullyQualifiedName~<id>`) ou `cmd:<comando>`. "
        "Se o alvo tem as duas stacks o id pontilhado é ambíguo e o DoR pede `cmd:`."),
    "cs-sessao salvar": (
        "Na árvore de estado, `--feito`/`--proximo`/`--bloqueado`/`--decisao` ficam no carimbo da sessão (campos did, "
        "next, blocked e decision) e o `carregar` mostra did, next, blocked e decision antes dos 8 blocos."),
}


class _Capturado(Exception):
    def __init__(self, parser):
        Exception.__init__(self)
        self.parser = parser


def _capturar(main):
    orig = argparse.ArgumentParser.parse_args

    def falso(self, *a, **k):
        raise _Capturado(self)
    argparse.ArgumentParser.parse_args = falso
    try:
        main(["--help"])
    except _Capturado as c:
        return c.parser
    finally:
        argparse.ArgumentParser.parse_args = orig
    raise AssertionError("main() não chamou parse_args")


def _carregar(rel, nome):
    full = os.path.join(SCRIPTS, rel)
    d = os.path.dirname(full)
    if d not in sys.path:
        sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location("gerar_" + nome.replace("-", "_"), full)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parsers():
    """{nome novo: parser}. Nada é executado: só se lê a definição dos argumentos."""
    if SCRIPTS not in sys.path:
        sys.path.insert(0, SCRIPTS)
    import cs
    out = [("cs.py", cs.build_parser(), "cs.py")]
    for novo, antigo, rel, como, _ in BINS:
        mod = _carregar(rel, novo)
        p = mod.build_parser() if como == "build" else _capturar(mod.main)
        out.append((novo, p, antigo))
    return out


def _filhos(p):
    for a in p._actions:
        if isinstance(a, argparse._SubParsersAction):
            return a
    return None


def _mapa(sp):
    """nome → subparser real (o `choices` de alguns subcomandos aceita qualquer palavra e não itera valores)."""
    return dict(getattr(sp, "_name_parser_map", None) or sp.choices)


def _renomear(p, antigo, novo):
    """troca o prefixo do `prog` em toda a árvore (o motor pode ainda dizer o nome antigo)."""
    # token inteiro: `cs-mem` é prefixo de `cs-memoria` (o motor já renomeado não pode virar `cs-memoriaoria`)
    if antigo != novo and (p.prog == antigo or p.prog.startswith(antigo + " ")):
        p.prog = novo + p.prog[len(antigo):]
    sp = _filhos(p)
    if sp is not None:
        for sub in _mapa(sp).values():
            _renomear(sub, antigo, novo)


_BIN_ANTIGO = re.compile(r"(?<![\w-])(%s)(?![\w-])" % "|".join(re.escape(b[1]) for b in BINS))
_BIN_NOVO = dict((b[1], b[0]) for b in BINS)


def _sem_h(texto):
    """tira as linhas `-h, --help` (e a continuação), como a referência sempre fez; binário antigo citado no texto
    de ajuda sai com o nome novo (mesma regra do `prog`)."""
    texto = _BIN_ANTIGO.sub(lambda m: _BIN_NOVO[m.group(1)], texto)
    out, pular = [], False
    texto = texto.replace("optional arguments:", "options:")  # Python 3.9 diz "optional arguments"
    for linha in texto.rstrip("\n").split("\n"):
        if linha.lstrip().startswith("-h, --help"):
            pular = True
            continue
        if pular and linha.startswith(" " * 10):
            continue
        pular = False
        out.append(linha.rstrip())
    return "\n".join(out)


def _percorrer(p, saida, vistos):
    if id(p) in vistos:
        return
    vistos.add(id(p))
    saida.append("#### `%s`\n\n```text\n%s\n```\n" % (p.prog, _sem_h(p.format_help())))
    if p.prog in NOTAS:
        saida.append(NOTAS[p.prog] + "\n")
    sp = _filhos(p)
    if sp is not None:
        for sub in _mapa(sp).values():
            _percorrer(sub, saida, vistos)


def gerar():
    titulos = {b[0]: b[4] for b in BINS}
    partes = []
    for novo, p, antigo in parsers():
        _renomear(p, antigo, novo)
        if novo == "cs.py":
            partes.append("## `cs.py` — CLI da skill\n")
        else:
            partes.append("## `.swarm/motor/comandos/%s` — %s\n" % (novo, titulos[novo]))
        blocos = []
        _percorrer(p, blocos, set())
        partes.append("\n".join(blocos))
    return INI + "\n" + "\n".join(partes).rstrip("\n") + "\n" + FIM


def aplicar(texto, regiao):
    a, b = texto.find("\n" + INI + "\n") + 1, texto.find("\n" + FIM + "\n") + 1
    if a < 1 or b < a:
        raise SystemExit("marcadores %s / %s ausentes em %s" % (INI, FIM, DOC))
    return texto[:a] + regiao + texto[b + len(FIM):]


def main(argv=None):
    ap = argparse.ArgumentParser(description="gera docs/06-referencia-cli.md a partir do --help real")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help="regrava a região gerada")
    g.add_argument("--check", action="store_true", help="exit 1 se o documento diverge (padrão)")
    g.add_argument("--stdout", action="store_true", help="imprime a região sem gravar")
    ap.add_argument("--doc", default=DOC, help="documento alvo (padrão: docs/06-referencia-cli.md)")
    a = ap.parse_args(argv)
    regiao = gerar()
    if a.stdout:
        sys.stdout.write(regiao + "\n")
        return 0
    with open(a.doc, encoding="utf-8") as fh:
        atual = fh.read()
    novo = aplicar(atual, regiao)
    if a.write:
        if novo != atual:
            with open(a.doc, "w", encoding="utf-8") as fh:
                fh.write(novo)
            print("regravado: %s" % a.doc)
        else:
            print("sem mudança: %s" % a.doc)
        return 0
    if novo != atual:
        sys.stderr.write("docs/06 diverge do --help real; rode --write\n")
        return 1
    print("em dia")
    return 0


if __name__ == "__main__":
    sys.exit(main())
