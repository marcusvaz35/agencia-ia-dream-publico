# Efeitos sonoros (CEO, 15/11/2026)

## Como o CEO coloca efeitos sonoros (exemplo dele, 24/11/2026) — seguir sempre
O CEO pegou a v02 de "Pare de defender o seu preço" e pôs efeitos ele mesmo, "para você entender o que fazer, fica mais profissional assim". Referência: `/Users/marcusbrito/Desktop/video edu avatqr 2.mp4`. Análise feita por subtração da nossa v02:
- **Um som em CADA elemento que entra na tela**: cada balão de conversa, cada cartão e cada palavra grande. Ele acrescentou 10 sons em 103 s e manteve os 9 nossos, somando cerca de 19, ou 1 a cada ~5 s.
- **Tipo do som da entrada**: swish ou whoosh curto (~0,3 s, sem grave) da pasta dele, como `pack-27`, `pack-38` e `pack-44`.
- **Volume: o som tem que ser OUVIDO.** No momento do efeito, o som fica de 5 a 12 dB acima do nível médio da voz em volta, com mediana de ~+8 dB. Os nossos estavam de 16 a 18 dB abaixo da voz e quase sumiam (+1 dB no mesmo tipo de medida).
- **Acentos**:
  - `beep-nextel` (bipe de rádio) na palavra-chave grande ("VALORIZADO");
  - `riser-1` (chiado curto) na abertura de uma cena de texto.
  
  O bipe é para destaque: 1 por vídeo, no máximo 2.
- **Continua valendo**: boom no fecho, whoosh grave nas trocas grandes, nada de som em palestra e sons só da pasta do CEO.

> **Regra do CEO (24/11/2026), vale antes de tudo abaixo:** os efeitos sonoros saem da pasta dele, `/Volumes/HD 1TB/efeitos sonoros pro claud/`, que ele chama de "Efeitos sonoros claude". O catálogo com o áudio extraído, o tipo, o uso e a marcação de som maduro está em `ferramentas/sfx-ceo/` (`catalogo.json`, `wav/`, `LEIA-ME.md`). A biblioteca woven e o Earshot só entram quando a pasta do CEO não tiver o tipo de som pedido, e isso precisa ser dito na entrega. Palestra continua sem efeito.

Responsável: `editor-de-video`. Testado em 15/11/2026 no react "Quando os tokens do Claude acabam" (10,5 s). Resultado do teste: `entregas/testes/efeitos-sonoros/2026-11-15/`.

## Quando usar e quando NÃO usar
- USAR em: reels, vídeos explicativos, motion, reacts e promos.
- NÃO USAR em **palestras** (regra permanente do CEO): só voz e legenda, sem efeitos sonoros.

## Qual ferramenta
- **Real SFX** (`~/.claude/skills/real-sfx/`): encaixa sons REAIS da biblioteca no quadro certo (whoosh, hit, pop, clique, ding), mixa, devolve MP4 novo + trilha WAV só dos efeitos + relatório + autocrítica. Biblioteca configurada: `agencia-woven` (35 sons CC0 em `~/.claude/skills/editor-video/assets/sfx/woven`) + sons de interface do `uisfx`.
- **Earshot** (`earshot`, v0.4.1): cria sons novos por código (`earshot sfx list` / `render`) para papéis que a Woven não cobre, e MEDE (loudness, sincronia, folha de espectro).
- Regra prática: som que existe na Woven = Real SFX; faltou o papel = renderiza com Earshot e entra no Real SFX como arquivo; conferência final = Earshot + ffmpeg.

