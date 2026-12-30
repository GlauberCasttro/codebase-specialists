"""bashscan — análise CONSERVADORA de um comando Bash para o guard PreToolUse.

Não executa nada e não tira snapshot (lição G-01: snapshot apagável pelo próprio comando = guard
aberto). Extrai: alvos de escrita, chamadas ao harness, programas, e motivos de "não analisável".
Qualquer coisa que não dá para analisar vira `unanalyzable` → o guard bloqueia.

Limite honesto: um programa arbitrário (python foo.py, npm, make) pode escrever o que quiser; isso
não é visível aqui. Ver references/harness.md (nível E3-parcial para Bash).
Script de SHELL em arquivo (`bash x.sh`, `./x` com shebang de shell ou sem `#!`) tem o conteúdo lido (≤ 1 MiB,
profundidade 2) e analisado: atos humanos (kill-switch, decisão do founder) valem para o comando; script fora do HEAD
(não rastreado/alterado/fora do alvo) com qualquer trecho não analisável, inexistente ou escrito pelo próprio comando
= não analisável. Escritas feitas PELO conteúdo NÃO são conferidas (segue opaco como antes).
LIMITE DECLARADO: script de outro interpretador (`python3 .swarm/k.py` com subprocess, node x.js) continua opaco —
pode atribuir CS_GUARD_OFF ou chamar a decisão do founder por dentro.
TRABALHO FUTURO: a garantia mecânica contra o kill-switch vindo do agente (exigir terminal humano) fica para
feature própria; até lá a defesa é só este filtro.
"""
import os
import re
import shlex
import subprocess

import nomes

SEPARATORS = {";", "&&", "||", "|", "&", "|&", "(", ")", ";;", "{", "}"}
WRAPPERS = {"sudo", "env", "nohup", "time", "command", "exec", "nice", "ionice", "stdbuf", "timeout", "builtin"}
SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "csh", "tcsh"}
INTERPRETERS = {"python", "python3", "python2", "node", "ruby", "perl", "php", "deno", "bun", "pwsh", "osascript", "Rscript", "lua"}
INLINE_FLAGS = {"-c", "-e", "-E", "--eval", "-r", "-p", "--command", "-x"}
WRITE_ALL_ARGS = {"rm", "rmdir", "unlink", "touch", "mkdir", "truncate", "shred", "tee", "mkfifo", "mknod"}
WRITE_SKIP_FIRST = {"chmod", "chown", "chgrp", "setfacl", "xattr", "chflags"}
WRITE_DEST = {"cp", "install", "rsync", "scp", "ditto", "ln", "link"}
WRITE_ALL_INCL_SRC = {"mv"}
READONLY = {"ls", "cat", "head", "tail", "grep", "egrep", "fgrep", "rg", "ag", "find", "wc", "sort", "uniq",
            "cut", "tr", "echo", "printf", "pwd", "which", "type", "file", "stat", "du", "df", "diff", "cmp",
            "jq", "awk", "sed", "true", "false", "test", "[", "date", "basename", "dirname", "realpath",
            "readlink", "tree", "less", "more", "column", "nl", "od", "hexdump", "xxd", "shasum", "sha256sum",
            "md5", "md5sum", "whoami", "id", "uname", "hostname", "printenv", "cd", "git"}
GIT_READONLY = {"status", "log", "diff", "show", "rev-parse", "ls-files", "blame", "grep", "describe",
                "branch", "tag", "remote", "config", "shortlog", "cat-file", "ls-tree", "rev-list", "reflog",
                "show-ref", "merge-base", "name-rev", "for-each-ref", "whatchanged", "version", "help",
                "check-ignore", "ls-remote", "count-objects"}
GIT_LEAD_OK = {"add", "commit", "fetch", "push", "notes"}  # não reescrevem a árvore de trabalho
SAFE_DEVICES = {"/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty", "/dev/zero"}
OPT_WITH_VALUE = {"timeout": 1, "nice": 0, "stdbuf": 0}
# Fail-closed: programa que recebe `git` seguido de qualquer argumento pode executá-lo (setsid, doas, ssh, um wrapper
# qualquer) e é não analisável. Exceções, por lista FECHADA (_runs_git): estes não executam os argumentos...
TEXT_PROGS = (READONLY - {"git"}) | {"man", "whatis", "apropos", "info", "pkill", "pgrep", "killall"}
NAME_LISTS = {"for", "select", "read", "[[", "case", "unset"}  # ...estas palavras do shell só recebem nomes e valores...
# ...estes só mexem nos arquivos dos argumentos, e a ESCRITA deles é julgada à parte (`tar`, `rsync -e` executam: fora)...
FILE_PROGS = {"cp", "mv", "mkdir", "rmdir", "rm", "touch", "ln", "link", "chmod", "chown"}
_PKG = {"install", "reinstall", "remove", "uninstall", "upgrade", "info", "search", "list", "show"}
_NPM = {"install", "i", "add", "remove", "rm", "uninstall"}
_CONDA = {"install", "remove", "list", "search"}
PKG_SUBS = {  # ...e estes, SÓ com o subcomando que lida com nomes de pacote (`brew sh`, `npm exec`, `yarn X` executam)
    "brew": _PKG | {"link", "unlink", "deps", "uses"}, "port": _PKG, "dnf": _PKG, "yum": _PKG, "zypper": _PKG,
    "apt": _PKG | {"purge"}, "apt-get": _PKG | {"purge"}, "apt-cache": {"show", "search", "policy", "depends"},
    "apk": {"add", "del", "info", "search"}, "pip": {"install", "uninstall", "show"},
    "pip3": {"install", "uninstall", "show"}, "npm": _NPM | {"view"}, "pnpm": _NPM | {"view"},
    "yarn": {"install", "add", "remove"}, "conda": _CONDA, "mamba": _CONDA}
PKG_FLAGS = {"-y", "--yes", "-q", "-qq", "--quiet"}  # só estas antes do subcomando (`npm --prefix install exec git` executa)


class Scan(object):
    def __init__(self):
        self.writes = []          # [(token, cwd_or_None)]
        self.unanalyzable = []    # [motivo]
        self.harness_calls = []   # [{"tool": "state"|"validate"|"mem"|"guard", "argv": [...], "cwd": ...}]
        self.programs = []        # [basename]
        self.git = []             # [(subcmd, args)]
        self.human = []           # [motivo]: atos HUMANOS (kill-switch no git de escrita, cs.py de decisão do founder)

    @property
    def ok(self):
        return not self.unanalyzable

    def as_dict(self):
        return {"writes": self.writes, "unanalyzable": self.unanalyzable, "harness_calls": self.harness_calls,
                "programs": self.programs, "git": self.git}


_FD_RE = re.compile(r"(?<![\w/.\-=])(\d+)(?=[<>])")


class _Comentario(str):
    """Token que está num comentário do shell: texto igual para toda a análise, mas não é argumento do programa."""


# Onde a leitura das aspas ou do começo de palavra não é segura ($'..', $[..], ${..}, crase, heredoc, extglob, \r fora do
# fim da linha), nada é marcado como comentário: o `#` conta como argumento (fail-closed)
_CERQUILHA_INCERTA_RE = re.compile(r"\$['\[{]|`|<<|[?*+@!]\(|\r(?!\n)|\\\r")
_PECA_RE = re.compile(r"""\\\n|\\.|'[^']*'|"(?:\\.|[^"\\])*"|[^\\'"#()\[\s]+|.""", re.S)  # uma peça do texto cru do shell
_LINHA_RE = re.compile(r"[^\n]*")
_INDICE_RE = re.compile(r"\[[\w.,:^!@*$-]*\]")  # `a[1]`: índice sem espaço, aspas nem `#`
# `((i=i+1))`: conta numa linha só, sem aspa, `#`, barra, crase nem expansão além de `$nome`
_CONTA_RE = re.compile(r"\(\((?:[^()'\"#\\`$\n]|\$(?=\w)|\([^()'\"#\\`$\n]*\))*\)\)")


def _pode_comentar(ant):
    """Um `#` depois do caractere `ant` está em possível começo de palavra (e pode abrir um comentário)?"""
    return ant in " \t\n;|&()<>" or not " " < ant < "\x7f"


def _pecas(cmd, provavel=False):
    """Lê o texto cru de `cmd` (o shlex tira as aspas) em pares (tipo, peça): "#" é um comentário, até o fim da linha; "" é
    qualquer outra peça. Só é comentário o `#` que é COM CERTEZA: no começo da palavra (início, espaço, tab, quebra de
    linha ou `;` antes) e sem nenhum `(` aberto. Na primeira dúvida (outro `#` que o shell pode ler como comentário, `((`
    que não seja uma conta simples, `a[` que não seja um índice simples, aspas sem fim) para e dá o resto com o tipo "?":
    dali em diante a própria leitura das aspas é incerta. Com `provavel`, não para: segue pela leitura mais provável (o `#`
    da dúvida é comentário)."""
    ant, abertos, i = "\n", 0, 0  # ant: último caractere antes da peça ("x" depois de aspas ou barra)
    while i < len(cmd):
        p = (_CONTA_RE.match(cmd, i) or _PECA_RE.match(cmd, i)).group()
        if p == "#" and _pode_comentar(ant):
            if not provavel and (abertos or ant not in " \t\n;"):
                break
            p = _LINHA_RE.match(cmd, i).group()
            yield "#", p
        elif not provavel and (
                p in ("'", '"') or p == "(" and cmd.startswith("((", i)
                or p == "[" and ant not in " \t\n;|&()<>" and not (ant == "[" or _INDICE_RE.match(cmd, i))):
            break
        else:
            abertos = max(0, abertos + (p == "(") - (p == ")"))
            yield "", p
        if p != "\\\n":  # continuação de linha não começa nem termina palavra
            ant = "x" if p[0] in "\\'\"" else p[-1]
        i += len(p)
    if i < len(cmd):
        yield "?", cmd[i:]


def _marca_comentarios(cmd, marca):
    """Põe `marca` no começo de cada palavra dos comentários de `cmd`; do primeiro ponto incerto em diante, nada é marcado."""
    return "".join(re.sub(r"(^|[\s;&|()<>])(?=[^\s;&|()<>])", lambda m: m.group(1) + marca, p) if tipo == "#" else p
                   for tipo, p in _pecas(cmd))


def _junta_linhas(cmd):
    """(texto, incerto): tira a continuação de linha (`\\` + quebra) como o shell faz: fora de aspas e entre aspas duplas,
    nunca entre aspas simples, num comentário (que acaba na quebra) nem depois de `\\\\`. Juntar linhas a mais esconderia um
    comando; por isso `incerto` é True se há `\\` + quebra depois do primeiro ponto em que a leitura não é segura."""
    if "\\\n" not in cmd:
        return cmd, False
    # nu: o texto sem o conteúdo das aspas, onde se procura o ponto incerto; ate: até onde ele importa
    out, nu, tam, ate = [], [], 0, 0
    for tipo, p in _pecas(cmd):
        tem = "\\\n" in p
        if tipo == "?" and tem:
            return cmd, True
        if tipo == "#" or p[0] == "'":
            n = "" if tipo else "''"
        elif p[0] == '"':
            p = re.sub(r"\\\n|(\\.)", lambda m: m.group(1) or "", p, flags=re.S)
            n = '"$["' if "$[" in p else '""'
        else:
            p = "" if p == "\\\n" else p
            n = "xx" if p[:1] == "\\" and p != "\\\r" else p
        out.append(p)
        nu.append(n)
        tam += len(n)
        ate = tam if tem else ate
    m = _CERQUILHA_INCERTA_RE.search("".join(nu))
    return ("".join(out), False) if m is None or m.start() >= ate else (cmd, True)


