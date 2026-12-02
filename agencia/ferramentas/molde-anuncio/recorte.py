# Base 1080x1920: quem fala em recorte FIXO por tomada no topo, fundo café-escuro embaixo.
# Sem pan, sem zoom animado e sem seguir o rosto. Tomada = trecho contínuo da mesma câmera e da mesma pessoa.
import subprocess, re
import numpy as np, cv2
from pathlib import Path
from comum import YUNET, ler, gravar, sig_arquivo, log, Erro

FUNDO = (10, 13, 18)                      # BGR de #120D0A
ALVO_H = {"fechado": 265, "medio": 225, "aberto": 150}   # altura do rosto no vídeo final (px), calibrada no criativo 02 v01
E_MAX = {"fechado": 2.5, "medio": 2.25, "aberto": 1.6}
OLHO = {"fechado": 345, "medio": 372, "aberto": 380}     # linha dos olhos dentro da faixa de cima
CENA_LIMIAR = 0.30


def _cenas(cut, fps):
    """Trocas de câmera dentro do corte (quadro em que a imagem muda), medidas em baixa resolução."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-hwaccel", "videotoolbox", "-i", str(cut), "-an", "-vf",
                        "scale=192:108,select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=-", "-f", "null", "-"],
                       capture_output=True, text=True)
    sc = {}; cur = None
    for l in r.stdout.splitlines():
        m = re.search(r"pts_time:([\d.]+)", l)
        if m: cur = int(round(float(m.group(1)) * fps)); continue
        m = re.search(r"scene_score=([\d.]+)", l)
        if m and cur is not None: sc[cur] = float(m.group(1))
    return sorted(f for f, s in sc.items() if s >= CENA_LIMIAR)


def _quadros(cut, frames, W, H):
    """Quadros escolhidos, em resolução cheia, numa passada só do ffmpeg."""
    frames = sorted(set(frames))
    if not frames: return {}
    expr = "+".join(f"eq(n\\,{f})" for f in frames)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(cut), "-an", "-vf", f"select='{expr}'", "-vsync", "0",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    out = {}; n = W * H * 3
    for f in frames:
        b = p.stdout.read(n)
        if len(b) < n: break
        out[f] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.stdout.close(); p.wait()
    return out


def tomadas(rot, tl, cenas):
    fps = tl["fps"]; segs = tl["segments"]; fal = rot["falas"]
    pedacos = []
    for s in segs:
        i = int(s["beat"][1:]); f0, f1 = s["out_start_frame"], s["out_end_frame"]
        cortes = [c for c in cenas if f0 + 2 < c < f1 - 2]
        a = f0; src = s["src_start"]
        for c in cortes + [f1]:
            pedacos.append(dict(a=a, b=c, fala=i, src0=src + (a - f0) / fps, src1=src + (c - f0) / fps, troca_cena=(a != f0)))
            a = c
    tms = []
    for p in pedacos:
        q = fal[p["fala"]].get("quem", ""); g = tms[-1] if tms else None
        cena_na_borda = any(abs(c - p["a"]) <= 2 for c in cenas)
        if (g and g["quem"] == q and g["bruto"] == fal[p["fala"]]["_bruto"] and 0 <= p["src0"] - g["src1"] < 2.5
                and not p["troca_cena"] and not cena_na_borda and fal[p["fala"]].get("recorte", "auto") == fal[g["falas"][-1]].get("recorte", "auto")):
            g["b"] = p["b"]; g["src1"] = p["src1"]
            if p["fala"] not in g["falas"]: g["falas"].append(p["fala"])
        else:
            tms.append(dict(a=p["a"], b=p["b"], quem=q, bruto=fal[p["fala"]]["_bruto"], src0=p["src0"], src1=p["src1"], falas=[p["fala"]]))
    return tms


def _rosto(x):
    return dict(x0=x[0], y0=x[1], w=x[2], h=x[3], cx=x[0] + x[2] / 2, x1=x[0] + x[2], olho=(x[5] + x[7]) / 2, boca=(x[12] + x[14]) / 2)


def _escolhe(tm, faces_por_q, rot, W):
    """Quem fala: perto do rosto_x/quem_x do roteiro; sem dica, o maior rosto (empate: o mais central)."""
    fal = rot["falas"][tm["falas"][0]]
    dica = fal.get("rosto_x")
    if dica is None: dica = (rot.get("quem_x") or {}).get(tm.get("quem", ""))
    meus = []; viz = []; alt = []; motivo = "maior rosto"
    for fs in faces_por_q:
        fs = [_rosto(x) for x in fs]
        fs = [d for d in fs if d["h"] >= 28]
        if not fs: continue
        if dica is not None:
            m = min(fs, key=lambda d: abs(d["cx"] - dica))
            if abs(m["cx"] - dica) > max(160, 1.6 * m["w"]): continue
            motivo = "dica do roteiro"
        else:
            hm = max(d["h"] for d in fs)
            grandes = [d for d in fs if d["h"] >= 0.88 * hm]
            m = min(grandes, key=lambda d: abs(d["cx"] - W / 2))
            alt += [d["cx"] for d in grandes if d is not m]
        meus.append(m)
        viz += [d for d in fs if d is not m and d["h"] > 0.78 * m["h"]]   # gente do fundo (rosto pequeno) não empurra o recorte
    if not meus:
        return None, [], dica is not None, "sem rosto" if dica is None else "dica sem rosto nesta câmera"
    # incerto só se outro rosto do mesmo tamanho aparece de verdade (em 2 quadros ou mais, ou em 40% deles)
    cx_m = float(np.median([m["cx"] for m in meus]))
    outros = [c for c in alt if abs(c - cx_m) > 60]
    incerto = any(sum(1 for c2 in outros if abs(c2 - c) < 80) >= max(2, int(np.ceil(0.4 * len(meus)))) for c in outros)
    med = {k: float(np.median([m[k] for m in meus])) for k in ("cx", "w", "h", "olho", "boca", "x0", "x1", "y0")}
    # vizinhos agrupados pela posição (um por pessoa)
    pessoas = []
    for d in sorted(viz, key=lambda d: d["cx"]):
        if abs(d["cx"] - med["cx"]) < 0.7 * med["w"]: continue
        if pessoas and abs(pessoas[-1][-1]["cx"] - d["cx"]) < 0.6 * d["w"]: pessoas[-1].append(d)
        else: pessoas.append([d])
    vz = [{k: float(np.median([d[k] for d in p])) for k in ("cx", "w", "h", "x0", "x1")} for p in pessoas if len(p) >= max(1, len(meus) // 3)]
    return med, vz, incerto, motivo


def _caixa(sp, viz, tipo, W, H, topo):
    e = min(E_MAX[tipo], max(1.0, ALVO_H[tipo] / sp["h"])); w = 1080 / e; h = topo / e
    x = sp["cx"] - w / 2; grupo = False
    esq = [d for d in viz if d["cx"] < sp["cx"]]; dir_ = [d for d in viz if d["cx"] > sp["cx"]]

    def empurra(x, w):
        l = [d["x1"] + 6 for d in esq if d["x1"] > x]; x = max([x] + l)
        r = [d["x0"] - 6 - w for d in dir_ if d["x0"] < x + w]; x = min([x] + r)
        return x

    def cortados(x, w):
        return [d for d in viz if d["x1"] > x + 2 and d["x0"] < x + w - 2 and not (d["x0"] >= x and d["x1"] <= x + w)]

    def fala_dentro(x, w):
        return x <= sp["x0"] - 0.15 * sp["w"] and x + w >= sp["x1"] + 0.15 * sp["w"]
    x2 = empurra(x, w)
    if fala_dentro(x2, w) and not cortados(x2, w):
        x = x2
    elif tipo == "fechado":
        le = [d["x1"] for d in esq if d["x1"] > x]; ri = [d["x0"] for d in dir_ if d["x0"] < x + w]
        L = max(le) + 6 if le else None; R = min(ri) - 6 if ri else None
        if L is None: L = sp["cx"] - (R - sp["cx"])
        if R is None: R = sp["cx"] + (sp["cx"] - L)
        if R - L >= 1.9 * sp["w"] and 1080 / (R - L) <= 3.2:
            w = R - L; e = 1080 / w; h = topo / e; x = L
        else:
            x = x2 if fala_dentro(x2, w) else sp["cx"] - w / 2
    else:
        inc = [d for d in cortados(x, w)]; L = min([sp["x0"]] + [d["x0"] for d in inc]); R = max([sp["x1"]] + [d["x1"] for d in inc])
        for _ in range(3):
            mg = 0.75 * sp["w"]; ww = max(R - L + 2 * mg, 1080 / E_MAX[tipo]); xx = (L + R) / 2 - ww / 2
            mais = [d for d in cortados(xx, ww) if d not in inc]
            if not mais: break
            inc += mais; L = min([L] + [d["x0"] for d in mais]); R = max([R] + [d["x1"] for d in mais])
        if 1080 / ww >= 1.25:
            w = ww; e = 1080 / w; h = topo / e; x = xx; grupo = True
        else:
            x = x2 if fala_dentro(x2, w) else sp["cx"] - w / 2
    w = min(w, W); h = topo / e
    if h > H: h = H; e = topo / h; w = 1080 / e
    x = min(max(0, x), W - w)
    y = sp["olho"] - OLHO[tipo] / e; y = min(max(0, y), H - h)
    return dict(e=round(e, 4), x=round(x, 1), y=round(y, 1), w=round(w, 1), h=round(h, 1), grupo=grupo,
                vizinho_cortado=len(cortados(x, w)) > 0)


def planos(pasta, rot, tl, cut, mdir, layout):
    W, H, fps = tl["width"], tl["height"], tl["fps"]; topo = layout["topo"] - layout["faixa_topo"]
    cache = ler(mdir / "rostos.json", {})
    if cache.get("cut") != sig_arquivo(cut) or cache.get("edl_sig") != tl.get("edl_sig"):
        cache = dict(cut=sig_arquivo(cut), edl_sig=tl.get("edl_sig"), cenas=_cenas(cut, fps), faces={})
    tms = tomadas(rot, tl, cache["cenas"])
    amostra = {}
    for k, t in enumerate(tms):
        n = t["b"] - t["a"]; amostra[k] = sorted(set(int(t["a"] + n * q) for q in (0.1, 0.3, 0.5, 0.7, 0.9)))
    falta = [f for fs in amostra.values() for f in fs if str(f) not in cache["faces"]]
    if falta:
        det = cv2.FaceDetectorYN.create(str(YUNET), "", (W, H), 0.6, 0.3, 50)
        for f, im in _quadros(cut, falta, W, H).items():
            _, r = det.detect(im); cache["faces"][str(f)] = [[float(v) for v in x[:15]] for x in (r if r is not None else [])]
        gravar(mdir / "rostos.json", cache)
    # recorte: auto alterna médio/fechado por pessoa (1 tomada só = fechado); a fala pode fixar o recorte
    ajustes = ler(mdir / "ajustes_texto.json", {})
    conta = {}
    for t in tms: conta[t["quem"]] = conta.get(t["quem"], 0) + 1
    alt = {}; res = []
    for k, t in enumerate(tms):
        pedido = (rot["falas"][t["falas"][0]].get("recorte") or "auto").lower()
        if pedido in ("fechado", "medio", "médio", "aberto"):
            tipo = "medio" if pedido == "médio" else pedido
        elif conta[t["quem"]] == 1:
            tipo = "fechado"
        else:
            tipo = "medio" if alt.get(t["quem"], "fechado") == "fechado" else "fechado"; alt[t["quem"]] = tipo
        sp, viz, incerto, motivo = _escolhe(t, [cache["faces"].get(str(f), []) for f in amostra[k]], rot, W)
        if sp is None:
            e = max(1.0, topo / H); w = 1080 / e; h = topo / e
            cx = dict(e=e, x=(W - w) / 2, y=(H - h) / 2, w=w, h=h, grupo=False, vizinho_cortado=False)
        else:
            cx = _caixa(sp, viz, tipo, W, H, topo)
        aj = (ajustes.get(f'{t["a"]}-{t["b"]}') or {}) if ajustes.get("cut") == sig_arquivo(cut) else {}
        if aj.get("recorte"): cx.update(aj["recorte"]); cx["ajuste"] = aj.get("motivo", "texto da gravação")
        res.append(dict(t, tipo=tipo, **cx, rosto=({k2: round(v, 1) for k2, v in sp.items()} if sp else None),
                        incerto=incerto, motivo=motivo, ini_s=round(t["a"] / fps, 2), fim_s=round(t["b"] / fps, 2)))
    gravar(mdir / "planos.json", res)
    return res


def folha_recortes(cut, pl, tl, saida):
    """Uma miniatura por tomada: a câmera inteira, o rosto escolhido e o retângulo do recorte."""
    W, H = tl["width"], tl["height"]; fr = _quadros(cut, [(p["a"] + p["b"]) // 2 for p in pl], W, H)
    ims = []
    for p in pl:
        im = fr.get((p["a"] + p["b"]) // 2)
        if im is None: continue
        im = im.copy(); x, y, w, h = int(p["x"]), int(p["y"]), int(p["w"]), int(p["h"])
        cv2.rectangle(im, (x, y), (x + w, y + h), (46, 194, 255), 6)
        if p.get("rosto"):
            r = p["rosto"]; cv2.rectangle(im, (int(r["x0"]), int(r["y0"])), (int(r["x1"]), int(r["y0"] + r["h"])), (60, 220, 60), 4)
        cor = (0, 0, 255) if p["incerto"] or p["vizinho_cortado"] or not p.get("rosto") else (255, 255, 255)
        txt = f"{p['ini_s']:.1f}-{p['fim_s']:.1f}s {p['quem']} {p['tipo']} x{p['e']:.2f} {p['motivo']}{' INCERTO' if p['incerto'] else ''}"
        cv2.rectangle(im, (0, 0), (W, 64), (0, 0, 0), -1); cv2.putText(im, txt, (12, 46), cv2.FONT_HERSHEY_SIMPLEX, 1.4, cor, 3)
        ims.append(cv2.resize(im, (640, int(640 * H / W))))
    if not ims: return
    c = 3; r = (len(ims) + c - 1) // c; hh = ims[0].shape[0]
    folha = np.full((r * hh, c * 640, 3), 30, np.uint8)
    for i, im in enumerate(ims): folha[(i // c) * hh:(i // c + 1) * hh, (i % c) * 640:(i % c + 1) * 640] = im
    cv2.imwrite(str(saida), folha, [cv2.IMWRITE_JPEG_QUALITY, 82])


def render_base(cut, pl, tl, extra_s, saida, layout, rapido=False):
    W, H, fps = tl["width"], tl["height"], tl["fps"]; Wo, Ho = 1080, 1920
    off = layout["faixa_topo"]; topo = layout["topo"] - off; nitidez = layout.get("nitidez", True)
    enc_v = (["-c:v", "h264_videotoolbox", "-b:v", "24M"] if rapido else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14"])
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{Wo}x{Ho}", "-r", str(fps), "-i", "-",
                            "-an", *enc_v, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-color_range", "tv", "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(cut), "-an", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    gl = 190; yy = np.arange(topo, dtype=np.float32)
    g = np.clip((yy - (topo - gl)) / gl, 0, 1); g = g * g * (3 - 2 * g)
    if off:
        g2 = np.clip(1 - yy / 46, 0, 1); g = np.maximum(g, g2 * g2 * (3 - 2 * g2))
    runs = []                                     # só as linhas com degradê passam pela conta em float
    for r in np.where(g > 0)[0]:
        if runs and r == runs[-1][1]: runs[-1][1] = int(r) + 1
        else: runs.append([int(r), int(r) + 1])
    faixas = [(a0, a1, g[a0:a1][:, None, None].astype(np.float32)) for a0, a1 in runs]
    fundoT = np.array(FUNDO, np.float32)
    fundo = np.zeros((Ho, Wo, 3), np.uint8); fundo[:] = FUNDO; fb = fundo.tobytes(); o = fundo.copy()
    porq = {}
    for p in pl:
        for f in range(p["a"], p["b"]): porq[f] = p
    n = W * H * 3; f = 0
    while True:
        b = dec.stdout.read(n)
        if len(b) < n: break
        p = porq.get(f)
        if p is None:
            enc.stdin.write(fb); f += 1; continue
        fr = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        x0 = int(round(p["x"])); y0 = int(round(p["y"])); ww = min(int(round(p["w"])), W - x0); hh = min(int(round(p["h"])), H - y0)
        top = cv2.resize(fr[y0:y0 + hh, x0:x0 + ww], (Wo, topo), interpolation=cv2.INTER_LANCZOS4)
        if nitidez and p["e"] > 1.05:
            bl = cv2.GaussianBlur(top, (0, 0), 1.6); top = cv2.addWeighted(top, 1.55, bl, -0.55, 0)   # nitidez leve depois de ampliar
        for a0, a1, gg in faixas:
            top[a0:a1] = (top[a0:a1].astype(np.float32) * (1 - gg) + fundoT * gg).astype(np.uint8)
        o[off:off + topo] = top
        enc.stdin.write(o.tobytes()); f += 1
    dec.stdout.close(); dec.wait()
    for _ in range(int(round(extra_s * fps))): enc.stdin.write(fb); f += 1
    enc.stdin.close(); enc.wait()
    if enc.returncode: raise Erro("falhou ao gravar a base")
    return f


# ---- texto da própria gravação (placa, logo na parede) fora da zona segura: reenquadra só aquela tomada ----
ZONA = (140, 230, 940, 1530); MARGEM = 14


def texto_na_base(base, pl, layout, rot=None, mdir=None):
    """Lê o corte limpo (só a gravação) e devolve [(tomada, caixa, texto, sair)]:
    - texto fora da zona segura (leitor do portão, 3 quadros/s): sair=False (pode só entrar na zona);
    - termo proibido ou dado pessoal (conferir_dados, 6 quadros/s): sair=True (tem que sair do quadro)."""
    import sys, json, subprocess
    from comum import HELP, PY, SK
    sys.path.insert(0, str(HELP))
    import portao
    r = portao.texto_fora(Path(base), 1080, 1920, 3.0, [])
    achs = [(a["t"], a.get("ate", a["t"]), a["caixa"], a["texto"], False) for a in r.get("achados", [])]
    if rot is not None and mdir is not None:
        jf = Path(mdir) / "dados_na_gravacao.json"; jf.unlink(missing_ok=True)
        cmd = [PY, str(HELP / "conferir_dados.py"), str(base), "--fps", "6", "--json", str(jf),
               "--ignorar", ", ".join(["Eduardo", "Schroeder", "Cheirin", "Bão"] + list(rot.get("ignorar_na_tela") or []))]
        if rot.get("proibidos_na_tela"): cmd += ["--termos", ", ".join(rot["proibidos_na_tela"])]
        subprocess.run(cmd, capture_output=True, text=True, cwd=str(SK))
        if jf.exists():
            for a in (json.loads(jf.read_text(encoding="utf-8")).get("achados") or []):
                achs.append((a["de"], a["ate"], a["caixa"], f'{a.get("categoria")}: {a.get("texto")}', True))
    out = []
    for t0, t1, (x, y, w, h), txt, sair in achs:
        if y + h > layout["topo"] + 4: continue                     # abaixo da imagem é só o fundo liso
        for k, p in enumerate(pl):
            if p["ini_s"] - 0.05 <= t1 and t0 <= p["fim_s"] + 0.05:
                out.append((k, [x, y, w, h], txt, sair))
    return out, r.get("leitor")


def desviar_texto(p, caixa, layout, W, H, sair=False):
    """Menor mudança no recorte fixo que tira o texto da gravação de fora da zona: empurra para fora do quadro,
    traz para dentro da zona ou aproxima um pouco, sem tirar o rosto de quem fala do lugar."""
    e = p["e"]; off = layout["faixa_topo"]; topo = layout["topo"] - off
    x, y, w, h = caixa
    sx0 = p["x"] + x / e; sx1 = p["x"] + (x + w) / e; sy0 = p["y"] + (y - off) / e; sy1 = p["y"] + (y + h - off) / e
    sp = p.get("rosto")

    def caixa_ok(c):
        if c["x"] < -0.5 or c["x"] + c["w"] > W + 0.5 or c["y"] < -0.5 or c["y"] + c["h"] > H + 0.5: return False
        if sp:
            if not (c["x"] <= sp["x0"] - 0.12 * sp["w"] and c["x"] + c["w"] >= sp["x1"] + 0.12 * sp["w"]): return False
            olho = (sp["olho"] - c["y"]) * c["e"]
            if not 170 <= olho <= 480: return False
        return True

    def texto_ok(c):
        ox0 = (sx0 - c["x"]) * c["e"]; ox1 = (sx1 - c["x"]) * c["e"]; oy0 = (sy0 - c["y"]) * c["e"] + off; oy1 = (sy1 - c["y"]) * c["e"] + off
        if ox1 <= 2 or ox0 >= 1078 or oy1 <= off + 2 or oy0 >= off + topo - 40: return True   # saiu do quadro (ou foi para o degradê)
        if sair: return False
        return ox0 >= ZONA[0] + MARGEM and ox1 <= ZONA[2] - MARGEM and oy0 >= ZONA[1] + MARGEM

    def com(**k):
        c = dict(x=p["x"], y=p["y"], w=p["w"], h=p["h"], e=e); c.update(k); return c
    cands = [com(x=sx1 + 6 / e), com(x=sx0 - 6 / e - p["w"]),                          # empurra para fora (esquerda/direita)
             com(x=sx0 - (ZONA[0] + MARGEM) / e), com(x=sx1 - (ZONA[2] - MARGEM) / e),   # traz para dentro da zona
             com(y=sy1 + 6 / e), com(y=sy0 - (ZONA[1] + MARGEM - off) / e),             # em cima: tira por cima ou desce
             com(y=sy0 - (topo - 40) / e)]                                                 # embaixo: manda para o degradê
    if sp:
        for z in (1.08, 1.16, 1.25, 1.35, 1.5):
            e2 = min(3.2, e * z)
            c = dict(e=e2, w=1080 / e2, h=topo / e2, x=sp["cx"] - (sp["cx"] - p["x"]) * e / e2, y=sp["olho"] - (sp["olho"] - p["y"]) * e / e2)
            cands.append(c)
    bons = [c for c in cands if caixa_ok(c) and texto_ok(c)]
    if not bons: return None
    custo = lambda c: abs(c["x"] - p["x"]) * e + abs(c["y"] - p["y"]) * e + (c["e"] / e - 1) * 500
    m = min(bons, key=custo)
    return {k: round(float(v), 4) for k, v in m.items()}


def texto_fora_final(video, pl, layout, artes):
    """Leitor do portão no vídeo FINAL: texto fora da zona que está na imagem da gravação (a camada das artes está
    transparente ali). Devolve [(tomada, caixa, texto, False)]."""
    import sys, subprocess
    from comum import HELP
    sys.path.insert(0, str(HELP))
    import portao
    r = portao.texto_fora(Path(video), 1080, 1920, 3.0, [])
    out = []
    for a in r.get("achados", []):
        x, y, w, h = [int(v) for v in a["caixa"]]
        if y + h > layout["topo"] + 4: continue
        x = max(0, x); y = max(0, y); w = max(2, min(w, 1080 - x)); h = max(2, min(h, 1920 - y))
        al = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a['t']:.3f}", "-i", str(artes), "-frames:v", "1", "-vf",
                             f"crop={w}:{h}:{x}:{y},alphaextract", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        if al and np.frombuffer(al, np.uint8).mean() > 25: continue        # é texto nosso (legenda/caixa), não da gravação
        for k, p in enumerate(pl):
            if p["ini_s"] - 0.05 <= a.get("ate", a["t"]) and a["t"] <= p["fim_s"] + 0.05:
                out.append((k, [x, y, w, h], a["texto"], False, a["t"], a.get("ate", a["t"])))
    return out
