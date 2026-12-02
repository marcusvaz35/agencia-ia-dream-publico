---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, edicao, portao, zona-segura]
criado: 2026-11-21
atualizado: 2026-12-02
resumo: O portão de conferência lê texto no quadro e reprova por letreiros da própria gravação (caminhão, placas, luminárias); conferir os textos da edição numa versão só-texto sobre fundo neutro e marcar os trechos de letreiro como material da gravação
---
# Portão reprova letreiro da própria gravação
- 21/11/2026, video1111 (EUA, caminhão da Sysco e placas de loja): o portão reprovava por texto fora da zona segura, mas o texto era da gravação.
  - Solução do editor-de-video: renderizar só os textos da edição sobre fundo cinza (`portao-so-texto`), que passa sozinho, e marcar os trechos com letreiro como material da gravação.
  - O mesmo tipo de falso alarme no podcast de 21/11 (luminárias do teto) levou a legenda da tela dividida para logo acima da divisa.
- Legenda de 1 palavra sobre céu ou carro branco some: usar sombra mais um contorno fino escuro.
- Ferramenta nova do mesmo vídeo: `ferramentas/edicao/scripts/reel_falado.py`, o motor Python da casa para reel falado (caixa branca, legenda de 1 palavra, etiquetas de capítulo que entram na palavra dita, zoom por frase, SFX CC0 Woven 8–9 dB abaixo da voz).
- Ver [[Ferramenta podcast-reacao tela dividida]] e [[Video do carro 0830]].

Projetos: [[Agencia IA Dream]]
- **01/12/2026, B-roll gerado:** o motor grava as janelas do B-roll (`.br.json`) e o `qa_br.py` só reprova texto fora dessas janelas. Serve para lote grande; mesmo assim, olhar os quadros.
- **02/12/2026, máquinas (5 versões do vídeo 1):** a marca impressa na máquina filmada e a tela dela ("cappuccino") reprovaram o `portao.py`.
  - Os trechos de B-roll foram marcados como blocos `prova` num `projeto.json` mínimo, com `segura_fim`. O início de cada trecho ficou 0,1 s antes, porque o leitor pega o quadro seguinte ao corte.
  - Os textos da edição foram conferidos pela posição exata de cada peça (`criativo.py N --geo`).
  - Um falso alarme escondia um erro de verdade: o risco da lista no papel começava em x 128, fora da zona segura.
