# Protótipo 15 s — Máquina das 4:00
Vídeo final: `prototipo-15s.mp4` (1080x1920, 15 s, ~-14 LUFS). Voz provisória (macOS Luciana).

## Re-renderizar
cd proj
python3 build.py                      # regenera index.html + config.js a partir de config.json e ../audio/transcript.json
npx hyperframes check
npx hyperframes render --output renders/raw.mp4 --quality standard
ffmpeg -y -i renders/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 -t 15 -movflags +faststart ../prototipo-15s.mp4

## Trocar texto / voz
1. Edite `audio/roteiro.txt`, gere: `say -v Luciana -r 170 -f audio/roteiro.txt -o audio/voz.aiff && ffmpeg -y -i audio/voz.aiff -ar 44100 -ac 1 audio/voz.wav && cp audio/voz.wav proj/assets/`
2. Transcreva: `npx hyperframes transcribe audio/voz.wav --model small --language pt --json` (gera audio/transcript.json com o tempo de cada palavra).
3. Em `proj/config.json`: `correcoes` (palavras que o Whisper errou), `pausas_medidas` (silêncios medidos com ffmpeg silencedetect), `palavras_chave` (caixa escura + itálico laranja), `cortes` (troca de cena), `eventos`/`sfx` (tempos de pop/clique/aviso).
## Cores e textos da cena
`config.json` > `cores`, `etiquetas_maquinas`, `data_texto`. Desenho 3D e telas em `proj/scene.js` (three.js r152 local em `proj/lib`).
