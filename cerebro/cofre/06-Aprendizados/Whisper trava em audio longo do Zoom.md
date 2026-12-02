---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [whisper, transcricao, zoom, audio]
criado: 2026-11-30
resumo: whisper-cli com DTW num áudio de 71 min de Zoom (com silêncios longos) ficou parado sem avançar; dividir em blocos de ~3 min cortados no silêncio, com tempo máximo por bloco, transcreveu tudo em ~4 min
---
# Whisper trava em áudio longo de Zoom
- **30/11/2026:** gravação do Zoom de 71 min. `whisper-cli -dtw large.v3.turbo -nfa` com beam 5 rodou ~9 min a 11% de CPU sem avançar (o log fica em buffer e não mostra progresso).
- **O que funcionou:** dividir o áudio em blocos de 165 a 200 s, cortados no ponto mais baixo da onda; rodar cada um com `-bs 1 -bo 1 -mc 0` e `perl -e 'alarm 90; exec @ARGV'` para matar o que travar; blocos que falham com DTW são refeitos sem DTW.
- DTW só nas bordas: recortar 12 a 30 s em volta de cada corte, rodar com DTW e cruzar com os silêncios da onda. No DTW o tempo da palavra vem até ~0,5 s atrasado quando há silêncio antes: a borda do corte é sempre o silêncio medido, não a palavra.
- Ver [[Corte de palestra pela onda para nao comer palavra]].

Projetos: [[Agencia IA Dream]]
