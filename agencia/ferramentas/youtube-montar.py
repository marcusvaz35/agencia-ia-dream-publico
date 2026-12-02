"""Montagem de vídeo falado para YouTube (16:9) a partir de um corte do EDIT IA PRO — Agência IA Dream.

Entrada: o corte pela onda já renderizado (<EDIT>/cut.mp4 + cut_timeline.json, feito com render_cut.py) e um
plano em JSON. Saída: o vídeo final 1920x1080/30 fps bt709 com:
  - "jump cuts" disfarçados: zoom PARADO por plano, alternando 1,0 e 1,15 nas emendas (nunca movimento contínuo,
    nunca câmera indo de um lado para o outro; CEO 20/11/2026), enquadrado pelo rosto (face_layout.json);
  - textos de destaque (caixa branca com texto preto, ou texto grande branco com palavra em destaque), entrando
    na palavra, revelação palavra a palavra opcional, posição que foge do rosto;
  - voz com limpeza de ruído opcional (denoise.py do EDIT IA PRO), efeitos sonoros sutis, −14 LUFS / pico ≤ −1 dBTP.

Uso:
  uv run --directory ~/.claude/skills/editor-video python "<este arquivo>" "<plano.json>" [--so-textos] [--amostra A B]

Plano (campos):
  {"edit": "<EDIT>", "saida": "<final.mp4>",
   "zoom": {"niveis": [1.0, 1.15], "segura_min": 2.0, "olhos_y": 0.40,
            "forcar": [{"de": 0, "ate": 3.7, "zoom": 1.2}]},
   "voz": {"denoise": "off|leve|forte"},
   "textos": [{"de": 1.2, "ate": 3.6, "linhas": ["EU SENTI QUE DEUS", "FALOU COMIGO"], "estilo": "grande|caixa",
               "destaque": ["DEUS"], "pos": "auto|baixo|esq|dir|topo-esq|topo-dir",
               "revelar": [[1.2, "EU"], [1.4, "SENTI"], ...]}],
   "sfx": [{"t": 1.2, "arq": "<wav>", "db": -20}],
   "segura_fim": 0.3}
"""
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, SR = 1920, 1080, 30, 48000
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'   # 8 = Heavy, 0 = Bold
SKILL = Path.home() / '.claude' / 'skills' / 'editor-video' / 'helpers'
AMARELO = (255, 205, 60, 255)
ENTRA, SAI = 6, 4            # quadros da animação de entrada e saída dos textos


def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise SystemExit(f'ERRO ffmpeg: {" ".join(map(str, cmd))[:300]}\n{r.stderr[-1500:]}')
    return r


def fonte(tam, idx=8):
    return ImageFont.truetype(AVENIR, tam, index=idx)


