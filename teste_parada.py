import os
import sys
import tempfile
import time
import unittest

from parada import Executor, Parada, Parado

DORME = [sys.executable, "-c", "import time; time.sleep(60)"]


class TesteParada(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = pasta.name
        self.parada = Parada(self.pasta)
        self.executor = Executor(self.parada, intervalo=0.05)
        self.addCleanup(self.executor.encerrar)

    def test_parar_encerra_o_que_esta_rodando(self):
        processo = self.executor.iniciar(DORME)
        Parada(self.pasta).parar()  # como se viesse de outro programa
        processo.wait(timeout=10)
        self.assertIsNotNone(processo.returncode)

    def test_parado_nao_inicia_ate_liberar(self):
        self.parada.parar()
        with self.assertRaises(Parado):
            self.executor.iniciar(DORME)
        self.parada.liberar()
        self.assertIsNone(self.executor.iniciar(DORME).poll())

    def test_encerra_tambem_os_filhos(self):
        sinal = os.path.join(self.pasta, "neto")
        neto = f"import time; time.sleep(2); open({sinal!r}, 'w').close()"
        pai = f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', {neto!r}]); time.sleep(60)"
        processo = self.executor.iniciar([sys.executable, "-c", pai])
        time.sleep(1)
        self.parada.parar()
        processo.wait(timeout=10)
        time.sleep(2.5)
        self.assertFalse(os.path.exists(sinal))


if __name__ == "__main__":
    unittest.main()
