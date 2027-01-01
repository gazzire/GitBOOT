import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from servidor import criar


class TesteServidor(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.s = criar(pasta.name, porta=0)
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.addCleanup(self.s.server_close)
        self.addCleanup(self.s.shutdown)

    def pedir(self, caminho, dados=None, chave=None):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.s.server_port}{caminho}",
            None if dados is None else json.dumps(dados).encode(),
            {"X-Chave": self.s.chave if chave is None else chave})
        try:
            with urllib.request.urlopen(pedido, timeout=5) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read()

    def test_cria_e_marca_pela_tela(self):
        self.pedir("/api/nova", {"texto": "teste"})
        codigo, corpo = self.pedir("/api/marcar", {"id": 1, "feita": True})
        self.assertEqual(codigo, 200)
        self.assertTrue(json.loads(corpo)["tarefas"][0]["feita"])

    def test_parar_e_liberar_pela_tela(self):
        self.assertTrue(json.loads(self.pedir("/api/parar", {"parado": True})[1])["parado"])
        self.assertFalse(json.loads(self.pedir("/api/parar", {"parado": False})[1])["parado"])

    def test_sem_chave_nao_entra(self):
        self.assertEqual(self.pedir("/api/estado", chave="")[0], 401)
        self.assertEqual(self.pedir("/api/nova", {"texto": "x"}, chave="errada")[0], 401)
        self.assertEqual(json.loads(self.pedir("/api/estado")[1])["tarefas"], [])

    def test_pagina_abre_e_pedido_ruim_e_recusado(self):
        self.assertIn(b"GitBOOT", self.pedir("/", chave="")[1])
        self.assertEqual(self.pedir("/api/nova", {})[0], 400)
        self.assertEqual(self.pedir("/api/nada", {})[0], 404)


if __name__ == "__main__":
    unittest.main()
