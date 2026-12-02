---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, video, podcast, tela-dividida, eduardo]
criado: 2026-11-14
resumo: Cortes de podcast alternando tela cheia do Eduardo e tela dividida com reações do apresentador encaixadas para parecer que ele reage — estilo que performou bem
---
# Podcast com tela dividida de reação
- Referência do CEO (14/11/2026, "esse estilo de edição deu muito bom"), 103 s. Ficha completa: `conhecimento/podcast-tela-dividida-reacao.md` (Agência).
- Método do CEO: só partes divididas; quando aparece a 2ª pessoa, procurar REAÇÕES do apresentador no episódio inteiro e encaixar embaixo da fala do Eduardo para parecer que ele reage.
- Medido: alterna a cada 7–18 s, ~45% dividido, 5 trechos; começa dividido com gancho em caixa branca (~2,4 s), termina em tela cheia; trocas em virada de frase; close com zoom/ângulo variando.
- Reação combina com a emoção da frase (riso, aceno, surpresa), apresentador calado, áudio só do Eduardo, nunca mudar o sentido.
- Referência usa legenda serifada de 2–4 palavras; mantido o padrão 1 palavra de [[Cortes de podcast 1200]] até o CEO decidir.
- Montagem no Edits (`splitScreen`) — [[Cortes de podcast sempre no Edits]].

- HEADLINE (correção do CEO 14/11/2026): texto preto negrito ALINHADO À ESQUERDA, fundo branco que abraça CADA linha (faixas arredondadas em degrau, estilo fundo de texto do Instagram), na metade de baixo logo abaixo da divisão. Neste estilo não usar a caixa única centralizada de [[Video do carro 0830]].

Projetos: [[Agencia IA Dream]]

- **30/11/2026:** CEO pediu corte com ponto em comum + algo novo + emoção também no podcast, gancho que prende e "colocar sempre a reação do Caio embaixo", usando as vezes em que a câmera abre para os três. Ver [[Corte de podcast em 4K com reacao do plano aberto]] e [[Frase minerada igual e com os 3 pontos]].
- 01/12/2026 (Açaí Puríssimo, fonte única 1080p): recorte 540x960 e 474x842 para tela cheia e 660x586 por metade dá imagem boa sem Topaz; legenda em y 1400 na tela cheia para não brigar com o microfone; voz com compressor leve antes do loudnorm para chegar a −14 LUFS linear. Ferramenta: `_CLAUDE/montar.py` de `podcast/2026-12-01-acai-purissimo`. Ver [[Conferir pela camera quem fala antes de escolher o trecho]].
- Corte "franqueado em hater" (gancho de consequência + confissão + história + exemplo do filho + tese que fecha o ciclo), com Topaz: aprovado pelo CEO em 01/12/2026, na primeira versão. Serve de molde para os próximos de franquia.
- **02/12/2026 (UPERCAST 35):** quando o Eduardo é o ENTREVISTADOR e o convidado fala mais da metade do tempo, só entra fala dele conferida pela câmera e pela voz (classificador treinado no próprio episódio, ~88%). As reações do convidado vêm do plano aberto quando a câmera dele quase nunca o mostra calado. Logotipo na camisa do convidado dá aviso no portão; conferir na versão só-texto.
