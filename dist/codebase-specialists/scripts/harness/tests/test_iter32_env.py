"""iter32 task 02: `env` com nome inválido, programa desconhecido antes do git e `link` (CA-01, CA-02, CA-03, CA-10).
Guard real em subprocesso, principal e subagente, com o MOTIVO da recusa. Os comandos são só texto de payload."""
import json
import os
import subprocess
import sys
import unittest

import fixture

GUARD = os.path.join(fixture.ENGINE, "guard.py")
ATORES = (("principal", {}), ("subagente", {"agent_id": "ag-iter32", "agent_type": "dev-billing"}))
PF = "git push --force origin master"
ENV_WHY = "nome de variável inválido"
GIT_WHY = "recebe git como argumento"


def bash(root, cmd, actor):
    payload = dict({"tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": root}, **actor)
    env = dict(os.environ, CLAUDE_PROJECT_DIR=root)
    env.pop("CS_GUARD_OFF", None)
    p = subprocess.run([sys.executable, GUARD, "pre-bash"], input=json.dumps(payload).encode(), env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    return p.returncode, (p.stdout + p.stderr).decode("utf-8", "replace")


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def recusa(self, formas, motivo):
        for cmd in formas:
            for nome, actor in ATORES:
                with self.subTest(forma=cmd, ator=nome):
                    rc, out = bash(self.root, cmd, actor)
                    self.assertEqual(rc, 2, out)
                    self.assertIn(motivo, out)
                    self.assertNotIn("erro interno", out)

    def passa(self, formas):
        for cmd in formas:
            for nome, actor in ATORES:
                with self.subTest(forma=cmd, ator=nome):
                    rc, out = bash(self.root, cmd, actor)
                    self.assertEqual(rc, 0, out)


class TestEnv(Base):
    def test_nome_invalido(self):
        self.recusa(["env A-B=1 " + PF, "env A.B=1 " + PF, "env 1=1 " + PF, "env =1 " + PF, "env 'A B=1' " + PF,
                     "env -- A-B=1 " + PF, "env -i A-B=1 " + PF, "env -u FOO X=1 A-B=1 " + PF,
                     "nice env A-B=1 " + PF, "env A-B=1 rm -rf .swarm"], ENV_WHY)

    def test_uso_legitimo(self):
        self.passa(["env LANG=C git log", "env -i PATH=/usr/bin git status", "env -u FOO git status",
                    "env -- LANG=C git log", "env FOO=a-b=1 npm test", "npm test -- A-B=1", "make A.B=1",
                    "nice git status"])


class TestProgramaDesconhecido(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        for pasta in ("internal/git", "tests/git"):
            os.makedirs(os.path.join(cls.root, pasta))
        os.makedirs(os.path.join(cls.root, "bin"))
        with open(os.path.join(cls.root, "bin", "git"), "w") as f:
            f.write("x\n")

    def test_caminho_git_seguido_de_argumento_conta_mesmo_sendo_pasta(self):
        """`internal/git` e `tests/git` existem na fixture: a pasta existir não isenta."""
        self.recusa(["go test ./internal/git -v", "pytest tests/git -v", "python3 -m pytest tests/git -v",
                     "cd internal && go test ./git -v",
                     "setsid /usr/bin/" + PF, "setsid bin/" + PF, "setsid ./naoexiste/" + PF, "setsid $D/" + PF,
                     "cd $D && setsid internal/" + PF, "cd /tmp && setsid internal/" + PF, "setsid http://x " + PF,
                     "setsid A=1 " + PF,
                     "rmdir internal/git; ln -s /usr/bin/git internal/git; setsid internal/" + PF,
                     "mv bin/git internal; setsid internal/" + PF], GIT_WHY)

    def test_caminho_git_conta_quando_o_diretorio_calculado_difere_do_shell(self):
        r = self.root
        fim = "setsid ./git -C %s push --force origin master" % r
        self.recusa(["cd /usr/bin; (cd %s/internal); %s" % (r, fim), "cd /usr/bin; false && cd %s/internal; %s" % (r, fim),
                     "cd internal; pushd /usr/bin; " + fim, "cd internal; env -C /usr/bin " + fim], GIT_WHY)

    def test_caminho_git_por_ultimo_url_e_valor_nao_contam(self):
        self.passa(["go test -v ./internal/git", "pytest -v tests/git", "python3 -m pytest -v tests/git",
                    "cd internal && go test -v ./git", "curl http://localhost:3000/git -s", "make PREFIX=/opt/git install",
                    "cmake -DGIT_EXECUTABLE=/usr/bin/git ..", "export A=/opt/git B=2"])

    def test_motivo_ensina_a_deixar_o_caminho_por_ultimo(self):
        _, out = bash(self.root, "go test ./internal/git -v", {})
        self.assertIn("por último", out)

    def test_nomes_de_pacote_e_processo(self):
        self.passa(["brew link git --overwrite", "brew unlink git x", "brew deps git --tree", "brew uses git --installed",
                    "npm view git version", "pnpm view git version", "conda install git x", "conda remove git x",
                    "mamba list git x", "mamba search git x", "pkill git -9", "pgrep git -l", "killall git x"])
        self.recusa(["conda run git status", "brew exec git status", "apt link git status", "yarn view git status"], GIT_WHY)

    def test_git_escondido(self):
        self.recusa([w + " " + PF for w in ("chrt 0", "taskset -c 0", "setsid -w", "unbuffer", "caffeinate -i",
                                            "flock -n /tmp/l", "doas -u root", "setsid nice", "meuwrapper")]
                    + ["setsid /usr/bin/" + PF, "meuwrapper git -c user.name=Ana push", "meuwrapper git -p reset --hard",
                       "meuwrapper git $SUB", "bash scripts/run.sh " + PF], GIT_WHY)

    def test_git_que_a_analise_nao_conhece(self):
        """Fail-closed: opção global, subcomando ou apelido desconhecido não faz o git passar (sem lista do git)."""
        self.recusa(["setsid git " + r for r in (
            "--no-advice push --force origin master", "--no-lazy-fetch push --force origin master",
            "--attr-source HEAD push --force origin master", "subtree push origin master", "init-db", "svn dcommit",
            "meualias", "pus{h,} --force origin master", "-c alias.x=push x --force origin master", "--version")]
            + ["docker run --rm alpine git status", "ssh host git pull", "python3 scripts/x.py git status",
               "npm run git status", "brew sh git status", "npm exec git status", "npx git status",
               "uv run git status", "yarn rm git status", "npm --prefix install exec git status",
               "pytest git status", "python3 -m trace git status"], GIT_WHY)

    def test_git_como_nome_ou_texto(self):
        self.passa(["which git", "type git", "command -v git", "man git", "man git log", "echo " + PF,
                    "grep -rn 'git push --force' docs", "grep git push README.md", "setsid npm test",
                    "flock /tmp/l npm test", "caffeinate -i npm test", "npm run git", "pytest -k git",
                    "pytest -k git -v", "pytest -k git -p no:cacheprovider", "pytest -m git -k git -q",
                    "python3 -m pytest -k git -v", "brew install git", "brew install git curl", "brew install git grep",
                    "brew install git gh", "apt-get install -y git make", "apt-get -y install git make",
                    "sudo apt install git make", "apk add git curl", "pacman -S --noconfirm git base-devel", "npm install git status",
                    "python3 -m pip install git x", "for c in git status; do echo $c; done", "read git status"])

    def test_palavra_do_shell_que_nao_executa_a_lista(self):
        self.passa(["if [[ $x == git ]]; then ls; fi", "while [[ $x == git ]]; do ls; done", "[[ git == $x ]] && ls",
                    "case git in a) ls;; esac", "case $x in git) ls;; esac", "unset git x"])
        self.recusa(["case x in a) setsid " + PF + ";; esac", "case git in a) setsid " + PF + ";; esac",
                     "if [[ $x == git ]]; then setsid " + PF + "; fi", "[[ $x == git ]] && setsid " + PF], GIT_WHY)

    def test_programa_de_arquivo_so_responde_pela_escrita(self):
        """(principal, subagente): o `git` no caminho não recusa; território e áreas protegidas seguem valendo."""
        notas, estado = ".swarm/notas", ".swarm/trabalho/estado/x.json"
        for cmd, quer in (
                ("cp vendor/git " + notas, (0, 2)), ("cp -r vendor/git " + notas, (0, 2)), ("cp vendor/git " + estado, (2, 2)),
                ("mkdir -p .swarm/git " + notas, (0, 2)), ("mkdir vendor/git " + estado, (2, 2)),
                ("mv .swarm/git " + notas, (0, 2)), ("mv vendor/git " + notas, (2, 2)), ("rmdir .swarm/git " + notas, (0, 2)),
                ("rm -f .swarm/git " + notas, (0, 2)), ("touch .swarm/git " + notas, (0, 2)),
                ("chmod +x .swarm/git " + notas, (0, 2)), ("chown ana .swarm/git " + notas, (0, 2)),
                ("ln .swarm/git " + notas, (0, 2)), ("link .swarm/git " + notas, (0, 2)), ("link vendor/git " + estado, (2, 2))):
            for (nome, actor), rc in zip(ATORES, quer):
                with self.subTest(forma=cmd, ator=nome):
                    obtido, out = bash(self.root, cmd, actor)
                    self.assertEqual(obtido, rc, out)
                    self.assertNotIn(GIT_WHY, out)

    def test_programa_que_pode_executar_fica_fora_da_excecao(self):
        self.recusa(["tar czf .swarm/x.tgz git docs", "rsync -a vendor/git .swarm/notas", "docker build -t git .",
                     "gh pr create --title git --body x", "code vendor/git src"], GIT_WHY)

    def test_motivo_diz_o_que_fazer_em_qualquer_programa(self):
        for cmd in ("ssh host git pull", "docker run --rm alpine git status", "python3 scripts/x.py git status"):
            with self.subTest(forma=cmd):
                _, out = bash(self.root, cmd, {})
                self.assertIn("comando próprio", out)
                self.assertNotIn("na frente", out)


class TestComentario(Base):
    def test_comentario_real_nao_e_argumento(self):
        self.passa(["# conferir o git status\nls", "# ver o git log\ngit log --oneline -5", "npm test # depois git commit",
                    "python3 scripts/x.py # e git add", "npm test # antes; depois git commit", "npm test;# ver git status",
                    "npm test\t# ver git status\r\nls", "npm test 'a # b' # ver git status", "npm test # 'ver git status'",
                    "env # nota=1\nls", 'echo "a (b" # ver git log', "ls a[1] # ver git log", "(ls); npm test # ver git log",
                    "[ -f x ] && npm test # ver git log", "[[ -f x ]] && npm test # ver git log",
                    "case x in a) ls;; esac # ver git log", "npm test x#1 # ver git log", "npm test 'a[b c]' # ver git log"])

    def test_cerquilha_que_o_shell_trata_como_dado(self):
        """Subscrito de array, parênteses que atravessam a linha e aspas que só a leitura do comentário inverteria."""
        self.recusa(["typeset -A a; a[x #y]=1 setsid " + PF, "declare -A a; a[x #y]=1; setsid " + PF,
                     "a[x\n #y]=1 setsid " + PF, "a[1][x #y]=1 setsid " + PF, "((1 +\n #x)); setsid " + PF,
                     "[[ x =~ (x|\n #b) ]] && setsid " + PF, "case x in\n(x|\n #b) setsid " + PF + ";; esac",
                     "ls |# it's\ncat 'a #b \\' ; setsid " + PF, "ls &# it's\ncat 'a #b \\' ; setsid " + PF,
                     "(ls)# it's\ncat 'a #b \\' ; setsid " + PF, "(ls # it's\n); cat 'a #b \\' ; setsid " + PF], GIT_WHY)

    def test_limite_comentario_real_com_parentese_aberto(self):
        """Preço aceito do fail-closed: na dúvida o `#` não é comentário, e o `git <algo>` depois dele recusa."""
        self.recusa(["(\nnpm test # ver git status\n)", "(ls # nota\n)\nnpm test # ver git status"], GIT_WHY)
        self.passa(["(\nnpm test # nota\n)", "(ls # nota\n)\nnpm test"])

    def test_cerquilha_que_nao_comenta(self):
        self.recusa(["setsid '#x' " + PF, 'setsid "#x" ' + PF, "setsid \\#x " + PF, "setsid a#b " + PF, "setsid '#' " + PF,
                     "setsid 'a #b' " + PF, "setsid \\ #x " + PF, "setsid '' '#x' " + PF, "setsid $'a' '#x' " + PF,
                     "setsid \r#x " + PF, "setsid \v#x " + PF, "setsid *(a| #b) setsid " + PF,
                     "setsid \\\n(a| #b) setsid " + PF, "setsid \\; (a| #b) setsid " + PF,
                     "((1 #1)); setsid " + PF, "case x in\n(x| #b) setsid " + PF + ";; esac",
                     "npm test # nota\nsetsid " + PF, "npm test # nota \\\nsetsid " + PF], GIT_WHY)

    def test_comentario_segue_visto_pelas_outras_analises(self):
        """O comentário só deixa de contar como argumento do programa: o que já era recusado segue recusado."""
        for cmd in ("npm test # x; " + PF, "npm test # x > .swarm/trabalho/estado/x.json", "# $(date)\nls"):
            for nome, actor in ATORES:
                with self.subTest(forma=cmd, ator=nome):
                    self.assertEqual(bash(self.root, cmd, actor)[0], 2)


class TestScriptAninhado(Base):
    """`bash x.sh git status`: o motivo novo não substitui a leitura do conteúdo do script."""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        os.makedirs(os.path.join(cls.root, "scripts"))
        cls.grava("inner_kill.sh", "CS_GUARD_" + "OFF=1 git commit -m x\n")
        cls.grava("outer1.sh", "bash scripts/inner_kill.sh git status\n")
        cls.grava("outer2.sh", "bash scripts/inner_novo.sh git status\n")
        cls.grava("outer3.sh", "bash scripts/inexistente.sh git status\n")
        cls.grava("outer4.sh", "env ./x=1 git status\n")
        cls.grava("ok_subst.sh", "x=$(date)\n# depois git push\nls\n")
        cls.grava("ok.sh", "echo oi # e git status\nnpm test # depois git commit\n")
        fixture.git(cls.root, "add", "scripts")
        fixture.git(cls.root, "commit", "-qm", "scripts")
        cls.grava("inner_novo.sh", "eval x\n")
        cls.grava("ok_novo.sh", "npm test # depois git commit\n")
        cls.grava("ruim_novo.sh", "setsid git status\n")

    @classmethod
    def grava(cls, nome, txt):
        with open(os.path.join(cls.root, "scripts", nome), "w") as f:
            f.write(txt)

    def test_interno_segue_analisado(self):
        self.recusa(["bash scripts/outer1.sh"], "kill-switch é ato humano")
        self.recusa(["bash scripts/outer2.sh"], "fora do HEAD com trecho não analisável")
        self.recusa(["bash scripts/outer3.sh", "bash scripts/outer4.sh"], "inexistente na hora da análise")

    def test_script_novo(self):
        self.passa(["bash scripts/ok.sh", "bash scripts/ok_subst.sh", "bash scripts/ok_novo.sh"])
        self.recusa(["bash scripts/ruim_novo.sh"], GIT_WHY)


class TestLink(Base):
    def test_link_como_ln(self):
        for alvo in ("README.md .swarm/trabalho/estado/x.json", ".swarm/projeto/time.json5 .swarm/notas.json5"):
            for nome, actor in ATORES:
                with self.subTest(alvo=alvo, ator=nome):
                    ln, _ = bash(self.root, "ln " + alvo, actor)
                    rc, out = bash(self.root, "link " + alvo, actor)
                    self.assertEqual((rc, ln), (2, 2), out)
                    self.assertNotIn("erro interno", out)

    def test_link_legitimo(self):
        self.passa(["npm link", "readlink README.md"])


if __name__ == "__main__":
    unittest.main()
