---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, react, tela-dividida, eduardo, ganchos, mineracao]
criado: 2026-11-28
atualizado: 2026-11-29
resumo: Novo processo do CEO para os reacts do Eduardo — gancho do Edu em tela cheia (escolhido entre 63 pelo contexto), minerado em cima com a reação do Edu embaixo, CTA do Edu no fim; base fixa no HD e ferramenta de 1 minuto
---
# React do Edu em tela dividida (gancho, reação e CTA)

- **Pedido do CEO (28/11/2026):** "quero criar um novo processo de vídeos de tela dividida". Ele mandou 3 vídeos:
  - 1, ganchos do Edu (63 frases, 2:55);
  - 2, a reação do Edu (sem fala, 40,5 s);
  - 3, o CTA ("Deixe seu comentário e segue se você gosta desse tipo de conteúdo").
- **Estrutura:**
  1. gancho do Edu JÁ em tela dividida: o 1º quadro do minerado fica congelado em cima e o Edu fala embaixo (correção do CEO, 29/11/2026). É o gancho que combina com o contexto do minerado;
  2. minerado em cima (1080x960) e reação embaixo, com o áudio só do minerado;
  3. CTA em tela cheia.
- **Base fixa:** `clientes/eduardo-schroeder/react-tela-dividida/base/` (`1-ganchos-edu.mp4` + `ganchos.json`, `2-reacao-edu.mp4`, `3-cta-edu.mp4`). O processo completo e a tabela de ganchos por tipo de vídeo estão no `LEIA-ME.md` de lá.
- **Ferramenta:** `ferramentas/react-edu/montar.py` com `plano.json` (minerado, faixas, gancho, topo `cheio`/`encaixe`/`inteiro`, reacao_y 880). Roda em ~1 min e reaproveita o corte pela onda do `tela-dividida-1600.py`.
- **Regras de mineração do CEO para estes reacts:**
  - temas: empreender, empresa, Deus, liderança e reflexão;
  - NÃO pegar meme;
  - se o minerado já é tela dividida, mostrar TODAS as imagens (modo `inteiro`: 9:16 inteiro no centro, com fundo desfocado).
- **Cuidados medidos:**
  - a reação tem uma faixa preta no topo, que varia de y=312 a 732 conforme o plano; o recorte fixo em y=880 serve para todos;
  - no minerado com legenda queimada perto do centro, o modo `encaixe` (faixa ya..yb inteira) evita cortar a legenda na emenda;
  - os ids dos ganchos foram conferidos no `ganchos.json`. Não citar de memória.
- **Teste (28/11):** reel do Guilherme Cristofore, "perdi meu melhor funcionário", com o gancho G43. Saiu com 43,5 s e −14,1 LUFS. Sem a caixa branca na emenda, porque o Edu abre falando; perguntar se o CEO quer a caixa.
  - Aprovação pendente.
- Substitui, nos reacts do Eduardo, o antigo [[Tela dividida 1600]], que usava IMG_4919/4920 e o gancho só em caixa branca. Ver [[Mineracao sem gente muito famosa]] e [[Agencia IA Dream]].
- **Correção do CEO (29/11/2026):** "o gancho já precisa estar em tela dividida, congele o frame do vídeo minerado em cima enquanto o Edu faz o gancho".
  - O vídeo de ganchos fica embaixo com recorte y=360.
  - A reação tem aproximação de 1,15 (y=940), porque no vídeo de reação o Edu está mais longe; com 1,3 os planos fechados dela ficam apertados.
  - Teste v02 entregue, com aprovação pendente.
- **Aprovado pelo CEO (29/11/2026):** "ok ficou muito bom".
- **Regra de legenda (CEO, 29/11/2026):** "quando o vídeo minerado tiver legenda, só acrescente legenda onde não tiver; se não, coloque legenda no vídeo inteiro".
  - O gancho e o CTA do Edu sempre levam legenda: 1 palavra por vez, Avenir Next Bold 76 px, branca com sombra. No gancho fica na emenda (y≈1010); no CTA, no peito (y≈1230).
  - No minerado, a legenda entra só nos trechos sem legenda queimada (`minerado_sem_legenda`), em y≈870.
  - Os tempos vêm do whisper-cli com `-ml 1 -sow`. O srt dele tem blocos sem texto, então é preciso ler linha a linha pela seta.
  - No gancho e no CTA, o texto conhecido substitui o do Whisper quando o número de palavras bate.
  - A legenda é renderizada em PNGs (PIL) e entra por `-f concat` + overlay, porque o ffmpeg do Mac não tem drawtext nem libass.
