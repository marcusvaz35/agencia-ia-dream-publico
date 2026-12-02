---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [editor-de-video, graficos, motion, explainer]
criado: 2026-11-12
resumo: Nova tarefa do editor — transformar texto, áudio ou vídeo falado do CEO em vídeo com gráficos explicativos animados (estilo claro, preto + azul, uma cena por ideia)
---
# Vídeo com gráficos explicativos

- Pedido do CEO (12/11/2026) com exemplo de 30 s (`conhecimento/referencias-video/exemplo-graficos-explicativos.mp4`). Spec completa em `conhecimento/video-com-graficos.md`; tarefa registrada em `.claude/agents/editor-de-video.md`.
- Estilo: fundo off-white com grade fraca; preto + um azul; cada frase = cena com etiqueta pequena no topo, título grande (2ª linha em serifa itálica azul), gráfico em traço que desenha a frase (máquina, pílulas, fluxo com setas, bolinhas, checklist, porta), rodapé com rosto do narrador em desenho + legenda curta com palavra-chave azul sublinhada; gráfico entra na palavra falada.
- Fluxos: texto → cenas + narração + gráficos; áudio → transcrição por palavra + gráficos; vídeo falado → mescla da pessoa com gráficos. Mostrar plano de cenas na 1ª vez. Sem números inventados; nada vai ao ar sem OK; voz clonada só com OK de custo.
- Estado: aguardando o texto do primeiro vídeo do CEO. Relacionado: [[Explainer 3D maquina de edicao (referencia do CEO)]].

Projetos: [[Agencia IA Dream]]

- 1º texto recebido (12/11): notícia da Cheirin Bão. Padrão de texto de notícia para narrar: gancho que fala com o público-alvo no 1º segundo, ordem novidade → como funciona → prova → tamanho → escala → fecho de 1 frase; números por extenso; ~115 palavras ≈ 40–45 s; usar só fatos do texto do CEO e pedir fonte/data antes de publicar.

- 2º pedido (13/11, ~01h30): vídeo com o ÁUDIO do Eduardo já gerado pelo CEO no ElevenLabs (`~/Downloads/ElevenLabs_2026-11-13T01_27_05_Eduardo_ivc_s30_sim75_v4.mp3`, 36,3 s) exemplificando a fala com gráficos + vídeos + fotos reais da pasta `/Volumes/HD 1TB/bostom/` (11 vídeos — IMG_6424.MP4 1080×1920 79 s e IMG_6684–6691/6702/6703.MOV 4K iPhone com rotação — + subpasta fotos; ignorar `._*`). Estética = `exemplo.mp4` (off-white + grade, etiqueta, título bold + itálico azul, legenda com palavra-chave sublinhada) com cenas reais alternando com cenas gráficas. Executor: editor-de-video; saída `entregas/clientes/eduardo-schroeder/videos/2026-11-13/boston-<tema>.mp4` + leve. Assunto a confirmar pelo áudio (provável Cheirin Bão/Boston). Em andamento. Aqui a voz clonada foi gerada pelo CEO (sem gastar créditos pela Agência).

- Resultado (13/11): `boston-expansao-eua` — 11 cenas (5 reais + 6 gráficas) alternando B-roll do CEO em cartão arredondado com título/etiqueta e diagramas (pílulas, setas, checklist, calendário "NOV 20", pin de localização); pad sintético ~22 dB abaixo da voz + 12 sons sutis; −14,1 LUFS; fonte/legenda do exemplo. Lições: iPhone .MOV = HDR HLG com rotação −90 → converter para SDR 1080×1920 sem esticar; o rosto do rodapé NÃO pode ser o desenho do exemplo (não é o cliente) — trocar por arte do Eduardo ou omitir; evitar pessoas desconhecidas nas cenas de B-roll; só entram números que estão na fala.

- Padrão do rosto/apresentador (CEO, 13/11): o rosto desenhado do rodapé tem tamanho variável — começa GRANDE (abertura), ENCOLHE com ease ~0,45 s (iniciando ~0,1 s antes do corte) quando entra imagem real, CRESCE (médio) nas cenas só gráficas e volta grande no fecho; boca sincronizada ao áudio (energia+timbre+transcrição; alinhamento por letra do ElevenLabs só com permissão `forced_alignment`). Cuidado: arte de baixa resolução (164 px) fica suave quando grande; reposicionar diagramas para não bater no rosto; manter legenda em y≈1500.

- Rosto falando por IA (13/11, v6 — padrão final): gerar no ElevenLabs Image & Video › Lip sync (HeyGen Avatar 4, 1:1, 1080p, 1 geração; custo 606 créditos/s) a partir do retrato do cliente e do áudio; baixar; alinhar por correlação com a voz; remover branco com multiply sobre o fundo off-white; `fps=30`; recortar cabeça/ombros; alternar tamanhos (grande na abertura/fecho, pequeno nas cenas com imagem, médio nos gráficos). Conferir b/p/m e a cadência em tela cheia.

- Trocar a voz de um Reel já montado (13/11, Wilton): transcrever a nova voz com whisper local; conferir se o texto é o mesmo; montar mapa palavra a palavra (voz antiga → nova) e recalcular entradas, cortes, legenda e sons; reaplicar o mix (−14 LUFS). `render_wilton.py` aceita `WORDS_PATH/TOTAL/SFX_OUT/VOZ`. Versão "sem rosto" = flag `--sem-rosto` (cartões maiores e diagramas reposicionados).