def _ansi_incerto(cmd):
    """Há `$'..\\'..'` fora de aspas? Ali `\\'` não fecha as aspas, mas para o shlex fecha: o que vem depois seria lido como
    texto quando é comando, ou o contrário."""
    ant = ""
    for tipo, p in _pecas(cmd) if "$'" in cmd else ():
        if tipo == "?":
            return bool(re.search(r"\$'[^']*\\'", p))
        if not tipo and p[0] == "'" and ant.endswith("$") and (len(p) - 1 - len(p[:-1].rstrip("\\"))) % 2:
            return True
        ant = "" if tipo or p[0] in "\\'\"" else p
    return False


def _tokenize(cmd):
    # marca: caractere de uso privado que NÃO está no comando (ninguém forja um comentário escrevendo-a)
    marca = next(m for m in map(chr, range(0xE000, 0xF900)) if m not in cmd)
    incerta = _CERQUILHA_INCERTA_RE.search(cmd)
    pre = cmd.replace("\r", "")
    pre = _FD_RE.sub(lambda m: " __FD%s__ " % m.group(1), pre)
    if "#" in pre and not incerta:
        pre = _marca_comentarios(pre, marca)
    pre = pre.replace("\n", " ; ")
    lx = shlex.shlex(pre, posix=True, punctuation_chars=True)
    lx.whitespace_split = True
    lx.commenters = ""
    return [_Comentario(t.replace(marca, "")) if t.startswith(marca) else t.replace(marca, "") for t in lx]


def _is_op(tok):
    return bool(tok) and all(c in ";&|()<>" for c in tok)


def _expandable(tok):
    return any(c in tok for c in "$`*?[]{}~") or tok.startswith("~")


# Uma peça do texto do shell, para achar separador que é só texto (`';'`, `\\;`): o tokenizador não o distingue do real
_PECA_ASPAS_RE = re.compile(r"""\\.|'[^']*'|"(?:\\.|[^"\\])*"|[^\\'"]+|.""", re.S)
_NOME = r"[A-Za-z_][A-Za-z0-9_]*"
_NOME_RE = re.compile(_NOME + r"\Z")
_ATRIB_RE = re.compile(_NOME + r"\+?=")


def _separador_incerto(cmd):
    """True se algum separador do comando pode ser só texto (entre aspas, com barra, `$'..'`) ou se há `\r`."""
    return "\r" in cmd or "$'" in cmd or any(p[0] in "\\'\"" and re.search(r"[;&|()<>\n]", p)
                                            for p in _PECA_ASPAS_RE.findall(cmd))


def _sem_aspa_solta(com):
    """O comentário `com` sem a aspa e a barra que, lidas como do shell, passariam do fim da linha. As palavras ficam."""
    return "".join("" if p in ("'", '"', "\\") else p for p in _PECA_ASPAS_RE.findall(com))


def _comentarios_inertes(cmd):
    """(texto, incerto): o shell ignora a aspa de um comentário (`# don't`), mas o shlex abriria ali um texto até a próxima
    aspa, escondendo as linhas do meio. Tira a aspa solta dos comentários certos; `incerto` é True se, depois do ponto em
    que `_pecas` para, há um `#` que pode ser comentário com aspa solta na linha e mais linhas adiante."""
    out = []
    for tipo, p in _pecas(cmd) if "#" in cmd else (("", cmd),):
        if tipo == "?":
            return "".join(out) + p, _aspa_incerta(p)
        # o tokenizador tira o `\r`: sem ele a barra solta juntaria com o que vem depois
        out.append(_sem_aspa_solta(p.replace("\r", "")) if tipo and re.search(r"['\"\\]", p) else p)
    return "".join(out), False


def _aspa_incerta(resto):
    """Há em `resto` um `#` que pode ser comentário, com aspa solta na linha e mais linhas adiante?"""
    i = 0
    for tipo, p in _pecas(resto, provavel=True):
        i += len(p)
        if tipo and _sem_aspa_solta(p) != p:
            return bool(resto[i:].strip())
    return False


def _segmento_simples(seg):
    """Só atribuições, `export NOME[=valor]...` ou `unset NOME...`, sem opção nem redirecionamento: roda sempre, no
    próprio shell."""
    if seg[0] == "unset":
        return len(seg) > 1 and all(_NOME_RE.match(a) for a in seg[1:])
    if seg[0] == "export":
        return len(seg) > 1 and all(_NOME_RE.match(a) or _ATRIB_RE.match(a) for a in seg[1:])
    return all(_ATRIB_RE.match(a) for a in seg)


def scan(command, cwd, root, harness_paths, _depth=0, _outra=False):
    """harness_paths: {"state": realpath, "validate": ..., "mem": ..., "guard": ..., "bin_state": ..., "bin_mem": ...}
    _outra: o mesmo script também é analisado por outra leitura, que responde pela dúvida (_leituras_do_script)."""
    s = Scan()
    if not isinstance(command, str) or not command.strip():
        s.unanalyzable.append("comando vazio/ausente")
        return s
    command, incerto = _junta_linhas(command)  # antes de qualquer outra leitura: `$\⏎(x)` é `$(x)` para o shell
    for pat, why in (("$(", "substituição de comando $(...)"), ("`", "substituição de comando com crase"),
                     ("<(", "process substitution"), (">(", "process substitution"),
                     ("<<", "heredoc/herestring"), ("${", "expansão ${...}")):
        if pat in command:
            s.unanalyzable.append(why)
    if incerto and not _outra:
        s.unanalyzable.append("continuação de linha (`\\` no fim da linha) depois de aspas, `#`, parêntese ou expansão que não "
                              "dá para ler com certeza; escreva o comando numa linha só")
    if s.unanalyzable:
        return s
    command, incerto = _comentarios_inertes(command)  # daqui em diante nenhuma leitura vê aspa de comentário
    if incerto and not _outra:
        s.unanalyzable.append("aspa depois de um `#` que pode ser comentário; tire a aspa do comentário ou separe o comando")
    if _ansi_incerto(command):
        s.unanalyzable.append("aspas `$'..'` com `\\'` dentro; escreva o texto entre aspas duplas")
    try:
        toks = _tokenize(command)
    except ValueError as e:
        s.unanalyzable.append("tokenização falhou (%s)" % e)
        return s
    # segmenta
    segs, cur = [], []
    seps = {}  # quantos segmentos já fechados → separadores lidos ali (os de antes do segmento de mesmo índice)
    for t in toks:
        if t in ("{", "}") and _command_position(cur):
            # `{`/`}` só são palavras reservadas em posição de comando: o conteúdo do grupo e o corpo de função
            # (`NOME() {`, `function NOME {`, `coproc NOME {`) viram comandos analisados; `echo {` segue argumento
            if cur and cur[0] in ("function", "coproc"):
                cur = []
            if cur:
                segs.append(cur)
            cur = []
            seps.setdefault(len(segs), []).append(t)
        elif _is_op(t) and t in SEPARATORS or (_is_op(t) and not any(c in t for c in "<>")):
            if cur:
                segs.append(cur)
            cur = []
            seps.setdefault(len(segs), []).append(t)
        else:
            cur.append(t)
    if cur:
        segs.append(cur)
    state = {"cwd": cwd, "depth": _depth}
    simples = "unset" in command and not _separador_incerto(command)
    for i, seg in enumerate(segs):
        # o `unset` só vale para os comandos seguintes se ele e tudo antes dele rodam em sequência, no próprio shell; `&&`
        # não basta: em `unset X && true & git status` a lista inteira roda em segundo plano
        simples = simples and _segmento_simples(seg) and all(t == ";" for t in seps.get(i, ()))
        state["unset_vale"] = simples and seps.get(i + 1, [";"])[0] == ";"
        _scan_segment(seg, state, s, root, harness_paths)
    return s


def _command_position(cur):
    """True se o próximo token está em posição de comando (só palavras reservadas antes, ou cabeçalho
    `function NOME`/`coproc NOME` de função/coprocesso)."""
    if all(w in SHELL_KEYWORDS for w in cur):
        return True
    return len(cur) == 2 and cur[0] in ("function", "coproc")


def _resolve(state, tok):
    if os.path.isabs(tok):
        return os.path.normpath(tok)
    if state["cwd"] is None:
        return None
    return os.path.normpath(os.path.join(state["cwd"], tok))


def _add_write(s, state, tok, why):
    if tok in SAFE_DEVICES:
        return
    if tok.startswith("__FD") or tok == "-":
        return
    if _expandable(tok):
        s.unanalyzable.append("alvo de escrita com expansão/curinga em %s: %r" % (why, tok))
        return
    if not os.path.isabs(tok) and state["cwd"] is None:
        s.unanalyzable.append("alvo relativo após 'cd' não analisável: %r" % tok)
        return
    s.writes.append((tok, state["cwd"]))


STDIN_NAMES = {"-", "/dev/stdin", "/dev/fd/0", "/proc/self/fd/0"}
MODULE_TOOLS = {"state": "state", "validate": "validate", "mem": "mem", "guard": "guard", "session": "session",
                "router": "route"}
CS_BINS = {"cs-state": "state", "cs-mem": "mem", "cs-session": "session", "cs-route": "route"}  # julgados pelo nome


# interpretador → opções que consomem o PRÓXIMO argumento (curtas: só depois de letras sem valor, `-wI lib`). Fechada: opção
# fora daqui não consome nada. As do node são as da tabela de opções do próprio node (`node --help`), sem as que variam
INTERP_VALOR = {prog: re.compile(r"(?:%s)\Z" % rx) for prog, rx in {
    "python": r"--check-hash-based-pycs",
    "node": r"-C|--(?:require|import|loader|experimental-loader|env-file|env-file-if-exists|conditions|input-type|title|"
            r"inspect-port|debug-port|inspect-publish-uid|watch-path|watch-kill-signal|disable-warning|disable-proto|"
            r"allow-fs-read|allow-fs-write|unhandled-rejections|redirect-warnings|dns-result-order|icu-data-dir|"
            r"openssl-config|tls-cipher-list|tls-keylog|secure-heap|secure-heap-min|security-revert|snapshot-blob|"
            r"localstorage-file|experimental-config-file|experimental-default-type|diagnostic-dir|v8-pool-size|"
            r"stack-trace-limit|max-http-header-size|network-family-autoselection-attempt-timeout|use-largepages|"
            r"report-(?:dir|directory|filename|signal)|(?:cpu|heap)-prof-(?:dir|name|interval)|"
            r"heapsnapshot-signal|heapsnapshot-near-heap-limit|trace-event-categories|trace-event-file-pattern|"
            r"test-(?:concurrency|timeout|shard|isolation|global-setup|rerun-failures|name-pattern|skip-pattern|reporter|"
            r"reporter-destination|coverage-(?:lines|functions|branches|include|exclude)))",
    "bun": r"-[Frdl]|--(?:filter|cwd|preload|require|import|env-file|conditions|define|loader|tsconfig-override|port|"
           r"install|shell|title)",
    "deno": r"-[cL]|--(?:config|import-map|preload|import|require|cert|location|seed|ext|log-level|conditions)",
    "php": r"-[Hnqsw]*[dztS]|--(?:define|zend-extension|docroot|server)",
    "ruby": r"-[0-7WUSadlnsvwy]*[ICX]|--(?:enable|disable|encoding|external-encoding|internal-encoding|dump|"
            r"backtrace-limit|parser)",
    "perl": r"-[0-7STUWXadflnstuw]*I",
    "osascript": r"-i*[ls]",
    "lua": r"-l",
    "pwsh": r"-(?:wd|w|o|of|if)",
}.items()}
# ...e, dessas, as que CARREGAM código do valor: com variável, o arquivo que roda é tão desconhecido quanto o script
INTERP_CARREGA = re.compile(r"--(?:require|import|loader|experimental-loader|preload|snapshot-blob|test-global-setup|"
                            r"zend-extension)\Z")
