---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, edicao, video, fluxo, skill]
criado: 2026-11-18
resumo: Fluxo de edição montado para a Agência com /fluxo-de-edicao — skills /editar + 9 edit-*, revisão sem programa, perfil agencia, estado em _CLAUDE/projeto.json; para editar digitar /editar
---
# Fluxo de edição da Agência (montado em 18/11/2026)
- Rodado o `/fluxo-de-edicao` ([[Fluxo de edicao em 8 etapas]]). Decisões do CEO: revisão por vídeo pronto sem programa (corrige pelo chat com o tempo; Premiere só em peça específica); 9:16 1080x1920 30 fps bt709 −14 LUFS (YouTube 16:9, −16); transcrição local whisper-cli com tempo por palavra; nota falada "nota de edição … fim da nota"; motion/câmera só em reels/explicativos; efeitos sonoros nunca em palestra/podcast; prefixo `edit-` e mestra `/editar`.
- Skills em `~/.claude/skills/`: `editar` (mestra + `regras-comuns.md`), `edit-iniciar`, `edit-preparar`, `edit-cortes`, `edit-motion-mapa`, `edit-assets`, `edit-motion-render`, `edit-camera`, `edit-sfx`, `edit-entrega`. Palestra/podcast/react usam iniciar, preparar, cortes, entrega.
- Na Agência: `ferramentas/edicao/` (`montagem.md`, `perfis/agencia/` com identidade/cortes/motion/câmera/som/catálogo e a origem de cada regra, `scripts/estado.py`, `scripts/preparar.py`). Para editar: abrir o Claude Code e digitar `/editar`.
- Lição de teste: o Whisper inventa palavras em silêncio ("Obrigado.", "E aí E aí"); preparar.py filtra por silêncio real do áudio (−45 dB, ≥ 1 s) e frases curtas isoladas, mas ainda pode sobrar em ruído de ambiente: conferir as frases.
- Falta: rodar num clipe real de 1–3 min (nascem sync, render de cortes, portão de palestra, mixagem) e medir referências novas para calibrar câmera/motion.

Projetos: [[Agencia IA Dream]]
