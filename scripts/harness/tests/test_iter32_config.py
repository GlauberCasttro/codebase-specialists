"""iter32 task 03: config do git e variáveis de ambiente que mudam ou executam o git (CA-04, CA-05, CA-06, CA-10).
Guard real em subprocesso, principal e subagente, com o MOTIVO da recusa. Os comandos são só texto de payload; os
testes de efeito rodam o git real numa sandbox temporária, com HOME e config isolados."""
import os
import shutil
import subprocess
import tempfile
import time
import unittest

import fixture  # noqa: F401 (põe o motor no sys.path)
import bashscan
from test_iter32_env import ATORES, PF, Base, bash

ENV_GIT = ("HOME", "XDG_CONFIG_HOME", "GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_EXTERNAL_DIFF", "GIT_PAGER",
           "GIT_EDITOR", "GIT_SEQUENCE_EDITOR", "GIT_SSH", "GIT_SSH_COMMAND", "GIT_ASKPASS", "GIT_PROXY_COMMAND",
           "GIT_EXEC_PATH")
ENV_WHY = "muda de onde o git lê"
KEY_WHY = "desliga os hooks, reaponta o remoto ou executa comando"
ACT_WHY = "edita ou renomeia seções da config do git"
EXEC_WHY = "--exec-path"
EXP_WHY = "git config com expansão"
NOME_WHY = "nome de variável com expansão"
OPC_WHY = "opção global do git com expansão"
LEAD_WHY = "subagente não roda git config"
INC_WHY = "sem valor conhecido"
GLOBAL_WHY = "opção global do git desconhecida"
VALOR_WHY = "com expansão no valor"
PUSH_WHY = "reescreve/apaga ref remota"
LINHA_WHY = "escreva o comando numa linha só"
CFG = "export GIT_CONFIG_COUNT=1 GIT_CONFIG_VALUE_0=/x GIT_CONFIG_KEY_0=%s; %s; git status"
NOVAS = ("url.http://evil/.insteadOf", "url.http://evil/.pushInsteadOf", "remote.pushDefault", "trailer.a.cmd",
         "trailer.a.command", "interactive.diffFilter", "core.alternateRefsCommand", "gpg.ssh.defaultKeyCommand")
ANTIGAS = ("core.hooksPath", "core.fsmonitor", "core.pager", "core.sshCommand", "core.editor", "core.askPass",
           "core.gitProxy", "remote.origin.url", "remote.origin.pushurl", "remote.origin.receivepack",
           "remote.origin.uploadpack", "remote.origin.vcs", "diff.external", "diff.x.textconv", "diff.x.command",
           "credential.helper", "credential.x.helper", "alias.x", "filter.x.clean", "filter.x.smudge",
           "filter.x.process", "merge.x.driver", "difftool.x.cmd", "mergetool.x.cmd", "pager.log", "sequence.editor",
           "gpg.program", "gpg.ssh.program", "web.browser", "browser.x.cmd", "uploadpack.packObjectsHook",
           "include.path", "includeIf.gitdir:/.path")


