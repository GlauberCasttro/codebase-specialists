"""iter31 (CA-08) — a documentação do produto cita só os nomes NOVOS (português) e a referência da CLI é gerada.

Cobre SKILL.md, MODO-DE-USO.md, docs/NN-*.md, docs/README.md, docs/fases/, references/*.md e references/*.json5 (menos
o histórico). Não cita comando, subcomando, flag ou skill antiga. O inglês antigo continua aceito pelo motor, mas só
a ajuda e a documentação mostram o português (D-65/D-73/D-74). Exceções: seção cujo título fala de migração/legado/
antigo, e a linha com o marcador `nome-antigo` (explica a troca). Rodar: python3 -m unittest discover -s tests
"""
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(os.path.dirname(HERE))
SKILL = os.path.dirname(SCRIPTS)
ENG = os.path.join(SCRIPTS, "harness", "engine")
for _p in (SCRIPTS, ENG):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import nomes  # noqa: E402

# histórico/interno (não se reescreve) e o que mostra a troca de nomes de propósito
HISTORICO = ("plano da rodada", "plano da rodada seguinte", "docs/desenho do modo autônomo",
             "registro interno de pendências", "docs/registro de decisões de produto", "registro interno de defeitos",
             "references/premissas.json5",
             "docs/09-upgrade.md", "references/migrations.json5", "docs/exemplos/walkthrough-py-billing.md")
# documentos históricos numerados, reconhecidos pelo prefixo (sem escrever o nome do arquivo)
HISTORICO_PREFIXOS = ("docs/12-",)
SECAO_OK = re.compile(r"migra|legad|antig", re.I)
BIN_RX = re.compile(r"(?<![\w-])(cs-(?:state|mem|session|route|auto|precommit|estado|memoria|sessao|rota|autonomo|"
                    r"pre-commit))(?![\w-])")
CORTE = re.compile(r"`|\)|\s[—·]\s|\s->\s|\s→\s|;|,\s|\.\s|\.$")
FLAGS_PROIBIDAS_EXTRA = {"--budget", "--stories", "--assume", "--readonly", "--why"}


def arquivos():
    out = []
    for rel in ("SKILL.md", "MODO-DE-USO.md", "README.md"):
        if os.path.isfile(os.path.join(SKILL, rel)) and rel != "README.md":
            out.append(rel)
    for base in ("docs", "references"):
        for dp, _dn, fns in os.walk(os.path.join(SKILL, base)):
            for fn in sorted(fns):
                rel = os.path.relpath(os.path.join(dp, fn), SKILL).replace(os.sep, "/")
                if rel.endswith((".md", ".json5")) and rel not in HISTORICO and not rel.startswith(HISTORICO_PREFIXOS) and "/tests/" not in rel:
                    out.append(rel)
    return sorted(set(out))


def linhas(rel):
    """[(n, linha, em_secao_ok)]; títulos fora de bloco ``` abrem/fecham seção."""
    with open(os.path.join(SKILL, rel), encoding="utf-8") as fh:
        texto = fh.read()
    out, pilha, cerca = [], [], False
    for n, linha in enumerate(texto.splitlines(), 1):
        if linha.lstrip().startswith("```"):
            cerca = not cerca
        m = None if cerca else re.match(r"^(#{1,6})\s+(.*)$", linha)
        if m:
            nivel = len(m.group(1))
            pilha = [(l, t) for l, t in pilha if l < nivel] + [(nivel, m.group(2))]
        out.append((n, linha, any(SECAO_OK.search(t) for _, t in pilha)))
    return out


def en_only(mapa):
    """nomes antigos (en) que mudam de forma no português."""
    return {en for en, pt in mapa.items() if en != pt}


def problemas_de_comando(binario_txt, resto):
    """subcomando/flag em inglês logo depois do binário (a parte que o motor ainda aceita, mas não se mostra)."""
    b = nomes.binario_en(binario_txt)
    if b is None:
        return []
    cut = CORTE.search(resto)
    seg = resto[:cut.start()] if cut else resto
    tabela = nomes.tabela()
    subs = en_only(tabela["subcomandos"].get(b) or {})
    flags = en_only(tabela["flags"]) | FLAGS_PROIBIDAS_EXTRA
    probs, primeiro = [], True
    for tok in seg.split():
        if tok.startswith("--"):
            n = tok.split("=", 1)[0].rstrip(".,:)")
            if n in flags:
                probs.append("flag antiga %s" % n)
        elif primeiro and re.match(r"^[a-z][a-z-]*$", tok):
            if tok in subs:
                probs.append("subcomando antigo %s" % tok)
            primeiro = False
        elif not tok.startswith(("<", "{", "[", "$", "'", '"')):
            primeiro = False
    return probs


