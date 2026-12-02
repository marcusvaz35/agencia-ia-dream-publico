---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, ffmpeg, cor, bt709, exportacao]
criado: 2026-12-02
atualizado: 2026-12-02
resumo: O h264_videotoolbox ignora -color_primaries/-color_trc e sai com primárias e transferência "unknown"; marcar bt709 com o bitstream filter h264_metadata, sem recodificar
---
# h264_videotoolbox não grava bt709 sozinho
- 02/12/2026, criativos das máquinas: o arquivo saiu com `color_space=bt709` mas `color_primaries` e `color_transfer` = unknown, mesmo com `-color_primaries bt709 -color_trc bt709`.
- **Correção no encode:** `-bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0`.
- **Correção num arquivo pronto:** `ffmpeg -i in.mp4 -map 0 -c copy -bsf:v h264_metadata=... out.mp4`. É rápido e não perde qualidade.
- Conferir sempre: `ffprobe -select_streams v -show_entries stream=color_primaries,color_transfer`.

Projetos: [[Agencia IA Dream]]
