# Personagens das folhas do CEO (19/11/2026)

Os 9 agentes visíveis do Escritório 3D usam agora os personagens que o CEO criou (folhas estilo Pixar em
`referencias-personagens/folhas-2026-11-19/`). Os recortes saem da **própria folha**: nada é redesenhado nem esticado.
Tudo é grátis e local: o recorte usa o Vision do próprio macOS. Não há conta nova, API nem serviço pago.

**Situação:** este modo é a **reserva** até os modelos 3D ficarem prontos (trabalho separado). Os PNGs de frente,
3/4, perfil, costas, 3/4 de costas e o retrato servem também de **entrada para o gerador 3D** (multi-vista).

## Como funciona
- `personagens/personagens.json` é o **manifesto editável**. Por agente ele guarda: a folha, a altura real (`altura_m`) e os
  retângulos `ret` = [x, y, largura, altura] em pixels da folha (1536x1024) das **vistas** (frente, tres_quartos, perfil,
  costas, tres_quartos_costas), das **poses** (sentado, andando, comemorando…), das **expressões** e do **retrato**.
  Nas poses sentadas, `assento` marca o ponto onde o bumbum encosta e `apagar` lista polígonos que somem (cubo, pedra, bola, pufe).
  Cada vista tem `altura_rel` (altura da figura ÷ altura em pé).
- `ferramentas/recortar-personagens.swift` lê o JSON e gera `personagens/<slug>/<nome>.png` com fundo transparente, borda sem
  halo cinza e cor "sangrada" nas bordas (não escurece quando reduz). Também gera `personagens/indice.json`: tamanho, ponto do pé,
  metros por pixel e altura relativa de cada PNG. O escritório lê só esse índice.
- `personagens-folhas.js` é o motor dos sprites (`?bonecos=folhas`; era o padrão até 20/11/2026). Cada personagem é um recorte em pé na cena, **sempre virado para a câmera**,
  sem achatar mesmo vista de cima. Ele troca de imagem com um *cross-fade* de 0,25 s, sem deformar a arte.
  - Na mesa (parado ou trabalhando): **sentado** na cadeira da própria sala, com o notebook, tablet, celular ou caderno da folha. Só levanta
    depois de muito tempo parado (regra antiga do CEO; `?rapido` encurta). Ao receber tarefa dá um pulinho.
  - Terminou: levanta e **comemora** ~6 s na frente da cadeira, depois senta.
  - Em pé (passeio, janela, planta, sofá): a vista vem do ângulo entre a câmera e para onde ele olha: frente, 3/4, perfil,
    3/4 de costas, costas. O outro lado é a mesma imagem espelhada, o que dá **8 direções**.
  - Andando: a vista segue a direção do passo (frente, pose "andando" de lado, 3/4 de costas, costas), com sobe-desce.
    Quem não tem pose andando na folha (Armando e Thiago) anda com a vista 3/4.
  - Visita e encontro: quem visita a sala de um colega fica de frente para ele e os dois conversam (balão 💬). Dois agentes que se
    cruzam no corredor param, ficam de frente, acenam e conversam 3 a 6 s, depois seguem. Quem está andando acena para o
    gerente controlado.
  - Sombra redonda no chão. Mesa, monitor e encosto atrás não cortam o personagem; parede ou móvel na frente cobre.
- As cadeiras das salas viraram para a sala (o personagem sentado aparece de frente). Isso vale só no modo folhas.
- Painel lateral: a lista mostra o rosto da folha e muda a expressão conforme o status (neutro, pensando trabalhando, rindo ao concluir).
  O detalhe mostra o retrato e a faixa de expressões, com a atual destacada.

## Endereços
- Escritório: desde 20/11/2026 o padrão são os MODELOS 3D das folhas (`personagens-3d.js`, ver `modelos/3d-folhas/LEIA-ME.md`).
  Sprites das folhas: http://localhost:5173/?bonecos=folhas · `?bonecos=lowpoly` volta aos bonecos low-poly ·
  `?bonecos=trellis` (ou pixar/antigo) volta ao personagem.js.
