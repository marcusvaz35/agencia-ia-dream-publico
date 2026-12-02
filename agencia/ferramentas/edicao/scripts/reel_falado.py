#!/usr/bin/env python3
"""Reel falado vertical no padrão da Agência (21/11/2026, 1º uso: Eduardo · EUA/Sysco).

Para vídeo gravado em pé (1080x1920) com a voz de quem filma: corte pela ONDA (funções do carro-0830.py), blocos em
qualquer ordem (cold open), câmera viva (zoom/punch por palavra, com centro), headline em caixa branca centralizada
(texto preto negrito) nos primeiros segundos, legenda de 1 palavra (branca com sombra) acima dela, rótulos de capítulo
("1 LOGÍSTICA") que entram na palavra, efeitos sonoros com o pico no quadro do movimento, volume −14 LUFS (2 passos +
limitador) e versão leve 720x1280.

uso (sempre com o Python da skill editor-video):
  uv run --directory ~/.claude/skills/editor-video python reel_falado.py corte  <plano.json>            # trechos + tempos
  uv run --directory ~/.claude/skills/editor-video python reel_falado.py render <plano.json> <saida.mp4> [--ini S --fim S] [--sem-texto]

plano.json: fonte, palavras [{i,texto,ini,fim}], blocos [{nome,de,ate}], cortar ["i-j"], headline, headline_seg,
hl_y/hl_base, leg_y_depois, rot_y, segura_fim, ambiente_fim [a,b], onda_mais_db, passa_alta (Hz), pausa_min,
pad_ini, pad_fim, nao_dividir [[a,b]], inicio/fim {i: s}, legenda_esconder [i], tempos_saida,
camera [{de, z:[z0,z1], c:[cx,cy] ou [cx0,cy0,cx1,cy1], rampa}], rotulos [{num, texto, num_em, texto_em, ate}],
sfx [{em, arquivo, ganho_db, antecipa}]. "de"/"em"/"num_em"/"texto_em"/"ate" = índice da palavra.
"""
import importlib.util
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AGENCIA = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location('carro0830', AGENCIA / 'ferramentas' / 'carro-0830.py')
carro = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(carro)

W, H, FPS = 1080, 1920, 30
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'   # 0 Bold · 8 Heavy
AMARELO = (255, 204, 0)
ESCURO = (26, 19, 13)


def fonte(tam, idx=0):
    return ImageFont.truetype(AVENIR, tam, index=idx)


def faixas(lista):
    r = set()
    for f in lista:
        a, _, b = str(f).partition('-')
        r.update(range(int(a), int(b or a) + 1))
    return r


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_back(x, s=1.6):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + x * x * ((s + 1) * x + s)


# ---------------------------------------------------------------- corte
def montar_corte(pl):
    pal = pl['palavras']
    cortar = faixas(pl.get('cortar', []))
    sil = carro.silencios_onda(pl['fonte'], mais_db=float(pl.get('onda_mais_db', 0)))
    # trechos da fonte que não podem ser divididos (ex.: o "s" baixinho no meio de "Sysco")
    for a, b in pl.get('nao_dividir', []):  # tira só a parte do silêncio que cai dentro do trecho protegido
        novo = []
        for s0, s1 in sil:
            if s0 < b and s1 > a:
                novo += [x for x in ((s0, min(s1, a)), (max(s0, b), s1)) if x[1] - x[0] > 0.01]
            else:
                novo.append((s0, s1))
        sil = novo
    segs, o, tw = [], 0, {}
    for b in pl['blocos']:
        idx = [i for i in range(b['de'], b['ate'] + 1) if i not in cortar]
        # pausa_min: só pausas desse tamanho ou maiores saem (v04: vlog calmo); pad_*: o que fica de cada lado da emenda
        brutos = carro.trechos_onda(pal, idx, sil, pad_ini=float(pl.get('pad_ini', 0.05)),
                                    pad_fim=float(pl.get('pad_fim', 0.07)), gap_max=float(pl.get('pausa_min', 0.14)))
        # ajustes conferidos na onda: começo/fim forçado do trecho que abre/fecha numa palavra (ataque baixinho, cauda)
        for x in brutos:
            if x[2] and str(x[2][0]) in pl.get('inicio', {}):
                x[0] = float(pl['inicio'][str(x[2][0])])
                pal[x[2][0]]['ini_onda'] = x[0] + 0.02
            if x[2] and str(x[2][-1]) in pl.get('fim', {}):
                x[1] = float(pl['fim'][str(x[2][-1])])
        for a, bb, ids in carro.no_quadro(brutos):
            i0, i1 = round(a * FPS), round(bb * FPS)
            s = dict(bloco=b['nome'], a=i0 / FPS, b=i1 / FPS, i0=i0, n=i1 - i0, o0=o, ids=ids)
            # tempo de saída de cada palavra (pelo começo medido na onda) — calculado já aqui: o trechos_onda do
            # bloco seguinte recalcula o 'ini_onda' de todas as palavras
            for i in ids:
                tw[i] = s['o0'] / FPS + max(0.0, pal[i].get('ini_onda', pal[i]['ini']) - s['a'])
            segs.append(s)
            o += i1 - i0
    fala_fim = o / FPS
    total = fala_fim + float(pl.get('segura_fim', 0))
    # tempos medidos no áudio do corte (transcrição do corte + palavras_na_onda.py), quando existirem
    med = pl.get('tempos_saida')
    if med and Path(med).is_file():
        novo = alinhar(pal, [i for s in segs for i in s['ids']], tw, json.loads(Path(med).read_text()))
        for s in segs:  # a 1ª palavra do trecho fica no tempo do corte (medido na onda); as outras, dentro do trecho
            a0, a1 = s['o0'] / FPS, (s['o0'] + s['n']) / FPS
            for k, i in enumerate(s['ids']):
                if k and i in novo and abs(novo[i] - tw[i]) < 0.35:
                    tw[i] = min(max(novo[i], tw[s['ids'][k - 1]] + 0.08), a1 - 0.06)
    return segs, tw, fala_fim, total


