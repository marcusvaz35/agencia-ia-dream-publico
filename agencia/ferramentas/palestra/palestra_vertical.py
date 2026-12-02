#!/usr/bin/env python3
"""Corte de palestra "só legenda" a partir de gravação VERTICAL do iPhone (plano aberto, palestrante pequeno).

Criado em 21/11/2026 (corte do Wilton, IMG_3336). Reaproveita o preparo e o corte pela onda do
`ferramentas/carro-0830.py` (HDR->SDR com avconvert, transcrição por palavra, trechos medidos na onda) e acrescenta:
  - BLOCOS em qualquer ordem (montagem narrativa: cold open + história), cada um com o seu enquadramento (zoom);
  - reenquadramento que acompanha o rosto (YuNet a 10 fps, suavizado só dentro de cada trecho contínuo);
  - legenda de 1 palavra em Helvetica Bold (padrão das palestras de 17/11) e headline em caixa branca
    (Montserrat 800, texto preto) com posições ajustáveis para a zona segura do CEO (texto entre y 269 e 1248);
  - voz sem efeitos/trilha, emendas com micro-fade (4 ms), volume em 2 passos até −14 LUFS e pico ≤ −1,5 dBTP.

Uso (Python do editor-video, que tem numpy/cv2/PIL):
  1) preparar:  uv run --directory ~/.claude/skills/editor-video python ferramentas/carro-0830.py preparar <bruto.MOV>
  2) escrever o plano (modelo: entregas/.../palestra-wilton-img3336/_CLAUDE/plano-corte.json)
  3) testar 1 quadro por bloco:  ... python ferramentas/palestra/palestra_vertical.py <plano.json> <saida.mp4> --teste
  4) render:                     ... python ferramentas/palestra/palestra_vertical.py <plano.json> <saida.mp4>

Plano (JSON):
  fonte            vídeo SDR bt709 (o -sdr.mp4 do preparo)
  palavras_de      plano.json do preparo (lista "palavras" com i, texto, ini, fim)
  trocar           {"123": "proa"}  correções de grafia (o que foi DITO, nunca palavra nova)
  cortar           ["41", "136-141"]  palavras que saem mesmo estando dentro de um bloco
  blocos           [{"nome": "gancho", "palavras": "43-52", "zoom": 1.85, "a": 14.40, "b": null}, ...]
                   a/b = início/fim forçados (s da fonte) do 1º/último pedaço do bloco (ex.: cortar na oclusão do "t")
  headline, headline_ate_bloco (a headline fica até o fim desse bloco), hl_bottom, hl_size
  leg_y_com_headline, leg_y, leg_size, rosto_y (altura do rosto na tela, 0–1), pad_ini, pad_fim, gap_max
"""
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile
import scipy.signal as sg

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import gfx  # noqa: E402  (headline em caixa branca, padrão 17/11)

_spec = importlib.util.spec_from_file_location('carro0830', ROOT / 'ferramentas' / 'carro-0830.py')
carro = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(carro)

W, H, FPS, SR = 1080, 1920, 30, 48000
SKILL = Path.home() / '.claude' / 'skills' / 'editor-video'
HELV = '/System/Library/Fonts/Helvetica.ttc'  # índice 1 = Bold


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def faixas(lista):
    r = []
    for f in lista:
        a, _, b = str(f).partition('-')
        r.extend(range(int(a), int(b or a) + 1))
    return r


