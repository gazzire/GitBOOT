import sys
import tempfile
import threading
import time
import unittest

from chefe import Chefe, escolher
from parada import Parado

ECO = [sys.executable, "-c",
       "import sys; sys.stdin.reconfigure(encoding='utf-8'); print(sys.stdin.read())"]


class TesteChefe(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(pasta.cleanup)
        self.chefe = Chefe(pasta.name)
        self.addCleanup(self.chefe.executor.encerrar)

    def test_escolhe_pelo_papel(self):
        ias = [{"nome": "coder", "papel": "programar"}, {"nome": "ana", "papel": "revisar texto"}]
        self.assertEqual(escolher(ias, "Revisar o texto do site")["nome"], "ana")
        self.assertEqual(escolher(ias, "bom dia")["nome"], "coder")
        with self.assertRaises(ValueError):
            escolher([], "x")

    def test_o_pedido_chega_pela_entrada_e_fica_anotado(self):
        self.chefe.equipe.nova("ana", "revisar", ECO)
        nome, resposta = self.chefe.pedir("confira a lição")
        self.assertEqual(nome, "ana")
        self.assertIn("confira a lição", resposta)
        self.assertEqual(self.chefe.historico.ultimos()[0]["texto"], "chefe: ana respondeu")

    def test_resposta_sem_codigos_de_terminal_nem_avisos(self):
        codigo = ("import sys; sys.stderr.write('carregando'); "
                  "sys.stdout.write(chr(27) + '[?25l' + chr(27) + '[2K' + 'pronto' + chr(27) + '[?25h')")
        self.chefe.equipe.nova("ana", "revisar", [sys.executable, "-c", codigo])
        self.assertEqual(self.chefe.pedir("x")[1], "pronto")

    def test_parar_encerra_a_ia(self):
        self.chefe.equipe.nova("ana", "revisar", [sys.executable, "-c", "import time; time.sleep(60)"])
        threading.Timer(1, self.chefe.parada.parar).start()
        inicio = time.time()
        with self.assertRaises(Parado):
            self.chefe.pedir("x")
        self.assertLess(time.time() - inicio, 30)
        with self.assertRaises(Parado):
            self.chefe.pedir("x")

    def test_falha_e_prazo(self):
        self.chefe.equipe.nova("ruim", "falhar", [sys.executable, "-c", "raise SystemExit(2)"])
        with self.assertRaises(OSError):
            self.chefe.pedir("x", "ruim")
        self.chefe.equipe.nova("lenta", "demorar", [sys.executable, "-c", "import time; time.sleep(60)"])
        self.chefe.prazo = 1
        with self.assertRaises(OSError):
            self.chefe.pedir("x", "lenta")


if __name__ == "__main__":
    unittest.main()
