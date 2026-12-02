# Efeitos das referências @r07qxo (Download 13 a 18)

O CEO mandou estas referências em 28/11/2026 para estudarmos e misturarmos num estilo nosso. Pedido dele: "precisa ficar bonito igual à referência". Magnific liberado para efeitos, mas cada geração só com o custo mostrado e o OK dele.
- Os vídeos estão nesta pasta (`ref-r07qxo-download13.mp4` … `18.mp4`). As folhas de quadros com o tempo de cada quadro estão em `folhas/`.
- `sheetNN.png` mostra o vídeo inteiro; `mNNx.png` mostra um movimento de perto, a 10 quadros por segundo.
- Inspiração não é cópia: não usamos logos, marcas d'água, interfaces de marca nem textos das referências.

## Medidas
| Ref | Duração | Quadro | Cortes de câmera | Volume |
|---|---|---|---|---|
| 13 | 35,8 s | 716x1274, 30 fps | 10 (é uma vitrine "$10 x $150") | −14,1 LUFS |
| 14 | 7,5 s | 720x1280, 30 fps | nenhum (um plano só, todo motion) | −14,8 LUFS |
| 15 | 17,1 s | 720x1280, 30 fps | nenhum (colagem editorial animada) | −14,2 LUFS |
| 16 | 89,9 s | 720x1280, 24 fps | 10 | −14,5 LUFS |
| 17 | 29,9 s | 720x1280, 25 fps | 1 | −14,3 LUFS |
| 18 | 35,0 s | 720x1280, 25 fps | 8 (catálogo de 11 efeitos) | −21,8 LUFS |

Ritmo geral: um elemento novo entra a cada 1 a 3 s, sempre na palavra.

## Ref 14: cartão de vidro sob o holofote (a mais "bonita")
- **Fundo:** homem sentado sob um holofote, num fundo preto com cone de luz e chão iluminado.
- **Abertura (0,0 a 0,2 s):** o quadro entra desfocado e com zoom, e foca na hora.
- **Cartão de vidro:** um retângulo de cantos arredondados, fosco e translúcido, atrás da pessoa, com uma pílula branca no topo como a "ilha" do iPhone.
- **Letra misturada:**
  - "You're not" em fonte sem serifa fina branca;
  - "competing" em fonte manuscrita amarela com brilho;
  - "price." em negrito branco gigante, com o ponto amarelo.
- **Enfeites:** "+" e "x" amarelos girando, um risco de luz em cometa que "escreve" a frase e uma barra de carregamento em blocos amarelos.
- **Troca (3,0 a 3,3 s):** o cartão encolhe e vira um ícone quadrado com um ✔. Um círculo amarelo desenhado à mão se traça em volta de "value." e some.
- **Saída (4,1 a 4,6 s):** o texto sai deslizando com rastro de movimento amarelo e corta para tela preta. Ali entram "Does your content **show** it?" e arcos brancos girando, com brilho amarelo.
- **Fecho (6,0 s):** volta à pessoa desfocada, que foca. "pay." aparece em amarelo com degradê e anéis flutuando.
- **Como fazer:** HyperFrames.
  - O vidro é `backdrop-filter` com blur e borda clara.
  - Riscos e círculo são SVG com traço animado; o brilho é `text-shadow`/`filter`.
  - O rastro de movimento é blur direcional nas entradas e saídas; o foco é blur no vídeo.
  - **Nível: igual.**
  - O holofote depende da gravação: com pessoa gravada em fundo escuro e luz de cima fica igual. Senão, é recorte da pessoa + fundo preto + cone e luz no chão feitos por código (fica parecido).

## Ref 18: catálogo de 11 efeitos (podcast com microfone, luz quente)
Cada efeito tem a etiqueta em fonte de LED vermelha (só na referência; não é para usar).
1. **FRAME BREAK (0 a 2,2 s):** o vídeo encolhe para dentro de uma moldura de Reels (com a interface do app), com o fundo escurecido e desfocado. A cabeça sai por cima da moldura. Precisa do recorte da pessoa.
2. **HEADLINE WALL (2,2 a 5 s):** recortes de jornal com manchetes caem e se espalham atrás da cabeça. Recorte da pessoa + papéis em HTML.
3. **GLASS TYPE (5 a 7,6 s):** palavra 3D em vidro ou cromo atrás da pessoa. Pode ser feita em three.js (parecida) ou gerada como imagem no Magnific (mais igual, com custo).
4. **ORBIT (7,6 a 10,5 s):** um anel de celulares com vídeos gira em 3D em volta do tronco; os de trás somem atrás do corpo. CSS 3D + recorte da pessoa. **Nível: igual.**
5. **UI WORLD (11 a 16 s):** o vídeo dentro de uma interface clara de app, com o texto sendo digitado. Fazer com interface NOSSA, sem marca de terceiros.
6. **VERTIGO (15,6 a 18 s):** efeito de dolly zoom, em que o fundo cresce e a pessoa fica do mesmo tamanho. Imitação em 2,5D com o recorte (o fundo atrás da pessoa é preenchido com desfoque). Fica parecido. Igual só gravando com movimento de câmera.
7. **PAPER CUT (18 a 21 s):** a pessoa vira adesivo de scrapbook, em preto e branco, com borda branca, retícula e círculo amarelo. Em volta, adesivos (claquete, celular, tesoura, filme) e etiquetas coloridas com o texto. Os adesivos saem de ícones livres ou do Magnific.
8. **COUCH WALL (21 a 24 s):** uma parede de miniaturas de vídeos atrás da pessoa. Recorte da pessoa.
9. **ZOOM THROUGH CUT (24 a 26 s):** zoom rápido que atravessa o corte.
10. **DIGITAL ZOOM (26 a 29,5 s):** visor de câmera com cantos, REC piscando, bateria e tempo, e aproximação em degraus. **Nível: igual.**
11. **PULL BACK REVEAL (29,6 a 32,5 s):** a câmera recua e o vídeo vira um cartão inclinado em 3D dentro de um editor. Depois volta para a tela cheia. CSS 3D. **Nível: igual.**

