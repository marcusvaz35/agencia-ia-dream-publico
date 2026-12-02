---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, mineracao, instagram, chrome]
criado: 2026-11-21
resumo: Na grade de Reels o número de views vem com espaço especial ("1,7 mi"), o JavaScript do Chrome corta em 45 s e iframe do Instagram vem vazio; ler em segundo plano e consultar depois
---
# Leitura da grade de Reels na mineração
- O texto das views na grade usa espaço não separável ("1,7 mi", "927 mil"): filtro `\d mi` falha e dá falso "nenhum vídeo grande". Usar algo como `/mi(?!l)/`.
- Uma chamada de JavaScript no Claude in Chrome morre em 45 s. Para rolar a grade até um vídeo antigo, iniciar o laço em segundo plano (variável na janela) e consultar o resultado em outra chamada.
- Abrir o reel dentro de iframe na página do Instagram volta vazio; abrir um por vez (navegar + ler), em lotes de ~10.
- Na página do reel, `like_count`, `comment_count` e `reshare_count` (compartilhamentos) saem do HTML; views só na grade do perfil. Aba em segundo plano carrega a grade devagar e às vezes para de carregar.
- Busca por palavra-chave do Instagram traz quase só carrossel/infográfico, sem números no mosaico.
Ver [[Mineracao no Instagram com limite 429]] e [[Mineracao geral de virais rende humor e Claude BR nao passa o criterio]].

Projetos: [[Agencia IA Dream]]

- 21/11/2026: dos 10 "dicas de Claude" da lista, 4 eram post de FOTO/carrossel (abrem em /reel/ e mostram curtidas igual a vídeo). Antes de pôr na lista de react, conferir se é vídeo: `yt-dlp -s --print "%(duration)s" <link>` (foto dá "There is no video in this post"/"No video formats found").
- 21/11/2026: hashtag #claude na legenda não garante que o vídeo é de Claude (o "currículo" do @rafa.grandi era todo de ChatGPT). Confirmar pela fala: transcrever os primeiros ~20 s (yt-dlp + whisper) antes de escolher.
- 23/11/2026: o `og:description` pode estar velho. Num Reel ele dizia 82 mil curtidas e 491 comentários, enquanto a coluna de ações mostrava 360 mil e 1.395. Em caso de diferença, vale o número visível na página do Reel.
- 29/11/2026: mineração com corte de 1 mi de views achou só 2 de 10 pela grade (post viral antigo fica centenas de vídeos para baixo; 8 grades roladas). Atalho honesto: curtida só vem de quem viu, então ≥ 1 mi de curtidas já prova ≥ 1 mi de views. Post ESTÁTICO não mostra views nem envios (só curtidas, comentários e reposts): abaixo de 1 mi de curtidas, marcar "views não públicas" e deixar o CEO decidir.
