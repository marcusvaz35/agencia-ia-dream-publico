---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [hyperframes, privacidade, gemini, edicao]
criado: 2026-11-22
atualizado: 2026-11-22
resumo: Rodar npx hyperframes snapshot com GEMINI_API_KEY no ambiente manda os quadros do vídeo para o Google; usar build.py hf snapshot ou tirar as chaves do ambiente
---
# HyperFrames snapshot envia quadros ao Gemini
- 22/11/2026: `npx hyperframes@0.8.79 snapshot` achou `GEMINI_API_KEY` no ambiente e enviou 31 quadros de um vídeo ainda não publicado para gerar `descriptions.md`. Não havia sido pedido. O CEO foi avisado.
- Causa: o snapshot liga a descrição por IA sozinho quando encontra a chave. O `python3 build.py hf snapshot` da skill `editor-video` já remove as chaves; o `npx` direto não.
- Como evitar: usar o `build.py`, ou rodar `env -u GEMINI_API_KEY -u GEMINI_API_KEY_2 -u GEMINI_API_KEY_3 -u GEMINI_API_KEY_4 -u GOOGLE_API_KEY npx --yes hyperframes@0.8.79 snapshot ...`. Conferir que a saída diz "GEMINI_API_KEY not set, skipping".
- Ver [[Agencia IA Dream]].
