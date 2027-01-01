import os
import unittest

from tarefas import AQUI


class TesteAbrir(unittest.TestCase):
    def test_abre_a_tela_na_propria_pasta(self):
        with open(os.path.join(AQUI, "abrir.bat"), encoding="ascii") as f:
            texto = f.read()
        self.assertIn('cd /d "%~dp0"', texto)
        self.assertIn("python servidor.py --abrir", texto)


if __name__ == "__main__":
    unittest.main()