# ---------------------------------------------------------------- planos (zoom parado por emenda)
def planos(tl, cfg, rosto):
    segs = tl['segments']
    niveis = cfg.get('niveis', [1.0, 1.15])
    segura = cfg.get('segura_min', 2.0)
    forcar = cfg.get('forcar', [])

    def forcado(a, b):
        for f in forcar:
            if a >= f['de'] - 0.02 and b <= f['ate'] + 0.02:
                return f['zoom']
        return None

    out, nivel, ultima, z_ant = [], 0, -99.0, None
    for k, s in enumerate(segs):
        a, b = s['out_start_frame'], s['out_end_frame']
        t = a / FPS
        zf = forcado(a / FPS, b / FPS)
        if zf is not None:
            z = zf
        else:
            if z_ant is not None and out and out[-1]['forcado']:
                nivel = 0 if z_ant > 1.001 else 1          # saindo do trecho forçado: troca de enquadramento
            elif k and t - ultima >= segura:
                nivel = 1 - nivel
            z = niveis[nivel]
        if z != z_ant:
            ultima = t
        if out and out[-1]['zoom'] == z and out[-1]['forcado'] == (zf is not None):
            out[-1]['f1'] = b
            out[-1]['segs'].append(s['id'])
        else:
            out.append({'f0': a, 'f1': b, 'zoom': z, 'segs': [s['id']], 'forcado': zf is not None})
        z_ant = z
    # rosto de cada plano (mediana ponderada dos trechos)
    por_id = {s['id']: s for s in rosto.get('segments', [])} if rosto else {}
    for p in out:
        cx, ey, peso = [], [], []
        for sid in p['segs']:
            r = por_id.get(sid) or {}
            f = r.get('face')
            if f:
                cx.append((f['x0'] + f['x1']) / 2)
                ey.append(f.get('eyes_y', f['y0'] + 0.4 * (f['y1'] - f['y0'])))
                peso.append(1)
        p['cx'] = sorted(cx)[len(cx) // 2] if cx else 0.5
        p['ey'] = sorted(ey)[len(ey) // 2] if ey else 0.38
        zonas = [por_id.get(sid, {}).get('zone') for sid in p['segs']]
        zonas = [z for z in zonas if z]
        p['zona'] = ({'x0': min(z['x0'] for z in zonas), 'y0': min(z['y0'] for z in zonas),
                      'x1': max(z['x1'] for z in zonas), 'y1': max(z['y1'] for z in zonas)} if zonas else None)
    return out


def recorte(p, olhos_y):
    z = p['zoom']
    if z <= 1.001:
        return None
    w = int(round(W / z / 2) * 2)
    h = int(round(H / z / 2) * 2)
    x0 = min(max(0, p['cx'] * W - w / 2), W - w)
    y0 = min(max(0, p['ey'] * H - olhos_y * h), H - h)
    return w, h, int(x0), int(y0)


def zona_saida(p, olhos_y):
    """Zona do rosto (frações) no quadro de saída, depois do zoom."""
    zn = p['zona']
    if not zn:
        return None
    c = recorte(p, olhos_y)
    if not c:
        return zn
    w, h, x0, y0 = c
    f = lambda x, y: ((x * W - x0) / w, (y * H - y0) / h)  # noqa: E731
    a = f(zn['x0'], zn['y0'])
    b = f(zn['x1'], zn['y1'])
    return {'x0': a[0], 'y0': a[1], 'x1': b[0], 'y1': b[1]}


def render_planos(cut, pls, olhos_y, pasta):
    pasta.mkdir(exist_ok=True)
    for f in pasta.glob('p*.mp4'):
        f.unlink()
    lista = []
    for k, p in enumerate(pls):
        n = p['f1'] - p['f0']
        c = recorte(p, olhos_y)
        vf = (f'crop={c[0]}:{c[1]}:{c[2]}:{c[3]},scale={W}:{H}:flags=lanczos,' if c else '') + 'setsar=1,format=yuv420p'
        arq = pasta / f'p{k:03d}.mp4'
        sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, p["f0"] / FPS - 0.005):.4f}', '-i', str(cut), '-frames:v', str(n),
            '-vf', vf, '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-an',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', str(arq)])
        lista.append(arq)
    txt = pasta / 'planos.txt'
    txt.write_text(''.join(f"file '{a}'\n" for a in lista))
    saida = pasta / 'video_zoom.mp4'
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(txt), '-c', 'copy', str(saida)])
    return saida


# ---------------------------------------------------------------- textos
def medir_linhas(linhas, estilo):
    tam = 92 if estilo == 'grande' else 62
    f = fonte(tam)
    larg = max(f.getlength(ln) for ln in linhas)
    if estilo == 'grande' and larg > 1500:
        tam = int(tam * 1500 / larg)
        f = fonte(tam)
    elif estilo == 'caixa' and larg > 760:
        tam = int(tam * 760 / larg)
        f = fonte(tam)
    return f, tam