class TestAmbiente(Base):
    def test_quatorze_variaveis_nas_portas(self):
        formas = []
        for v in ENV_GIT:
            formas += [m % v for m in ("%s=/tmp/x git status", "env %s=/tmp/x git status",
                                       "export %s=/tmp/x && git status", "export %s=/tmp/x; git status")]
        self.recusa(formas, ENV_WHY)

    def test_outras_formas_de_atribuir(self):
        self.recusa(["HOME=/tmp/h; git status", "GIT_DIR=/tmp/x; export GIT_DIR; git status",
                     "declare -x GIT_DIR=/tmp/x; git status", "typeset -x HOME=/tmp; git status",
                     "export HOME+=/x; git status", "export GIT_PAGER; git log", "read GIT_DIR; git status",
                     "printf -v GIT_DIR %s /tmp; git status", "for HOME in /a /b; do git status; done",
                     "HOME=/tmp/x nice git status", "env -i HOME=/tmp git status", "HOME=/tmp :; git status",
                     "GIT_PAGER=cat git log"], ENV_WHY)

    def test_nome_da_variavel_e_o_que_fazer(self):
        rc, out = bash(self.root, "GIT_SSH=/x git status", {})
        self.assertEqual(rc, 2, out)
        for trecho in ("GIT_SSH", "git --no-pager", "humano"):
            self.assertIn(trecho, out)

    def test_nao_git_e_vizinhos_passam(self):
        self.passa(["HOME=/tmp npm test", "GIT_DIR=/x ls", "grep GIT_DIR docs", "echo HOME; git status",
                    "export HOME=/tmp/x; unset HOME; git status", "HOMEDIR=/x git status", "PAGER=cat git log",
                    "GIT_AUTHOR_NAME=Ana git log", "export FOO=1; git status", "git --no-pager log"])


    def test_soma_no_prefixo(self):
        self.recusa(["HOME+=/x; git status", "HOME+=/x git status", "GIT_DIR+=/x; git status",
                     "FOO=1 GIT_DIR+=/x git status"], ENV_WHY)
        self.recusa(["GIT_CONFIG_KEY_0=core.; GIT_CONFIG_KEY_0+=hooksPath; git status"], "sem valor conhecido")
        self.passa(["FOO+=1; git status", "FOO+=1 git status", "HOME+=/x npm test"])

    def test_unset_que_nao_vale_para_o_shell(self):
        formas = []
        for v in ("HOME", "GIT_DIR"):
            formas += [m.replace("V", v) for m in (
                "export V=/x; (unset V); git status", "export V=/x; unset -f V; git status",
                "export V=/x; unset -v V; git status", "export V=/x; false && unset V; git status",
                "export V=/x; true || unset V; git status", "export V=/x; unset V | cat; git status",
                "export V=/x; unset V & git status", "export V=/x & unset V; git status",
                "readonly V=/x; unset V; git status", "readonly V; export V=/x; unset V; git status",
                "export V=/x; if false; then unset V; fi; git status",
                "export V=/x; while false; do unset V; done; git status",
                "export V=/x; f() { unset V; }; git status", "export V=/x; function f { unset V; }; git status",
                "export V=/x; { unset V; } | cat; git status", "export V=/x; unset V > /dev/null; git status",
                "export V=/x; unset V 2>/dev/null; git status", "export V=/x; command unset V; git status",
                "export V=/x; echo a; unset V; git status", "unset V; export V=/x; git status",
                "export V=/x; unset V && true & git status", "export V=/x; unset V && git status")]
        # separador que é só texto (entre aspas, com barra ou num comentário) não separa comandos no shell
        formas += ["export HOME=/x ';' unset HOME; git status", "export HOME=/x \\; unset HOME; git status",
                   "export HOME=/x \";\" unset HOME; git status", "export HOME=/x $'\\'' ';' unset HOME '; git status",
                   "export HOME=/x #; unset HOME\ngit status", "export HOME=/x; unset HOME\r; git status",
                   "export HOME=/x FOO=\\\n unset HOME; git status", "export HOME=/x '\n' unset HOME; git status",
                   "export HOME=/x \\\r\n unset HOME; git status"]
        self.recusa(formas, ENV_WHY)
        for sep in ("; (unset V); ", "; unset -f V; ", "; false && unset V; ", "; unset V | cat; ", "; unset V & "):
            self.recusa([("export V=/x" + sep + "git status").replace("V", "GIT_CONFIG_GLOBAL")],
                        "GIT_CONFIG_GLOBAL no ambiente do git")
        self.recusa(["export GIT_CONFIG_GLOBAL=/x; unset GIT_CONFIG_GLOBAL && true & git status"],
                    "GIT_CONFIG_GLOBAL no ambiente do git")

    def test_unset_que_vale(self):
        self.passa(["export GIT_CONFIG_GLOBAL=x; unset GIT_CONFIG_GLOBAL; git status", "unset GIT_DIR && git status",
                    "export HOME=/x; unset HOME; git status", "export HOME=/x\nunset HOME\ngit status",
                    "export HOME=/x;\nunset HOME;\n(git status)", "HOME=/x; unset HOME; git status",
                    "A=1 HOME=/x; export HOME; unset FOO; unset A HOME; git status",
                    "export HOME=/x; unset HOME; git log --format='%H %s'",
                    "export HOME=/x; unset HOME; git status | cat"])

    def test_time_atribui_no_proprio_shell(self):
        self.recusa(["time HOME=/x; git status", "time -p HOME=/x; git status", "time ! HOME=/x; git status",
                     "time HOME+=/x; git status", "HOME=/x time FOO=1; git status"], ENV_WHY)
        self.recusa(["time CS_GUARD_OFF=1; git commit -m x"], "kill-switch é ato humano")
        self.recusa(["time GIT_CONFIG_KEY_0=user.name; export GIT_CONFIG_KEY_0; git status"], INC_WHY)
        self.passa(["time FOO=1; git status", "time git status", "time HOME=/x npm test"])

    def test_soma_no_kill_switch(self):
        for porta in ("export", "declare -x", "typeset -x", "readonly", "local"):
            self.recusa([porta + " CS_GUARD_OFF+=1; git commit -m x"], "kill-switch é ato humano")

    def test_nome_escondido_por_expansao(self):
        self.recusa(["export {HOME,A}=/tmp; git status", "export $'HOME=/tmp'; git status",
                     "V=HOME; export $V=/tmp; git status", "V=HOME; declare -x $V=/tmp; git status",
                     "V=HOME; typeset -x $V=/tmp; git status", "V=HOME; readonly $V=/tmp; git status",
                     "V=HOME; local -x $V=/tmp; git status", "V=HOME=/tmp; export $V; git status",
                     "V=HOME; export $V+=/tmp && git status", "V=HOME; builtin export $V=/tmp; git status"], NOME_WHY)
        self.passa(["export $V=1; npm test", "export PATH=$PATH:/x; git status", "export A=$B; git status",
                    "declare -x A=$B; git status", "git status; export $V=1"])

    def test_recusa_do_ambiente_nao_esconde_o_destino_proibido(self):
        for cmd in ("GIT_PAGER=x git diff --output=.swarm/x", "git --exec-path=/x diff --output=.swarm/x"):
            with self.subTest(forma=cmd):
                s = bashscan.scan(cmd, self.root, self.root, {})
                self.assertEqual(len(s.unanalyzable), 1, s.unanalyzable)
                self.assertEqual([w[0] for w in s.writes], [".swarm/x"])


