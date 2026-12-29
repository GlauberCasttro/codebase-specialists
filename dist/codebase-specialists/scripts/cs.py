#!/usr/bin/env python3
"""cs.py — CLI única da skill codebase-specialists.

Uso: python3 cs.py [--target <repo>] <subcomando> [opções]

Cada pacote em scripts/<pkg>/ expõe `cli.py` com `register(subparsers)`; o registro chama
`parser.set_defaults(func=handler)` e o handler recebe `args` (com `args.target` já resolvido para
realpath) e devolve o exit code. Pacotes ausentes são ignorados.

Raiz do alvo: --target > $CLAUDE_PROJECT_DIR > cwd. Nunca o diretório deste script.
"""

import argparse
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from cslib import CsError  # noqa: E402
from cslib import paths  # noqa: E402

PACKAGES = ("stage", "scan", "team", "probes", "emit", "harness", "memory")


def discover_packages():
    """Pacotes conhecidos primeiro (ordem fixa), depois qualquer outro scripts/<pkg>/cli.py."""
    extra = sorted(d for d in os.listdir(HERE)
                   if d not in PACKAGES and d != "cslib" and not d.startswith((".", "_"))
                   and os.path.isfile(os.path.join(HERE, d, "cli.py")))
    return list(PACKAGES) + extra


