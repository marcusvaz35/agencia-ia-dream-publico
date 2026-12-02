---
tipo: stack
projetos: [Avatar, NOVA]
tags: [ia-local, mlx, apple-silicon, voz, lip-sync, ollama]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: O que roda localmente num MacBook Air M5 16 GB para substituir HeyGen/ElevenLabs/Claude — Qwen3-TTS (voz pt), MuseTalk 1.5 MLX (lip-sync), Ollama Qwen3.5 9B, RVM/BiRefNet; o que só roda em CUDA
---
# IA local no Mac para avatar e voz

Pesquisa de 17/11/2026 para o [[Avatar]] (pedido do CEO de não depender de APIs). Mac do CEO: **MacBook Air M5, 16 GB**.
- **Voz (pt-BR, clonagem):** Qwen3-TTS 1.7B/0.6B (Apache-2.0, português oficial, clona com ~3 s + transcrição) via `mlx-audio`; alternativas Chatterbox Multilingual pt-BR (MIT, marca d'água inaudível), VoxCPM2 (Apache-2.0). OmniVoice (k2-fsa, já baixado e usado na [[NOVA]]) tem pesos **não comerciais**; F5-TTS pt-BR e XTTS-v2 também não comerciais.
- **Lip-sync de vídeo da pessoa:** MuseTalk 1.5 em MLX (`mlx-community/MuseTalk-1.5-fp16`, MIT, ~7 GB de pico) — boca 256 px (suaviza; usar GFPGAN/CodeFormer). LatentSync 1.5 só por fork MPS (lento); 1.6 pede 18 GB.
- **Foto falando:** LivePortrait (+JoyVASA) tem caminho Mac, lento (~1 s/quadro no M1 Pro); SadTalker leve e duro.
- **Só CUDA (inviável no Mac):** InfiniteTalk/MultiTalk, Hallo2/3, EchoMimic v1/v2, Sonic, OmniAvatar. Para essa qualidade: alugar GPU NVIDIA por hora.
- **LLM local 16 GB:** Ollama `qwen3.5:9b` (ou `-mlx`), `gemma4:12b`; não rodar junto com vídeo.
- **Recorte de vídeo:** RobustVideoMatting (GPL-3, CoreML 1080p), BiRefNet/rembg (MIT, por quadro), SAM2 + MatAnyone (não comercial?).
- **Limite prático:** disco interno do Mac com ~3,5 GB livres; modelos podem ir para o HD externo, mas venv no exFAT quebra (ver [[HD externo cria arquivos ponto-underline que quebram instalacoes]]).

## Instalado e testado (17/11/2026)
- Cache de modelos movido para `/Volumes/HD 1TB/AI-models/huggingface` com atalho em `~/.cache/huggingface` (NOVA e Agência continuam achando; exige HD conectado). macOS `rsync` não aceita `--info=progress2`; usar `COPYFILE_DISABLE=1 rsync -a` e apagar `._*`.
- Motor local: venv `~/.clone-studio/motor-venv` (Python 3.12, `uv pip install mlx-audio`, 450 MB, GPU do M5).
- Voz: `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16`; comando `python -m mlx_audio.tts.generate --model … --ref_audio ref.wav --ref_text "…" --text "…" --lang_code portuguese` → 9 s de áudio em ~34 s (com carga do modelo); transcrição Whisper idêntica ao texto.
- STT do mlx-audio com `whisper-large-v3-turbo` do cache falhou ("Processor not found"); usar `whisper-cli` com `~/Library/Application Support/NOVA/models/ggml-large-v3-turbo-q5_0.bin`.
- Gravar voz pelo Mac sem app: `ffmpeg -f avfoundation -i ":2" -t 35 -ac 1 -ar 48000 voz.wav` (":2" = Microfone do MacBook Air; listar com `-list_devices true`); avisar com `afplay Ping.aiff` antes e `Glass.aiff` depois; rodar em segundo plano com espera inicial para o CEO ler o texto.
- Voz do CEO clonada (17/11): só ~9 s de fala úteis ("testando um, dois"), volume baixo (média −43 dB) → recortar a fala, `highpass=f=70,loudnorm=I=-18` e usar a transcrição exata como `--ref_text`; frase nova gerada em ~17 s, transcrição fiel. Whisper alucina "Legenda por …" em trechos de silêncio — ignorar. Melhor referência: 20–30 s de fala contínua perto do microfone.
- MuseTalk MLX: pesos `mlx-community/MuseTalk-1.5-fp16` baixados (HD externo). Código do runtime: `github.com/xocialize/musetalk-mlx` (MIT, mesmo autor dos pesos; clonado em `~/.clone-studio/vendor/musetalk-mlx`, auditado: sem rede/exec). Ele só traz o núcleo (VAE+UNet+whisper-tiny); recorte/colagem vêm do MuseTalk original (DWPose/mmpose + bisenet/torch), pesados no Mac → plano: montagem própria com MediaPipe (bbox = nariz−(queixo−nariz) até queixo, margem 10 px) + máscara suave na metade de baixo.
- O classificador do Claude Code bloqueou `pip install -e` desse repo do GitHub ("Unauthorized Access"); precisa de autorização explícita do CEO (ou regra de permissão).
- MuseTalk MLX instalado com OK do CEO (`uv pip install -e` do repo + mediapipe 1.2.3, que **não tem mais `mp.solutions`** → usar Tasks API `FaceLandmarker` com `face_landmarker.task` do storage oficial do Google, guardado em `/Volumes/HD 1TB/AI-models/mediapipe`). Montagem própria em `clone-studio/motor/lipsync.py` (25 fps, nariz 1/queixo 152, suavização 5 quadros, vai-e-volta na referência, máscara elíptica esfumada, ffmpeg por pipe).
- Câmera do Mac pelo terminal (`ffmpeg -f avfoundation -i "0"`) **trava sem permissão** (o microfone funciona); exige `-pixel_format nv12` e liberar a câmera para o app Claude em Privacidade → Câmera, ou o CEO grava no QuickTime. Não há `timeout` no macOS (usar `& sleep; kill`).

## Medido em 18/11/2026
- MuseTalk 1.5 MLX (fp16, batch 8) no M5 16GB: ~3,7 s por quadro (9 s de vídeo = ~14 min). Reduzir a referência para 1080p e ~12 s antes de rodar (4K estoura a memória). Boca sai um pouco mais mole que o rosto — candidato: GFPGAN/CodeFormer na região.