class DocsSoNomesNovos(unittest.TestCase):
    def test_lista_de_arquivos_nao_e_vazia(self):
        fs = arquivos()
        self.assertIn("SKILL.md", fs)
        self.assertIn("references/harness.md", fs)
        self.assertGreater(len(fs), 15, fs)
        for h in HISTORICO:
            self.assertNotIn(h, fs)
        for f in fs:
            self.assertFalse(f.startswith(HISTORICO_PREFIXOS), f)

    def test_nenhum_binario_subcomando_ou_flag_antigo(self):
        antigos = set(nomes.antigos("binarios"))
        probs = []
        for rel in arquivos():
            for n, linha, ok in linhas(rel):
                if ok or "nome-antigo" in linha:
                    continue
                for m in BIN_RX.finditer(linha):
                    if m.group(1) in antigos:
                        probs.append("%s:%d: binário antigo %s" % (rel, n, m.group(1)))
                    for p in problemas_de_comando(m.group(1), linha[m.end():]):
                        probs.append("%s:%d: %s em `%s`" % (rel, n, p, linha.strip()[:100]))
        self.assertEqual(probs, [], "documentação com nome antigo:\n  " + "\n  ".join(probs[:60]))

    def test_nenhuma_skill_atalho_ou_arquivo_antigo(self):
        skills = [s for s in nomes.antigos("skills") if s not in ("move", "board", "correct")]
        skills += list(nomes.tabela().get("skills_removidas") or [])
        rx = re.compile(r"(?<![\w/.-])/(%s)(?![\w-])" % "|".join(re.escape(s) for s in skills))
        arqs = [a for a in nomes.antigos("arquivos")] + ["cs-guard.sh"]
        probs = []
        for rel in arquivos():
            for n, linha, ok in linhas(rel):
                if ok or "nome-antigo" in linha:
                    continue
                for m in rx.finditer(linha):
                    probs.append("%s:%d: skill antiga %s" % (rel, n, m.group(0)))
                for a in arqs:
                    if a in linha:
                        probs.append("%s:%d: arquivo antigo %s" % (rel, n, a))
                if re.search(r"<n>-playbooks|\.claude/agents/reviewer\.md", linha):
                    probs.append("%s:%d: nome antigo de skill/agente" % (rel, n))
        self.assertEqual(probs, [], "documentação com skill/arquivo antigo:\n  " + "\n  ".join(probs[:60]))

    def test_detector_pega_o_antigo_e_aceita_o_novo(self):
        """controle: o detector não é vácuo."""
        self.assertTrue(problemas_de_comando("cs-state", " next --reason x"))
        self.assertTrue(problemas_de_comando("cs-estado", " proximo --reason x"))
        self.assertEqual(problemas_de_comando("cs-estado", " criar historia --titulo x --motivo y"), [])
        self.assertEqual(problemas_de_comando("cs-memoria", " buscar --porque z"), [])


class ReferenciaGerada(unittest.TestCase):
    def test_referencia_da_cli_em_dia_com_o_help_real(self):
        if sys.version_info < (3, 10):
            self.skipTest("a região é gerada com Python >= 3.10 (o argparse do 3.9 quebra usage/opções de outro jeito)")
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "doctests", "gerar_referencia_cli.py"), "--check"],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(p.returncode, 0, (p.stdout + p.stderr).decode("utf-8", "replace")[-800:])

    def test_referencia_tem_secao_do_cs_autonomo_e_marcadores(self):
        with open(os.path.join(SKILL, "docs", "06-referencia-cli.md"), encoding="utf-8") as fh:
            t = fh.read()
        self.assertIn("<!-- cli:inicio -->", t)
        self.assertIn("<!-- cli:fim -->", t)
        self.assertRegex(t, r"(?m)^## .*cs-autonomo")

    def test_guia_de_skills_em_dia(self):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "cs.py"), "skills-guide", "--check"],
                           env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        self.assertEqual(p.returncode, 0, (p.stdout + p.stderr).decode("utf-8", "replace")[-800:])


if __name__ == "__main__":
    unittest.main()