def _n(t):
    import unicodedata
    t = unicodedata.normalize('NFD', t.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))


def alinhar(pal, ordem, tw, medidos):
    """Casa as palavras do plano com as do áudio do corte (difflib) e devolve {i: início medido}. Só aceita o tempo
    medido quando ele fica a menos de 0,7 s do calculado (senão é casamento errado)."""
    import difflib
    if isinstance(medidos, dict):  # saída do palavras_na_onda.py
        medidos = medidos['palavras']
    a = [_n(pal[i]['texto']) for i in ordem]
    b = [_n(m['text']) for m in medidos]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = {}
    for i0, j0, n in sm.get_matching_blocks():
        for d in range(n):
            i, m = ordem[i0 + d], medidos[j0 + d]
            c = [tw[i]] + [float(m[k]) for k in ('whisper', 'start') if m.get(k) is not None]
            t = sorted(c)[len(c) // 2] if len(c) >= 3 else sum(c) / len(c)  # mediana: calculado, Whisper, onda
            if abs(t - tw[i]) < 0.7:
                out[i] = t
    # nunca fora de ordem
    ult = -1.0
    for i in ordem:
        if i in out:
            out[i] = max(out[i], ult + 0.04)
            ult = out[i]
        elif i in tw:
            ult = max(ult, tw[i])
    return out


def primeira_do_trecho(segs, i):
    return next((s for s in segs if s['ids'] and s['ids'][0] == i), None)


def t_palavra(segs, tw, i, no_corte=True):
    """Tempo de saída da palavra; se ela abre um trecho, o tempo do corte (a mudança cai na emenda)."""
    s = primeira_do_trecho(segs, i) if no_corte else None
    return s['o0'] / FPS if s else tw[i]


# ---------------------------------------------------------------- textos (PIL)
_cache = {}


def img_headline(texto, tam=64, larg_max=760):
    k = ('hl', texto, tam)
    if k in _cache:
        return _cache[k]
    f = fonte(tam)
    linhas, atual = [], ''
    for w in texto.split():
        t = (atual + ' ' + w).strip()
        if f.getlength(t) <= larg_max:
            atual = t
        else:
            linhas.append(atual)
            atual = w
    linhas.append(atual)
    passo, padx, pady = int(tam * 1.25), 34, 18
    larg = int(max(f.getlength(ln) for ln in linhas) + 2 * padx)
    alt = passo * len(linhas) + 2 * pady
    im = Image.new('RGBA', (larg, alt), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, larg - 1, alt - 1], radius=24, fill='white')
    y = pady
    for ln in linhas:
        bb = f.getbbox(ln)
        d.text(((larg - f.getlength(ln)) / 2, y + (passo - (bb[3] + bb[1])) / 2), ln, font=f, fill='black')
        y += passo
    _cache[k] = im
    return im