# ------------------------------------------------------------------ montagem (tempos)
def montar(pl):
    pal = json.loads(Path(pl['palavras_de']).read_text())['palavras']
    for k, v in pl.get('trocar', {}).items():
        pal[int(k)]['texto'] = v
    cortar = set(faixas(pl.get('cortar', [])))
    # sala grande com eco: o fim da palavra fica uns 0,2 s "zumbindo" abaixo da fala; onda_mais_db sobe o limiar
    # do silêncio (ex.: +4 dB) para a emenda cair no fim real da voz e não no fim do eco
    sil = carro.silencios_onda(pl['fonte'], mais_db=float(pl.get('onda_mais_db', 0)))
    blocos = []
    for bi, bl in enumerate(pl['blocos']):
        idx = [i for i in faixas([bl['palavras']]) if i not in cortar]
        segs = carro.trechos_onda(pal, idx, sil, pad_ini=pl.get('pad_ini', 0.04), pad_fim=pl.get('pad_fim', 0.06),
                                  gap_max=pl.get('gap_max', 0.12))
        if bl.get('a') is not None:  # pedaços que terminam antes do início forçado saem; as palavras deles ficam na legenda
            a_ = float(bl['a'])
            sobra = [i for s in segs if s[1] <= a_ + 0.02 for i in s[2]]
            segs = [s for s in segs if s[1] > a_ + 0.02]
            segs[0][0] = a_
            segs[0][2] = sobra + segs[0][2]
        if bl.get('b') is not None:
            b_ = float(bl['b'])
            sobra = [i for s in segs if s[0] >= b_ - 0.02 for i in s[2]]
            segs = [s for s in segs if s[0] < b_ - 0.02]
            segs[-1][1] = b_
            segs[-1][2] = segs[-1][2] + sobra
        segs = carro.no_quadro(segs)
        blocos.append(dict(nome=bl.get('nome', f'b{bi}'), zoom=float(bl.get('zoom', 1.5)), segs=segs))
    # linha do tempo de saída
    t, f = 0.0, 0
    palavras, cortes = [], []
    for b in blocos:
        b['f0'] = f
        primeira = True
        for a, e, ids in b['segs']:
            n = round((e - a) * FPS)
            cortes.append(dict(f0=f, f1=f + n, a=a, e=e, bloco=b['nome'], zoom=b['zoom']))
            for i in ids:
                tx = pal[i]['texto']
                if primeira and pl.get('maiuscula_no_bloco', True):  # bloco começa frase (cold open, "mas" que vira "Mas")
                    tx = tx[:1].upper() + tx[1:]
                primeira = False
                palavras.append((i, t + max(0.0, pal[i].get('ini_onda', pal[i]['ini']) - a), tx))
            t += n / FPS
            f += n
        b['f1'] = f
    return pal, blocos, cortes, palavras, f


# ------------------------------------------------------------------ legenda / headline
_cache = {}


