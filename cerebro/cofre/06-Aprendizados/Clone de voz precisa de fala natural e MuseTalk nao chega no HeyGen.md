---
tipo: aprendizado
projetos: [Avatar]
tags: [voz, lip-sync, ia-local, musetalk, qwen3-tts]
criado: 2026-11-18
atualizado: 2026-11-18
resumo: CEO reprovou clone local — referência de voz tem de ser fala natural (não "testando som"), e MuseTalk 1.5 no Mac fica muito abaixo do HeyGen em boca/sincronia
---
# Clone de voz precisa de fala natural; MuseTalk não chega no HeyGen

Teste de 18/11/2026 no [[Avatar]], reprovado pelo CEO ("boca não tem nada a ver, voz nada parecida"):
- **Voz:** referência de 9 s com "testando som, um, dois" gera clone sem o jeito de falar da pessoa. Usar 8–12 s de **fala natural** (frase corrida) + transcrição exata (whisper-cli). Qwen3-TTS gera em ~17 s.
- **Boca:** MuseTalk 1.5 MLX recria só a metade de baixo do rosto em 256×256; sincronia fraca, pior com bigode/barba. O pipeline do projeto estava igual ao `scripts/build_video.py` do repo (só faltava o blend bisenet "jaw"), então o limite é do modelo.
- No MacBook Air M5 16GB levou ~3,7 s/quadro (repo promete ~34 faces/s; investigar dtype float16 e memória antes de comparar velocidade).
- Qualidade perto do HeyGen em código aberto (LatentSync 1.6, InfiniteTalk) exige GPU NVIDIA → alugar GPU na nuvem (custo só com OK do CEO) ou usar HeyGen.

Ver [[IA local no Mac para avatar e voz]].

- **01/12/2026:** em rosto liso de personagem de IA, com cenas curtas, rosto girado para reto e colagem só da diferença, o resultado melhorou bastante; aguarda o veredito do CEO. Ver [[Voz e boca sincronizadas da Bia no Mac]].
