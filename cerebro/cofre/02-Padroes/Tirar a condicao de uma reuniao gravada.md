---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, video, zoom, corte, vendas]
criado: 2026-11-30
atualizado: 2026-11-30
resumo: Pedido "recorte a parte da condição, deixe só o conteúdo" = tirar do vídeo TODA menção à oferta (não só o bloco do fim), manter a ordem e conferir com transcrição completa do arquivo final
---
# Tirar a condição de uma reunião gravada (Zoom)
- **Origem:** CEO, 30/11/2026, reunião do autosserviço (71 min). Interpretação usada: "recorte" = retirar; "deixe só o conteúdo" = ficar o resto, na mesma ordem. (Falta a confirmação do CEO sobre o resultado.)
- **A condição não está só no fim.** Além do bloco final, há menções soltas nas respostas: pacote menor, forma de pagar, renovação sem custo, "só para vocês que estão aqui", "e eu falar os preços". Procurar por palavras em toda a transcrição (condição, black, desconto, parcela, pix, juros, taxa, pacote, renovação, vitalício, amanhã, valores) e ler o texto inteiro.
- **Preço normal não é condição:** deixar e avisar o CEO com o tempo, junto com projeção de ganho, produto não anunciado, processos e nomes de participantes.
- **Corte:** borda sempre no silêncio medido; tempos alinhados a quadros (0,04 s em 25 fps); sumir/aparecer do áudio em 20 a 30 ms; `concat` num único comando.
- **Tirar os capítulos do arquivo** (`-map_chapters -1 -map_metadata -1`): o Zoom grava capítulos e o ffmpeg os copia com a duração errada.
- **Conferir:** transcrever cada emenda (15 s) e depois o vídeo final inteiro, procurando as palavras da condição.
- **Entrega:** vídeo cheio + versão leve; vídeo de quase 1 h não cabe no limite de 30 MB do celular, e avisar.
- Ver [[Whisper trava em audio longo do Zoom]] e [[Corte de palestra pela onda para nao comer palavra]].

Projetos: [[Agencia IA Dream]]
