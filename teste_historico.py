import datetime
import sys
import tempfile
import time
import unittest

from historico import Historico
from parada import Executor, Parada
from rotinas import Relogio, Rotinas


class TesteHistorico(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(pasta.cleanup)
        self.historico = Historico(pasta.name)
        self.rotinas = Rotinas(pasta.name)
        self.parada = Parada(pasta.name)
        executor = Executor(self.parada, intervalo=0.05)
        self.addCleanup(executor.encerrar)
        self.relogio = Relogio(self.rotinas, executor, historico=self.historico)

    def rodar(self, codigo):
        antes = datetime.datetime(2027, 1, 1, 8, 0)
        self.rotinas.nova("x", [sys.executable, "-c", codigo], cada=1, agora=antes)
        self.relogio.passo(antes + datetime.timedelta(minutes=1))

    def esperar(self, trecho):
        for _ in range(200):
            textos = [i["texto"] for i in self.historico.ultimos()]
            if any(trecho in t for t in textos):
                return textos
            time.sleep(0.05)
        self.fail(f"não apareceu: {trecho}")

    def test_anota_inicio_fim_e_ultima_linha(self):
        self.rodar("print('um'); print('mudou: café')")
        textos = self.esperar("terminou")
        self.assertEqual(textos[0], "x: terminou. mudou: café")
        self.assertEqual(textos[1], "x: começou")

    def test_anota_falha(self):
        self.rodar("raise SystemExit(3)")
        self.esperar("x: falhou (código 3)")

    def test_anota_parada(self):
        self.rodar("import time; time.sleep(60)")
        self.parada.parar()
        self.esperar("x: interrompida")

    def test_mais_novo_primeiro_e_pula_linha_estragada(self):
        self.historico.anotar("um")
        with open(self.historico.arquivo, "a", encoding="utf-8") as f:
            f.write("{quebrada\n")
        self.historico.anotar("dois")
        self.assertEqual([i["texto"] for i in self.historico.ultimos()], ["dois", "um"])


if __name__ == "__main__":
    unittest.main()
