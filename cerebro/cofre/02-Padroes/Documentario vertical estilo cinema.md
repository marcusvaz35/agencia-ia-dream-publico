---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao-de-video, documentario, reels, lettering, cidades, sfx]
criado: 2026-11-20
atualizado: 2026-11-20
resumo: Como a Agência edita uma entrevista vertical como documentário "nível cinema" (1º caso: Cheirin Bão nos EUA, IMG_3262, 20/11/2026)
---
# Documentário vertical estilo cinema

- Pedido do CEO (20/11/2026): "bem editado, tira os respiros, imagens da cidade quando citar cidades, estilo documentário, nível cinema", com um reel de referência (lettering serifado, tela dividida, cartões) e a pasta de efeitos dele ([[Efeitos sonoros do CEO para edicao]]). Sem Topaz (`video-pronto.mjs --sem-topaz`).
- Receita que saiu: cold open com a fala mais forte, depois a virada (riser + boom + light leak) e a logo da marca no lugar do nome dito. Blocos com uma pergunta cada. Cartão final com a logo e o local.
- Lettering como a referência: legenda curta sincronizada em sans pequena, palavra-chave grande em serifada itálica, cartões brancos com palavra gigante ("4 ANOS", "ATENDIMENTO"), telas divididas com imagem em cima.
- Cidades: foto emoldurada com movimento lento + nome em serifada + subtítulo. Fontes livres; Pexels e Pixabay bloquearam o acesso automático, então Wikimedia Commons (licença anotada em `creditos-imagens.md`; borrar telefone ou placa com dado pessoal). Um país dito 7 vezes ganha imagem só 2 vezes.
- Trilha: sem música do CEO, então Kevin MacLeod (incompetech, CC BY 4.0, exige crédito no post), −23 dB sob a voz com ducking.
- SFX: só nos pontos de virada, foto, cartão e logo; nada cômico (o bip do Nextel ficou de fora).
- Portão: o OCR lê estampa de camiseta como texto fora da zona segura. Conferir à parte só a camada dos nossos textos.
- Cuidado antes de postar: efeitos baixados do YouTube (direito de uso), nomes na tela só com confirmação do CEO.
- Montador reaproveitável: `doc/montar.py` (base ffmpeg + camada HyperFrames + acabamento). Tempo: ~1h20 até o render, ~2h até a entrega.
- Projeto: [[Agencia IA Dream]]. Parente: [[Video de YouTube falado bem editado]].
- Legenda do post: gancho em 1 linha, só fatos ditos no vídeo, lista curta com emojis, frase de rede ("franqueado ajudando franqueado"), CTA nos comentários, hashtags e, por último, o bloco de créditos CC (obrigatório quando há foto CC BY/BY-SA ou música CC BY). Nome de pessoa só com grafia e autorização confirmadas.