class TestValorDaChave(Base):
    """GIT_CONFIG_KEY_n: um valor ruim já registrado não é trocado por atribuição que pode não valer para o shell."""

    def test_atribuicao_que_nao_vale_nao_limpa(self):
        k = "GIT_CONFIG_KEY_0=user.name"
        formas = ["false && " + k, "(" + k + ")", k + " | cat", k + " :", "true || export " + k,
                  "if false; then " + k + "; fi", "f() { " + k + "; }", k + " & true", "{ " + k + "; } | cat",
                  "false && declare -x " + k, "(typeset -x " + k + ")", "readonly " + k + " | cat", k, "export " + k,
                  "time " + k, "export GIT_CONFIG_KEY_0", "unset GIT_CONFIG_KEY_0 && true & true",
                  "(unset GIT_CONFIG_KEY_0)"]
        self.recusa([CFG % ("url.a.insteadOf", x) for x in formas], KEY_WHY)
        self.recusa([CFG % ("$K", x) for x in formas], "GIT_CONFIG_KEY_0 com expansão")
        self.recusa(["read GIT_CONFIG_KEY_0; %s; git status" % x for x in formas], INC_WHY)
        self.recusa(["export GIT_CONFIG_KEY_0=core.hooksPath || GIT_CONFIG_KEY_0+=x GIT_CONFIG_KEY_0=user.name && git status",
                     "readonly GIT_CONFIG_KEY_0=core.hooksPath; export GIT_CONFIG_KEY_0; " + k + " git status"], KEY_WHY)

    def test_soma_por_qualquer_porta(self):
        soma = "GIT_CONFIG_KEY_0+=eadOf"
        self.recusa([CFG % ("url.a.inst", x) for x in (
            soma, "export " + soma, "declare -x " + soma, "typeset -x " + soma, "readonly " + soma, "local " + soma,
            "time " + soma, soma + " :", "export FOO=1 " + soma)], INC_WHY)
        self.recusa(["export GIT_CONFIG_KEY_0=url.a.inst; " + soma + " git status"], INC_WHY)

    def test_inofensivo_segue_livre(self):
        a = "export GIT_CONFIG_COUNT=1 GIT_CONFIG_VALUE_0=Ana GIT_CONFIG_KEY_0=user.name; "
        self.passa([a + "git status", a + "GIT_CONFIG_KEY_0=user.email; git status",
                    a + "GIT_CONFIG_KEY_0=user.email git status", a + "export GIT_CONFIG_KEY_0; git status",
                    CFG % ("url.a.insteadOf", "unset GIT_CONFIG_KEY_0"),
                    CFG % ("url.a.insteadOf", "unset GIT_CONFIG_KEY_0; GIT_CONFIG_KEY_0=user.name")])
        self.recusa([a + "GIT_CONFIG_KEY_0=core.hooksPath; git status"], KEY_WHY)


class TestOpcoesGlobais(Base):
    """Opções do git antes do subcomando: lista fechada, com um leitor só."""

    def test_valor_separado_nao_e_subcomando(self):
        for o in ("--namespace", "--attr-source", "--shallow-file", "--super-prefix"):
            g = "git " + o + " log "
            self.recusa([g + "config --edit", g + "config --rename-section foo core"], ACT_WHY)
            self.recusa([g + "config url.a.insteadOf x", g + "-c url.a.insteadOf=x status"], KEY_WHY)
            self.recusa([g + "--exec-path=/x status"], EXEC_WHY)
            self.recusa([g + "-C /x status"], "git com -C")
            self.recusa(["git " + o + " $N status", "git " + o + " {log,config} --edit"], VALOR_WHY)
            self.passa([g + "status"])

    def test_desconhecida_recusa(self):
        self.recusa(["git --foo log config --edit", "git --foo status", "git --foo=x status", "git -x status",
                     "git --bare=x status", "git -C/x status", "git --no-pager --names log status", "git - status"],
                    GLOBAL_WHY)
        rc, out = bash(self.root, "git --foo status", {})
        for trecho in ("'--foo'", "git --help", "humano"):
            self.assertIn(trecho, out)

    def test_conhecidas_passam(self):
        self.passa(["git --no-pager log", "git -P log", "git -p log", "git --bare status", "git --literal-pathspecs log",
                    "git --no-optional-locks status", "git --version", "git -v", "git --help", "git --exec-path",
                    "git --html-path", "git --no-replace-objects log", "git --no-advice status", "git --icase-pathspecs log",
                    "git --namespace=x status", "git --attr-source=HEAD status", "git --list-cmds=main",
                    "git -cuser.name=Ana log"])

    def test_kill_switch_usa_a_mesma_leitura(self):
        self.recusa(["CS_GUARD_OFF=1 git --namespace log commit -m x"], "kill-switch é ato humano")
        # opção desconhecida: os dois motivos ficam registrados
        s = bashscan.scan("CS_GUARD_OFF=1 git --foo log commit -m x", self.root, self.root, {})
        self.assertEqual(s.human, [bashscan.MSG_KILL])
        self.assertIn(GLOBAL_WHY, s.unanalyzable[0])
        self.passa(["CS_GUARD_OFF=1 git --namespace x status", "CS_GUARD_OFF=1 git --no-pager log"])


