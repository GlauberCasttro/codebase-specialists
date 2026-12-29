"""Pasta da fábrica por alvo: onde mora o rastro da fábrica (sondas, painel, entrevista, relatório, ledger, cópias,
rascunhos) FORA do repositório-alvo (D-103).

    <raiz>/<nome do alvo>-<hash do caminho real>/

- `<raiz>` = $CS_FABRICA_DIR (o PAI das pastas; usado nos testes) ou `~/.codebase-specialists` (de `expanduser`, que
  funciona no Windows — RNF-03).
- `<nome>` = basename do caminho REAL do alvo; `<hash>` = 12 primeiros hex do sha256 do caminho real (UTF-8): dois
  alvos com o mesmo nome em caminhos diferentes têm pastas diferentes; o alvo aberto por symlink usa a do caminho real.
- Quais zonas da `.swarm/` moram aqui: seção `fabrica` de `scripts/harness/engine/nomes.json5` (lida por `zonas`).
- O motor copiado ao alvo (`harness/engine/hcore.py`) repete esta fórmula (`pasta_fabrica`); o teste
  `test_iter35_fabrica` confere que as duas dão o mesmo caminho.

Consulta pura, exceto `garantir` e `ensure_inside_fabrica` (a trava de escrita: só a pasta da fábrica DO alvo).
Erro que pede ao usuário para consertar algo aqui mostra o caminho REAL abreviado com `~` (`zonas._abrevia_home`).
"""

import hashlib
import os

from .errors import CsError
from .zonas import _abrevia_home  # zonas só importa este módulo de forma tardia (sem ciclo)

ENV_DIR = "CS_FABRICA_DIR"
PADRAO_DIRNAME = ".codebase-specialists"


def raiz_das_pastas():
    """Pai das pastas da fábrica (absoluto, sem resolver symlink)."""
    env = os.environ.get(ENV_DIR)
    base = os.path.expanduser(env) if env else os.path.join(os.path.expanduser("~"), PADRAO_DIRNAME)
    if not os.path.isabs(base):
        raise CsError("raiz da pasta da fábrica não é absoluta: %s" % base,
                      "defina %s com um caminho absoluto (ou o HOME do usuário)" % ENV_DIR)
    return os.path.abspath(base)


def nome_da_pasta(target):
    real = os.path.realpath(target)
    nome = os.path.basename(real.rstrip("/\\")) or "raiz"
    return "%s-%s" % (nome, hashlib.sha256(real.encode("utf-8")).hexdigest()[:12])


def pasta_fabrica(target):
    """Caminho da pasta da fábrica do alvo (não cria nada)."""
    return os.path.join(raiz_das_pastas(), nome_da_pasta(target))


def garantir(target):
    """Cria (se faltar) a pasta da fábrica e a devolve. Recusa symlink e HOME/raiz não gravável (não cai no alvo)."""
    fab = pasta_fabrica(target)
    if os.path.islink(fab):
        raise CsError("a pasta da fábrica é um symlink: %s" % _abrevia_home(fab),
                      "remova o symlink; a pasta da fábrica de cada alvo é uma pasta real")
    try:
        os.makedirs(fab, exist_ok=True)
    except OSError as ex:
        raise CsError("não consegui criar a pasta da fábrica %s: %s" % (_abrevia_home(fab), ex.strerror or ex),
                      "libere a escrita em %s ou defina %s com outra pasta; a fábrica não grava dentro do alvo"
                      % (_abrevia_home(os.path.dirname(fab)), ENV_DIR))
    if not os.path.isdir(fab):
        raise CsError("a pasta da fábrica não é uma pasta: %s" % _abrevia_home(fab), "remova o arquivo e rode de novo")
    return fab


def _lexical_dentro(base, path):
    b = os.path.abspath(base)
    p = os.path.abspath(path)
    return p == b or p.startswith(b.rstrip(os.sep) + os.sep)


def pasta_fabrica_real(target):
    """Forma realpath da pasta da fábrica do alvo: raiz com symlinks resolvidos (`/tmp` -> `/private/tmp`, HOME por
    symlink) + o nome da pasta. NÃO resolve a própria pasta nem o que há dentro (symlink ali continua recusado)."""
    return os.path.join(os.path.realpath(raiz_das_pastas()), nome_da_pasta(target))


def aponta_para_fabrica(target, path):
    """True se `path` está (lexicalmente) sob a pasta da fábrica DESTE alvo, na forma dada ou na forma realpath da
    raiz. A decisão final é de `ensure_inside_fabrica` (resolve o pai e recusa symlink/`..`/outro alvo)."""
    return _lexical_dentro(pasta_fabrica(target), path) or _lexical_dentro(pasta_fabrica_real(target), path)


def ensure_inside_fabrica(target, path):
    """Trava de escrita da fábrica: só `<pasta da fábrica deste alvo>/**`. Recusa outro alvo, `..`, symlink (na pasta
    da fábrica, nos pais e no arquivo) e raiz não gravável. Devolve o caminho completo (pai resolvido)."""
    fab = garantir(target)
    real_fab = pasta_fabrica_real(target)
    parent = os.path.realpath(os.path.dirname(os.path.abspath(path)))
    full = os.path.join(parent, os.path.basename(path))
    if os.path.islink(full):
        raise CsError("recusa escrever em symlink: %s" % _abrevia_home(full), "remova o symlink na pasta da fábrica")
    if not (full == real_fab or full.startswith(real_fab + os.sep)):
        raise CsError("escrita fora da pasta da fábrica deste alvo recusada: %s"
                      % _abrevia_home(os.path.abspath(path)),
                      "a fábrica só escreve em <alvo>/.swarm/ e em %s" % _abrevia_home(fab))
    return full
