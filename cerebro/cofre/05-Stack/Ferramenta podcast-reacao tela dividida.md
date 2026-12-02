---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, edicao, podcast, tela-dividida]
criado: 2026-11-17
resumo: ferramentas/podcast-reacao.py monta cortes 9:16 de podcast com tela cheia/dividida, gancho, legenda e -14 LUFS a partir de um plano JSON; lições do 1º uso
---
# podcast-reacao.py
- Entrada: plano JSON (segs com palavra inicial/final, modo feed|split, tempo da reação), palavras.json do preparar.py e cameras.json (close/dupla/geral por segundo, via cor do letreiro).
- Rodar: `uv run --with pillow --with numpy python ferramentas/podcast-reacao.py <plano.json>`; `--plano` só confere a divisão.
- Lições: o ffmpeg deste Mac não tem drawtext (usar PIL); o feed do programa só tem a câmera que foi ao ar, então reação limpa do apresentador (boca fechada) é escassa — achar por movimento da boca e conferir em quadros; Whisper erra valores (R$4,00 = "quatro mil") e nomes; render longo interrompido deixa mp4 sem moov (refazer).
- Ver [[Podcast com tela dividida de reacao]].

Projetos: [[Agencia IA Dream]]

- 21/11/2026 (podcast "10 milhões em dívidas → 620 lojas", fonte YouTube 1080p): o editor copiou o script para `_CLAUDE/scripts/podcast-reacao-ep.py` do projeto e ajustou a cópia, sem mexer no original.
  - Enquadra pelo rosto medido em cada troca de câmera e desvia da faixa com o nome do apresentador, queimada no vídeo a cada ~4 min.
  - Ajustes exigidos pelo portão de conferência: o gancho começa em x≈140 (o portão aceita texto em x 140–940) e, na tela dividida, a legenda fica logo acima da divisa (y≈925), porque luzes do teto embaixo atrapalhavam a leitura.
  - A fonte 1080p do YouTube, ampliada 1,6–2,4x, fica mais lisa mesmo com Topaz.
- 23/11/2026 (Papo Concreto ep. 3): a 1ª versão saltava entre recortes dentro da mesma tomada, contra a regra de câmera parada. Na cópia do script, usar um único recorte por tomada e por modo. O letreiro "CHEIRIN" do cenário gera falso alarme no portão; conferir os textos da edição na versão só-texto.
- Em lote no shell, chamar `video-pronto.mjs` com `</dev/null`: o ffmpeg interno consome a lista do `while read` e pula itens.
