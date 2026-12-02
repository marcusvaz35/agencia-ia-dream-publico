#!/usr/bin/env python3
"""Corte de palestra "só legenda" direto do bruto 4K vertical (câmera Blackmagic no iPhone), sem proxy e sem cópia.

Criado em 26/11/2026 (palestra de abertura do Eduardo, A001_11260950/0955/0959). Motivo: os brutos são 4K HEVC
(3840x2160 com rotação -90 = vertical 2160x3840), o disco estava quase cheio e o CEO pediu export Full HD sem perder
qualidade (CRF 16-18). O `palestra_vertical.py` amplia um corte-base em 1080 (perde nitidez no zoom) e o
`editar_palestra.py` grava com VideoToolbox por taxa. Aqui:
  - BLOCOS em qualquer ordem e de VÁRIOS arquivos (as 3 gravações seguidas da mesma palestra);
  - corte pela onda (mesmo motor do carro-0830 / palestra_vertical: trechos_onda + no_quadro);
  - cada bloco é lido do 4K original (só os quadros usados, `select` no ffmpeg) e o enquadramento 9:16 é um recorte
    do 4K que acompanha o rosto e reduz para 1080x1920 (zoom até 2x sem ampliar pixel);
  - zoom automático por trecho pelo tamanho do rosto (palestrante pequeno no palco fica do tamanho de um plano médio);
  - legenda de 1 palavra (Helvetica Bold) + headline em caixa branca (padrão dos cortes de 17/11 e 23/11);
  - voz sem trilha e sem efeitos, −14 LUFS, pico ≤ −1,5 dBTP; libx264 CRF do plano (padrão 17), bt709, 30 fps.

Uso (Python do editor-video, que tem numpy/cv2/PIL/scipy):
  uv run --directory ~/.claude/skills/editor-video python "<este arquivo>" <plano.json> <saida.mp4> [--teste]
  --teste grava 1 quadro por bloco + o 1º quadro (com a zona segura desenhada) para conferir antes do render.
  --so-texto grava só legenda + headline sobre cinza (para o portão, quando a gravação tem letreiro do evento).

Plano (JSON):
  fontes   {"F669": {"video": "/abs/A001_..F669.mov", "palavras": "/abs/palavras-F669.json"}}
           (palavras: {"palavras": [{"i","texto","ini","fim"}]} — feito a partir da transcrição por palavra)
  trocar   {"F669": {"389": "Bob's"}}  grafia do que foi DITO (nunca palavra nova); "" esconde da legenda
           uma palavra que o Whisper inventou (confirmar com 2 retranscrições em janela curta)
  cortar   {"F669": ["404-406"]}       palavras que saem mesmo estando dentro de um bloco
  blocos   [{"nome": "gancho", "fonte": "F669", "palavras": "179-191", "a": null, "b": null, "zoom": "auto"}]
           "centro": [x, y] (0–1) fixa o enquadramento do bloco (plano geral com rosto pequeno; use com "zoom" numérico)
  headline, headline_ate (s de saída, padrão 8), hl_bottom 1500, hl_largura 800, hl_size 52
  leg_y 1230, leg_y_com_headline (padrão: 70 px acima da caixa), leg_size 96, rosto_y 0.27, rosto_alvo 0.075 (altura do rosto na tela no zoom automático),
  zoom_max 2.0, pad_ini, pad_fim, gap_max, onda_mais_db, crf 17
  nivelar true (cada trecho ao nível mediano da fala: plateia longe do microfone), ganho_bloco {bloco: dB}
  camera_estavel true (transmissão com várias câmeras: enquadramento fixo por plano, sem panorâmica)
  borrar_qr true (QR code do telão vira mosaico)
  rosto_largura 540 (1080 acha rosto pequeno em plano geral)
  rosto_preferir "esquerda"/"direita" (painel com 2 pessoas: o lado de quem fala; depois segue o rosto mais próximo)
"""
import importlib.util
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import palestra_vertical as pv  # noqa: E402  (headline, legenda, eventos_legenda, blend)

carro = pv.carro
W, H, FPS, SR = 1080, 1920, 30, 48000
SKILL = Path.home() / '.claude' / 'skills' / 'editor-video'


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def faixas(lista):
    r = []
    for f in lista:
        a, _, b = str(f).partition('-')
        r.extend(range(int(a), int(b or a) + 1))
    return r


def sonda(src):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height:stream_side_data=rotation', '-of', 'json', str(src)],
                                  capture_output=True, text=True).stdout)
    st = j['streams'][0]
    w, h = st['width'], st['height']
    rot = 0
    for sd in st.get('side_data_list', []):
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    if abs(rot) % 180 == 90:
        w, h = h, w
    return w, h


