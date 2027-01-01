# GitBOOT

[English](README.md)

Seu assistente, no seu computador. Você manda, você para tudo.

Ele é pensado para três usos:

- **Trabalho contínuo:** tarefas que rodam sozinhas, vigia, rotina e acompanhamento.
- **Tarefas pessoais:** o que você pede no dia a dia, num lugar só.
- **Time de IAs:** várias IAs, cada uma com nome e papel, coordenadas por um chefe de gabinete.

Projeto no começo. Só funciona o que está listado abaixo.

## O que já funciona

- **Lista de tarefas** gravada no seu computador, só com Python: `python tarefas.py nova "ligar no banco"`, `python tarefas.py listar`, `python tarefas.py feita 1`.
- **Tela local** no navegador: `python servidor.py --abrir`. Só responde neste computador e só com a chave do link.
- **Parar tudo**, pelo botão ou `python parada.py parar` (`liberar` para soltar). Os programas que o GitBOOT iniciou são fechados, com os filhos, e nada novo começa.
- **Rotinas** a cada N minutos ou em hora marcada: `python rotinas.py nova "cópia" --cada 60 -- python copia.py` (ou `--as 08:00`). Rodam enquanto o `servidor.py` está ligado e param junto com tudo. Comando só se cria no terminal, nunca pela tela.
- **Vigia** de pasta, página ou repositório git: `python vigia.py ver ALVO` diz se mudou; `python vigia.py nova ALVO --cada 60` fica olhando. Página que muda a cada visita sempre vai aparecer como mudada.
- **Histórico** de tarefas, paradas e rotinas, com a última linha que cada rotina escreveu: na tela ou `python historico.py`. Fica no seu computador; não deixe uma rotina escrever senha.
- **Time** de IAs, cada uma com nome, papel e o comando que a chama: `python equipe.py nova revisora "revisar texto" -- claude -p`. Cadastro só no terminal.
- Ligação com o **[multiBRIDGE](https://github.com/gazzire/multiBRIDGE)**: convide `gitboot` lá, cole a chave em `dados/ponte-chave.txt` e use `python ligacao.py quem`, `ler`, `mandar`. Parar a ponte para o GitBOOT na próxima leitura.
- **Chefe de gabinete**: `python chefe.py pedir "revisar o texto do site"` escolhe a IA pelas palavras do papel (ou `--para NOME`), chama, mostra a resposta e anota. A resposta nunca é executada. A IA roda com as permissões que o próprio comando dela tem.
- Busca na **biblioteca** [Alexandria](https://github.com/gazzire/Alexandria-Biblioteca), baixada ao lado desta pasta: `python biblioteca.py buscar postgres`.

## Começar
No Windows, dois cliques em `abrir.bat`: liga o GitBOOT e abre a tela no Google Chrome. Fechar a janela preta desliga.
