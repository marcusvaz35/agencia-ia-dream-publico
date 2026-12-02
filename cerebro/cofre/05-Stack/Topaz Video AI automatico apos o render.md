---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, video, topaz, qualidade]
criado: 2026-11-20
resumo: Comando do Topaz Video AI 6.0.2 pelo ffmpeg do app; desde 23/11/2026 NÃO roda automático, só com --com-topaz quando o CEO pedir
---
# Topaz Video AI automático após o render

> **Mudou em 23/11/2026:** o Topaz não é mais automático. Só roda com `--com-topaz`, quando o CEO pedir. Ver [[Topaz so quando o CEO pedir]].
- Pedido do CEO (20/11/2026): vídeos saíam "sem qualidade"; após cada render, rodar o Topaz com Enhancement → Focus Fix Normal, Dynamic: Fix compression 100%, Improve detail 100%, Sharpen 70%, Reduce noise 70%; arquivo ao lado do original; o CEO recebe o melhorado.
- O comando exato sai dos logs do app (`~/Library/Application Support/Topaz Labs LLC/Topaz Video AI/logs/*.tzlog`): Focus Fix Standard = `scale=metade` + `tvai_up=model=prob-4:scale=2:preblur=0:noise=0.7:details=1:halo=0:blur=0.7:compression=1:estimate=8`, encoder `h264_videotoolbox -q:v 82`. Rodar `/Applications/Topaz Video AI.app/Contents/MacOS/ffmpeg` com `TVAI_MODEL_DIR` e `TVAI_MODEL_DATA_DIR` = `.../Resources/models` funciona pela linha de comando (licença do app ok).
- Ferramenta: `ferramentas/topaz-melhorar.sh "<vídeo>"` → `<vídeo>_topaz.mp4` (+faststart) e `<vídeo>_topaz-leve.mp4` (< 9,5 MB, 720p). `ferramentas/video-pronto.mjs` chama antes de copiar para VIDEOS-PRONTOS (pular com `--sem-topaz`). Velocidade ~0,36x tempo real no Mac M5 (≈3 min por minuto).
- Regra registrada no CLAUDE.md da Agência (seção Vídeos prontos).

Projetos: [[Agencia IA Dream]]
- 23/11/2026: para um vídeo já registrado em VIDEOS-PRONTOS, rodar `topaz-melhorar.sh`, registrar o `_topaz.mp4` com `video-pronto.mjs` e marcar a linha antiga como `[-]`. Se a descrição já tiver "(Topaz)", o nome pode sair com "topaz_topaz"; não repetir a palavra no nome curto.
- 29/11/2026: 3 cortes de culto (live do YouTube 1014 px ampliada para 9:16) passaram no Topaz a pedido do CEO, ~1 min 50 s cada para 36–48 s de vídeo (mais rápido que os ~3 min/min previstos). Comparação de quadro: barba, tecido e anel bem mais nítidos, sem deformar rosto nem letras de pincel. Em fonte de transmissão ampliada o Topaz compensa bem.
- 30/11/2026: mais 3 cortes de culto (22–27 s, gravação 1920x1080 ampliada para 9:16): ~1 min 25 s cada, com ganho grande no rosto (barba, óculos) e nas letras. Conferir sempre rosto + letra gigante + cartão antes de enviar. Aplicar o Topaz só DEPOIS de fechar correções de imagem (recorte, cor), para não refazer.

- **01/12/2026:** medido em 3 cortes de culto com texto grande: 34 s em 1 min 22, 41 s em 1 min 54 e 23 s em 53 s (cerca de 2,5x a duração). Texto, cartão branco e film burn passam sem estragar; quadros e LUFS iguais. Rodar `topaz-melhorar.sh` direto em Renders e registrar o `_topaz.mp4` com o `video-pronto.mjs` evita refazer a cópia leve; deixar só a versão Topaz na pasta do dia.
- 01/12/2026, corte de podcast em tela dividida (recorte de fonte 1080p): funcionou bem, sem cara de plástico nos rostos; 53 s em cerca de 2 min.
- **Em fila (02/12/2026):**
  - Ao rodar vários vídeos num laço `while read`, chamar o `video-pronto.mjs` com `</dev/null`. Sem isso, ele lê o resto da lista e só o primeiro vídeo sai.
  - Não pôr "(Topaz)" na descrição: o script já acrescenta.
