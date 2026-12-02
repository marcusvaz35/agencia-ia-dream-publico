---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao, palestra, estilo, tipografia, hyperframes, molde]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: Estilo de corte de palestra medido no exemplo do editor @r07qxo (cor de cinema escura, texto minúsculo palavra a palavra perto da pessoa, palavras GRANDES nos destaques, preto e branco, riscos de luz). Virou molde reutilizável em ferramentas/estilo-r07qxo/
---
# Corte de palestra no estilo r07qxo com palavras em destaque

- **Pedido do CEO** (28/11/2026), para os palestrantes do CN Business Conf: "vídeo bem editado com ganchos, palavras em destaque, sem efeitos sonoros", seguindo o exemplo `@r07qxo - Download 8`. O exemplo foi copiado para `conhecimento/referencias-video/palestras/ref-r07qxo-download8.mp4`, e a ficha medida está em `r07qxo-download8-estilo.md`, na mesma pasta.
- **Estilo medido:**
  - **Cor:** muito escura, com o meio da imagem a 4–9% de brilho, sombras roxo-azuladas, luzes creme e vermelho e laranja saturados. Vinheta e grão fino.
  - **Texto:**
    - branco, minúsculo e em negrito largo; a fonte do molde é a Archivo 700, de licença livre;
    - sem caixa e sem contorno; só o "?" fica da pontuação;
    - mostra cerca de 94% das palavras ditas, no tempo de cada uma, em grupos de até 3, perto da pessoa e nunca no rosto.
  - **Tamanhos:** pequeno ~62 px, médio ~92 px e GRANDE de 120 a 195 px, cerca de 1 vez a cada 9 s, na palavra-chave. Uma palavra GRANDE por vídeo fica atrás da pessoa.
  - **Viradas:** risco de luz, pisca preto numa pergunta e fecho dessaturado. O vídeo termina no preto, sem chamada.
  - **Gancho:** começa no preto, com a voz já dizendo a tese. Não há headline em caixa.
- **Molde:** `ferramentas/estilo-r07qxo/aplicar.py` (ver `LEIA-ME.md`).
  - **Entrada:** corte limpo vertical, `palavras.json` e `ganchos.md` com os destaques.
  - **Opções:**
    - `--tela "a-b"`: tela cheia escura com a frase, para quando a pessoa sai do quadro;
    - `--tom sobrio`: para luto, com acendimento suave e sem clarão;
    - `--aproximar`.
  - **Tempo:** cerca de 6 a 10 min por vídeo de 60 s.
- **Divisão do trabalho:**
  - o editor de palestras faz o corte limpo;
  - o editor de vídeo aplica o molde.
- **Limites honestos:** sem câmera de cinema, sem plateia quando a fonte não tem, e grão mais leve para o arquivo não crescer 12 vezes. Palestra continua sem trilha e sem efeito sonoro.
- Ver [[Reel falado estilo r07qxo com metade de cima]] (outro exemplo do mesmo editor), [[Cortes de transmissao longa do YouTube]], [[Editor de palestras - cortes de impacto]] e [[Agencia IA Dream]].

- Tempo real (28/11/2026): duas filas com 2 cortes de ~60 s cada levam ~24 min no Mac. Entregar cada vídeo assim que ficar pronto. Em transmissão de igreja ou evento, o portão acusa o texto do telão e o logo da transmissão (versículo, slide, "Comunidade das Nações"). É falso alarme: conferir um quadro e seguir, sem renderizar de novo.
- **Opção `--claro` (28/11/2026):** depois do "muito escuro" do CEO, o molde ganhou o tom claro (pretos ~18/255, exposição levantada pelo brilho da pele, vinheta leve). Rosto e torso ficam com YAVG 61–64/255, contra 34 no tom escuro. Usar por padrão em fonte escura (roupa e palco pretos). Ver [[Imagem clara nos cortes de palestra]].
- **Conferência extra (02/12/2026):** o portão não pega palavras encavaladas; olhar um quadro do meio dos grupos "espalhados" e com tamanhos misturados. Bug do espaço negativo corrigido no molde. Ver [[Molde r07qxo encavalava palavras largas]].
