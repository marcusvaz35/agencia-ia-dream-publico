# LOG da narração EP-0002 (Codex Gigas) — Gemini TTS (Google AI Studio)
Data: 2026-11-16. Modelo: Gemini 3.8 Flash TTS (gemini-3.8-flash-tts), voz Riko ("Confident and clear, Deep pitch"), Playground do AI Studio, Chrome do Mac (conta do CEO, perfil Default). ElevenLabs e HeyGen NÃO usados. Nada publicado.
Estilo base (igual em todos os blocos): "Rich, velvety audiobook narration setting an atmospheric evening scene. Deep calm male voice, mystery documentary, slightly faster pace." + uma frase de emoção por bloco (ver `../roteiro-narracao.md`). Texto falado sem tags; pausas só por pontuação, reticências e quebra de parágrafo.

| Bloco | Estilo (início) | Caracteres | Duração (s) | Posição no áudio final (s) |
|---|---|---|---|---|
| 01 | Curious and quietly unsettling, slow, intimate; voice drops to a near ... | 513 | 38.3 | 0.0-38.3 |
| 02 | Dark, hushed campfire storyteller telling an old legend, slow, low vol... | 507 | 38.9 | 39.1-78.0 |
| 03 | Tense and fearful but contained, almost whispered, as if afraid of bei... | 545 | 45.6 | 78.5-124.1 |
| 04 | Curious documentary tone, clear and engaged, with growing amazement at... | 681 | 46.4 | 124.9-171.3 |
| 05 | Contemplative and intimate, unhurried, like describing a craft to some... | 354 | 27.8 | 171.8-199.6 |
| 06 | Curious documentary voice with a detective's gleam when it reaches the... | 710 | 46.9 | 200.1-247.0 |
| 07 | Dark and solemn, hushed, describing the image slowly as if looking str... | 638 | 53.4 | 247.5-300.9 |
| 08 | Curious and lightly ironic, storyteller sharing a surprising discovery... | 741 | 49.9 | 301.7-351.5 |
| 09 | Fascinated, then grave; a dry wink on the emperor who 'borrowed' the b... | 703 | 51.1 | 352.0-403.1 |
| 10 | Urgent, tense, faster as the fire spreads; then slow, calm and thought... | 728 | 52.5 | 403.7-456.2 |
| 11 | Firm and investigative as the numbers come out, then slower, lower and... | 751 | 58.6 | 456.9-515.4 |
| 12 | Precise and quietly curious, like a detective taking apart a clue; mea... | 591 | 46.7 | 516.2-562.9 |
| 13 | Firm, cool and clear like a verdict being read in a quiet courtroom; a... | 693 | 55.6 | 563.4-619.0 |
| 14 | Reflective and a little melancholy, a half smile for the caretaker ane... | 799 | 56.7 | 619.8-676.5 |
| 15 | Sober and welcoming, a soft smile on the sleigh detail; the final call... | 658 | 43.2 | 677.2-720.5 |

Total: 9612 caracteres; áudio final 720,5 s = 12 min 00 s (com pausas). Velocidade real da voz: ~800 caracteres/min com "slightly faster pace" (EP-0001: ~635).
Montagem: FFmpeg local; silêncio das pontas cortado (-48 dB); pausas entre blocos 0,5 s (0,6 após 9 e 10; 0,8 após 1, 3, 7, 11, 13 e 14); loudnorm de 2 passes: -15,9 LUFS integrado, pico de amostra -1,5 dBFS (alvo -16 LUFS, pico ≤ -1 dBTP: OK). Arquivos: `narracao-EP0002.wav` (44,1 kHz estéreo, 127 MB) e `narracao-EP0002.mp3` (192 kbps).

## Como baixei os áudios (o download do Chrome não funciona)
- O botão de download do AI Studio NÃO gravou arquivo: a pasta de downloads do Chrome do CEO aponta para um volume que não existe mais (`/Volumes/0=9/Download`). Não mexi na configuração do Chrome.
- Solução: o player do AI Studio guarda cada áudio como WAV dentro da própria página. Rodei um receptor local temporário (`127.0.0.1:8799`, só aceita arquivos `EP0002-bloco-NN.wav`, só grava nesta pasta) e um pequeno script na aba que lê o áudio e o envia ao receptor. Cada arquivo foi conferido no disco (WAV 24 kHz mono, duração e checagem de duplicata por hash). Receptor encerrado ao fim.

## Dificuldades / observações
- Nenhum áudio foi OUVIDO por mim: não consigo escutar. Pronúncia de "Podlajice", "Sédlec", "Brévnov", "Otacar", "Tre Kronor", "Codex Gigas" e "Teófilo" NÃO verificada; o CEO deve conferir. Se algum nome soar errado, dá para regerar só aquele bloco.
- Erro meu corrigido: o arquivo do bloco 05 saiu com o áudio do bloco 06 (duas gerações sobrepostas); percebi pelo tamanho idêntico, regerei o bloco 05 (28,2 s) e confirmei por hash que não há duplicatas.
- Todos os blocos ficaram abaixo de ~1.000 caracteres (maior: 830). Emoção por bloco só pelo estilo; o AI Studio não mostrou preço nem consumo de cota nas telas que abri; não afirmo que seja grátis.

## Edição para o vídeo (17/11/2026)
- Defeito achado: a frase "Escrever, para a mente medieval, podia salvar uma alma." foi falada DUAS vezes no fim do bloco 13 (610,6 s e 615,2 s). Gerei `narracao-EP0002-editada.wav` removendo a repetição (614,72–618,98 s; 4,26 s a menos, duração 11:56,2). O original `narracao-EP0002.wav` ficou intacto. Status do EP-0002: REVISÃO TÉCNICA.
