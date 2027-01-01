"""GitBOOT: o que foi feito.

    python historico.py        mostra os 30 últimos
"""
import datetime
import json
import os
import sys

from tarefas import DADOS


class Historico:
    def __init__(self, pasta=DADOS):
        os.makedirs(pasta, exist_ok=True)
        self.arquivo = os.path.join(pasta, "historico.jsonl")

    def anotar(self, texto):
        linha = {"quando": datetime.datetime.now().isoformat(timespec="seconds"),
                 "texto": str(texto)[:300]}
        with open(self.arquivo, "a", encoding="utf-8") as f:
            f.write(json.dumps(linha, ensure_ascii=False) + "\n")

    def ultimos(self, quantos=30):
        """Do mais novo para o mais antigo. Linha estragada é pulada."""
        if not os.path.exists(self.arquivo):
            return []
        with open(self.arquivo, encoding="utf-8", errors="replace") as f:
            linhas = f.readlines()[-quantos:]
        itens = []
        for linha in reversed(linhas):
            try:
                itens.append(json.loads(linha))
            except ValueError:
                pass
        return itens


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for item in Historico().ultimos():
        print(item["quando"].replace("T", " "), item["texto"])
