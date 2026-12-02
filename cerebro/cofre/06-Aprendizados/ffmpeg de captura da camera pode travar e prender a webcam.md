---
tipo: aprendizado
data: 2026-11-19
---
# ffmpeg de captura da câmera pode travar e prender a webcam

No [[Avatar]], um `ffmpeg -f avfoundation -i 0 -frames:v 1 …` (foto de teste da webcam) ficou travado por ~2 dias com a câmera ligada, até o CEO pedir para desativar.

- Sempre rodar captura de câmera com limite de tempo (ex.: `timeout 15 ffmpeg …`) e conferir depois que o processo saiu.
- Para achar quem usa a câmera: `ps aux | grep avfoundation` e `lsof | grep CMIO`.
