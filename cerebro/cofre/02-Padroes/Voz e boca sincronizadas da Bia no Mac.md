---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, voz, lip-sync, elevenlabs, musetalk, bia]
criado: 2026-12-01
atualizado: 2026-12-01
resumo: Pôr voz do ElevenLabs num vídeo pronto da Bia e sincronizar cenas e boca no Mac - cenas cortadas na onda da fala, MuseTalk com rosto girado e colagem só pela diferença; custo 282 créditos de voz e boca grátis
---
# Voz e boca sincronizadas da Bia no Mac

- **Voz:** ElevenLabs pela página (Eleven v4, 50/50, só `[casual]`, tudo minúsculo, vírgulas). Voz da biblioteca se acha colando o código do link em Explorar, e "Usar" basta (não precisa adicionar à conta). O texto antigo do editor fica no Histórico. 282 caracteres custaram 282 créditos, **já com as 2 versões**.
- **Salvar:** o download abre a janela "Salvar Como" do Mac e trava a página; só o CEO clica. Mandar o áudio para um recebedor local faz o Chrome pedir permissão de rede local: não usar, pedir para ele bloquear.
- **Tempo:** o Whisper adianta as palavras de 0,2 a 0,35 s. Cortar pelo vale da onda (RMS de 20 ms) perto da palavra. Vídeo segue a voz, nunca o contrário.
- **Boca (grátis):** MuseTalk MLX a 30 fps, em `lote-videos-31-33/_CLAUDE/voz/boca32.py`. O que fez ficar bom:
  - girar o rosto para reto antes de recortar, com enquadramento suavizado por cena;
  - máscara só na boca, pele casada em baixa frequência (sem contar os lábios) e cor do batom copiada do original;
  - **colar só a diferença, em YUV**, para o resto do quadro ficar idêntico (ler e regravar em BGR esverdeou a imagem).
- **Onde não usar:** rosto de perfil, close com a boca na borda do quadro e objeto na boca. Nesses, deixar a boca original.
- **Velocidade:** 2 a 6 s por quadro conforme o uso do Mac (19 s de vídeo = 10 a 40 min). Roda por partes e retoma.
- **Pago:** o Lip Sync do Magnific pede 2.800 créditos para 20 s (lido, não usado).
- **Ressalva:** em 18/11 o CEO reprovou o MuseTalk no avatar dele ([[Clone de voz precisa de fala natural e MuseTalk nao chega no HeyGen]]). Na Bia, com rosto liso e cenas curtas, ficou melhor, mas espera o veredito.

Ver [[Voz natural no ElevenLabs v4]], [[IA local no Mac para avatar e voz]], [[Trocar a personagem de um video real pela Bia com IA]]. Projetos: [[Agencia IA Dream]]
