---
name: edit-sfx
description: "Coloca efeitos sonoros em camadas alinhados ao que se vê, com Real SFX (sons reais) e Earshot (cria e mede), só em reels, explicativos, reacts e promos; nunca em palestra ou podcast. Use em /edit-sfx, após câmera/motion."
---

# edit-sfx

Sound design em camadas alinhado ao que se vê. **Nunca** em palestras e cortes de podcast (só voz).

- **Lê:** eventos de som anotados em `motions` e `camera`, perfil `estilo-som.md`, `conhecimento/efeitos-sonoros.md` (passo a passo com comandos reais e armadilhas), `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/etapa-sfx.md`, skill `real-sfx`.
- **Escreve:** bloco `sfx` (itens `sfx01…`), `work/events.json`, vídeo `Renders/<nome>_sfx_v01.mp4`, trilha WAV só dos efeitos, relatório.
- **Próximo passo:** `/edit-entrega`

## Ofício
- Ferramentas: Real SFX encaixa sons reais (`agencia-woven`, 35 sons CC0 + UI); Earshot cria o que falta (ex.: riser) e MEDE. Trabalhar em CÓPIA, em `entregas/` ou na pasta do projeto.
- Lista de eventos no quadro em que a coisa COMEÇA; `from_cues.py … --map` com ids para `hit`; ajustar ganho por papel; `mix.py --target-lufs -14`.
- Níveis: −14 LUFS integrado (−14,5 a −13,5), pico ≤ −1 dBTP; efeitos 5–12 dB abaixo da voz; medir contra o original em cada evento (armadilha: hits +2–3 dB acima, whooshes −20 dB). Música alta: −16 LUFS + limiter e remedir o arquivo final.
- Sincronia conferida por `earshot sheet`/`timeline` (alvo 100% dentro de 40 ms). Não consigo ouvir: conferir por números e espectrograma e pedir ao CEO uma audição no fone e uma no celular.
- Segurança: não rodar `listen.py install`/`hear.py install`; nunca `llm_critique`, `--trust-unreviewed`, `--lan`; não instalar nada novo.
- Música de fundo só com OK do CEO (e licença livre).

## Revisão
Por id (`sfx12 mais baixo`) ou tempo; versão nova. `--etapa sfx=aguardando_aprovacao` → `concluido`.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.

## Fonte dos sons: pasta do CEO (CEO, 24/11/2026)
Antes de qualquer outra biblioteca, use os sons do CEO: `/Volumes/HD 1TB/efeitos sonoros pro claud/`, já catalogados em `/Volumes/HD 1TB/Agencia IA Dream/ferramentas/sfx-ceo/` (`catalogo.json` com tipo, uso e marcação de som maduro; áudio em `wav/`). No Real SFX, a biblioteca se chama `ceo`. A woven e o Earshot entram só se faltar o tipo de som, e isso vai escrito na entrega.
