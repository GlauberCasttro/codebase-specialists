"""`cs.py report [--check]` — relatório final (approve.1) montado do DISCO, nunca da conversa.

Ordem: decisão (GO | GO (simulado) | NO-GO | pendente) em uma linha; pulos (caminho --fast); tabela do time
(placar da sonda, status, modo fechado como SINAL); garantia por plataforma (hook × instructions); lacunas
declaradas (gap.*); gates vermelhos. Grava `fabrica:regeneracao/report.md` com o sha do acceptance que descreveu —
`report --check` (check de approve.1) falha se o acceptance mudou depois.
"""
import os
import re

from facts import store

MARK = "<!-- cs-report acceptance=%s -->"
MARK_RE = re.compile(r"<!-- cs-report acceptance=([0-9a-f]+|none) -->")
ENF_TEXT = {"hook": "hook: bloqueia ANTES da escrita/despacho (guards cs-guarda.sh); programa arbitrário só é pego "
                    "depois (verify)",
            "instructions": "instruções + estado por CLI; nada impede a escrita na hora — `cs-estado verificar` e o "
                            "pre-commit (`cs-pre-commit`) detectam e reprovam DEPOIS"}


def report_path(target):
    return store.sp(target, "report.md")


def _decision_line(acc, run):
    if acc is None:
        return "Decisão: pendente — `cs.py verify` ainda não rodou"
    gates = acc.get("decision")
    if acc.get("approval_decision"):
        sim = " (simulado)" if acc.get("approval") == "simulated" else ""
        line = "Decisão: %s%s — gates %s; decidido por %s em %s" % (
            acc["approval_decision"], sim, gates, acc.get("approval_by"), acc.get("approval_at"))
        if sim:
            line += " (sem humano: aprovação SIMULADA, não vale como aceite do dono)"
        return line
    return "Decisão: pendente do founder — gates %s (`cs.py approve --by <nome> --decision GO|NO-GO`)" % gates


VEREDITO_MARK = "<!-- cs-veredito -->"


def veredito_path(target):
    """Veredito curto (registro novo; não muda approvals/acceptance): `.swarm/projeto/aprovacoes/veredito.md`."""
    return store.sp(target, "projeto", "aprovacoes", "veredito.md")


def _dia(ts):
    t = str(ts or "")
    return t[:10] if re.match(r"\d{4}-\d{2}-\d{2}", t) else "-"


def _dia_epoch(ts):
    """Data (UTC) de um carimbo epoch (`probes/issued.json5`) → AAAA-MM-DD | "-"."""
    import time
    try:
        return time.strftime("%Y-%m-%d", time.gmtime(float(ts)))
    except (TypeError, ValueError, OverflowError, OSError):
        return "-"


def veredito_text(target):
    """Uma linha por agente: emissão das sondas, exame (sonda) nota/status/data e painel veredito/objeções/data,
    lidos do rastro na pasta da fábrica. Sem caminho absoluto (o arquivo é versionado no alvo) e sem a data do dia
    (mesmo rastro ⇒ mesmos bytes)."""
    team = store.read5(store.sp(target, "team.json5"), required=False, default=None) or {}
    rep = store.read5(store.sp(target, "probes", "report.json5"), required=False, default=None) or {}
    cyc = store.read5(store.sp(target, "probes", "cycles.json5"), required=False, default=None) or {}
    iss = store.read5(store.sp(target, "probes", "issued.json5"), required=False, default=None) or {}
    agg = rep.get("agents") or {}
    # sem a data do dia no cabeçalho: mesmo rastro ⇒ mesmos bytes (sem reescrita nem reatestado diário)
    lines = [VEREDITO_MARK, "# Veredito curto — exame (sonda) e painel", "",
             "Registro gerado pela máquina (`cs.py report`/`cs.py verify`), não aprovação humana: a decisão GO/NO-GO "
             "do dono fica em `approvals.jsonl` (`cs.py approve`).",
             "Fonte: rastro da pasta da fábrica (fora do alvo); as datas são as do rastro de cada agente (emissão "
             "das sondas, exame, painel).",
             "",
             "| agente | sondas: emitidas | exame (sonda): nota | exame: status | exame: data | painel: veredito "
             "| painel: objeções confirmadas | painel: data |", "|---|---|---|---|---|---|---|---|"]
    for a in team.get("agents") or []:
        name = a.get("name")
        r = agg.get(name) or {}
        cl = [c for c in (cyc.get(name) or []) if isinstance(c, dict)]
        last = cl[-1] if cl else {}
        pj = store.read5(store.sp(target, "panel", "%s.json5" % name), required=False, default=None) or {}
        conf = pj.get("confirmed")
        n_conf = sum(len(v) for v in conf.values() if isinstance(v, list)) if isinstance(conf, dict) else None
        dec = r.get("status") or r.get("decision") or "não examinado"
        emitidas = _dia_epoch(iss.get(name)) if isinstance(iss, dict) else "-"
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            name, emitidas, _fmt(r.get("score_territory")), dec, _dia(last.get("examined_at") or last.get("at")),
            pj.get("verdict") or "sem painel", _fmt(n_conf), _dia(pj.get("at"))))
    return "\n".join(lines) + "\n"