def img_legenda(palavra, tam=78):
    k = ('lg', palavra, tam)
    if k in _cache:
        return _cache[k]
    f = fonte(tam)
    while f.getlength(palavra) > 760 and tam > 50:
        tam -= 4
        f = fonte(tam)
    lw = int(f.getlength(palavra))
    im = Image.new('RGBA', (lw + 40, int(tam * 1.6)), (0, 0, 0, 0))
    x, y = 20, int(tam * 0.18)
    sombra = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).text((x + 2, y + 4), palavra, font=f, fill=(0, 0, 0, 230), stroke_width=4,
                                stroke_fill=(0, 0, 0, 230))
    im = Image.alpha_composite(im, sombra.filter(ImageFilter.GaussianBlur(5)))
    # contorno fino escuro: a legenda branca continua legível sobre céu, carro branco e calçada (gravação externa)
    ImageDraw.Draw(im).text((x, y), palavra, font=f, fill='white', stroke_width=3, stroke_fill=(0, 0, 0, 150))
    _cache[k] = im
    return im


def img_rotulo(num, texto, abre=1.0, escala=1.0):
    """Pílula escura com o número em círculo amarelo; 'abre' 0→1 revela o texto (a pílula cresce do círculo)."""
    k = ('rt', num, texto, round(abre, 3), round(escala, 3))
    if k in _cache:
        return _cache[k]
    alt, circ, pad = 112, 88, 12
    fn, ft = fonte(58, 8), fonte(52, 0)
    tw = ft.getlength(texto)
    larg_cheia = int(pad + circ + 24 + tw + 42)
    larg = int(alt + (larg_cheia - alt) * ease_out(abre))
    im = Image.new('RGBA', (larg_cheia + 24, alt + 24), (0, 0, 0, 0))
    ox = (larg_cheia - larg) // 2 + 12
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([ox, 18, ox + larg, 18 + alt], radius=alt // 2, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    corpo = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(corpo)
    d.rounded_rectangle([ox, 12, ox + larg, 12 + alt], radius=alt // 2, fill=ESCURO + (232,),
                        outline=(255, 255, 255, 46), width=2)
    cx0 = ox + pad
    if abre > 0.02:
        tx = cx0 + circ + 24
        texto_lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        bb = ft.getbbox(texto)
        ImageDraw.Draw(texto_lay).text((tx, 12 + (alt - (bb[3] + bb[1])) / 2), texto, font=ft,
                                       fill=(255, 255, 255, int(255 * ease_out((abre - 0.25) / 0.75))))
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([ox, 12, ox + larg - 18, 12 + alt], radius=alt // 2, fill=255)
        corpo.paste(texto_lay, (0, 0), Image.composite(texto_lay, Image.new('RGBA', im.size, (0, 0, 0, 0)), mask))
        d = ImageDraw.Draw(corpo)
    d.ellipse([cx0, 12 + (alt - circ) / 2, cx0 + circ, 12 + (alt + circ) / 2], fill=AMARELO + (255,))
    bb = fn.getbbox(num)
    d.text((cx0 + (circ - fn.getlength(num)) / 2, 12 + (alt - (bb[3] + bb[1])) / 2 - 1), num, font=fn, fill=ESCURO)
    im = Image.alpha_composite(im, corpo)
    if escala != 1.0:
        im = im.resize((max(1, int(im.width * escala)), max(1, int(im.height * escala))), Image.LANCZOS)
    _cache[k] = im
    return im


def blend(canvas, im, x, y, alpha=1.0):
    a = np.asarray(im)
    h, w = a.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    sx, sy = max(0, -x0), max(0, -y0)
    x1, y1 = min(W, x0 + w), min(H, y0 + h)
    if x1 <= x0 + sx or y1 <= y0 + sy or alpha <= 0:
        return
    a = a[sy:y1 - y0, sx:x1 - x0]
    al = (a[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    rgb = a[:, :, 2::-1].astype(np.float32)
    roi = canvas[y0 + sy:y1, x0 + sx:x1].astype(np.float32)
    canvas[y0 + sy:y1, x0 + sx:x1] = (rgb * al + roi * (1 - al) + 0.5).astype(np.uint8)


# ---------------------------------------------------------------- plano de tela
def plano_tela(pl, segs, tw, fala_fim, total):
    pal = pl['palavras']
    ordem = [i for s in segs for i in s['ids']]
    leg = []
    for k, i in enumerate(ordem):
        t0 = tw[i]
        t1 = tw[ordem[k + 1]] if k + 1 < len(ordem) else fala_fim
        txt = re.sub(r'[.,;:!…]+$', '', pal[i]['texto']).strip()
        if i in set(pl.get('legenda_esconder', [])):  # fica no áudio, não vai para a tela (ex.: nome incerto)
            txt = ''
        leg.append((t0, t1, txt))
    cam = []
    for c in sorted(pl.get('camera', []), key=lambda c: t_palavra(segs, tw, c['de'])):
        cam.append(dict(c, t0=t_palavra(segs, tw, c['de'])))
    for k, c in enumerate(cam):
        c['t1'] = cam[k + 1]['t0'] if k + 1 < len(cam) else total
    rot = []
    for r in pl.get('rotulos', []):
        t_num = t_palavra(segs, tw, r['num_em'], no_corte=False) - 0.05
        t_txt = t_palavra(segs, tw, r['texto_em'], no_corte=False) - 0.05
        s_ate = next(s for s in segs if r['ate'] in s['ids'])
        t_fim = (s_ate['o0'] + s_ate['n']) / FPS
        rot.append(dict(r, t_num=t_num, t_txt=max(t_txt, t_num + 0.3), t_fim=t_fim))
    return leg, cam, rot


def zoom_em(cam, t):
    for c in cam:
        if c['t0'] <= t < c['t1']:
            z0, z1 = c['z']
            rampa = c.get('rampa') or (c['t1'] - c['t0'])
            x = (t - c['t0']) / max(rampa, 1e-3)
            e = ease_out(x) if c.get('rampa') else ease_in_out(x)
            z = z0 + (z1 - z0) * e
            cc = c.get('c', [540, 960])
            if len(cc) == 4:
                xx = ease_in_out((t - c['t0']) / max(c['t1'] - c['t0'], 1e-3))
                cx, cy = cc[0] + (cc[2] - cc[0]) * xx, cc[1] + (cc[3] - cc[1]) * xx
            else:
                cx, cy = cc
            return z, cx, cy
    return 1.0, 540, 960


def aplicar_zoom(fr, z, cx, cy):
    if z <= 1.001:
        return fr.copy()
    wc, hc = W / z, H / z
    x0 = min(max(cx - wc / 2, 0), W - wc)
    y0 = min(max(cy - hc / 2, 0), H - hc)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def compor(fr, t, pl, leg, cam, rot, total, sem_texto=False, so_texto=False):
    if so_texto:  # só os textos da edição sobre fundo cinza: o portão lê só o que é nosso (a gravação tem letreiros)
        fr = np.full((H, W, 3), 96, np.uint8)
    z, cx, cy = zoom_em(cam, t)
    out = aplicar_zoom(fr, z, cx, cy)
    if sem_texto:
        return out
    hl_seg = float(pl.get('headline_seg', 5.0))
    if pl.get('headline') and t < hl_seg:
        im = img_headline(pl['headline'])
        hl_y = int(pl['hl_base'] - im.height) if 'hl_base' in pl else int(pl.get('hl_y', 1050))
        al = min(1.0, (hl_seg - t) / 0.2)
        blend(out, im, (W - im.width) / 2, hl_y, al)
        leg_y = hl_y - 72
    else:
        leg_y = int(pl.get('leg_y_depois', 1150))
    for t0, t1, txt in leg:
        if t0 - 0.01 <= t < t1 and txt:
            im = img_legenda(txt)
            blend(out, im, (W - im.width) / 2, leg_y - im.height / 2)
            break
    for r in rot:
        if r['t_num'] <= t < r['t_fim']:
            lt = t - r['t_num']
            esc = 0.6 + 0.4 * ease_back(lt / 0.28)
            abre = ease_out((t - r['t_txt']) / 0.32) if t >= r['t_txt'] else 0.0
            al = min(1.0, lt / 0.12) * min(1.0, (r['t_fim'] - t) / 0.2)
            im = img_rotulo(r['num'], r['texto'], round(abre, 2), round(min(esc, 1.06), 3))
            blend(out, im, (W - im.width) / 2, int(pl.get('rot_y', 300)) - 12 - (im.height - 136) / 2, al)
    return out


# ---------------------------------------------------------------- áudio
def pico_s(arquivo):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arquivo, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'],
                       capture_output=True, check=True)
    x = np.abs(np.frombuffer(r.stdout, np.float32))
    env = np.convolve(x, np.ones(480) / 480, mode='same')
    return float(np.argmax(env)) / 48000


def montar_audio(pl, segs, tw, total, saida_wav):
    src = pl['fonte']
    fl, rot = [], []
    for k, s in enumerate(segs):
        d = s['n'] / FPS
        fl.append(f"[0:a]atrim=start={s['a']:.6f}:end={s['a'] + d:.6f},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.015):.4f}:d=0.015[v{k}]")
        rot.append(f'[v{k}]')
    hold = total - sum(s['n'] for s in segs) / FPS
    if hold > 0.01:
        a, b = pl.get('ambiente_fim', [0, hold])
        fl.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,aloop=loop=-1:size=2e6,atrim=end={hold:.4f},"
                  f"afade=t=in:d=0.03,afade=t=out:st={max(0, hold - 0.35):.3f}:d=0.35[vh]")
        rot.append('[vh]')
    hp = int(pl.get('passa_alta', 70))
    fl.append(''.join(rot) + f'concat=n={len(rot)}:v=0:a=1,aresample=48000,highpass=f={hp}[voz]')
    entradas = ['-i', src]
    mix = ['[voz]']
    for j, s in enumerate(pl.get('sfx', [])):
        t = t_palavra(segs, tw, s['em'], no_corte=s.get('no_corte', True)) - float(s.get('antecipa', 0))
        pk = pico_s(s['arquivo'])
        atraso = t - pk
        corte = max(0.0, -atraso)
        entradas += ['-i', s['arquivo']]
        fl.append(f"[{j + 1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={corte:.4f},asetpts=PTS-STARTPTS,"
                  f"volume={float(s.get('ganho_db', 0)):.1f}dB,adelay={int(max(0, atraso) * 1000)}:all=1[s{j}]")
        mix.append(f'[s{j}]')
        s['_t'] = round(t, 3)
    fl.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,atrim=end={total:.4f}[mix]')
    bruto = saida_wav.with_name(saida_wav.stem + '-bruto.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(fl), '-map', '[mix]',
                    '-ac', '2', '-ar', '48000', '-c:a', 'pcm_s24le', str(bruto)], check=True)
    # volume em 2 passos (igual ao carro-0830): ganho até −14 LUFS + limitador −1,8 dBFS (pico real ≤ −1 dBTP)
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(bruto), '-af', 'ebur128', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    ganho = -14.0 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', med)[-1])
    lim = f'alimiter=limit={10 ** (-1.8 / 20):.4f}:attack=5:release=60:level=0'
    for _ in range(5):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(bruto), '-af',
                            f'volume={ganho:.2f}dB,{lim},aresample=48000,ebur128=peak=true', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        i1 = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
        if abs(i1 + 14.0) <= 0.12:
            break
        ganho += -14.0 - i1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(bruto), '-af', f'volume={ganho:.2f}dB,{lim},aresample=48000',
                    '-c:a', 'pcm_s24le', str(saida_wav)], check=True)
    return [dict(em=s['em'], t=s['_t'], arquivo=Path(s['arquivo']).name, ganho_db=s.get('ganho_db', 0))
            for s in pl.get('sfx', [])]