class TestChaves(Base):
    def test_chaves_novas_nas_portas(self):
        formas = []
        for k in NOVAS:
            formas += [m % k for m in (
                "git -c %s=/x/cmd status", "git --config-env=%s=U status", "git --config-env %s=U status",
                "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=%s GIT_CONFIG_VALUE_0=/x git status", "git config %s /x/cmd")]
        self.recusa(formas, KEY_WHY)

    def test_subsecao_com_igual(self):
        self.recusa(["git --config-env=remote.a=b.url=U status", "git --config-env remote.a=b.url=U status",
                     "git --config-env=url.a=b.insteadOf=U status", "git config remote.a=b.url /x",
                     "GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=remote.a=b.url GIT_CONFIG_VALUE_0=/x git status"], KEY_WHY)

    def test_antigas_seguem_casando(self):
        self.recusa(["git -c %s=/x status" % k for k in ANTIGAS]
                    + ["git --config-env=%s=U status" % k for k in ANTIGAS]
                    + ["git -c 'remote.a\nb.url=/x' status", "git -c 'diff.a\nb.textconv=/x' status",
                       "git -c 'url.a\nb.insteadOf=/x' status", "git --config-env=alias.x=y=U status",
                       "git --config-env=core.pager=x=U status"], KEY_WHY)

    def test_igual_na_subsecao_de_cada_familia(self):
        fam = ["url.%s.insteadOf", "url.%s.pushInsteadOf", "trailer.%s.cmd", "trailer.%s.command", "remote.%s.url",
               "remote.%s.pushurl", "remote.%s.receivepack", "remote.%s.uploadpack", "remote.%s.vcs",
               "diff.%s.textconv", "diff.%s.command", "credential.%s.helper", "filter.%s.clean", "filter.%s.smudge",
               "filter.%s.process", "merge.%s.driver", "difftool.%s.cmd", "mergetool.%s.cmd", "gpg.%s.program",
               "browser.%s.cmd", "includeIf.%s.path"]
        self.recusa([m % (f % "a=b") for f in fam for m in ("git --config-env=%s=U status", "git config %s /x")],
                    KEY_WHY)

    def test_opcao_global_com_expansao(self):
        self.recusa(["git --exec-path{=/x,=/x} status", "git --config-env{=url.a.insteadOf=U,=url.a.insteadOf=U} status",
                     "git --exec-path$X status", "git --no-pager --exec-path$X status", "git --$X status",
                     "git -$X status"], OPC_WHY)
        self.passa(["git -c user.name=$N log", "git --no-pager log --format='%H{x}'", "git -cuser.name=$N log"])

    def test_subcomando_com_expansao(self):
        for sub, cmd in (("{-c,core.hooksPath=/x}", "git {-c,core.hooksPath=/x} status"), ("$X", "git $X status")):
            self.recusa([cmd], "git %s " % sub)

    def test_exec_path(self):
        self.recusa(["git --exec-path=/tmp/x status", "git --no-pager --exec-path=/tmp/x log"], EXEC_WHY)
        self.passa(["git --exec-path", "git -c user.name=Ana status", "git --config-env=user.name=U status",
                    "git config --get remote.pushDefault"])


class TestAcaoHumana(Base):
    def test_editar_e_renomear(self):
        self.recusa(["git config --rename-section foo core", "git config --rename-section evil remote.origin",
                     "git config rename-section foo core", "git config --local rename-section foo core",
                     "git config --edit", "git config -e", "git config edit", "git config --global edit",
                     "git config edit --global", "git config --edit --global", "git config --edi",
                     "git config --ed", "git config --rename-s foo core", "git config --ren foo core",
                     "git config -ze", "git config -ef x", "git config -f x --edit", "git config --file x edit",
                     "git config --fil x edit", "git config -zf x edit", "git config --edit --list",
                     "git --no-pager config edit", "git config -- --edit", "git config -- -e",
                     "git config -- --show-scope --edit", "git config -- edit"], ACT_WHY)

    def test_mensagem_serve_aos_dois_atores(self):
        for _, ator in ATORES:
            _, out = bash(self.root, "git config --edit", ator)
            for trecho in ("git config --list", "é do agente principal (`git config <chave> <valor>`) ou do humano"):
                self.assertIn(trecho, out)

    def test_escrita_por_flag_e_do_principal(self):
        for cmd in ("git config --unset user.name", "git config --unset-all user.name", "git config --rem foo",
                    "git config --unse user.name"):
            with self.subTest(forma=cmd):
                rc, out = bash(self.root, cmd, ATORES[1][1])
                self.assertEqual(rc, 2, out)
                self.assertIn(LEAD_WHY, out)
                self.assertEqual(bash(self.root, cmd, ATORES[0][1])[0], 0)

    def test_expansao_no_valor_da_chave_e_livre_ao_principal(self):
        rc, out = bash(self.root, 'git config user.name "$N"', ATORES[0][1])
        self.assertEqual(rc, 0, out)

    def test_valor_nao_e_acao(self):
        for cmd in ("git config --get alias.edit", "git config --get-regexp edit", "git config --list",
                    "git config -f edit --list", "git config --file=edit --list", "git config -fedit --list",
                    "git config --fil edit --list"):
            with self.subTest(forma=cmd):
                self.passa([cmd])
        for cmd in ("git config user.name edit", "git config set user.name edit",
                    "git config user.name '- regards, e'", "git config user.signature -e",
                    "git config foo.bar --edit", "git config foo.bar --rename-section", "git config -- foo.bar --edit",
                    "git config --comment --edit user.name Ana", "git config -t --edit user.name Ana"):
            with self.subTest(forma=cmd):
                rc, out = bash(self.root, cmd, ATORES[0][1])
                self.assertEqual(rc, 0, out)


