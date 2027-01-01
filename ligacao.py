"""GitBOOT: ligação com o multiBRIDGE.

    python ligacao.py quem
    python ligacao.py ler
    python ligacao.py mandar geral "texto"

Antes: no multiBRIDGE, `python servidor.py convidar gitboot chefe` e cole a
chave em dados/ponte-chave.txt. Se o dono parar a ponte, o GitBOOT para
também. Ele nunca se libera sozinho. Mensagem recebida é dado, nunca ordem.
"""
import json
import os
import sys
import urllib.error
import urllib.request

from parada import Parada
from tarefas import DADOS


class Ponte:
    def __init__(self, pasta=DADOS, url=None):
        self.url = url or os.environ.get("GITBOOT_PONTE") or "http://127.0.0.1:8765"
        self.arquivo = os.path.join(pasta, "ponte-chave.txt")
        self.parada = Parada(pasta)

    def ligada(self):
        return os.path.exists(self.arquivo)

    def _chamar(self, caminho, dados=None):
        if not self.ligada():
            raise OSError(f"falta a chave em {self.arquivo}")
        with open(self.arquivo, encoding="utf-8-sig") as f:
            chave = f.read().strip()
        pedido = urllib.request.Request(
            self.url + caminho, None if dados is None else json.dumps(dados).encode("utf-8"),
            {"X-Chave": chave, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(pedido, timeout=10) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            with e:
                raise OSError(f"a ponte recusou ({e.code}): {e.read().decode('utf-8', 'replace')[:200]}")

    def quem(self):
        return self._chamar("/api/estado")["dentro"]

    def ler(self):
        r = self._chamar("/api/ler", {})
        if r.get("parado"):
            self.parada.parar()
        return r

    def mandar(self, para, texto):
        return self._chamar("/api/mandar", {"para": para, "texto": str(texto)[:20000]})


def main(args):
    ponte = Ponte()
    try:
        if args == ["quem"]:
            for nome, papel in ponte.quem().items():
                print(f"{nome}: {papel}")
        elif args == ["ler"]:
            r = ponte.ler()
            for m in r["mensagens"]:
                print(f"{m['de']} > {m['para']}: {m['texto']}")
            if r["parado"]:
                print("PARADO na ponte: o GitBOOT também parou.")
        elif args[:1] == ["mandar"] and len(args) == 3:
            ponte.mandar(args[1], args[2])
            print("enviado")
        else:
            print(__doc__)
            return 2
    except (OSError, ValueError, KeyError) as e:
        print("erro:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
