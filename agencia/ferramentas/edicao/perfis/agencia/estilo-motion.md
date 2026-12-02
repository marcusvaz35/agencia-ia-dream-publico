# Estilo de motion — perfil "agencia"

Origem: análise quadro a quadro da referência do CEO (14/11/2026) em `conhecimento/motion-em-codigo-estilo-hud-verde.md`; `conhecimento/edicao-video.md` §3; exemplo de gráficos explicativos (12/11). Numeração das seções = `conhecimento/fluxo-de-edicao/guias/oficio-motion.md`. Ainda NÃO medido com folhas de contato/optical flow: números abaixo são os observados na análise manual; medir quando o CEO trouxer novas referências.

## Quando há motion
- SIM: reels explicativos, motion, promos, vídeos com gráficos explicativos (estilo claro, preto + azul, uma cena por ideia) e conteúdo de tecnologia/IA (HUD verde).
- NÃO: palestras e cortes de podcast (só voz + legenda de uma palavra + headline). (CEO 13/11/2026)

## Regras
- §1 Velocidade/ritmo: troca de cena a cada 3–5 s num respiro/ênfase da fala; a cada 15–20 s um quebra-padrão; algo muda na tela a cada 2–4 s (EDIT IA PRO).
- §2 Curvas: entradas com desaceleração forte (expo/cubic out), saídas rápidas, leve overshoot, nada linear; stagger 60–120 ms entre itens.
- Texto sincronizado com a fala: palavra entra no tempo exato (medido na onda), palavra-chave acende no momento em que é falada, frase some antes da próxima. Nenhuma palavra dita some.
- Uma ideia por cena, uma metáfora por ideia (alvo = acertar; chuva de losangos = keyframes; tira de filme = quadro a quadro; caixa que digita = prompt; cartões cortados × acesos = antes × depois).
- Transições: varredura de luz, mergulho em túnel de grade, flash de tela cheia, corte seco no pico da palavra. Nunca "slide" padrão.
- Acabamento: grão, vinheta, bloom, leve aberração cromática, partículas, câmera em micro-movimento (push-in lento).
- Rosto livre: nada sobre olhos e boca; peças acima da cabeça quando a pessoa está em cena; cena de tela cheia sem a pessoa: no máximo 1 a cada 15–20 s.
- Ferramenta: HyperFrames (skill `hyperframes`, `hyperframes-registry`, `motion-agencia`); alvo 1080x1920, 30 fps.