class TestZonaDeOpcoes(Base):
    """O git para de ler opções no primeiro posicional; valor de opção não é opção."""

    def test_valor_que_parece_consulta(self):
        self.recusa(["git config --comment --list url.http://evil/.insteadOf x", "git config --comment -l core.hooksPath /x",
                     "git config --comm --list core.hooksPath /x", "git config -t --list core.hooksPath /x",
                     "git config set --comment --get remote.pushDefault evil", "git config set core.hooksPath --list",
                     "git config -- core.hooksPath --list", "git config --end-of-options core.hooksPath --list",
                     "git config core.hooksPath --list", "git config core.hooksPath -l", "git config core.hooksPath -",
                     "git config set --list core.hooksPath /x", "git config unset --get core.hooksPath",
                     "git config --url --list core.hooksPath /x"], KEY_WHY)

    def test_opcao_abreviada_leva_valor(self):
        self.recusa(["git config --fil --get core.hooksPath /x", "git config -zf --get core.hooksPath /x"], KEY_WHY)
        self.recusa(["git config --fil x core.hooks$E", "git config -zf x core.hooks$E /x"], EXP_WHY)

    def test_mostrar_escopo_nao_e_consulta(self):
        self.recusa(["git config --show-scope core.hooksPath /x", "git config --show-origin core.hooksPath /x"], KEY_WHY)
        self.passa(["git config --show-scope user.name", "git config --show-origin --list",
                    "git config --show-scope --get user.name", "git config get --show-origin user.name"])

    def test_escrita_do_subagente(self):
        for cmd in ("git config --comment --list user.name x", "git config user.name --list",
                    "git config --show-scope user.name x", "git config set user.name --get"):
            with self.subTest(forma=cmd):
                rc, out = bash(self.root, cmd, ATORES[1][1])
                self.assertEqual(rc, 2, out)
                self.assertIn(LEAD_WHY, out)
                self.assertEqual(bash(self.root, cmd, ATORES[0][1])[0], 0)

    def test_expansao(self):
        self.recusa(["git config {url.http://evil/.insteadOf,x}", "git config {--edit,--local}",
                     "git config --{edit,local}", "git config {edit,--local}", "git config {--rename-section,foo,core}",
                     "git config --local $'--edit'", "E=edit; git config --$E", "E=e; git config -$E",
                     "git config --{edit,local} --list", "git config $K", "git config set $K x", "git config --local $K",
                     "git config --file {x,--edit}", "git config --file {x,--edit} --list", "git config --file $F",
                     "git config --file $F user.name", "git config --show-scope $K", "git config --type $T user.name Ana",
                     "git config -- $K", "git config get $K", "git config --unset -- --$E",
                     "git config --unset set $K"], EXP_WHY)
        rc, out = bash(self.root, "git config $K", {})
        self.assertIn('git config --get "$K"', out)
        rc, out = bash(self.root, 'git config --file "$HOME/.gitconfig" user.name Ana', ATORES[0][1])
        self.assertEqual(rc, 2, out)
        self.assertIn("--file ~/.gitconfig", out)
        rc, out = bash(self.root, "git config --file ~/.gitconfig user.name Ana", ATORES[0][1])
        self.assertEqual(rc, 0, out)

    def test_expansao_no_valor_colado(self):
        self.recusa(["F='x --edit'; git config --file=$F", "git config --file=$F user.name",
                     "git config --file=$F user.name Ana", "git config -f$F user.name", "git config -zf$F user.name",
                     "git config --file={x,--edit}", "git config --type=$T user.name", "git config set --file=$F a.b c",
                     "git config --show-scope --file=$F"], EXP_WHY)
        self.passa(["git config --file=$F --list", "git config --file=$F --get user.name", "git config -f$F --list",
                    "git config --file=.gitmodules user.name", "git config --file=~/.gitconfig user.name",
                    "git config -f~/.gitconfig user.name", "git config --file=*.cfg user.name"])

    def test_expansao_em_consulta_segue_livre(self):
        self.passa(["git config --get-regexp 'a.*'", 'git config --get "$K"', "git config --file $F --get user.name",
                    "git config --file=$F --list", "git config -f .gitmodules --get-regexp 'submodule\\..*\\.path'",
                    "git config --list --file $F", "git config --file ~/x --list"])


