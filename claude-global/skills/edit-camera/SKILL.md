---
name: edit-camera
description: "Faz zooms, punch e aproximações lentas casados com a fala e as animações (só reels e explicativos; palestra e podcast ficam sem câmera). Use em /edit-camera, após o edit-motion-render."
---

# edit-camera

Movimentos de câmera sobre o corte, casados com a fala e com as animações.

- **Lê:** `cortes`, `motions` (intenções de câmera e saídas com direção), perfil `estilo-camera.md` (valores a calibrar), `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/etapa-camera.md`.
- **Escreve:** bloco `camera` (movimentos `cam01…`, recortes), vídeo com câmera em `Renders/<nome>_camera_v01.mp4`.
- **Próximo passo:** `/edit-sfx` ou `/edit-entrega`.

Se `motion_render` (quando usado) não estiver `concluido`, pare: a câmera vem DEPOIS das animações prontas. Em palestra e podcast não existe câmera (enquadramento fixo).

## Ofício
- Zoom alternado nos cortes (disfarça jump cut), punch nas palavras de ênfase, aproximação lenta no corpo; acelera antes de uma animação entrar e chega na direção em que ela saiu; sob tela cheia, nada de câmera. Rosto no terço oposto durante sobreposição lateral.
- Enquadramento pelo rosto (skill `editor-video`); nada cobre olhos e boca; respeitar zona segura; fonte HDR já convertida para SDR bt709.
- Intensidade: **a calibrar** com o CEO (começar leve). Cada valor aprovado vira linha do `estilo-camera.md` com origem.
- Por trecho, como o motion; cada trecho lê o anterior.

## Revisão
Por id (`cam07 mais sutil`) ou tempo; versão nova; aprendizados anotados. `--etapa camera=aguardando_aprovacao` → `concluido`.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
