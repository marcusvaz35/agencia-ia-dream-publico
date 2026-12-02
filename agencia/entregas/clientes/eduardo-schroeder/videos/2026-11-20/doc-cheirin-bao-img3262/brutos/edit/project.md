# Documentário Cheirin Bão · Ashland (IMG_3262)
Vídeos: brutos/ (IMG_3262-sdr.mp4, convertido do HDR HLG do iPhone com avconvert) · projeto: ../doc (montar.py + HyperFrames) · criado em 20/11/2026

## Briefing
- Pedido do CEO: vídeo inteiro bem editado, sem respiros, imagens das cidades citadas, estilo documentário de cinema, efeitos da pasta do CEO, logo Cheirin Bão nos momentos certos, sem Topaz.
- Referência: 36B35D2A-E5DA-4E96-87AA-6D4B85C88A54.MP4 (serifada itálica grande + sans pequena, tela dividida com pílula, quadro com cantos arredondados, cartão branco, light leak).
- Vertical 1080x1920, 30 fps, bt709, −14 LUFS. Nomes de pessoas na tela: só o que é falado na legenda (sem cartela de nome) até o CEO confirmar.
- Nomes na fala (prompt): Cheirin Bão, Ashland, Boston, Belo Horizonte, Lourdes, Shopping Cidade, Anny, to go.

## Decisões
- 20/11 · corte: gancho frio (americanos lotando a loja + "as marcas daqui não têm um café tão bom assim") → abertura em Ashland → Anny → família → perguntas 1 e 2 → americanos → to go → agradecimento → fecho. 170,5 s + 2 s de cartão final.
- 20/11 · saíram: primeira tomada cortada do começo, "mostra um pouquinho aí", pergunta repetida, "traria gente de fora", "eu quero fazer umas perguntas", "Bem bacana", "muito importante essa participação", "não teve oportunidade", "sempre a gente leva alguma coisa", muletas ("ééé", "eu acho que é isso, é uma…").
- 20/11 · trilha: "Dreamer" (Kevin MacLeod, CC BY 4.0). Efeitos: pasta do CEO.
- 20/11 · montagem: doc/montar.py (base ffmpeg com cor/zoom/tela dividida/b-roll 50%, camada HyperFrames com legendas e lettering, light leak do CEO + grão + mixagem). Fotos das cidades: Wikimedia Commons (Pexels/Pixabay bloquearam acesso; Commons não tinha vídeo útil) com Ken Burns. Telefone de uma placa na foto da Praça Sete foi borrado.
- 20/11 · portão PASSOU (−14,1 LUFS, −1,3 dBTP, sem respiro, sem quadro preto). Estampa da camiseta da entrevistada lida como texto: planos com pessoas marcados como gravação no projeto.json; nosso texto conferido à parte (doc_so_texto: 410 linhas, 0 fora da zona). Dado pessoal: 0 achados.
- 20/11 · final: doc/renders/doc-cheirin-bao_final.mp4 (2:52, 265 MB) · leve: doc/renders/doc-cheirin-bao_leve.mp4 (9,4 MB) · avisado com video-pronto.mjs --sem-topaz.
