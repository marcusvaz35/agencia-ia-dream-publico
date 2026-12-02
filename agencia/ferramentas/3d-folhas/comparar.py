"""Monta as comparações FOLHA x 3D de um personagem a partir dos prints da página de teste.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/comparar.py <slug> [prefixo=3d-<slug>]
Lê   escritorio/comparacao/<prefixo>-{frente,tres-quartos,perfil,costas}.png e -cabeca-{frente,3-4,perfil,costas}.png
     escritorio/personagens/<slug>/{frente,tres_quartos,perfil,costas,retrato}.png
Gera escritorio/comparacao/<prefixo>-comparacao.png (corpo) e <prefixo>-cabeca-comparacao.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1]
pref = sys.argv[2] if len(sys.argv) > 2 else f"3d-{slug}"
C = RAIZ / "escritorio" / "comparacao"
R = RAIZ / "escritorio" / "personagens" / slug
OURO, CINZA, FUNDO = (242, 182, 48), (230, 230, 230), (43, 45, 49)


def recorte(im, margem=24, corte=None):
    if corte:
        w, h = im.size
        im = im.crop((0, 0, w, int(h * corte)))
    a = np.asarray(im).astype(int)
    m = np.abs(a - a[5, 5]).sum(2) > 30
    ys, xs = np.where(m)
    return im.crop((max(xs.min() - margem, 0), max(ys.min() - margem, 0), min(xs.max() + margem, im.width), min(ys.max() + margem, im.height)))


def folha(n, H, crop=None):
    f = Image.open(R / f"{n}.png").convert("RGBA")
    bg = Image.new("RGBA", f.size, FUNDO + (255,)); bg.alpha_composite(f); f = bg.convert("RGB")
    if crop:
        f = f.crop((0, 0, f.width, int(f.height * crop)))
    return f.resize((round(f.width * H / f.height), H), Image.LANCZOS)


def tam(im, H):
    return im.resize((round(im.width * H / im.height), H), Image.LANCZOS)


def grade(linhas, H, saida):
    n = len(linhas[0][1])
    larg = [max(l[1][i].width for l in linhas) for i in range(n)]
    W = sum(larg) + 40 * (n + 1)
    o = Image.new("RGB", (W, len(linhas) * (H + 45) + 20), FUNDO)
    d = ImageDraw.Draw(o)
    for k, (rot, tiles) in enumerate(linhas):
        y = k * (H + 45) + 10
        d.text((20, y), rot, fill=OURO if "3D" in rot else CINZA)
        x = 30
        for i, t in enumerate(tiles):
            o.paste(t, (x + (larg[i] - t.width) // 2, y + 25)); x += larg[i] + 40
    o.save(saida)
    print(saida.name, o.size)


H2 = 600
vistas = [("frente", "frente"), ("tres_quartos", "tres-quartos"), ("perfil", "perfil"), ("costas", "costas")]
grade([("FOLHA ORIGINAL", [folha(v, H2) for v, _ in vistas]),
       ("3D (Three.js)", [tam(recorte(Image.open(C / f"{pref}-{k}.png").convert("RGB"), corte=0.86), H2) for _, k in vistas])],
      H2, C / f"{pref}-comparacao.png")
H = 430
cab = [("frente", "frente"), ("3-4", "tres_quartos"), ("perfil", "perfil"), ("costas", "costas")]
top = [folha("retrato", H, 0.75)] + [folha(v, H, 0.24) for _, v in cab[1:]]
bot = [tam(recorte(Image.open(C / f"{pref}-cabeca-{k}.png").convert("RGB"), corte=0.86), H) for k, _ in cab]
grade([("FOLHA: retrato, 3/4, perfil, costas", top), ("3D: frente, 3/4, perfil, costas", bot)], H, C / f"{pref}-cabeca-comparacao.png")