INTERP_CARREGA_CURTA = {"bun": "r", "lua": "l", "php": "z"}
PHP_INI_CODIGO_RE = re.compile(r"[^=]*(?:auto_|preload|extension|include_path|\$|`)", re.I)


def _opcao_valor(prog, a, prox):
    """(consome, incerto) da opção `a` do interpretador: se o valor dela é o próximo argumento (`prox`) e se esse valor
    (ou o de `--opcao=valor`) é código a carregar cujo caminho depende de variável."""
    nome, igual, valor = a.partition("=") if a.startswith("--") else (a, "", "")
    if prog == "node":
        nome = nome.replace("_", "-")  # o node aceita `--env_file`
    elif prog == "pwsh":
        nome = nome.lower()
    prog = "python" if prog.startswith("python") else prog
    if prog not in INTERP_VALOR or not INTERP_VALOR[prog].match(nome):
        return False, False
    valor = valor if igual else prox
    if prog == "php" and (nome == "--define" or not nome.startswith("--") and nome.endswith("d")):
        codigo = PHP_INI_CODIGO_RE.match(valor)
    else:
        codigo = INTERP_CARREGA.match(nome) or not nome.startswith("--") and nome[-1] == INTERP_CARREGA_CURTA.get(prog)
    return not igual, bool(codigo) and _variavel(valor)


def _parse_interp(prog, args):
    """{"inline", "module", "script", "rest", "incerto"} de um interpretador, entendendo opções com valor (python -W/-X e
    INTERP_VALOR) e flags curtas combinadas (-Sc, -Ic, -uc, -ne, -pe). `incerto`: opção que carrega código por variável."""
    info = {"inline": False, "module": None, "script": None, "rest": [], "incerto": False}
    py = prog.startswith("python")
    consumiu = False
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-" or not a.startswith("-"):
            info["script"], info["rest"] = a, args[i + 1:]
            return info
        if a == "--":
            if i + 1 < len(args):
                info["script"], info["rest"] = args[i + 1], args[i + 2:]
            return info
        consome, incerto = _opcao_valor(prog, a, args[i + 1] if i + 1 < len(args) else "")
        info["incerto"] = info["incerto"] or incerto
        if consome and args[i + 1:i + 2]:
            consumiu = True
            if args[i + 1].startswith("-"):  # `-I -e x`: nenhum valor legítimo começa por `-` (o node recusa); fail-closed
                info["inline"] = True
        if a.startswith("--"):
            if a in INLINE_FLAGS:
                info["inline"] = True
            elif a in ("--eval", "--print") or a.startswith("--eval="):
                info["inline"] = True
            i += 2 if consome else 1
            continue
        if py:
            consumed = 1
            for k, ch in enumerate(a[1:], 1):
                if ch == "c":
                    info["inline"] = True
                    break
                if ch in "WXQ":
                    consumed = 1 if k < len(a) - 1 else 2
                    break
                if ch == "m":
                    if k < len(a) - 1:
                        info["module"], info["rest"] = a[k + 1:], args[i + 1:]
                    elif i + 1 < len(args):
                        info["module"], info["rest"] = args[i + 1], args[i + 2:]
                    else:
                        info["inline"] = True  # -m sem módulo: fail-closed
                    return info
            if info["inline"]:
                return info
            i += consumed
            continue
        if a in INLINE_FLAGS or any(ch in "ceEp" for ch in a[1:]) or (prog == "perl" and "i" in a[1:]):
            info["inline"] = True
            return info
        i += 2 if consome else 1
    if consumiu and (prog == "node" and "--test" in args
                     or prog == "php" and any(re.match(r"(?:-[Hnqsw]*S|--server)\Z", a) for a in args)):
        info["script"] = "."  # sem arquivo, `node --test` e `php -S` servem a pasta: não leem código do stdin
    return info


def _swarm_base(hp):
    """A `.swarm/` do alvo, a partir do realpath do state.py: `.swarm/harness/state.py` (layout antigo) ou
    `.swarm/motor/harness/state.py` (zonas); não depende do NOME da pasta, só da profundidade de cada layout."""
    st = hp.get("state")
    if not st:
        return None
    d = os.path.dirname(st)
    up = os.path.dirname(d)
    return os.path.dirname(up) if os.path.basename(up) == "motor" and os.path.basename(d) == "harness" else up


GIT_KILL_SUBS = {"commit", "merge", "am", "cherry-pick", "rebase", "revert", "pull"}
KILL_VAR = "CS_GUARD_OFF"
MSG_KILL = ("kill-switch é ato humano: qualquer atribuição de CS_GUARD_OFF (inclusive =0) é do humano — "
            "rode no seu terminal")
MSG_DECISAO = "aprovação é ato humano: rode no seu terminal"
# Com CS_GUARD_OFF atribuído, só estes programas seguem liberados (leem; não gravam nem disparam hook do git).
KILL_READ_PROGS = {"echo", "printf", "printenv", "grep", "egrep", "fgrep", "rg", "cat", "head", "tail", "wc", "ls",
                   "pwd", "true", "false", "test", "[", ":", "cd", "unset"}
KILL_READ_GIT = {"status", "diff", "log", "show", "rev-parse", "ls-files", "blame", "grep", "describe", "shortlog",
                 "cat-file", "ls-tree", "rev-list", "show-ref", "merge-base", "version", "help"}
KILL_ASSIGNERS = {"export", "declare", "typeset", "readonly", "local"}  # atribuição que pode persistir no shell
CS_NAMES = {"cs.py", "cs"}  # a CLI da skill: script/binário (`cs.py`, alias `cs`) e módulo (`python3 -m cs`)
SCRIPT_MAX = 1024 * 1024   # script em arquivo lido para análise (acima: só passa o rastreado e igual ao HEAD)
SCRIPT_DEPTH = 2           # profundidade de `bash a.sh` → `bash b.sh` analisada
SCRIPT_MARK = "script: "   # prefixo das recusas de script em arquivo (propagam do aninhado em qualquer nível)
MSG_SCRIPT_VAR = "o caminho do script depende de variável: não analisável (escreva o caminho por extenso)"
MSG_MODULO_VAR = "o módulo depende de variável: não analisável (escreva o nome do módulo por extenso)"
MSG_SCRIPT_CWD = ("script do harness com diretório corrente desconhecido (cd por variável): não analisável "
                  "(escreva o caminho por extenso)")


def _flag_given(args, full, short=None):
    """A opção `full` (argparse aceita prefixo único de ≥ 1 letra: `--dec`, `--decision=GO`) ou `short` em args."""
    for a in args:
        if a == "--":
            break
        if short and a == short:
            return True
        name = a.split("=", 1)[0]
        if a.startswith("--") and len(name) >= 3 and full.startswith(name):
            return True
    return False


def _cs_command(rest):
    """(subcomando, argumentos dele) do `cs.py [--target X] <sub> ...`; (None, []) se não houver."""
    i = 0
    while i < len(rest):
        a = rest[i]
        name = a.split("=", 1)[0]
        if a.startswith("--") and "=" not in a and len(name) >= 3 and "--target".startswith(name):
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        return a, rest[i + 1:]
    return None, []


def _decisao_humana(s, script, rest):
    """Decisão do founder pela CLI da skill (qualquer caminho até o cs.py, alias `cs` ou `python3 -m cs`):
    `approve --decision X` sem `--check`/`-h`/`--help`/`--simulated`, e `team approve` sem `--simulated`/`--help`.
    `approve --check [--recorded]` (check de approve.2) e `approve --help` seguem liberados."""
    if os.path.basename(script or "") not in CS_NAMES:
        return
    sub, after = _cs_command(rest)
    if sub == "approve":
        if not _flag_given(after, "--decision"):
            return  # sem --decision o argparse/handler recusa: nada é gravado
        if (_flag_given(after, "--check") or _flag_given(after, "--help", "-h")
                or _flag_given(after, "--simulated")):
            return
        s.human.append(MSG_DECISAO)
    elif sub == "team":
        pos = [a for a in after if not a.startswith("-")]
        if pos[:1] == ["approve"] and not (_flag_given(after, "--simulated") or _flag_given(after, "--help", "-h")):
            s.human.append(MSG_DECISAO)


# Opções do git ANTES do subcomando (`git --help`). Lista fechada: fora dela não se sabe se o próximo argumento é valor ou
# subcomando, e o git é recusado
GIT_OPTS_VALOR = ("-C", "-c", "--git-dir", "--work-tree", "--config-env", "--namespace", "--attr-source",
                  "--shallow-file", "--super-prefix")
GIT_OPTS_SEM_VALOR = ("-v", "--version", "-h", "--help", "--html-path", "--man-path", "--info-path", "--exec-path", "-p",
                      "--paginate", "-P", "--no-pager", "--no-replace-objects", "--no-lazy-fetch", "--no-optional-locks",
                      "--no-advice", "--bare", "--literal-pathspecs", "--glob-pathspecs", "--noglob-pathspecs",
                      "--icase-pathspecs")


def _git_sub(args):
    """(índice do subcomando em `args`, motivo ou None): leitor único das opções globais do git. O motivo aparece quando
    não dá para saber com certeza onde está o subcomando."""
    i, ruim = 0, None
    while i < len(args) and args[i].startswith("-"):
        a = args[i]
        if a in GIT_OPTS_VALOR:
            # valor com expansão pode virar várias palavras (`--namespace $N`); -C/-c/--git-dir... têm regra própria
            if a in GIT_OPTS_VALOR[5:] and any(_expandable(v) for v in args[i + 1:i + 2]):
                ruim = ruim or ("git %s com expansão no valor (%r): não dá para saber qual é o subcomando; "
                                "escreva o valor por extenso ou peça ao humano" % (a, args[i + 1]))
            i += 2
            continue
        colada = a.startswith("--") and "=" in a and a.split("=", 1)[0] in GIT_OPTS_VALOR + ("--exec-path", "--list-cmds")
        if not (a in GIT_OPTS_SEM_VALOR or colada or (a.startswith("-c") and len(a) > 2)):
            ruim = ruim or ("opção global do git desconhecida (%r) antes do subcomando: não dá para saber qual é o "
                            "subcomando; tire a opção, use as de `git --help` ou peça ao humano" % a)
        i += 1
    return min(i, len(args)), ruim


