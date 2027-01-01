"""GitBOOT: consulta à biblioteca Alexandria.

    python biblioteca.py buscar postgres

Usa o porteiro.py de uma cópia de github.com/gazzire/Alexandria-Biblioteca,
por padrão na pasta ao lado desta (mude com GITBOOT_BIBLIOTECA).
"""
import os
import subprocess
import sys

from tarefas import AQUI


def pasta_da_biblioteca():
    return os.environ.get("GITBOOT_BIBLIOTECA") or os.path.join(os.path.dirname(AQUI), "Alexandria-Biblioteca")


def buscar(termos, pasta=None):
    porteiro = os.path.join(pasta or pasta_da_biblioteca(), "porteiro.py")
    if not os.path.exists(porteiro):
        raise OSError(f"não achei a biblioteca em {os.path.dirname(porteiro)}")
    if not termos.strip():
        raise ValueError("diga o que procurar")
    r = subprocess.run([sys.executable, porteiro, "buscar", termos], capture_output=True, timeout=120,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode:
        raise OSError(r.stderr.decode("utf-8", "replace").strip()[-300:])
    return r.stdout.decode("utf-8", "replace").strip()


def main(args):
    if args[:1] != ["buscar"] or len(args) < 2:
        print(__doc__)
        return 2
    try:
        print(buscar(" ".join(args[1:])))
    except (ValueError, OSError, subprocess.TimeoutExpired) as e:
        print("erro:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
