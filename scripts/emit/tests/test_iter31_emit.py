"""iter31 (CA-01, CA-02, CA-06; D-65..D-70): o emissor gera as skills em português, sem as 5 humanas (B-100), com o comando
de terminal dos atos humanos, links por plataforma e templates com o nome novo. Controles anti-vácuo em cada grupo."""
import os
import re
import shutil
import sys
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import fixture  # noqa: E402
from emit import platforms as P  # noqa: E402
from test_emit import run  # noqa: E402

SKILL = Path(HERE).parents[2]
FOUR = ("quadro-de-trabalho", "criar-epico", "criar-sprint", "criar-feature", "criar-historia", "criar-tarefa",
        "fechar-epico", "fechar-feature", "fechar-sprint", "fechar-historia", "fechar-tarefa", "mover-item-do-quadro",
        "reabrir-item", "pausar-feature", "status-feature-autonoma", "planejar-feature-autonoma",
        "avancar-feature-autonoma", "relatorio-feature-autonoma")
CLAUDE_ONLY = ("salvar-sessao", "carregar-sessao", "registrar-licao", "planejar-sprint", "iniciar-feature-autonoma")
ATOS = ("aprovar", "emendar", "resolver", "parar", "abortar")
OLD = ("save-session", "load-session", "correct", "plan-sprint", "feature-autonoma", "board", "new-epic", "new-sprint",
       "new-feature", "new-story", "new-task", "close-epic", "close-feature", "close-sprint", "close-story",
       "close-task", "move", "reopen", "park", "auto-status", "auto-plan", "auto-tick", "auto-report", "auto-approve",
       "auto-amend", "auto-resolve", "auto-stop", "auto-abort")
DIRS = {"claude-code": ".claude/skills", "cursor": ".cursor/skills", "copilot": ".github/skills",
        "codex": ".agents/skills"}