def _kill_switch(s, state, prog, args, envs):
    """CS_GUARD_OFF atribuído (prefixo, `env`, export/declare/typeset, `X=1;` + `set -a`) só deixa passar programa
    de leitura (KILL_READ_PROGS, `git status/diff/log/show...`); qualquer outro → ato humano. `export/declare/...
    CS_GUARD_OFF[=v]` é recusado já (pode persistir no shell). `unset CS_GUARD_OFF` remove a atribuição."""
    env = state.setdefault("env", {})
    named = [a for a in args if re.match(r"^(-\w*)?%s(=|$)" % KILL_VAR, a)]
    if prog == "unset":
        if KILL_VAR in args:
            env.pop(KILL_VAR, None)
        return
    if prog in KILL_ASSIGNERS and named:
        s.human.append(MSG_KILL)
        return
    if named and (prog in ("read", "mapfile", "readarray", "getopts", "let", "for", "select")
                  or (prog == "printf" and any(a.startswith("-v") for a in args))):
        _env_grava(env, KILL_VAR, None)  # atribui por nome: os comandos seguintes veem a variável
        return
    if KILL_VAR not in dict(env, **envs):
        return
    if prog in KILL_READ_PROGS:
        return
    if prog == "git":
        sub_i, opc = _git_sub(args)
        if not opc and sub_i < len(args) and args[sub_i] in KILL_READ_GIT:
            return
    s.human.append(MSG_KILL)


BIN_MAGIC = {b"\x7fELF", b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xfe\xed\xfa\xce",
             b"\xca\xfe\xba\xbe"}


def _git_igual_head(root, sp):
    """True se `sp` está DENTRO do alvo, rastreado no git e igual ao HEAD (autoria registrada). Qualquer erro,
    timeout ou caminho fora do alvo = False (fail-closed: vale a regra estrita)."""
    try:
        rr = os.path.realpath(root)
        rel = os.path.relpath(os.path.realpath(sp), rr)
        if rel.startswith(".."):
            return False
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        for argv in (["git", "-C", rr, "ls-files", "--error-unmatch", "--", rel],
                     ["git", "-C", rr, "diff", "--quiet", "HEAD", "--", rel]):
            if subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env,
                              timeout=5).returncode != 0:
                return False
        return True
    except Exception:
        return False


def _shell_shebang(path):
    """True se `path` é arquivo cujo shebang aponta um shell (sh/bash/zsh..., direto ou por `env`)."""
    try:
        if not os.path.isfile(path):
            return False
        with open(path, "rb") as fh:
            first = fh.readline(256).decode("utf-8", "replace")
    except (IOError, OSError):
        return False
    if not first.startswith("#!"):
        # sem `#!`: binário (ELF/Mach-O) roda pelo kernel; texto dá ENOEXEC e o bash o executa COMO SHELL
        return not first.encode("utf-8", "replace")[:4] in BIN_MAGIC and "\x00" not in first
    parts = first[2:].split()
    if parts and os.path.basename(parts[0]) == "env":
        parts = [p for p in parts[1:] if not p.startswith("-")]
    return bool(parts) and os.path.basename(parts[0]) in SHELLS


def _sem_cerquilha_dentro(p):
    """De um texto entre aspas com várias linhas, tira as linhas `#` de dentro; a aspa que o fecha fica."""
    return p[0] + re.sub(r"\n[ \t]*#[^\n]*", "\n", p[1:-1]) + p[-1] if p[0] in "'\"" and len(p) > 1 else p


def _leituras_do_script(text):
    """Os textos a analisar de um script, sem o shebang e as linhas de comentário. Depois de um ponto incerto, a linha `#`
    pode ser comentário ou fechar um texto de várias linhas, e a aspa dela muda o que vem adiante: ali vão duas leituras, uma
    sem nenhuma linha `#` e, por último, a provável (só o `#` em começo de palavra e fora de aspas é comentário). O ato visto
    em qualquer uma conta; a dúvida só recusa se continua na última."""
    pecas = list(_pecas(text))
    # comentário de linha vira linha VAZIA: apagada, a linha de cima que acaba em `\` engoliria a de baixo. Só fica a linha
    # cujo `#` continua uma palavra (`a\⏎#b; cmd` roda cmd). Só `\n` separa linhas: `\` + CR não continua nada
    linhas = [""]
    for ln in "".join(p if tipo else _sem_cerquilha_dentro(p) for tipo, p in pecas).split("\n"):
        cima = linhas[-1]
        colada = ((len(cima) - len(cima.rstrip("\\"))) % 2 and ln[:1] not in (" ", "\t")
                  and not re.search(r"(?:^|[^\\])[ \t]\\\Z", cima[-3:]))
        linhas.append("" if ln.lstrip(" \t").startswith("#") and not colada else ln)
    leituras = ["\n".join(linhas[1:])]
    if pecas and pecas[-1][0] == "?" and "#" in pecas[-1][1]:
        leituras.append("".join("" if tipo else _sem_cerquilha_dentro(p) for tipo, p in _pecas(text, provavel=True)))
    return leituras


def _script_content(s, state, root, hp, path, depth):
    """Script em arquivo (`bash x.sh`, `./x` de shell): lê o conteúdo e o passa pelo MESMO scan; os atos humanos do
    conteúdo valem para o comando. Fail-closed (não analisável): caminho não resolvível, script inexistente na hora
    do scan ou escrito pelo próprio comando, ilegível, profundidade excedida. Rigor por autoria: script fora do alvo,
    não rastreado ou diferente do HEAD tem QUALQUER trecho não analisável bloqueado; rastreado e igual ao HEAD só
    bloqueia trecho não analisável que cite kill-switch/approve. Acima de SCRIPT_MAX só passa o rastreado e igual."""
    sp = None if _expandable(path) else _resolve(state, path)
    if not sp:
        if depth == 0:
            return  # caminho com variável já foi recusado (_script_opaco); curinga e `~` seguem opacos: limite declarado
        s.unanalyzable.append(SCRIPT_MARK + "caminho de script não resolvível: %r" % path)
        return
    rsp = os.path.realpath(sp)
    for w, wcwd in s.writes:
        wp = w if os.path.isabs(w) else (os.path.join(wcwd, w) if wcwd else None)
        wp = os.path.realpath(wp) if wp else None
        if wp is None or rsp == wp or rsp.startswith(wp.rstrip("/") + "/"):
            s.unanalyzable.append(SCRIPT_MARK + "script %r escrito pelo próprio comando: conteúdo não analisável" % path)
            return
    if os.path.dirname(rsp) in {os.path.dirname(v) for k, v in hp.items() if k.startswith("bin_") and v}:
        return  # comando instalado do harness (motor/comandos, .swarm/bin): área protegida, o guard julga o argv
    if not os.path.isfile(sp):
        # inexistente: só não roda nada se NADA antes no comando pode tê-lo criado (programa não só-leitura antes)
        antes = s.programs[:-1]
        if depth > 0 or any(p not in READONLY or p == "git" for p in antes):
            s.unanalyzable.append(SCRIPT_MARK + "script %r inexistente na hora da análise (pode ser criado antes "
                                                "no mesmo comando)" % path)
        return
    if depth >= SCRIPT_DEPTH:
        s.unanalyzable.append(SCRIPT_MARK + "script aninhado além da profundidade %d: %r" % (SCRIPT_DEPTH, path))
        return
    try:
        big = os.path.getsize(sp) > SCRIPT_MAX
        text = None
        if not big:
            with open(sp, "rb") as fh:
                text = fh.read(SCRIPT_MAX + 1).decode("utf-8", "replace")
    except (IOError, OSError) as e:
        s.unanalyzable.append(SCRIPT_MARK + "script ilegível %r (%s)" % (path, e))
        return
    autoral = _git_igual_head(root, sp)
    if big:
        if not autoral:
            s.unanalyzable.append(SCRIPT_MARK + "script grande demais para análise (> %d bytes) e fora do HEAD: %r" % (SCRIPT_MAX, path))
        return
    leituras = _leituras_do_script(text)
    for i, code in enumerate(leituras, 1):
        inner = scan(code, state["cwd"], root, hp, depth + 1, _outra=i < len(leituras)) if code.strip() else Scan()
        s.human.extend(h for h in inner.human if h not in s.human)
        if not inner.unanalyzable:
            continue
        if not autoral:
            novos = [SCRIPT_MARK + "script %r fora do HEAD com trecho não analisável (%s)"
                     % (path, "; ".join(inner.unanalyzable[:2]))]
        elif KILL_VAR in code or re.search(r"\bapprove\b", code):
            novos = [SCRIPT_MARK + "script %r cita kill-switch/approve em trecho não analisável (%s)"
                     % (path, "; ".join(inner.unanalyzable[:2]))]
        else:  # aninhamento além do limite/caminho de script não resolvível seguem fail-closed em qualquer nível
            novos = [u for u in inner.unanalyzable if u.startswith(SCRIPT_MARK)]
        s.unanalyzable.extend(u for u in novos if u not in s.unanalyzable)


SHELL_RC = ("--rcfile", "--init-file", "-init-file")  # bash: o valor é um arquivo que o shell interativo executa


def _shell_script_arg(args, prog="bash"):
    """(arquivo, argumentos dele, só_sintaxe) de `bash [opções] arquivo ...`. Medido nos shells reais: no bash/sh/dash cada
    `o`/`O` do grupo consome um argumento (`-euo pipefail`, `-oO pipefail extglob`); no zsh/ksh só o primeiro `o` leva valor,
    colado (`-opipefail`) ou no próximo argumento. só_sintaxe = `-n` ou `noexec` ligado e não desligado depois (`+n`)."""
    colado = prog in ("zsh", "ksh")
    i, noexec = 0, False
    while i < len(args):
        a = args[i]
        if a == "--":
            i += 1
            break
        if a in SHELL_RC and not colado or a == "--emulate":
            i += 2
            continue
        if len(a) < 2 or a[0] not in "-+":
            break
        liga, letras, valores = a[0] == "-", a[1:], []
        if a.startswith("--"):
            letras, valores = "", [a[2:].replace("-", "")]
        elif colado:
            letras, o, valor = letras.partition("o")
            if o and not valor and not (prog == "ksh" and args[i + 1:i + 2] and args[i + 1][:1] in ("-", "+")):
                i += 1  # no ksh, `-o` seguido de outra opção não leva valor
                valor = "".join(args[i:i + 1])
            valores = [valor]
        else:
            n = letras.count("o") + letras.count("O")
            valores = args[i + 1:i + 1 + n]
            i += n
        if "n" in letras:
            noexec = liga
        for v in valores:
            v = v.replace("_", "").lower()
            if v in ("noexec", "exec"):
                noexec = liga == (v == "noexec")
        i += 1
    if i < len(args):
        return args[i], args[i + 1:], noexec
    return None, [], noexec


