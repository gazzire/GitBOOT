import tempfile
import unittest

from tarefas import Tarefas


class TesteTarefas(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = pasta.name
        self.t = Tarefas(self.pasta)

    def test_cria_marca_e_continua_gravada(self):
        self.t.nova("  ligar  ")
        self.t.nova("comprar café")
        self.t.marcar(1)
        lidas = Tarefas(self.pasta).listar()
        self.assertEqual([(x["id"], x["texto"], x["feita"]) for x in lidas],
                         [(1, "ligar", True), (2, "comprar café", False)])

    def test_recusa_vazia_e_numero_errado(self):
        with self.assertRaises(ValueError):
            self.t.nova("   ")
        with self.assertRaises(ValueError):
            self.t.marcar(9)


if __name__ == "__main__":
    unittest.main()
