#!/usr/bin/env python3
"""Reel vertical Cheirin Bao x SULTS (Eduardo). Montagem em Python: corte pela onda, reenquadramento
9:16 seguindo o rosto, legenda palavra a palavra, headline em caixa branca, cartoes de dado entrando na palavra.
uso: reel.py audio|render [--ini S --fim S] [--out arquivo]"""
import sys, os, json, subprocess, math, re
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(BASE)
SRC = f'{PROJ}/Brutos/bruto.mp4'
FPS = 30
CW, CH = 1080, 1920
PANEL_W, PANEL_H, PANEL_Y = 1080, 1300, 380
GOLD = (245, 184, 61)
FONT = '/System/Library/Fonts/HelveticaNeue.ttc'
def font(sz, idx=1): return ImageFont.truetype(FONT, sz, index=idx)

# ---------------------------------------------------------------- corte
PIECES = [  # (id, a, b) tempo no bruto
    ('P1', 87.34, 95.20), ('P2', 25.80, 37.84), ('P3', 48.88, 61.58), ('P4', 66.35, 71.93),
    ('P5', 145.15, 162.45), ('P6', 181.67, 187.30), ('P7', 207.32, 217.11)]
SCENES = [0.834167, 1.584917, 2.419083, 3.211542, 4.004, 4.838167, 5.672333, 6.423083, 9.25925, 13.304958, 20.687333, 24.816458, 26.317958, 28.028, 33.241542, 36.78675, 47.213833, 48.840458, 50.425375, 56.973583, 68.5685, 71.988583, 83.166417, 84.793042, 86.419667, 87.295542, 95.095, 96.513083, 100.433667, 108.274833, 112.153708, 115.990875, 117.700917, 119.160708, 120.829042, 124.249125, 128.128, 129.587792, 130.922458, 133.466667, 138.38825, 139.973167, 143.351542, 145.145, 149.190708, 151.151, 156.531375, 159.617792, 162.370542, 163.246417, 164.41425, 169.6695, 176.301125, 181.639792, 187.270417, 197.614083, 201.993458, 203.661792, 211.794917, 213.379833]
TAIL_HOLD = 0.0  # segundos depois da ultima palavra (resultado parado)

def subpieces():
    """Corta cada trecho em sub-trechos tirando respiros >= 0,30 s (deixa ~0,18 s)."""
    import pieces2
    V = pieces2.V
    subs = []
    for pid, a, b in PIECES:
        cuts = [(s, e) for s, e in V if s > a + 0.2 and e < b - 0.2 and e - s >= 0.235]
        cur = a
        for s, e in cuts:
            subs.append([pid, cur, s + 0.04]); cur = e - 0.03
        subs.append([pid, cur, b])
    # relogio de saida
    t = 0.0
    out = []
    for pid, a, b in subs:
        # congela o video antes de um corte de cena que cai nos ultimos 0,25 s
        vend = b
        for c in SCENES:
            if b - 0.25 < c < b: vend = c - 0.03
        out.append(dict(pid=pid, a=a, b=b, vend=vend, o0=t, dur=b - a)); t += b - a
    return out, t

# ---------------------------------------------------------------- palavras
FIX = [(r'(?i)^(cheirimbão|xeringão|jeringão|cheirinho|cheirin)$', 'Cheirin Bão'), (r'(?i)^(bom|bão)$', 'Bão'),
       (r'(?i)^(suts|sutz|sus|sults)$', 'SULTS'), (r'(?i)^dor$', 'doce')]
