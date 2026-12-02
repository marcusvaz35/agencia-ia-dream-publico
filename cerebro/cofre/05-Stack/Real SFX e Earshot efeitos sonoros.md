---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, video, efeitos-sonoros, skills]
criado: 2026-11-15
atualizado: 2026-11-15
resumo: Efeitos sonoros na edição — Real SFX (skill que encaixa sons reais no vídeo) + Earshot (cria e mede SFX por código, MCP local) instalados e auditados em 15/11/2026; palestras continuam sem efeitos
---
# Real SFX e Earshot (efeitos sonoros)

- Origem: tutorial de Paulo Cauhi (cauhi.com/pt-br/learn/ai-sound-effects) que o CEO viu no Instagram. Três peças: Real SFX (Clipwing), Earshot (Leonxlnx, MIT) e Openverse (busca de sons Creative Commons; não instalado).
- **Auditados pelo `dev-seguranca` antes de instalar** (relatório `entregas/seguranca/2026-11-15-auditoria-real-sfx-earshot.md`): sem crítico/alto; condições seguidas.
- **Real SFX:** `~/.claude/skills/real-sfx/`, commit fixado `edbefcbc…`, instalado com `setup.py init --index` SEM `--uisfx` (a pasta já traz o uisfx). Biblioteca configurada: `agencia-woven` (35 sons CC0 de `~/.claude/skills/editor-video/assets/sfx/woven`). Checar: `python3 ~/.claude/skills/real-sfx/scripts/setup.py check`. Nunca rodar `listen.py install`/`hear.py install`, `--trust-unreviewed`, `--lan` sem OK do CEO.
- **Earshot:** `uv tool install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot@4ac3d2ac…"` (v0.4.1); MCP no escopo LOCAL deste projeto (`claude mcp add earshot --scope local -- earshot mcp`), não `--scope user`, porque as ferramentas gravam em qualquer caminho. Gravar saídas só em `entregas/` ou na pasta do projeto. Modelos CLAP e AST (~1,1 GB, Hugging Face, revisões fixadas) em `~/.cache/earshot` via `earshot doctor --fetch`. NUNCA usar `llm_critique` (envia áudio ao Gemini; há GEMINI_API_KEY no ambiente). Não rodar `uv tool upgrade` sem revisar o diff.
- Regra do CEO mantida: **palestras sem efeitos sonoros**; os efeitos valem para reels, explicativos, motion, reacts e promos. Ver [[Palestras so legenda e com contexto]].
- Já havia biblioteca de SFX no [[EDIT IA PRO]] (Woven CC0 + sintéticos).

Projetos: [[Agencia IA Dream]]
- Lições do 1º teste: medir cada efeito contra o áudio nativo do vídeo e ajustar por tipo (whoosh ~+8 dB, hit ~−11 dB); `from_cues` deixa o hit mudo sem `--map`; `look.py` quebra sem `drawtext` (usar `ffmpeg tile`/`earshot sheet`); Woven não tem riser (usar `earshot sfx render riser/build`). Guia completo: `conhecimento/efeitos-sonoros.md`.
- 24/11/2026: biblioteca `ceo` (61 sons da pasta do CEO, em `ferramentas/sfx-ceo/wav`) adicionada como main com `setup.py add-library ceo <pasta> --tier main --index`. O índice passou a ter 96 sons, contando os 35 da woven. Ver [[Efeitos sonoros sempre da pasta do CEO]].
- 28/11/2026: o `describe` do Earshot, chamado 3 vezes em paralelo, falhou com "torch can only be initialized once per process". Chamar um por vez (e, se o erro voltar, o servidor precisa ser reiniciado).