def legenda_png(texto, cy, size):
    key = (texto, cy, size)
    if key in _cache:
        return _cache[key]
    f = ImageFont.truetype(HELV, size, index=1)
    while f.getlength(texto) > 790 and size > 56:  # cabe em x 140–940 (portão) e na zona do CEO (65–1015)
        size -= 4
        f = ImageFont.truetype(HELV, size, index=1)
    w = int(f.getlength(texto)) + 60
    h = int(size * 2.0)
    x0 = max(0, W // 2 - w // 2)
    y0 = int(cy - h / 2)
    sombra = Image.new('RGBA', (W, h), (0, 0, 0, 0))
    tx = Image.new('RGBA', (W, h), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).text((W // 2, h // 2 + 4), texto, font=f, fill=(0, 0, 0, 190), anchor='mm')
    ImageDraw.Draw(tx).text((W // 2, h // 2), texto, font=f, fill=(255, 255, 255, 255), anchor='mm')
    sombra = sombra.filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(Image.alpha_composite(sombra, tx))[:, x0:min(W, x0 + w)].copy()
    _cache[key] = (y0, x0, a)
    return _cache[key]


def blend(img, y0, x0, rgba):
    h, w = rgba.shape[:2]
    roi = img[y0:y0 + h, x0:x0 + w]
    a = rgba[..., 3:4].astype(np.float32) * (1 / 255)
    roi[:] = (roi * (1 - a) + rgba[..., 2::-1] * a).astype(np.uint8)
    return img


def headline(texto, maxw, bottom, size):
    """Caixa branca de cantos arredondados, texto preto Montserrat 800 centralizado (mesmo desenho do gfx.headline_layer
    dos cortes de 17/11). "\\n" no texto força a quebra de linha; o corpo diminui até caber na caixa."""
    pad = 40
    while True:
        f = gfx.font(gfx.MONT, size, 800)
        if '\n' in texto:
            linhas = [l.strip() for l in texto.split('\n')]
        else:
            linhas, cur = [], ''
            for w in texto.split():
                t = (cur + ' ' + w).strip()
                if f.getlength(t) <= maxw - 2 * pad:
                    cur = t
                else:
                    linhas.append(cur)
                    cur = w
            linhas.append(cur)
        if len(linhas) <= 3 and max(f.getlength(l) for l in linhas) <= maxw - 2 * pad:
            break
        size -= 2
    lh = int(size * 1.28)
    h = len(linhas) * lh + 2 * 34
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    x0 = (W - maxw) // 2
    y0 = bottom - h
    dr.rounded_rectangle([x0, y0, x0 + maxw, bottom], radius=30, fill=(255, 255, 255, 255))
    y = y0 + 34 + (lh - size) // 2
    for l in linhas:
        dr.text((W // 2, y + size * 0.86), l, font=f, fill=(10, 10, 10, 255), anchor='ms')
        y += lh
    print(f'headline: corpo {size} px')
    return im, (x0, y0, x0 + maxw, bottom), len(linhas)


def eventos_legenda(palavras, total_f, min_s=0.20, max_chars=14):
    """1 palavra por vez (padrão só-legenda). Junta com a próxima: (a) palavra de até 2 letras sem pontuação;
    (b) palavra que ficaria menos de 0,2 s na tela (fala rápida: piscava e não dava para ler), desde que o bloco
    não passe de 14 letras e não atravesse fim de frase."""
    ws = [(t, tx.strip()) for _, t, tx in palavras]
    ev, i = [], 0
    while i < len(ws):
        j = i + 1
        while j < len(ws):
            ult = ws[j - 1][1]
            texto = ' '.join(x for _, x in ws[i:j + 1])
            curta = len(ult.strip(',.?!')) <= 2 and ult[-1] not in ',.?!'
            rapida = ws[j][0] - ws[i][0] < min_s and ult[-1] not in '.?!' and len(texto) <= max_chars
            if curta or rapida:
                j += 1
            else:
                break
        ev.append([ws[i][0], ' '.join(x for _, x in ws[i:j])])
        i = j
    out = []
    for k, (t, tx) in enumerate(ev):
        fa = max(0, int(round((t - 0.03) * FPS)))
        fb = int(round((ev[k + 1][0] - 0.03) * FPS)) if k + 1 < len(ev) else total_f
        out.append((fa, fb, tx))
    return out


# ------------------------------------------------------------------ rosto
def rastrear(cut_mov, total_f, cache):
    if cache.exists() and cache.stat().st_mtime > cut_mov.stat().st_mtime:
        return {int(k): v for k, v in json.loads(cache.read_text()).items()}
    det = cv2.FaceDetectorYN.create(str(SKILL / 'assets/models/face_detection_yunet_2023mar.onnx'), '', (W, H), 0.5, 0.3, 50)
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(cut_mov), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                          stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
    pts = {}
    for f in range(total_f):
        buf = pr.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if f % 3:
            continue
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        _, fs = det.detect(fr)
        if fs is not None and len(fs):
            # o telão ao fundo também tem rosto: fica o rosto mais alto da tela (o palestrante), acima de 40% da altura
            cand = [r for r in fs if (r[1] + r[3] / 2) / H < 0.40] or list(fs)
            r = min(cand, key=lambda r: r[1])
            pts[f] = [float((r[0] + r[2] / 2) / W), float((r[1] + r[3] / 2) / H), float(r[3] / H)]
    pr.kill()
    cache.write_text(json.dumps(pts))
    return pts


def trajeto(pts, cortes, total_f, sigma_s=0.45):
    """Centro do rosto por quadro, suavizado só dentro de cada trecho contínuo (no corte o enquadramento salta)."""
    cx = np.full(total_f, np.nan)
    cy = np.full(total_f, np.nan)
    keys = sorted(pts)
    for c in cortes:
        fs = [k for k in keys if c['f0'] <= k < c['f1']]
        if not fs:  # trecho curto sem detecção: usa a detecção mais próxima
            k = min(keys, key=lambda k: min(abs(k - c['f0']), abs(k - c['f1'])))
            fs = [k]
        t = np.array(fs, float)
        xs = np.array([pts[k][0] for k in fs])
        ys = np.array([pts[k][1] for k in fs])
        # tira detecção fora da curva (salto > 6% da largura em relação à mediana do trecho)
        ok = (abs(xs - np.median(xs)) < 0.12) & (abs(ys - np.median(ys)) < 0.06)
        if ok.any():
            t, xs, ys = t[ok], xs[ok], ys[ok]
        sg_ = sigma_s * FPS
        for f in range(c['f0'], c['f1']):
            w = np.exp(-0.5 * ((t - f) / sg_) ** 2) + 1e-6
            cx[f] = (w * xs).sum() / w.sum()
            cy[f] = (w * ys).sum() / w.sum()
    return cx, cy


def quadro(fr, f, cortes_f, cx, cy, rosto_y):
    c = cortes_f[f]
    z = c['zoom']
    cw, ch = W / z, H / z
    x0 = min(max(cx[f] * W - cw / 2, 0), W - cw)
    y0 = min(max(cy[f] * H - rosto_y * ch, 0), H - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])  # sub-pixel, sem tremer
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


# ------------------------------------------------------------------ áudio
def audio(cut_mov, cortes, work):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(cut_mov), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32).copy()
    fd = int(0.004 * SR)
    for c in cortes[1:]:  # micro-fade em cada emenda (evita estalo)
        j = int(round(c['f0'] / FPS * SR))
        if fd < j < len(v) - fd:
            v[j - fd:j] *= np.linspace(1, 0, fd)
            v[j:j + fd] *= np.linspace(0, 1, fd)
    fi, fo = int(0.010 * SR), int(0.015 * SR)  # começo e fim sem estalo
    v[:fi] *= np.linspace(0, 1, fi)
    v[-fo:] *= np.linspace(1, 0, fo)
    wavfile.write(work / 'voz_crua.wav', SR, v)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(work / 'voz_crua.wav'), '-af',
        'highpass=f=80,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=140:makeup=2', '-ar', str(SR),
        str(work / 'voz_comp.wav')])
    lim = f'alimiter=limit={10 ** (-2.0 / 20):.4f}:attack=5:release=60:level=0'
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(work / 'voz_comp.wav'), '-af',
                          'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    import re
    ganho = -14.0 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', med)[-1])
    for _ in range(5):
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(work / 'voz_comp.wav'), '-af',
                            f'volume={ganho:.2f}dB,{lim},aresample=48000,ebur128=peak=true', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        i1 = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
        if abs(i1 + 14.0) <= 0.1:
            break
        ganho += -14.0 - i1
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(work / 'voz_comp.wav'), '-af', f'volume={ganho:.2f}dB,{lim}',
        '-ar', str(SR), '-ac', '2', str(work / 'mix.wav')])
    return work / 'mix.wav'


# ------------------------------------------------------------------ principal
def main():
    plano_p = Path(sys.argv[1]).resolve()
    saida = Path(sys.argv[2]).resolve()
    teste = '--teste' in sys.argv
    pl = json.loads(plano_p.read_text())
    work = saida.parent / ('_trabalho-' + saida.stem)
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pal, blocos, cortes, palavras, total_f = montar(pl)
    dur = total_f / FPS
    print(f'montagem: {len(blocos)} blocos, {len(cortes)} trechos, {dur:.2f} s')
    mapa = [dict(bloco=c['bloco'], fonte_ini=round(c['a'], 3), fonte_fim=round(c['e'], 3),
                 saida_ini=round(c['f0'] / FPS, 3), zoom=c['zoom']) for c in cortes]
    (work / 'mapa-de-emendas.json').write_text(json.dumps(mapa, ensure_ascii=False, indent=1))
    (work / 'texto-do-corte.txt').write_text(' '.join(tx for _, _, tx in palavras))

    # 1) cada bloco cortado pela onda (mesmo motor do carro-0830: quadro e áudio presos na grade de 1/30 s)
    partes = []
    for k, b in enumerate(blocos):
        arq = work / f'bloco{k:02d}.mov'
        if not arq.exists() or arq.stat().st_mtime < plano_p.stat().st_mtime:
            carro.render_parte(pl['fonte'], b['segs'], str(arq))
        partes.append(arq)
    lista = work / 'blocos.txt'
    lista.write_text(''.join(f"file '{p}'\n" for p in partes))
    cut = work / 'corte-base.mov'
    if not cut.exists() or cut.stat().st_mtime < max(p.stat().st_mtime for p in partes):
        sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lista), '-c', 'copy', str(cut)])
    print(f'corte base pronto ({time.time() - t0:.0f} s)')

    # 2) rosto e enquadramento
    pts = rastrear(cut, total_f, work / 'rosto.json')
    cx, cy = trajeto(pts, cortes, total_f)
    cortes_f = [None] * total_f
    for c in cortes:
        for f in range(c['f0'], c['f1']):
            cortes_f[f] = c
    print(f'rosto: {len(pts)} detecções ({time.time() - t0:.0f} s)')

    # 3) textos
    hl_fim = blocos[pl.get('headline_ate_bloco', 0)]['f1']
    hl_img, hb, nl = headline(pl['headline'], pl.get('hl_largura', 940), pl.get('hl_bottom', 1240), pl.get('hl_size', 52))
    ha = np.asarray(hl_img)
    head = (hb[1], hb[0], ha[hb[1]:hb[3], hb[0]:hb[2]].copy())
    print(f'headline: {nl} linhas, caixa x {hb[0]}–{hb[2]}, y {hb[1]}–{hb[3]}, até {hl_fim / FPS:.2f} s')
    ev = eventos_legenda(palavras, total_f)
    leg_f = {}
    for fa, fb, tx in ev:
        for f in range(fa, min(fb, total_f)):
            leg_f[f] = tx
    ly_hl, ly = pl.get('leg_y_com_headline', 905), pl.get('leg_y', 1150)
    lsz = pl.get('leg_size', 96)

    def compor(fr, f):
        img = quadro(fr, f, cortes_f, cx, cy, pl.get('rosto_y', 0.27))
        if f in leg_f:
            blend(img, *legenda_png(leg_f[f], ly_hl if f < hl_fim else ly, lsz))
        if f < hl_fim:
            blend(img, *head)
        return img

    if teste:  # 1 quadro no meio de cada bloco + o 1º quadro (validar posição antes de renderizar tudo)
        alvo = sorted({0, hl_fim - 5} | {(b['f0'] + b['f1']) // 2 for b in blocos})
        pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(cut), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                              stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
        for f in range(max(alvo) + 1):
            buf = pr.stdout.read(W * H * 3)
            if f in alvo:
                img = compor(np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(), f)
                cv2.rectangle(img, (65, 269), (1015, 1248), (0, 255, 255), 2)  # zona segura do CEO (só no teste)
                cv2.imwrite(str(work / f'teste-{f:05d}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
        pr.kill()
        print('teste:', work)
        return

    # 4) render final (libx264, bt709)
    mix = audio(cut, cortes, work)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(cut), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=W * H * 3 * 2)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-i', str(mix), '-map', '0:v', '-map', '1:a',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            # 21/11: sem o bsf o x264 gravava trc/primárias 'unknown' (quadros crus sem etiqueta)
                            '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
                            '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart',
                            str(saida)], stdin=subprocess.PIPE)
    for f in range(total_f):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        enc.stdin.write(compor(np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(), f).tobytes())
    dec.kill()
    enc.stdin.close()
    enc.wait()
    print(f'final: {saida} ({dur:.2f} s) · total {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