# ------------------------------------------------------------------ montagem (tempos)
def montar(pl):
    fontes = {}
    for k, f in pl['fontes'].items():
        pal = json.loads(Path(f['palavras']).read_text())['palavras']
        for i, v in pl.get('trocar', {}).get(k, {}).items():
            pal[int(i)]['texto'] = v
        sil = carro.silencios_onda(f['video'], mais_db=float(pl.get('onda_mais_db', 0)))
        sil_baixo = carro.silencios_onda(f['video'], mais_db=float(pl.get('onda_fala_baixa_db', 0)))
        fontes[k] = dict(pal=pal, sil=sil, sil_baixo=sil_baixo, video=f['video'], cortar=set(faixas(pl.get('cortar', {}).get(k, []))))
    blocos = []
    for bi, bl in enumerate(pl['blocos']):
        F = fontes[bl['fonte']]
        pal = F['pal']
        idx = [i for i in faixas([bl['palavras']]) if i not in F['cortar']]
        segs = carro.trechos_onda(pal, idx, F['sil'], pad_ini=pl.get('pad_ini', 0.04), pad_fim=pl.get('pad_fim', 0.06),
                                  gap_max=pl.get('gap_max', 0.12))
        if bl.get('a') is not None:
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
        # 26/11: palavra dita baixinho no fim da frase ("de chuva") ficava abaixo do limiar da onda (+4 dB) e saía.
        # O trecho vai até o fim da última palavra no Whisper (+fim_extra) SÓ enquanto a onda no limiar base
        # (onda_fala_baixa_db, padrão 0) ainda tem som: pausa de verdade (Whisper esticando a palavra) não volta.
        # O começo recua até 0,10 s para não comer consoante suave ("V", "F"), com a mesma regra.
        fx = float(pl.get('fim_extra', 0.05))
        sb = F['sil_baixo']
        for k, sg in enumerate(segs):
            if not sg[2]:
                continue
            ult = max(sg[2])
            alvo_e = pal[ult]['fim'] + fx
            if ult + 1 < len(pal):
                alvo_e = min(alvo_e, pal[ult + 1].get('ini_onda', pal[ult + 1]['ini']) - 0.02)
            if k + 1 < len(segs):
                alvo_e = min(alvo_e, segs[k + 1][0])
            for s0, s1 in sb:
                if s1 > sg[1] - 0.06 and s0 < alvo_e:
                    alvo_e = min(alvo_e, max(sg[1], s0 + 0.06))
                    break
            if alvo_e > sg[1] and not (k == len(segs) - 1 and bl.get('b') is not None):  # 'b' do plano manda
                sg[1] = min(alvo_e, sg[1] + 0.35)
            pri = min(sg[2])
            alvo_a = max(pal[pri]['ini'] - 0.02, sg[0] - 0.10)
            if pri > 0:
                alvo_a = max(alvo_a, pal[pri - 1].get('fim_onda', pal[pri - 1]['fim']) + 0.02)
            if k > 0:
                alvo_a = max(alvo_a, segs[k - 1][1])
            for s0, s1 in reversed(sb):
                if s0 < sg[0] + 0.04 and s1 > alvo_a:
                    alvo_a = max(alvo_a, min(sg[0], s1 - 0.04))
                    break
            if k == 0:
                # 1º trecho do bloco (começo de frase depois de um corte): o Whisper às vezes marca a 1ª palavra tarde
                # ("Então" ouvido como "Nós"). Se há som logo antes que não é da palavra anterior, recua até o fim
                # do silêncio (máx. 0,45 s).
                prev_fim = pal[pri - 1].get('fim_onda', pal[pri - 1]['fim']) if pri > 0 else -1
                ant = [(s0, s1) for s0, s1 in sb if s1 <= sg[0] + 0.04]
                if ant:
                    s1 = ant[-1][1]
                    if prev_fim < s1 - 0.02 and 0 < sg[0] - (s1 - 0.04) <= 0.45:
                        alvo_a = min(alvo_a, s1 - 0.04)
            if alvo_a < sg[0] and not (k == 0 and bl.get('a') is not None):  # 'a' do plano manda
                sg[0] = alvo_a
        segs = carro.no_quadro(segs)
        blocos.append(dict(nome=bl.get('nome', f'b{bi}'), fonte=bl['fonte'], zoom=bl.get('zoom', 'auto'), segs=segs,
                           centro=bl.get('centro')))
    t, f = 0.0, 0
    palavras, cortes = [], []
    for b in blocos:
        b['f0'] = f
        primeira = True
        pal = fontes[b['fonte']]['pal']
        for a, e, ids in b['segs']:
            n = round((e - a) * FPS)
            cortes.append(dict(f0=f, f1=f + n, a=a, e=e, bloco=b['nome'], fonte=b['fonte']))
            for i in ids:
                tx = pal[i]['texto']
                if not tx.strip():  # trocar → "" = palavra que o Whisper inventou: o som fica, a legenda não mostra
                    continue
                # 1ª palavra do bloco em maiúscula só quando abre frase (1º bloco ou a anterior fechou com . ? !)
                abre = not palavras or palavras[-1][2].rstrip()[-1:] in '.?!…'
                if primeira and pl.get('maiuscula_no_bloco', True) and abre:
                    tx = tx[:1].upper() + tx[1:]
                # 27/11: maiúscula que veio de emenda (a palavra abria frase no bruto, mas no corte fica no meio da frase)
                # vira minúscula; nome próprio e "Deus" (maiúscula no meio de frase já no bruto) ficam como estão
                elif not abre and tx[:1].isupper() and str(i) not in pl.get('trocar', {}).get(b['fonte'], {}):
                    ant = pal[i - 1]['texto'].rstrip() if i > 0 else '.'
                    if (ant[-1:] in '.?!…' or i == 0) and tx.strip('.,?!;:…') not in ('Deus', 'Jesus', 'Eu') or tx.strip('.,?!;:…') == 'Eu':
                        tx = tx[:1].lower() + tx[1:]
                primeira = False
                palavras.append((i, t + max(0.0, pal[i].get('ini_onda', pal[i]['ini']) - a), tx, b['fonte']))
            t += n / FPS
            f += n
        b['f1'] = f
    # conferência: palavra que ficou com menos de 70% do seu tempo dentro dos trechos = provavelmente comida
    for b in blocos:
        pal = fontes[b['fonte']]['pal']
        for a, e, ids in b['segs']:
            for i in ids:
                p0, p1 = pal[i].get('ini_onda', pal[i]['ini']), pal[i]['fim']
                cob = sum(max(0, min(e2, p1) - max(a2, p0)) for a2, e2, _ in b['segs']) / max(0.01, p1 - p0)
                if cob < 0.7:
                    print(f"  ATENÇÃO palavra talvez comida: {b['fonte']} #{i} '{pal[i]['texto']}' ({p0:.2f}-{p1:.2f}) cobertura {cob:.0%}")
    return fontes, blocos, cortes, palavras, f


