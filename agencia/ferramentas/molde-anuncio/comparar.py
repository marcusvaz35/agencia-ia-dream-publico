#!/usr/bin/env python3
"""Folha lado a lado de dois vídeos (A | B) a cada N segundos, com o tempo escrito.

    uv run --directory ~/.claude/skills/editor-video python comparar.py <A.mp4> <B.mp4> <saida.jpg> [passo=2] [largura=270]
"""
import io, subprocess, sys
from PIL import Image, ImageDraw, ImageFont


def quadro(v, t, w):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", f"scale={w}:-2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB") if r.stdout else None


def dur(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                                capture_output=True, text=True).stdout.strip())


def main():
    a, b, out = sys.argv[1:4]; passo = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
    w = int(sys.argv[5]) if len(sys.argv) > 5 else 270
    d = min(dur(a), dur(b)); ts = []; t = 0.2
    while t < d: ts.append(t); t += passo
    try: f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
    except Exception: f = ImageFont.load_default()
    pares = []
    for t in ts:
        x, y = quadro(a, t, w), quadro(b, t, w)
        if x is None or y is None: continue
        p = Image.new("RGB", (2 * w + 6, x.height), (255, 194, 46)); p.paste(x, (0, 0)); p.paste(y, (w + 6, 0))
        dr = ImageDraw.Draw(p); dr.rectangle([0, 0, 96, 24], fill=(0, 0, 0)); dr.text((4, 2), f"{t:5.1f}s", fill=(255, 220, 0), font=f)
        pares.append(p)
    C = 4; R = (len(pares) + C - 1) // C; pw, ph = pares[0].size
    folha = Image.new("RGB", (C * pw + (C - 1) * 14, R * ph + (R - 1) * 14 + 40), (20, 20, 20))
    dr = ImageDraw.Draw(folha); dr.text((8, 8), f"A = {a.split('/')[-1]}    B = {b.split('/')[-1]}", fill=(255, 255, 255), font=f)
    for i, p in enumerate(pares): folha.paste(p, ((i % C) * (pw + 14), 40 + (i // C) * (ph + 14)))
    folha.save(out, quality=82); print(out, len(pares), "pares")


if __name__ == "__main__":
    main()
