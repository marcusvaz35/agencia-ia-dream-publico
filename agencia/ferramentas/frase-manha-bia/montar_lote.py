#!/usr/bin/env python3
"""Lote de frases da manhã da Bia. Uso: montar_lote.py <lote.json> <pasta_saida> [--so 02,05] [--assina @perfil]
Cada item: n, nome, fundo, linhas, ini, vel (velocidade), dur, curva (ffmpeg curves), sat, veu (0-1, escurecido suave atrás do texto)."""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from gerar import texto_png, FONTE
def assinar(im, arroba, y):
    """@ pequeno logo abaixo da frase, mesma letra (na referência ele fica junto do texto)."""
    S = 3; f = ImageFont.truetype(FONTE, 40 * S); m = Image.new('L', (1080 * S, 120 * S), 0); d = ImageDraw.Draw(m)
    w = sum(f.getlength(c) - 0.01 * 40 * S for c in arroba); x = 1080 * S / 2 - w / 2
    for c in arroba: d.text((x, 20 * S), c, font=f, fill=240); x += f.getlength(c) - 0.01 * 40 * S
    m = m.resize((1080, 120), Image.LANCZOS); c = Image.new('L', im.size, 0); c.paste(m, (0, int(y) - m.getbbox()[1]))
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(c.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.55)))
    b = Image.new('RGBA', im.size, (255, 255, 255, 0)); b.putalpha(c); bb = c.getbbox()
    return Image.alpha_composite(Image.alpha_composite(im, s), b), bb
arroba = sys.argv[sys.argv.index('--assina')+1] if '--assina' in sys.argv else None
lote, out = sys.argv[1], sys.argv[2]; so = sys.argv[sys.argv.index('--so')+1].split(',') if '--so' in sys.argv else None
os.makedirs(os.path.join(out, 'texto-png'), exist_ok=True)
for it in json.load(open(lote)):
    if so and it['n'] not in so: continue
    nome = f"{it['n']}_{it['nome']}"
    im, cx = texto_png(it['linhas'], larg_alvo=it.get('larg', 720), cy=it.get('cy', 820))
    cx = tuple(int(v) for v in cx)
    if arroba:
        im, bb = assinar(im, arroba, cx[3] + 34); cx = (min(cx[0], bb[0]), cx[1], max(cx[2], bb[2]), bb[3])
    ok = cx[0] >= 140 and cx[2] <= 940 and cx[1] >= 230 and cx[3] <= 1530
    im.save(os.path.join(out, 'texto-png', nome + '.png'))
    # véu: elipse preta bem difusa só atrás do texto
    W, H = 1080, 1920; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx, my = (cx[0]+cx[2])/2, (cx[1]+cx[3])/2; rx, ry = (cx[2]-cx[0])*0.95, (cx[3]-cx[1])*1.25
    v = np.exp(-(((xx-mx)/rx)**2 + ((yy-my)/ry)**2)*1.1) * it.get('veu', 0.25)
    rng = np.random.default_rng(1); al = np.clip(v*255 + rng.uniform(-0.5, 0.5, v.shape), 0, 255).astype(np.uint8)
    veu = Image.new('RGBA', (W, H), (0, 0, 0, 0)); veu.putalpha(Image.fromarray(al))
    tmp = os.path.join(os.environ.get('TMPDIR', '/tmp'), f'bia_{nome}.png'); Image.alpha_composite(veu, im).save(tmp)
    vel, dur = it.get('vel', 1), it.get('dur', 10.5)
    f = f"[0:v]trim=start={it.get('ini',0)}:duration={dur*vel+0.3:.3f},setpts=(PTS-STARTPTS)/{vel},"
    f += ('minterpolate=fps=30:mi_mode=blend,' if it.get('fusao') else 'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,') if vel < 0.99 else 'fps=30,'  # fusao: cena rápida (evita quadriculado)
    f += f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,curves=all='{it['curva']}',eq=saturation={it.get('sat',0.85)},vignette=PI/9,noise=c0s=3:c0f=t[b];[b][1:v]overlay=0:0,format=yuv420p[v]"
    saida = os.path.join(out, nome + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', it['fundo'], '-i', tmp, '-filter_complex', f, '-map', '[v]', '-an', '-t', str(dur), '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '16M', '-bufsize', '32M', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1', '-movflags', '+faststart', saida], check=True)
    print(nome, 'caixa', cx, 'OK' if ok else 'FORA', f'{os.path.getsize(saida)/1e6:.1f} MB', flush=True)