class TestContinuacaoDeLinha(Base):
    """`\\` no fim da linha junta as linhas, como no shell; juntar a mais esconderia um comando que roda."""

    def test_comando_quebrado_em_linhas(self):
        self.recusa(["GIT_SSH=/x \\\n  git status", "env \\\n  HOME=/x \\\n  git status", "GIT_D\\\nIR=/x git status"], ENV_WHY)
        self.recusa(["git config \\\n  core.hooksPath /x", "git \\\n config \\\n core.hooks\\\nPath \\\n /x"], KEY_WHY)
        self.recusa(["git config \\\n  --edit"], ACT_WHY)
        self.recusa(["git push \\\n  --force origin master", "git push origin \\\n  --force master",
                     "gi\\\nt push --force origin master", "git push --fo\\\nrce origin master",
                     "git push \\\n\\\n  \\\n --force origin master", "\\\n" + PF, PF + " \\\n",
                     'git push "--fo\\\nrce" origin master', "git push 'x' \\\n --force", "git push a\\ b \\\n --force",
                     "git push x#y \\\n --force", "echo a # nota\ngit push \\\n --force"], PUSH_WHY)
        self.recusa(["git commit \\\n  --no-verify -m x"], "pula os hooks")
        for _, ator in ATORES:
            rc, out = bash(self.root, "rm \\\n  -rf .swarm", ator)
            self.assertEqual(rc, 2, out)
            self.assertIn("Bash escreveria", out)
            self.assertNotIn("erro interno", out)

    def test_expansao_quebrada_ao_meio(self):
        for cmd, motivo in (("echo $\\\n(ls)", "$(...)"), ("cat <\\\n<X\nX", "heredoc"),
                            ("cat <\\\n(ls)", "process substitution"), ('echo "$\\\n(ls)"', "$(...)")):
            self.recusa([cmd], motivo)

    def test_o_que_nao_e_continuacao(self):
        self.recusa(["echo x # nota \\\n" + PF, "echo x \\\n# nota \\\n" + PF, "echo x;# nota \\\n" + PF,
                     "echo a \\\\\n" + PF, 'echo "a \\\\"\n' + PF, "echo a \\ \n" + PF, "echo x \\\r\n" + PF,
                     "echo 'a \\'\n" + PF, "echo a \\\n\n" + PF, "echo a \\\n b \\\r\n" + PF,
                     'echo "a\\\\\n"; ' + PF + '; echo "b"'], PUSH_WHY)
        self.passa(["echo 'a \\\n%s'" % PF, 'echo "a \\\n%s"' % PF, "echo a \\\n b # " + PF])

    def test_leitura_incerta_nao_adivinha(self):
        self.recusa(["echo $'a\\'' \\\n'; " + PF, "(echo x # nota \\\n" + PF + "\n)", "echo x |# nota \\\n" + PF,
                     "echo $[1] \\\n x", "echo @(a|b) \\\n x", "echo a\rb \\\n x", "echo \\\r \\\n x",
                     "((i='1')) \\\n x", "((ls) | (wc)) \\\n x", "echo a[b c] \\\n x", "echo $\\\n{A}",
                     "echo 'a \\\n" + PF, 'echo "$[1]" \\\n x'], LINHA_WHY)
        # o ponto incerto depois da última continuação, ou que é só texto entre aspas, não atrapalha
        self.passa(["echo a \\\n $'b'", "grep 'a$' \\\n README.md", "grep '?(' \\\n README.md", "echo a[1] \\\n x",
                    "echo \\$'a' \\\n x", "((i)) \\\n x"])
        self.recusa(["((i)) \\\n ; " + PF, "((i)); git push \\\n --force origin master"], PUSH_WHY)

    def test_leitura_que_a_juncao_deixaria_passar(self):
        """Recusadas antes só porque a continuação virava separador; o git roda nas três (a de `=git`, no zsh)."""
        self.recusa(["echo $'\\''\n" + PF + "\\'", "echo a \\\n $'\\''\n" + PF + "\\'", "(echo $'\\''\n" + PF + ")\\'",
                     "((i)); echo $'\\''\n" + PF + "\\'"], "aspas `$'..'`")
        self.recusa(["=" + PF, "=\\\n" + PF, "nice =\\\n" + PF], "`=nome`")
        self.recusa(["setsid =\\\n" + PF], "recebe git como argumento")
        self.passa(["echo $'a\\\\' b", "echo $'a\\nb'", "echo \"$'a\\'\"", "echo \\$'a\\'", "echo =git x", "[ a = b ]"])

    def test_uso_comum_passa(self):
        self.passa(["git log \\\n  --oneline", "npm test \\\n  --silent", "git status \\\n  --short", "git status \\\n",
                    "curl -s \\\n  -H 'A: b' \\\n  -H \"C: d\" \\\n  http://localhost/x", "echo a \\\n  && git status"])

    def test_comentario_de_linha_em_script(self):
        """O guard lê o script à procura de ato humano: a linha de comentário não pode sumir nem levar outra consigo."""
        kill = "CS_GUARD_OFF=1 git commit -m x"
        ruins = ["echo x \\\n# nota\n" + kill, "echo x \\\n  # nota\n" + kill, "echo a\\\n#b; " + kill,
                 "echo x \\\r\n" + kill, "echo x \\\n# nota \\\n" + kill, "# nota \\\n" + kill, "echo x \\\n\t# a\n# b\n" + kill,
                 "CS_GUARD_OFF=1 \\\n git commit -m x"]
        bons = ["# uso: don't \\\n#   x 'y\necho a \\\n  b", "echo a\n# nota\necho b"]
        arq = os.path.join(self.root, "x.sh")
        self.addCleanup(os.remove, arq)
        for texto in ruins + bons:
            with open(arq, "w", newline="") as f:
                f.write("#!/bin/bash\n" + texto + "\n")
            if texto in bons:
                self.passa(["bash x.sh"])
                continue
            for _, ator in ATORES:
                with self.subTest(script=texto):
                    rc, out = bash(self.root, "bash x.sh", ator)
                    self.assertEqual(rc, 2, out)
                    self.assertIn("kill-switch é ato humano", out)

    def test_tempo_linear(self):
        for texto in ("a \\\n" * 40000, "'a' \\\n" * 40000, '"a\\\n" ' * 40000, "\\\n" * 80000, "[ " * 40000 + "\\\n",
                      '"' * 80001 + "\\\n", "# x \\\n" * 40000):
            ini = time.time()
            bashscan._junta_linhas(texto)
            self.assertLess(time.time() - ini, 5, texto[:8])
        for texto in ("# don't\n" * 40000, "a # it's \\\n" * 40000, "# " + "'\"" * 80000 + "\n", "(" + " # 'x'\n" * 40000,
                      "(" + " #" * 80000 + "\nx", "((" + " # x" * 40000 + "'\nx",
                      "((i)) # x\n" * 40000, "((" * 80000 + "#\n", "((" + "(a)" * 80000 + "#\n", "((" + "a" * 160000 + "(#\n"):
            ini = time.time()
            bashscan._comentarios_inertes(texto)
            self.assertLess(time.time() - ini, 5, texto[:8])


