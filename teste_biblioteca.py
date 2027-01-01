import os
import tempfile
import unittest

from biblioteca import buscar


class TesteBiblioteca(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = pasta.name

    def test_chama_o_porteiro(self):
        with open(os.path.join(self.pasta, "porteiro.py"), "w") as f:
            f.write("import sys\nprint('achei:', *sys.argv[1:])\n")
        self.assertEqual(buscar("vigiar site", self.pasta), "achei: buscar vigiar site")
        with self.assertRaises(ValueError):
            buscar("  ", self.pasta)

    def test_sem_biblioteca(self):
        with self.assertRaises(OSError):
            buscar("x", self.pasta)


if __name__ == "__main__":
    unittest.main()
