---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [elevenlabs, voz, tts, roteiro]
criado: 2026-11-24
resumo: Guia que o CEO trouxe para a voz gerada no ElevenLabs soar natural — Eleven v4, força do clone (Similaridade) 50% e Estabilidade 50%, só [casual] no começo, tudo minúsculo e ideias ligadas por vírgula
---
# Voz natural no ElevenLabs (Eleven v4)
- **Origem:** 24/11/2026. O CEO mandou o guia `voz-frank-elevenlabs-natural.md`, que foi feito para o clone profissional "FRANK", e pediu para aplicar. A conta dele não tem o FRANK, então foi aplicado na voz **Eduardo**, por escolha dele.
- **Onde:** só na página web de Text to Speech. A API não tem o ajuste de força do clone.
  - Na tela em português, a "Clone Strength" aparece como **Similaridade**.
- **Ajustes:**
  - modelo Eleven v4;
  - Similaridade (força do clone) 50% e Estabilidade 50%;
  - o resto no padrão.
  - Força do clone alta copia os vícios da gravação; Estabilidade alta deixa a fala monótona e lenta.
- **Texto, antes de colar:**
  - só `[casual]` no começo, nenhuma outra tag. Tag no meio do texto "soca" a palavra seguinte. Tag sempre em inglês e nunca animada (`[excited]`);
  - tudo em minúsculo, porque maiúscula puxa ênfase;
  - ponto trocado por vírgula, com as ideias numa frase corrida. Ponto deixa a fala picotada.
- **Gerar e escolher:**
  - 2 ou 3 takes, ouvindo cada um inteiro, porque o problema aparece no meio;
  - palavra socada se corrige reescrevendo o trecho, não com tag.
- **Antes de tudo:** se a pessoa gravou, usar a gravação (só o Voice Isolator). A voz gerada é só para quando não há gravação.
- Roteiro de exemplo reescrito: `entregas/clientes/eduardo-schroeder/voz/2026-11-24-casa-de-bolos-roteiro-voz.md`.
- Ver [[ElevenLabs pelo navegador quando a chave esta bloqueada]] e [[Agencia IA Dream]].
