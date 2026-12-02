---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, edicao, palestra]
criado: 2026-11-21
resumo: ferramentas/palestra/palestra_vertical.py monta corte de palestra gravada em pé no iPhone em plano aberto — trechos na ordem do plano, zoom por bloco seguindo o rosto, corte pela onda, zona segura nova
---
# palestra_vertical.py
- Criada pelo editor-de-palestras em 21/11/2026 (corte do Wilton, IMG_3336: vertical, HDR HLG, 60 fps, ele de corpo inteiro e pequeno no palco).
- O que faz:
  - monta os trechos na ordem do `plano-corte.json` e aplica zoom próprio por bloco (1,45–1,85x, alternando) seguindo o rosto;
  - corta pela onda do áudio, conferindo o fim de palavra nas emendas;
  - usa as medidas novas da zona segura.
- Não substitui o `editar_palestra.py` (palco com várias câmeras ou fonte 4K) nem o `carro-0830.py`.
- Lições do 1º uso:
  - a legenda de 1 palavra junta palavras que ficariam menos de 0,2 s na tela;
  - sala com eco não foi tratada, porque remover eco estraga a voz;
  - se a fala termina sem fechar a ideia, dizer ao CEO e pedir a continuação.
- Ver [[Palestras so legenda e com contexto]] e [[Editor de palestras - cortes de impacto]].

Projetos: [[Agencia IA Dream]]
