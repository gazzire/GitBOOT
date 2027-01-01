import os
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import vigia


class TesteVigia(unittest.TestCase):
    def setUp(self):
        self.dados = self.pasta()

    def pasta(self):
        p = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(p.cleanup)
        return p.name

    def escrever(self, caminho, texto):
        with open(caminho, "w") as f:
            f.write(texto)

    def test_pasta(self):
        alvo = self.pasta()
        self.assertEqual(vigia.ver(alvo, self.dados), "primeira")
        self.assertEqual(vigia.ver(alvo, self.dados), "igual")
        self.escrever(os.path.join(alvo, "a.txt"), "oi")
        self.assertEqual(vigia.ver(alvo, self.dados), "mudou")

    def test_site_e_erro_nao_apaga_a_marca(self):
        pagina = [b"um"]

        class Pagina(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Length", str(len(pagina[0])))
                self.end_headers()
                self.wfile.write(pagina[0])

            def log_message(self, *args):
                pass

        s = ThreadingHTTPServer(("127.0.0.1", 0), Pagina)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        alvo = f"http://127.0.0.1:{s.server_port}/"
        self.assertEqual(vigia.ver(alvo, self.dados), "primeira")
        pagina[0] = b"dois"
        self.assertEqual(vigia.ver(alvo, self.dados), "mudou")
        s.shutdown()
        s.server_close()
        with self.assertRaises(OSError):
            vigia.ver(alvo, self.dados)
        self.assertEqual(len(os.listdir(self.dados)), 1)

    def test_repositorio(self):
        origem = self.pasta()
        g = ["git", "-C", origem, "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(g + ["init", "-q"], check=True)
        subprocess.run(g + ["commit", "-q", "--allow-empty", "-m", "um"], check=True)
        antes = vigia._repositorio(origem)
        subprocess.run(g + ["commit", "-q", "--allow-empty", "-m", "dois"], check=True)
        self.assertNotEqual(antes, vigia._repositorio(origem))

    def test_tipos(self):
        self.assertEqual(vigia.tipo("https://github.com/dono/nome"), "repositorio")
        self.assertEqual(vigia.tipo("https://exemplo.test/pagina"), "site")
        with self.assertRaises(ValueError):
            vigia.tipo("file:///etc/passwd")


if __name__ == "__main__":
    unittest.main()