def _cs_em_args(s, args):
    """Wrappers de módulo (`-m cProfile|profile|trace|pdb|runpy ... cs.py approve`): a CLI da skill aparece como
    argumento (`.../cs.py`, `cs`) ou como `-m cs`; o que vem depois dela passa pelo teste da decisão."""
    for i, a in enumerate(args):
        if os.path.basename(a) in CS_NAMES:
            _decisao_humana(s, a, args[i + 1:])
        elif a == "-m" and i + 1 < len(args) and args[i + 1].rsplit(".", 1)[-1] == "cs":
            _decisao_humana(s, "cs.py", args[i + 2:])


def _variavel(tok):
    return "$" in tok or "`" in tok


def _script_opaco(s, state, hp, script):
    """Não dá para saber QUAL arquivo roda: caminho com variável, ou nome de script do harness relativo a um diretório
    desconhecido (`cd $D && python3 state.py`). Só anota: as demais recusas seguem analisadas."""
    if _variavel(script):
        s.unanalyzable.append(MSG_SCRIPT_VAR)
    elif (state["cwd"] is None and not os.path.isabs(script) and not script.startswith("~")
          and os.path.basename(script) in {os.path.basename(p) for p in hp.values() if p}):
        s.unanalyzable.append(MSG_SCRIPT_CWD)


def _run_script_arg(args, prog):
    """Script de `deno run`/`bun run`: o primeiro argumento solto depois de `run`, pulado o valor das opções de
    INTERP_VALOR (que volta no lugar do script se carrega código por variável). O que vem logo após outra opção pode ser o
    valor dela, então a busca segue enquanto não parecer um arquivo de script."""
    anterior, pula = "", False
    for i, a in enumerate(args):
        if pula:
            anterior, pula = "", False
            continue
        if a.startswith("-"):
            pula, incerto = _opcao_valor(prog, a, args[i + 1] if i + 1 < len(args) else "")
            if incerto:
                return a if "=" in a else args[i + 1]
        else:
            opcao = anterior.startswith("-") and "=" not in anterior
            if _variavel(a) or not opcao or a.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")):
                return a
        anterior = a
    return None


def _harness_script(s, state, hp, script, rest):
    """Script de arquivo (sh|bash <script>, python3 [-W v] <script>): se for do harness vira harness_call."""
    _decisao_humana(s, script, rest)
    if _expandable(script):
        norm = os.path.normpath(script)  # fail-closed: '.swarm//harness', '.swarm/./bin', 'x/../harness' casam
        m = re.search(r"(?:^|/)\.swarm/((?:motor/(?:harness|comandos)|harness|bin)/.*)$", norm)
        if not m:
            if ".swarm" in norm.split("/"):
                s.unanalyzable.append("script sob .swarm por variável/~ não resolvido: %r" % script)
            return  # script comum com variável: segue como antes
        suf = os.path.normpath(m.group(1))
        base = _swarm_base(hp)
        cand = os.path.realpath(os.path.join(base, suf)) if base and not _expandable(suf) else None
        for key, path in hp.items():
            if cand and path and cand == path:
                s.harness_calls.append({"tool": key.replace("bin_", "").split("~")[0], "argv": rest, "cwd": state["cwd"]})
                return
        s.unanalyzable.append("script do harness por variável/~ não resolvido: %r" % script)
        return
    sp = _resolve(state, script)
    if not sp:
        return
    rp = os.path.realpath(sp)
    for key, path in hp.items():
        if path and rp == path:
            s.harness_calls.append({"tool": key.replace("bin_", "").split("~")[0], "argv": rest, "cwd": state["cwd"]})
            return


WRITER_FLAGS = {  # programa → (flags longas com valor, flags curtas com valor): destino que o programa grava
    "curl": (("--output", "--output-dir", "--dump-header"), ("-o", "-D")),
    "wget": (("--output-document", "--directory-prefix", "--output-file"), ("-O", "-P", "-o")),
    "tar": (("--directory",), ("-C",)),
    "unzip": ((), ("-d",)),
    "dotnet": (("--output",), ("-o",)),
}


def _flag_dests(s, state, args, longs, shorts, why):
    """Destinos de escrita dados por flags: `--output=X`, `--output X`, `-o X`, `-oX`, `-o:X`, `-sSo X`."""
    for j, a in enumerate(args):
        if a == "--":
            break
        nxt = args[j + 1] if j + 1 < len(args) else None
        for lf in longs:
            if a == lf and nxt is not None:
                _add_write(s, state, nxt, why)
            elif a.startswith(lf + "="):
                _add_write(s, state, a.split("=", 1)[1], why)
        if not a.startswith("-") or a.startswith("--") or len(a) < 2:
            continue
        for sf in shorts:
            c = sf[1]
            k = a.find(c, 1)
            if k < 0:
                continue
            if k == len(a) - 1:
                if nxt is not None:
                    _add_write(s, state, nxt, why)
            elif k == 1:
                v = a[2:]
                _add_write(s, state, v[1:] if v[:1] in ":=" else v, why)
            elif a[1:k].isalpha():
                if nxt is not None:  # cluster com valor no meio (ex.: tar -xCf dir): o valor é o próximo argumento
                    _add_write(s, state, nxt, why)


def _is_hardlink(prog, args):
    if prog == "link":
        return True
    if prog == "ln":
        sym = any(a == "--symbolic" or (a.startswith("-") and not a.startswith("--") and "s" in a[1:]) for a in args)
        return not sym
    if prog == "cp":
        return any(a == "--link" or (a.startswith("-") and not a.startswith("--") and "l" in a[1:]) for a in args)
    return False