- **Demonstração** (só nesta tela, não mexe em pedidos, feed nem eventos): `?demo` na URL ou a tecla **M**. Eles trabalham, comemoram e passeiam.
- Conferência para aprovar: http://localhost:5173/teste-folhas.html. Mostra a folha original com os retângulos, todos os recortes sobre
  xadrez, a fila na escala do escritório e o palco "ao vivo" com seletor de personagem e animação.
  Parâmetros: `?p=gerente-geral&a=andando&giro`.

## Trocar um personagem (ou dar a folha a outro agente)
1. No `personagens/personagens.json`, troque a **chave** do bloco pelo slug do agente (nome do arquivo em `.claude/agents/`, sem .md).
   Exemplo: a folha 01 está com `especialista-instagram`; para dar ao editor de podcast, troque a chave por `editor-viral-podcast` e dê a
   folha 08 a outro slug.
2. Rode `bash ferramentas/recortar-personagens.sh` na pasta "Agencia IA Dream" (~2 min para todos; `bash ferramentas/recortar-personagens.sh <slug>` faz só um).
3. Recarregue o escritório e a teste-folhas.

## Acrescentar um personagem novo
1. Salve a folha em `referencias-personagens/` (mesmo layout: linha 1 = 5 vistas + retrato; linha 2 = expressões; linha 3 = poses).
2. Rode `swift ferramentas/recortar-personagens.swift --detectar <folha>`. Ele lista os blocos [x, y, w, h] achados sobre o fundo cinza.
3. Copie um bloco do JSON, troque a chave e a `folha` e cole os retângulos. Nas poses sentadas, marque `assento` e, se sobrar cubo, use `apagar`.
   Use `foco` [x, y, w, h] quando um objeto grande (cavalete, quadro) estiver no recorte.
4. Rode o script e confira na teste-folhas. Se a escala de uma pose ficar diferente, ajuste `altura_px` nela
   (é a altura da figura em pé na folha, em pixels).

## Limites (honestos)
- É **imagem plana**: braços e pernas não se mexem de verdade. O movimento é troca de vista/pose + sobe-desce + cross-fade.
  Os movimentos humanos virão dos modelos 3D.
- Só há UMA pose sentada por personagem, sempre de frente. Se a câmera for para trás de quem está sentado, ele continua de frente.
- A folha só tem o perfil **direito**; o esquerdo é o mesmo espelhado. Logos espelham também ("W" e "M" ficam iguais, a coroa é simétrica).
- Nitidez: cada vista tem ~150x400 px na folha. De perto (Assumir o Gerente) fica um pouco macio.
- Lívia (sentada no chão de pernas cruzadas na folha) e Gustavo/Marina sentam de pernas cruzadas na cadeira.
- Os recortes vêm do Vision do macOS. Onde ele juntou objeto e pessoa (cubo da Marina e do Gustavo, pedra e mochila do Nunu, pufe do
  Rogério), o JSON tem polígonos `apagar` feitos à mão.

## Arquivos
`personagens-folhas.js`, `personagens/` (JSON, índice e PNGs), `teste-folhas.html`, `ferramentas/recortar-personagens.swift` e `.sh`.
Também mexi em: `escritorio.js` (motor padrão, cadeira virada, rosto no painel, conversas e encontros, modo demo, etiqueta acima da cabeça),
`mundo-salas.js` (opção `cadeiraParaFora`), `estilo.css`, `servidor.mjs` (tipo `.webp`).
Backups: `antigo/*-antes-folhas.*`. Versão com esqueleto 2D (cancelada pelo CEO): `antigo/personagens-folhas-com-esqueleto-cancelado.js`.
Prints e vídeos: `comparacao/folhas-*.png` e `comparacao/folhas-movimento-*.mp4`.