def build_parser():
    parser = argparse.ArgumentParser(prog="cs.py", description="codebase-specialists CLI")
    parser.add_argument("--target", default=None,
                        help="raiz do repositório-alvo (default: $CLAUDE_PROJECT_DIR ou cwd)")
    sub = parser.add_subparsers(dest="command", metavar="<subcomando>")
    loaded = []
    for pkg in discover_packages():
        if not os.path.isfile(os.path.join(HERE, pkg, "cli.py")):
            continue
        try:
            mod = importlib.import_module(pkg + ".cli")
        except ImportError as exc:
            sys.stderr.write("aviso: pacote %s ignorado (import falhou: %s)\n" % (pkg, exc))
            continue
        if not hasattr(mod, "register"):
            sys.stderr.write("aviso: %s/cli.py sem register(subparsers); ignorado\n" % pkg)
            continue
        mod.register(sub)
        loaded.append(pkg)
    # --target também aceito depois do subcomando (sem sobrescrever o global quando omitido).
    for sp in sub.choices.values():
        if not any("--target" in a.option_strings for a in sp._actions):
            sp.add_argument("--target", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    _add_replace_flags(sub)
    parser.set_defaults(_loaded=loaded)
    return parser


class DeprecatedAllowOutside(argparse.Action):
    """`--allow-outside`: alias depreciado de `--include-emitted` (mesmo dest). Seta o dest e avisa no stderr UMA vez
    por chamada, qualquer que seja a grafia aceita pelo argparse (inclusive abreviada) e mesmo repetido."""

    def __init__(self, option_strings, dest, **kw):
        kw.pop("nargs", None)
        kw.setdefault("default", False)
        super().__init__(option_strings, dest, nargs=0, **kw)

    def __call__(self, parser, namespace, values, option_string=None):
        setattr(namespace, self.dest, True)
        if not getattr(namespace, "_allow_outside_warned", False):
            setattr(namespace, "_allow_outside_warned", True)
            sys.stderr.write("aviso: --allow-outside está depreciado (alias); use --include-emitted\n")


def _subparser(sub, *names):
    """Subparser aninhado por nome (ex.: ("harness", "install")) ou None."""
    sp = sub.choices.get(names[0]) if sub is not None else None
    for n in names[1:]:
        if sp is None:
            return None
        nested = [a for a in sp._actions if isinstance(a, argparse._SubParsersAction)]
        sp = nested[0].choices.get(n) if nested else None
    return sp


def _add_replace_flags(sub):
    """Harness único (SWARM-DIR-2/4): `init` e `harness install` ganham --replace-harness (e o init, --allow-outside,
    porque a substituição escreve fora de .swarm/)."""
    for names in (("init",), ("harness", "install")):
        sp = _subparser(sub, *names)
        if sp is None:
            continue
        opts = set(o for a in sp._actions for o in a.option_strings)
        if "--replace-harness" not in opts:
            sp.add_argument("--replace-harness", action="store_true",
                            help="substitui OUTRO harness detectado no alvo (backup fiel em "
                                 "<pasta da fábrica>/copias/harness-anterior/; exige --include-emitted)")
        if "--include-emitted" not in opts:
            sp.add_argument("--include-emitted", action="store_true", dest="allow_outside",
                            help="autoriza escrita fora de .swarm/ (exigido por --replace-harness)")
        if "--allow-outside" not in opts:
            sp.add_argument("--allow-outside", action=DeprecatedAllowOutside, dest="allow_outside",
                            help=argparse.SUPPRESS)  # alias depreciado de --include-emitted (avisa no parser)


def _harness_gate(args):
    """Porteiro do harness único antes de `init`/`harness install` que ESCREVEM. → None (siga) ou exit code."""
    cmd = getattr(args, "command", None)
    if cmd == "init":
        if getattr(args, "check", False) or getattr(args, "check_repo", False):
            return None
        kind = "init"
    elif cmd == "harness" and getattr(args, "harness_cmd", None) == "install":
        if getattr(args, "dry_run", False):
            return None
        kind = "install"
    else:
        return None
    from harness import replace
    return replace.gate(args.target, replace=getattr(args, "replace_harness", False),
                        allow_outside=getattr(args, "allow_outside", False), cmd=kind)


def _legacy_gate(args):
    """U-4: alvo ainda no diretório legado (paths.LEGACY_STATE_DIR com run.json5, sem `.swarm/run.json5`): os
    comandos do harness só operam em `.swarm/` e criariam a pasta nova do nada (resíduo que bloqueia o upgrade).
    Recusa sem escrever (exit 3), apontando `cs.py upgrade`. `harness install` fica com o porteiro do harness único
    (_harness_gate, que já recusa o legado desta skill apontando o upgrade). → None (siga) ou exit code."""
    if getattr(args, "command", None) != "harness" or getattr(args, "harness_cmd", None) == "install":
        return None
    t = args.target
    if not os.path.isfile(os.path.join(t, paths.LEGACY_STATE_DIR, "run.json5")) \
            or os.path.isfile(os.path.join(t, paths.STATE_DIR, "run.json5")):
        return None
    sys.stderr.write("cs.py harness %s recusado (nada escrito): o alvo ainda está no diretório legado %s/ e o "
                     "harness só opera em %s/\nrode `cs.py upgrade` (plano) e `cs.py upgrade --apply` para migrar "
                     "%s/ → %s/\n" % (getattr(args, "harness_cmd", None) or "", paths.LEGACY_STATE_DIR,
                                       paths.STATE_DIR, paths.LEGACY_STATE_DIR, paths.STATE_DIR))
    return 3


def _upgrade_pendente(target):
    """True se o `cs.py upgrade --apply` deste alvo tem o que aplicar: versão do alvo (run.json5) atrás da skill, com
    ação no intervalo do catálogo — a condição em que o upgrade injeta o mover-para-fabrica (`upgrade.core._com_fabrica`
    só age quando há ações) e tira o rastro da `.swarm/`. Alvo sem run.json5 → False (o upgrade recusaria: não é alvo
    gerado). Erro ao ler (run ou catálogo ilegível, pacote upgrade ausente) → True (fail-closed: o upgrade explica)."""
    try:
        from upgrade import core as up
        from upgrade import version as V
        run = up.read_run(target)
        if run is None:
            return False
        from_v, _legacy = V.target_version(run)
        to_v = V.current_version()
        if V.parse(from_v) >= V.parse(to_v):
            return False
        return bool(up.consolidate(V.pending(V.load_catalog(), from_v, to_v)))
    except Exception:   # noqa: BLE001 — qualquer falha de leitura recusa (o `cs.py upgrade` mostra o erro real)
        return True


def _layout_gate(args):
    """Porteiro ÚNICO do layout antigo (D-85): alvo cuja .swarm/ está no layout anterior à 0.19.0 (ou com o diretório
    legado de cslib.paths) → QUALQUER subcomando, exceto `upgrade`, recusa ANTES de escrever (exit 3, nada escrito),
    citando o que é antigo e o `cs.py upgrade`. Roda antes de `_legacy_gate`/`_harness_gate` (o `--replace-harness`
    tomaria o `.swarm/knowledge/` antigo desta skill por harness alheio e o removeria; `init`/`scan` gravariam nas
    zonas cegos ao estado antigo). Detector: `cslib.zonas.achados_layout_antigo` (mapa `pastas`, mesma regra do
    upgrade). As checagens do `harness install` e do `emit` continuam (defesa em camadas). Única passagem: quando o
    único achado é RESÍDUO do diretório legado ao lado de uma .swarm/ já nas zonas (`zonas.residuo_legado`), o
    `harness selftest` roda — a sonda "harness único" dele é quem acusa esse resíduo (FALHA, exit 1).

    Rastro da fábrica (D-103, review r12 da iter35): alvo 0.19.x/0.20.0 cuja .swarm/ ainda guarda o rastro
    (`zonas.achados_rastro_fabrica`: regeneracao/, trabalho/temporario, trabalho/copias, fonte/, docs/, LEIA-ME.md,
    sanitize.json5 — a regra do `upgrade.core._tem_rastro`) e com upgrade pendente (`_upgrade_pendente`) → a mesma
    recusa, exceto `upgrade`: o comando gravaria o rastro novo na pasta da fábrica (lendo uma fábrica vazia) e o
    upgrade pararia no conflito com o antigo. Alvo novo, já atualizado ou podado (sem rastro) passa. Alvo na versão da
    skill com rastro passa (o upgrade não teria o que aplicar, e a recusa seria um beco sem saída). Única isenção de
    leitura: `harness validate`, que só lê o estado (trabalho/, projeto/ — nada da fábrica) e é o que o próprio
    `cs.py upgrade --apply` roda no alvo real ANTES de mover o rastro (pré-condição do state-format). O resto segue a
    D-85: a CLI não tem `version`, e `stage status`/`--check`/`selftest` leriam a fábrica vazia ou gravariam. → None/3."""
    cmd = getattr(args, "command", None)
    if not cmd or cmd == "upgrade":
        return None
    from cslib import zonas
    sub = getattr(args, "harness_cmd", None) if cmd == "harness" else None
    rotulo = "cs.py " + cmd + (" " + sub if isinstance(sub, str) and sub else "")
    achados = zonas.achados_layout_antigo(args.target)
    if achados and not (sub == "selftest" and achados == [zonas.residuo_legado(args.target)]):
        sys.stderr.write(zonas.mensagem_layout_antigo(rotulo, achados, args.target) + "\n")
        return 3
    # (só RESÍDUO do legado ao lado das zonas no selftest: a sonda "harness único" existe para acusá-lo; o rastro
    # da fábrica abaixo vale do mesmo jeito)
    if sub == "validate":
        return None   # só lê o estado; o upgrade o roda no alvo real antes do mover-para-fabrica
    rastro = zonas.achados_rastro_fabrica(args.target)
    if rastro and _upgrade_pendente(args.target):
        sys.stderr.write(zonas.mensagem_rastro_fabrica(rotulo, rastro, args.target) + "\n")
        return 3
    return None


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None) or not hasattr(args, "func"):
        parser.print_help(sys.stderr)
        return 2
    try:
        args.target = paths.resolve_target(args.target)
        rc = _layout_gate(args)
        if rc is None:
            rc = _legacy_gate(args)
        if rc is None:
            rc = _harness_gate(args)
        if rc is not None:
            return rc
        return int(args.func(args) or 0)
    except CsError as exc:
        sys.stderr.write(exc.render() + "\n")
        return exc.code
    except KeyboardInterrupt:
        sys.stderr.write("interrompido\n")
        return 130


if __name__ == "__main__":
    sys.exit(main())
