---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao, reels, hyperframes, referencia, r07qxo]
criado: 2026-11-26
atualizado: 2026-11-26
resumo: Recriar em HTML a tela do ChatGPT no celular (modo escuro + teclado do iPhone em pt-BR) digitando o prompt no tempo exato da fala, como na referência @r07qxo Download 22
---
# Tela de app recriada digitando no tempo da fala
- **Origem:** referência @r07qxo "Download 22" (26/11/2026). O apresentador lê um prompt enquanto a tela do ChatGPT o digita. O CEO pediu "exatamente igual, mas tudo em português".
- **Como foi feito** (script `entregas/clientes/marcus/reels/2026-11-26-prompt-reels-estrategicos/_CLAUDE/montar.py`):
  - **Tela:** painel do celular em 1080x1920 (x 174, y 240, 733x1512) sobre o vídeo escurecido a 74%. Cabeçalho "ChatGPT ›", caixa de texto #2F2F2F que cresce para cima (até 10 linhas, mantendo o fim visível) e teclado do iPhone em pt-BR ("espaço", "retorno").
  - **Digitação:** cada letra é um `span` escondido que aparece por `tl.set` no tempo da palavra dita (palavras do whisper com o início acertado na onda). A tecla clareia e mostra o balão da letra por ~0,08 s. O teclado mostra maiúsculas antes de uma letra maiúscula, e a barra de sugestões troca a cada palavra.
  - **Por que `tl.set` e não `onUpdate`:** o HyperFrames busca a linha do tempo quadro a quadro, e `tl.set` é determinístico. Foram cerca de 4.300 sets, sem problema.
  - **Depois da fala:** a seta de enviar aperta, aparece o balão do usuário com o ponto pensando e, em seguida, a resposta com uma tabela de 7 dias (cortada à direita, como na referência).
- **Cuidados:**
  - é recriação, não gravação: dizer isso na entrega. A tabela é um EXEMPLO escrito por nós, sem número nem promessa;
  - não usar o logotipo da OpenAI no centro da tela;
  - se a fala diz "deixei na legenda", a legenda tem que trazer o prompt completo.
- Ver [[Reel falado estilo r07qxo com metade de cima]] e [[Render com alfa enche o HD externo]].

- **Zona segura:** no tamanho da referência (733x1512 em y 240), a última fileira do teclado e a caixa "Mensagem" passam de y 1530 e o portão reprova. Use o painel com `transform: scale(.9)` e origem no topo central.
- **Som:** no ffmpeg, use `alimiter` com `level=0`. Sem isso o ajuste automático de nível sobe o volume final (deu −12,6 LUFS em vez de −14).