- **1º lote minerado (29/11/2026):** 10 vídeos no critério 1 mi/40 mil/20 mil, de pessoas diferentes com menos de ~1 mi de seguidores. Mistura: 4 de fé, 4 de empreender/empresa, 3 de liderança/reflexão. Cada um já vem com o gancho do Edu, a anotação de tela dividida, legenda e @ na imagem.
  - Arquivo: `entregas/ganchos/2026-11-29-mineracao-reacts-edu.md`.
  - Esperando o OK do CEO para o download.
  - **Riscos levantados:** vídeo sem fala, música de terceiros (o áudio pode ser bloqueado), tema parecido com reacts já postados, comentário político.
  - **Lição:** duas minerações no Instagram ao mesmo tempo (ganchos + frases) deram erro 429 por ~5 min. Rodar uma de cada vez.
- **29/11/2026:** o CEO aprovou o download dos 10 ("Sim, baixa os 10").
  - **Download:** com o yt-dlp `-S res,br -f "bv*+ba/b"`. Quatro reels só existiam em 720p.
  - **Pastas:** `entregas/clientes/eduardo-schroeder/videos/2026-11-29-react-<slug>/_fonte/minerado.mp4`.
  - **Ferramenta:** o `montar.py` ganhou o campo `borrar`, que desfoca regiões do minerado original no vídeo todo (o @ do criador). Testado.
  - **Montagem:** dois editor-de-video em paralelo (01–05 e 06–10). Cada um usa o seu tmp e grava um PRONTO.txt por vídeo; um Monitor avisa cada um que fica pronto.
- **Minerado que já é tela dividida (react 06, 29/11):** o modo "inteiro" deixaria o vídeo com 540 px de largura. O "encaixe" na faixa útil (ya..yb, incluindo título e as 2 imagens) mostra tudo maior (973 px), com o próprio vídeo desfocado nas laterais. Preferir o encaixe.
  - Marca d'água que ANDA pela imagem: hoje é desfocada numa cópia do minerado, com caixas por intervalo de tempo. Sugestão para a ferramenta: aceitar "de"/"até" em cada região do `borrar`.
  - O título do minerado colado no topo cai sob a barra do Instagram (y < 230). Avisar ao entregar.
- **Quadro congelado:** se o 1º quadro do minerado for clarão ou transição, começar as faixas alguns centésimos depois (react 02 começou em 0,06 s), sem cortar a 1ª palavra.
- **Minerado com cartão final do criador ('Me siga!', 'Gostou do conteúdo?'):** tirar do corte, porque compete com o CTA do Edu (react 08).
- **Bug da ferramenta (react 04):** a emenda gancho→minerado pode ficar com exatos 0,25 s de silêncio (a cauda do gancho mais o PAD), e o respiros.py reprova. O editor tirou 2 quadros do fim do gancho. A corrigir no montar.py: apertar a cauda do gancho (fim + 0,15 em vez de + 0,3).
- **Lote de 29/11: problemas da ferramenta levantados pelos editores** (a corrigir no `montar.py`):
  1. `borrar` sem início/fim: precisou de cópias do minerado (06, 03).
  2. `borrar` quebra com região < ~52 px.
  3. No modo "cheio", o y0 é limitado pela altura original (720p trava em 320).
  4. Com música alta por baixo (07–10), a onda não acha os respiros e empurra as pontas para os vales da música.
  5. A emenda gancho→minerado pode ficar com 0,25 s de silêncio.
  6. Texto do minerado colado no topo (título, frases) cai sob a barra do Instagram (y < 230). Falta uma opção de margem no topo (encaixe menor e mais baixo). Perguntado ao CEO para os reacts 06, 09 e 10.
- Vídeo sem fala, só frases e música (10): cortar no quadro exato da troca de frase, porque a onda não serve.
- **29/11/2026:** o `montar.py` ganhou `topo.margem_topo` (encaixe/inteiro). O minerado encolhe para 960−N de altura e desce N px, e o fundo desfocado completa o espaço.
  - Com 200 px, título e frases do minerado saem de baixo da barra do Instagram.
  - Reacts 06, 09 e 10 refeitos como v02 (o CEO disse "continue" depois da pergunta). Ficaram com −14 LUFS e sem respiros.
  - Usar margem_topo ~200 sempre que o texto do minerado estiver no alto.
