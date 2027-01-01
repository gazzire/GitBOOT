"""GitBOOT: parar tudo.

    python parada.py parar
    python parada.py liberar

Tudo que rodar sozinho tem de ser iniciado por Executor.iniciar.
"""
import os
import signal
import subprocess
import sys
import threading
import time

from tarefas import DADOS


class Parado(Exception):
    pass


class Parada:
    """O arquivo existe = parado. Vale para todos os programas do GitBOOT."""

    def __init__(self, pasta=DADOS):
        os.makedirs(pasta, exist_ok=True)
        self.arquivo = os.path.join(pasta, "PARADO")

    def parado(self):
        return os.path.exists(self.arquivo)

    def parar(self):
        open(self.arquivo, "w").close()

    def liberar(self):
        if self.parado():
            os.remove(self.arquivo)


def matar(processo):
    """Encerra o processo e os filhos dele."""
    if processo.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(processo.pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.killpg(processo.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    processo.wait(timeout=10)


class Executor:
    def __init__(self, parada, intervalo=0.2):
        self.parada = parada
        self.intervalo = intervalo
        self.vivos = []

    def iniciar(self, comando, **opcoes):
        if self.parada.parado():
            raise Parado("parado pelo dono")
        processo = subprocess.Popen(comando, start_new_session=os.name != "nt", **opcoes)
        self.vivos.append(processo)
        threading.Thread(target=self._vigiar, args=(processo,), daemon=True).start()
        return processo

    def _vigiar(self, processo):
        # pega a ordem de parada dada por outro programa, como o terminal
        while processo.poll() is None:
            if self.parada.parado():
                matar(processo)
                break
            time.sleep(self.intervalo)
        if processo in self.vivos:
            self.vivos.remove(processo)

    def encerrar(self):
        for processo in list(self.vivos):
            matar(processo)


if __name__ == "__main__":
    if sys.argv[1:] == ["parar"]:
        Parada().parar()
        print("parado")
    elif sys.argv[1:] == ["liberar"]:
        Parada().liberar()
        print("liberado")
    else:
        print(__doc__)
        sys.exit(2)
