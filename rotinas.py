"""GitBOOT: rotinas com horário marcado.

    python rotinas.py nova "cópia" --cada 60 -- python copia.py
    python rotinas.py nova "bom dia" --as 08:00 -- python aviso.py
    python rotinas.py listar
    python rotinas.py apagar 1

Quem roda é o servidor (python servidor.py). Criar é só por aqui, no
terminal: a tela não cria comando.
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import threading

from parada import Parado
from tarefas import DADOS


def _ler(caminho, vazio):
    if not os.path.exists(caminho):
        return vazio
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def _gravar(caminho, dados):
    temporario = caminho + ".tmp"
    with open(temporario, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    os.replace(temporario, caminho)


def vencida(rotina, ultima, agora):
    """Diz se já passou a hora de rodar."""
    base = datetime.datetime.fromisoformat(ultima or rotina["criada"])
    if "cada" in rotina:
        return agora - base >= datetime.timedelta(minutes=rotina["cada"])
    hora, minuto = map(int, rotina["as"].split(":"))
    marcada = agora.replace(hour=hora, minute=minuto, second=0, microsecond=0)
    return base < marcada <= agora


class Rotinas:
    def __init__(self, pasta=DADOS):
        os.makedirs(pasta, exist_ok=True)
        self.arquivo = os.path.join(pasta, "rotinas.json")
        # à parte: só o servidor grava, sem disputar com o terminal
        self.arquivo_ultimas = os.path.join(pasta, "rotinas-ultimas.json")

    def listar(self):
        return _ler(self.arquivo, [])

    def ultimas(self):
        return _ler(self.arquivo_ultimas, {})

    def nova(self, nome, comando, cada=None, as_=None, agora=None):
        if not str(nome).strip() or not comando:
            raise ValueError("falta o nome ou o comando")
        if (cada is None) == (as_ is None):
            raise ValueError("use --cada MINUTOS ou --as HH:MM")
        rotinas = self.listar()
        r = {"id": max((x["id"] for x in rotinas), default=0) + 1, "nome": str(nome).strip(),
             "comando": list(comando),
             "criada": (agora or datetime.datetime.now()).isoformat(timespec="seconds")}
        if cada is not None:
            if int(cada) < 1:
                raise ValueError("o intervalo mínimo é 1 minuto")
            r["cada"] = int(cada)
        else:
            r["as"] = datetime.datetime.strptime(as_, "%H:%M").strftime("%H:%M")
        _gravar(self.arquivo, rotinas + [r])
        return r

    def apagar(self, numero):
        rotinas = self.listar()
        resto = [r for r in rotinas if r["id"] != numero]
        if len(resto) == len(rotinas):
            raise ValueError(f"não achei a rotina {numero}")
        _gravar(self.arquivo, resto)
        ultimas = self.ultimas()
        if ultimas.pop(str(numero), None):
            _gravar(self.arquivo_ultimas, ultimas)

    def marcar_rodada(self, numero, quando):
        ultimas = self.ultimas()
        ultimas[str(numero)] = quando.isoformat(timespec="seconds")
        _gravar(self.arquivo_ultimas, ultimas)


class Relogio:
    """Olha de tempos em tempos e inicia o que venceu, sempre pelo Executor."""

    def __init__(self, rotinas, executor, historico=None, **opcoes):
        self.historico = historico
        self.rotinas = rotinas
        self.executor = executor
        self.opcoes = opcoes
        self.rodando = {}
        self.fim = threading.Event()

    def passo(self, agora=None):
        agora = agora or datetime.datetime.now()
        iniciadas = []
        if self.executor.parada.parado():
            return iniciadas
        ultimas = self.rotinas.ultimas()
        for r in self.rotinas.listar():
            anterior = self.rodando.get(r["id"])
            if anterior and anterior.poll() is None:
                continue
            if not vencida(r, ultimas.get(str(r["id"])), agora):
                continue
            self.rotinas.marcar_rodada(r["id"], agora)
            try:
                self.rodando[r["id"]] = self.iniciar(r)
                iniciadas.append(r["id"])
            except Parado:
                break
            except OSError as e:
                print(f"rotina {r['nome']}: {e}", file=sys.stderr)
        return iniciadas

    def iniciar(self, rotina):
        if not self.historico:
            return self.executor.iniciar(rotina["comando"], **self.opcoes)
        saida = tempfile.TemporaryFile()
        try:
            processo = self.executor.iniciar(
                rotina["comando"], stdin=subprocess.DEVNULL, stdout=saida, stderr=subprocess.STDOUT,
                env={**os.environ, "PYTHONIOENCODING": "utf-8"}, **self.opcoes)
        except Exception as e:
            saida.close()
            self.historico.anotar(f"{rotina['nome']}: não começou. {e}")
            raise
        self.historico.anotar(f"{rotina['nome']}: começou")
        threading.Thread(target=self._esperar, args=(rotina["nome"], processo, saida), daemon=True).start()
        return processo

    def _esperar(self, nome, processo, saida):
        codigo = processo.wait()
        with saida:
            saida.seek(max(saida.seek(0, os.SEEK_END) - 2000, 0))
            linhas = saida.read().decode("utf-8", "replace").strip().splitlines()
        ultima = linhas[-1].strip() if linhas else ""
        if self.executor.parada.parado():
            fim = "interrompida"
        else:
            fim = "terminou" if codigo == 0 else f"falhou (código {codigo})"
        self.historico.anotar(f"{nome}: {fim}. {ultima}" if ultima else f"{nome}: {fim}")

    def rodar(self, intervalo=5):
        while not self.fim.wait(intervalo):
            try:
                self.passo()
            except (OSError, ValueError, KeyError) as e:
                print(f"rotinas: {e}", file=sys.stderr)


def main(args):
    rotinas = Rotinas()
    try:
        if args[:1] == ["nova"] and "--" in args and args.index("--") == 4 and args[2] in ("--cada", "--as"):
            opcao = {"cada": args[3]} if args[2] == "--cada" else {"as_": args[3]}
            print("criada", rotinas.nova(args[1], args[5:], **opcao)["id"])
        elif args[:1] == ["apagar"] and len(args) == 2:
            rotinas.apagar(int(args[1]))
            print("apagada")
        elif args in ([], ["listar"]):
            for r in rotinas.listar():
                quando = f"a cada {r['cada']} min" if "cada" in r else f"às {r['as']}"
                print(f"{r['id']:3} {r['nome']} ({quando}): {' '.join(r['comando'])}")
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
