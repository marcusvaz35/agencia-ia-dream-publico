---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [edicao, portao, zona-segura, tipografia]
criado: 2026-11-25
resumo: Palavra grande em Anton ou frase em Playfair itálico perto de 800 px de largura reprova no portão (encostada na borda); medir com fit e deixar a palavra até ~700 px e o itálico até ~640 px
---
# Portão reprova palavra grande perto de 800 px
- **25/11/2026, vídeo do carro da Casa de Bolos (v02):** o portão marcou como "fora da zona segura" ou "encostado na borda" estes textos:
  - "O CENTRO DE TUDO" (Anton 118 px);
  - "VALOR DE MERCADO" (Anton 150 px);
  - uma frase em Playfair itálico ajustada para 740 px;
  - títulos pequenos com o topo em y < 230.
- **Por quê:** o leitor do portão soma o traço e a borda da letra. O itálico também sai mais largo do que a medida do PIL indica.
- **Como aplicar:**
  - medir com `fit()` e limitar a palavra grande a ~700 px e a frase em itálico a ~640 px;
  - começar o bloco de texto em y ≥ 260.
  - Texto que vem de foto (letreiro, embalagem) não é nosso e pode ficar. Para ver só o nosso, filtrar a lista do portão.
- Ver [[Representar dados estilo editorial]] e [[Video do carro 0830]].
- **Pegadinha:** em HTML montado por Python, cada pedaço de texto com `{fit(...)}` precisa do `f` na frente da string. Sem ele, o `font-size` sai literal, o navegador ignora e o texto volta ao tamanho cheio. Antes de renderizar, conferir com `grep -c '{fit(' hf/index.html`, que tem de dar 0.

- 25/11/2026 (sinergia): a animação de entrada também conta. Uma palavra de 700 px que entra com `scale 1.25` passa de 870 px no meio do pulo e o portão reprova. Use a escala de entrada ≤ 1,12 e a palavra gigante ≤ ~680 px.
