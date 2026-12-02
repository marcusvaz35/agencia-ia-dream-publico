---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [edicao, palestra, transmissao, youtube, vertical]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: Para tirar cortes verticais de uma transmissão de 3 h do YouTube, recorte primeiro a janela de cada palestrante sem recodificar e só depois transcreva e edite. A transmissão costuma não ter plano de plateia, e a fonte de 1014 px fica mole quando é ampliada.
---
# Cortes de transmissão longa do YouTube

- **Caso:** CN Business Conf, 28/11/2026. Transmissão de 3h21, 1920x1014, 60 fps, com um corte por palestrante.
- **Memória:** recodificar a fonte de 3 h estoura a memória. Por isso o primeiro passo é recortar a janela de cada palestrante sem recodificar (cópia direta). Depois vêm a transcrição e o corte. O método está no fim de `conhecimento/edicao-palestras.md`.
- **Sem plateia:** a câmera da transmissão fica só no palco e no telão. Os "rostos" que aparecem são fotos no telão. Um estilo de referência que usa plateia em preto e branco não dá para copiar, e isso precisa ser dito, sem inventar plateia com IA.
- **Nitidez:** com 1014 px de altura, o recorte vertical é ampliado cerca de 1,9 vez em plano aberto. Aproximar mais deixa a imagem mole, então a aproximação vai só no gancho e nos destaques, até uns 1,2 a 1,35.
- **Câmera parada:** a pessoa anda pelo palco. O modo `camera_estavel` do `palestra_4k.py` agora acompanha com panorâmica suave (`anda_x`, `suave_s`).
- **Divisão do trabalho que funcionou:**
  - o editor de palestras faz o corte limpo (vertical, só voz, `palavras.json` e `ganchos.md` com os destaques);
  - o editor de vídeo faz o acabamento no estilo da referência, com um molde reutilizável.
- Ver [[Corte de pregacao de transmissao ao vivo - armadilhas]], [[Editor de palestras - cortes de impacto]] e [[Agencia IA Dream]].
- 29/11/2026 (culto CN Alphaville, live de 2h17): `--download-sections` numa live gravada (yt_live_broadcast) devolveu pedaços de só 5 s. O que funcionou: baixar o formato 1080p inteiro com `yt-dlp -N 16 -f 299` (2 GB em ~1,5 min, ~21 MB/s) + o áudio 140 e recortar local com ffmpeg. Antes, um 144p (`-f 160`) dá folhas de quadros a cada 30 s para achar louvor, pregação, ministração e planos de plateia.
- O whisper na live inteira "inventa" texto na música ("Legenda por Sônia Ruberti", "A CIDADE NO BRASIL" repetido): transcrever só a faixa da pregação, achada pelas folhas.
- Essa live TEM planos de plateia: durante o louvor e na ministração do fim (mãos levantadas), mas com a letra da música ou o QR "faça parte" embaixo — recortar evitando.
- 29/11/2026 (live CN Alphaville): o áudio da live veio com os 2 canais em FASE INVERTIDA — somado em mono (celular com 1 alto-falante) a voz cai ~20 dB. Conferir a correlação L/R e, se for o caso, usar um canal só (ou inverter um) antes de mixar.
