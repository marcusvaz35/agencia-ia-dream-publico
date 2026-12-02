"""Cartão das 06:00 alinhado à esquerda e com letra grande — cópia do vídeo do CEO "Que Deus abençoe a nossa vontade de vencer" (30/11/2026).
Medido no vídeo (720x1280, x1,5): texto Hoefler Text branco a partir de x=214, 113 px, passo 121; aspa de abertura em x=207; aspa de fechamento
com a borda direita em x=861; @schroedereduardo cinza à esquerda na altura da aspa de fechamento. Áudio = o do vídeo base das 06:00.
Uso: gerar-esquerda.py --arquivo t.txt --saida v.mp4 [--png p.png] [--tam 113]"""
import argparse, os, subprocess, tempfile, importlib.util
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location('g', os.path.join(A, 'gerar.py')); g = importlib.util.module_from_spec(s); s.loader.exec_module(g)
ap = argparse.ArgumentParser(); ap.add_argument('--arquivo', required=True); ap.add_argument('--saida', required=True); ap.add_argument('--png'); ap.add_argument('--tam', type=int, default=113); a = ap.parse_args()
L = open(a.arquivo, encoding='utf-8').read().strip().split('\n'); f = ImageFont.truetype(g.FONTE[0], a.tam, index=0); passo = round(121 * a.tam / 113)
x0 = 214; larg = max(f.getlength(l) for l in L); assert x0 + larg <= 940, f'linha larga demais: {x0 + larg}'
asc = f.getbbox('Q')[1]; alt = passo * (len(L) - 1) + f.getbbox('Ég')[3] - asc; AH = 66
bloco = AH + 40 + alt + 40 + AH; topo = int(g.H * 0.478 - bloco / 2)
im = Image.new('RGB', (g.W, g.H), (0, 0, 0)); d = ImageDraw.Draw(im)
c, m = g.aspa('“'); im.paste(c, (207, topo), m)
for i, l in enumerate(L): d.text((x0, topo + AH + 40 - asc + i * passo), l, font=f, fill=(255, 255, 255))
yf = topo + AH + 40 + alt + 40; c, m = g.aspa('”'); im.paste(c, (861 - g.ASPA_W if x0 + larg < 900 else 872 - g.ASPA_W, yf), m)
d.text((224, yf + 2), '@schroedereduardo', font=ImageFont.truetype(g.FONTE[0], 23, index=0), fill=g.CINZA)
png = a.png or os.path.join(tempfile.mkdtemp(), 'c.png'); im.save(png)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-i', png, '-i', g.BASE, '-map', '0:v', '-map', '1:a', '-t', '6.2', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.saida], check=True)
print('ok', a.saida, 'linha mais larga termina em', round(x0 + larg), 'bloco', topo, yf + AH)
