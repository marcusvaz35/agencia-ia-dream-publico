---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [video, recorte, ffmpeg, hyperframes]
criado: 2026-11-23
atualizado: 2026-11-23
resumo: Tirar verde e azul da pessoa inteira no recorte deixa cabelo e roupa roxos; limpar só a borda e manter o miolo com a cor original
---

# Limpeza de cor no recorte deixa a pessoa roxa

- 23/11/2026, reel "analisar vídeos com Claude" de [[Agencia IA Dream]]: fundo com luz verde-azulada deixou franja no cabelo. O filtro `despill` aplicado no quadro inteiro tirou a franja, mas deixou cabelo e camisa pretos com cor roxa.
- Correção: separar uma máscara do miolo (alfa com 5 erosões + desfoque leve), tirar a saturação só da borda (`hue=s=0.15`) e devolver a cor original no miolo com `maskedmerge`. O alfa final continua com 1 erosão + `gblur=0.8`.
- Como evitar: depois de limpar um recorte, comparar no mesmo vídeo a pessoa no cartão com a pessoa na tela cheia. A cor da pele, do cabelo e da roupa tem que ser igual.