def caixa_texto(t, revelado=None, alfa_palavra=None):
    """Imagem RGBA só do bloco de texto (sem posição). revelado: quantas palavras já apareceram (None = todas)."""
    estilo, linhas = t['estilo'], t['linhas']
    f, tam = medir_linhas(linhas, estilo)
    passo = int(tam * 1.18)
    destaque = {d.strip('.,!?…"“”').upper() for d in t.get('destaque', [])}
    larg = int(max(f.getlength(ln) for ln in linhas))
    padx, pady = (34, 18) if estilo == 'caixa' else (24, 16)
    bw, bh = larg + 2 * padx, passo * len(linhas) + 2 * pady
    img = Image.new('RGBA', (bw + 40, bh + 40), (0, 0, 0, 0))
    ox, oy = 20, 20
    if estilo == 'caixa':
        sombra = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle([ox, oy + 6, ox + bw, oy + bh + 6], radius=22, fill=(0, 0, 0, 90))
        img = Image.alpha_composite(img, sombra.filter(ImageFilter.GaussianBlur(10)))
        ImageDraw.Draw(img).rounded_rectangle([ox, oy, ox + bw, oy + bh], radius=22, fill=(255, 255, 255, 255))
    camada = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    k = 0
    y = oy + pady
    for ln in linhas:
        x = ox + (bw - f.getlength(ln)) / 2
        topo = f.getbbox(ln)
        yy = y + (passo - (topo[3] + topo[1])) / 2
        for pal in ln.split(' '):
            vis = 255
            if revelado is not None:
                if k >= revelado:
                    vis = 0
                elif k == revelado - 1 and alfa_palavra is not None:
                    vis = int(255 * alfa_palavra)
            limpa = pal.strip('.,!?…"“”').upper()
            if estilo == 'caixa':
                cor = (0, 0, 0, vis)
            else:
                cor = (AMARELO[:3] + (vis,)) if limpa in destaque else (255, 255, 255, vis)
            if vis:
                d.text((x, yy), pal, font=f, fill=cor)
            x += f.getlength(pal + ' ')
            k += 1
        y += passo
    if estilo == 'grande':
        # contorno escuro suave + sombra para ler sobre qualquer fundo
        a = camada.split()[3]
        borda = Image.new('RGBA', img.size, (0, 0, 0, 0))
        borda.putalpha(a.filter(ImageFilter.MaxFilter(9)).point(lambda v: int(v * 0.55)))
        sombra = Image.new('RGBA', img.size, (0, 0, 0, 0))
        sombra.putalpha(a.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(min(255, v * 1.2))))
        img = Image.alpha_composite(img, sombra)
        img = Image.alpha_composite(img, borda.filter(ImageFilter.GaussianBlur(2)))
    return Image.alpha_composite(img, camada)


