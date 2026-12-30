"""iter32 task 04: ato humano não se esconde atrás de variável de shell no caminho do script (CA-07, CA-10).
Guard real em subprocesso, principal e subagente, com o MOTIVO da recusa. Os comandos são só texto de payload."""
import os
import subprocess
import sys
import unittest

import fixture
from test_iter32_env import Base

sys.path.insert(0, fixture.ENGINE)
import bashscan  # noqa: E402
import guard  # noqa: E402

VAR_WHY = "o caminho do script depende de variável"
MOD_WHY = "o módulo depende de variável"
CWD_WHY = "script do harness com diretório corrente desconhecido"
FAZER = "por extenso"
ACK = " legacy-ack --reason x"
HUMANO = "é ato do HUMANO"
STDIN_WHY = "do stdin"
INLINE_WHY = "código inline"


class TestCaminhoPorVariavel(Base):
    def test_medidas(self):
        hp = "HP=.swarm/motor/harness"
        self.recusa([hp + "; python3 $HP/state.py" + ACK, hp + " && python3 $HP/state.py" + ACK,
                     hp + '; python3 "$HP/state.py"' + ACK, "export " + hp + "; python3 $HP/state.py" + ACK,
                     "python3 -u $D/x.py", "python3 -- $D/x.py", "python3 $OPTS scripts/x.py", "python3.13 $D/x.py",
                     "/usr/bin/python3 $D/x.py", "env X=1 python3 $D/x.py", "python3 $HOME/x.py", "python3 $1",
                     "node $D/x.js", "ruby $D/x.rb", "perl $D/x.pl", "php $D/x.php", "osascript $D/x.scpt",
                     "bun $D/x.ts", "deno $D/x.ts"], VAR_WHY)

    def test_shells(self):
        self.recusa(["nice bash $D/run.sh", "bash -x $D/run.sh", "bash -e -- $D/run.sh", "bash -n $D/run.sh",
                     "sh $D/run.sh", "zsh $D/run.sh", "bash $0", "for f in a b; do bash $f.sh; done"], VAR_WHY)

    def test_run_de_deno_e_bun(self):
        self.recusa(["deno run $D/x.ts", "bun run $D/x.ts", "deno run -A $D/x.ts", "deno run --config c.json $D/x.ts",
                     "bun --watch run $D/x.ts"], VAR_WHY)

    def test_recusa_diz_o_que_fazer(self):
        self.recusa(["python3 $D/x.py"], FAZER)

    def test_modulo_por_variavel(self):
        self.recusa(["python3 -m $M" + ACK, "python3 -m$M" + ACK, "python3 -u -m $M"], MOD_WHY)

    def test_diretorio_desconhecido(self):
        self.recusa(["cd $D && python3 state.py" + ACK, "cd $D && ./state.py" + ACK,
                     "D=.swarm/motor/harness; cd $D; python3 state.py" + ACK, "cd $D && bash state.py",
                     "cd - && python3 guard.py"], CWD_WHY)

    def test_uso_legitimo(self):
        self.passa(["python3 scripts/x.py", "python3 scripts/x.py $FOO", "bash scripts/run.sh $X",
                    "python3 -m pytest $T", "python3 -m unittest $T", "node scripts/x.js $A", "cat $F",
                    "python3 -W ignore scripts/x.py", "python3 -X dev scripts/x.py $A", "cd $D && python3 scripts/x.py",
                    "cd $D && npm test", "python3 .swarm/motor/harness/state.py status", "npm run build -- $X",
                    "python3 ~/x.py", "cd $D && python3 ~/state.py status", "deno test $T", "bun test $T",
                    "bun install $P", "deno run scripts/x.ts $A", "bun run build $A"])


