---
tipo: aprendizado
projetos: [todos]
tags: [aprendizado, video]
criado: 2026-11-11
atualizado: 2026-11-11
resumo: Gravação HDR do iPhone usada direto fica estourada/lavada; converter para SDR antes
---
# Video HDR do iPhone estoura

Aconteceu nas reações da tela dividida (11/11/2026). Correção: [[avconvert HDR para SDR]].

Projetos: [[Agencia IA Dream]]
- 16/11/2026: o carro-0830.py entrega H.264 8-bit SDR mas com a etiqueta de cor do HDR (HLG/bt2020) herdada no átomo `colr` do MP4 — no iPhone/Instagram isso pode estourar o vídeo. Conferir `ffprobe color_transfer` no arquivo final (deve ser bt709). Correção sem recodificar: trocar no átomo `colr nclx` primaries 9→1 e transfer 18→1 (2 bytes; `h264_metadata` do ffmpeg NÃO mexe no `colr` e remux por .h264 bruto quebra os timestamps).
- CAUSA REAL do "amarelado" (16/11/2026): o -sdr.mp4 do carro-0830.py saiu HEVC 10 bits AINDA em HLG/bt2020 (o avconvert não converteu), então os pixels eram HLG; o vídeo final ficou lavado/amarelado, e piorou quando o átomo colr foi trocado para bt709. Correção: reconverter o bruto com `avconvert -p Preset1920x1080` (sai H.264 bt709) e rerenderizar com o mesmo plano.json (~40 s). A ferramenta agora confere que o SDR é bt709 e para se não for. NUNCA só trocar a etiqueta de cor: conferir a MÉDIA RGB/aparência contra o bruto e o ffprobe `color_transfer`.

- Arquivos gigantes em disco externo (ex.: gravação de Zoom 36 GB 4K/73 min, 17/11/2026): comando de folha de contato com fps=1/60 sobre o arquivo inteiro passa de 120 s; usar `-ss` antes do `-i`, extrair o áudio uma vez, proxies baixos só dos trechos candidatos e trabalhar em ~/Movies.