def _scan_segment(seg, state, s, root, hp):
    # 1) redirecionamentos (em qualquer posição) e remoção de marcadores de fd
    words, i = [], 0
    while i < len(seg):
        t = seg[i]
        if t.startswith("__FD") and t.endswith("__"):
            i += 1
            continue
        if _is_op(t) and any(c in t for c in "<>"):
            nxt = seg[i + 1] if i + 1 < len(seg) else None
            if ">" in t:
                if t.endswith("&") and t not in ("&>", "&>>") and nxt is not None and (nxt.isdigit() or nxt == "-"):
                    i += 2  # dup de fd (2>&1)
                    continue
                if nxt is None:
                    s.unanalyzable.append("redirecionamento sem alvo")
                    return
                _add_write(s, state, nxt, "redirecionamento %s" % t)
            i += 2
            continue
        words.append(t)
        i += 1
    if not words:
        return
    if words[0] == "function":  # cabeçalho de definição (`function NOME` / `function NOME()`): o corpo é analisado
        return
    # 2) palavras reservadas (if/then/do/!...), atribuições de ambiente e wrappers
    while words and words[0] in SHELL_KEYWORDS:
        words = words[1:]
    envs = {}  # atribuições deste segmento (prefixo e wrapper `env`): vão ao veredito do git (_env_problem)
    while words and _ATRIB_RE.match(words[0]):
        envs.update([_atrib(words[0])])
        words = words[1:]
    if not words:  # só atribuições (`X=1; ...`): valem para os comandos seguintes (fail-closed: podem já ser exportadas)
        _env_persiste(state, envs.items())
        return
    while words and os.path.basename(words[0]) in WRAPPERS:
        w = os.path.basename(words[0])
        words = _skip_wrapper_opts(w, words[1:], envs, s)
        if words is None:
            return
        if w == "timeout" and words:
            words = _skip_wrapper_opts(w, words[1:], envs, s)  # duração (e o que vier colado depois dela)
            if words is None:
                return
        if w == "time" and all(p == "!" or _ATRIB_RE.match(p) for p in words):
            # `time` é palavra do shell: `time X=1` sozinho atribui no próprio bash, como `X=1` (no zsh não: valor inofensivo
            # não é anotado, para o `export X` seguinte continuar com valor desconhecido)
            pares = list(envs.items()) + [_atrib(p) for p in words if p != "!"]
            _env_persiste(state, [p for p in pares if p[0] == KILL_VAR or _env_problem(dict([p]))])
            return
    if not words:
        return
    prog_tok = words[0]
    if "$" in prog_tok or "`" in prog_tok:
        s.unanalyzable.append("programa via variável: %r" % prog_tok)
        return
    if "{" in prog_tok or "}" in prog_tok:  # `{rm,-rf,src}` vira `rm -rf src` por expansão de chaves
        s.unanalyzable.append("programa com expansão de chaves: %r" % prog_tok)
        return
    if re.match(r"=[^=]", prog_tok):  # no zsh `=git` vira o caminho do git
        s.unanalyzable.append("programa escrito como `=nome` (%r); escreva só o nome" % prog_tok)
        return
    prog = os.path.basename(prog_tok)
    args = words[1:]
    s.programs.append(prog)
    _kill_switch(s, state, prog, args, envs)
    if prog in CS_NAMES:
        _decisao_humana(s, prog, args)
    if prog != "git":
        _note_git_config_names(state, prog, args, envs)
    nonopt = [a for a in args if not a.startswith("-") or a == "-"]

    # chamadas ao harness pelo binário instalado
    real_prog = _resolve(state, prog_tok) if "/" in prog_tok else None
    canon = nomes.binario_en(prog)  # cs-estado == cs-state etc.: o mesmo veredito pelos dois nomes
    if "/" in prog_tok and not real_prog and canon not in CS_BINS:  # `cd $D && ./state.py`; o cs-* é julgado abaixo, pelo nome
        _script_opaco(s, state, hp, prog_tok)
    if real_prog:
        rp = os.path.realpath(real_prog)
        for key, path in hp.items():
            tool = key.replace("bin_", "").split("~")[0]  # `bin_state~pt`: o mesmo comando pelo nome em português
            if path and rp == path:
                s.harness_calls.append({"tool": tool, "argv": args, "cwd": state["cwd"]})
                return
        if _shell_shebang(rp) or any(os.path.realpath(_resolve(state, w) or "") == rp for w, _ in s.writes
                                     if not _expandable(w)) or not os.path.exists(rp):
            # `./x` de shell (com shebang de shell ou sem `#!`), escrito pelo próprio comando ou ainda inexistente
            _script_content(s, state, root, hp, prog_tok, state.get("depth", 0))

    if canon in CS_BINS:
        s.harness_calls.append({"tool": CS_BINS[canon], "argv": args, "cwd": state["cwd"]})
        return
    if prog == "cd":
        if not args:
            state["cwd"] = os.path.expanduser("~")
        elif _expandable(args[0]) or args[0] == "-":
            state["cwd"] = None
        else:
            state["cwd"] = _resolve(state, args[0])
        return
    if not isinstance(prog_tok, _Comentario) and _runs_git(prog, [a for a in args if not isinstance(a, _Comentario)]):
        # sem `return`: o conteúdo do script (`bash x.sh git status`) e os demais motivos seguem analisados
        s.unanalyzable.append("%s recebe git como argumento e pode executá-lo sem análise (rode o git num comando próprio; "
                              "se é só um caminho terminado em /git, deixe-o por último; se o git tem de rodar por dentro de outro "
                              "programa, peça ao humano)" % prog)
    if prog in ("eval", "source", ".", "xargs", "parallel", "watch", "script", "expect"):
        s.unanalyzable.append("%s executa conteúdo não analisável" % prog)
        return
    if prog in SHELLS:
        if any(a in ("-c",) or (a.startswith("-") and "c" in a[1:] and not a.startswith("--")) for a in args):
            s.unanalyzable.append("%s -c (código inline)" % prog)
            return
        script, srest, so_sintaxe = _shell_script_arg(args, prog)
        if script is None or script in STDIN_NAMES:
            s.unanalyzable.append("%s lendo comandos do stdin" % prog)
            return
        opcoes = args[:len(args) - len(srest) - 1]
        rcs = [(v, []) for o, v in zip(opcoes, opcoes[1:]) if o in SHELL_RC]
        for arquivo, resto in rcs + [(script, srest)]:
            n_calls = len(s.harness_calls)
            _harness_script(s, state, hp, arquivo, resto)
            _script_opaco(s, state, hp, arquivo)
            if len(s.harness_calls) == n_calls and not so_sintaxe:  # `bash -n`: só confere a sintaxe, nada roda
                _script_content(s, state, root, hp, arquivo, state.get("depth", 0))
        return
    if prog in INTERPRETERS or re.match(r"^python\d+(\.\d+)?$", prog):
        info = _parse_interp(prog, args)
        if info["inline"]:
            s.unanalyzable.append("%s com código inline/in-place (escreva um script em arquivo)" % prog)
            return
        if info["incerto"]:
            s.unanalyzable.append(MSG_SCRIPT_VAR)
        if info["module"]:
            if _variavel(info["module"]):
                s.unanalyzable.append(MSG_MODULO_VAR)
            if info["module"].rsplit(".", 1)[-1] == "cs":  # `python3 -m cs` / `-m scripts.cs` == cs.py
                _decisao_humana(s, "cs.py", info["rest"])
            _cs_em_args(s, info["rest"])  # -m cProfile/trace/pdb/runpy/profile ... cs.py approve
            if info["module"] == "timeit":  # timeit executa os argumentos como código Python
                s.unanalyzable.append("%s -m timeit executa código inline (escreva um script em arquivo)" % prog)
                return
            tool = MODULE_TOOLS.get(info["module"])
            if tool:
                s.harness_calls.append({"tool": tool, "argv": info["rest"], "cwd": state["cwd"]})
            return
        script = info["script"]
        if script is None or script in STDIN_NAMES:
            s.unanalyzable.append("%s lendo código do stdin" % prog)
            return
        _harness_script(s, state, hp, script, info["rest"])
        _script_opaco(s, state, hp, script)
        if prog in ("deno", "bun") and script == "run":
            alvo = _run_script_arg(info["rest"], prog)
            if alvo:
                _script_opaco(s, state, hp, alvo)
        return
    if prog == "git":
        sub_i, opc = _git_sub(args)
        sub = args[sub_i] if sub_i < len(args) else ""
        if any(a in ("-C", "--git-dir", "--work-tree") for a in args[:sub_i]):
            s.unanalyzable.append("git com -C/--git-dir/--work-tree")
            return
        s.git.append((sub, args[sub_i + 1:]))
        env = dict(state.get("env", {}))
        for nome, valor in envs.items():  # o prefixo não limpa valor ruim: se a variável é readonly, o bash o ignora
            _env_grava(env, nome, valor)
        bad = _env_problem(env)
        for j in range(min(sub_i, len(args))):  # git -c K=V / --config-env K=ENV / -cK=V <sub>
            a = args[j]
            if a.startswith("-") and _expandable(a.split("=", 1)[0]):
                bad = bad or ("opção global do git com expansão (%r): conteúdo não analisável; escreva a opção por extenso "
                              "ou peça ao humano" % a)
            elif a.startswith("--exec-path="):
                bad = bad or ("git --exec-path=<pasta> troca os programas que o git executa: conteúdo não analisável; "
                              "rode o git sem ele (`git --exec-path` sem valor só consulta) ou peça ao humano")
            elif a == "-c" and j + 1 < len(args):
                bad = bad or _opt_key_problem("git -c", args[j + 1])
            elif a.startswith("-c") and not a.startswith("--") and len(a) > 2:
                bad = bad or _opt_key_problem("git -c", a[2:])
            elif a.startswith("--config-env=") or a == "--config-env":
                val = a.split("=", 1)[1] if "=" in a else (args[j + 1] if j + 1 < len(args) else "")
                if "=" not in val:
                    bad = bad or "git --config-env malformado (%r): conteúdo não analisável" % val
                elif _expandable(val):  # chave OU nome da variável com expansão
                    bad = bad or "git --config-env com expansão (%r): conteúdo não analisável (fail-closed)" % val
                else:
                    # o git separa no ÚLTIMO `=`: a chave pode ter `=` na subseção
                    bad = bad or _opt_key_problem("git --config-env", val.rsplit("=", 1)[0], inteira=True)
        bad = bad or opc
        if sub == "config":  # consulta (--get-regexp 'a.*') segue livre
            bad = bad or _config_key_problem(args[sub_i + 1:])
        if bad:  # sem `return`: os destinos de escrita abaixo seguem analisados
            s.unanalyzable.append(bad)
        _flag_dests(s, state, args[sub_i + 1:], ("--output",), (), "git --output")
        if sub == "format-patch":
            _flag_dests(s, state, args[sub_i + 1:], ("--output-directory",), ("-o",), "git format-patch")
        if sub in ("branch", "tag", "remote", "config") and len(args) > sub_i + 1 and sub != "config":
            # branch/tag/remote com argumentos alteram refs (não a árvore) — tratados como git de lead
            pass
        return
    if prog == "sed":
        inplace = any(a.startswith("--in-place") or (a.startswith("-") and not a.startswith("--") and "i" in a[1:])
                      for a in args)
        has_e = any(a in ("-e", "-f") or a.startswith("--expression") for a in args)
        script_args = [a for a in nonopt]
        script = None if has_e else (script_args[0] if script_args else None)
        texts = [script] if script else []
        for j, a in enumerate(args):
            if a == "-e" and j + 1 < len(args):
                texts.append(args[j + 1])
        if any(re.search(r"(^|[;}\s/])w\s*\S", t or "") or re.search(r"(^|[;}\s])[wW]\b", t or "") for t in texts):
            s.unanalyzable.append("sed com comando w (escrita em arquivo)")
            return
        if inplace:
            files = script_args[1:] if not has_e else [a for a in script_args if a not in texts]
            if not files:
                s.unanalyzable.append("sed -i sem arquivo identificável")
            for f in files:
                _add_write(s, state, f, "sed -i")
        return
    if prog in ("awk", "gawk", "mawk", "nawk"):
        if any("inplace" in a for a in args) or any(">" in a or "system(" in a for a in args):
            s.unanalyzable.append("awk com escrita/inplace/system()")
        return
    if prog == "find":
        if any(a in ("-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fprint0", "-fprintf", "-fls") for a in args):
            s.unanalyzable.append("find com -delete/-exec/-fprint")
        return
    if prog == "sort":
        for j, a in enumerate(args):
            if a == "-o" and j + 1 < len(args):
                _add_write(s, state, args[j + 1], "sort -o")
            elif a.startswith("-o") and len(a) > 2:
                _add_write(s, state, a[2:], "sort -o")
            elif a.startswith("--output="):
                _add_write(s, state, a.split("=", 1)[1], "sort --output")
        return
    if prog == "dd":
        for a in args:
            if a.startswith("of="):
                _add_write(s, state, a[3:], "dd of=")
        return
    if prog in WRITE_ALL_ARGS:
        if not nonopt and prog not in ("tee",):
            s.unanalyzable.append("%s sem alvo identificável" % prog)
        for a in nonopt:
            _add_write(s, state, a, prog)
        return
    if prog in WRITE_SKIP_FIRST:
        for a in nonopt[1:]:
            _add_write(s, state, a, prog)
        return
    if prog in WRITE_ALL_INCL_SRC:
        if len(nonopt) < 2:
            s.unanalyzable.append("mv sem origem/destino")
        for a in nonopt:
            _add_write(s, state, a, prog)
        return
    if prog in WRITER_FLAGS:
        longs, shorts = WRITER_FLAGS[prog]
        _flag_dests(s, state, args, longs, shorts, prog)
        return
    if prog in WRITE_DEST:
        if _is_hardlink(prog, args):  # ln / cp -l: a ORIGEM também é conferida (o destino vira o mesmo inode)
            tdirs = [a for j, a in enumerate(args) if j and args[j - 1] in ("-t", "--target-directory")]
            srcs = nonopt if tdirs else nonopt[:-1]
            for a in srcs:
                _add_write(s, state, a, "%s (hardlink da origem)" % prog)
        tdir = None
        for j, a in enumerate(args):
            if a in ("-t", "--target-directory") and j + 1 < len(args):
                tdir = args[j + 1]
            elif a.startswith("--target-directory="):
                tdir = a.split("=", 1)[1]
        if tdir:
            _add_write(s, state, tdir, prog)
        elif nonopt:
            dest = nonopt[-1]
            if ":" in dest and prog in ("rsync", "scp"):
                return  # destino remoto
            _add_write(s, state, dest, prog)
        else:
            s.unanalyzable.append("%s sem destino" % prog)
        return
    if prog in ("patch",):
        s.unanalyzable.append("patch altera arquivos listados no próprio diff")
        return
    # demais programas: sem alvo de escrita visível (limite documentado)
    return


def _nomeia_git(a):
    """O argumento `a` pode ser o programa git: `git` ou caminho terminado em `/git`, exista ou não e mesmo que seja uma
    pasta (o diretório corrente calculado aqui pode não ser o do shell). URL e `NOME=valor` não contam; `=git` conta (no zsh é o caminho do git)."""
    return a == "=git" or os.path.basename(a) == "git" and "://" not in a and "=" not in a


def _runs_git(prog, args):
    """`prog` recebe `git` (ou um caminho até ele) seguido de qualquer argumento e não está nas exceções fechadas (ver
    TEXT_PROGS). `git` como último argumento é só um nome (`brew install git`). Nada aqui interpreta o que vem depois
    do `git`: opção global, subcomando ou apelido desconhecido também conta."""
    if prog == "git" or prog in TEXT_PROGS or prog in NAME_LISTS or prog in FILE_PROGS:
        return False
    if re.match(r"^python[\d.]*$", prog):  # `python3 -m pytest|pip` == o próprio programa
        info = _parse_interp(prog, args)
        if info["module"] in ("pytest", "pip"):
            prog, args = info["module"], info["rest"]
    if prog == "pacman" and re.match(r"^-[SRQ]", args[0] if args else ""):
        return False
    if prog in PKG_SUBS and next((a for a in args if a not in PKG_FLAGS), None) in PKG_SUBS[prog]:
        return False
    return any(_nomeia_git(a) and not (prog == "pytest" and i and args[i - 1] in ("-k", "-m"))
               for i, a in enumerate(args[:-1]))


def _short_has(args, ch):
    return any(a.startswith("-") and not a.startswith("--") and ch in a[1:] for a in args)