- **CEO, 29/11/2026:** "não precisa fazer em todo ficando menor em cima, só faça quando a mineração for necessário, se não deixa tela grande".
  - A `margem_topo` só entra quando o texto do minerado está no alto (06, 09, 10). O resto fica com a tela grande.
- **Headline no estilo do modelo do CapCut (CEO, 29/11/2026; ref. `base/ref-headline-capcut.jpg`):**
  - Visual: texto preto em caixa alta entre aspas, cada linha numa faixa branca justa, Montserrat ExtraBold (eixo 800), selo verde #5CC8A0 de aspas acima. Até 3 linhas, centrada na emenda (x 110–950).
  - O modelo do CapCut em si não dá para abrir daqui; foi recriado pela imagem.
  - No `montar.py` é o campo `headline: {"texto", "ate"}`. O padrão mostra do gancho até 4 s da tela dividida (depois ela sai para não tapar a legenda do minerado). Com headline, a legenda do gancho sobe para y≈560.
  - O overlay da headline precisa de `shortest=1` e da entrada com `-t` igual à duração total, senão o vídeo fica ~6 s mais longo.
  - O texto é a frase mais forte do vídeo, sem repetir o título que já está no minerado.
  - Teste: react 02 v02, enviado ao CEO. Os outros 8 em lote (01 fora, pendente).
- **CEO aprovou a headline no react 02 ("ok pode fazer todos", 29/11/2026).**
  - **Conflito com título próprio do minerado na emenda:** a headline tampava pela metade o título do minerado.
    - Novo campo `headline.de_minerado` (s): a headline entra só depois que o título dele sai.
    - Medido: react 03 sai aos 4,9 s e react 04 aos 5,9 s.
  - **Minerado com caixas de texto o tempo todo** (05): subir a headline (`y_meio` 860) para cobrir a caixa inteira, em vez de deixar pedaços aparecendo.
  - **Opção `headline.selo: false`** (29/11): quando o selo verde tapa a legenda do próprio minerado alinhada à esquerda (react 08), tirar o selo e deixar só as faixas.
  - **Legenda do gancho com headline** (29/11): a y=560 ela caía no rosto do minerado congelado (react 09). Agora fica na altura do selo verde, à direita dele, ou logo acima da 1ª faixa quando não há selo. Os 10 foram refeitos com essa posição.
    - Exceção: com `de_minerado` (headline só depois do gancho), a legenda do gancho volta para y=1010. Na altura do selo ela caía sobre o título do próprio minerado (react 03).
- **Lote final com headline entregue (29/11/2026, ~12:10).** Versões finais: 01 v02, 02 v02, 03 v02, 04 v02, 05 v02, 06 v03, 07 v03, 08 v02, 09 v03, 10 v03. Todas com −14 LUFS, sem respiros e registradas no PARA-APROVAR.
  - **Respiro de exatos 0,25 s na emenda gancho→minerado (react 04, de novo):** nem a `gancho_cauda` nem atrasar o início do minerado resolveram, porque o `pedacos` já apara pela onda. Saída: cortar 0,12 s de silêncio do arquivo final na emenda (trim+concat, crf 17).
  - Campo novo `gancho_cauda` no plano (padrão 0,3).
- **Correção do CEO (29/11/2026): "as aspas estão fora do quadrado verde".** O glifo "“" ancorado em "ms" caía abaixo e fora do quadrado.
  - Agora o glifo é medido pela tinta (textbbox), escalado para ~62% da largura do quadrado e centralizado nele (+4% para baixo).
  - Lição: centralizar glifo pelo bbox real da tinta, nunca pela âncora da fonte.
- **O CEO cancelou o react 06 ("pagar no limite"):** não postar nenhuma versão. Está marcado CANCELADO no PARA-APROVAR e em CANCELADO.md na pasta.
- **Agendados (29/11/2026, com o OK do CEO):** 8 reacts às 16:00, de 02/12 a 09/12 (02, 07, 04, 03, 05, 09, 10, 08), no Instagram do @schroedereduardo.
  - Arquivo cheio pela ponte da porta 8799, conferido por SHA-256 na página; corte Original 9:16, sem música, rótulo de IA desligado.
  - Legenda da pasta, sem @.
  - O 01 está pendente com o CEO (prosperidade) e o 06 foi cancelado.
  - A conta ficou com 16 programados.
  - Detalhe: depois de colar a legenda, a lista de sugestões de hashtag fica aberta; fechar clicando no rótulo "Data", sem escolher nada.
