"""nomes — consulta à tabela única de nomes (nomes.json5): pt -> canônico en e en -> pt (stdlib, copiado para o alvo).

O canônico é o nome em inglês (o que o motor compara e o que fica nos dados). O português é o que o usuário digita e vê.
Consulta pura: não decide permissão nem recusa; o guard e os parsers (task 03) só PERGUNTAM aqui. Nome desconhecido
devolve None (quem chama decide — o guard trata None como "não é este comando" e continua fail-closed)."""
import os
import re

import j5

_AQUI = os.path.dirname(os.path.abspath(__file__))
_CACHE = {}


def _inverso(d):
    return {v: k for k, v in d.items()}


def tabela():
    """Carrega nomes.json5 (ao lado deste módulo) uma vez por processo."""
    t = _CACHE.get("t")
    if t is None:
        t = j5.load(os.path.join(_AQUI, "nomes.json5"))
        _CACHE["t"] = t
    return t


def _en_pt(secao, *chaves):
    d = tabela().get(secao) or {}
    for c in chaves:
        d = d.get(c) if isinstance(d, dict) else None
        if d is None:
            return {}
    return d if isinstance(d, dict) else {}


def _para_en(mapa, nome):
    if not isinstance(nome, str):
        return None
    if nome in mapa:
        return nome
    return _inverso(mapa).get(nome)


def _para_pt(mapa, nome):
    if not isinstance(nome, str):
        return None
    if nome in mapa:
        return mapa[nome]
    return nome if nome in mapa.values() else None


# ---- binários (por basename)
def binario_en(token):
    """`/x/.swarm/motor/comandos/cs-estado` -> `cs-state`; já em inglês volta igual; desconhecido -> None."""
    if not isinstance(token, str) or not token:
        return None
    return _para_en(_en_pt("binarios"), os.path.basename(token.rstrip("/\\")))


def binario_pt(token):
    if not isinstance(token, str) or not token:
        return None
    return _para_pt(_en_pt("binarios"), os.path.basename(token.rstrip("/\\")))


# ---- subcomandos
def subcomando_en(binario, sub):
    b = binario_en(binario)
    return _para_en(_en_pt("subcomandos", b), sub) if b else None


def subcomando_pt(binario, sub):
    b = binario_en(binario)
    return _para_pt(_en_pt("subcomandos", b), sub) if b else None


def aninhado_en(binario, sub, subsub):
    b, s = binario_en(binario), subcomando_en(binario, sub)
    return _para_en(_en_pt("aninhados", b, s), subsub) if b and s else None


def aninhado_pt(binario, sub, subsub):
    b, s = binario_en(binario), subcomando_en(binario, sub)
    return _para_pt(_en_pt("aninhados", b, s), subsub) if b and s else None


def valor_en(binario, sub, valor):
    b, s = binario_en(binario), subcomando_en(binario, sub)
    return _para_en(_en_pt("valores", b, s), valor) if b and s else None


def valor_pt(binario, sub, valor):
    b, s = binario_en(binario), subcomando_en(binario, sub)
    return _para_pt(_en_pt("valores", b, s), valor) if b and s else None


def subcomandos_pt(binario):
    """Subcomandos de 1º nível em português, na ordem da tabela (a ajuda mostra só estes)."""
    b = binario_en(binario)
    return list(_en_pt("subcomandos", b).values()) if b else []


def subcomandos_en(binario):
    b = binario_en(binario)
    return list(_en_pt("subcomandos", b).keys()) if b else []


def ato_humano(binario, sub):
    """True se `binario sub` (em qualquer dos dois nomes) é ato humano; False se não é ou se não se reconhece."""
    b, s = binario_en(binario), subcomando_en(binario, sub)
    if not b or not s:
        return False
    return s in ((tabela().get("atos_humanos") or {}).get(b) or [])


# ---- flags (aceita `--flag=valor`)
def _partir(flag):
    nome, eq, val = flag.partition("=")
    return nome, eq + val


def flag_en(flag):
    if not isinstance(flag, str) or not flag.startswith("--"):
        return None
    nome, resto = _partir(flag)
    en = _para_en(_en_pt("flags"), nome)
    return None if en is None else en + resto


def flag_pt(flag):
    if not isinstance(flag, str) or not flag.startswith("--"):
        return None
    nome, resto = _partir(flag)
    pt = _para_pt(_en_pt("flags"), nome)
    return None if pt is None else pt + resto


def flags_booleanas_pt():
    return [_en_pt("flags")[f] for f in tabela().get("flags_booleanas") or []]


# ---- skills, templates, atalhos, arquivos, agentes
_AGENTE_RX = re.compile(r"[a-z0-9][a-z0-9-]*\Z")


def _agente_ok(nome):
    """Nome de agente na skill por agente: só `[a-z0-9-]` (começa por letra/dígito). Nada de `/`, `..`, espaço."""
    return bool(_AGENTE_RX.match(nome))


