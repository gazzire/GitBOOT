"""GitBOOT: vigia de site, pasta ou repositório.

    python vigia.py ver ALVO                 olha uma vez e diz se mudou
    python vigia.py nova ALVO --cada 60      cria a rotina que fica olhando

ALVO: uma pasta, um endereço http(s) ou um repositório
(https://github.com/dono/nome ou endereço terminado em .git).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

from rotinas import Rotinas
from tarefas import DADOS

PULAR = {".git", "__pycache__", "node_modules", "dados"}
LIMITE = 5_000_000


def tipo(alvo):
    if os.path.isdir(alvo):
        return "pasta"
    if re.fullmatch(r"https?://github\.com/[\w.-]+/[\w.-]+/?|https?://\S+\.git", alvo):
        return "repositorio"
    if re.match(r"https?://", alvo):
        return "site"
    raise ValueError(f"não é pasta nem endereço http: {alvo}")


def _pasta(alvo):
    partes = []
    for raiz, pastas, arquivos in os.walk(alvo):
        pastas[:] = sorted(p for p in pastas if p not in PULAR)
        for nome in sorted(arquivos):
            caminho = os.path.join(raiz, nome)
            try:
                s = os.stat(caminho)
            except OSError:
                continue
            partes.append(f"{os.path.relpath(caminho, alvo)}|{s.st_size}|{s.st_mtime_ns}")
    return "\n".join(partes).encode("utf-8", "surrogateescape")


def _site(alvo):
    pedido = urllib.request.Request(alvo, headers={"User-Agent": "GitBOOT"})
    with urllib.request.urlopen(pedido, timeout=20) as r:
        return r.read(LIMITE)


def _repositorio(alvo):
    r = subprocess.run(["git", "ls-remote", "--heads", "--tags", "--", alvo], capture_output=True,
                       timeout=60, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if r.returncode:
        raise OSError(r.stderr.decode("utf-8", "replace").strip()[:200])
    return r.stdout


def marca(alvo):
    conteudo = {"pasta": _pasta, "site": _site, "repositorio": _repositorio}[tipo(alvo)](alvo)
    return hashlib.sha256(conteudo).hexdigest()


def ver(alvo, pasta=DADOS):
    """'primeira', 'igual' ou 'mudou'. Se der erro, guarda a marca antiga."""
    os.makedirs(pasta, exist_ok=True)
    arquivo = os.path.join(pasta, "vigia-" + hashlib.sha256(alvo.encode()).hexdigest()[:16] + ".json")
    nova = marca(alvo)
    antiga = None
    if os.path.exists(arquivo):
        with open(arquivo, encoding="utf-8") as f:
            antiga = json.load(f)["marca"]
    with open(arquivo, "w", encoding="utf-8") as f:
        json.dump({"alvo": alvo, "marca": nova}, f, ensure_ascii=False)
    return "primeira" if antiga is None else "igual" if antiga == nova else "mudou"


def main(args):
    try:
        if args[:1] == ["ver"] and len(args) == 2:
            print(f"{ver(args[1])}: {args[1]}")
        elif args[:1] == ["nova"] and len(args) == 4 and args[2] == "--cada":
            alvo = os.path.abspath(args[1]) if os.path.isdir(args[1]) else args[1]
            tipo(alvo)
            comando = [sys.executable, os.path.abspath(__file__), "ver", alvo]
            print("criada a rotina", Rotinas().nova(f"vigia {alvo}", comando, cada=args[3])["id"])
        else:
            print(__doc__)
            return 2
    except (ValueError, OSError, subprocess.TimeoutExpired) as e:
        print("erro:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
