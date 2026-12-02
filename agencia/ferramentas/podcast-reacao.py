#!/usr/bin/env python3
"""Corte de podcast 9:16 com TELA DIVIDIDA de reação (método do CEO, 14/11/2026).

Alterna tela cheia (quem fala) e tela dividida (quem fala em cima, reação do apresentador embaixo),
gancho em caixa branca nos primeiros ~2,6 s, legenda branca serifada 2-4 palavras, áudio só do episódio
(runs contínuos, -14 LUFS). Nunca altera o original.

Uso:  uv run --with pillow --with numpy python ferramentas/podcast-reacao.py <plano.json> [--so-video]

plano.json = {
  "fonte": ".../podcast.mp4", "palavras": ".../palavras.json", "cameras": ".../cameras.json",
  "saida": ".../corte.mp4", "tmp": ".../tmp",
  "gancho": ["linha 1", "linha 2", "linha 3"],
  "correcoes": {"R$160,00,": "R$ 160"},
  "segs": [ {"modo": "feed"|"split", "primeira": <ini da 1a palavra>, "ultima": <ini da ultima palavra>,
             "cont": true (continua o seg anterior sem pausa), "reacao": <tempo inicial do clipe de reação>,
             "quebras": [tempos de troca de câmera dentro do seg]} ]
}
cameras.json = lista por segundo: "close" (Eduardo), "dupla" (os 2 convidados) ou "geral" (3 pessoas).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30
W, H, HALF = 1080, 1920, 960
HOOK_DUR = 2.6
FONT_HOOK = ("/System/Library/Fonts/Avenir Next.ttc", 0)  # Avenir Next Bold
FONT_CAP = "/Users/marcusbrito/Library/Fonts/PlayfairDisplay-VariableFont_wght.ttf"

# recortes na fonte 1920x1080 (largura, altura, x0): tela cheia 9:16 e meia tela 1080x960
CROP_FEED = {"dupla": (608, 1078), "geral": (608, 536), "close": (608, 706)}
CROP_HALF = {"dupla": (1215, 1080, 705, 0), "geral": (860, 764, 330, 230), "close": (1215, 1080, 405, 0)}
BOTTOM_X0 = 405  # Eduardo ouvindo (close)


def q(t: float) -> float:
    return round(t * FPS) / FPS


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit("ERRO: " + " ".join(map(str, cmd))[:300] + "\n" + r.stderr[-2500:])
    return r


# ---------------------------------------------------------------- palavras / limites
def carregar(plano):
    pal = json.load(open(plano["palavras"]))
    cam = json.load(open(plano["cameras"]))
    return pal, cam


def idx_palavra(pal, ini):
    for i, w in enumerate(pal):
        if abs(w["ini"] - ini) < 0.006:
            return i
    raise SystemExit(f"palavra com ini={ini} não encontrada")


def limite_antes(pal, i):
    gap = pal[i]["ini"] - (pal[i - 1]["fim"] if i else 0)
    return pal[i]["ini"] - min(0.07, max(gap, 0) / 2)


def limite_depois(pal, i):
    prox = pal[i + 1]["ini"] if i + 1 < len(pal) else pal[i]["fim"] + 1
    gap = prox - pal[i]["fim"]
    return pal[i]["fim"] + min(0.12, max(gap, 0) / 2)


def resolver_segs(plano, pal):
    segs, ant = [], None
    for s in plano["segs"]:
        i0 = idx_palavra(pal, s["primeira"])
        i1 = idx_palavra(pal, s["ultima"])
        ini = ant["fim"] if (s.get("cont") and ant) else q(limite_antes(pal, i0))
        fim = q(limite_depois(pal, i1))
        n = max(1, round((fim - ini) * FPS))
        seg = dict(s, ini=ini, fim=ini + n / FPS, n=n, i0=i0, i1=i1)
        segs.append(seg)
        ant = seg
    return segs


def expandir_quebras(segs, cam):
    """divide segs de tela cheia/dividida onde a câmera do programa muda (close/dupla/geral)."""
    out = []
    for s in segs:
        cortes = [s["ini"]] + [q(b) for b in s.get("quebras", [])] + [s["fim"]]
        for a, b in zip(cortes, cortes[1:]):
            n = round((b - a) * FPS)
            if n <= 0:
                continue
            c = cam[min(int((a + b) / 2), len(cam) - 1)]
            d = dict(s, ini=a, fim=a + n / FPS, n=n, cat=c)
            d.pop("quebras", None)
            if s["modo"] == "split" and c == "close":
                raise SystemExit(f"split sobre close do Eduardo em {a:.2f}: use feed")
            if s.get("reacao") is not None and (a - s["ini"]) > 0:
                d["reacao"] = s["reacao"] + (a - s["ini"])
            out.append(d)
    return out


# ---------------------------------------------------------------- vídeo
def render_segmento(fonte, s, destino):
    c = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ini']:.4f}", "-i", fonte]
    cod = ["-an", "-r", str(FPS), "-frames:v", str(s["n"]), "-c:v", "h264_videotoolbox", "-b:v", "14M",
           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-color_range", "tv", destino]
    if s["modo"] == "feed":
        w, x0 = CROP_FEED[s["cat"]]
        vf = (f"fps={FPS},crop={w}:1080:{x0}:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,format=yuv420p")
        run(c + ["-vf", vf] + cod)
    else:
        w, h, x0, y0 = CROP_HALF[s["cat"]]
        fc = (f"[0:v]fps={FPS},crop={w}:{h}:{x0}:{y0},scale=1080:{HALF}:flags=lanczos[t];"
              f"[1:v]fps={FPS},crop=1215:1080:{BOTTOM_X0}:0,scale=1080:{HALF}:flags=lanczos[b];"
              f"[t][b]vstack,format=yuv420p")
        c += ["-ss", f"{s['reacao']:.4f}", "-i", fonte]
        run(c + ["-filter_complex", fc] + cod)


# ---------------------------------------------------------------- áudio
def render_audio(fonte, segs, tmp: Path):
    runs = []
    for s in segs:
        if runs and abs(runs[-1][1] - s["ini"]) < 1e-6:
            runs[-1][1] = s["fim"]
        else:
            runs.append([s["ini"], s["fim"]])
    arqs = []
    for k, (a, b) in enumerate(runs):
        d = b - a
        p = tmp / f"run{k}.wav"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.4f}", "-t", f"{d:.4f}", "-i", fonte, "-vn", "-ac", "2",
             "-ar", "48000", "-af", f"afade=t=in:d=0.025,afade=t=out:st={d - 0.025:.4f}:d=0.025", "-c:a", "pcm_s16le", p])
        arqs.append(p)
    lista = tmp / "runs.txt"
    lista.write_text("".join(f"file '{p}'\n" for p in arqs))
    cru = tmp / "audio-cru.wav"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", cru])
    # loudnorm em 2 passadas: -14 LUFS, pico <= -1,5 dBTP
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(cru), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    fim = tmp / "audio-final.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", cru, "-af", af, "-ar", "48000", "-c:a", "pcm_s16le", fim])
    return fim


# ---------------------------------------------------------------- gancho e legendas
def fonte_hook(tam):
    return ImageFont.truetype(FONT_HOOK[0], tam, index=FONT_HOOK[1])


def sprite_gancho(linhas):
    """faixas brancas arredondadas, uma por linha, alinhadas à esquerda (padrão do CEO)."""
    S = 2
    tam, alt, pad, raio = 66, 94, 26, 20
    f = fonte_hook(tam * S)
    larg = [int(f.getlength(l)) // S + 2 * pad for l in linhas]
    x0, y0 = int(0.065 * W), int(0.65 * H)
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (l, lw) in enumerate(zip(linhas, larg)):
        y = y0 + k * alt
        d.rounded_rectangle([x0 * S, y * S, (x0 + lw) * S, (y + alt + 4) * S], radius=raio * S, fill=(255, 255, 255, 255))
    for k, l in enumerate(linhas):
        y = y0 + k * alt
        d.text(((x0 + pad) * S, (y + alt / 2 + 2) * S), l, font=f, fill=(0, 0, 0, 255), anchor="lm")
    return im.resize((W, H), Image.LANCZOS)


def limpar_token(p, corr):
    if p in corr:
        return corr[p]
    p = p.strip()
    p = re.sub(r"R\$\s?([\d.]+),00", r"R$ \1", p)
    return p.rstrip(",.;:").replace("…", "").rstrip(".") if not p.endswith("?") else p


def montar_legendas(segs, pal, corr):
    palavras = []
    off = 0.0
    for s in segs:
        for w in pal[s["i0"]:s["i1"] + 1]:
            if w["ini"] < s["ini"] - 0.02 or w["ini"] >= s["fim"] - 0.02:
                continue
            txt = limpar_token(w["p"], corr)
            if not txt:
                continue
            a = off + (w["ini"] - s["ini"])
            b = off + min(w["fim"], s["fim"]) - s["ini"]
            fim_frase = bool(re.search(r"[.?!,]$", w["p"].strip()))
            palavras.append({"t": txt, "a": a, "b": b, "pont": fim_frase, "modo": s["modo"]})
        off += s["n"] / FPS
    chunks, cur = [], []
    for w in palavras:
        if cur and (len(cur) >= 4 or len(" ".join(x["t"] for x in cur + [w])) > 24 or w["a"] - cur[-1]["b"] > 0.35
                    or cur[-1]["pont"] and len(cur) >= 2 or w["modo"] != cur[-1]["modo"]):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    out = []
    for k, c in enumerate(chunks):
        a = c[0]["a"]
        b = c[-1]["b"] + 0.18
        if k + 1 < len(chunks):
            b = min(b, chunks[k + 1][0]["a"])
        b = max(b, a + 0.3)
        out.append({"txt": " ".join(x["t"] for x in c), "a": a, "b": b, "modo": c[0]["modo"]})
    return out


def sprite_legenda(txt, modo):
    S = 2
    f = ImageFont.truetype(FONT_CAP, 80 * S)
    f.set_variation_by_axes([700])
    cy = 960 if modo == "split" else 1190
    tw = f.getlength(txt) / S
    if tw > W - 90:  # encolhe se não couber
        f = ImageFont.truetype(FONT_CAP, int(80 * S * (W - 90) / tw))
        f.set_variation_by_axes([700])
    im = Image.new("RGBA", (W * S, 220 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    ds.text((W * S / 2, 110 * S + 5 * S), txt, font=f, fill=(0, 0, 0, 200), anchor="mm")
    sombra = sombra.filter(ImageFilter.GaussianBlur(7 * S))
    im = Image.alpha_composite(im, sombra)
    d = ImageDraw.Draw(im)
    d.text((W * S / 2, 110 * S), txt, font=f, fill=(255, 255, 255, 255), anchor="mm")
    im = im.resize((W, 220), Image.LANCZOS)
    return np.asarray(im).astype(np.float32), cy - 110


def compor(base, saida_video, hook, legs, total):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(base), "-vf",
                            "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                            "-c:v", "h264_videotoolbox", "-b:v", "14M", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-colorspace", "bt709", "-color_range", "tv", str(saida_video)], stdin=subprocess.PIPE)
    ha = np.asarray(hook).astype(np.float32)
    ys, xs = np.nonzero(ha[..., 3] > 0)
    hy0, hy1, hx0, hx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    hook_c = ha[hy0:hy1, hx0:hx1]
    cache = {}
    nb = W * H * 3
    for i in range(total):
        buf = dec.stdout.read(nb)
        if len(buf) < nb:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        t = i / FPS
        if t < HOOK_DUR:
            al = min(1.0, t / 0.12) * (1.0 if t < HOOK_DUR - 0.12 else max(0.0, (HOOK_DUR - t) / 0.12))
            reg = fr[hy0:hy1, hx0:hx1].astype(np.float32)
            a = hook_c[..., 3:4] / 255.0 * al
            fr[hy0:hy1, hx0:hx1] = (reg * (1 - a) + hook_c[..., :3] * a).astype(np.uint8)
        for lg in legs:
            if lg["a"] <= t < lg["b"]:
                k = lg["txt"] + lg["modo"]
                if k not in cache:
                    cache[k] = sprite_legenda(lg["txt"], lg["modo"])
                sp, y0 = cache[k]
                reg = fr[y0:y0 + 220].astype(np.float32)
                a = sp[..., 3:4] / 255.0
                fr[y0:y0 + 220] = (reg * (1 - a) + sp[..., :3] * a).astype(np.uint8)
                break
        enc.stdin.write(fr.tobytes())
    enc.stdin.close()
    enc.wait()
    dec.stdout.close()
    dec.wait()


# ---------------------------------------------------------------- principal
def main():
    plano = json.load(open(sys.argv[1]))
    pal, cam = carregar(plano)
    tmp = Path(plano["tmp"])
    tmp.mkdir(parents=True, exist_ok=True)
    segs = resolver_segs(plano, pal)
    legs = montar_legendas(segs, pal, plano.get("correcoes", {}))
    subs = expandir_quebras(segs, cam)
    total = sum(s["n"] for s in segs)
    print(f"{len(segs)} segs, {len(subs)} sub-segs, {total / FPS:.1f} s, {len(legs)} legendas")
    for s in subs:
        print(f"  {s['modo']:5} {s['cat']:5} {s['ini']:.2f}-{s['fim']:.2f} ({s['n'] / FPS:.1f}s) reacao={s.get('reacao')}")
    if "--plano" in sys.argv:
        return
    arqs = []
    for k, s in enumerate(subs):
        p = tmp / f"seg{k:02d}.mp4"
        render_segmento(plano["fonte"], s, p)
        arqs.append(p)
    lista = tmp / "segs.txt"
    lista.write_text("".join(f"file '{p}'\n" for p in arqs))
    base = tmp / "base.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", base])
    comp = tmp / "comp.mp4"
    compor(base, comp, sprite_gancho(plano["gancho"]), legs, total)
    audio = render_audio(plano["fonte"], subs, tmp)
    run(["ffmpeg", "-v", "error", "-y", "-i", comp, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", plano["saida"]])
    json.dump({"segs": subs, "legendas": legs}, open(tmp / "resolvido.json", "w"), ensure_ascii=False, indent=1)
    print("OK", plano["saida"])


if __name__ == "__main__":
    main()