# ---------------------------------------------------------------- vídeo
def ler_quadros(src, i0, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{(i0 - 0.25) / FPS:.5f}', '-i', src, '-frames:v', str(n),
                          '-vf', 'scale=in_color_matrix=bt709:in_range=tv,format=bgr24', '-f', 'rawvideo', '-'],
                         stdout=subprocess.PIPE)
    tam = W * H * 3
    ult = None
    for _ in range(n):
        raw = p.stdout.read(tam)
        if len(raw) == tam:
            ult = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        yield ult
    p.stdout.close()
    p.wait()


def render(pl, saida, ini=0.0, fim=1e9, sem_texto=False, so_texto=False):
    segs, tw, fala_fim, total = montar_corte(pl)
    leg, cam, rot = plano_tela(pl, segs, tw, fala_fim, total)
    saida = Path(saida)
    wav = saida.with_name(saida.stem + '-audio.wav')
    sons = montar_audio(pl, segs, tw, total, wav)
    nb = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=nb_frames',
                             '-of', 'csv=p=0', pl['fonte']], capture_output=True, text=True).stdout.strip())
    N = int(round(total * FPS))
    f0, f1 = int(ini * FPS), min(N, int(math.ceil(fim * FPS)))
    lista = [(s['i0'], s['n'], s['o0']) for s in segs]
    resto = N - sum(s['n'] for s in segs)
    if resto > 0:  # segura o fim: a imagem continua (sem a fala seguinte, que fica de fora no áudio)
        ult = segs[-1]
        lista.append((min(ult['i0'] + ult['n'], nb - resto), resto, ult['o0'] + ult['n']))
    enc = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
         '-ss', f'{f0 / FPS:.4f}', '-t', f'{(f1 - f0) / FPS:.4f}', '-i', str(wav),
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,'
                'setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-profile:v', 'high', '-r', str(FPS),
         '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', str(saida)], stdin=subprocess.PIPE)
    for i0, n, o0 in lista:
        if o0 + n <= f0 or o0 >= f1:
            continue
        for j, fr in enumerate(ler_quadros(pl['fonte'], i0, n)):
            fi = o0 + j
            if f0 <= fi < f1:
                enc.stdin.write(compor(fr, fi / FPS, pl, leg, cam, rot, total, sem_texto, so_texto).tobytes())
    enc.stdin.close()
    enc.wait()
    info = dict(duracao=round(total, 3), fala_fim=round(fala_fim, 3), trechos=len(segs), sons=sons,
                legenda=[(round(a, 3), round(b, 3), t) for a, b, t in leg],
                camera=[dict(de=c['de'], t0=round(c['t0'], 3), t1=round(c['t1'], 3), z=c['z']) for c in cam],
                rotulos=[dict(num=r['num'], texto=r['texto'], t_num=round(r['t_num'], 3), t_txt=round(r['t_txt'], 3),
                              t_fim=round(r['t_fim'], 3)) for r in rot],
                mapa=[dict(bloco=s['bloco'], fonte=[round(s['a'], 3), round(s['a'] + s['n'] / FPS, 3)],
                           saida=round(s['o0'] / FPS, 3), texto=' '.join(pl['palavras'][i]['texto'] for i in s['ids']))
                      for s in segs])
    saida.with_name(saida.stem + '-mapa.json').write_text(json.dumps(info, ensure_ascii=False, indent=1))
    print(f'ok {saida} · {total:.2f} s · {len(segs)} trechos · {len(sons)} sons')
    return info