def palavras(subs):
    W = json.load(open(f'{BASE}/transcricao/fino_words.json'))
    res = []
    for k, sp in enumerate(subs):
        a, b = sp['a'], sp['b']
        ws = [(s, e, t) for s, e, t in W if a - 0.12 <= s < b - 0.05]
        if not ws: continue
        shift = (a + 0.05) - ws[0][0]
        if abs(shift) > 0.5: shift = 0
        prev = None
        for s, e, t in ws:
            t = t.strip()
            t = t.strip('.,;:!').replace('...', '')
            q = '?' if t.endswith('?') else ''
            t = t.rstrip('?')
            if not t: continue
            # correcoes de nome
            if re.match(r'(?i)^(cheirimbão|xeringão|jeringão|cheirinho|cheirin)$', t): t = 'Cheirin Bão'
            elif re.match(r'(?i)^(suts|sutz|sus|sults)$', t): t = 'SULTS'
            elif prev and prev.lower().startswith('cheirin') and t.lower() in ('bom', 'bão', 'bao'): prev = t; continue  # "Cheirinho Bom"
            elif re.match(r'(?i)^dor$', t): t = 'doce'
            ts = min(max(s + shift, a), b - 0.1)
            res.append(dict(t=t + q, src=s + shift, o=sp['o0'] + (ts - a), sp=k))
            prev = t
    # --- estimativa proporcional por silabas dentro de cada sub-trecho (ancorada no inicio/fim reais do trecho)
    def sil(t):
        t2 = re.sub(r'[^\wÀ-ÿ ]', '', t.lower())
        if re.search(r'\d', t2): return 4
        return max(1, len(re.findall(r'[aeiouáéíóúâêôãõà]+', t2)))
    for k, sp in enumerate(subs):
        ws = [w for w in res if w['sp'] == k]
        if not ws: continue
        t0 = sp['o0'] + 0.05; t1 = sp['o0'] + sp['dur'] - 0.14
        tot = sum(sil(w['t']) for w in ws); acc = 0
        for w in ws:
            w['prop'] = t0 + (t1 - t0) * acc / tot; acc += sil(w['t'])
    # --- tempos da transcricao do audio FINAL (independente), alinhados por sequencia
    wf = f'{BASE}/whisper_final.json'
    if os.path.exists(wf):
        import difflib
        WF = json.load(open(wf))
        nr = lambda t: re.sub(r'[^\wÀ-ÿ]', '', t.lower())
        # expande palavras compostas ("Cheirin Bão") em tokens
        toks = []
        for i, w in enumerate(res):
            for part in w['t'].split(): toks.append((nr(part), i))
        sm = difflib.SequenceMatcher(None, [x[0] for x in toks], [nr(x[0]) for x in WF], autojunk=False)
        for blk in sm.get_matching_blocks():
            i0, j0, n = blk
            for d in range(n):
                wi = toks[i0 + d][1]
                res[wi].setdefault('wf', WF[j0 + d][1])
    import statistics
    for w in res:
        c = [w['o']] + [w[x] for x in ('prop', 'wf') if x in w]
        w['o_fino'] = w['o']
        w['o'] = statistics.median(c) if len(c) >= 3 else sum(c) / len(c)
    last = -1
    for w in res:
        w['o'] = max(w['o'], last + 0.04) if w['sp'] == (res[res.index(w) - 1]['sp'] if res.index(w) else -1) else w['o']
        last = w['o']
    return res

FUNC = {'o', 'a', 'de', 'do', 'da', 'e', 'em', 'um', 'uma', 'que', 'eu', 'na', 'no', 'os', 'as', 'pra', 'para', 'com', 'se', 'é', 'à', 'por', 'me', 'te', 'ele', 'ou', 'aí', 'lá', 'já', 'nós', 'foi', 'não'}
GOLDW = {'mil', 'perder', 'tudo', 'segurança', 'democratizar', 'propósito', 'lucro', 'líquido', 'consumo', '200', '2014', 'sults', 'cheirin', 'fortuna', 'melhor', 'cinco', 'especial', 'garantia', 'jogo', 'medo', '2020', 'franqueado', 'bolso', 'agradeceu', 'lojas', 'duas', 'países', 'consolidada'}

