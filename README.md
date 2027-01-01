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
- **Stop everything**, by button or `python parada.py parar` (`liberar` to release). Programs started by GitBOOT are closed, children included, and nothing new starts. Nothing runs on its own yet.
