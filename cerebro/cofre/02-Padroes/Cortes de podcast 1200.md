---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, video, podcast, eduardo]
criado: 2026-11-11
atualizado: 2026-11-11
resumo: Cortes de podcast do Eduardo para as 12:00 — pilares empresário/Deus/negócios, mesmo visual do carro, banco de 10–15 cortes, 5 primeiros rápido
---
# Cortes de podcast 1200

- Brutos em `clientes/eduardo-schroeder/videos-brutos/podcast/` (episódios horizontais 1920x1080: Gemini Cast #07, PodCafé).
- Trechos do Eduardo com opinião forte, história real, virada; um clipe = uma promessa; 30–75 s.
- Visual igual ao [[Video do carro 0830]]: 9:16 pelo rosto, gancho de fala, headline caixa branca ~5 s, legenda 1 palavra, sem respiros/muletas, sem trilha.
- Entrega: banco em `entregas/clientes/eduardo-schroeder/podcast/` + clipes com versão leve < 9,5 MB; transcrever 1 vez, renderizar 1 vez ([[Rapidez para cumprir prazos]]).

## Lições do Gemini Cast #07 (11/11/2026)
- Transcrição de 1h15 levou ~26 min (passo mais lento); render + portão 35–75 s por clipe.
- Episódio horizontal com várias câmeras: conferir 2 quadros por clipe (começo e meio) — o portão não pega enquadramento ruim (plano aberto com logo do cenário, rosto saindo da borda).
- Headline começa em x 140 (zona segura do portão), não em x 40 como no carro.
- Script próprio: `~/Movies/agencia-podcast/podcast-cortes.py` + `lote.sh`; banco em `entregas/clientes/eduardo-schroeder/podcast/`.

## Lições do PodCafé (14/11/2026)
- Transcrição de 47 min levou ~2,5 min; lote todo ~17 min.
- PodCafé: Eduardo fica à direita no plano aberto; câmera lateral mostra marca d'água PODCAFÉ na borda — script ganhou opções por episódio (`lado`, `topo_aberto`, `zoom_medio`, `tempos`), pasta de trabalho `pc01`, `lote.sh` aceita `PASTA=`.
- Política (juros, candidato) fica fora do banco; temas de família/álcool/acidente pedem OK do Eduardo.

Projetos: [[Agencia IA Dream]]