def grupos(words, total):
    """Agrupa em 1-2 palavras (funcao + proxima) e define inicio/fim de cada grupo."""
    gs = []
    i = 0
    while i < len(words):
        w = words[i]
        grp = [w]
        if (w['t'].lower().rstrip('?') in FUNC or len(w['t']) <= 2) and i + 1 < len(words) and words[i + 1]['sp'] == w['sp'] and words[i + 1]['o'] - w['o'] < 0.55 and len(w['t']) + len(words[i + 1]['t']) <= 14 and not w['t'].endswith('?'):
            grp.append(words[i + 1]); i += 1
        i += 1
        gs.append(dict(txt=' '.join(x['t'] for x in grp), o=grp[0]['o'], sp=grp[0]['sp'],
                       gold=any(re.sub(r'\W', '', x['t'].lower()) in GOLDW for x in grp)))
    for j, g in enumerate(gs):
        nxt = gs[j + 1] if j + 1 < len(gs) else None
        e = (nxt['o'] if nxt else total) - 0.0
        g['e'] = min(e, g['o'] + 1.0) if nxt and e - g['o'] > 0.5 and nxt['sp'] != g['sp'] else (min(e, g['o'] + 1.6))
        if nxt and nxt['sp'] != g['sp']: g['e'] = min(g['e'], g['o'] + 0.9)
    return gs

