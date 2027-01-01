import datetime
import sys
import tempfile
import unittest

from parada import Executor, Parada
from rotinas import Relogio, Rotinas, vencida

D = datetime.datetime
NADA = [sys.executable, "-c", "pass"]


class TesteRotinas(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.rotinas = Rotinas(pasta.name)
        self.parada = Parada(pasta.name)
        self.executor = Executor(self.parada, intervalo=0.05)
        self.addCleanup(self.executor.encerrar)
        self.relogio = Relogio(self.rotinas, self.executor)

    def test_quando_vence(self):
        cada = {"cada": 10, "criada": "2027-01-01T08:00:00"}
        self.assertFalse(vencida(cada, None, D(2027, 1, 1, 8, 9)))
        self.assertTrue(vencida(cada, None, D(2027, 1, 1, 8, 10)))
        diaria = {"as": "09:00", "criada": "2027-01-01T10:00:00"}
        self.assertFalse(vencida(diaria, None, D(2027, 1, 1, 11, 0)))
        self.assertTrue(vencida(diaria, None, D(2027, 1, 2, 9, 0)))
        self.assertFalse(vencida(diaria, "2027-01-02T09:00:00", D(2027, 1, 2, 12, 0)))

    def test_roda_uma_vez_quando_vence(self):
        self.rotinas.nova("x", NADA, cada=1, agora=D(2027, 1, 1, 8, 0))
        self.assertEqual(self.relogio.passo(D(2027, 1, 1, 8, 1)), [1])
        self.relogio.rodando[1].wait(timeout=10)
        self.assertEqual(self.relogio.passo(D(2027, 1, 1, 8, 1)), [])

    def test_parado_nao_roda(self):
        self.rotinas.nova("x", NADA, cada=1, agora=D(2027, 1, 1, 8, 0))
        self.parada.parar()
        self.assertEqual(self.relogio.passo(D(2027, 1, 1, 9, 0)), [])

    def test_recusa_pedido_errado_e_apaga(self):
        for opcoes in ({}, {"cada": 0}, {"as_": "25:00"}, {"cada": 1, "as_": "08:00"}):
            with self.assertRaises(ValueError):
                self.rotinas.nova("x", NADA, **opcoes)
        self.rotinas.nova("x", NADA, as_="8:05")
        self.assertEqual(self.rotinas.listar()[0]["as"], "08:05")
        self.rotinas.apagar(1)
        self.assertEqual(self.rotinas.listar(), [])


if __name__ == "__main__":
    unittest.main()
