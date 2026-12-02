#!/usr/bin/env python3
"""Frase da manhã da Bia sobre vídeo de paisagem (estilo da referência do CEO, Download 25, 30/11/2026).
Texto branco em Apple Garamond, centralizado e inflado (curva de bolha), fixo, sobre um plano só de paisagem.
Uso: ~/.claude/skills/editor-video/.venv/bin/python gerar.py <paisagem.mp4|png> <saida.mp4> "linha 1|linha 2|..." [--dur 10] [--escurecer 0.28] [--so-texto saida.png]
Sem áudio: a música entra na biblioteca do Instagram na hora de postar."""
import sys, subprocess, argparse, os, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONTE = os.path.expanduser('~/Library/Fonts/AppleGaramond.ttf')

def texto_png(linhas, larg_alvo=720, cy=820, forca=0.30, tam_max=100):
    S = 2; W, H = 1080 * S, 1920 * S
    t = tam_max * S
    f = ImageFont.truetype(FONTE, t)
    def larg(l, f, t):  # letras apertadas e espaço estreito, como na referência
        return sum(f.getlength(c) * (0.78 if c == ' ' else 1) - 0.024 * t for c in l)
    maior = max(larg(l, f, t) for l in linhas)
    if maior > larg_alvo * S * 0.94:
        t = int(t * larg_alvo * S * 0.94 / maior); f = ImageFont.truetype(FONTE, t)
    lh = int(t * 0.93); bloco = lh * len(linhas)
    flat = Image.new('L', (W, H), 0); d = ImageDraw.Draw(flat)
    y0 = cy * S - bloco / 2
    for k, l in enumerate(linhas):
        x = W / 2 - larg(l, f, t) / 2
        for c in l:
            d.text((x, y0 + k * lh - t * 0.10), c, font=f, fill=255)
            x += f.getlength(c) * (0.78 if c == ' ' else 1) - 0.024 * t
    a = np.array(flat)
    rx = larg_alvo * S * 0.60; ry = max(bloco * 0.80, larg_alvo * S * 0.34)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W / 2) / rx; ny = (yy - cy * S) / ry
    r2 = np.clip(nx * nx + ny * ny, 0, 1)
    # bolha: o centro cresce e as bordas encolhem, sem mudar fora do círculo
    k = 1.0 - forca * 0.5 * (1.0 - r2)
    sx = W / 2 + nx * rx * k; sy = cy * S + ny * ry * k
    b = cv2.remap(a, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_CUBIC)
    m = Image.fromarray(b)
    sombra = m.filter(ImageFilter.GaussianBlur(9 * S)).point(lambda v: int(v * 0.55))
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.paste(Image.new('RGBA', (W, H), (0, 0, 0, 255)), (0, 0), sombra)
    br = Image.new('RGBA', (W, H), (255, 255, 255, 0)); br.putalpha(m)
    im = Image.alpha_composite(im, br).resize((1080, 1920), Image.LANCZOS)
    bx = np.where(np.array(im.getchannel('A')) > 200)
    return im, (bx[1].min(), bx[0].min(), bx[1].max(), bx[0].max()) if len(bx[0]) else None

def main():
    p = argparse.ArgumentParser(); p.add_argument('fundo'); p.add_argument('saida'); p.add_argument('frase')
    p.add_argument('--dur', type=float, default=10); p.add_argument('--escurecer', type=float, default=0.28); p.add_argument('--so-texto')
    a = p.parse_args(); linhas = a.frase.split('|')
    im, cx = texto_png(linhas); tmp = a.so_texto or tempfile.mktemp(suffix='.png'); im.save(tmp)
    print('caixa do texto (x0,y0,x1,y1):', tuple(int(v) for v in cx), '| zona segura x 140-940, y 230-1530')
    if a.so_texto: return
    img = a.fundo.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    ent = (['-loop', '1', '-t', str(a.dur)] if img else ['-stream_loop', '-1', '-t', str(a.dur)]) + ['-i', a.fundo]
    esc = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,fps=30,eq=brightness=-%.3f:saturation=0.88:contrast=1.02' % (a.escurecer * 0.35)
    fc = f'[0:v]{esc},vignette=PI/5[v0];[v0][1:v]overlay=0:0,format=yuv420p[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-i', tmp, '-filter_complex', fc, '-map', '[v]', '-t', str(a.dur), '-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1', '-movflags', '+faststart', a.saida], check=True)
    print('ok', a.saida)
if __name__ == '__main__': main()