def corte(pl, saida=None):
    segs, tw, fala_fim, total = montar_corte(pl)
    pal = pl['palavras']
    for s in segs:
        txt = ' '.join(f"{pal[i]['texto']}@{tw[i]:.2f}" for i in s['ids'])
        print(f"{s['bloco']:<10} src {s['a']:6.2f}-{s['a'] + s['n'] / FPS:6.2f} → out {s['o0'] / FPS:6.2f} | {txt}")
    print(f'fala {fala_fim:.2f} s · total {total:.2f} s · {len(segs)} trechos')
    if saida:
        fl, rot = [], []
        for k, s in enumerate(segs):
            d = s['n'] / FPS
            fl.append(f"[0:a]atrim=start={s['a']:.6f}:end={s['a'] + d:.6f},asetpts=PTS-STARTPTS,"
                      f"afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.015):.4f}:d=0.015[v{k}]")
            rot.append(f'[v{k}]')
        fl.append(''.join(rot) + f'concat=n={len(rot)}:v=0:a=1[voz]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pl['fonte'], '-filter_complex', ';'.join(fl), '-map', '[voz]',
                        '-ar', '48000', '-ac', '1', str(saida)], check=True)
        print('voz do corte:', saida)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('modo', choices=['corte', 'render'])
    ap.add_argument('plano')
    ap.add_argument('saida', nargs='?')
    ap.add_argument('--ini', type=float, default=0.0)
    ap.add_argument('--fim', type=float, default=1e9)
    ap.add_argument('--sem-texto', action='store_true')
    ap.add_argument('--so-texto', action='store_true', help='só os textos da edição sobre cinza (conferir a zona)')
    A = ap.parse_args()
    PL = json.loads(Path(A.plano).read_text())
    if A.modo == 'corte':
        corte(PL, A.saida)
    else:
        render(PL, A.saida, A.ini, A.fim, A.sem_texto, A.so_texto)
