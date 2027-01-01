"""GitBOOT: o time de IAs, cada uma com nome e papel.

    python equipe.py nova revisora "revisar texto" -- claude -p
    python equipe.py listar
    python equipe.py apagar revisora

O que vem depois de -- é o comando que chama a IA. O pedido chega a ela
pela entrada padrão. Cadastrar é só por aqui, no terminal.
"""
import json
import os
import re
import sys

from tarefas import DADOS


class Equipe:
    def __init__(self, pasta=DADOS):
        os.makedirs(pasta, exist_ok=True)
        self.arquivo = os.path.join(pasta, "equipe.json")

    def listar(self):
        if not os.path.exists(self.arquivo):
            return []
        with open(self.arquivo, encoding="utf-8") as f:
            return json.load(f)

    def _gravar(self, ias):
        temporario = self.arquivo + ".tmp"
        with open(temporario, "w", encoding="utf-8") as f:
            json.dump(ias, f, ensure_ascii=False, indent=2)
        os.replace(temporario, self.arquivo)

    def achar(self, nome):
        for ia in self.listar():
            if ia["nome"].lower() == nome.lower():
                return ia
        raise ValueError(f"não há IA chamada {nome}")

    def nova(self, nome, papel, comando):
        if not re.fullmatch(r"[\w-]{1,30}", nome) or nome.lower() in ("geral", "todos"):
            raise ValueError("nome: até 30 letras, números, - ou _ (geral e todos são reservados)")
        if not str(papel).strip() or not comando:
            raise ValueError("falta o papel ou o comando")
        if any(ia["nome"].lower() == nome.lower() for ia in self.listar()):
            raise ValueError(f"{nome} já está no time")
        ia = {"nome": nome, "papel": str(papel).strip(), "comando": list(comando)}
        self._gravar(self.listar() + [ia])
        return ia

    def apagar(self, nome):
        ia = self.achar(nome)
        self._gravar([x for x in self.listar() if x != ia])


def main(args):
    equipe = Equipe()
    try:
        if args[:1] == ["nova"] and len(args) > 4 and args[3] == "--":
            print("no time:", equipe.nova(args[1], args[2], args[4:])["nome"])
        elif args[:1] == ["apagar"] and len(args) == 2:
            equipe.apagar(args[1])
            print("saiu do time")
        elif args in ([], ["listar"]):
            for ia in equipe.listar():
                print(f"{ia['nome']}: {ia['papel']} ({' '.join(ia['comando'])})")
        else:
            print(__doc__)
            return 2
    except ValueError as e:
        print("erro:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