class TestOpcaoComValor(Base):
    """O valor de uma opção não é o script: o script é o argumento seguinte."""

    def test_shell_grupo_com_o(self):
        self.recusa(["bash -euo pipefail $D/run.sh", "bash -eo pipefail $D/run.sh", "bash -euxo pipefail $D/run.sh",
                     "bash +eo pipefail $D/run.sh", "zsh -euo pipefail $D/run.sh", "ksh -euo pipefail $D/run.sh",
                     "sh -eo pipefail $D/run.sh", "bash -oe pipefail $D/run.sh", "bash -Oe extglob $D/run.sh",
                     "bash -oo pipefail errexit $D/run.sh", "bash -oO pipefail extglob $D/run.sh a",
                     "zsh -opipefail $D/run.sh a", "zsh -eopipefail $D/run.sh a", "ksh -opipefail $D/run.sh a",
                     "zsh --emulate sh $D/run.sh", "bash --rcfile rc $D/run.sh", "bash --init-file rc $D/run.sh",
                     "bash -init-file rc $D/run.sh", "bash --rcfile $D/rc -i scripts/run.sh", "bash -eo noexec $D/run.sh",
                     "HP=.swarm/motor/comandos; bash -euo pipefail $HP/cs-estado" + ACK], VAR_WHY)

    def test_shell_harness_literal(self):
        cs = " .swarm/motor/comandos/cs-estado"
        self.recusa(["bash -euo pipefail" + cs + ACK, "bash -oO pipefail extglob" + cs + ACK,
                     "zsh -opipefail" + cs + ACK, "bash --rcfile rc" + cs + ACK], HUMANO)

    def test_interpretador(self):
        self.recusa(["node --env-file .env $D/a.js", "node --env_file .env $D/a.js", "node --import tsx $D/a.ts",
                     "node --require dotenv/config $D/a.js", "node --loader ts-node/esm $D/a.ts", "node -C dev $D/a.js",
                     "node --test --test-reporter spec $D/a.js", "php -d memory_limit=-1 $D/x.php",
                     "php -nd memory_limit=-1 $D/x.php", "php -S localhost:8000 -t public $D/r.php",
                     "ruby -I lib $D/x.rb", "ruby -wI lib $D/x.rb", "ruby --disable gems $D/x.rb", "perl -I lib $D/x.pl",
                     "perl -wI lib $D/x.pl", "osascript -l JavaScript $D/x.js", "osascript -s s -l JavaScript $D/x.js",
                     "lua -l mod $D/x.lua", "pwsh -wd src $D/x.ps1", "pwsh -WD src $D/x.ps1",
                     "deno --config c.json $D/x.ts", "deno run -L debug $D/x", "deno run -A $F", "bun --cwd src $D/x.ts",
                     "bun run --cwd src $D/x.ts", "python3 --check-hash-based-pycs always $D/x.py"], VAR_WHY)

    def test_valor_colado_na_opcao(self):
        self.recusa(["node --env-file=.env $D/a.js", "zsh --rcfile=rc $D/run.sh"], VAR_WHY)
        self.passa(["node --env-file=.env scripts/a.js", "zsh --rcfile=rc scripts/run.sh"])

    def test_opcao_que_carrega_codigo_por_variavel(self):
        self.recusa(["node --require $D/h.js scripts/a.js", "node --import=$D/h.mjs scripts/a.js",
                     "node --loader $D/h.mjs scripts/a.js", "bun --preload $D/h.ts scripts/a.ts",
                     "bun run --preload $D/h.ts scripts/a.ts", "bun run --preload=$D/h.ts scripts/a.ts",
                     "bun run -r $D/h.ts scripts/a.ts", "lua -l $M scripts/a.lua", "php -z $D/x.so scripts/a.php",
                     "php -d auto_prepend_file=$D/h.php scripts/a.php", "php -d $K=1 scripts/a.php"], VAR_WHY)

    def test_codigo_segue_recusado(self):
        self.recusa(["node -r x $D/a.js", "node --env-file .env -e 1", "php -d memory_limit=1 -r 1", "perl -I lib -e 1",
                     "ruby -I lib -e 1", "bun -r ./h.ts a.ts", "deno -c c.json x.ts", "perl -I -e x", "node -C -e x"], INLINE_WHY)
        self.recusa(["node --env-file .env", "bash --rcfile rc", "bash -euo pipefail", "node --test", "php -S"], STDIN_WHY)

    def test_harness_literal_no_python(self):
        self.recusa(["python3 --check-hash-based-pycs always .swarm/motor/harness/state.py" + ACK], HUMANO)

    def test_variavel_so_no_valor_da_opcao(self):
        self.passa(["perl -I $LIB t.pl", "ruby -I $LIB test/x.rb", "php -d memory_limit=$M vendor/bin/phpunit",
                    "bun run --filter $P build", "bun run -F $P build", "bun run --cwd $D build", "bun --cwd $D run build",
                    "node --env-file $E scripts/a.js", "deno run --config $C scripts/x.ts",
                    "php -S localhost:$PORT -t public"])

    def test_uso_legitimo(self):
        self.passa(["node --env-file .env scripts/a.js", "node --require dotenv/config scripts/a.js $X",
                    "node --inspect scripts/a.js", "node --max-old-space-size=4096 scripts/a.js", "node --run build",
                    "node --test --test-name-pattern foo", "php -S localhost:8000", "python3 -W ignore scripts/x.py",
                    "python3 -m pytest $T", "bash -eu scripts/run.sh", "bash -O extglob scripts/run.sh $X",
                    "bash --rcfile rc scripts/run.sh", "zsh -opipefail scripts/run.sh", "bash +x scripts/run.sh"])


