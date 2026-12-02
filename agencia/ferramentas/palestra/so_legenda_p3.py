#!/usr/bin/env python3
"""Corte 'so legenda' (palavra a palavra + headline) para a palestra 3b. Sem trilha/SFX/destaque/insercao."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
D = os.path.expanduser('/Volumes/HD 1TB/Agencia IA Dream/agencia-palestras/A001_11131248_F712')
PROXY = D + '/p3b/proxy.mov'; PROXY_T0 = 62.0
OUT = sys.argv[1]
HEAD = 'Franquia não é lanchonete.\nFranqueador é educador.'
HEAD_SEC = 3.5
RANGES = [(123.14,124.62),(64.09,64.80),(67.97,68.95),(74.37,76.64),(77.14,78.89),(80.38,84.42),(84.42,96.83),
          (117.81,128.76),(128.94,130.41),(140.26,143.53),(144.16,150.21),(154.53,165.91),(167.62,169.97)]
words = json.load(open(D + '/edit/transcripts/A001_11131248_F712.json'))['words']
import re
for w in words:
    c = w['text'].strip('.,?!;:')
    if re.match(r'(?i)^(x|ch)e[ie]?r[ie]?[nm]?b[aãoe][oãm]?$', c): w['text'] = w['text'].replace(c, 'Cheirin Bão')
sel = []
for a, b in RANGES:
    sel.append([w for w in words if w['start'] >= a - 0.01 and w['end'] <= b + 0.01])
# pecas (cortes): quebra em lacunas > 0.14 s
pieces = []
for grp in sel:
    cur = [grp[0]]
    for w in grp[1:]:
        if w['start'] - cur[-1]['end'] > 0.14: pieces.append(cur); cur = []
        cur.append(w)
    pieces.append(cur)
tl = []; off = 0.0; ow = []
for p in pieces:
    s = p[0]['start'] - 0.05; e = p[-1]['end'] + 0.08
    tl.append((s, e, off))
    for w in p: ow.append(dict(t=off + w['start'] - s, e=off + w['end'] - s, x=w['text'].strip().rstrip('.,').strip()))
    off += e - s
TOT = off
# palavras curtas juntam com a proxima (max 2)
disp = []; i = 0
while i < len(ow):
    w = ow[i]
    if len(w['x']) <= 3 and i + 1 < len(ow) and ow[i+1]['t'] - w['e'] < 0.3 and len(w['x']) + len(ow[i+1]['x']) < 14:
        n = ow[i+1]; disp.append(dict(t=w['t'], e=n['e'], x=w['x'] + ' ' + n['x'])); i += 2
    else: disp.append(dict(w)); i += 1
for k, d in enumerate(disp):
    nxt = disp[k+1]['t'] if k + 1 < len(disp) else 1e9
    d['hide'] = nxt if nxt - d['e'] < 0.5 else d['e'] + 0.25
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
fw = ImageFont.truetype(BOLD, 72); fh = ImageFont.truetype(BOLD, 46)
def layer_word(txt):
    L = Image.new('RGBA', (W, H), (0,0,0,0)); sh = Image.new('RGBA', (W, H), (0,0,0,0))
    cy = 1222
    ImageDraw.Draw(sh).text((W//2, cy+4), txt, font=fw, fill=(0,0,0,170), anchor='mm')
    sh = sh.filter(ImageFilter.GaussianBlur(6)); L.alpha_composite(sh)
    ImageDraw.Draw(L).text((W//2, cy), txt, font=fw, fill=(255,255,255,255), anchor='mm')
    return L
def layer_head():
    L = Image.new('RGBA', (W, H), (0,0,0,0)); d = ImageDraw.Draw(L)
    lines = HEAD.split('\n'); lh = 60
    tw = max(d.textlength(l, font=fh) for l in lines)
    bw = tw + 76; bh = lh * len(lines) + 40; x0 = (W - bw)/2; y0 = 1292
    d.rounded_rectangle((x0, y0, x0+bw, y0+bh), radius=26, fill=(255,255,255,255))
    for n, l in enumerate(lines): d.text((W/2, y0 + 20 + lh*n + lh/2), l, font=fh, fill=(0,0,0,255), anchor='mm')
    print('headline box', x0, y0, x0+bw, y0+bh, file=sys.stderr)
    return L
HL = layer_head(); BLANK = Image.new('RGBA', (W, H), (0,0,0,0)).tobytes()
cache = {}
def frame(t):
    wd = next((d for d in disp if d['t'] <= t < d['hide']), None)
    hl = t < HEAD_SEC; key = (wd['x'] if wd else None, hl)
    if key not in cache:
        if len(cache) > 6: cache.clear()
        if not wd and not hl: cache[key] = BLANK
        else:
            im = Image.new('RGBA', (W, H), (0,0,0,0))
            if hl: im.alpha_composite(HL)
            if wd: im.alpha_composite(layer_word(wd['x']))
            cache[key] = im.tobytes()
    return cache[key]
vf = []; af = []; n = len(tl)
for k, (s, e, _) in enumerate(tl):
    a, b = s - PROXY_T0, e - PROXY_T0
    vf.append(f'[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS[v{k}]')
    af.append(f'[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[a{k}]')
fc = ';'.join(vf + af) + ';' + ''.join(f'[v{k}][a{k}]' for k in range(n)) + f'concat=n={n}:v=1:a=1[cv][ca];[cv][1:v]overlay=0:0:format=auto[ov];[ca]loudnorm=I=-14:TP=-1.5:LRA=11[oa]'
open('/tmp/x/fc.txt', 'w').write(fc)
cmd = ['ffmpeg','-v','error','-y','-i',PROXY,'-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
       '-filter_complex_script','/tmp/x/fc.txt','-map','[ov]','-map','[oa]','-c:v','libx264','-b:v','12M','-maxrate','15M','-bufsize','30M',
       '-preset','medium','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-shortest',OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
nf = int(TOT * FPS) + 30
try:
    for f in range(nf): p.stdin.write(frame(f / FPS))
except BrokenPipeError: pass
p.stdin.close(); p.wait()
json.dump(dict(total=TOT, pieces=len(tl), words=disp), open('/tmp/x/p3b.json','w'), ensure_ascii=False)
print('dur', TOT, 'pieces', n)
