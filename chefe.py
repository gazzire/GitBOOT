"""GitBOOT: o chefe de gabinete.

    python chefe.py pedir "revisar o texto do site"
    python chefe.py pedir --para revisora "revisar o texto do site"

Ele escolhe uma IA do time, chama, mostra a resposta e anota. Sem --para,
escolhe pelas palavras do pedido que aparecem no papel (não é uma IA que
decide). A resposta é só texto: nada dela é executado. Se o multiBRIDGE
estiver ligado, a resposta vai para o canal geral.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

from equipe import Equipe
from historico import Historico
from ligacao import Ponte
from parada import Executor, Parada, Parado
from tarefas import AQUI, DADOS

PRAZO = 600
# códigos de cor e cursor que programas de terminal misturam ao texto
CODIGOS = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


def limpar(dados):
    return CODIGOS.sub("", dados.decode("utf-8", "replace")).strip()


def palavras(texto):
    # as 5 primeiras letras: "revisar" e "revisora" contam como a mesma
    return {p[:5] for p in re.findall(r"\w{4,}", texto.lower())}


def escolher(ias, pedido):
    if not ias:
        raise ValueError("o time está vazio: cadastre com equipe.py")
    do_pedido = palavras(pedido)
    return max(ias, key=lambda ia: len(do_pedido & palavras(ia["nome"] + " " + ia["papel"])))


class Chefe:
    def __init__(self, pasta=DADOS, prazo=PRAZO):
        self.equipe = Equipe(pasta)
        self.historico = Historico(pasta)
        self.parada = Parada(pasta)
        self.executor = Executor(self.parada)
        self.ponte = Ponte(pasta)
        self.prazo = prazo

    def pedir(self, pedido, para=None, extra=""):
        pedido = str(pedido).strip()
        if not pedido:
            raise ValueError("pedido vazio")
        if self.ponte.ligada():
            try:
                self.ponte.ler()  # pega a parada dada na ponte
            except (OSError, ValueError) as e:
                self.historico.anotar(f"ponte: {e}")
        ia = self.equipe.achar(para) if para else escolher(self.equipe.listar(), pedido)
        texto = f"Você é {ia['nome']}. Seu papel: {ia['papel']}.\n\nPedido do dono:\n{pedido}\n{extra}"
        resposta = self._chamar(ia, texto)
        if self.ponte.ligada() and resposta:
            try:
                self.ponte.mandar("geral", f"[{ia['nome']}] {resposta}")
            except (OSError, ValueError) as e:
                self.historico.anotar(f"ponte: {e}")
        return ia["nome"], resposta

    def _chamar(self, ia, texto):
        comando = [shutil.which(ia["comando"][0]) or ia["comando"][0], *ia["comando"][1:]]
        with tempfile.TemporaryFile() as entrada, tempfile.TemporaryFile() as saida, \
                tempfile.TemporaryFile() as erros:
            entrada.write(texto.encode("utf-8"))
            entrada.seek(0)
            processo = self.executor.iniciar(
                comando, stdin=entrada, stdout=saida, stderr=erros, cwd=AQUI,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            self.historico.anotar(f"chefe: pedi a {ia['nome']}")
            try:
                codigo = processo.wait(self.prazo)
            except (subprocess.TimeoutExpired, KeyboardInterrupt) as e:
                self.executor.encerrar()
                self.historico.anotar(f"chefe: {ia['nome']} interrompida")
                raise OSError(f"{ia['nome']} foi interrompida ({type(e).__name__})")
            saida.seek(0)
            resposta = limpar(saida.read())
            erros.seek(0)
            erro = limpar(erros.read())
        if self.parada.parado():
            self.historico.anotar(f"chefe: {ia['nome']} interrompida")
            raise Parado("parado pelo dono")
        if codigo:
            self.historico.anotar(f"chefe: {ia['nome']} falhou (código {codigo})")
            raise OSError(f"{ia['nome']} falhou: {(erro or resposta)[-300:]}")
        self.historico.anotar(f"chefe: {ia['nome']} respondeu")
        return resposta


def main(args):
    para = None
    if args[:2] and args[:1] == ["pedir"] and args[1] == "--para" and len(args) > 3:
        para, args = args[2], ["pedir", *args[3:]]
    if args[:1] != ["pedir"] or len(args) < 2:
        print(__doc__)
        return 2
    try:
        nome, resposta = Chefe().pedir(" ".join(args[1:]), para)
        print(f"{nome}:\n{resposta}")
    except Parado as e:
        print("erro:", e, "(solte com: python parada.py liberar)")
        return 1
    except (ValueError, OSError) as e:
        print("erro:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