class Emitido(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()
        cls.addClassCleanup(shutil.rmtree, cls.root, True)
        code, out, err = run("--target", cls.root, "--platforms", "claude-code,cursor,copilot,codex", "--allow-outside")
        assert code == 0, out + err

    def skills(self, plat):
        d = Path(self.root) / DIRS[plat]
        return {p.name: p / "SKILL.md" for p in sorted(d.iterdir()) if (p / "SKILL.md").is_file()}


class TestNomesDasSkills(Emitido):
    def test_claude_tem_as_23_do_mapa_mais_roteiros_do_agente(self):
        got = set(self.skills("claude-code"))
        self.assertEqual(got, set(CLAUDE_ONLY) | set(FOUR) | {"seguir-roteiros-do-dev-billing"})

    def test_outras_plataformas_tem_as_18(self):
        for plat in ("cursor", "copilot", "codex"):
            self.assertEqual(set(self.skills(plat)), set(FOUR), plat)

    def test_nenhuma_skill_antiga_nem_humana(self):
        for plat in DIRS:
            for n in self.skills(plat):
                self.assertNotIn(n, OLD, plat)
                self.assertFalse(n.endswith("-playbooks"), plat)
                self.assertNotRegex(n, r"(^|-)(aprovar|emendar|resolver|parar|abortar)(-|$)")

    def test_name_igual_a_pasta(self):
        for plat in DIRS:
            for n, p in self.skills(plat).items():
                self.assertRegex(p.read_text(encoding="utf-8"), r"(?m)^name: %s$" % re.escape(n))

    def test_tuplas_e_templates_andam_juntos(self):
        tpl = SKILL / "assets" / "templates"
        for name in P.STATE_SKILL_NAMES:
            self.assertTrue((tpl / "state" / ("%s.md" % name)).is_file(), name)
        for _n, tp, _d, _e in P.SESSION_SKILLS:
            self.assertTrue((tpl / tp).is_file(), tp)
        for _n, _k, _l, tp, _d, _e in P.COMMAND_SKILLS:
            self.assertTrue((tpl / tp).is_file(), tp)
        for old in ("auto-approve", "auto-amend", "auto-resolve", "auto-stop", "auto-abort", "board", "orchestrator"):
            self.assertFalse((tpl / "state" / ("%s.md" % old)).exists() or (tpl / ("%s.md" % old)).exists(), old)
        self.assertTrue((tpl / "orquestrador.md").is_file())
        self.assertTrue((tpl / "seguir-roteiros.md").is_file())

    def test_kernel_com_nome_novo(self):
        root = Path(self.root)
        self.assertTrue((root / ".claude" / "orquestrador.md").is_file())
        self.assertTrue((root / ".cursor" / "rules" / "cs-orquestrador.mdc").is_file())
        self.assertFalse((root / ".claude" / "orchestrator.md").exists())
        self.assertIn("Orquestrador", (root / ".claude" / "orquestrador.md").read_text(encoding="utf-8"))


class TestAtoHumanoSoNoTerminal(Emitido):
    def test_allowed_tools_sem_ato_humano(self):
        rx = re.compile(r"cs-(autonomo|auto)\S*\s+(%s|approve|amend|resolve|stop|abort|senha|conferir)(?![\w-])"
                        % "|".join(ATOS))
        for plat in DIRS:
            for n, p in self.skills(plat).items():
                front = p.read_text(encoding="utf-8").split("---", 2)[1]
                m = rx.search(front)
                self.assertIsNone(m, "%s/%s: %s" % (plat, n, m and m.group(0)))

    def test_status_e_iniciar_mostram_o_comando_de_terminal(self):
        alvos = [("claude-code", "iniciar-feature-autonoma")] + [(p, "status-feature-autonoma") for p in DIRS]
        for plat, n in alvos:
            txt = self.skills(plat)[n].read_text(encoding="utf-8")
            self.assertIn("terminal", txt.lower(), "%s/%s" % (plat, n))
            for ato in ATOS:
                self.assertRegex(txt, r"cs-autonomo\s+%s(?![\w-])" % ato, "%s/%s %s" % (plat, n, ato))

    def test_controle_consultas_do_mandato_seguem_liberadas(self):
        front = self.skills("claude-code")["status-feature-autonoma"].read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn("cs-autonomo status", front)
        front = self.skills("claude-code")["avancar-feature-autonoma"].read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn("cs-autonomo avancar", front)


class TestLinksPorPlataforma(Emitido):
    def test_links_so_para_skill_da_mesma_plataforma(self):
        for plat in ("cursor", "copilot", "codex"):
            nomes = set(self.skills(plat))
            for n, p in self.skills(plat).items():
                for m in re.finditer(r"`[/$]([a-z][a-z0-9*-]*)", p.read_text(encoding="utf-8")):
                    self.assertIn(m.group(1), nomes, "%s/%s: %s" % (plat, n, m.group(0)))

    def test_codex_usa_cifrao_e_demais_usam_barra(self):
        txt = self.skills("codex")["avancar-feature-autonoma"].read_text(encoding="utf-8")
        self.assertIn("`$planejar-feature-autonoma`", txt)
        self.assertNotIn("`/planejar-feature-autonoma`", txt)
        for plat in ("claude-code", "cursor", "copilot"):
            t = self.skills(plat)["avancar-feature-autonoma"].read_text(encoding="utf-8")
            self.assertIn("`/planejar-feature-autonoma`", t, plat)

    def test_quadro_lista_skills_sem_curinga(self):
        for plat in DIRS:
            txt = self.skills(plat)["quadro-de-trabalho"].read_text(encoding="utf-8")
            self.assertNotIn("*`", txt)
            self.assertIn("`/criar-epico`" if plat != "codex" else "`$criar-epico`", txt)


class TestTextosEmPortugues(Emitido):
    BIN_OLD = re.compile(r"(?<![\w.-])(cs-state|cs-mem|cs-session|cs-route|cs-auto|cs-precommit)(?![\w-])")

    def textos(self):
        root = Path(self.root)
        for p in root.rglob("*"):
            if p.is_file() and ".git" not in p.parts and ".swarm" not in p.parts and p.suffix in (".md", ".mdc", ".toml"):
                yield p.relative_to(root), p.read_text(encoding="utf-8")

    def test_so_comandos_novos_nos_textos_emitidos(self):
        n = 0
        for rel, txt in self.textos():
            n += 1
            self.assertIsNone(self.BIN_OLD.search(txt), "%s: comando antigo" % rel)
            self.assertNotRegex(txt, r"cs-estado\s+(new|board|next|close|plan)(?![\w-])", str(rel))
        self.assertGreater(n, 20)

    def test_nenhum_subcomando_antigo_de_binario_algum(self):
        """Todo subcomando antigo (en) da tabela única, de qualquer binário, depois do binário ou entre crases."""
        regras = _subcomandos_antigos()
        self.assertGreater(len(regras), 50)  # anti-vácuo: a tabela foi lida
        achados = []
        for rel, txt in self.textos():
            limpo = txt
            for falso in FALSOS_POSITIVOS:
                limpo = limpo.replace(falso, "")
            for rx in regras:
                for m in rx.finditer(limpo):
                    achados.append("%s: %s" % (rel, m.group(0)))
        self.assertEqual(achados, [], "\n".join(achados))

    def test_controle_a_trava_pega_o_antigo(self):
        regras = _subcomandos_antigos()
        for amostra in ("`.swarm/bin/cs-estado close <id>`", "resolvendo em `find` e", "`cs-memoria correct --agent`",
                        "`cs-autonomo planejar add-node`", "`new story --tipo US`", "PASS e `accept`:"):
            self.assertTrue(any(rx.search(amostra) for rx in regras), amostra)
        for falso in FALSOS_POSITIVOS:
            self.assertTrue(any(rx.search(falso) for rx in regras), falso)  # a exceção é real, não vácuo
        for ok in ("`cs-estado fechar <id>`", "`cs-estado status`", "`cs-sessao salvar`", "`buscar`"):
            self.assertFalse(any(rx.search(ok) for rx in regras), ok)

    def test_cs_memoria_sem_flag_antiga(self):
        """Flag en traduzida na tabela única (seção `flags`) dentro de um comando cs-memoria emitido (até a crase)."""
        rx_flag, rx_cmd = _flags_antigas_rx(), _CMD_MEMORIA
        cmds, achados = 0, []
        for rel, txt in self.textos():
            for m in rx_cmd.finditer(txt):
                cmds += 1
                for f in rx_flag.finditer(m.group(0)):
                    achados.append("%s: %s" % (rel, f.group(0)))
        self.assertGreater(cmds, 5)  # anti-vácuo: há comandos cs-memoria nos textos emitidos
        self.assertEqual(achados, [], "\n".join(achados))

    def test_controle_flag_antiga_do_cs_memoria(self):
        rx_flag = _flags_antigas_rx()
        for amostra in ('`.swarm/bin/cs-memoria registrar-licao --agent X\n  --errado "a" --why "b"`',
                        '`cs-memoria buscar "x" --paths "src/**"`', '`cs-memoria adicionar --text "t" --kind fact`'):
            cmd = _CMD_MEMORIA.search(amostra)
            self.assertIsNotNone(cmd, amostra)
            self.assertTrue(rx_flag.search(cmd.group(0)), amostra)
        for ok in ('`cs-memoria buscar "x" --caminhos "a" --kind term`',
                   '`cs-memoria registrar-licao --agent X --fault agent --supersedes L-1 --porque "b" --check c`'):
            self.assertIsNone(rx_flag.search(_CMD_MEMORIA.search(ok).group(0)), ok)

    def test_nenhum_comando_com_flag_antiga(self):
        """CA-06 (todo binário da tabela única, nome novo ou antigo): num comando emitido entre crases — o que cita um
        binário ou começa por um subcomando dele —, nenhuma flag en que a seção `flags` da tabela traduz."""
        rx_flag, eh_cmd = _flags_antigas_rx(), _comando_rx()
        cmds, achados = 0, []
        for rel, txt in self.textos():
            for m in _CRASES.finditer(txt):
                if not eh_cmd.search(m.group(1)):
                    continue
                cmds += 1
                for f in rx_flag.finditer(m.group(1)):
                    achados.append("%s: %s em `%s`" % (rel, f.group(0), " ".join(m.group(1).split())[:80]))
        self.assertGreater(cmds, 50)  # anti-vácuo: há comandos nos textos emitidos
        self.assertEqual(achados, [], "\n".join(achados))

    def test_controle_flag_antiga_de_binario_algum(self):
        rx_flag, eh_cmd = _flags_antigas_rx(), _comando_rx()
        def acusa(t):
            return any(eh_cmd.search(m.group(1)) and rx_flag.search(m.group(1)) for m in _CRASES.finditer(t))
        for amostra in ("`repetir --task <id> --decision \"d\"`", "`.swarm/bin/cs-estado revisar --task X --by gate`",
                        "`.swarm/bin/cs-rota sobrepor <id> --model X`", "`cs-autonomo planejar submeter --evidence R`",
                        "`cs-state close --reason x`", "`cs-sessao salvar --did a --next b`",
                        "`cs-memoria registrar-licao --agent X\n  --why \"b\"`"):
            self.assertTrue(acusa(amostra), amostra)
        for ok in ("`cs-estado repetir --tarefa <id> --decisao \"d\"`", "`cs-rota sobrepor <id> --modelo X --motivo m`",
                   "`cs-estado revisar --tarefa X --por gate --veredito PASS --agent a --kind k --dry-run`",
                   "a flag `--paths` antiga, citada solta"):
            self.assertFalse(acusa(ok), ok)

    def test_kernel_e_claude_md_ensinam_cs_estado(self):
        for rel in ("CLAUDE.md", ".claude/orquestrador.md"):
            self.assertRegex((Path(self.root) / rel).read_text(encoding="utf-8"), r"cs-estado")

    def test_roteiros_citam_team_json5(self):
        txt = (SKILL / "assets" / "templates" / "seguir-roteiros.md").read_text(encoding="utf-8")
        self.assertIn("team.json5", txt)
        self.assertNotRegex(txt, r"team\.json(?!5)")

    def test_catalogo_do_guia_sem_as_humanas(self):
        nomes = [s["name"] for s in P.skills_catalog()]
        self.assertEqual(len(nomes), 23)
        for ato in ATOS:
            self.assertFalse([n for n in nomes if ato in n])


class TestFlagsSecundariasEmPortugues(Emitido):
    """CA-06 (flags secundárias): o par de crases não delimita o comando quando há bloco ``` antes no arquivo, e a
    flag citada sozinha (`--fixes <id>`, `--did`/`--next`) não tem binário no mesmo par. Aqui a varredura é por LINHA,
    em todo texto emitido: qualquer flag que seja CHAVE en da seção `flags` da tabela única é nome antigo, salvo no
    trecho da CLI do PRODUTO (`cs.py …` até a crase ou o fim da linha), cujas flags en não foram renomeadas."""

    textos = TestTextosEmPortugues.textos

    def test_nenhuma_flag_antiga_fora_da_cli_do_produto(self):
        mapa = _mapa_flags()
        bins, achados = 0, []
        for rel, txt in self.textos():
            bins += len(_BIN_HARNESS.findall(txt))
            for n, flag in _flags_antigas_fora_do_produto(txt, mapa):
                achados.append("%s:%d: %s -> esperado %s" % (rel, n, flag, mapa[flag]))
        self.assertGreater(bins, 50)  # anti-vácuo: os textos emitidos citam os binários do harness
        self.assertEqual(achados, [], "\n".join(achados))

    def test_controle_flag_secundaria(self):
        mapa = _mapa_flags()
        acusa = [
            "`cs-estado emendar x --field y`",
            "`cs-state emendar x --after '[1]'`",
            "```json5\n{a: 1}\n```\nse corrige com `.swarm/bin/cs-estado emendar <id> --field allowed_paths`",
            "- FIX: `--fixes <id do BUG>` e `--teste <t>`",
            "`--feature <FEA>` | `--story <US>`",
            "`--did`/`--next` aparecem no `cs-sessao carregar`",
            "rode `cs.py emit`; depois `cs-autonomo planejar submeter --evidence R`",
        ]
        for amostra in acusa:
            self.assertTrue(list(_flags_antigas_fora_do_produto(amostra, mapa)), amostra)
        ok = [
            "`cs.py facts interpret --evidence z`",
            "python3 scripts/cs.py facts interpret --evidence z --path p",
            "`cs-estado emendar x --campo y --depois z --motivo m`",
            "`cs-estado revisar --tarefa X --agent a --kind k --dry-run --json`",
        ]
        for amostra in ok:
            self.assertEqual(list(_flags_antigas_fora_do_produto(amostra, mapa)), [], amostra)


_BIN_HARNESS = re.compile(r"(?<![\w-])(?:cs-estado|cs-memoria|cs-sessao|cs-rota|cs-autonomo|cs-pre-commit|cs-state|cs-mem"
                          r"|cs-session|cs-route|cs-auto|cs-precommit)(?![\w-])")
_CLI_PRODUTO = re.compile(r"(?<![\w-])cs\.py(?![\w-])[^`\n]*")


def _mapa_flags():
    """flag en -> pt, lida da seção `flags` de nomes.json5 (só as que mudam de nome)."""
    sys.path.insert(0, str(SKILL / "scripts" / "harness" / "engine"))
    import nomes as N  # noqa: E402
    mapa = {en: pt for en, pt in N.tabela()["flags"].items() if en != pt}
    assert len(mapa) > 50 and mapa.get("--field") == "--campo", len(mapa)  # anti-vácuo: a tabela foi lida
    return mapa


def _flags_antigas_fora_do_produto(txt, mapa):
    """(linha, flag) de cada flag en do mapa fora do trecho `cs.py …` da linha."""
    alt = "|".join(re.escape(v) for v in sorted(mapa, key=len, reverse=True))
    rx = re.compile(r"(?<![\w-])(?:%s)(?![\w-])" % alt)
    for n, linha in enumerate(txt.splitlines(), 1):
        limpa = _CLI_PRODUTO.sub(lambda m: " " * len(m.group(0)), linha)
        for f in rx.finditer(limpa):
            yield n, f.group(0)


# Chaves de dado/campo citadas entre crases (D-65/D-67: dado gravado não muda). Trecho exato, não palavra solta.
FALSOS_POSITIVOS = (
    "lição com `check`",          # campo `check` da lição (cs-memoria), não o subcomando
    "`motivo`, `verify`)",        # campo `verify` do DoR na mensagem de recusa, não o subcomando
)


_CMD_MEMORIA = re.compile(r"(?<![\w-])(?:cs-memoria|cs-mem)\s[^`]*")


def _flags_antigas_rx():
    """Flags en da tabela única cujo nome pt difere (o cs-memoria lê a mesma seção: mem.FLAGS_PT é espelho dela)."""
    sys.path.insert(0, str(SKILL / "scripts" / "harness" / "engine"))
    import nomes as N  # noqa: E402
    velhas = [en for en, pt in N.tabela()["flags"].items() if en != pt]
    assert len(velhas) > 10, velhas  # anti-vácuo: a tabela foi lida
    alt = "|".join(re.escape(v) for v in sorted(velhas, key=len, reverse=True))
    return re.compile(r"(?<![\w-])(?:%s)(?![\w-])" % alt)


_CRASES = re.compile(r"`([^`]+)`")


def _comando_rx():
    """Trecho entre crases é comando se cita um binário (pt ou en) ou começa por um subcomando dele (pt ou en)."""
    sys.path.insert(0, str(SKILL / "scripts" / "harness" / "engine"))
    import nomes as N  # noqa: E402
    t = N.tabela()
    bins = set()
    for en, pt in t["binarios"].items():
        bins |= {en, pt}
    subs = set()
    for tab in t["subcomandos"].values():
        for en, pt in tab.items():
            subs |= {en, pt}
    for por_bin in t.get("aninhados", {}).values():
        for filhos in por_bin.values():
            for en, pt in filhos.items():
                subs |= {en, pt}
    assert len(bins) >= 12 and len(subs) > 100, (len(bins), len(subs))  # anti-vácuo: a tabela foi lida
    b = "|".join(re.escape(x) for x in sorted(bins, key=len, reverse=True))
    s = "|".join(re.escape(x) for x in sorted(subs, key=len, reverse=True))
    return re.compile(r"(?<![\w-])(?:%s)(?![\w-])|^\s*(?:%s)(?![\w-])" % (b, s))


def _subcomandos_antigos():
    sys.path.insert(0, str(SKILL / "scripts" / "harness" / "engine"))
    import nomes as N  # noqa: E402
    t = N.tabela()
    regras = []
    for b_en, b_pt in t["binarios"].items():
        subs = t["subcomandos"].get(b_en, {})
        velhos = [en for en, pt in subs.items() if en != pt]
        bins = "|".join(re.escape(b) for b in (b_pt, b_en))
        if velhos:
            alt = "|".join(re.escape(v) for v in sorted(velhos, key=len, reverse=True))
            regras.append(re.compile(r"(?<![\w-])(?:%s)\s+(?:%s)(?![\w-])" % (bins, alt)))
        for pai, filhos in t.get("aninhados", {}).get(b_en, {}).items():
            netos = [en for en, pt in filhos.items() if en != pt]
            pais = "|".join(re.escape(x) for x in (pai, subs.get(pai, pai)))
            regras.append(re.compile(r"(?<![\w-])(?:%s)\s+(?:%s)\s+(?:%s)(?![\w-])"
                                     % (bins, pais, "|".join(re.escape(n) for n in netos))))
            regras.append(re.compile(r"`(?:%s)\s+(?:%s)(?![\w-])" % (pais, "|".join(re.escape(n) for n in netos))))
            velhos += netos
        for v in velhos:
            regras.append(re.compile(r"`%s(?=[`\s])" % re.escape(v)))
    return regras


if __name__ == "__main__":
    unittest.main()