def write_veredito(target, fabrica_antes=None):
    """Grava o veredito curto e o atesta (pre-commit protege aprovacoes/). Sem RASTRO do exame na pasta da fábrica
    (outra máquina, ou pasta criada vazia por outro comando — `gates.fabrica_presente`) não há o que ler: não grava,
    não sobrescreve nem apaga o veredito existente → None. → caminho gravado | None."""
    from verify import gates
    if fabrica_antes is None:
        fabrica_antes = gates.fabrica_presente(target)
    if not fabrica_antes:
        return None
    text = veredito_text(target)
    p = veredito_path(target)
    full, tmp = _trava(target, p)  # CA-07: ANTES de ler, criar pasta ou gravar; recusa = CsError, sem atestado
    if os.path.isfile(full):
        with open(full, "r", encoding="utf-8") as fh:
            if fh.read() == text:
                return p
    _grava(full, tmp, text)
    gates._avisa_atestado(gates.attest_aprovacoes(target, "cs.py report", approvals=False, paths=(p,)))
    return p


def _trava(target, p):
    """CA-07: trava de escrita (`paths.ensure_inside_specialists`) no destino e no `.tmp` do write-then-rename: só
    `<alvo>/.swarm/**` e a pasta da fábrica DESTE alvo; symlink (no arquivo ou num pai), `..` e outro alvo recusam
    com `CsError` (exit != 0 pelo cs.py). → (caminho do destino, caminho do .tmp), ambos com o pai resolvido."""
    from cslib import paths
    return paths.ensure_inside_specialists(target, p), paths.ensure_inside_specialists(target, p + ".tmp")


def _grava(full, tmp, text):
    """Write-then-rename nos caminhos que a trava devolveu (`_trava`)."""
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, full)


def _fmt(x):
    return "-" if x is None else str(x)


