"""`cs.py upgrade [--apply [--include-emitted]]` — atualiza o MECANISMO de um alvo já gerado para a versão da skill.

Sem flags = PLANO (não escreve nada): versão do alvo × da skill, migrações no intervalo, o que muda, o que é
preservado e o que fica fora de .swarm/. `--apply`: backup na pasta da fábrica, fora do alvo
(fabrica:copias/upgrade-<de>-<para>/), roda só as ações necessárias, verifica (harness selftest, harness validate
--strict --allow-empty, emit validate) e, se algo falhar, restaura o backup e sai com 1. Sucesso grava skill_version
e upgrade_history no run.json5.
Alvo no diretório legado (.specialists/): a migração rename-dir o move para .swarm/ antes das demais ações.
Roster que declara ao mesmo tempo `reviewer` e `revisor`: recusa já no plano e no --apply (exit 3, nada escrito).
Exit: 0 ok/nada a fazer · 1 falhou e restaurou · 2 entrada inválida · 3 recusado sem escrever (fora/conflito).
"""

import argparse
import sys

from . import core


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


def handler(args):
    if args.apply and args.dry_run:
        sys.stderr.write("erro: --dry-run e --apply se excluem (o --dry-run só mostra o plano)\n")
        return 2
    if args.apply:
        return core.apply(args.target, allow_outside=args.allow_outside)
    if args.allow_outside:
        sys.stderr.write("aviso: --include-emitted só vale com --apply; mostrando o plano\n")
    plan = core.build_plan(args.target)
    sys.stdout.write(core.render_plan(plan) + "\n")
    if plan.get("recusa") and plan["conflict"]:
        sys.stderr.write("upgrade recusado (nada escrito): %s\n" % plan["conflict"].splitlines()[0])
        return 3
    return 0


def register(subparsers):
    p = subparsers.add_parser("upgrade", help="atualiza o mecanismo de um alvo gerado (plano; --apply aplica)",
                              description=__doc__)
    p.add_argument("--apply", action="store_true",
                   help="aplica: backup → ações das migrações → verificação → restauração em falha")
    p.add_argument("--dry-run", action="store_true", dest="dry_run",
                   help="só mostra o plano (é o padrão sem --apply); nada é escrito")
    p.add_argument("--allow-outside", action=DeprecatedAllowOutside, dest="allow_outside", help=argparse.SUPPRESS)  # alias depreciado
    p.add_argument("--include-emitted", action="store_true", dest="allow_outside",
                   help="permite escrever fora de .swarm/ (.claude/, AGENTS.md, Makefile...); "
                        "mostre o plano ao usuário antes")
    p.set_defaults(func=handler)
    return p
