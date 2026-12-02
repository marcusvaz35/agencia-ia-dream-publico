---
tipo: decisao
projeto: Avatar
data: 2026-11-18
---
# Boca do avatar com LatentSync no fal.ai

Depois de reprovar o MuseTalk local, o CEO escolheu (18/11/2026) o **LatentSync via fal.ai** para o lip-sync do [[Avatar]], em vez de Sync.so (~US$ 2,40–3/min), HeyGen (carteira da API zerada) ou só o Mac.

- Preço público: US$ 0,20 por vídeo de até 40 s; acima, US$ 0,005/s. Chave `FAL_KEY` (conta e crédito do CEO).
- Fila REST: `POST https://queue.fal.run/fal-ai/latentsync` com `Authorization: Key …`; status em `/requests/{id}/status`, resultado em `/requests/{id}` (`video.url`). Entradas são URLs públicas → usar links assinados do Supabase.
- Voz: áudio gerado no MiniMax Audio com a voz salva do CEO e enviado como arquivo (API do MiniMax é cobrada à parte).
- No app: tela `/clone/boca`; a referência é convertida no Mac para 1080p/25 fps/20 s com teto de 8 Mbps — o Storage do Supabase recusa arquivos acima de 50 MB (crf 16 deu 70 MB).