def skill_en(nome):
    """`salvar-sessao` -> `save-session`; `seguir-roteiros-do-dev-x` -> `dev-x-playbooks`; desconhecido -> None."""
    if not isinstance(nome, str):
        return None
    pa = tabela().get("skill_por_agente") or {}
    pre = pa.get("prefixo_novo", "")
    if pre and nome.startswith(pre) and len(nome) > len(pre):
        ag = nome[len(pre):]
        return ag + pa.get("sufixo_antigo", "") if _agente_ok(ag) else None
    suf = pa.get("sufixo_antigo", "")
    if suf and nome.endswith(suf) and len(nome) > len(suf):
        return nome if _agente_ok(nome[:-len(suf)]) else None
    return _para_en(_en_pt("skills"), nome)


def skill_pt(nome):
    if not isinstance(nome, str):
        return None
    pa = tabela().get("skill_por_agente") or {}
    suf = pa.get("sufixo_antigo", "")
    if suf and nome.endswith(suf) and len(nome) > len(suf):
        ag = nome[:-len(suf)]
        return pa.get("prefixo_novo", "") + ag if _agente_ok(ag) else None
    pre = pa.get("prefixo_novo", "")
    if pre and nome.startswith(pre) and len(nome) > len(pre):
        return nome if _agente_ok(nome[len(pre):]) else None
    return _para_pt(_en_pt("skills"), nome)


def skill_removida(nome):
    return nome in (tabela().get("skills_removidas") or [])


def template_pt(rel):
    return _para_pt(_en_pt("templates"), rel)


def atalho_pt(alvo):
    return _para_pt(_en_pt("atalhos"), alvo)


def atalho_en(alvo):
    return _para_en(_en_pt("atalhos"), alvo)


def arquivo_pt(rel):
    return _para_pt(_en_pt("arquivos"), rel)


def agente_pt(nome):
    return _para_pt(_en_pt("agentes"), nome)


def agente_en(nome):
    return _para_en(_en_pt("agentes"), nome)


# ---- pastas da .swarm/ (prefixo de segmentos; o mais longo vence)
def pasta_pt(rel):
    """`state/memory/x.json` -> `trabalho/memoria/x.json`; `state/t.json` -> `trabalho/estado/t.json`.
    Caminho sem entrada na tabela (já novo, ou fora do mapa) -> None."""
    if not isinstance(rel, str) or not rel:
        return None
    partes = rel.replace("\\", "/").strip("/").split("/")
    mapa = _en_pt("pastas")
    for n in range(len(partes), 0, -1):
        novo = mapa.get("/".join(partes[:n]))
        if novo is not None:
            return "/".join([novo] + partes[n:])
    return None


def pasta_en(rel):
    """Inverso de `pasta_pt`: `trabalho/estado/x.json` -> `state/x.json`; `trabalho/memoria/x` -> `memory/x` (a 1ª entrada
    da tabela, na ordem do arquivo). Caminho sem entrada (já lógico, ou fora do mapa) -> None."""
    if not isinstance(rel, str) or not rel:
        return None
    partes = rel.replace("\\", "/").strip("/").split("/")
    inverso = {}
    for en, pt in _en_pt("pastas").items():
        inverso.setdefault(pt, en)
    for n in range(len(partes), 0, -1):
        velho = inverso.get("/".join(partes[:n]))
        if velho is not None:
            return "/".join([velho] + partes[n:])
    return None


def antigos(secao):
    """Nomes antigos (en) de uma seção plana (`skills`, `atalhos`, `binarios`, `arquivos`, `pastas`, `templates`)."""
    return list(_en_pt(secao).keys())


def novos(secao):
    return list(_en_pt(secao).values())


# ---- iter31 task 03: normalização de linha de comando (guard) e mapa para os parsers
def flags_pt_en():
    """{`--pt`: `--en`} da tabela (substitui as listas de sinônimos que cada módulo declarava)."""
    return {pt: en for en, pt in _en_pt("flags").items()}


def flags_en_pt():
    return dict(_en_pt("flags"))


def argv_en(binario, argv):
    """Linha de comando de um binário do harness no nome CANÔNICO (en): subcomando (1ª palavra que não é opção; `--root`
    e `--actor` levam valor), 2º nível (palavra logo depois) e flags. Só reconhece o que a tabela conhece: o resto
    passa intacto (o chamador trata desconhecido como "não sei" e segue fail-closed)."""
    argv = list(argv or [])
    b = binario_en(binario)
    if not b:
        return argv
    out, sub, nth, i = [], None, 0, 0
    while i < len(argv):
        t = argv[i]
        if not isinstance(t, str):
            out.append(t)
            i += 1
            continue
        if t.startswith("--") and len(t) > 2:
            out.append(flag_en(t) or t)
            if sub is None and t in ("--root", "--actor") and i + 1 < len(argv):
                out.append(argv[i + 1])
                i += 1
        elif t.startswith("-") and t != "-":
            out.append(t)
        elif sub is None:
            sub = subcomando_en(b, t)
            out.append(sub or t)
            if sub is None:
                sub = t  # desconhecido: o resto fica como veio
                nth = 99
        else:
            if nth == 0:
                out.append(aninhado_en(b, sub, t) or valor_en(b, sub, t) or t)
            else:
                out.append(t)
            nth += 1
        i += 1
    return out
