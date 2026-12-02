# Estilo de som — perfil "agencia"

Origem: `conhecimento/efeitos-sonoros.md` (CEO 15/11/2026, teste no react "tokens do Claude") e padrões de entrega.

- **Nunca** efeitos sonoros, trilha ou destaque em palestras e cortes de podcast (só voz). (CEO 13/11/2026)
- Efeitos permitidos em: reels, explicativos, motion, reacts e promos. Ferramentas: Real SFX (sons reais da biblioteca `agencia-woven`, 35 sons CC0 + UI) e Earshot (cria o que falta e mede). Real SFX encaixa; Earshot cria e mede.
- Música de fundo: só com OK do CEO (e licença livre); música do minerado pode dar bloqueio de áudio.
- Níveis: alvo −14 LUFS integrado (aceito −14,5 a −13,5; YouTube −16), pico real ≤ −1 dBTP (−1,5 na prática); efeitos 5–12 dB abaixo da voz; medir cada evento contra o original (armadilha: hits +2–3 dB acima e whooshes 20 dB abaixo).
- Clipping em música alta: usar −16 LUFS + limiter e remedir o arquivo final (aprendizado 17/11/2026).
- Segurança: não rodar `listen.py install`/`hear.py install`; nunca `llm_critique`; nunca `--trust-unreviewed`/`--lan`; trabalhar em CÓPIA, gravar só em `entregas/` ou na pasta do projeto.
- Não consigo ouvir: conferir por números, espectrograma e sincronia (Earshot); o CEO ouve uma vez no fone e uma no celular.