# ------------------------------------------------------------------ leitura dos quadros do 4K
def ler_bloco(video, segs, largura=None):
    """Gera os quadros (bgr) do bloco na grade de 1/30 s: um ffmpeg por bloco, só os quadros dos trechos atravessam o cano.
    largura=None → resolução cheia (orientada); senão reduz no ffmpeg (para achar o rosto)."""
    sw, shh = sonda(video)
    if largura:
        ow, oh = largura, int(round(largura * shh / sw / 2)) * 2
    else:
        ow, oh = sw, shh
    S = max(0.0, np.floor((segs[0][0] - 1.0) * FPS) / FPS)
    T = segs[-1][1] - S + 1.0
    sel = []
    total = 0
    for a, e, _ in segs:
        k0 = int(round((a - S) * FPS))
        n = int(round((e - a) * FPS))
        sel.append(f'between(n,{k0},{k0 + n - 1})')
        total += n
    vf = f"fps={FPS},select='{'+'.join(sel)}'" + (f',scale={ow}:{oh}:flags=area' if largura else '')
    cmd = ['ffmpeg', '-v', 'error', '-hwaccel', 'videotoolbox', '-ss', f'{S:.4f}', '-t', f'{T:.3f}', '-i', video,
           '-vf', vf, '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=ow * oh * 3 * 2)
    fsz = ow * oh * 3
    last = None
    try:
        for k in range(total):
            buf = pr.stdout.read(fsz)
            if len(buf) < fsz:
                if last is None:
                    raise RuntimeError(f'sem quadros no bloco ({video} {segs[0][0]:.2f})')
                print(f'  aviso: faltou quadro {k}/{total} em {Path(video).name} {segs[0][0]:.2f} — repito o anterior')
                yield last
                continue
            last = np.frombuffer(buf, np.uint8).reshape(oh, ow, 3)
            yield last
    finally:
        pr.stdout.close()
        pr.kill()
        pr.wait()


# ------------------------------------------------------------------ rosto e enquadramento
CAM_CUTS = set()  # quadros (na linha do tempo do corte) em que a transmissão troca de câmera


def rastrear(fontes, blocos, cortes, total_f, cache, pref=None, LW=540):
    """LW = largura em que o rosto é procurado (540 basta para plano médio; 1080 acha o rosto pequeno de plano geral)."""
    if cache.exists():
        d = json.loads(cache.read_text())
        if d.get('n') == total_f and d.get('pref') == pref and d.get('lw', 540) == LW:
            CAM_CUTS.update(d.get('cam', []))
            return {int(k): v for k, v in d['pts'].items()}
    pts = {}
    for b in blocos:
        video = fontes[b['fonte']]['video']
        sw, shh = sonda(video)
        LH = int(round(LW * shh / sw / 2)) * 2
        det = cv2.FaceDetectorYN.create(str(SKILL / 'assets/models/face_detection_yunet_2023mar.onnx'), '', (LW, LH), 0.55, 0.3, 50)
        prev = None
        g_ant = None
        for k, fr in enumerate(ler_bloco(video, b['segs'], largura=LW)):
            f = b['f0'] + k
            g_ = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (96, 54)).astype(np.float32)
            if g_ant is not None and float(np.abs(g_ - g_ant).mean()) > 22:  # troca de câmera da transmissão
                CAM_CUTS.add(f)
            g_ant = g_
            if k % 2:
                continue
            _, fs = det.detect(fr)
            if fs is None or not len(fs):
                continue
            cand = [r for r in fs if (r[1] + r[3] / 2) / LH < 0.62] or list(fs)
            if pref in ('esquerda', 'direita'):  # painel com 2 pessoas: quem fala senta sempre do mesmo lado
                grandes = [r for r in cand if r[3] >= 0.5 * max(c[3] for c in cand)]
                r = (min if pref == 'esquerda' else max)(grandes, key=lambda r: r[0])
            elif prev is not None:  # fica o rosto mais perto do anterior (o palestrante), não um da plateia
                r = min(cand, key=lambda r: abs((r[0] + r[2] / 2) / LW - prev[0]) + abs((r[1] + r[3] / 2) / LH - prev[1]) - 0.5 * r[3] / LH)
            else:
                r = max(cand, key=lambda r: r[3])
            p = [float((r[0] + r[2] / 2) / LW), float((r[1] + r[3] / 2) / LH), float(r[3] / LH)]
            if pref in ('esquerda', 'direita'):  # guarda todos os rostos grandes; quem escolhe é o enquadrar()
                gr = [c for c in cand if c[3] >= 0.5 * max(q[3] for q in cand)]
                p = p + [[float((c[0] + c[2] / 2) / LW), float((c[1] + c[3] / 2) / LH), float(c[3] / LH)] for c in gr]
            pts[f] = p
            prev = p[:3]
    cache.write_text(json.dumps({'n': total_f, 'pref': pref, 'lw': LW, 'pts': pts, 'cam': sorted(CAM_CUTS)}))
    return pts


