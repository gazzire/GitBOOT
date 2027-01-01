"""GitBOOT: lista de tarefas gravada no computador.

    python tarefas.py nova "renovar o token"
    python tarefas.py listar
    python tarefas.py feita 1
"""
import datetime
import json
import os
import sys
import threading

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.environ.get("GITBOOT_DADOS") or os.path.join(AQUI, "dados")


class Tarefas:
    def __init__(self, pasta=DADOS):
        os.makedirs(pasta, exist_ok=True)
        self.arquivo = os.path.join(pasta, "tarefas.json")
        self.trava = threading.RLock()

    def listar(self):
        with self.trava:
            if not os.path.exists(self.arquivo):
                return []
            with open(self.arquivo, encoding="utf-8") as f:
                return json.load(f)

    def _gravar(self, tarefas):
        temporario = self.arquivo + ".tmp"
        with open(temporario, "w", encoding="utf-8") as f:
            json.dump(tarefas, f, ensure_ascii=False, indent=2)
        os.replace(temporario, self.arquivo)

    def nova(self, texto):
        texto = str(texto).strip()
        if not texto or len(texto) > 2000:
            raise ValueError("texto vazio ou grande demais")
        with self.trava:
            tarefas = self.listar()
            t = {"id": max((x["id"] for x in tarefas), default=0) + 1, "texto": texto,
                 "feita": False, "criada": datetime.datetime.now().isoformat(timespec="seconds")}
            self._gravar(tarefas + [t])
        return t

    def marcar(self, numero, feita=True):
        with self.trava:
            tarefas = self.listar()
            for t in tarefas:
                if t["id"] == numero:
                    t["feita"] = bool(feita)
                    self._gravar(tarefas)
                    return t
        raise ValueError(f"não achei a tarefa {numero}")


def main(args):
    tarefas = Tarefas()
    try:
        if args[:1] == ["nova"] and len(args) > 1:
            print("criada", tarefas.nova(" ".join(args[1:]))["id"])
        elif args[:1] == ["feita"] and len(args) == 2:
            print("feita", tarefas.marcar(int(args[1]))["id"])
        elif args in ([], ["listar"]):
            for t in tarefas.listar():
                print(f"{t['id']:3} [{'x' if t['feita'] else ' '}] {t['texto']}")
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
