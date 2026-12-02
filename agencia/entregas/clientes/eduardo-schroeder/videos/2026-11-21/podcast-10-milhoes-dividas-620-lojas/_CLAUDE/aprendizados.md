# Aprendizados — podcast "R$ 10 milhões a +620" (21/11/2026)

- Edits (MCP metapilot-native) fora: usado `podcast-reacao.py` copiado e ajustado (`_CLAUDE/scripts/podcast-reacao-ep.py`).
- Whisper no episódio inteiro escorrega 0,5–1 s (tempos em grade de x.90). Retranscrever só as janelas usadas com `-dtw large.v3.turbo` (`retranscrever.py`). Mesmo assim o início de palavra pode vir até 0,4 s atrasado: emendas sempre medidas na onda (silêncio de 80 ms antes / 120 ms depois), nunca no tempo cru.
- Episódio de YouTube com 1 câmera de dois planos: enquadrar pelo rosto medido (YuNet a 2 qps, `medir_cameras.py` + `trilhas.py`), recorte novo a cada corte de câmera.
- Close de UM rosto é ambíguo (Eduardo ou apresentador): listar e conferir por miniatura (`tomadas_um_rosto.py`). Aqui só 981,9–984,4 era o apresentador.
- O canal queima a faixa "nome + Inscreva-se" de ~4 em ~4 min (y 850–1000): achar com `achar_faixa.py` e não deixar o recorte descer ali.
- Falas que parecem do Edu podem ser do apresentador ("as nossas atitudes fazem parte do milagre", "jogar a rede"): conferir na imagem quem mexe a boca.
- Reações: folha do rosto do apresentador a cada 0,5 s antes de usar; descartar risada aberta, boca mexendo e o "O" de susto.
- Portão da skill usa zona x 140–940 (mais estreita que a do CEO, x 65–1015): gancho começa em x 140; legenda até ~680 px de largura.
- AAC sobe o pico ~0,05 dB: loudnorm com TP −2,2 para fechar ≤ −1,5 dBTP.