def lado(pts, cortes, pref):
    """Painel com 2 pessoas: em cada trecho fica o rosto do lado preferido. Se num quadro só a outra pessoa foi
    detectada (salto > 0,2 da largura para o lado errado), o quadro é ignorado em vez de trocar de pessoa."""
    out = {}
    sgn = 1 if pref == 'esquerda' else -1
    for c in cortes:
        fs = sorted(k for k in pts if c['f0'] <= k < c['f1'])
        esc = {}
        for k in fs:
            cands = [q for q in pts[k][3:] if isinstance(q, list)] or [pts[k][:3]]
            esc[k] = min(cands, key=lambda q: sgn * q[0])
        if not esc:
            continue
        xs = np.array([v[0] for v in esc.values()])
        ref = float(np.percentile(xs, 20 if sgn > 0 else 80))
        for k, v in esc.items():
            if sgn * (v[0] - ref) <= 0.2:
                out[k] = v
                ref = 0.7 * ref + 0.3 * v[0]
    return out


def enquadrar(pts, blocos, cortes, total_f, pl):
    """Centro do rosto por quadro (suavizado dentro de cada trecho) e zoom por trecho pelo tamanho do rosto."""
    if pl.get('rosto_preferir') in ('esquerda', 'direita'):
        pts = lado(pts, cortes, pl['rosto_preferir'])
    cx = np.full(total_f, 0.5)
    cy = np.full(total_f, 0.3)
    zf = np.ones(total_f)
    keys = np.array(sorted(pts))
    alvo, zmax = float(pl.get('rosto_alvo', 0.075)), float(pl.get('zoom_max', 2.0))
    if pl.get('camera_estavel'):
        # 28/11: transmissão com várias câmeras. Cada trecho é dividido nas trocas de câmera e cada plano fica com
        # um enquadramento FIXO (mediana do rosto no plano): estável, sem panorâmica e sem tremer.
        # Se a pessoa ANDA dentro de um plano fixo (câmera aberta parada, rosto varre > anda_x da largura), o recorte
        # acompanha com panorâmica suave (gaussiana de suave_s), em vez de deixá-la sair do quadro.
        # Bloco com "centro" [x, y] fica fixo ali (ex.: trecho em que a transmissão mostra o palco vazio / o telão);
        # "zoom" numérico do bloco vale aqui também (limitado por zoom_max).
        bl_de = {b['nome']: b for b in blocos}
        sg_ = float(pl.get('suave_s', 0.6)) * FPS
        anda = float(pl.get('anda_x', 0.06))
        ultimo = (0.5, 0.3)
        for c in cortes:
            b = bl_de.get(c['bloco'], {})
            zb = b.get('zoom')
            z = float(min(max(float(1.0 if zb in (None, 'auto') else zb), 1.0), zmax))
            zf[c['f0']:c['f1']] = z
            c['zoom'] = z
            if b.get('centro'):
                cx[c['f0']:c['f1']], cy[c['f0']:c['f1']] = float(b['centro'][0]), float(b['centro'][1])
                continue
            planos, ini = [], c['f0']
            for q in sorted(x for x in CAM_CUTS if c['f0'] < x < c['f1']):
                planos.append((ini, q)); ini = q
            planos.append((ini, c['f1']))
            for a_, b_ in planos:
                fs = [k for k in keys if a_ <= k < b_]
                if not fs:
                    cx[a_:b_], cy[a_:b_] = ultimo
                    continue
                xs = np.array([pts[k][0] for k in fs]); ys = np.array([pts[k][1] for k in fs])
                if len(xs) >= 4 and float(np.percentile(xs, 95) - np.percentile(xs, 5)) > anda:
                    t = np.array(fs, float)
                    for f in range(a_, b_):
                        w = np.exp(-0.5 * ((t - f) / sg_) ** 2) + 1e-9
                        cx[f] = (w * xs).sum() / w.sum()
                    cy[a_:b_] = float(np.median(ys))
                    ultimo = (float(cx[b_ - 1]), float(np.median(ys)))
                else:
                    ok = (abs(xs - np.median(xs)) < 0.10) & (abs(ys - np.median(ys)) < 0.10)
                    ultimo = (float(np.median(xs[ok] if ok.any() else xs)), float(np.median(ys[ok] if ok.any() else ys)))
                    cx[a_:b_], cy[a_:b_] = ultimo
        return cx, cy, zf
    for bi, b in enumerate(blocos):
        cs = [c for c in cortes if b['f0'] <= c['f0'] < b['f1']]
        fb = [k for k in keys if b['f0'] <= k < b['f1']]
        hb = np.median([pts[k][2] for k in fb]) if fb else None
        for c in cs:
            fs = [k for k in fb if c['f0'] <= k < c['f1']]
            if not fs and fb:
                fs = [min(fb, key=lambda k: min(abs(k - c['f0']), abs(k - c['f1'])))]
            if fs:
                xs = np.array([pts[k][0] for k in fs])
                ys = np.array([pts[k][1] for k in fs])
                hs = np.array([pts[k][2] for k in fs])
                ok = (abs(xs - np.median(xs)) < 0.12) & (abs(ys - np.median(ys)) < 0.08)
                t = np.array(fs, float)
                if ok.any():
                    t, xs, ys, hs = t[ok], xs[ok], ys[ok], hs[ok]
                sg_ = 0.45 * FPS
                for f in range(c['f0'], c['f1']):
                    w = np.exp(-0.5 * ((t - f) / sg_) ** 2) + 1e-6
                    cx[f] = (w * xs).sum() / w.sum()
                    cy[f] = (w * ys).sum() / w.sum()
                hc = float(np.median(hs))
            else:
                hc = None
            if b.get('centro'):  # plano geral em que o rosto é pequeno demais / some: centro fixo dado no plano
                cx[c['f0']:c['f1']], cy[c['f0']:c['f1']] = float(b['centro'][0]), float(b['centro'][1])
            z = b['zoom']
            if z == 'auto':
                h_ = hc if (hc and hb and abs(hc - hb) / hb > 0.25) else hb
                z = 1.0 if not h_ else alvo / h_
                z *= (1.0, 1.08)[bi % 2]  # blocos alternam um pouco o enquadramento (esconde o pulo entre ideias)
            z = float(min(max(float(z), 1.0), zmax))
            zf[c['f0']:c['f1']] = z
            c['zoom'] = round(z, 3)
    return cx, cy, zf