def build(target):
    from stage import engine
    from verify.gates import acceptance_sha
    acc = store.read5(store.sp(target, "acceptance.json5"), required=False, default=None)
    run = store.read5(store.sp(target, "run.json5"), required=False, default=None) or {}
    team = store.read5(store.sp(target, "team.json5"), required=False, default=None) or {}
    rep = store.read5(store.sp(target, "probes", "report.json5"), required=False, default=None) or {}
    lines = [MARK % (acceptance_sha(acc) if acc else "none"), "# Relatório codebase-specialists", "",
             _decision_line(acc, run), ""]
    skips = engine.skipped(run)
    if skips:
        lines += ["Modo: --fast (padrão: sem mesa redonda e/ou sem refino; %d sub-etapa(s) pulada(s))" % len(skips),
                  ""]
    else:
        lines += ["Modo: --full (execução certificada completa: mesa redonda e refino rodaram)", ""]
    if skips:
        lines += ["## Pulos (caminho --fast)", "",
                  "Modo --fast: sem mesa redonda e/ou com sondas reduzidas — time NÃO certificado como especialista.",
                  ""]
        lines += ["- `%s` (%s): %s" % (s["id"], s["stage"], s["reason"]) for s in skips] + [""]
    lines += ["## Time", "", "| agente | kind | território | território (sonda) | cross | alucinações | delta | status "
              "| modo fechado (sinal) |", "|---|---|---|---|---|---|---|---|---|"]
    agg = rep.get("agents") or {}
    for a in team.get("agents") or []:
        r = agg.get(a.get("name")) or {}
        cm = r.get("closed_mode") or {}
        closed = "%s / %s aluc." % (_fmt(cm.get("score")), _fmt(cm.get("hallucinations"))) if cm else "-"
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            a.get("name"), a.get("kind"), ", ".join("`%s`" % g for g in a.get("territory") or []) or "sem escrita",
            _fmt(r.get("score_territory")) + (" (baseline_saturated)" if r.get("baseline_saturated") else ""),
            _fmt(r.get("score_cross")), _fmt(r.get("hallucinations")),
            _fmt(r.get("delta")), r.get("status") or r.get("decision") or "não examinado", closed))
    if any((r or {}).get("closed_mode") for r in agg.values()):
        lines += ["", "Modo fechado = só o cartão, sem o repositório: o cartão é MAPA (aponta onde está), não "
                      "memória. Score baixo ali é esperado e NÃO entra no G4."]
    if any((r or {}).get("baseline_saturated") for r in agg.values()):
        lines += ["", "baseline_saturated: o baseline sem cartão acertou todas as sondas daquele escopo — não medido "
                      "≠ reprovado; vale o score sem filtro."]
    allowed = ((rep.get("final") or {}).get("allowed")) or None
    if allowed:
        lines += ["", "Não-especialistas aceitos: %s — motivo: %s (com nao-especialista a decisão é NO-GO)" % (
            ", ".join(allowed.get("agents") or []), allowed.get("reason"))]
    enf = (acc or {}).get("enforcement") or {}
    lines += ["", "## Garantia por plataforma", "", "| plataforma | enforcement | o que garante |", "|---|---|---|"]
    for p, mode in sorted(enf.items()):
        lines.append("| %s | %s | %s |" % (p, mode, ENF_TEXT.get(mode, mode)))
    if not enf:
        lines.append("| - | - | rode `cs.py verify` |")
    gaps = [f for fid, f in sorted(store.load_all_facts(target).items()) if fid.startswith("gap.")]
    lines += ["", "## Lacunas declaradas (o dono não soube responder)", ""]
    lines += ["- %s" % ((f.get("data") or {}).get("question") or f.get("claim")) for f in gaps] or ["- nenhuma"]
    red = [g for g in (acc or {}).get("gates") or [] if not g.get("passed")]
    if red:
        lines += ["", "## Gates vermelhos", ""] + ["- %s %s — %s" % (g["id"], g["name"], g["evidence"][:200])
                                                  for g in red]
    lines += ["", "## Como usar", "",
              "`.swarm/motor/comandos/cs-estado proximo` · `.swarm/motor/comandos/cs-memoria buscar \"<assunto>\"` · "
              "`.swarm/motor/comandos/cs-sessao salvar|carregar`", ""]
    return "\n".join(lines)


def write(target):
    from verify import gates
    fab_antes = gates.fabrica_presente(target)  # o rastro do exame, não a pasta (gravar o report.md a cria vazia)
    text = build(target)
    full, tmp = _trava(target, report_path(target))  # CA-07: a recusa vem antes de qualquer escrita
    if fab_antes:
        _trava(target, veredito_path(target))  # o veredito também: recusado ⇒ nem o report.md é gravado
    _grava(full, tmp, text)
    write_veredito(target, fab_antes)
    return text


def check(target):
    """approve.1 (efeito): relatório gerado sobre o acceptance ATUAL (sem contar o registro da aprovação)."""
    from verify.gates import acceptance_sha
    p = report_path(target)
    if not os.path.isfile(p):
        return False, "report.md ausente (rode `cs.py report`)"
    with open(p, "r", encoding="utf-8") as fh:
        m = MARK_RE.search(fh.readline())
    acc = store.read5(store.sp(target, "acceptance.json5"), required=False, default=None)
    want = acceptance_sha(acc) if acc else "none"
    if not m or m.group(1) != want:
        return False, "report.md descreve outro acceptance (verify rodou depois): rode `cs.py report`"
    return True, "report.md sobre o acceptance atual"
