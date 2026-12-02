---
tipo: aprendizado
projetos: [Agencia IA Dream, Avatar]
tags: [macos, hd-externo, uv, python, hyperframes]
criado: 2026-11-12
atualizado: 2026-11-24
resumo: No HD externo (Agência) o macOS cria arquivos ._* que quebram uv sync e leitores de JSON; criar venv no disco interno e apagar ._*
---
# HD externo cria arquivos `._*` que quebram instalações

- Sintoma 1: `uv sync` falha copiando `._*.h` ("No such file"). Solução: `UV_PROJECT_ENVIRONMENT=~/.maquina-4h/<nome>-venv UV_LINK_MODE=copy uv sync` (venv no disco interno).
- Sintoma 2: código que lê `*.json` por glob lê `._arquivo.json` e dá UnicodeDecodeError. Solução: `find <pasta> -name '._*' -delete` (excluir node_modules) antes de rodar.
- Visto ao instalar o MiroFish ([[MiroFish e agente Oraculo]]).
- Sintoma 3 (2026-11-17, [[Avatar]]): ESLint/tsc do Next leem `._*.ts` e dão "Invalid character". Solução: ignorar `**/._*` no eslint.config e no exclude do tsconfig + `dot_clean -m .`.

Projetos: [[Agencia IA Dream]] · [[Avatar]]

- 20/11/2026: de novo no gerador 3D (uv pip install no HD externo falhou: RECORD de sympy/pymeshlab com `._*`). Regra: venv SEMPRE no disco interno (`~/.venvs/...`); pesos grandes podem ficar no HD externo (apagar `._*` antes de rodar).
- **Sintoma 4 (24/11/2026, HyperFrames 0.8.79):** `render --format png-sequence` numa pasta do HD externo numera também os `._frame_*.png`.
  - Resultado: o dobro de quadros. A primeira metade são arquivos AppleDouble de 4 KB, com o nome `frame_000001.png` e seguintes; os PNG de verdade vêm depois.
  - Solução: ficar só com os arquivos que começam com a assinatura PNG, conferir que são contínuos e passar o primeiro deles como `-start_number` no ffmpeg.
- **Junto com o sintoma 4:**
  - O HyperFrames recusa render longo com alfa por "falta de disco": estimou 52 GB para 3,5 min, mas o real foi de cerca de 50 KB por quadro.
  - `HF_CAPTURE_PARALLEL_STREAM=true` não resolveu no Mac.
  - Saída: renderizar em partes de ~30 s. Cada parte é o mesmo HTML com os elementos daquela janela e `tl.add(full.tweenFromTo(c0,c1))`. Cada parte vira um `.mov` qtrle com alfa e as partes são juntadas por concat.
  - Script: `entregas/clientes/eduardo-schroeder/videos/2026-11-24-maquina-auto-servico/_CLAUDE/montar.py` (`render_ov`).
