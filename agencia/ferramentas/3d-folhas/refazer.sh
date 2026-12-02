#!/bin/bash
# Refaz textura (com marcos/acessórios novos), rosto pelo retrato, esqueleto, animações e JPGs de um personagem já gerado.
# Uso: bash ferramentas/3d-folhas/refazer.sh <slug> [--malha]   (--malha: refaz também a malha, ex.: óculos esculpidos/aba)
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$RAIZ"
S="$1"; B="escritorio/modelos/3d-folhas/$S"; PY=~/.venvs/3d-folhas/bin/python; L="$B/trabalho/refazer.log"; : > "$L"
$PY ferramentas/3d-folhas/mascara_rosto.py "$S" >> "$L" 2>&1
if [ "$2" = "--malha" ]; then
  F="$B/opcoes/local2mv-s1.glb"; [ -f "$F" ] || F="$B/opcoes/hunyuan2mv-s1.glb"
  blender -b --python ferramentas/3d-folhas/blender_malha_textura.py -- "$S" "$F" 40000 2048 >> "$L" 2>&1
else
  blender -b --python ferramentas/3d-folhas/blender_malha_textura.py -- "$S" --so-textura >> "$L" 2>&1
fi
$PY ferramentas/3d-folhas/rosto_retrato.py "$S" >> "$L" 2>&1
grep -q '"cabelo"' "$B/acessorios.json" 2>/dev/null && $PY ferramentas/3d-folhas/cabelo.py "$S" >> "$L" 2>&1
grep -q '"cabelo_cor"\|"barba_cor"' "$B/acessorios.json" 2>/dev/null && $PY ferramentas/3d-folhas/cabelo_cor.py "$S" >> "$L" 2>&1
blender -b --python ferramentas/3d-folhas/blender_esqueleto.py -- "$S" >> "$L" 2>&1
blender -b --python ferramentas/3d-folhas/blender_animacoes.py -- "$S" --conferir >> "$L" 2>&1
$PY - "$S" >> "$L" 2>&1 <<'PYEOF'
import cv2, os, sys
s = sys.argv[1]; B = f"escritorio/modelos/3d-folhas/{s}"
for n in ("neutro", "sorrindo"):
    f = f"{B}/trabalho/{s}-textura-{n}.png"
    if os.path.exists(f):
        cv2.imwrite(f"{B}/{s}-rosto-{n}.jpg", cv2.imread(f), [cv2.IMWRITE_JPEG_QUALITY, 88])
PYEOF
blender -b --python ferramentas/3d-folhas/blender_previa.py -- "$B/$S.glb" "$B/trabalho/rosto.png" rosto >> "$L" 2>&1
grep -E "\[3d\] (aba|óculos em|FIM)|\[rosto\] \{|fraco|vértices sem|\[anim\] GLB|\[cabelo|Traceback" "$L" | cut -c1-150
