---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao, reels, referencia, claude, marcus]
criado: 2026-11-22
atualizado: 2026-11-28
resumo: Linguagem medida da referência @r07qxo para reel falado sobre IA — alterna pessoa cheia, animação na metade de cima, pessoa escurecida com texto amarelo gigante e imagem cheia com etiqueta amarela
---
# Reel falado estilo r07qxo com metade de cima
- Referência do CEO (22/11/2026): `conhecimento/referencias-video/ref-marcus-agentes-r07qxo-7.mp4`. Medido: um plano novo a cada 2,9 s, −14,2 LUFS, batida trap perto de 113 BPM e cerca de 20 efeitos por minuto.
- Quatro layouts: pessoa cheia com legenda branca no peito; animação na metade de cima e pessoa embaixo; pessoa escurecida com texto amarelo condensado gigante; imagem cheia com etiqueta preta sobre amarelo.
- Letra: branca em negrito, 2 a 4 palavras; destaque em caixa alta condensada amarela (#F8FE15, usamos Anton).
- Adaptação que funcionou: legenda logo abaixo da emenda, com sombra suave no topo do vídeo, porque em cima da emenda ela some nos fundos claros.
- Imagem de apoio real: salas do escritório 3D capturadas sem etiquetas (`.rotulos` oculto e `/estado` bloqueado, para não aparecer tarefa de cliente).
- Aprovação do CEO ainda pendente. Ver [[Agencia IA Dream]] e [[HyperFrames snapshot envia quadros ao Gemini]].

## Cuidados ao usar o escritório 3D como imagem (22/11/2026)
- O monitor da sala do Noa mostra curtidas decorativas (12k/480): cobrir, para não parecer resultado real.
- A TV da Gerência mostra a atividade do cofre: enquadrar abaixo dela.
- Texto de animação na metade de cima começa em y ≥ 230, por causa da zona segura do Reels.
- 22/11/2026: o reel "equipe que não existe" (@marcusvazb) foi aprovado pelo CEO neste formato: 25 cenas em 53 s, gancho em letra gigante, segredo trancado na tela (cartão borrado com cadeado) e efeitos de [[Efeitos sonoros maduros sem som infantil]].

## Variação "Download 21": exemplos com foto cheia (25/11/2026)
- Referência: `entregas/clientes/eduardo-schroeder/videos/2026-11-25-forca-da-sinergia/_CLAUDE/ref/ref21.mp4`. É o mesmo roteiro da sinergia (cavalos, formigas, abelhas).
- Linguagem:
  - o rosto em tela cheia alterna com a FOTO CHEIA de cada exemplo;
  - a letra é branca, em caixa alta, Helvetica Neue Bold apertada (−0,035 em), e se soma linha a linha na altura do peito (centro em y ≈ 1180);
  - as linhas pequenas têm 64 px e a palavra-chave gigante tem até ~680 px de largura;
  - o fecho é um cartão azul-petróleo com ícones brilhando.
- Aplicação no Eduardo:
  - fotos livres do Wikimedia, cortadas em 9:16 no foco, com empurrão lento e centro escurecido para a letra aparecer;
  - número comparado (3.600 x 10.900 kg) vira gráfico de barras;
  - o cartão final usa a última frase dele, com as setas se alinhando em "mesma direção", sem CTA inventado.
- Pedido do CEO: sem efeito sonoro (ficou só a voz). Aprovação pendente. Script: `_CLAUDE/montar.py` da pasta do vídeo.

- **Variante vermelha (Download 11, CEO, 28/11/2026):**
  - Fundo claro, pessoa sentada pequena na metade de baixo.
  - Palavra-chave gigante vermelha (itálico condensado, com degradê), com as palavras pequenas em itálico em volta.
  - Cards de foto com borda vermelha que entram com pulo, mockup de celular, pixels vermelhos e retícula.
  - Uma tela cheia de corte com moldura de celular.
  - Sem legenda corrida.
  - Primeiro uso: "Os 4 Hs da liderança" da Jéssika. Ela estava com fundo escuro, então a Jéssika foi diminuída e a parede estendida para cima.
  - O @r07qxo tem vários estilos: o molde `ferramentas/estilo-r07qxo/` é só o do Download 8 (palestra).
- **Resultado da variante vermelha (28/11/2026, Os 4 Hs da Jéssika, 80 s, ~54 min de agente, passou no portão na 1ª render):**
  - A pessoa ficou em 60% do tamanho, na metade de baixo, com a parede estendida pela cor medida.
  - O vermelho original tinha contraste 1,7 na parede verde-acinzentada. Foi clareado e ganhou um halo escuro atrás.
  - Os 4 itens viraram etiquetas acumuladas no topo; listas com ✓ e ✗ e palavras riscadas.
  - 2 telas cheias claras e 75 efeitos maduros da pasta do CEO.
  - Ficou sem trilha (a pasta MUSICAS do CEO está vazia) e sem texto atrás da pessoa (recortar a pessoa nos 80 s demoraria muito).
  - O projeto refazível está em `_CLAUDE/` da pasta da entrega.