# ---------------------------------------------------------------- rosto / enquadramento
class Rosto:
    def __init__(self):
        f = json.load(open(f'{BASE}/faces.json'))
        self.pts = sorted((float(t), v) for t, v in f.items())
    def shot(self, t):
        a = max([0] + [c for c in SCENES if c <= t]); b = min([1e9] + [c for c in SCENES if c > t])
        return a, b
    def get(self, t):
        a, b = self.shot(t)
        P = [(tt, v) for tt, v in self.pts if a - 0.01 <= tt < b and v[3] >= 0.3]
        dur = b - a
        if len(P) < 1:  # sem rosto: b-roll
            return None
        ts = np.array([p[0] for p in P]); cx = np.array([p[1][0] for p in P]); cy = np.array([p[1][1] for p in P]); fh = np.array([p[1][3] for p in P])
        def sm(x):
            k = 5; xp = np.pad(x, (k // 2, k // 2), mode='edge'); return np.convolve(xp, np.ones(k) / k, mode='valid')
        return (float(np.interp(t, ts, sm(cx))), float(np.interp(t, ts, sm(cy))), float(np.median(fh)))

# ---------------------------------------------------------------- cor e fundo
def lut_grade():
    x = np.arange(256) / 255.0
    def s(c, k): return np.clip(c + k * (c - 0.5) * (1 - abs(c - 0.5) * 2) * 0.9, 0, 1)
    y = s(x, 0.35)
    r = np.clip(y * 1.02 + 0.006, 0, 1); g = y; b = np.clip(y * 0.975 - 0.003 + 0.012 * (1 - x), 0, 1)  # quente nas luzes, frio leve nas sombras
    return [(np.clip(c, 0, 1) * 255).astype(np.uint8) for c in (b, g, r)]  # BGR
LUT = lut_grade()
def grade(img):
    return cv2.merge([cv2.LUT(img[:, :, i], LUT[i]) for i in range(3)])

yy, xx = np.mgrid[0:PANEL_H, 0:PANEL_W]
VIG = (1 - 0.30 * np.clip(((xx - PANEL_W / 2) / (PANEL_W * 0.75)) ** 2 + ((yy - PANEL_H * 0.45) / (PANEL_H * 0.75)) ** 2, 0, 1)).astype(np.float32)[:, :, None]
FEATHER = np.ones((PANEL_H, 1), np.float32)
for i in range(60):
    FEATHER[i] = i / 60.0; FEATHER[PANEL_H - 1 - i] = i / 60.0
FEATHER = FEATHER[:, :, None]

def compor_base(frame, cx, cy, fh, zoom):
    """frame: 814x1920 BGR. devolve canvas 1920x1080 (altura x largura) BGR."""
    H, Wf = frame.shape[:2]
    if cx is None:  # b-roll: imagem inteira (16:9) em faixa de cinema, sem cortar letreiros
        frame = frame[60:]
        sh = int(round(PANEL_W * frame.shape[0] / Wf))
        strip = cv2.resize(frame, (PANEL_W, sh), interpolation=cv2.INTER_AREA)
        small = cv2.resize(strip, (36, 64), interpolation=cv2.INTER_AREA)
        bg = cv2.GaussianBlur(cv2.resize(small, (CW, CH), interpolation=cv2.INTER_CUBIC), (0, 0), 25)
        bg = (bg.astype(np.float32) * 0.40).astype(np.uint8)
        st = grade(strip).astype(np.float32)
        yy0 = PANEL_Y + (PANEL_H - sh) // 2 - 60
        al = np.ones((sh, 1, 1), np.float32)
        for i in range(24): al[i] = al[sh - 1 - i] = i / 24.0
        roi = bg[yy0:yy0 + sh].astype(np.float32)
        bg[yy0:yy0 + sh] = (st * al + roi * (1 - al)).clip(0, 255).astype(np.uint8)
        return bg
    hc = H / zoom; wc = hc * PANEL_W / PANEL_H
    if cx is None:
        cxp, y0 = Wf / 2, (H - hc) / 2
    else:
        cxp = cx * Wf
        y0 = cy * H - 0.42 * hc
    x0 = min(max(cxp - wc / 2, 0), Wf - wc); y0 = min(max(y0, 0), H - hc)
    M = np.float32([[PANEL_W / wc, 0, -x0 * PANEL_W / wc], [0, PANEL_H / hc, -y0 * PANEL_H / hc]])
    panel = cv2.warpAffine(frame, M, (PANEL_W, PANEL_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # fundo desfocado da propria imagem
    small = cv2.resize(panel, (36, 64), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(small, (CW, CH), interpolation=cv2.INTER_CUBIC)
    bg = cv2.GaussianBlur(bg, (0, 0), 25)
    bg = (bg.astype(np.float32) * 0.40).astype(np.uint8)
    panel = grade(panel)
    pf = panel.astype(np.float32) * VIG
    roi = bg[PANEL_Y:PANEL_Y + PANEL_H].astype(np.float32)
    bg[PANEL_Y:PANEL_Y + PANEL_H] = (pf * FEATHER + roi * (1 - FEATHER)).clip(0, 255).astype(np.uint8)
    return bg

# ---------------------------------------------------------------- overlays
def rr(draw, box, r, fill, outline=None, w=0):
    draw.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

_cache = {}
def img_headline():
    if 'h' in _cache: return _cache['h']
    lines = ['Mais de mil contratos', 'sem segurança?', 'Você pode perder tudo']
    f = font(60, 1); lh = 76
    W = max(f.getlength(l) for l in lines)
    pad = 44; w = int(W + pad * 2); h = lh * 3 + pad * 2 - 8
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 18, w + 10, h + 18), 38, fill=(0, 0, 0, 90))
    from PIL import ImageFilter
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    rr(d, (10, 10, w + 10, h + 10), 36, (255, 255, 255, 255))
    for i, l in enumerate(lines):
        tw = f.getlength(l)
        d.text((10 + (w - tw) / 2, 10 + pad - 6 + i * lh), l, font=f, fill=(12, 12, 12, 255))
    _cache['h'] = im; return im

def cartao(num, label, w=None, num_color=GOLD, strike=None, show2=1.0, sub2=None, size=104):
    """Cartao escuro translucido com numero grande + legenda. strike/show2 para 'popularizar -> democratizar'."""
    fb = font(size, 9); fl = font(38, 10)
    lines_big = num if isinstance(num, list) else [num]
    while label and fl.getlength(label) > 700 - 0 and fl.size > 26: fl = font(fl.size - 2, 10)
    while max(fb.getlength(l) for l in lines_big) > 700 and size > 50:
        size -= 4; fb = font(size, 9)
    wmax = max(fb.getlength(l) for l in lines_big)
    wl = fl.getlength(label) if label else 0
    pad = 38
    W = int(max(wmax, wl) + pad * 2 + 22); H = int(pad * 1.3 + len(lines_big) * (size * 1.02) + (54 if label else 0))
    im = Image.new('RGBA', (W + 20, H + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    from PIL import ImageFilter
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 18, W + 10, H + 18), 30, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    rr(d, (10, 10, W + 10, H + 10), 28, (14, 14, 16, 215), (255, 255, 255, 40), 2)
    rr(d, (10, 10, 22, H + 10), 6, GOLD + (255,))
    y = 10 + pad * 0.55
    for i, l in enumerate(lines_big):
        col = num_color
        al = 255
        if strike is not None and i == 0:
            col = (190, 190, 190)
        if strike is not None and i == 1:
            al = int(255 * show2)
        if al > 0:
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            tw = fb.getlength(l)
            ld.text((10 + 22 + pad - 10 + (W - 22 - pad * 2 + 20 - tw) / 2 if False else 10 + 36 + (W - 36 - 28 - tw) / 2, y), l, font=fb, fill=col + (al,))
            if strike is not None and i == 0:
                x0 = 10 + 36 + (W - 36 - 28 - tw) / 2
                ld.line((x0 - 6, y + size * 0.55, x0 - 6 + (tw + 12) * strike, y + size * 0.55), fill=(255, 80, 70, 255), width=9)
            im = Image.alpha_composite(im, lay)
        y += size * 1.02
    d = ImageDraw.Draw(im)
    if label:
        tw = fl.getlength(label)
        d.text((10 + 36 + (W - 36 - 28 - tw) / 2, y + 2), label, font=fl, fill=(255, 255, 255, 235))
    return im

def pill(txt, sub=None):
    f = font(40, 1); fs = font(32, 10)
    w = max(f.getlength(txt), fs.getlength(sub) if sub else 0) + 70; h = 70 + (46 if sub else 0)
    im = Image.new('RGBA', (int(w) + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    from PIL import ImageFilter
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 16, w + 10, h + 16), 26, fill=(0, 0, 0, 100))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    rr(d, (10, 10, w + 10, h + 10), 26, (255, 255, 255, 255))
    d.text((10 + (w - f.getlength(txt)) / 2, 10 + 16), txt, font=f, fill=(12, 12, 12, 255))
    if sub: d.text((10 + (w - fs.getlength(sub)) / 2, 10 + 16 + 50), sub, font=fs, fill=(70, 70, 70, 255))
    return im

def img_caption(txt, gold):
    k = ('c', txt, gold)
    if k in _cache: return _cache[k]
    t = txt.upper()
    sz = 104
    f = font(sz, 1)
    while f.getlength(t) > 730 and sz > 60:
        sz -= 4; f = font(sz, 1)
    w = int(f.getlength(t)) + 120; h = 190
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    from PIL import ImageFilter
    tw = f.getlength(t); x = (w - tw) / 2
    sd.text((x + 0, 40 + 6), t, font=f, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.text((x, 38), t, font=f, fill=(GOLD if gold else (255, 255, 255)) + (255,), stroke_width=2, stroke_fill=(0, 0, 0, 140))
    _cache[k] = im; return im

def blend(canvas, im, x, y, alpha=1.0):
    a = np.asarray(im)
    h, w = a.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x0), max(0, -y0); x1, y1 = min(CW, x0 + w), min(CH, y0 + h)
    if x1 <= x0 + sx0 or y1 <= y0 + sy0: return
    a = a[sy0:y1 - y0, sx0:x1 - x0]
    al = (a[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    rgb = a[:, :, 2::-1].astype(np.float32)  # RGB->BGR
    roi = canvas[y0 + sy0:y1, x0 + sx0:x1].astype(np.float32)
    canvas[y0 + sy0:y1, x0 + sx0:x1] = (rgb * al + roi * (1 - al)).astype(np.uint8)

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

# ---------------------------------------------------------------- plano de cartoes (entram na palavra)
def achar(words, pid_idx_range, pat, nth=0):
    c = [w for w in words if re.search(pat, w['t'], re.I) and w['o'] >= pid_idx_range[0] and w['o'] < pid_idx_range[1]]
    return c[nth]['o'] if len(c) > nth else None

def plano(subs, words, total):
    spans = {}
    for sp in subs:
        r = spans.setdefault(sp['pid'], [sp['o0'], sp['o0'] + sp['dur']]); r[1] = sp['o0'] + sp['dur']
    R = lambda p: tuple(spans[p])
    cards = []
    def add(t0, t1, im_fn, kind='slide'): cards.append(dict(t0=t0, t1=t1, fn=im_fn))
    # headline 0 -> ~5.6 s (fixa desde o quadro 0)
    cards.append(dict(t0=0, t1=5.6, fn=lambda lt: img_headline(), pos=lambda im: ((CW - im.width) / 2, 235), nofade_in=True))
    # credito do Eduardo
    t = spans['P2'][0]
    cards.append(dict(t0=t + 0.15, t1=t + 2.35, fn=lambda lt, im=pill('Eduardo Schroeder', 'Sócio fundador da Cheirin Bão'): im, pos=lambda im: ((CW - im.width) / 2, 245)))
    t2014 = achar(words, R('P2'), r'^2014$')
    if t2014: cards.append(dict(t0=t2014 - 0.05, t1=t2014 + 3.0, fn=lambda lt, im=cartao('2014', 'nasce em São Lourenço, sul de Minas'): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    # popularizar -> democratizar
    tp = achar(words, R('P3'), r'^popularizar$', 1)
    td = achar(words, R('P3'), r'^democratizar$')
    if tp and td:
        def fn_dem(lt, tp=tp, td=td):
            return cartao(['POPULARIZAR', 'DEMOCRATIZAR'], None, strike=ease((lt + (0) - 0) / 0.35) if lt < 0.35 else 1.0, show2=0.0 if lt + 0 < (td - tp) else ease((lt - (td - tp)) / 0.25), size=76)
        cards.append(dict(t0=tp - 0.2, t1=td + 2.6, fn=lambda lt, f=fn_dem: f(lt), pos=lambda im: ((CW - im.width) / 2, 250), dyn=True))
    tc = achar(words, R('P4'), r'^classe$')
    if tc: cards.append(dict(t0=tc - 0.05, t1=tc + 2.6, fn=lambda lt, im=cartao('CLASSE A À E', 'o café especial para todo mundo', size=84): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    # R$ 200 mil (contador)
    tq = achar(words, R('P5'), r'^quase$')
    if tq:
        def fn200(lt):
            v = int(round(200 * ease(lt / 0.9)))
            return cartao(f'R$ {v} MIL', 'quase isso de diferença no ano', size=100)
        cards.append(dict(t0=tq - 0.05, t1=tq + 3.4, fn=fn200, pos=lambda im: ((CW - im.width) / 2, 250), dyn=True))
    tl = achar(words, R('P5'), r'^lucro$')
    if tl: cards.append(dict(t0=tl - 0.05, t1=tl + 2.4, fn=lambda lt, im=cartao('LUCRO LÍQUIDO', 'despesa menor de 200 mil vira lucro', size=84): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    # zero processo perdido
    tz = achar(words, R('P6'), r'^processo$')
    if tz: cards.append(dict(t0=tz - 0.45, t1=spans['P6'][1] + 0.3, fn=lambda lt, im=cartao('ZERO', 'processo perdido desde agosto de 2020', size=120): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    # visao
    tc5 = achar(words, R('P7'), r'^cinco$')
    if tc5: cards.append(dict(t0=tc5 - 0.25, t1=tc5 + 1.9, fn=lambda lt, im=cartao('+5 PAÍSES', 'a meta de expansão', size=96): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    ts = achar(words, R('P7'), r'^segurança$', 0)
    if ts: cards.append(dict(t0=ts - 0.1, t1=ts + 2.0, fn=lambda lt, im=cartao('SEGURANÇA', 'o que o empresário mais precisa', size=92): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    tm = achar(words, R('P7'), r'^lojas$')
    if tm: cards.append(dict(t0=tm - 0.55, t1=tm + 0.5, fn=lambda lt, im=cartao('2 MIL LOJAS', 'sem medo de avançar', size=96): im, pos=lambda im: ((CW - im.width) / 2, 250)))
    # fechamento
    cards.append(dict(t0=total - 2.2, t1=total + TAIL_HOLD, fn=lambda lt, im=pill('Cheirin Bão × SULTS', 'história de sucesso'): im, pos=lambda im: ((CW - im.width) / 2, 245)))
    top = sorted([c for c in cards if c['t0'] > 0], key=lambda c: c['t0'])
    for i, c in enumerate(top[:-1]):
        lim = top[i + 1]['t0'] - 0.12
        if c['t1'] > lim: c['t1'] = lim
    return cards

# ---------------------------------------------------------------- audio
def audio(subs, total, out):
    parts = []; fl = []
    for i, sp in enumerate(subs):
        fl.append(f"[0:a]atrim={sp['a']:.3f}:{sp['b']:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={sp['dur']-0.018:.3f}:d=0.018[a{i}]")
        parts.append(f'[a{i}]')
    fl.append(''.join(parts) + f"concat=n={len(subs)}:v=0:a=1,aresample=48000,apad=pad_dur={TAIL_HOLD+0.1}[ax]")
    fl.append(f"[ax]afade=t=out:st={total+TAIL_HOLD-0.12:.3f}:d=0.12[ay]")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex', ';'.join(fl), '-map', '[ay]', '-ac', '2', '-ar', '48000', out]
    subprocess.run(cmd, check=True)

def limpar_texto(fr, tardio=False):
    fr = fr.copy()
    x0, y0, x1, y1 = 1100, 100, 1900, 560
    roi = fr[y0:y1, x0:x1]
    mn = roi.min(axis=2); sat = roi.max(axis=2).astype(int) - mn
    m = ((mn > 165) | (tardio & (mn > 105) & (sat < 40))).astype(np.uint8) * 255
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    ink = cv2.inpaint(roi, m, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(ink, (0, 0), 14)
    al = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[:, :, None] / 255.0
    fr[y0:y1, x0:x1] = (soft * al + roi * (1 - al)).clip(0, 255).astype(np.uint8)
    return fr

def overlay_frame(fr, cx, cy, fh, z, fi, gs, cards):
    base = compor_base(fr, cx, cy, fh, z)
    ot = fi / FPS
    for g in gs:
        if g['o'] - 0.02 <= ot < g['e']:
            im = img_caption(g['txt'], g['gold']); blend(base, im, (CW - im.width) / 2, 1295 + (190 - im.height) / 2 + 20)
            break
    for c in cards:
        if c['t0'] <= ot < c['t1']:
            lt = ot - c['t0']; left = c['t1'] - ot
            im = c['fn'](lt)
            x, y = c['pos'](im)
            a_in = 1.0 if c.get('nofade_in') else ease(lt / 0.22)
            a_out = min(1.0, left / 0.2)
            dy = (1 - ease(lt / 0.28)) * 34 if not c.get('nofade_in') else 0
            blend(base, im, x, y + dy, a_in * a_out)
    return base

# ---------------------------------------------------------------- render
def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('modo'); ap.add_argument('--ini', type=float, default=0); ap.add_argument('--fim', type=float, default=1e9); ap.add_argument('--out', default=f'{BASE}/reel_video.mp4')
    A = ap.parse_args()
    subs, total = subpieces()
    words = palavras(subs)
    gs = grupos(words, total)
    json.dump(dict(subs=subs, total=total, words=words, grupos=gs), open(f'{BASE}/plano_reel.json', 'w'), ensure_ascii=False, indent=1)
    print('duracao', round(total, 2), 'sub-trechos', len(subs), 'palavras', len(words), 'grupos', len(gs))
    if A.modo == 'audio':
        audio(subs, total, f'{BASE}/reel_audio_raw.wav'); return
    cards = plano(subs, words, total)
    rosto = Rosto()
    N = int(math.ceil((total + TAIL_HOLD) * FPS))
    f0 = int(A.ini * FPS); f1 = min(N, int(A.fim * FPS))
    # zoom base por sub-trecho (alterna) e empurrao lento
    out_tmp = A.out
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-',
                            '-ss', f'{f0/FPS:.3f}', '-t', f'{(f1-f0)/FPS:.3f}', '-i', f'{BASE}/reel_audio_raw.wav',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-profile:v', 'high', '-r', str(FPS),
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out_tmp], stdin=subprocess.PIPE)
    frame_i = 0
    last = None
    zs = 0
    for k, sp in enumerate(subs):
        ofs = int(round(sp['o0'] * FPS)); ofe = int(round((sp['o0'] + sp['dur']) * FPS))
        if ofe <= f0 or ofs >= f1: continue
        nfr = ofe - ofs
        vdur = max(0.05, sp['vend'] - sp['a'])
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{sp['a']:.3f}", '-t', f'{vdur+0.1:.3f}', '-i', SRC, '-vf', f'crop=1920:814:0:134,fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        zbase = 1.0 if (k % 2 == 0) else 1.07
        for j in range(nfr):
            fi = ofs + j
            if fi < f0 or fi >= f1:
                raw = dec.stdout.read(814 * 1920 * 3) if j * (1 / FPS) < vdur else b''
                continue
            if j * (1 / FPS) < vdur:
                raw = dec.stdout.read(814 * 1920 * 3)
                if len(raw) == 814 * 1920 * 3: last = np.frombuffer(raw, np.uint8).reshape(814, 1920, 3)
            fr = last
            if 213.8 <= sp['a'] + j / FPS <= 217.7:  # apaga o texto gravado na imagem ("A SULTS traz seguranca")
                fr = limpar_texto(fr, (sp['a'] + j / FPS) > 99999)
            ts = sp['a'] + j / FPS
            ts_v = min(ts, sp['vend'])
            r = rosto.get(ts_v)
            if r is None: cx = cy = fh = None; z = 1.0
            else:
                cx, cy, fh = r
                z = zbase if fh < 0.5 else 1.0
                z += 0.045 * (j / max(1, nfr))
            enc.stdin.write(overlay_frame(fr, cx, cy, fh, z, fi, gs, cards).tobytes())
        dec.stdout.close(); dec.wait()
    # quadros finais de hold
    ofs_end = int(round(total * FPS))
    for fi in range(ofs_end, N):
        if fi < f0 or fi >= f1: continue
        r = rosto.get(min(subs[-1]['vend'], subs[-1]['b']))
        cx, cy, fh = r if r else (None, None, None)
        enc.stdin.write(overlay_frame(limpar_texto(last, False) if 213.8 <= subs[-1]['vend'] <= 217.7 else last, cx, cy, fh, 1.0 + 0.045 + 0.0, fi, gs, cards).tobytes())
    enc.stdin.close(); enc.wait()
    print('ok', out_tmp)

if __name__ == '__main__': main()
