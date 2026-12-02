"""Desenha as juntas/ossos medidos sobre a prévia (frente e perfil) para conferir.
Uso: ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/desenhar_juntas.py <slug> <previa.png> <saida.png>
(a prévia vem de blender_previa.py: painéis de 512x900, câmera ortográfica de altura*1,08)"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
RAIZ = Path(__file__).resolve().parents[2]
slug, previa, saida = sys.argv[1], sys.argv[2], sys.argv[3]
T = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug / "trabalho"
J = json.load(open(T / f"{slug}-juntas.json"))
V = np.load(T / f"{slug}-bake.npz")["V"]
mn, mx = V.min(0), V.max(0); c = (mn + mx) / 2
s = (mx[2] - mn[2]) * 1.08 / 900
im = Image.open(previa).convert("RGB"); d = ImageDraw.Draw(im)
LIG = [("pelvis", "spine_01"), ("spine_01", "spine_02"), ("spine_02", "spine_03"), ("spine_03", "neck_01"), ("neck_01", "cabeca_base"), ("cabeca_base", "topo")]
for k in "lr":
    LIG += [(f"clavicula_{k}", f"ombro_{k}"), (f"ombro_{k}", f"cotovelo_{k}"), (f"cotovelo_{k}", f"punho_{k}"), (f"punho_{k}", f"mao_{k}"),
            ("pelvis", f"quadril_{k}"), (f"quadril_{k}", f"joelho_{k}"), (f"joelho_{k}", f"tornozelo_{k}"), (f"tornozelo_{k}", f"bola_{k}"), (f"bola_{k}", f"ponta_pe_{k}")]
for painel, eixo in ((0, 0), (2, 1)):
    def px(p): return (painel * 512 + 256 + (p[eixo] - c[eixo]) / s, 450 - (p[2] - c[2]) / s)
    for a, b in LIG:
        d.line([px(J[a]), px(J[b])], fill=(0, 255, 120), width=3)
    for k, p in J.items():
        if not k.startswith("_"):
            x, y = px(p); d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=(255, 60, 60), width=2)
im.crop((0, 0, 512 * 3, 900)).save(saida)