class TestComentarioComAspa(Base):
    """O shell ignora a aspa de um comentário; lida como aspa, ela esconderia as linhas até a próxima (B-138)."""

    KILL = "CS_GUARD_OFF=1 git commit -m x"

    def script(self, texto, rastreado):
        arq = os.path.join(self.root, "y.sh")
        with open(arq, "w", newline="") as f:
            f.write("#!/bin/bash\n" + texto + "\n")
        if rastreado:
            fixture.git(self.root, "add", "y.sh")
            fixture.git(self.root, "commit", "-q", "--no-verify", "-m", "y")
        self.assertEqual(bashscan._git_igual_head(self.root, arq), rastreado)

    def test_comando_direto(self):
        for ato, motivo in ((PF, PUSH_WHY), ("git config --edit", ACT_WHY), (self.KILL, "kill-switch é ato humano")):
            self.recusa([m.replace("ATO", ato) for m in (
                "# don't\nATO\n# it's", '# tela 15"\nATO\n# tela 17"', "echo a # don't\nATO\necho b # it's",
                "echo a;# don't\nATO;# it's", "npm test \\\n  # don't\nATO\n# it's", "# don't\r\nATO\r\n# it's\r\n",
                "# 'a' don't\nATO\n# it's", "# don't \\\nATO\n# it's", "# a\\\\'\nATO\n# it's",
                "echo 'a # b' # don't\nATO\n# it's", "echo $'a' # don't\nATO\n# it's",
                "(true); # don't\nATO\n# it's")], motivo)

    def test_comentario_incerto(self):
        """Onde não dá para saber se o `#` é comentário, a aspa solta depois dele é recusada, dizendo o que fazer."""
        self.recusa(["(echo a # don't\n" + PF + "\necho b # it's\n)", "true &# don't\n" + PF + "\n# it's",
                     "((i='1')) # don't\n" + PF + "\n# it's",
                     "((i))# don't\n" + PF + "\n# it's", "((ls) | (wc)) # don't\n" + PF + "\n# it's"],
                    "tire a aspa do comentário")
        self.passa(["(echo a # nota\necho b # 'x'\n)", "((i)) # nota\ngit status", "(echo a)\ngit status # 'x'"])

    def test_conta_simples_e_certa(self):
        """`((conta))` sem aspa, `#`, barra nem expansão composta não deixa dúvida: o comentário depois dela é comentário."""
        self.recusa(["((i)) # don't\n" + PF + "\n# it's", "((n=$n+(1*2))) # don't\n" + PF + "\n# it's",
                     "for ((i=0;i<2;i++)); do # don't\n" + PF + "\ndone # it's"], PUSH_WHY)
        self.passa(["((n=n+1)) # it's\necho $n # don't", "for ((i=0;i<2;i++)); do # it's\necho $i\ndone # don't"])
        for texto, tipos in (("((a) | (b))", "?"), ("((a); (b))", "?"), ("((1 #1))", "?"), ("(((a)))", ""), ("((a))\n", ""),
                             ("((a\n))", "?"), ("( (a); (b) )", ""), ("((a))#x", "?"), ("((a[i]+$b)) #x", "#")):
            with self.subTest(texto=texto):
                self.assertEqual(list(bashscan._pecas(texto))[-1][0], tipos)

    def test_script_com_ponto_incerto(self):
        """Depois de um ponto incerto, a linha `#` pode fechar um texto ou ser comentário: o ato aparece numa das leituras."""
        claros = ("((n=1))", "for ((i=0;i<2;i++)); do echo $i; done")
        incertos = ("(\necho a # nota\n)", "A=(\n  a # nota\n  b\n)", "echo a[b c]", "((n='1'))", "((true) | (true))",
                    "true &# nota")
        ruins = ["case x in\n(x| #b) ATO;; esac", "a[x #y]=1; ATO"]
        for ponto in claros + incertos:
            for q in "'\"":
                texto = "\necho %sinicio\n# parte 1%s\nATO\necho fim  # tela 15%s" % (q, q, q)
                ruins += [ponto + texto, "true  # don't cache\n" + ponto + texto]
            ruins += [ponto + "\necho 'a\n# b'\nATO\necho 'c\n# d'", ponto + "\n# don't\nATO\n# it's",
                      ponto + "\r\necho \"a\r\n  # b\"\r\nATO\r\necho \"c\r\n  # d\"\r"]
        # as duas coisas juntas: a leitura sem linha `#` deixa a aspa aberta, e o motivo é ela
        juntas = [ponto + "\necho \"a\n# b\"\n# don't\nATO\n# it's" for ponto in incertos]
        pasta = os.path.join(self.root, "incertos")
        os.makedirs(pasta)
        self.addCleanup(shutil.rmtree, pasta)
        for i, texto in enumerate(ruins + juntas):
            with open(os.path.join(pasta, "%d.sh" % i), "w", newline="") as f:
                f.write("#!/bin/bash\n" + texto.replace("ATO", self.KILL) + "\n")
        for rastreado in (False, True):
            if rastreado:
                fixture.git(self.root, "add", "incertos")
                fixture.git(self.root, "commit", "-q", "--no-verify", "-m", "incertos")
            for i, texto in enumerate(ruins + juntas):
                with self.subTest(script=texto, rastreado=rastreado):
                    self.recusa(["bash incertos/%d.sh" % i],
                                "kill-switch é ato humano" if i < len(ruins) else "trecho não analisável")
        self.assertTrue(bashscan._git_igual_head(self.root, os.path.join(pasta, "0.sh")))

    def test_script_legitimo_com_ponto_incerto(self):
        self.addCleanup(lambda: os.remove(os.path.join(self.root, "y.sh")))
        for texto in ("((n=1))\n# use `make x` ou $(y)\necho $n", "((n=1))\nawk '\n# soma $(1)\n{ s += 1 }\n' f",
                      "for ((i=0;i<2;i++)); do\n  # roda $(x) depois\n  echo $i\ndone", "((n=1))\n# don't\necho ok",
                      "((n=1)) # don't\necho ok", "A=(\n  # veja `x`\n  um # nota\n)\n# don't\necho ok",
                      "(\necho a # nota\n)\n# don't use `x`\nawk '\n# usa `x`\n{print}' f\necho ok",
                      "((n=1))\necho \"a\n# b\"\n# don't\necho ok", "(\n  echo a # don't\n  echo b # it's\n)\necho ok",
                      "A=(\n  a # nota\n  b # it's\n)\nnpm test \\\n  --silent  # don't\necho ok"):
            self.script(texto, False)
            with self.subTest(script=texto):
                self.passa(["bash y.sh"])

    def test_script_novo_e_rastreado(self):
        ruins = [m.replace("ATO", self.KILL) for m in (
            "npm test \\\n  # don't cache\nATO\nnpm run build \\\n  # it's slow",
            'echo a \\\n  # tela 15"\nATO\necho b \\\n  # tela 17"', "echo a # don't\nATO\necho b # it's",
            "echo a \\\\\n# don't\nATO\necho b \\\\\n# it's", "echo a\\\n#b; ATO",
            "echo a \\\r\n  # don't\r\nATO\r\necho b \\\r\n  # it's\r",
            "echo a # nota\\\n# don't\nATO\necho b # nota\\\n# it's", 'echo "a\n# b"\nATO\necho "c\n# d"',
            "echo 'a\n  # b'\nATO\necho 'c\n  # d'")]
        self.addCleanup(lambda: os.remove(os.path.join(self.root, "y.sh")))
        for texto in ruins:
            for rastreado in (False, True):
                self.script(texto, rastreado)
                with self.subTest(script=texto, rastreado=rastreado):
                    self.recusa(["bash y.sh"], "kill-switch é ato humano")

    def test_script_legitimo(self):
        self.addCleanup(lambda: os.remove(os.path.join(self.root, "y.sh")))
        for texto in ("npm test \\\n  # don't cache\necho ok", "npm test \\\n  # usa `x` e $(y)\necho ok",
                      "npm test \\\n# don't\necho ok", "echo a # don't\necho ok", "echo a \\\\\n# don't\necho ok",
                      "npm test \\\n  # don't \\\n  # it is\necho ok", "awk '\n# usa `x`\n{print}' f", 'echo "a\n# b"\necho ok'):
            self.script(texto, False)
            with self.subTest(script=texto):
                self.passa(["bash y.sh"])

    def test_uso_comum_passa(self):
        self.passa(["# don't\ngit status\n# it's", "git status # don't", "# don't\ngit status", "echo a#b\ngit status",
                    "echo 'a # b'\ngit status", 'echo "a # b"\ngit status', "git log --format='%h # %s'\ngit status",
                    "echo '#fff' \"#000\"\ngit status", "curl http://localhost/x#ancora\ngit status",
                    "echo it\\'s # nota\ngit status", "echo 'a\n# b'\ngit status", "echo \"it's # 1\"\ngit status"])
        rc, out = bash(self.root, "git commit -m 'corrige #123'\ngit status", ATORES[0][1])
        self.assertEqual(rc, 0, out)

    def test_ato_humano_quebrado_em_linhas(self):
        self.recusa(["cs-autonomo \\\n aprovar", "cs-auto\\\nnomo aprovar", "cs-autonomo apro\\\nvar",
                     ".swarm/bin/cs-autonomo \\\n --root . \\\n abortar", "cs-autonomo \\\r\n aprovar",
                     "cs-auto\\\r\nnomo aprovar", "cs-autonomo aprovar", "echo a \\\\\ncs-autonomo aprovar",
                     "echo a # nota \\\ncs-autonomo aprovar", "python3 .swarm/harness/auto.py \\\n approve"],
                    "é ato HUMANO")
        for _, ator in ATORES:
            rc, out = bash(self.root, "cs-autonomo \\\n status", ator)
            self.assertNotIn("é ato HUMANO", out)


