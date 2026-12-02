---
tipo: stack
data: 2026-11-26
---
# LongCat-Video-Avatar para avatar falante

Modelo aberto da Meituan (github.com/meituan-longcat/LongCat-Video, MIT, código e pesos) analisado para o [[Avatar]] em 26/11/2026.

- **O que faz:** foto + áudio → vídeo da pessoa falando (boca, expressão, cabeça e corpo), estilo Avatar IV do HeyGen; v1.6 (15/11/2026) aguenta vídeos longos. Não dubla vídeo existente (para isso: LatentSync).
- **Só GPU NVIDIA** (CUDA, Triton, FlashAttention): H100/A100 80 GB; ~60 GB de pesos (Avatar-1.6 + text_encoder/vae/tokenizer do LongCat-Video base). Não roda no Mac.
- **Riscos achados (commit 58eb336):** `requirements_avatar.txt` pede `libsndfile1` e `tritonserverclient`, que NÃO existem no PyPI (risco de nome sequestrado) — remover; `prompt_enhancer.py` manda foto/texto para a OpenAI — não usar.
- Kit seguro: `clone-studio/motor/longcat/` (instalar.sh com commit fixo, requirements-seguro.txt, gerar.sh). Segmentos: 93 quadros + 80 por segmento extra a 25 fps.
- **Alternativa hospedada:** fal.ai `fal-ai/longcat-single-avatar` — US$ 0,30/s em 720p, US$ 0,15/s em 480p (mesma FAL_KEY da Boca IA); versão do modelo não confirmada.

- **Sem código de treino:** o repositório só traz geração (inferência + LoRA). Treinar no rosto do CEO exige escrever o trainer.
- **Espaço:** HD 1TB estava com 4,4 GB livres em 26/11/2026 — os ~60 GB de pesos não cabem sem liberar espaço.
