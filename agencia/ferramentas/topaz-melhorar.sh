#!/bin/bash
# Melhora a qualidade de um vídeo pronto com o Topaz Video AI, em segundo plano, com as
# configurações do CEO (20/11/2026): Enhancement > Focus Fix "Normal/Standard", Dynamic:
# Fix compression 100%, Improve detail 100%, Sharpen 70%, Reduce noise 70%.
# É o MESMO comando que o próprio Topaz roda quando o CEO exporta pela tela (tirado dos logs).
# Uso: ferramentas/topaz-melhorar.sh "<video.mp4>"   ->   cria "<video>_topaz.mp4" ao lado.
set -euo pipefail
ENTRADA="$1"
[ -f "$ENTRADA" ] || { echo "arquivo não encontrado: $ENTRADA"; exit 1; }
TOPAZ="/Applications/Topaz Video AI.app/Contents"
export TVAI_MODEL_DIR="$TOPAZ/Resources/models"
export TVAI_MODEL_DATA_DIR="$TOPAZ/Resources/models"
DIR="$(dirname "$ENTRADA")"; NOME="$(basename "${ENTRADA%.*}")"
SAIDA="$DIR/${NOME}_topaz.mp4"
TMP="$DIR/.${NOME}_topaz_tmp.mp4"

# Focus Fix (Standard) = reduz para metade da largura e o Proteus (prob-4) amplia 2x de volta.
FILTRO="scale=trunc(iw/4)*2:-2,tvai_up=model=prob-4:scale=2:preblur=0:noise=0.7:details=1:halo=0:blur=0.7:compression=1:estimate=8:device=0:vram=1:instances=1"

"$TOPAZ/MacOS/ffmpeg" -hide_banner -nostdin -y -nostats -i "$ENTRADA" \
  -sws_flags spline+accurate_rnd+full_chroma_int -filter_complex "$FILTRO" \
  -c:v h264_videotoolbox -profile:v high -pix_fmt yuv420p -allow_sw 1 -g 30 -b:v 0 -q:v 82 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -map 0:a? -c:a copy -map_metadata 0 -fps_mode:v passthrough -bf 0 \
  -metadata "videoai=Enhanced using prob-4; revert compression at 100; recover details at 100; sharpen at 70; reduce noise at 70; focus fix Standard" \
  "$TMP"

# arquivo final pronto para Instagram (moov no início), sem mexer na imagem nem no som
ffmpeg -v error -y -i "$TMP" -c copy -movflags +faststart "$SAIDA"
rm -f "$TMP"

# prévia leve (< 9,5 MB) do vídeo melhorado, só para mandar ao celular do CEO
LEVE="$DIR/${NOME}_topaz-leve.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$SAIDA")
VB=$(python3 -c "d=float('$DUR'); print(max(600, int((7.8*8*1024)/d - 128)))")
ffmpeg -v error -y -i "$SAIDA" -vf scale=720:-2 -c:v h264_videotoolbox -b:v ${VB}k -maxrate ${VB}k -bufsize $((VB*2))k \
  -c:a aac -b:a 128k -movflags +faststart "$LEVE"
echo "OK: $SAIDA"
echo "LEVE: $LEVE"