Fecho: "Comment 'VIDEO'" em amarelo.

## Ref 13: vitrine "$10 x $150" (moça, parede de madeira quente)
- **Palavra gigante atrás da pessoa:** laranja com degradê, condensada (AGENTS, QUESTION, AGENT, NO IDEA, LEARN, AHEAD, POSITIONING YOURSELF), atrás da pessoa e do cabelo. Precisa do recorte da pessoa. O cabelo cacheado solto é o ponto fraco do recorte: a borda sai mais grosseira.
- **Legenda:** pequena, branca, no peito, de 2 a 4 palavras. A palavra-chave vem em laranja ("coming", "ignoring", "Literally Asking").
- **Inserções:**
  - interface de chat e barra de busca digitando;
  - colagem de miniaturas com lista de 3 itens marcados;
  - quadro em negativo azul, tipo raio-X (18 s);
  - riscos de luz brancos (27 s);
  - objetos 3D: cérebro, peças de xadrez em volta da frase e um homem sobre um pedestal laranja num cartão claro (23 s).
- **Nível:** igual nos textos, cartões, negativo e riscos. Os objetos 3D saem como imagem no Magnific, com custo.

## Ref 15: colagem editorial em preto e branco com destaque roxo (modelo de After Effects)
- Fundo de papel cinza claro com fotos recortadas em preto e branco (chapéu, bomba, cogumelo nuclear, caveira, cérebro, olho).
- Texto de revista: serifa pequena, parágrafos miúdos e a palavra-chave numa caixa roxa (bomb, ARCHITECT, atomic fire, his mind, become Death, worlds).
- Transição de glitch com separação de cores e zoom borrado (6,5 s). Os elementos entram um a um, com sombra.
- **Nível:** a animação sai igual. As fotos precisam ser NOSSAS, livres ou geradas no Magnific, e recortadas.

## Ref 16: painel de motion em cima e pessoa embaixo (escuro, acento vermelho)
- A tela alterna entre a pessoa cheia e um painel preto, com a pessoa numa janela embaixo.
- **Título:** negrito com itálico serifado ("Best *Storytelling Hack*").
- **Legenda:** uma palavra por vez, branca, no meio.
- **Elementos do painel:**
  - gráfico com a curva vermelha caindo;
  - cartões de número 1 e 2 em vidro escuro;
  - barra de progresso;
  - onda de áudio;
  - cérebro vermelho brilhando;
  - alvo vermelho e funil 3D vermelho com brilho;
  - grade de imagens.
- **Fecho:** etiqueta vermelha "To Get The Doc".
- **Nível:** igual nos gráficos, cartões e barras. Os renders 3D (salas, funil realista) são aproximados em código ou feitos no Magnific.

## Ref 17: lista "15 Ganchos Visuais Que Ninguém pula" (em português)
- Fundo branco, título no topo (regular + negrito) e lista de 1 a 15 que se preenche à esquerda. À direita, o exemplo de cada item num cartão arredondado.
- Fecho: "e pra aprender tudo sobre conteúdo **na prática**" em rosa, e um cartão de seguir.
- **Nível: igual** (é o formato mais simples).

## O que cada efeito precisa (resumo)
- **Só código (HyperFrames):** vidro, letras misturadas, riscos de luz, círculos desenhados, brilho, rastro de movimento, foco e desfoque, listas, gráficos, cartões, visor REC, recuo 3D, anel 3D, negativo, glitch e colagem editorial.
- **Recorte da pessoa** (`editor-video/helpers/matte.py`, modelo selfie multiclass; ~2 a 3 min por trecho curto): palavra atrás da pessoa, Frame Break, Headline Wall, Couch Wall, Orbit, Paper Cut e Vertigo. Bom no corpo; cabelo solto e cacheado sai menos preciso.
- **Magnific** (custo mostrado e OK antes): objetos 3D realistas (cérebro, xadrez, pedestal, funil), palavra em vidro realista, fotos para colagem e adesivos.
- **Gravação:** o holofote em fundo preto (ref 14) e o dolly zoom de verdade (ref 18) ficam iguais só se gravados assim. Senão, imitação por código.
