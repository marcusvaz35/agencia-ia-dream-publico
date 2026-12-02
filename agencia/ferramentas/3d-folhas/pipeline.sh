#!/bin/bash
# Personagem 3D completo a partir da forma local (Hunyuan3D-2mv no Mac) — tudo local e grátis.
# Uso: bash ferramentas/3d-folhas/pipeline.sh <slug> [forma.glb]
#  Antes: entradas prontas (preparar_entradas.py) e, se tiver óculos, <slug>/acessorios.json com as lentes medidas.
#  Depois: conferir trabalho/<slug>-poses.png e as juntas (desenhar_juntas.py); se precisar, <slug>/juntas.json e rodar de novo.
set -e
SLUG="$1"
erro() { if grep -q "Traceback" "$LOG"; then echo "ERRO em $1 (ver $LOG):"; grep -A8 "Traceback" "$LOG" | tail -9; exit 1; fi; }
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$RAIZ"
B="escritorio/modelos/3d-folhas/$SLUG"
FORMA="${2:-$B/opcoes/local2mv-s1.glb}"
PY=~/.venvs/3d-folhas/bin/python
LOG="$B/trabalho/pipeline.log"; mkdir -p "$B/trabalho"; : > "$LOG"
echo "== $SLUG: forma $FORMA"
$PY ferramentas/3d-folhas/remover_fone.py "$SLUG" >> "$LOG" 2>&1 || true
$PY ferramentas/3d-folhas/rosto_hd.py "$SLUG" >> "$LOG" 2>&1
[ -f "$B/acessorios.json" ] && grep -q '"fone"' "$B/acessorios.json" && $PY ferramentas/3d-folhas/decal_m.py "$SLUG" >> "$LOG" 2>&1 || true
$PY ferramentas/3d-folhas/mascara_rosto.py "$SLUG" >> "$LOG" 2>&1
blender -b --python ferramentas/3d-folhas/blender_malha_textura.py -- "$SLUG" "$FORMA" 40000 2048 >> "$LOG" 2>&1; erro malha_textura
$PY ferramentas/3d-folhas/rosto_retrato.py "$SLUG" >> "$LOG" 2>&1
[ -f "$B/acessorios.json" ] && grep -q '"cabelo"' "$B/acessorios.json" && $PY ferramentas/3d-folhas/cabelo.py "$SLUG" >> "$LOG" 2>&1 || true
[ -f "$B/acessorios.json" ] && grep -q '"cabelo_cor"\|"barba_cor"' "$B/acessorios.json" && $PY ferramentas/3d-folhas/cabelo_cor.py "$SLUG" >> "$LOG" 2>&1 || true
blender -b --python ferramentas/3d-folhas/blender_esqueleto.py -- "$SLUG" >> "$LOG" 2>&1; erro esqueleto
blender -b --python ferramentas/3d-folhas/blender_animacoes.py -- "$SLUG" --conferir >> "$LOG" 2>&1; erro animacoes
$PY - "$SLUG" >> "$LOG" 2>&1 <<'PYEOF'
import cv2, os, sys
s = sys.argv[1]; B = f"escritorio/modelos/3d-folhas/{s}"
for n in ("neutro", "sorrindo"):
    f = f"{B}/trabalho/{s}-textura-{n}.png"
    if os.path.exists(f):
        cv2.imwrite(f"{B}/{s}-rosto-{n}.jpg", cv2.imread(f), [cv2.IMWRITE_JPEG_QUALITY, 88])
PYEOF
blender -b --python ferramentas/3d-folhas/blender_previa.py -- "$B/trabalho/$SLUG-estatico.glb" "$B/trabalho/previa.png" >> "$LOG" 2>&1
$PY ferramentas/3d-folhas/desenhar_juntas.py "$SLUG" "$B/trabalho/previa.png" "$B/trabalho/juntas.png" >> "$LOG" 2>&1
grep -E "\[3d\] (triângulos|óculos em|pontos cegos)|\[rosto\] \{|\[rig\] (braço|mão|quadril|vértices|virilha)|\[anim\] GLB|Error|Traceback" "$LOG" | cut -c1-180
python3 - "$SLUG" <<'PYEOF'
import json, sys, pathlib
p = pathlib.Path("escritorio/modelos/3d-folhas/prontos.json")
l = json.load(open(p)) if p.exists() else []
if sys.argv[1] not in l: l.append(sys.argv[1])
json.dump(l, open(p, "w"))
PYEOF
echo "== pronto: $B/$SLUG.glb"