## Passo a passo (comandos reais do teste)
Pasta de teste/trabalho: `entregas/testes/efeitos-sonoros/AAAA-MM-DD/` (copiar o vídeo para lá; nunca mexer no original).
1. Ver o vídeo: `ffmpeg -i v.mp4 -vf "fps=2,scale=270:-1,tile=7x3" -frames:v 1 frames.png` (o `look.py` do Real SFX FALHA aqui: o ffmpeg do Mac não tem `drawtext`). Cortes/momentos: `python3 ~/.claude/skills/real-sfx/scripts/find_moments.py v.mp4 --out work/moments`.
2. Escrever a lista de eventos (`work/events.json`): `[{"t":0.23,"type":"whoosh","len":0.4},{"t":0.78,"type":"hit"},...]`. O tempo é o quadro em que a coisa COMEÇA.
3. `python3 ~/.claude/skills/real-sfx/scripts/from_cues.py work/events.json --video v.mp4 --out work/cues.json --ui library --moments work/moments/moments.json --map '{"hit":{"ids":[17,26],"role":"hit"}}'`
4. Papel faltando (ex.: riser): `earshot sfx render riser/build -o work/riser.wav` e `python3 .../sheet.py add work/cues.json '{"t":9.65,"role":"riser","file":"<caminho>/riser.wav","gain_db":-4}'`.
5. Ajustar nível: `sheet.py gain work/cues.json --db -4 --role hit` (por papel).
6. Montar: `python3 .../mix.py work/cues.json --out result/x_sfx.mp4 --target-lufs -14` (gera também `_sfx_track.wav`, `_cue_report.md`, `_resolved_cues.json`).
7. Conferir: `verify.py` e `critique.py RESOLVED WAV --out result/critique.md`; `earshot sheet result/x_sfx.mp4 --cues "0.23,0.78,..." -o result/folha-espectro-sfx.png` (sincronia com os cortes/efeitos); loudness: `ffmpeg -i x.mp4 -af ebur128=peak=true -f null -`.
8. Entrega: aviso ao CEO com `ferramentas/video-pronto.mjs` só se passar também no portão do editor-video.

## Alvo
−14 LUFS integrado (aceito −14,5 a −13,5) e pico real ≤ −1 dBTP. Efeitos ABAIXO da voz/áudio do vídeo (medido: 5 a 12 dB abaixo nos trechos com fala).

## Regras de segurança (condições da auditoria dev-seguranca)
- Não rodar `listen.py install` nem `hear.py install`; nunca `--trust-unreviewed` nem `--lan`; não instalar nada novo.
- Nunca `llm_critique` do Earshot (enviaria áudio ao Gemini; há `GEMINI_API_KEY` no ambiente). Sem `consent=true`.
- Gravar só em `entregas/` ou na pasta de trabalho do projeto; não mexer em `~/.claude` (só ler); nunca sobrescrever original — trabalhar em CÓPIA.

## O que aprendi no teste
- Resultado: 6 efeitos (2 whooshes, 2 hits, 1 riser Earshot, 1 ding), −14,4 LUFS, −1,4 dBTP, sincronia 6/6 (Earshot: 100% dentro de 40 ms, mediana 20 ms), crítica do Real SFX PASS (todos os eixos 10).
- Woven (35 sons) é pobre: não tem riser; o índice marca `hit` só para 3 sons e o `from_cues` deixou `hit` mudo até usar `--map` com ids. Hit usado: `dull-thud` e `bass-impact`; whoosh: `fast-whoosh`; ding: `airplane-ding`.
- Earshot cobriu o riser (`riser/build`, 1,76 s, "checks: clean"; o `realness` dele o vê como som de produção profissional). Para hits, `cut_hit/punch` é opção (renderizado, não usado).
- ARMADILHA DE NÍVEL: com áudio nativo (meme com fala), o Real SFX deixou os hits 2–3 dB ACIMA do áudio e os whooshes 20 dB abaixo (inaudíveis). Corrigi por papel (whoosh +8, hit −11 no total) e remedi por RMS por janela. Sempre medir o efeito contra o original em cada evento.
- `look.py` e a folha dele não rodam (falta `drawtext` no ffmpeg); usar `earshot sheet` e `ffmpeg tile`.
- `--voice-safe` do Real SFX pede modelo de nível 2 (`listen.py install`), proibido; usei nível manual + medição.
- NÃO verificado de ouvido: não consigo ouvir. Conferi por números, espectrograma e sincronia. O CEO/editor deve ouvir o MP4 uma vez no fone e uma no celular (principalmente o hit em 5,28 s sobre fala e se o ding de 9,9 s soa bem).