def quadro(fr, f, cx, cy, zf, rosto_y):
    sh_, sw_ = fr.shape[:2]
    z = zf[f]
    ch = sh_ / z
    cw = ch * 9 / 16
    if cw > sw_:
        cw = sw_
        ch = cw * 16 / 9
    x0 = min(max(cx[f] * sw_ - cw / 2, 0), sw_ - cw)
    y0 = min(max(cy[f] * sh_ - rosto_y * ch, 0), sh_ - ch)
    s = W / cw  # recorte sub-pixel direto para 1080x1920 (redução: área)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    if s < 1:
        # reduzir com warpAffine linear serrilha; reduz primeiro por área perto do tamanho final
        k = 1 / s
        small = cv2.resize(fr, (int(round(sw_ / k)), int(round(sh_ / k))), interpolation=cv2.INTER_AREA)
        M = np.float32([[1, 0, -x0 / k], [0, 1, -y0 / k]])
        return cv2.warpAffine(small, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


# ------------------------------------------------------------------ áudio
_aud = {}


def audio_fonte(video):
    if video not in _aud:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        _aud[video] = np.frombuffer(raw, np.float32).copy()
    return _aud[video]


def nivel_db(seg):
    """Nível da fala no trecho: percentil 80 do RMS em janelas de 20 ms (ignora pausas e respiros)."""
    n = int(0.02 * SR)
    if len(seg) < n:
        return -60.0
    k = len(seg) // n
    r = np.sqrt((seg[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    return float(20 * np.log10(np.percentile(r, 80) + 1e-9))


def audio(fontes, cortes, total_f, work, nivelar=False, ganhos=None, abafar=None):
    """nivelar: cada trecho vai ao nível mediano da fala (+12/−6 dB no máximo); serve para a plateia falando longe
    do microfone soar no mesmo nível do palestrante. ganhos: {bloco: dB} extra por bloco, dado no plano."""
    N = int(round(total_f / FPS * SR))
    v = np.zeros(N, np.float32)
    fd = int(0.004 * SR)
    alvo = None
    if nivelar:
        nv = []
        for c in cortes:
            a48 = audio_fonte(fontes[c['fonte']]['video'])
            s = int(round(c['a'] * SR)); L = int(round((c['f1'] - c['f0']) / FPS * SR))
            nv.append(nivel_db(a48[s:s + L]))
        alvo = float(np.median(nv))
    for ci, c in enumerate(cortes):
        a48 = audio_fonte(fontes[c['fonte']]['video'])
        o = int(round(c['f0'] / FPS * SR))
        L = int(round((c['f1'] - c['f0']) / FPS * SR))
        s = int(round(c['a'] * SR))
        seg = a48[s:s + L].copy()
        ab = (abafar or {}).get(c['bloco'])
        if ab and c['a'] < float(ab['ate']):
            # 28/11: emenda dentro de fala ligada ("porque uma" vira "porqu[i]uma"): o fim da vogal da palavra
            # anterior fica no começo do trecho. Abafa só esse começo (passa-baixa) e volta ao som cheio em xf s.
            from scipy.signal import butter, sosfiltfilt
            sos = butter(6, float(ab.get('hz', 900)), 'low', fs=SR, output='sos')
            low = sosfiltfilt(sos, seg).astype(np.float32)
            n1 = max(0, int((float(ab['ate']) - c['a']) * SR)); n2 = int(float(ab.get('xf', 0.02)) * SR)
            gg = np.ones(len(seg), np.float32); gg[:n1] = 0
            gg[n1:n1 + n2] = np.linspace(0, 1, len(gg[n1:n1 + n2]))
            seg = low * (1 - gg) + seg * gg
            if ab.get('fade'):  # entrada suave (sen²) até 'fade' (tempo na fonte): some o resto da vogal anterior
                nf = max(1, int((float(ab['fade']) - c['a']) * SR))
                seg[:nf] *= (np.sin(np.linspace(0, np.pi / 2, len(seg[:nf]))) ** 2).astype(np.float32)
        if len(seg) < L:
            seg = np.pad(seg, (0, L - len(seg)))
        g = 0.0
        if alvo is not None:
            g = float(np.clip(alvo - nivel_db(seg), -6, 12))
            if abs(g) < 1.5:
                g = 0.0
        g += float((ganhos or {}).get(c['bloco'], 0))
        c['ganho_db'] = round(g, 1)
        if g:
            seg = seg * 10 ** (g / 20)
        seg[:fd] *= np.linspace(0, 1, fd)
        seg[-fd:] *= np.linspace(1, 0, fd)
        v[o:o + L] = seg[:max(0, min(L, N - o))]
    fi, fo = int(0.010 * SR), int(0.015 * SR)
    v[:fi] *= np.linspace(0, 1, fi)
    v[-fo:] *= np.linspace(1, 0, fo)
    wavfile.write(work / 'voz_crua.wav', SR, v)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(work / 'voz_crua.wav'), '-af',
        'highpass=f=80,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=140:makeup=2', '-ar', str(SR),
        str(work / 'voz_comp.wav')])
    lim = f'alimiter=limit={10 ** (-2.0 / 20):.4f}:attack=5:release=60:level=0'
    med = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(work / 'voz_comp.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    ganho = -14.0 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', med)[-1])
    for _ in range(6):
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


# ------------------------------------------------------------------ legenda (largura máxima ajustável)
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
_leg = {}


def legenda_png(texto, cy, size, larg_max=720):
    """Igual ao pv.legenda_png (Helvetica Bold, sombra), mas a palavra longa diminui até caber em larg_max
    (padrão 720 px = x 180–900, folga da zona segura 140–940 mesmo quando o leitor do portão alarga a caixa)."""
    key = (texto, cy, size, larg_max)
    if key in _leg:
        return _leg[key]
    f = ImageFont.truetype(pv.HELV, size, index=1)
    while f.getlength(texto) > larg_max and size > 56:
        size -= 4
        f = ImageFont.truetype(pv.HELV, size, index=1)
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
    _leg[key] = (y0, x0, a)
    return _leg[key]


# ------------------------------------------------------------------ principal
def main():
    plano_p = Path(sys.argv[1]).resolve()
    saida = Path(sys.argv[2]).resolve()
    teste = '--teste' in sys.argv
    pl = json.loads(plano_p.read_text())
    work = Path(pl.get('trabalho', Path.home() / 'Movies' / 'agencia-palestras' / ('_trab-' + saida.stem)))
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fontes, blocos, cortes, palavras, total_f = montar(pl)
    dur = total_f / FPS
    print(f'montagem: {len(blocos)} blocos, {len(cortes)} trechos, {dur:.2f} s')
    (work / 'texto-do-corte.txt').write_text(' '.join(tx for _, _, tx, _ in palavras))

    pts = rastrear(fontes, blocos, cortes, total_f, work / 'rosto.json', pl.get('rosto_preferir'), int(pl.get('rosto_largura', 540)))
    cx, cy, zf = enquadrar(pts, blocos, cortes, total_f, pl)
    print(f'rosto: {len(pts)} detecções ({time.time() - t0:.0f} s)')
    mapa = [dict(bloco=c['bloco'], fonte=c['fonte'], fonte_ini=round(c['a'], 3), fonte_fim=round(c['e'], 3),
                 saida_ini=round(c['f0'] / FPS, 3), zoom=c.get('zoom')) for c in cortes]
    (work / 'mapa-de-emendas.json').write_text(json.dumps(mapa, ensure_ascii=False, indent=1))

    hl_fim = int(round(float(pl.get('headline_ate', 8.0)) * FPS))
    hl_img, hb, nl = pv.headline(pl['headline'], pl.get('hl_largura', 800), pl.get('hl_bottom', 1500), pl.get('hl_size', 52))
    ha = np.asarray(hl_img)
    head = (hb[1], hb[0], ha[hb[1]:hb[3], hb[0]:hb[2]].copy())
    print(f'headline: {nl} linhas, caixa x {hb[0]}–{hb[2]}, y {hb[1]}–{hb[3]}, até {hl_fim / FPS:.2f} s')
    ev = pv.eventos_legenda([(i, t, tx) for i, t, tx, _ in palavras], total_f)
    leg_f = {}
    for fa, fb, tx in ev:
        for f in range(fa, min(fb, total_f)):
            leg_f[f] = tx
    ly, lsz = pl.get('leg_y', 1230), pl.get('leg_size', 96)
    ly_hl = pl.get('leg_y_com_headline', min(ly, hb[1] - 70))
    rosto_y = pl.get('rosto_y', 0.27)

    def borrar_qr(img):
        """27/11: QR code do telão vira mosaico. O detector do OpenCV não acha QR cortado pela borda ou atrás da
        pessoa, então a área é achada pela textura (densidade de bordas + contraste preto/branco forte) acima de
        62% da altura, sem pele (rosto e mãos ficam intactos). Aplicado antes da legenda e da headline."""
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        sm = cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        ed = cv2.Canny(sm, 60, 160).astype(np.float32) / 255
        dens = cv2.boxFilter(ed, -1, (9, 9))
        mx = cv2.dilate(sm, np.ones((5, 5), np.uint8)); mn = cv2.erode(sm, np.ones((5, 5), np.uint8))
        con = cv2.boxFilter(((mx.astype(int) - mn.astype(int)) > 110).astype(np.float32), -1, (9, 9))
        m = ((dens > 0.18) & (con > 0.48)).astype(np.uint8)
        m[int(0.62 * m.shape[0]):] = 0
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        keep = np.zeros_like(m)
        for k in range(1, n):
            if st[k, cv2.CC_STAT_AREA] > 0.01 * m.size:
                keep[lab == k] = 1
        if not keep.any():
            return img
        keep = cv2.dilate(keep, np.ones((9, 9), np.uint8))
        ycc = cv2.cvtColor(cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2YCrCb)
        pele = ((ycc[..., 1] > 135) & (ycc[..., 1] < 180) & (ycc[..., 2] > 80) & (ycc[..., 2] < 130)).astype(np.uint8)
        pele = cv2.dilate(cv2.morphologyEx(pele, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((11, 11), np.uint8))
        keep[pele > 0] = 0
        mask = cv2.resize(keep, (W, H), interpolation=cv2.INTER_NEAREST).astype(bool)
        peq = cv2.resize(img, (W // 24, H // 24), interpolation=cv2.INTER_AREA)
        mos = cv2.GaussianBlur(cv2.resize(peq, (W, H), interpolation=cv2.INTER_NEAREST), (0, 0), 5)
        img[mask] = mos[mask]
        return img

    if pl.get('sem_textos'):  # corte limpo para acabamento em outro editor: sem legenda e sem headline
        leg_f, hl_fim = {}, 0
    _pw = []
    for k_, (i, t, tx, fo_) in enumerate(palavras):
        pw_ = fontes[fo_]['pal'][i]
        fim_ = t + max(0.05, pw_['fim'] - pw_.get('ini_onda', pw_['ini']))
        if k_ + 1 < len(palavras):
            fim_ = min(fim_, palavras[k_ + 1][1])
        _pw.append(dict(texto=tx, ini=round(t, 3), fim=round(min(fim_, total_f / FPS), 3), fonte=fo_, i_fonte=i,
                        ini_fonte=round(pw_.get('ini_onda', pw_['ini']), 3)))
    (work / 'palavras-corte.json').write_text(json.dumps(_pw, ensure_ascii=False, indent=0))

    def compor(fr, f):
        img = quadro(fr, f, cx, cy, zf, rosto_y)
        if pl.get('borrar_qr'):
            img = borrar_qr(img)
        if f in leg_f:  # com headline de 3 linhas a legenda sobe (leg_y_com_headline) para não encostar na caixa
            pv.blend(img, *legenda_png(leg_f[f], ly_hl if f < hl_fim else ly, lsz, pl.get('leg_larg_max', 720)))
        if f < hl_fim:
            pv.blend(img, *head)
        return img

    if teste:
        alvo = {0, max(0, hl_fim - 5)} | {(b['f0'] + b['f1']) // 2 for b in blocos}
        for b in blocos:
            fontes_v = fontes[b['fonte']]['video']
            for k, fr in enumerate(ler_bloco(fontes_v, b['segs'])):
                f = b['f0'] + k
                if f in alvo:
                    img = compor(fr.copy(), f)
                    cv2.rectangle(img, (140, 230), (940, 1530), (0, 0, 255), 2)
                    cv2.imwrite(str(work / f'teste-{f:05d}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 85])
                if f >= max(x for x in alvo if b['f0'] <= x < b['f1']):
                    break
        print('teste:', work)
        return

    mix = audio(fontes, cortes, total_f, work, bool(pl.get('nivelar')), pl.get('ganho_bloco'),
                {b['nome']: b['abafar_inicio'] for b in pl['blocos'] if b.get('abafar_inicio')})
    if pl.get('nivelar') or pl.get('ganho_bloco'):
        (work / 'ganhos.json').write_text(json.dumps([dict(bloco=c['bloco'], fonte_ini=round(c['a'], 2), ganho_db=c.get('ganho_db'))
                                                      for c in cortes], ensure_ascii=False, indent=1))
    if '--so-texto' in sys.argv:
        # só os textos da edição sobre cinza, mesma linha do tempo e mesmo som: o portão confere a zona segura sem
        # confundir com o letreiro do evento que está na gravação (ver nota "Portao reprova letreiro da propria gravacao")
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                                '-i', '-', '-i', str(mix), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'ultrafast',
                                '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', str(saida)],
                               stdin=subprocess.PIPE)
        cinza = np.full((H, W, 3), 96, np.uint8)
        for f in range(total_f):
            img = cinza.copy()
            if f in leg_f:
                pv.blend(img, *legenda_png(leg_f[f], ly_hl if f < hl_fim else ly, lsz, pl.get('leg_larg_max', 720)))
            if f < hl_fim:
                pv.blend(img, *head)
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        enc.wait()
        print('só texto:', saida)
        return
    crf = str(pl.get('crf', 17))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-i', str(mix), '-map', '0:v', '-map', '1:a',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-profile:v', 'high',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                            '-bsf:v', 'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
                            '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart',
                            str(saida)], stdin=subprocess.PIPE)
    f_out = 0
    for b in blocos:
        for k, fr in enumerate(ler_bloco(fontes[b['fonte']]['video'], b['segs'])):
            f = b['f0'] + k
            enc.stdin.write(compor(fr.copy(), f).tobytes())
            f_out += 1
        print(f'  bloco {b["nome"]} ok ({time.time() - t0:.0f} s)', flush=True)
    enc.stdin.close()
    enc.wait()
    print(f'final: {saida} ({dur:.2f} s, {f_out} quadros) · total {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