def _is_listing(sub, args):
    """branch/remote/config/reflog/tag sem alterar nada (só listar/consultar)."""
    if sub == "config":
        opts, vals, acao, pos = _config_zone(args)
        if acao in CONFIG_WRITE_ACTIONS:
            return False
        if _config_query(opts, acao):
            return True
        if any(_config_is(o, CONFIG_WRITE_FLAGS) for o in opts):
            return False
        # valor ou posicional que parece opção não é leitura simples de uma chave
        return len(vals) + bool(acao) + len(pos) <= 1 and not any(a.startswith("-") for a in vals + pos)
    pos = [a for a in args if not a.startswith("-")]
    flags = [a for a in args if a.startswith("-")]
    if sub == "branch":
        mut = ("-d", "-D", "-m", "-M", "-c", "-C", "-f", "-u", "--delete", "--move", "--copy", "--force",
               "--set-upstream-to", "--unset-upstream", "--edit-description", "--track", "--no-track")
        if any(f in mut or f.startswith("--set-upstream-to=") for f in flags):
            return False
        listing = any(f in ("-l", "--list", "-a", "-r", "--all", "--remotes", "--show-current", "--merged", "--no-merged",
                            "--contains", "--no-contains", "--points-at") for f in flags)
        return not pos or listing
    if sub == "remote":
        return not pos or pos[0] in ("show", "get-url")
    if sub == "reflog":
        return not pos or pos[0] not in ("expire", "delete")
    return True


def _restore_so_indice(args):
    """`git restore --staged` (ou -S): só o índice. LISTA BRANCA de opções (o git aceita prefixo único de opção
    longa: `--wor` = `--worktree`): só --staged/-S, --source=/-s REV, --, -p/--patch, -q/--quiet e pathspecs.
    Qualquer outra opção (cluster com W, --w*, --worktree=...) => não é só índice."""
    staged = False
    it = iter(list(args))
    for a in it:
        if a == "--":
            break
        if a == "--staged" or a == "-S":
            staged = True
        elif a.startswith("--source="):
            continue
        elif a == "-s":
            if next(it, None) is None:
                return False
        elif a in ("-p", "--patch", "-q", "--quiet"):
            continue
        elif a.startswith("-") and a != "-":
            return False
    return staged


def git_effect(sub, args=None):
    """'read' | 'lead' | 'tree' (reescreve árvore de trabalho). Com `args`, branch/remote/config/reflog que
    alteram refs/config contam como 'lead' (o subagente não roda)."""
    if sub in GIT_READONLY or sub == "":
        if args is not None and sub in ("branch", "remote", "config", "reflog") and not _is_listing(sub, args):
            return "lead"
        return "read"
    if sub in GIT_LEAD_OK:
        return "lead"
    if sub == "restore" and args is not None and _restore_so_indice(args):
        return "lead"
    return "tree"


def _cluster_has_n(a):
    """`-n`/`-nm`/`-anm` (git commit): flags curtas até a primeira que leva valor (m, F, C, c, S, u)."""
    if not a.startswith("-") or a.startswith("--"):
        return False
    for ch in a[1:]:
        if ch == "n":
            return True
        if ch in "mFCcSu":
            return False
    return False


def _long_abbrev(a, full, minimum):
    """Abreviação de opção longa que o git aceita (`--no-veri` = `--no-verify`): prefixo de `full` com ao menos
    `minimum` caracteres (o mínimo que a torna única entre as opções do git)."""
    a = a.split("=", 1)[0]
    return len(a) >= len(minimum) and full.startswith(a)


SHELL_KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "coproc"}
NAME_ASSIGNERS = {"export", "declare", "typeset", "local", "readonly", "read", "mapfile", "readarray", "getopts",
                  "let", "unset"}  # builtins que atribuem (ou removem, unset) a variável NOMEADA no argumento
SPECIAL_BUILTINS = {":", "export", "readonly", "declare", "typeset", "local", "set", "shift", "trap", "times"}
WRAPPER_VALUE_OPTS = {  # wrapper → (opções curtas que levam valor, opções longas que levam valor)
    "env": ("uCPLU", ("--unset", "--chdir")),
    "nice": ("n", ("--adjustment",)),
    "timeout": ("sk", ("--signal", "--kill-after")),
    "stdbuf": ("ioe", ("--input", "--output", "--error")),
    "ionice": ("cnpPu", ("--class", "--classdata", "--pid", "--pgid", "--uid")),
    "sudo": ("ugCDprtTUR", ("--user", "--group", "--close-from", "--chdir", "--prompt", "--role", "--type",
                            "--command-timeout", "--other-user", "--chroot", "--host")),
    "time": ("fo", ("--format", "--output")),
    "exec": ("a", ()),
}
# variáveis que mudam de onde o git lê config/repositório ou fazem o git executar um programa: o NOME basta
ENV_GIT_RUN = ("HOME", "XDG_CONFIG_HOME", "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_EXTERNAL_DIFF",
               "GIT_PAGER", "GIT_EDITOR", "GIT_SEQUENCE_EDITOR", "GIT_SSH", "GIT_SSH_COMMAND", "GIT_ASKPASS",
               "GIT_PROXY_COMMAND", "GIT_EXEC_PATH")
_GIT_CONFIG_NAME_RE = re.compile(r"^(-[A-Za-z]*)?(GIT_CONFIG\w*|(?:%s))(\+?=(.*))?$" % "|".join(ENV_GIT_RUN), re.S)


def _skip_wrapper_opts(w, words, envs, s):
    """Pula opções (com o VALOR das que levam valor) e atribuições depois de um wrapper; None = não analisável."""
    shorts, longs = WRAPPER_VALUE_OPTS.get(w, ("", ()))
    while words and (words[0].startswith("-") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0])):
        a, words = words[0], words[1:]
        if not a.startswith("-"):
            envs.update([a.split("=", 1)])
        elif a == "--":  # fim das opções: NOME=valor segue sendo atribuição; o programa é o próximo token
            while words and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[0]):
                envs.update([words[0].split("=", 1)])
                words = words[1:]
            break
        elif a.startswith("--"):
            name = a.split("=", 1)[0]
            if w == "env" and len(name) >= 3 and "--split-string".startswith(name):
                s.unanalyzable.append("env -S/--split-string: comando não analisável")
                return None
            if "=" not in a and len(name) >= 3 and any(lo.startswith(name) for lo in longs):
                words = words[1:]
        else:
            for k, ch in enumerate(a[1:], 1):
                if w == "env" and ch == "S":
                    s.unanalyzable.append("env -S/--split-string: comando não analisável")
                    return None
                if ch in shorts:
                    if k == len(a) - 1:
                        words = words[1:]  # valor no próximo argumento
                    break  # senão o valor vem colado (-uHOME)
    if w == "env" and words and "=" in words[0] and not isinstance(words[0], _Comentario):
        # para o `env`, todo token com `=` antes do programa é atribuição, qualquer que seja o nome: o programa real vem
        # depois. Só registra o motivo; o resto da análise segue com o mesmo token
        s.unanalyzable.append("env com nome de variável inválido em %r (use NOME=valor, só letras, dígitos e _)" % words[0])
    return words


def _atrib(a):
    """(nome, valor) de `NOME=valor`; em `NOME+=x` o valor final é desconhecido (None)."""
    nome, valor = a.split("=", 1)
    return nome.rstrip("+"), None if nome.endswith("+") else valor


def _env_grava(env, nome, valor):
    """ÚNICO ponto que grava uma variável no ambiente do comando. Um valor que já recusa o git (desconhecido, com expansão
    ou perigoso) nunca é trocado: a atribuição nova pode não valer para o shell (`false && X=1`, `(X=1)`, `X=1 | cat`,
    corpo de função...). Só o `unset` que vale com certeza (scan) o tira."""
    if nome not in env or _env_problem({nome: env[nome]}) is None:
        env[nome] = valor


def _env_persiste(state, pares):
    """Atribuições que podem valer para os comandos seguintes."""
    env = state.setdefault("env", {})
    for nome, valor in pares:
        _env_grava(env, nome, valor)


def _note_git_config_names(state, prog, args, envs):
    """Registra no ambiente do comando o que um não-git atribui/exporta: todo `NOME=valor` de export/declare/typeset/local/
    readonly e os nomes GIT_CONFIG* e ENV_GIT_RUN das outras portas (printf -v, read, for...). Valor desconhecido = None
    (fail-closed no git)."""
    env = state.setdefault("env", {})
    if prog in SPECIAL_BUILTINS:  # `X=1 export ...`/`X=1 :` podem persistir no shell
        _env_persiste(state, envs.items())
    if prog in ("for", "select"):  # `for NOME in ...`: só o NOME é atribuído (a lista é valor)
        names = args[:1]
    elif prog == "printf":  # só `printf -v NOME` atribui
        names = args if any(a.startswith("-v") for a in args) else []
    elif prog in NAME_ASSIGNERS:
        names = args
    else:  # grep/echo/printenv... só LEEM o nome: não contaminam o ambiente
        return
    for a in names:
        if prog in KILL_ASSIGNERS and _expandable(a.split("=", 1)[0]):
            _env_grava(env, NOME_INCERTO, a)
        if prog in KILL_ASSIGNERS and _ATRIB_RE.match(a):
            _env_grava(env, *_atrib(a))
            continue
        m = _GIT_CONFIG_NAME_RE.match(a)
        if not m or m.group(2) == "GIT_CONFIG_NOSYSTEM":
            continue
        name = m.group(2)
        if prog == "unset":  # só esquece o nome se o `unset` vale com certeza para os comandos seguintes (scan)
            if state.get("unset_vale"):
                env.pop(name, None)
        elif prog not in KILL_ASSIGNERS or m.group(1) or name not in env:  # `export NOME` mantém o valor já conhecido
            _env_grava(env, name, None)


# Lista ÚNICA das chaves de config do git que desligam os hooks, reapontam o remoto ou EXECUTAM comando (B-97): as 4 portas
# (`git -c`, `--config-env`, GIT_CONFIG_KEY_n e `git config`) a consultam. Comparação em minúsculas (o git ignora a caixa
# da seção e da variável; a subseção pode ter caixa, mas errar para mais é fail-closed).
DANGER_KEY_RE = re.compile(
    r"^(core\.(hookspath|fsmonitor|pager|sshcommand|editor|askpass|gitproxy|alternaterefscommand)"
    r"|url\.[\s\S]*\.(insteadof|pushinsteadof)|remote\.pushdefault|trailer\.[\s\S]*\.(cmd|command)"
    r"|interactive\.difffilter|gpg\.ssh\.defaultkeycommand"
    r"|remote\.[\s\S]*\.(url|pushurl|receivepack|uploadpack|vcs)"
    r"|diff\.external|diff\.[\s\S]*\.(textconv|command)"
    r"|credential\.helper|credential\.[\s\S]*\.helper"
    r"|alias\.[^=]+"
    r"|filter\.[\s\S]*\.(clean|smudge|process)"
    r"|merge\.[\s\S]*\.driver|difftool\.[\s\S]*\.cmd|mergetool\.[\s\S]*\.cmd"
    r"|pager\.[^=]+|sequence\.editor|gpg\.program|gpg\.[\s\S]*\.program|web\.browser|browser\.[\s\S]*\.cmd"
    r"|uploadpack\.packobjectshook|include\.path|includeif\.[\s\S]*\.path)(=|$)")
DANGER_WHY = ("desliga os hooks, reaponta o remoto ou executa comando (config do git): ato humano; "
              "tire a chave do comando ou peça ao humano que rode")
