"""Desenha o "M" do fone como DECALQUE nítido (vetor -> PNG com transparência), no estilo do retrato da folha:
letra bloco, amarelo-dourado com leve degradê e contorno ouro escuro.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/decal_m.py <slug>
Lê   <slug>/acessorios.json -> "fone": {"letra", "cor", "contorno"}
Gera <slug>/entradas/decal_fone.png (1024x1024, letra ocupando ~80% da altura)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1] if len(sys.argv) > 1 else "gerente-geral"
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
cfg = json.load(open(BASE / "acessorios.json"))["fone"]
L = 1024
fonte = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Black.ttf", 860)
letra = cfg.get("letra", "M")
# máscara da letra (centralizada pela caixa real do desenho)
m = Image.new("L", (L * 2, L * 2), 0)
ImageDraw.Draw(m).text((L, L), letra, font=fonte, fill=255, anchor="mm")
m = m.crop(m.getbbox())
k = 0.80 * L / m.height
m = m.resize((round(m.width * k), round(m.height * k)), Image.LANCZOS)
mask = Image.new("L", (L, L), 0)
mask.paste(m, ((L - m.width) // 2, (L - m.height) // 2))
contorno = mask.filter(ImageFilter.MaxFilter(25))
# cor: degradê vertical (mais claro em cima) + contorno ouro escuro
c = np.array(cfg.get("cor", [247, 186, 40]), float)
grad = np.linspace(1.12, 0.90, L)[:, None, None]
cor = np.clip(c[None, None, :] * grad, 0, 255) * np.ones((L, L, 3))
cont = np.array(cfg.get("contorno", [160, 105, 10]), float)
a_letra = np.asarray(mask, float)[..., None] / 255
a_cont = np.asarray(contorno, float)[..., None] / 255
rgb = cont * (1 - a_letra) + cor * a_letra
img = Image.fromarray(np.dstack([rgb, a_cont[..., 0] * 255]).astype(np.uint8), "RGBA")
img = img.filter(ImageFilter.GaussianBlur(1.2))
(BASE / "entradas").mkdir(exist_ok=True)
img.save(BASE / "entradas" / "decal_fone.png")
print("decal:", BASE / "entradas" / "decal_fone.png")
