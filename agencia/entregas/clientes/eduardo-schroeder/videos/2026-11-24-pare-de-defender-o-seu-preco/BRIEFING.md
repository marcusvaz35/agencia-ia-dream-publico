# Briefing: "Pare de defender o seu preço" (Eduardo), igual à referência

Pedido do CEO em 24/11/2026: "edite esse vídeo igual à referência que te mandei junto". Vídeo orgânico do @schroedereduardo. Não é anúncio.

## Arquivos
- `bruto/eduardo-preco.mp4`: 110 s, 1080x1920, **25 fps**. Eduardo falando para a câmera no escritório, com parede de tijolo e a placa da Escola do Franchising. Fala em `referencia/fala-eduardo-whisper.txt`: os 3 movimentos para não defender o preço (repetir o valor e ficar em silêncio; perguntar como a pessoa chegou ao valor; encerrar sem raiva).
- `referencia/referencia.mp4` (65 s, inglês) e `referencia/folha-referencia.jpg`.
  - **Copie o ESTILO, nunca o conteúdo.** Meça com o `medir_referencia.py` da skill editor-video.

## O que a referência faz (visto na folha; confirme medindo)
- **Imagem:** pessoa em tela cheia com tratamento escuro de cinema, pouca saturação, fundo quase preto com vinheta e uma luz lateral suave.
- **Gancho:** caixa branca com texto preto no meio da tela nos primeiros ~3 s, com a frase do gancho.
- **Legenda:** **uma palavra por vez**, branca, bold, grande, no centro (altura do peito), sem caixa.
- **Assinatura:** cursiva discreta no canto superior direito. Aqui: "Eduardo Schroeder".
- **Imagens de contexto atrás da pessoa:** em alguns momentos o fundo ganha uma imagem ligada à fala (contas, rostos, multidão em tom amarelado), com a pessoa recortada na frente.
- **Ritmo:** cortes secos, sem respiro, e às vezes um enquadramento mais fechado (punch).
- **Fim:** em outro plano. O Eduardo não tem CTA gravado, então o fim é a frase dele e **não se inventa fala**.

## Como fazer
1. **Corte:** tirar respiros e erros, sem cortar nenhuma frase e mantendo a ordem do argumento. Ele foi gravado de uma vez e o argumento tem 3 passos.
2. **Gancho:**
   - a fala real "Quando alguém tenta pagar menos do que você cobra, nunca fique defendendo seu preço. Em vez disso, diga o seguinte." já é o molde 1 de psicologia;
   - caixa branca com uma versão curta, ex.: "NUNCA DEFENDA O SEU PREÇO. FAÇA ISSO.";
   - siga `conhecimento/ganchos/encaixe-no-nicho.md` e diga no `ENTREGA.md` a família e as 2 alternativas.
3. **Tratamento:** grade escuro e cinematográfico igual ao da referência, com o fundo do escritório escurecido e vinheta. A placa da escola pode ficar, mas escurecida.
4. **Imagens de contexto atrás dele:** de 3 a 5 momentos, no máximo, com recorte da pessoa (`matte.py` ou tela verde da skill).
   - Exemplos: proposta ou contrato; uma pessoa em entrevista ("candidato e avaliador"); silêncio, como relógio ou sala vazia; aperto de mão; porta fechando.
   - **Fonte das imagens:**
     - primeiro, imagens livres via `fetch_images.py` (Wikimedia sem chave), com a licença anotada;
     - se ficarem fracas, **não gere no Magnific**: anote em `_CLAUDE/magnific-ideias.md` o momento, o pedido e a quantidade, para o gerente levar ao CEO com o custo.
   - Nada de marca ou pessoa conhecida.
5. **Legenda:** uma palavra por vez, igual à referência, com "Cheirin Bão" e nomes certos. Sem legenda em cima do rosto.
6. **Som:**
   - voz a -14 LUFS e pico até -1 dBTP;
   - efeitos **só da pasta do CEO**, pelo catálogo `ferramentas/sfx-ceo/` (LEIA-ME): poucos, maduros, whoosh grave na troca de imagem de fundo, hit discreto em "São três movimentos" e no fechamento;
   - trilha só se a referência tiver e houver uma com direito de uso: medir e dizer.
7. **Exportação Full HD:** 1080x1920 a **25 fps**, H.264 de alta qualidade (CRF 16 a 18) e AAC 320k. Sem reduzir a resolução. **Sem Topaz.**

## Velocidade
O CEO cobrou rapidez. Meta: pronto em até ~30 min. Use o caminho padrão da skill, sem reinventar ferramenta, e faça uma amostra curta só se for necessário.

## Conferência e entrega
- O portão tem que dar PASSOU e o `conferir_dados` tem que achar 0.
- Folha de quadros a cada ~2 s, olhada por você: rosto inteiro, recorte sem borda feia, legenda legível.
- `whisper-cli` no áudio final, com todas as frases presentes.
- Não rode `video-pronto.mjs`, não poste nada e não gere nada no Magnific.
- Entregue:
  - `Renders/pare-de-defender-o-seu-preco_v01.mp4`;
  - `ENTREGA.md`, com o que foi feito, o gancho e as alternativas, as imagens com a licença e as dúvidas;
  - `legenda-instagram.md`, com a legenda final pronta para colar: primeira linha com o gancho, só ideias da fala dele, uma chamada (comentar ou salvar) e 3 a 5 hashtags.
