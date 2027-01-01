import tempfile
import unittest

from equipe import Equipe


class TesteEquipe(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.equipe = Equipe(pasta.name)

    def test_entra_acha_e_sai(self):
        self.equipe.nova("Revisora", "revisar texto", ["ia", "-p"])
        self.assertEqual(self.equipe.achar("revisora")["comando"], ["ia", "-p"])
        self.equipe.apagar("REVISORA")
        self.assertEqual(self.equipe.listar(), [])

    def test_recusa_nome_ruim_e_repetido(self):
        self.equipe.nova("a", "papel", ["x"])
        for nome, papel, comando in (("geral", "p", ["x"]), ("com espaço", "p", ["x"]),
                                     ("A", "p", ["x"]), ("b", " ", ["x"]), ("b", "p", [])):
            with self.assertRaises(ValueError):
                self.equipe.nova(nome, papel, comando)


if __name__ == "__main__":
    unittest.main()
