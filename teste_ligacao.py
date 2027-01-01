import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ligacao import Ponte


class TesteLigacao(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.parado = False
        self.recebidos = []
        teste = self

        class Falsa(BaseHTTPRequestHandler):
            def do_POST(self):
                corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.headers["X-Chave"] != "certa":
                    codigo, r = 401, {"erro": "chave errada"}
                else:
                    teste.recebidos.append((self.path, corpo))
                    codigo, r = 200, {"parado": teste.parado, "mensagens": []}
                saida = json.dumps(r).encode()
                self.send_response(codigo)
                self.send_header("Content-Length", str(len(saida)))
                self.end_headers()
                self.wfile.write(saida)

            def log_message(self, *args):
                pass

        s = ThreadingHTTPServer(("127.0.0.1", 0), Falsa)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        self.ponte = Ponte(pasta.name, f"http://127.0.0.1:{s.server_port}")

    def chave(self, texto):
        with open(self.ponte.arquivo, "w") as f:
            f.write(texto + "\n")

    def test_manda_com_a_chave(self):
        self.chave("certa")
        self.ponte.mandar("geral", "oi")
        self.assertEqual(self.recebidos, [("/api/mandar", {"para": "geral", "texto": "oi"})])

    def test_parada_da_ponte_para_o_gitboot(self):
        self.chave("certa")
        self.ponte.ler()
        self.assertFalse(self.ponte.parada.parado())
        self.parado = True
        self.ponte.ler()
        self.parado = False
        self.ponte.ler()
        self.assertTrue(self.ponte.parada.parado())

    def test_sem_chave_ou_chave_errada(self):
        with self.assertRaises(OSError):
            self.ponte.ler()
        self.chave("errada")
        with self.assertRaises(OSError):
            self.ponte.ler()


if __name__ == "__main__":
    unittest.main()
