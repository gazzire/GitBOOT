"""GitBOOT: a tela local.

    python servidor.py           liga e mostra o link
    python servidor.py --abrir   liga e abre o link no Google Chrome
"""
import argparse
import json
import os
import secrets
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from equipe import Equipe
from historico import Historico
from parada import Executor, Parada
from rotinas import Relogio, Rotinas
from tarefas import AQUI, DADOS, Tarefas

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORTA = 8768


def chave_local(pasta):
    """Sem ela, nenhuma outra página aberta no navegador consegue dar ordens."""
    os.makedirs(pasta, exist_ok=True)
    arquivo = os.path.join(pasta, "chave.txt")
    if not os.path.exists(arquivo):
        with open(arquivo, "w", encoding="ascii") as f:
            f.write(secrets.token_urlsafe(24))
    with open(arquivo, encoding="ascii") as f:
        return f.read().strip()


def criar(pasta=DADOS, porta=PORTA):
    tarefas, chave = Tarefas(pasta), chave_local(pasta)
    parada = Parada(pasta)
    rotinas = Rotinas(pasta)
    historico = Historico(pasta)
    equipe = Equipe(pasta)

    class Tela(BaseHTTPRequestHandler):
        def _enviar(self, corpo, codigo=200, tipo="application/json"):
            self.send_response(codigo)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)

        def _json(self, dados, codigo=200):
            self._enviar(json.dumps(dados, ensure_ascii=False).encode("utf-8"), codigo)

        def _pode(self):
            certa = secrets.compare_digest(self.headers.get("X-Chave", "").encode(), chave.encode())
            if not certa:
                self._json({"erro": "chave errada: abra pelo link mostrado ao ligar"}, 401)
            return certa

        def _estado(self):
            return {"tarefas": tarefas.listar(), "parado": parada.parado(),
                    "rotinas": rotinas.listar(), "historico": historico.ultimos(),
                    "equipe": [{"nome": i["nome"], "papel": i["papel"]} for i in equipe.listar()]}

        def do_GET(self):
            if self.path == "/":
                with open(os.path.join(AQUI, "index.html"), "rb") as f:
                    return self._enviar(f.read(), tipo="text/html")
            if self.path != "/api/estado":
                return self._json({"erro": "não achei"}, 404)
            if self._pode():
                self._json(self._estado())

        def do_POST(self):
            if not self._pode():
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                if not 0 <= tamanho <= 10000:
                    raise ValueError("pedido grande demais")
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                if not self._ordem(self.path, dados):
                    return self._json({"erro": "não achei"}, 404)
                self._json(self._estado())
            except (KeyError, TypeError, ValueError) as e:
                self._json({"erro": f"pedido mal formado: {e}"}, 400)

        def _ordem(self, caminho, dados):
            if caminho == "/api/nova":
                historico.anotar("tarefa criada: " + tarefas.nova(dados["texto"])["texto"])
            elif caminho == "/api/marcar":
                t = tarefas.marcar(dados["id"], dados["feita"])
                historico.anotar(("tarefa feita: " if t["feita"] else "tarefa reaberta: ") + t["texto"])
            elif caminho == "/api/parar":
                parada.parar() if dados["parado"] else parada.liberar()
                historico.anotar("parado pela tela" if dados["parado"] else "liberado pela tela")
            else:
                return False
            return True

        def log_message(self, *args):
            pass

    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Tela)
    servidor.chave = chave
    servidor.relogio = Relogio(rotinas, Executor(parada), historico, cwd=AQUI)
    return servidor


def main():
    p = argparse.ArgumentParser(prog="servidor.py")
    p.add_argument("--porta", type=int, default=PORTA)
    p.add_argument("--abrir", action="store_true", help="abre o link no Google Chrome")
    a = p.parse_args()
    servidor = criar(porta=a.porta)
    link = f"http://127.0.0.1:{a.porta}/#chave={servidor.chave}"
    print(f"GitBOOT ligado: {link}", flush=True)
    if a.abrir and os.path.exists(CHROME):
        subprocess.Popen([CHROME, link])
    threading.Thread(target=servidor.relogio.rodar, daemon=True).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.relogio.fim.set()
        servidor.relogio.executor.encerrar()


if __name__ == "__main__":
    main()