class TestDiretorioDesconhecido(Base):
    def test_binario_do_harness_julgado_pelo_nome(self):
        cs = ".swarm/motor/comandos/"
        self.passa(['cd "$CLAUDE_PROJECT_DIR" && ' + cs + "cs-estado status", "cd $R && " + cs + "cs-memoria buscar x",
                    "cd $R && " + cs + "cs-state status"])
        self.recusa(["cd $R && " + cs + "cs-estado" + ACK, "cd $R && " + cs + "cs-state" + ACK], HUMANO)

    def test_caminho_absoluto_nao_depende_do_diretorio(self):
        """`/abs/state.py` roda o mesmo arquivo de qualquer pasta: fora do harness passa; no harness, julga o ato."""
        self.passa(["cd $D && python3 /opt/outro/state.py status", "cd $D && bash /opt/outro/state.py"])
        cmd = "cd $D && python3 %s/.swarm/motor/harness/state.py" % self.root
        self.passa([cmd + " status"])
        self.recusa([cmd + ACK], HUMANO)


class TestDentroDeScript(Base):
    CONTEUDO = 'DIR=scripts\npython3 "$DIR/x.py"\n'

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        os.makedirs(os.path.join(cls.root, "scripts"), exist_ok=True)
        cls.grava("scripts/ok.sh")
        cls.grava("scripts/limpo.sh", "echo ok\n")
        for args in (["add", "scripts/ok.sh", "scripts/limpo.sh"],
                     ["-c", "user.name=Ana", "-c", "user.email=ana@example.invalid", "commit", "-qm", "ok"]):
            subprocess.run(["git", "-C", cls.root] + args, check=True, stdout=subprocess.DEVNULL)
        cls.grava("scripts/novo.sh")

    @classmethod
    def grava(cls, rel, texto=CONTEUDO):
        with open(os.path.join(cls.root, rel), "w") as f:
            f.write(texto)

    def test_rastreado_igual_ao_head_passa(self):
        self.passa(["bash scripts/ok.sh", "bash -euo pipefail scripts/ok.sh", "bash -euo pipefail scripts/limpo.sh",
                    "bash -euo pipefail scripts/limpo.sh $X", "bash -eu scripts/limpo.sh"])

    def test_fora_do_head_bloqueia(self):
        self.recusa(["bash scripts/novo.sh", "bash -euo pipefail scripts/novo.sh", "bash -oO pipefail extglob scripts/novo.sh",
                     "zsh -onullglob scripts/novo.sh", "bash --rcfile scripts/novo.sh -i scripts/limpo.sh",
                     "bash -n +n scripts/novo.sh", "bash -o noexec +o noexec scripts/novo.sh",
                     "zsh -n -o exec scripts/novo.sh",
                     "ksh -n -o +n scripts/novo.sh"], VAR_WHY)

    def test_so_sintaxe_nao_le_o_conteudo(self):
        self.passa(["bash -n scripts/novo.sh", "bash -eo noexec scripts/novo.sh", "bash -o noexec scripts/novo.sh",
                    "bash -oO noexec extglob scripts/novo.sh", "zsh -o NO_EXEC scripts/novo.sh",
                    "zsh --noexec scripts/novo.sh"])


class TestOutraRecusaSegue(unittest.TestCase):
    """A recusa nova não interrompe a análise: a decisão humana e a recusa do harness continuam anotadas."""

    @classmethod
    def setUpClass(cls):
        cls.root = fixture.make_repo()
        cls.hp = guard.harness_paths(cls.root)

    @classmethod
    def tearDownClass(cls):
        fixture.rm(cls.root)

    def test_decisao_humana_segue(self):
        for cmd in ("python3 $D/cs.py approve --decision go", "bash $D/cs.py approve --decision go"):
            with self.subTest(forma=cmd):
                s = bashscan.scan(cmd, self.root, self.root, self.hp)
                self.assertIn(bashscan.MSG_DECISAO, s.human)
                self.assertTrue(any(VAR_WHY in u for u in s.unanalyzable), s.unanalyzable)

    def test_motivo_do_harness_segue(self):
        s = bashscan.scan("python3 $R/.swarm/outro/coisa.py", self.root, self.root, self.hp)
        self.assertTrue(any("script sob .swarm por variável" in u for u in s.unanalyzable), s.unanalyzable)
        self.assertTrue(any(VAR_WHY in u for u in s.unanalyzable), s.unanalyzable)


if __name__ == "__main__":
    unittest.main()
