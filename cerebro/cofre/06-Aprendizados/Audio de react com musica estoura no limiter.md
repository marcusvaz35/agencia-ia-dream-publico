---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, video, audio, react]
criado: 2026-11-17
resumo: Em react com clipes de música alta (gravar/template), loudnorm a −14 LUFS estoura o pico; usar −16 LUFS + alimiter e remedir
---
# Áudio de react com música estoura o pico
- 17/11/2026: combo de 3 clipes de música alta saiu com pico +2,2 dBFS em −14 LUFS; limiter a 0,84 ainda deixou −0,1 dBFS. Resolveu com alvo −16 LUFS (pico −1,4). Sempre remedir o arquivo final (ebur128) depois do AAC.
- Montador: `entregas/clientes/marcus/react/_fonte/montar_react_edicao.py` (campo `lufs` por vídeo). Ver [[Reacts de edicao de video no perfil do CEO]].

Projetos: [[Agencia IA Dream]]
