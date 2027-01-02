![GitBOOT](capa-gitboot-grande.gif)

# GitBOOT

[Português](README.pt-BR.md)

Your own assistant, on your own computer. You give the order, you can stop everything.

It is meant for three things:

- **Continuous work:** jobs that run on their own, watching, routines and follow up.
- **Personal tasks:** what you ask for day to day, kept in one place.
- **A team of AIs:** several AIs, each with a name and a role, coordinated by a chief of staff.

Early stage. Only what is listed below works today.

## What works

- **Task list** saved on your computer, Python only: `python tarefas.py nova "call the bank"`, `python tarefas.py listar`, `python tarefas.py feita 1`.
- **Local screen** in the browser: `python servidor.py --abrir`. It only answers on this computer and only with the key in the link.
- **Stop everything**, by button or `python parada.py parar` (`liberar` to release). Programs started by GitBOOT are closed, children included, and nothing new starts.
- **Routines** every N minutes or at a set time: `python rotinas.py nova "backup" --cada 60 -- python backup.py` (or `--as 08:00`). They run while `servidor.py` is on, and stop with everything else. Commands are created only in the terminal, never from the screen.
- **Watch** a folder, a web page or a git repository: `python vigia.py ver TARGET` says whether it changed; `python vigia.py nova TARGET --cada 60` keeps looking. Pages with content that changes on every visit will always show as changed.
- **History** of tasks, stops and routine runs, with the last line each routine printed: on the screen or `python historico.py`. It stays on your computer; do not let a routine print passwords.
- **Team** of AIs, each with a name, a role and the command that calls it: `python equipe.py nova reviewer "review text" -- claude -p`. Registered only in the terminal.
- **[multiBRIDGE](https://github.com/gazzire/multiBRIDGE)** link: invite `gitboot` there, paste its key into `dados/ponte-chave.txt`, then `python ligacao.py quem`, `ler`, `mandar`. Stopping the bridge stops GitBOOT on the next read.
- **Chief of staff**: `python chefe.py pedir "review the site text"` picks an AI by the words in its role (or `--para NAME`), calls it, prints the answer and records it. The answer is never executed. The AI runs with whatever permissions its own command has.
- **Library** search in [Alexandria](https://github.com/gazzire/Alexandria-Biblioteca), cloned next to this folder: `python biblioteca.py buscar postgres`.

## Start
On Windows, double click `abrir.bat`: it turns GitBOOT on and opens the screen in Google Chrome. Closing that window turns it off.