NOME_INCERTO = "$"  # no ambiente do comando: um export/declare cujo NOME tem expansão (não é nome de variável válido)
ENV_OPAQUE = ("GIT_CONFIG_PARAMETERS", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG")


def _danger_key(k):
    """Lista ÚNICA de chaves de config do git que desligam hooks ou reapontam remoto (as 4 portas a consultam)."""
    return bool(DANGER_KEY_RE.match((k or "").lower()))


def _opt_key_problem(porta, kv, inteira=False):
    key = kv if inteira else kv.split("=", 1)[0]
    if _expandable(key):  # `$K=...`, `core.hooks$P`, crase, glob, chaves: a chave real só existe em runtime
        return "%s com chave expansível (%r): conteúdo não analisável (fail-closed)" % (porta, key)
    if _danger_key(key):
        return "%s %s %s" % (porta, key, DANGER_WHY)
    return None


CONFIG_VALUE_OPTS = ("-f", "-t", "--file", "--blob", "--type", "--default", "--comment", "--value", "--url")
CONFIG_ACTIONS = ("set", "get", "unset", "list", "edit", "rename-section", "remove-section", "get-color",
                  "get-colorbool", "get-regexp", "get-urlmatch")
CONFIG_WRITE_ACTIONS = ("set", "unset", "edit", "rename-section", "remove-section")
CONFIG_QUERY_FLAGS = ("--get", "--get-all", "--get-regexp", "--get-urlmatch", "--list", "-l")
CONFIG_WRITE_FLAGS = ("--unset", "--unset-all", "--add", "--replace-all", "--edit", "-e", "--rename-section",
                      "--remove-section")
# ações das flags antigas: com uma delas, o primeiro posicional é chave/padrão, não `edit`/`rename-section`
CONFIG_LEGACY_FLAGS = CONFIG_QUERY_FLAGS + ("--get-color", "--get-colorbool", "--add", "--replace-all", "--unset",
                                            "--unset-all", "--remove-section")


def _config_is(a, flags):
    """`a` é uma das `flags`, por extenso ou abreviada (o git aceita prefixo único de opção longa)?"""
    return a in flags or (len(a) >= 4 and a.startswith("--") and any(f.startswith(a) for f in flags))


def _config_takes_value(a):
    """A opção do `git config` leva o próximo argumento como valor? Vale também a longa abreviada (`--fil x`) e o grupo
    curto terminado em f ou t (`-zf x`)."""
    return bool(a in CONFIG_VALUE_OPTS or re.match(r"^-[A-Za-eg-su-z]*[ft]$", a)
                or (len(a) > 2 and a.startswith("--") and any(o.startswith(a) for o in CONFIG_VALUE_OPTS)))


def _skip_config_opts(args, i, opts, vals):
    """Índice depois das opções a partir de `i`; guarda em `opts` as opções e em `vals` os valores separados."""
    while i < len(args) and args[i].startswith("-") and args[i] not in ("-", "--", "--end-of-options"):
        opts.append(args[i])
        if _config_takes_value(args[i]):
            vals += args[i + 1:i + 2]
            i += 1
        i += 1
    return min(i, len(args))


def _config_zone(args):
    """Leitor único do `git config`: (opções, valores separados das opções, ação moderna ou None, posicionais). Como no
    git, as opções acabam no primeiro posicional ou em `--`; se ele é uma ação, as opções dela vêm logo depois. Dali em
    diante tudo é posicional, mesmo começando com `-`. Um `--` que abre os argumentos não encerra nada: o git o descarta
    e segue lendo opções (`git config -- --edit` abre o editor)."""
    opts, vals, acao = [], [], None
    i = _skip_config_opts(args, 1 if args[:1] == ["--"] else 0, opts, vals)
    if i < len(args) and args[i] in ("--", "--end-of-options"):
        i += 1
    if i < len(args) and args[i] in CONFIG_ACTIONS and not any(_config_is(o, CONFIG_LEGACY_FLAGS) for o in opts):
        acao = args[i]
        i = _skip_config_opts(args, i + 1, opts, vals)
        if i < len(args) and args[i] in ("--", "--end-of-options"):
            i += 1
    return opts, vals, acao, args[i:]


def _config_query(opts, acao):
    """Há flag de consulta literal? `--show-origin`/`--show-scope` só contam com ação de leitura: sozinhas não impedem o
    git de gravar nem de abrir o editor."""
    if acao in CONFIG_WRITE_ACTIONS:
        return False
    return any(o in CONFIG_QUERY_FLAGS or (acao and o in ("--show-origin", "--show-scope")) for o in opts)


def _config_split(a):
    """(nome, valor colado ou "") de uma opção do `git config`: `--file=x`, `-fx`, `-zfx`."""
    m = re.match(r"(-[A-Za-eg-su-z]*[ft])(.*)\Z", a, re.S)
    return m.groups() if m else (a.split("=", 1) + [""])[:2]


def _config_key_problem(args):
    """`git config` com expansão onde ela pode virar outra opção, ação ou chave: não analisável (fail-closed); None = ok."""
    opts, vals, acao, pos = _config_zone(args)
    ruim = [o for o in opts if _expandable(_config_split(o)[0])] + [v for v in vals if "{" in v]
    if not _config_query(opts, acao):
        ruim += [v for v in vals if _expandable(v.replace("~", ""))]  # `~/x` é sempre um valor só
        ruim += [o for o in opts if any(c in _config_split(o)[1] for c in "$`{")]  # `--file=$F` pode virar `--file=x --edit`
        # chave sozinha é leitura: curinga só casa com nome de arquivo; `$`, crase e chaves viram opção, ação ou valor
        leitura = _is_listing("config", args)
        for p in pos:  # até a chave, inclusive: `-x` e nome de ação não são chave válida
            if any(c in p for c in "$`{") or (_expandable(p) and not leitura):
                ruim.append(p)
            if not p.startswith("-") and p not in CONFIG_ACTIONS:
                break
    if not ruim:
        return None
    return ("git config com expansão (%r) na opção, na ação ou na chave: conteúdo não analisável (fail-closed); escreva por "
            "extenso (arquivo pessoal: `--file ~/.gitconfig`, sem aspas, no lugar de `\"$HOME/.gitconfig\"`), ou leia com "
            "`git config --get \"$K\"`" % ruim[0])


def _config_human_act(args):
    """True se o `git config` edita o arquivo (--edit/-e/edit) ou renomeia seção: por aí entra qualquer chave."""
    opts, _, acao, _ = _config_zone(args)
    return acao in ("edit", "rename-section") or any(
        _long_abbrev(o, "--edit", "--ed") or _long_abbrev(o, "--rename-section", "--ren")
        or re.match(r"^-[A-Za-eg-su-z]*e", o) for o in opts)  # `-ze`; depois de f ou t é valor (`-fe`)


def _env_problem(env):
    """Motivo (ou None) para o ambiente que o git herda: GIT_CONFIG_* opaco ou GIT_CONFIG_KEY_n perigoso."""
    for name in ENV_OPAQUE:
        if name in env:
            return "%s no ambiente do git: conteúdo não analisável (fail-closed)" % name
    for name, val in env.items():
        if re.match(r"^GIT_CONFIG_KEY_\d+$", name):
            if val is None:
                return "%s sem valor conhecido: conteúdo não analisável (fail-closed)" % name
            if _expandable(val) or "$" in val or "`" in val:
                return "%s com expansão: conteúdo não analisável (fail-closed)" % name
            if _danger_key(val):
                return "GIT_CONFIG_KEY %s %s" % (val, DANGER_WHY)
    for name in ENV_GIT_RUN:
        if name in env:
            return ("%s no ambiente do git muda de onde o git lê config/repositório ou executa um programa: não "
                    "analisável; rode o git sem ela (saída sem paginador: `git --no-pager`); se for necessário, peça ao "
                    "humano que rode" % name)
    if NOME_INCERTO in env:
        return ("nome de variável com expansão (%r) antes do git: pode ser uma que muda de onde o git lê ou executa um "
                "programa, não analisável; escreva o nome por extenso ou rode o git em outro comando" % env[NOME_INCERTO])
    return None


def git_problem(sub, args, protected_branches):
    """Motivo para recusar um git que desliga proteção ou reescreve remoto/ref protegido (qualquer ator); None = ok."""
    args = list(args or [])
    prot = set(protected_branches or [])
    low = [a.lower() for a in args]
    if sub == "config" and not _is_listing(sub, args) and any(
            _danger_key(a) for a in low):
        return "git config de %s: %s" % (next(a for a in low if _danger_key(a)).split("=")[0], DANGER_WHY)
    if sub == "config" and _config_human_act(args):
        return ("git config que edita ou renomeia seções da config do git pode criar chave que desliga os hooks ou "
                "executa comando: ato humano; para ler use `git config --list`; mudar uma chave é do agente "
                "principal (`git config <chave> <valor>`) ou do humano")
    if sub in ("commit", "merge", "push", "am", "cherry-pick", "rebase", "revert"):
        skip = False
        for a in args:
            if skip:
                skip = False
                continue
            if a == "--":
                break  # depois de '--' é pathspec, não opção
            if a in ("-m", "-F", "-C", "-c", "--message", "--file"):
                skip = True
                continue
            if _long_abbrev(a, "--no-verify", "--no-veri") or (sub == "commit" and _cluster_has_n(a)):
                return "git %s --no-verify/-n pula os hooks (pre-commit do harness): recusado" % sub
    if sub == "push":
        refs = []
        for a in args:
            if a in ("-f", "--force", "--delete", "--mirror", "-d") or a.startswith("--force") or a.startswith("--delete") \
                    or _long_abbrev(a, "--force", "--forc") or _long_abbrev(a, "--mirror", "--mi") \
                    or _long_abbrev(a, "--delete", "--de"):
                return "git push %s reescreve/apaga ref remota: ato humano" % a
            if a.startswith("-") and not a.startswith("--") and ("f" in a[1:] or "d" in a[1:]):
                return "git push %s reescreve/apaga ref remota: ato humano" % a
            if not a.startswith("-"):
                if a.startswith("+"):
                    return "git push %s: refspec com '+' força a atualização (= --force): ato humano" % a
                refs.append(a)
        for a in refs:
            dst = a.lstrip("+").split(":")[-1]
            dst = dst[len("refs/heads/"):] if dst.startswith("refs/heads/") else dst
            if dst in prot:
                return "push em branch protegida %s" % dst
    if sub == "branch":
        names = [a for a in args if not a.startswith("-")]
        destructive = any(a in ("-d", "-D", "-m", "-M", "-f", "--force", "--delete", "--move") or
                          (a.startswith("-") and not a.startswith("--") and any(c in a[1:] for c in "dDmMf"))
                          for a in args)
        if destructive and any(n in prot for n in names):
            return "git branch apaga/move/força branch protegida"
    if sub == "remote":
        pos = [a for a in args if not a.startswith("-")]
        if pos and pos[0] in ("set-url", "add", "remove", "rm", "rename", "set-branches", "set-head"):
            return "git remote %s reaponta/altera o remoto: ato humano" % pos[0]
    if sub == "reflog":
        pos = [a for a in args if not a.startswith("-")]
        if pos and pos[0] in ("expire", "delete"):
            return "git reflog %s apaga o histórico de recuperação: recusado" % pos[0]
    return None
