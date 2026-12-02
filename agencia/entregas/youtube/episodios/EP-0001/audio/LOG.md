# LOG da narração EP-0001 (Tromelin) — Gemini TTS (Google AI Studio)
Data: 2026-11-16. Modelo: Gemini 3.8 Flash TTS (gemini-3.8-flash-tts), voz Riko ("Confident and clear, Deep pitch"), Playground do AI Studio, Chrome do Mac (conta do CEO). ElevenLabs NÃO usado.
Estilo base (igual em todos os blocos): "Rich, velvety, unhurried audiobook narration setting an atmospheric evening scene. Deep calm male voice, mystery documentary." + uma frase de emoção por bloco. Tags do ElevenLabs removidas; pausas só por pontuação, reticências e quebra de parágrafo. Um bloco de fala por geração (ex.: 1 bloco = 1 arquivo WAV 24 kHz mono 16 bits).

| Bloco | Emoção pedida no estilo | Caracteres | Duração (s) |
|---|---|---|---|
| 01 | curioso, íntimo, lento, baixo | 448 | 43,3 |
| 02 | calmo/informativo, fio de inquietação no fim | 603 | 56,2 |
| 03 | tenso, sussurrado, medo contido | 432 | 51,2 |
| 04 | sombrio/melancólico, números ditos com calma | 445 | 39,7 |
| 05 | prático, alívio e depois inquietação | 678 | 58,1 |
| 06 | sombrio, injustiça contida; frase "ninguém registrou" mais baixa | 558 | 61,2 |
| 07 | frio, seco, quase burocrático | 448 | 41,0 |
| 08 | desamparo → esperança sóbria (um único pedido, 963 car.) | 963 | 89,0 |
| 09 | solene, espanto, medo suave, sussurro no túmulo (1 pedido, 1.261 car. — acima do limite de 1.000) | 1261 | 105,0 |
| 10 | frustração contida, ironia triste | 483 | 51,0 |
| 11 | quase sussurro, silêncio entre frases | 498 | 51,4 |
| 12 | expectativa que cresce e se resolve | 438 | 48,7 |
| 13 | sóbrio, documental | 818 | 66,1 |
| 14 | firme e baixo; chamada final mais leve | 512 | 49,4 |

Total: 8.585 caracteres; ~813 s (13 min 33 s) já com pausas.
Montagem: FFmpeg local, cortou silêncio das pontas, pausas de 0,5 s entre blocos (0,8 s após blocos 1, 3, 4, 6, 11, 12; 0,7 s após o 13), normalização loudnorm de 2 passes: -16,0 LUFS, pico -1,5 dBTP. Arquivos: narracao-EP0001.wav (44,1 kHz estéreo) e narracao-EP0001.mp3 (192 kbps).

## Dificuldades / observações
- Nenhum áudio foi OUVIDO por mim: não consigo escutar. Pronúncia de Tromelin, Castellan du Vernet, Foulpointe, Rasoarifetra, Maillart-Dumesle, Guérout, Dauphine NÃO foi verificada; nenhum nome foi reescrito foneticamente (sem evidência de erro). O CEO deve conferir.
- Duração acima do alvo (10–11 min): a voz Riko com estilo "unhurried" fala devagar; 13:33 no total. Se quiser mais curto: pedir "slightly faster pace" no estilo e regerar.
- Blocos 8 e 9 passaram do limite de ~1.000 caracteres (a emoção pode ficar mais uniforme neles). Se soarem planos, dividir em 2 pedidos.
- Os arquivos baixados pelo Chrome chegam com atraso de alguns segundos e, ao clicar duas vezes, vêm cópias; duas cópias antigas apareceram como duplicata e foram apagadas (conferido por comparação). Bloco 13: o primeiro Run não disparou; refeito.
- Custo/uso: o AI Studio não mostrou preço nem consumo de cota nas telas que abri (a página Usage ficou em "Carregando", e o Playground mostra "No API key selected"). NÃO foi possível ver o gasto; não afirmo que seja grátis.

## Montagem (16/11/2026) - status: REVISAO TECNICA
Video: render/EP0001-tromelin-final.mp4 (1920x1080, 30 fps, 814,0 s, -16,0 LUFS, pico -1,3 dBTP). Previa 720p, previa legendada, legendas.srt, quality-report.json e folha de conferencia na mesma pasta. Sem cama sonora (biblioteca CC0 do projeto nao tem mar/vento). Nada publicado.


## Publicação (16/11/2026) - status: AGUARDANDO APROVAÇÃO FINAL (CEO sobe e agenda)
CEO aprovou o vídeo e a thumbnail B. Pacote pronto em publicacao/ (01 a 05). O CEO sobe e agenda; o agente não acessa o Studio. Nada publicado.