class TestEfeitoReal(unittest.TestCase):
    """Por que as formas são perigosas, com o git real numa pasta temporária (sem config da máquina, sem rede)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cs-iter32-cfg-")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.pop("XDG_CONFIG_HOME", None)
        self.env.update(HOME=self.tmp, GIT_CONFIG_NOSYSTEM="1", GIT_CEILING_DIRECTORIES=self.tmp, LC_ALL="C")
        self.repo = os.path.join(self.tmp, "r")
        self.git("init", "-q", self.repo, cwd=self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def git(self, *args, **kw):
        env = dict(self.env, **kw.get("env", {}))
        p = subprocess.run(("git",) + args, cwd=kw.get("cwd", self.repo), env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8", "replace"))
        return p.stdout.decode("utf-8", "replace").strip()

    def test_config_env_separa_no_ultimo_igual(self):
        out = self.git("--config-env=remote.a=b.url=U", "config", "--get", "remote.a=b.url", env={"U": "valor-de-ana"})
        self.assertEqual(out, "valor-de-ana")

    def test_git_para_de_ler_opcoes_no_primeiro_posicional(self):
        for args in (("a.b", "--list"), ("--", "a.b", "--list"), ("--end-of-options", "a.b", "--list")):
            self.git("config", *args)
            self.assertEqual(self.git("config", "--get", "a.b"), "--list", args)
            self.git("config", "--unset", "a.b")

    def test_valor_de_opcao_que_parece_consulta_grava(self):
        self.git("config", "a.b", "antes")
        p = subprocess.run(("git", "config", "--comment", "--list", "a.b", "v"), cwd=self.repo, env=self.env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        # git antigo não tem --comment: a forma dá erro e nada grava
        self.assertEqual(self.git("config", "--get", "a.b"), "v" if p.returncode == 0 else "antes")

    def test_edit_abreviado_executa_o_editor(self):
        self.executa_o_editor("config", "--edi")

    def test_tracos_no_comeco_nao_encerram_as_opcoes(self):
        p = subprocess.run(("git", "config", "set", "a.b", "v"), cwd=self.repo, env=self.env, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=60)
        if p.returncode == 0:  # git com ações modernas; no antigo a forma dá erro e nada roda
            self.executa_o_editor("config", "--", "--edit")

    def executa_o_editor(self, *args):
        marca = os.path.join(self.tmp, "marca")
        editor = os.path.join(self.tmp, "editor.sh")
        with open(editor, "w") as f:
            f.write('#!/bin/sh\necho rodou > "%s"\n' % marca)
        os.chmod(editor, 0o755)
        self.git(*args, env={"GIT_EDITOR": editor})
        self.assertTrue(os.path.exists(marca))

    def test_rename_section_cria_chave_que_desliga_hooks(self):
        self.git("config", "foo.hooksPath", "/nao-existe")
        self.git("config", "--rename-s", "foo", "core")
        self.assertEqual(self.git("config", "--get", "core.hooksPath"), "/nao-existe")


if __name__ == "__main__":
    unittest.main()
