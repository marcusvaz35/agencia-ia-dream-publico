# Mineração de reacts sobre edição de vídeo (CEO, 17/11/2026)

Complementa `conhecimento/mineracao-viral.md` (não o substitui). Vale para os reacts do @marcusvazb (09:00 e 12:00). Responsável: `especialista-ganchos`.

## Os 3 temas novos
1. **Gravar vídeo com celular:** técnica, enquadramento, luz, áudio, estabilização, truques de câmera.
2. **Editar vídeo no celular:** CapCut, Edits, InShot, VN, legenda, efeitos, transições.
3. **Editar com IA / Claude:** Claude Code, HyperFrames, cortes e legendas automáticos.

## Critério (reforço do CEO, 17/11/2026)
**≥ 1.000.000 views E ≥ 40.000 curtidas E ≥ 20.000 compartilhamentos**, tudo conferido na tela, com a data. Se o criador esconder alguma métrica ou faltar uma, o vídeo NÃO é validado. **Só conteúdo BRASILEIRO (criador brasileiro, fala em português). Estrangeiro só se for SEM FALA (imagem, música ou texto na tela, entendível sem áudio); estrangeiro com fala é descartado mesmo que passe nas métricas (regra do CEO, 17/11/2026).** Ler comentários antes de adotar (hate, erro técnico apontado e desinformação = descartar). Descartar política, bebê real, repost de telejornal e dica errada.

## Como conferir cada número (o que funcionou em 17/11)
- **Curtidas · comentários · repostagens · compartilhamentos:** página do post `/p/<código>/`, coluna de ações, nessa ordem (o 4º número é o compartilhamento). É o filtro mais rápido: quase todo vídeo cai aqui (a maioria tem menos de 20 mil compartilhamentos).
- **Views:** a página do post NÃO mostra. Ler no tile do vídeo na aba `perfil/reels/` (rolar até achar). Se o vídeo não aparece lá (colaboração, fixado ou removido), a view não foi conferida, então não é validado.
- **Comentários:** o texto da página do post traz os primeiros comentários.
- Ritmo: 2 s de espera por post; lotes de ~10; nenhum 429 em ~90 páginas. Aba única, fechada no fim. Nada de curtir, seguir, comentar ou salvar.
- Download: `yt-dlp -f "best[ext=mp4]/best" https://www.instagram.com/reel/<código>/` funciona sem cookies; conferir com `ffprobe`. Transcrição: `whisper-cli` com o modelo em `~/Library/Application Support/NOVA/models/`.

## Fontes e buscas que funcionaram
- Busca por palavra-chave (`/explore/search/keyword/?q=...`): "editar video no celular", "editar no capcut", "como gravar video com celular", "claude code editar video", "editar video com ia", "ia que edita videos", "ai video editing". Trazem mais vídeos grandes que as hashtags.
- **Hashtags `#capcut` e `#editarnocelular` não funcionaram** (anúncios e posts pequenos).
- Criadores que passaram: @filmmaker.dev, @withgeorgy, @kate.telek (gravação); @marcustiko, @diztoni, @srm.template (celular); @gabrielsaab (IA). Removido pela regra brasileira: @justyn.ai.

## Lições
- **Gravação:** os campeões são curtos (7 a 12 s), sem fala, com antes e depois. Em inglês vale, porque se entende sem áudio. Nenhum em português passou.
- **Edição no celular (PT):** passa o vídeo que ensina UM detalhe (fade out, remover silêncio), não o programa inteiro.
- **IA:** passa quem abre com a prova ("esse vídeo foi editado por IA"). Vários são anúncio de app (comentar uma palavra para receber o link) e publi: avisar e dar opinião própria no react. Nenhum em português com "Claude edita vídeo" passou nos três números em 17/11; @justyn.ai (Claude, em inglês falado) passou nas métricas e foi descartado pela regra brasileira.
- Cuidado com "dois toques e segue", "comente X" e vendas no fim: cortar o trecho antes.
- Resultado da 1ª rodada: 7 aprovados de ~90 conferidos; ver `entregas/clientes/marcus/react/2026-11-17-mineracao-edicao-video.md`.