def posicao(t, bloco, zona):
    """Canto/borda do quadro onde o texto não cobre o rosto."""
    bw, bh = bloco.size
    mx, my = 96, 70
    cands = {
        'baixo': ((W - bw) // 2, H - my - bh),
        'esq': (mx, H - my - bh),
        'dir': (W - mx - bw, H - my - bh),
        'topo-esq': (mx, my),
        'topo-dir': (W - mx - bw, my),
        'meio-esq': (mx, (H - bh) // 2),
        'meio-dir': (W - mx - bw, (H - bh) // 2),
    }
    pos = t.get('pos', 'auto')
    if pos != 'auto':
        return cands[pos]
    ordem = ['baixo', 'esq', 'dir', 'meio-esq', 'meio-dir', 'topo-esq', 'topo-dir']
    if zona is None:
        return cands['baixo']
    zx0, zy0, zx1, zy1 = zona['x0'] * W, zona['y0'] * H, zona['x1'] * W, zona['y1'] * H
    melhor, menor = None, None
    for nome in ordem:
        x, y = cands[nome]
        ix = max(0, min(x + bw, zx1) - max(x, zx0))
        iy = max(0, min(y + bh, zy1) - max(y, zy0))
        area = ix * iy
        if area == 0:
            return cands[nome]
        if menor is None or area < menor:
            melhor, menor = cands[nome], area
    return melhor


def gerar_textos(plano, pls, olhos_y, total, pasta):
    pasta.mkdir(exist_ok=True)
    for f in pasta.glob('*.png'):
        f.unlink()
    vazio = pasta / 'vazio.png'
    Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(vazio)
    quadros = [None] * total   # cada quadro: lista de (img_bloco, x, y, alfa, dy, escala)
    for t in plano.get('textos', []):
        f0 = int(round(t['de'] * FPS))
        f1_real = int(round(t['ate'] * FPS))
        f1 = min(total, f1_real)
        # rosto no meio do texto
        meio = (f0 + f1) // 2
        p = next((p for p in pls if p['f0'] <= meio < p['f1']), pls[-1])
        zona = zona_saida(p, olhos_y)
        cheio = caixa_texto(t)
        x, y = posicao(t, cheio, zona)
        t['_pos'] = (x, y, cheio.size)
        rev = t.get('revelar')
        for fr in range(f0, f1):
            k_in, k_out = fr - f0, f1_real - 1 - fr
            alfa = min(1.0, (k_in + 1) / ENTRA) if not rev else 1.0
            alfa = min(alfa, (k_out + 1) / SAI) if k_out < SAI else alfa
            e = 1 - (1 - min(1.0, (k_in + 1) / ENTRA)) ** 3
            dy = 0 if rev else int(round(26 * (1 - e)))
            esc = 1.0 if rev else 0.94 + 0.06 * e
            if rev:
                tt = fr / FPS
                n = sum(1 for (tp, _) in rev if tp <= tt + 1e-6)
                ult = max((tp for (tp, _) in rev if tp <= tt + 1e-6), default=None)
                ap = None if ult is None else min(1.0, (tt - ult) * FPS / 3 + 1 / 3)
                chave = ('rev', id(t), n, round(ap or 1, 2))
            else:
                chave = ('fix', id(t))
            quadros[fr] = (quadros[fr] or []) + [(t, chave, n if rev else None, ap if rev else None, x, y, alfa, dy, esc)]
    # agrupa quadros iguais em sequência → concat com duração
    cache, lista, ant, cont = {}, [], None, 0

    def img_do_quadro(itens):
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for (t, chave, n, ap, x, y, alfa, dy, esc) in itens:
            ck = chave
            if ck not in cache:
                cache[ck] = caixa_texto(t, revelado=n, alfa_palavra=ap) if n is not None else caixa_texto(t)
            b = cache[ck]
            if esc != 1.0:
                bw, bh = b.size
                b = b.resize((int(bw * esc), int(bh * esc)), Image.LANCZOS)
                x2, y2 = x + (bw - b.size[0]) // 2, y + (bh - b.size[1]) // 2
            else:
                x2, y2 = x, y
            if alfa < 1.0:
                a = b.split()[3].point(lambda v, al=alfa: int(v * al))
                b = b.copy()
                b.putalpha(a)
            base.alpha_composite(b, (int(x2), int(y2 + dy)))
        return base

    def assinatura(itens):
        if not itens:
            return None
        return tuple((c, round(al, 3), dy, round(es, 3)) for (_, c, _, _, _, _, al, dy, es) in itens)

    sig_png = {}
    seq = []
    for fr in range(total):
        itens = quadros[fr]
        s = assinatura(itens)
        if s is None:
            arq = vazio
        else:
            if s not in sig_png:
                arq = pasta / f'q{len(sig_png):05d}.png'
                img_do_quadro(itens).save(arq)
                sig_png[s] = arq
            arq = sig_png[s]
        if seq and seq[-1][0] == arq:
            seq[-1][1] += 1
        else:
            seq.append([arq, 1])
    txt = pasta / 'textos.txt'
    txt.write_text(''.join(f"file '{a}'\nduration {n / FPS:.6f}\n" for a, n in seq) + f"file '{seq[-1][0]}'\n")
    print(f'textos: {len(plano.get("textos", []))} entradas, {len(sig_png)} quadros desenhados')
    return txt


# ---------------------------------------------------------------- som
def montar_audio(plano, edit, cut, tl, total, pasta):
    voz = None
    modo = (plano.get('voz') or {}).get('denoise', 'off')
    if modo != 'off':
        sys.path.insert(0, str(SKILL))
        import denoise as dn  # noqa: E402
        res = dn.build_voice(edit, cut, tl, FPS, total * SR // FPS, modo, pasta / 'denoise')
        for w in res.warnings:
            print('aviso limpeza:', w)
        voz = res.path
        print('limpeza de ruído:', {k: res.report.get(k) for k in ('applied', 'noise_floor_before_db', 'noise_floor_after_db', 'reduction_db')})
    entradas = ['-i', str(voz or cut)]
    filtros = [f'[0:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo,'
               f'highpass=f=70,atrim=end_sample={total * SR // FPS}[voz]']
    mix = ['[voz]']
    for k, s in enumerate(plano.get('sfx', [])):
        entradas += ['-i', s['arq']]
        ms = max(0, int(round(s['t'] * 1000)))
        filtros.append(f'[{k + 1}:a]aresample={SR},aformat=sample_fmts=fltp:channel_layouts=stereo,'
                       f'volume={s.get("db", -20)}dB,adelay={ms}|{ms}[s{k}]')
        mix.append(f'[s{k}]')
    dur = total / FPS
    filtros.append(f'{"".join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,apad,atrim=0:{dur:.4f}[mix]')
    bruto = pasta / 'audio_mix.wav'
    sh(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex', ';'.join(filtros), '-map', '[mix]',
        '-c:a', 'pcm_f32le', str(bruto)])
    # loudnorm em 2 passadas → −14 LUFS, pico −1,5 dBTP
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', str(bruto), '-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
    final = pasta / 'audio_final.wav'
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(bruto), '-af',
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
        f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
        f"aresample={SR}", '-c:a', 'pcm_s24le', str(final)])
    return final


# ---------------------------------------------------------------- principal
def main():
    plano_p = Path(sys.argv[1])
    plano = json.loads(plano_p.read_text())
    so_textos = '--so-textos' in sys.argv
    edit = Path(plano['edit'])
    cut = edit / 'cut.mp4'
    tl = json.loads((edit / 'cut_timeline.json').read_text())
    rosto_p = edit / 'face_layout.json'
    rosto = json.loads(rosto_p.read_text()) if rosto_p.exists() else None
    total = int(tl['frames'])
    zcfg = plano.get('zoom', {})
    olhos_y = zcfg.get('olhos_y', 0.40)
    trab = Path(plano.get('trabalho', edit.parent / 'montagem'))
    trab.mkdir(parents=True, exist_ok=True)
    pls = planos(tl, zcfg, rosto)
    (trab / 'planos.json').write_text(json.dumps(pls, indent=1))
    print(f'planos: {len(pls)} · zoom 1,0 em {sum(1 for p in pls if p["zoom"] <= 1.001)} · '
          f'troca média a cada {total / FPS / max(1, len(pls)):.1f} s')
    txt = gerar_textos(plano, pls, olhos_y, total, trab / 'textos')
    (trab / 'textos_pos.json').write_text(json.dumps([{'de': t['de'], 'linhas': t['linhas'], 'pos': t.get('_pos')}
                                                       for t in plano.get('textos', [])], ensure_ascii=False, indent=1))
    if so_textos:
        return
    video = trab / 'planos' / 'video_zoom.mp4'
    if '--reusar-planos' not in sys.argv or not video.exists():
        video = render_planos(cut, pls, olhos_y, trab / 'planos')
    audio = montar_audio(plano, edit, cut, tl, total, trab)
    saida = Path(plano['saida'])
    saida.parent.mkdir(parents=True, exist_ok=True)
    fim = float(plano.get('segura_fim', 0))
    vf = f'[0:v]setpts=PTS-STARTPTS[b];[1:v]fps={FPS},format=rgba[t];[b][t]overlay=0:0:shortest=0:eof_action=pass,format=yuv420p'
    if fim > 0:
        vf += f',tpad=stop_mode=clone:stop_duration={fim:.2f}'
    vf += '[v]'
    af = f'[2:a]apad=pad_dur={fim:.2f}[a]' if fim > 0 else '[2:a]anull[a]'
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(video), '-f', 'concat', '-safe', '0', '-i', str(txt), '-i', str(audio),
        '-filter_complex', vf + ';' + af, '-map', '[v]', '-map', '[a]', '-frames:v', str(total + int(round(fim * FPS))),
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
        '-c:a', 'aac', '-b:a', '320k', '-ar', str(SR), '-movflags', '+faststart', '-shortest', str(saida)])
    print(f'final: {saida}')


if __name__ == '__main__':
    main()
