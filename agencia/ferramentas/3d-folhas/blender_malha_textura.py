"""ETAPA 2 (Blender, sem tela): malha limpa + textura pintada a partir da FOLHA do personagem.

Uso:
  blender -b --python ferramentas/3d-folhas/blender_malha_textura.py -- <slug> <forma.glb> [triangulos=40000] [textura=2048]
  blender -b --python ferramentas/3d-folhas/blender_malha_textura.py -- <slug> --so-textura   (refaz só a pintura, ~20 s)

O que faz:
  1. importa a forma (ex.: Hunyuan3D-2mv), põe os pés em z = 0, centraliza e ajusta a altura (altura_m de
     escritorio/personagens/personagens.json). Frente do personagem = -Y do Blender (= +Z no glTF/Three.js);
  2. reduz para ~40 mil triângulos (Decimate) e suaviza;
  3. abre o UV (Smart UV Project);
  4. "assa" (bake) a posição e a normal de cada pixel da textura (Cycles, CPU) -> trabalho/<slug>-bake.npz;
  5. pinta cada pixel com a cor da folha, projetando as vistas frente / costas / lado esquerdo / lado direito
     (entradas/*.png), com peso pela direção da superfície e TESTE DE VISIBILIDADE (z-buffer), para a cor do braço
     não ir parar no tronco escondido atrás dele. A CABEÇA tem alinhamento fino próprio (bordas da malha x bordas da
     folha) e o rosto da frente vem do close "rosto_neutro" da folha (mais detalhe);
  6. preenche as bordas das ilhas de UV e salva em escritorio/modelos/3d-folhas/<slug>/trabalho/:
       <slug>-textura.png, <slug>-malha.blend (malha + material), <slug>-estatico.glb (sem esqueleto, conferência)
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
SLUG = args[0]
SO_TEXTURA = "--so-textura" in args
FORMA = None if SO_TEXTURA else args[1]
TRIS = int(args[2]) if len(args) > 2 and not SO_TEXTURA else 40000
RES = int(args[3]) if len(args) > 3 and not SO_TEXTURA else 2048

RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / SLUG
ENT, TRAB = BASE / "entradas", BASE / "trabalho"
RECORTES = RAIZ / "escritorio" / "personagens" / SLUG
TRAB.mkdir(parents=True, exist_ok=True)
manifesto = json.load(open(RAIZ / "escritorio" / "personagens" / "personagens.json"))
ALTURA = manifesto["personagens"].get(SLUG, {}).get("altura_m", 1.75)
BLEND_BASE, NPZ = TRAB / f"{SLUG}-base.blend", TRAB / f"{SLUG}-bake.npz"
ACC = json.load(open(BASE / "acessorios.json")) if (BASE / "acessorios.json").exists() else {}
OCULOS = ACC.get("oculos")


def vertices(obj):
    v = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


# ---------------------------------------------------------------- funções de imagem (numpy)


def borrar(a, n=2):
    for _ in range(n):
        a = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4
        a = (np.roll(a, 1, 1) + 2 * a + np.roll(a, -1, 1)) / 4
    return a


def grad(a):
    gy, gx = np.gradient(a)
    return np.hypot(gx, gy)


def carregar(caminho):
    """Imagem RGBA -> (cor com bordas espalhadas, alfa, caixa do recorte, mapa de bordas p/ alinhamento)."""
    im = bpy.data.images.load(str(caminho))
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(h, w, 4)[::-1].copy()  # linha 0 = topo
    alfa = a[..., 3]
    linhas, cols = np.where(alfa > 0.5)
    caixa = (cols.min(), linhas.min(), cols.max() + 1, linhas.max() + 1)
    cinza = (a[..., :3] @ np.array([0.3, 0.59, 0.11])) * alfa
    bordas = borrar(grad(cinza) + 0.5 * grad(alfa))
    # tira a borda do recorte (8 px: franja escura do fundo + LUZ DE CONTORNO clara da folha) e espalha as cores para fora
    dentro = alfa > 0.5
    for _ in range(ACC.get("aparar_borda_px", 8)):
        d = dentro.copy()
        d[1:] &= dentro[:-1]; d[:-1] &= dentro[1:]; d[:, 1:] &= dentro[:, :-1]; d[:, :-1] &= dentro[:, 1:]
        dentro = d
    cor = a[..., :3] * dentro[..., None]
    peso = dentro.astype(np.float32)
    for _ in range(40):
        falta = peso < 0.5
        if not falta.any():
            break
        s = np.zeros_like(cor); c = np.zeros_like(peso)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            s += np.roll(np.roll(cor * peso[..., None], dy, 0), dx, 1)
            c += np.roll(np.roll(peso, dy, 0), dx, 1)
        novo = falta & (c > 0)
        cor[novo] = s[novo] / c[novo][:, None]
        peso[novo] = 1
    return cor, alfa, caixa, bordas


def amostrar(img, col, lin):
    h, w = img.shape[:2]
    col = np.clip(col, 0, w - 1.001); lin = np.clip(lin, 0, h - 1.001)
    c0, l0 = col.astype(int), lin.astype(int)
    fc, fl = col - c0, lin - l0
    if img.ndim == 3:
        fc, fl = fc[..., None], fl[..., None]
    return (img[l0, c0] * (1 - fc) * (1 - fl) + img[l0, c0 + 1] * fc * (1 - fl)
            + img[l0 + 1, c0] * (1 - fc) * fl + img[l0 + 1, c0 + 1] * fc * fl)


def deslocamento(A, B, maxd):
    """Melhor d (dy, dx) com A(y) ≈ B(y - d), por correlação via FFT. Devolve (pontuação, dy, dx)."""
    A = A - A.mean(); B = B - B.mean()
    cc = np.real(np.fft.ifft2(np.fft.fft2(A) * np.conj(np.fft.fft2(B))))
    cc /= (np.linalg.norm(A) * np.linalg.norm(B) + 1e-9)
    h, w = A.shape
    d = np.arange(-maxd, maxd + 1)
    sub = cc[np.ix_(d % h, d % w)]
    i, j = np.unravel_index(np.argmax(sub), sub.shape)
    return sub[i, j], d[i], d[j]


def registrar(fixo, movel, janela, escalas, maxd, centro_movel=None, k0=1.0):
    """Acha s, d tal que fixo(p) ≈ movel((p - d - c)/ (k0*s) + cm). Devolve (pont., k, ty, tx) com p_fixo = k*p_movel + t."""
    r0, r1, c0, c1 = janela
    cy, cx = (r0 + r1) / 2, (c0 + c1) / 2
    cmy, cmx = centro_movel if centro_movel is not None else (cy, cx)
    yy, xx = np.mgrid[r0:r1, c0:c1].astype(float)
    F = fixo[r0:r1, c0:c1]
    melhor = None
    for s in escalas:
        k = k0 * s
        M = amostrar(movel, cmx + (xx - cx) / k, cmy + (yy - cy) / k)
        pont, dy, dx = deslocamento(F, M, maxd)
        if melhor is None or pont > melhor[0]:
            # p_fixo = c + k*(p_movel - cm) + d
            melhor = (pont, k, cy - k * cmy + dy, cx - k * cmx + dx, s, dy, dx)
    return melhor


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


if not SO_TEXTURA:
    print(f"[3d] {SLUG}: altura {ALTURA} m, alvo {TRIS} triângulos, textura {RES}px")
    # ------------------------------------------------------------ 1. importar e normalizar
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path(FORMA).resolve()))
    obj = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    mw = obj.matrix_world.copy()
    obj.parent = None
    obj.matrix_world = mw
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.context.scene.objects):
        if o is not obj:
            bpy.data.objects.remove(o)
    obj.name = obj.data.name = SLUG
    v = vertices(obj)
    mn, mx = v.min(0), v.max(0)
    v = (v - np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])) * (ALTURA / (mx[2] - mn[2]))
    obj.data.vertices.foreach_set("co", v.ravel())
    obj.data.update()

    # ------------------------------------------------------------ 1a. INCLINA PARA CIMA a aba do boné/chapéu (a forma 3D
    # costuma pô-la mais baixa que o desenho, tapando sobrancelhas/olhos). "inclinar_aba_graus" no acessorios.json.
    if ACC.get("inclinar_aba_graus"):
        v = vertices(obj)
        Hh = v[:, 2].max()
        banda = (v[:, 2] > Hh * 0.80) & (v[:, 2] < Hh * 0.95)
        ref = {}
        for xb in np.arange(-0.14, 0.141, 0.02):
            sel_ = banda & (np.abs(v[:, 0] - xb) < 0.01)
            if sel_.sum() > 30:
                frentes = [v[sel_ & (np.abs(v[:, 2] - z_) < 0.005), 1].min() for z_ in np.arange(v[sel_, 2].min(), v[sel_, 2].max(), 0.01)
                           if (sel_ & (np.abs(v[:, 2] - z_) < 0.005)).any()]
                ref[round(float(xb), 2)] = float(np.median(frentes))
        xs_r = np.array(sorted(ref)); yref = np.interp(v[:, 0], xs_r, np.array([ref[k] for k in xs_r]))
        fora = (yref - 0.02) - v[:, 1]                     # quanto a aba passa da frente da cabeça
        aba = (v[:, 2] > Hh * 0.86) & (fora > 0)
        if aba.sum() > 100:
            # gira em volta da linha onde a aba sai da cabeça (y = yref - 0,02, z da raiz da aba)
            z_raiz = np.percentile(v[aba, 2], 70)
            ang = math.radians(ACC["inclinar_aba_graus"])
            dy_, dz_ = -fora[aba], v[aba, 2] - z_raiz
            v[aba, 1] = (yref[aba] - 0.02) + dy_ * math.cos(ang) - dz_ * math.sin(ang) * 0
            v[aba, 2] = z_raiz + dz_ + fora[aba] * math.sin(ang)
            obj.data.vertices.foreach_set("co", v.ravel())
            obj.data.update()
            print(f"[3d] aba inclinada {ACC['inclinar_aba_graus']} graus para cima: {int(aba.sum())} vértices")

    # ------------------------------------------------------------ 1d. ACHATA uma placa que a forma 3D pôs NA FRENTE do rosto
    # (ex.: franja esculpida como uma placa sobre o olho). "achatar_frente": {"caixa": [x0, y0, x1, y1] px da frente_hd,
    # "folga_m": 0.003}. A frente do rosto ali vira uma superfície lisa interpolada da borda da caixa.
    af_ = ACC.get("achatar_frente")
    if af_ and (TRAB / f"{SLUG}-alinhamento.json").exists():
        m0 = json.load(open(TRAB / f"{SLUG}-alinhamento.json"))["mapa_frente"]

        def px3d_(c_, l_):
            if m0["aplicado"]:
                c_, l_ = (c_ - m0["tx"]) / m0["k"], (l_ - m0["ty"]) / m0["k"]
            return (m0["umin"] + (c_ - m0["x0"]) / (m0["x1"] - m0["x0"]) * (m0["umax"] - m0["umin"]),
                    m0["zmax"] - (l_ - m0["y0"]) / (m0["y1"] - m0["y0"]) * (m0["zmax"] - m0["zmin"]))
        x0_, z1_ = px3d_(af_["caixa"][0], af_["caixa"][1]); x1_, z0_ = px3d_(af_["caixa"][2], af_["caixa"][3])
        obj.data.update()
        v = vertices(obj)
        nrm = np.empty(len(obj.data.vertices) * 3); obj.data.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)
        frente_ = nrm[:, 1] < -0.2
        dentro = frente_ & (v[:, 0] > x0_) & (v[:, 0] < x1_) & (v[:, 2] > z0_) & (v[:, 2] < z1_)
        mg = 0.012
        anel = (frente_ & ~dentro & (v[:, 0] > x0_ - mg) & (v[:, 0] < x1_ + mg) & (v[:, 2] > z0_ - mg) & (v[:, 2] < z1_ + mg))
        if dentro.sum() > 20 and anel.sum() > 20:
            # superfície: y = a + b x + c z + d x^2 + e z^2 ajustada no anel (só a camada da frente do anel)
            A_ = np.c_[np.ones(anel.sum()), v[anel, 0], v[anel, 2], v[anel, 0] ** 2, v[anel, 2] ** 2]
            yb_ = v[anel, 1]; ok_ = np.ones(len(yb_), bool)
            for _ in range(4):                               # ajuste robusto: tira do anel pontos fora da superfície
                coef_, *_ = np.linalg.lstsq(A_[ok_], yb_[ok_], rcond=None)
                res_ = np.abs(A_ @ coef_ - yb_); ok_ = res_ < max(0.006, np.percentile(res_[ok_], 70))
            alvo_ = np.c_[np.ones(dentro.sum()), v[dentro, 0], v[dentro, 2], v[dentro, 0] ** 2, v[dentro, 2] ** 2] @ coef_
            sobra = alvo_ - v[dentro, 1]                     # > 0 = vértice está NA FRENTE da superfície
            mexe = (sobra > af_.get("folga_m", 0.003)) & (sobra < af_.get("max_m", 0.03))
            idx_ = np.where(dentro)[0][mexe]
            v[idx_, 1] = alvo_[mexe] - af_.get("folga_m", 0.003) * 0.5
            obj.data.vertices.foreach_set("co", v.ravel()); obj.data.update()
            import bmesh
            bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
            reg = [bm.verts[i] for i in np.where(dentro | anel)[0]]
            for _ in range(10):
                bmesh.ops.smooth_vert(bm, verts=reg, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
            bm.to_mesh(obj.data); bm.free()
            print(f"[3d] placa na frente do rosto achatada: {len(idx_)} vértices (até {sobra.max() * 1000:.0f} mm)")

    # ------------------------------------------------------------ 1c. ENCAIXE DA MALHA NO DESENHO: puxa olhos, nariz, boca e
    # queixo ESCULPIDOS para onde estão no desenho (mantém as proporções da folha). "marcos_malha" no acessorios.json =
    # pares malha -> folha em px de entradas/frente_hd.png (medidos com marcos.py, que usa o mapa da frente salvo).
    mm = ACC.get("marcos_malha")
    if mm and (TRAB / f"{SLUG}-alinhamento.json").exists():
        m0 = json.load(open(TRAB / f"{SLUG}-alinhamento.json"))["mapa_frente"]

        def px3d(c_, l_):
            c_, l_ = np.asarray(c_, float), np.asarray(l_, float)
            if m0["aplicado"]:
                c_, l_ = (c_ - m0["tx"]) / m0["k"], (l_ - m0["ty"]) / m0["k"]
            return np.c_[m0["umin"] + (c_ - m0["x0"]) / (m0["x1"] - m0["x0"]) * (m0["umax"] - m0["umin"]),
                         m0["zmax"] - (l_ - m0["y0"]) / (m0["y1"] - m0["y0"]) * (m0["zmax"] - m0["zmin"])]
        src = px3d(*np.array(mm["malha"], float).T); dst = px3d(*np.array(mm["folha"], float).T)

        def U(r_):
            return np.where(r_ > 0, r_ * r_ * np.log(r_ + 1e-12), 0.0)
        n_ = len(src)
        A = np.zeros((n_ + 3, n_ + 3)); A[:n_, :n_] = U(np.linalg.norm(src[:, None] - src[None], axis=2))
        A[:n_, n_:] = np.c_[np.ones(n_), src]; A[n_:, :n_] = A[:n_, n_:].T
        sol = np.linalg.solve(A, np.r_[dst - src, np.zeros((3, 2))])       # deslocamento (dx, dz)
        obj.data.update()
        v = vertices(obj)
        nrm = np.empty(len(obj.data.vertices) * 3); obj.data.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(-1, 3)
        q_ = v[:, [0, 2]]
        dsp = U(np.linalg.norm(q_[:, None] - src[None], axis=2)) @ sol[:n_] + np.c_[np.ones(len(q_)), q_] @ sol[n_:]
        zr = dst[:, 1].min() - 0.03; zt = src[:, 1].max() + 0.03
        w_ = (np.clip((v[:, 2] - zr) / 0.03, 0, 1) * np.clip((zt - v[:, 2]) / 0.03, 0, 1)
              * np.clip((-nrm[:, 1] + 0.1) / 0.4, 0, 1))                     # só a frente da cabeça (rosto)
        v[:, 0] += w_ * dsp[:, 0]; v[:, 2] += w_ * dsp[:, 1]
        obj.data.vertices.foreach_set("co", v.ravel()); obj.data.update()
        print(f"[3d] malha encaixada no desenho: {len(src)} pontos, deslocamento máx {np.abs(w_[:, None] * dsp).max() * 1000:.0f} mm")

    # ------------------------------------------------------------ 1b. tira o FONE da malha (decisão do CEO p/ quem não usa)
    if "fone" in ACC.get("remover", []) and ACC.get("fone_malha", True):
        fz = ACC.get("fone_zona", {})
        v = vertices(obj)
        ex, ez, ey = fz.get("concha_x_min", 0.098), fz.get("concha_z", [1.515, 1.712]), fz.get("concha_y", [-0.118, 0.08])
        bz, by = fz.get("arco_z_min", 1.66), fz.get("arco_y", [-0.048, 0.052])
        concha = (np.abs(v[:, 0]) > ex) & (v[:, 2] > ez[0]) & (v[:, 2] < ez[1]) & (v[:, 1] > ey[0]) & (v[:, 1] < ey[1])
        arco = (v[:, 2] > bz) & (v[:, 1] > by[0]) & (v[:, 1] < by[1])
        zona = concha | arco
        c = np.array(fz.get("centro_cabeca", [0.0, 0.01, 1.635]))
        dv = v - c
        r = np.linalg.norm(dv, axis=1)
        u = dv / r[:, None]
        # borda = vértices fora da zona ligados a ela; o raio da cabeça sem fone é interpolado pela DIREÇÃO
        ed = np.empty(len(obj.data.edges) * 2, dtype=np.int64)
        obj.data.edges.foreach_get("vertices", ed)
        ed = ed.reshape(-1, 2)
        cruza = zona[ed[:, 0]] != zona[ed[:, 1]]
        borda = np.unique(np.where(zona[ed[cruza, 0]], ed[cruza, 1], ed[cruza, 0]))
        if len(borda) > 3000:
            borda = borda[np.linspace(0, len(borda) - 1, 3000).astype(int)]
        def idw(alvo, fonte, val, p=3):
            out = np.empty(len(alvo))
            for k0 in range(0, len(alvo), 4000):
                d_ = np.linalg.norm(alvo[k0:k0 + 4000, None, :] - fonte[None, :, :], axis=2) + 1e-4
                w = 1.0 / d_ ** p
                out[k0:k0 + 4000] = (w * val[None, :]).sum(1) / w.sum(1)
            return out
        # Raio a partir do centro da cabeça, interpolado pela DIREÇÃO a partir da borda da zona (some conchas e arco).
        # Nas conchas a lateral ainda "afunda" (até afundar_m no meio), porque o crânio é mais estreito que o cabelo de cima.
        iz = np.where(zona)[0]
        bz_ = borda
        r_novo = idw(u[iz], u[bz_], r[bz_])
        ang_borda = np.empty(len(iz))
        for k0 in range(0, len(iz), 4000):
            ang_borda[k0:k0 + 4000] = np.arccos(np.clip(u[iz[k0:k0 + 4000]] @ u[bz_].T, -1, 1)).min(1)
        t_ = np.clip(ang_borda / 0.22, 0, 1)
        fundo = t_ * t_ * (3 - 2 * t_) * concha[iz]
        r_novo -= fz.get("afundar_m", 0.0) * fundo
        v[iz] = c + u[iz] * r_novo[:, None]
        obj.data.vertices.foreach_set("co", v.ravel())
        obj.data.update()
        # refaz a malha por voxels (3 mm): tira dobras e camadas sobrepostas onde a concha foi "desinflada"
        rm = obj.modifiers.new("refazer", "REMESH")
        rm.mode = "VOXEL"
        rm.voxel_size = fz.get("voxel_m", 0.003)
        rm.adaptivity = 0.0
        bpy.ops.object.modifier_apply(modifier=rm.name)
        # alisa FORTE a região onde o fone estava (com margem): some a borda da concha e a lateral fica lisa como crânio
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        mg = fz.get("margem_m", 0.022)
        reg = [q for q in bm.verts if (ez[0] - mg < q.co.z < ez[1] + mg and abs(q.co.x) > ex - mg and ey[0] - mg < q.co.y < ey[1] + mg)
               or (q.co.z > bz - mg and by[0] - mg < q.co.y < by[1] + mg)]
        for _ in range(fz.get("alisar_vezes", 60)):
            bmesh.ops.smooth_vert(bm, verts=reg, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(obj.data)
        bm.free()
        print(f"[3d] fone tirado da malha: {zona.sum()} vértices desinflados (conchas {concha.sum()}, arco {arco.sum()}); "
              f"malha refeita com {len(obj.data.polygons)} faces")

    # ------------------------------------------------------------ 2. reduzir e suavizar
    faces = sum(len(p_.vertices) - 2 for p_ in obj.data.polygons)   # em triângulos
    if faces > TRIS:
        mod = obj.modifiers.new("reduzir", "DECIMATE")
        mod.ratio = TRIS / faces
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in obj.data.polygons:
        p.use_smooth = True
    print(f"[3d] triângulos: {faces} -> {len(obj.data.polygons)}")

    # ------------------------------------------------------------ 2b. alisa os óculos ESCULPIDOS (viram óculos modelados)
    if OCULOS:
        import bmesh
        _, _, (x0, y0, x1, y1), _ = carregar(ENT / "frente.png")
        v = vertices(obj)
        umin, umax, zmin, zmax = v[:, 0].min(), v[:, 0].max(), v[:, 2].min(), v[:, 2].max()
        xs = [l[0] for l in OCULOS["lentes"]] + [l[2] for l in OCULOS["lentes"]]
        ys = [l[1] for l in OCULOS["lentes"]] + [l[3] for l in OCULOS["lentes"]]
        X = lambda c: umin + (c - x0) / (x1 - x0) * (umax - umin)
        Z = lambda r: zmax - (r - y0) / (y1 - y0) * (zmax - zmin)
        xa, xb, za, zb = X(min(xs) - 7), X(max(xs) + 7), Z(max(ys) + 7), Z(min(ys) - 9)
        cab = v[v[:, 2] > zmax - 0.2 * (zmax - zmin)]
        ymeio = (cab[:, 1].min() + cab[:, 1].max()) / 2
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.normal_update()
        sel = [q for q in bm.verts if xa < q.co.x < xb and za < q.co.z < zb and q.co.y < ymeio]
        for _ in range(80):
            bmesh.ops.smooth_vert(bm, verts=sel, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        borda = {w for q in sel for e in q.link_edges for w in [e.other_vert(q)]} - set(sel)
        for _ in range(6):
            bmesh.ops.smooth_vert(bm, verts=list(borda), factor=0.3, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.to_mesh(obj.data)
        bm.free()
        print(f"[3d] óculos esculpidos alisados: {len(sel)} vértices")

    # ------------------------------------------------------------ 2c. CABELO: mechas esculpidas (topete + sulcos), mechas.py
    if ACC.get("cabelo") is not None:
        import bmesh
        sys.path.insert(0, str(RAIZ / "ferramentas" / "3d-folhas"))
        import mechas
        cc = mechas.cfg_cabelo(ACC)

        def normais(o):
            n_ = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("normal", n_)
            return n_.reshape(-1, 3)
        obj.data.update()
        w0 = mechas.mascara_geo(vertices(obj), normais(obj), cc, borda_m=0.02)
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        faces_cab = [f for f in bm.faces if all(w0[q.index] > 0.01 for q in f.verts)]
        arestas = list({e for f in faces_cab for e in f.edges})
        bmesh.ops.subdivide_edges(bm, edges=arestas, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
        v = vertices(obj)
        nv_ = normais(obj)
        d_ = mechas.relevo(v, nv_, cc)
        v = v + nv_ * d_[:, None]
        obj.data.vertices.foreach_set("co", v.ravel())
        obj.data.update()
        tri_ = sum(len(p_.vertices) - 2 for p_ in obj.data.polygons)
        print(f"[3d] cabelo esculpido: {len(faces_cab)} faces subdivididas, relevo até {d_.max() * 1000:.1f} mm "
              f"(sulco {d_.min() * 1000:.1f} mm); malha agora {tri_} triângulos")

    # ------------------------------------------------------------ 3. UV
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, area_weight=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    # mais pixels para a CABEÇA (rosto nítido): ilhas de UV da cabeça ficam ESCALA_UV_CABECA x maiores e reempacota
    esc = ACC.get("escala_uv_cabeca", 2.3)
    if esc > 1:
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        uvl = bm.loops.layers.uv.active
        bm.faces.ensure_lookup_table()
        pai = list(range(len(bm.faces)))

        def raiz(a):
            while pai[a] != a:
                pai[a] = pai[pai[a]]; a = pai[a]
            return a
        for ed_ in bm.edges:
            if len(ed_.link_faces) != 2:
                continue
            f1, f2 = ed_.link_faces
            uv1 = {l.vert.index: tuple(l[uvl].uv) for l in f1.loops}
            uv2 = {l.vert.index: tuple(l[uvl].uv) for l in f2.loops}
            if all(abs(uv1[q.index][0] - uv2[q.index][0]) < 1e-6 and abs(uv1[q.index][1] - uv2[q.index][1]) < 1e-6 for q in ed_.verts):
                pai[raiz(f1.index)] = raiz(f2.index)
        ilhas = {}
        for f in bm.faces:
            ilhas.setdefault(raiz(f.index), []).append(f)
        n_cab = 0
        for fs in ilhas.values():
            zmed = np.mean([f.calc_center_median().z for f in fs])
            if zmed > ACC.get("z_cabeca_uv", ALTURA * 0.808):
                lps = [l for f in fs for l in f.loops]
                cu = np.mean([l[uvl].uv[0] for l in lps]); cv = np.mean([l[uvl].uv[1] for l in lps])
                for l in lps:
                    l[uvl].uv = (cu + (l[uvl].uv[0] - cu) * esc, cv + (l[uvl].uv[1] - cv) * esc)
                n_cab += 1
        bm.to_mesh(obj.data)
        bm.free()
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
        bpy.ops.object.mode_set(mode="OBJECT")
        print(f"[3d] UV: {n_cab} ilhas da cabeça ampliadas {esc}x (de {len(ilhas)})")

    # ------------------------------------------------------------ 4. bake de posição e normal
    cena = bpy.context.scene
    cena.render.engine = "CYCLES"
    cena.cycles.device = "CPU"
    cena.cycles.samples = 1
    cena.render.bake.margin = 0
    cena.render.bake.use_clear = True
    v = vertices(obj)
    BMIN, TAM = v.min(0), v.max(0) - v.min(0)
    mat = bpy.data.materials.new("bake")
    mat.use_nodes = True
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    nt = mat.node_tree
    nt.nodes.clear()
    saida = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(emis.outputs[0], saida.inputs[0])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    alvo = nt.nodes.new("ShaderNodeTexImage")
    nt.nodes.active = alvo

    def vec_math(op, a, b):
        n = nt.nodes.new("ShaderNodeVectorMath")
        n.operation = op
        nt.links.new(a, n.inputs[0])
        n.inputs[1].default_value = b
        return n.outputs[0]

    def assar(nome, saida_geo, sub, div):
        img = bpy.data.images.new(nome, RES, RES, alpha=True, float_buffer=True)
        alvo.image = img
        x = vec_math("SUBTRACT", saida_geo, sub)
        x = vec_math("DIVIDE", x, div)
        x = vec_math("MULTIPLY", x, (0.9, 0.9, 0.9))
        x = vec_math("ADD", x, (0.05, 0.05, 0.05))
        nt.links.new(x, emis.inputs["Color"])
        bpy.ops.object.bake(type="EMIT")
        a = np.empty(RES * RES * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        return a.reshape(RES, RES, 4)[..., :3].copy()

    enc_p = assar("pos", geo.outputs["Position"], tuple(BMIN), tuple(TAM))
    enc_n = assar("nrm", geo.outputs["Normal"], (-1, -1, -1), (2, 2, 2))
    cobre = enc_p.sum(-1) > 0.1
    P = (enc_p[cobre] - 0.05) / 0.9 * TAM + BMIN
    N = (enc_n[cobre] - 0.05) / 0.9 * 2 - 1
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    np.savez_compressed(NPZ, P=P.astype(np.float32), N=N.astype(np.float32), cobre=cobre, V=v.astype(np.float32))
    obj.data.materials.clear()
    bpy.data.materials.remove(mat)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_BASE))
    print(f"[3d] pixels de textura cobertos: {cobre.sum()}")
else:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_BASE))
    obj = bpy.data.objects[SLUG]
    dados = np.load(NPZ)
    P, N, cobre, v = dados["P"].astype(np.float64), dados["N"].astype(np.float64), dados["cobre"], dados["V"]
    RES = cobre.shape[0]

# ---------------------------------------------------------------- 5. projeção das vistas da folha
# Cada vista = (imagem, azimute da câmera em graus: 0 = frente, 90 = lado esquerdo dele, 180 = costas, 270 = lado
# direito; None = descobrir pela silhueta dentro da faixa dada). Câmera em (sen a, -cos a, 0); "direita da imagem" = (cos a, sen a, 0).
VISTAS = [
    ("frente", 0, None),
    ("costas", 180, None),
    ("perfil_esquerdo", 90, None),       # folha: ele olha para a esquerda e vemos o lado ESQUERDO dele
    ("perfil_direito", 270, None),       # espelho do perfil (aproximação do lado direito)
    ("tres_quartos", None, (15, 75)),           # 3/4 de frente (folha: rosto virado para a esquerda da imagem)
    ("tres_quartos_costas", None, (195, 255)),  # 3/4 de costas
]
CEL = 0.002   # z-buffer com células de 2 mm
EPS = 0.012   # tolerância de profundidade (1,2 cm)
CAB = 0.20    # a cabeça (com fone) ocupa os 20% de cima da altura
zmin, zmax = v[:, 2].min(), v[:, 2].max()
relat = {}
CORES, PESOS, PESOS2, DOTS, NOMES = [], [], [], [], []


def trechos(linha):
    d = np.diff(np.r_[0, linha.astype(np.int8), 0])
    ini, fim = np.where(d == 1)[0], np.where(d == -1)[0]
    ok = (fim - ini) >= 3
    return list(zip(ini[ok], fim[ok]))


def mapa_por_linha(col, lin, alfa):
    """Deslocamento horizontal por linha que casa os trechos da silhueta da malha com os da folha
    (mão com mão, paletó com paletó). Devolve D[linha, coluna] (px) já suavizado entre linhas."""
    Hh, Ww = alfa.shape
    S = np.zeros((Hh, Ww), bool)
    S[np.clip(lin.astype(int), 0, Hh - 1), np.clip(col.astype(int), 0, Ww - 1)] = True
    S = S | np.roll(S, 1, 0) | np.roll(S, -1, 0) | np.roll(S, 1, 1) | np.roll(S, -1, 1)
    S = S & np.roll(S, 1, 0) & np.roll(S, -1, 0) & np.roll(S, 1, 1) & np.roll(S, -1, 1)
    A = alfa > 0.5
    D = np.zeros((Hh, Ww), np.float32)
    cc = np.arange(Ww, dtype=np.float32)
    casou = 0
    for r in range(Hh):
        sm, si = trechos(S[r]), trechos(A[r])
        if not sm or not si:
            continue
        if len(sm) == len(si) and len(sm) <= 6:
            xm = np.ravel(sm).astype(float); xi = np.ravel(si).astype(float); casou += 1
        else:
            xm = np.array([sm[0][0], sm[-1][1]], float); xi = np.array([si[0][0], si[-1][1]], float)
        D[r] = np.interp(cc, xm, xi) - cc
    for _ in range(6):   # suaviza entre linhas (sem degraus)
        D = (np.roll(D, 1, 0) + 2 * D + np.roll(D, -1, 0)) / 4
    return D, casou


def iou_silhueta(az, alfa, caixa):
    x0, y0, x1, y1 = caixa
    a = math.radians(az)
    r = np.array([math.cos(a), math.sin(a), 0.0])
    u, uv_ = P @ r, v @ r
    col = (x0 + (u - uv_.min()) / (uv_.max() - uv_.min()) * (x1 - x0)).astype(int)
    lin = (y0 + (zmax - P[:, 2]) / (zmax - zmin) * (y1 - y0)).astype(int)
    S = np.zeros(alfa.shape, bool)
    S[np.clip(lin, 0, alfa.shape[0] - 1), np.clip(col, 0, alfa.shape[1] - 1)] = True
    D = S | np.roll(S, 1, 0) | np.roll(S, -1, 0) | np.roll(S, 1, 1) | np.roll(S, -1, 1)
    A = alfa > 0.5
    return (D & A).sum() / (D | A).sum()


# ABAS que se projetam na frente do rosto (aba de boné/chapéu): a forma 3D pode pô-las mais baixas que o desenho e elas
# "roubam" as sobrancelhas/olhos na vista de frente. Elas não tapam o rosto nas vistas de frente/3-4 e ganham a cor da
# vizinhança (o próprio boné), não a da folha.
def _abas():
    Hh = zmax - zmin
    cabeca = P[:, 2] > zmax - 0.12 * Hh
    ref = {}
    banda = (P[:, 2] > zmax - 0.20 * Hh) & (P[:, 2] < zmax - 0.05 * Hh)
    for xb in np.arange(-0.14, 0.141, 0.02):
        sel = banda & (np.abs(P[:, 0] - xb) < 0.01)
        if sel.sum() < 50:
            continue
        frente_por_z = []
        zs_ = P[sel, 2]
        for z_ in np.arange(zs_.min(), zs_.max(), 0.01):
            q = sel & (np.abs(P[:, 2] - z_) < 0.005)
            if q.any():
                frente_por_z.append(P[q, 1].min())
        if frente_por_z:
            ref[round(float(xb), 2)] = float(np.median(frente_por_z))
    if not ref:
        return np.zeros(len(P), bool)
    xs_r = np.array(sorted(ref)); ys_r = np.array([ref[k] for k in xs_r])
    yref = np.interp(P[:, 0], xs_r, ys_r)
    m = cabeca & (P[:, 1] < yref - 0.03)
    return m


ABA = _abas() if ACC.get("detectar_abas", False) else np.zeros(len(P), bool)   # ligar só para boné/chapéu com aba
if ABA.sum() > 2000:
    print(f"[3d] aba na frente do rosto detectada: {int(ABA.sum())} pixels (não tapa o rosto; cor da vizinhança)")
else:
    ABA[:] = False
np.save(TRAB / f"{SLUG}-aba.npy", ABA)      # rosto_retrato.py também ignora a aba
for nome, az, faixa in VISTAS:
    arq = ENT / f"{nome}.png"
    if not arq.exists():
        continue
    if nome == "frente" and (ENT / "frente_hd.png").exists():
        arq = ENT / "frente_hd.png"   # frente com o close do rosto encaixado (rosto_hd.py)
    cor, alfa, (x0, y0, x1, y1), bordas = carregar(arq)
    if az is None:   # descobre o ângulo da vista 3/4 pela silhueta (o que mais se sobrepõe)
        cands = np.arange(faixa[0], faixa[1] + 1, 3)
        ious = [iou_silhueta(a_, alfa, (x0, y0, x1, y1)) for a_ in cands]
        az = float(cands[int(np.argmax(ious))])
        relat[nome + "_angulo"] = dict(graus=az, iou=round(float(max(ious)), 3))
    ar = math.radians(az)
    d = np.array([math.sin(ar), -math.cos(ar), 0.0]); dir_ = np.array([math.cos(ar), math.sin(ar), 0.0])
    u, uv_ = P @ dir_, v @ dir_
    umin, umax = uv_.min(), uv_.max()
    col = x0 + (u - umin) / (umax - umin) * (x1 - x0)
    lin = y0 + (zmax - P[:, 2]) / (zmax - zmin) * (y1 - y0)
    # visibilidade: profundidade de cada ponto vs. o mais próximo da câmera naquela célula
    prof = -(P @ d)
    cu = ((u - umin) / CEL).astype(int); cz = ((P[:, 2] - zmin) / CEL).astype(int)
    zb = np.full((cz.max() + 3, cu.max() + 3), np.inf)
    tapa = ~ABA if (az % 360 <= 60 or az % 360 >= 300) else np.ones(len(P), bool)
    np.minimum.at(zb, (cz[tapa] + 1, cu[tapa] + 1), prof[tapa])
    zb2 = zb.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            zb2 = np.minimum(zb2, np.roll(np.roll(zb, dy, 0), dx, 1))
    vis = prof <= zb2[cz + 1, cu + 1] + EPS

    # --- alinhamento do CORPO linha a linha (só abaixo da cabeça; a cabeça tem alinhamento próprio logo abaixo)
    Dl, casou = mapa_por_linha(col, lin, alfa)
    zc_alto0 = zmax - (CAB - 0.03) * (zmax - zmin)
    corpo_w = 1 - suave(zc_alto0 - 0.05, zc_alto0, P[:, 2])
    col = col + corpo_w * amostrar(Dl, col, lin)
    # --- alinhamento fino da CABEÇA: bordas da malha (normais vistas desta câmera) x bordas da folha
    H = alfa.shape[0]
    rn = np.zeros((H, H, 3)); cnt = np.zeros((H, H))
    li, ci = np.clip(lin.astype(int), 0, H - 1), np.clip(col.astype(int), 0, H - 1)
    np.add.at(rn, (li[vis], ci[vis]), N[vis]); np.add.at(cnt, (li[vis], ci[vis]), 1)
    rn = rn / np.maximum(cnt, 1)[..., None]
    for _ in range(2):  # fecha buraquinhos
        vazio = cnt == 0
        viz = sum(np.roll(np.roll(rn, a, 0), b, 1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4
        rn[vazio] = viz[vazio]
    bmalha = borrar(sum(grad(rn[..., k]) for k in range(3)))
    lcab = y0 + CAB * (y1 - y0)
    linhas_cab = alfa[int(y0):int(lcab)] > 0.5
    cs = np.where(linhas_cab.any(0))[0]
    jan = (max(int(y0) - 12, 0), int(lcab) + 12, max(cs.min() - 12, 0), min(cs.max() + 12, H))
    pont, k, ty, tx, s, ddy, ddx = registrar(bordas, bmalha, jan, np.linspace(0.94, 1.06, 13), 14)
    zc_alto = zmax - (CAB - 0.03) * (zmax - zmin)
    hcab = suave(zc_alto - 0.05, zc_alto, P[:, 2])          # 1 na cabeça, 0 do pescoço para baixo
    col_c, lin_c = col, lin
    if pont > 0.15 and abs(s - 1) < 0.059 and max(abs(ddy), abs(ddx)) < 14:
        col_c = col + hcab * (k * col + tx - col)
        lin_c = lin + hcab * (k * lin + ty - lin)
    relat[nome] = dict(pontuacao=round(float(pont), 3), escala=round(float(s), 3), dy=int(ddy), dx=int(ddx))
    if nome == "frente":   # guarda o mapa malha -> imagem da frente (usado para pôr os óculos modelados)
        aplicado = col_c is not col
        mapa_frente = dict(x0=float(x0), y0=float(y0), x1=float(x1), y1=float(y1), umin=float(umin), umax=float(umax),
                           zmin=float(zmin), zmax=float(zmax), k=float(k), ty=float(ty), tx=float(tx), aplicado=aplicado)
        relat["mapa_frente"] = mapa_frente
    # --- na FRENTE, o rosto (óculos, nariz, boca) tem alinhamento próprio: os óculos esculpidos x os pintados
    #     (pulado quando os óculos são modelados: aí os esculpidos foram alisados e os pintados apagados)
    if nome == "frente" and not OCULOS:
        hh, cxh, lh = lcab - y0, (cs.min() + cs.max()) / 2, cs.max() - cs.min()
        janr = (int(y0 + 0.30 * hh), int(y0 + 0.85 * hh), int(cxh - 0.30 * lh), int(cxh + 0.30 * lh))
        pf, kf, tyf, txf, sf, dyf, dxf = registrar(bordas, bmalha, janr, np.linspace(0.92, 1.08, 17), 12)
        relat["rosto"] = dict(pontuacao=round(float(pf), 3), escala=round(float(sf), 3), dy=int(dyf), dx=int(dxf))
        if pf > 0.15 and abs(sf - 1) < 0.079 and max(abs(dyf), abs(dxf)) < 12:
            # peso do rosto: caixa suave em volta da janela (em coordenadas da malha), só na cabeça
            wf = (suave(janr[0] - 14, janr[0] + 2, lin) * (1 - suave(janr[1] - 2, janr[1] + 14, lin))
                  * suave(janr[2] - 14, janr[2] + 2, col) * (1 - suave(janr[3] - 2, janr[3] + 14, col)) * hcab)
            col_c = col_c + wf * (kf * col + txf - col_c)
            lin_c = lin_c + wf * (kf * lin + tyf - lin_c)
    col, lin = col_c, lin_c
    if nome == "frente":
        # imagem da GEOMETRIA no mesmo enquadramento da folha (para marcar pontos e conferir o encaixe)
        L_ = np.array([0.35, -1.0, 0.55]); L_ /= np.linalg.norm(L_)
        som = np.clip(N @ L_, 0, 1)
        gimg = np.zeros((H, H)); gcnt = np.zeros((H, H))
        li2, ci2 = np.clip(lin.astype(int), 0, H - 1), np.clip(col.astype(int), 0, H - 1)
        np.add.at(gimg, (li2[vis], ci2[vis]), som[vis]); np.add.at(gcnt, (li2[vis], ci2[vis]), 1)
        gimg = gimg / np.maximum(gcnt, 1)
        gi = bpy.data.images.new("geo", H, H, alpha=False)
        gp = np.ones((H, H, 4), np.float32); gp[..., 0] = gp[..., 1] = gp[..., 2] = gimg[::-1]
        gi.pixels.foreach_set(gp.ravel()); gi.filepath_raw = str(TRAB / f"{SLUG}-geo-frente.png"); gi.file_format = "PNG"; gi.save()
        bpy.data.images.remove(gi)
        # ALINHAMENTO POR PONTOS (TPS): cada ponto da geometria (nariz, boca, queixo...) puxa o ponto certo da folha
        mk = ACC.get("marcos_frente")
        if mk and len(mk.get("malha", [])) >= 3:
            src = np.array(mk["malha"], float); dst = np.array(mk["folha"], float)

            def U(r):
                return np.where(r > 0, r * r * np.log(r + 1e-12), 0.0)
            n_ = len(src)
            K = U(np.linalg.norm(src[:, None] - src[None], axis=2))
            Pm = np.c_[np.ones(n_), src]
            A = np.zeros((n_ + 3, n_ + 3)); A[:n_, :n_] = K; A[:n_, n_:] = Pm; A[n_:, :n_] = Pm.T
            sol = np.linalg.solve(A, np.r_[dst, np.zeros((3, 2))])
            pts = np.c_[col, lin]
            out = np.zeros_like(pts)
            for k0 in range(0, len(pts), 200000):
                q_ = pts[k0:k0 + 200000]
                Kq = U(np.linalg.norm(q_[:, None] - src[None], axis=2))
                out[k0:k0 + 200000] = Kq @ sol[:n_] + np.c_[np.ones(len(q_)), q_] @ sol[n_:]
            wt = hcab[:, None]
            col, lin = (pts * (1 - wt) + out * wt).T
            relat["marcos_frente"] = f"{n_} pontos (TPS)"

    if nome == "frente":
        # ROSTO da frente: máscara do rosto (mascara_rosto.py) para o rosto vir SÓ da frente
        ROSTO_IMG = np.zeros(alfa.shape, np.float32)
        if (ENT / "rosto_mascara.png").exists():
            _im = bpy.data.images.load(str(ENT / "rosto_mascara.png"))
            _w, _h = _im.size
            _px = np.empty(_w * _h * 4, np.float32); _im.pixels.foreach_get(_px)
            bpy.data.images.remove(_im)
            ROSTO_IMG = _px.reshape(_h, _w, 4)[::-1, :, 0].copy()
        F_ROSTO = amostrar(ROSTO_IMG, col, lin) * suave(0.25, 0.5, -N[:, 1])
        if ABA.any():
            F_ROSTO[ABA] = 0
        print(f"[3d] rosto só da frente: {int((F_ROSTO > 0.5).sum())} pixels")
    c = amostrar(cor, col, lin)
    a = amostrar(alfa, col, lin)
    dot = N @ d
    fa = np.where(a > 0.5, 1.0, 0.02)     # fora do recorte da folha: quase sem peso
    # vistas 3/4 valem um pouco menos e NÃO pintam a cabeça (o rosto vem da frente em alta + perfis)
    peso_vista = 1.0 if az % 90 == 0 else 0.7 * (1 - hcab)
    if nome == "frente":
        peso_vista = 1.0 + 1.0 * hcab                   # na cabeça, a frente (rosto em alta) manda mais
    # expoente: na cabeça a frente pinta mais longe (bochechas) e as laterais só o que é bem de lado (fone, orelha)
    lateral = az % 180 != 0
    expo = 4 + 8 * hcab if lateral else 4 - 2 * hcab * (nome == "frente")
    CORES.append(c.astype(np.float32)); DOTS.append(dot.astype(np.float32)); NOMES.append(nome)
    PESOS.append((np.clip(dot, 0, 1) ** expo * vis * fa * peso_vista).astype(np.float32))
    PESOS2.append((np.clip(dot, 0, 1) ** expo * fa * peso_vista).astype(np.float32))
    print(f"[3d] vista {nome} ({az:.0f} graus): visíveis {vis.mean():.0%}, linhas casadas {casou}, cabeça {relat[nome]}")
print(f"[3d] alinhamentos: {relat}")
json.dump(relat, open(TRAB / f"{SLUG}-alinhamento.json", "w"), indent=1)

CORES, PESOS, PESOS2, DOTS = np.stack(CORES), np.stack(PESOS), np.stack(PESOS2), np.stack(DOTS)
if ABA.any():
    PESOS[:, ABA] = 0; PESOS2[:, ABA] = 0
# ROSTO: só a vista de FRENTE pinta o rosto (as vistas 3/4 e de lado, mal alinhadas, punham cabelo/sombra na pele)
if ACC.get("rosto_so_frente", True) and "frente" in NOMES:
    iF0 = NOMES.index("frente")
    for k_ in range(len(NOMES)):
        if k_ != iF0:
            PESOS[k_] *= (1 - F_ROSTO); PESOS2[k_] *= (1 - F_ROSTO)
    PESOS[iF0] = np.maximum(PESOS[iF0], F_ROSTO * 0.5)        # mesmo nas bochechas viradas, a frente vale
# Região dos ÓCULOS (rosto de frente): só a FRENTE limpa pinta (as vistas 3/4 e de lado têm os óculos pintados,
# que viravam "óculos fantasma" por baixo dos óculos 3D)
if OCULOS and "frente" in NOMES:
    m_ = mapa_frente
    def _xz(cx, cy):
        if m_["aplicado"]:
            cx, cy = (cx - m_["tx"]) / m_["k"], (cy - m_["ty"]) / m_["k"]
        return (m_["umin"] + (cx - m_["x0"]) / (m_["x1"] - m_["x0"]) * (m_["umax"] - m_["umin"]),
                m_["zmax"] - (cy - m_["y0"]) / (m_["y1"] - m_["y0"]) * (m_["zmax"] - m_["zmin"]))
    xs_o = [l[0] for l in OCULOS["lentes"]] + [l[2] for l in OCULOS["lentes"]] + list(OCULOS.get("hastes_x", []))
    ys_o = [l[1] for l in OCULOS["lentes"]] + [l[3] for l in OCULOS["lentes"]]
    xa_, za_ = _xz(min(xs_o) - 6, max(ys_o) + 6)
    xb_, zb_ = _xz(max(xs_o) + 6, min(ys_o) - 6)
    zona_o = (P[:, 0] > xa_) & (P[:, 0] < xb_) & (P[:, 2] > za_) & (P[:, 2] < zb_) & (N[:, 1] < -0.05)
    iF_ = NOMES.index("frente")
    for k_ in range(len(NOMES)):
        if k_ != iF_:
            PESOS[k_][zona_o] = 0; PESOS2[k_][zona_o] = 0
    print(f"[3d] região dos óculos só com a frente limpa: {int(zona_o.sum())} pixels")


def pele(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    return (r > g) & (g > b) & (r - b > 0.18) & (r > 0.3)


# Regra pele x roupa (abaixo do pescoço): se uma vista de lado/3-4 diz PELE mas a frente/costas (que alinham melhor
# braço e tronco) dizem ROUPA, vale a roupa — é a mão da folha "pintando" o quadril quando o braço da malha está noutro lugar.
iF, iB = NOMES.index("frente"), NOMES.index("costas")
cor_fb = np.where((N[:, 1] < 0)[:, None], CORES[iF], CORES[iB])
roupa_fb = ~pele(cor_fb)
corpo_baixo = hcab < 0.5
for k_, nome_ in enumerate(NOMES):
    if nome_ in ("frente", "costas"):
        continue
    m_ = pele(CORES[k_]) & roupa_fb & corpo_baixo
    PESOS[k_][m_] = 0; PESOS2[k_][m_] = 0
    print(f"[3d] regra pele x roupa: {nome_} perdeu {m_.mean():.1%} dos pontos")


def media_robusta(W):
    """Média ponderada das vistas; 2 rodadas descartando a cor que discorda das outras (ex.: a mão pintada no quadril)."""
    m = (CORES * W[..., None]).sum(0) / np.maximum(W.sum(0), 1e-9)[:, None]
    for _ in range(3):
        e = np.linalg.norm(CORES - m[None], axis=2)
        W2 = W / (1 + (e / 0.10) ** 2)
        m = (CORES * W2[..., None]).sum(0) / np.maximum(W2.sum(0), 1e-9)[:, None]
    return m


pesos = PESOS.sum(0)
cor_melhor = CORES[np.argmax(DOTS, 0), np.arange(len(P))]
final = np.where(pesos[:, None] > 0.02, media_robusta(PESOS),
                 np.where(PESOS2.sum(0)[:, None] > 1e-4, media_robusta(PESOS2), cor_melhor))
# Pontos CEGOS (nenhuma vista da folha mostra: lateral do quadril atrás da mão, parte de dentro do braço...):
# copia a cor da superfície vizinha mais parecida (perto em 3D E virada para o mesmo lado), não da peça da frente.
from mathutils import Vector
from mathutils.kdtree import KDTree

cego = (pesos < 0.02) | ABA
conhecido = np.where(~cego)[0][::2]
arv = KDTree(len(conhecido))
for i, q in enumerate(P[conhecido]):
    arv.insert(Vector(q), i)
arv.balance()
for i in np.where(cego)[0]:
    viz = arv.find_n(Vector(P[i]), 24)
    js = np.array([conhecido[j] for _, j, _ in viz])
    ds = np.array([dd for _, _, dd in viz])
    nota = ds + 0.03 * (1 - N[js] @ N[i])          # 3 cm de "penalidade" para normal oposta
    melhores = js[np.argsort(nota)[:4]]
    final[i] = final[melhores].mean(0)
print(f"[3d] pontos cegos preenchidos pela vizinhança: {cego.sum()} ({cego.mean():.1%})")
if ABA.any():
    # aba = parte do chapéu/boné: cor do topo do chapéu logo atrás e acima dela (mediana)
    za0, za1 = P[ABA, 2].min(), P[ABA, 2].max()
    copa = (~ABA) & ~cego & (P[:, 2] > za0) & (P[:, 2] < za1 + 0.07) & (N[:, 2] > 0.25) & (np.abs(P[:, 0]) < 0.08)
    if copa.sum() > 100:
        cor_copa = np.median(final[copa], axis=0)
        sombra = np.where(N[ABA, 2] < -0.3, 0.7, 1.0)[:, None]          # parte de baixo da aba um pouco mais escura
        final[ABA] = cor_copa[None] * sombra
        print(f"[3d] aba pintada com a cor da copa: {np.round(cor_copa * 255).astype(int).tolist()}")
# ---------------------------------------------------------------- 5b. decalque NÍTIDO do "M" nas conchas do fone
FONE = ACC.get("fone")
if FONE and "fone" not in ACC.get("remover", []) and (ENT / "decal_fone.png").exists():
    dimg = bpy.data.images.load(str(ENT / "decal_fone.png"))
    dw, dh = dimg.size
    dpx = np.empty(dw * dh * 4, np.float32); dimg.pixels.foreach_get(dpx)
    dpx = dpx.reshape(dh, dw, 4)[::-1].copy()          # linha 0 = topo
    bpy.data.images.remove(dimg)
    zz, yy, xm = FONE["zona"]["z"], FONE["zona"]["y"], FONE["zona"]["x_min"]
    if FONE["zona"].get("relativa_a_altura", True) and abs(ALTURA - 1.82) > 0.01:   # medidas do gerente (1,82 m)
        _k = ALTURA / 1.82
        zz, yy, xm = [zz[0] * _k, zz[1] * _k], [yy[0] * _k, yy[1] * _k], xm * _k
    tam = FONE["altura_m"] / 0.80                      # a letra ocupa 80% da altura do decalque
    for lado in (1, -1):
        sel = ((lado * P[:, 0] > xm) & (P[:, 2] > zz[0]) & (P[:, 2] < zz[1]) & (P[:, 1] > yy[0]) & (P[:, 1] < yy[1])
               & (lado * N[:, 0] > 0.55))
        if sel.sum() < 200:
            continue
        xmax = np.percentile(lado * P[sel, 0], 98)
        face = sel & (lado * P[:, 0] > xmax - 0.015)
        yc, zc = P[face, 1].mean(), P[face, 2].mean()
        # tira o "M" borrado da projeção: amarelos da concha viram a cor escura da concha
        r_, g_, b_ = final[:, 0], final[:, 1], final[:, 2]
        concha_toda = ((lado * P[:, 0] > xm - 0.01) & (P[:, 2] > zz[0]) & (P[:, 2] < zz[1]) & (P[:, 1] > yy[0]) & (P[:, 1] < yy[1]))
        amarelo = concha_toda & (r_ > 0.35) & (r_ - b_ > 0.18) & (g_ - b_ > 0.08) & (g_ > 0.45 * r_)   # "M"/"W" borrado em toda a concha
        escuro = np.median(final[sel & ~amarelo], axis=0)
        final[amarelo] = escuro
        u = 0.5 + lado * (P[:, 1] - yc) / tam
        v = 0.5 - (P[:, 2] - zc) / tam
        dentro_d = sel & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        cd = amostrar(dpx, u[dentro_d] * (dw - 1), v[dentro_d] * (dh - 1))
        t_ = np.clip((lado * N[dentro_d, 0] - 0.55) / 0.25, 0, 1)
        a_ = cd[:, 3] * t_
        final[dentro_d] = final[dentro_d] * (1 - a_[:, None]) + cd[:, :3] * a_[:, None]
        print(f"[3d] decalque do fone ({'esq' if lado > 0 else 'dir'}): centro y={yc:.3f} z={zc:.3f}, {int((a_ > 0.5).sum())} px")

tex = np.zeros((RES, RES, 3), np.float32)
tex[cobre] = final
ok = cobre.copy()
for _ in range(24):  # espalha a cor para fora das ilhas de UV (evita costura escura)
    s = np.zeros_like(tex); c = np.zeros((RES, RES), np.float32)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s += np.roll(np.roll(tex * ok[..., None], dy, 0), dx, 1)
        c += np.roll(np.roll(ok.astype(np.float32), dy, 0), dx, 1)
    novo = (~ok) & (c > 0)
    tex[novo] = s[novo] / c[novo][:, None]
    ok |= novo

img = bpy.data.images.new(f"{SLUG}-textura", RES, RES, alpha=False)
px = np.ones((RES, RES, 4), np.float32)
px[..., :3] = np.clip(tex, 0, 1)
img.pixels.foreach_set(px.ravel())
img.filepath_raw = str(TRAB / f"{SLUG}-textura.png")
img.file_format = "PNG"
img.save()
import shutil as _sh
_sh.copy(TRAB / f"{SLUG}-textura.png", TRAB / f"{SLUG}-textura-base.png")   # base das vistas (rosto_retrato.py lê esta)

# ---------------------------------------------------------------- 6. material final e arquivos
mat2 = bpy.data.materials.new(f"{SLUG}-pele")
mat2.use_nodes = True
bsdf = mat2.node_tree.nodes["Principled BSDF"]
tx_ = mat2.node_tree.nodes.new("ShaderNodeTexImage")
tx_.image = img
mat2.node_tree.links.new(tx_.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.8
bsdf.inputs["Metallic"].default_value = 0.0
obj.data.materials.clear()
obj.data.materials.append(mat2)
img.pack()


def _material(nome, cor, rug):
    mo = bpy.data.materials.new(nome)
    mo.use_nodes = True
    b = mo.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    try:
        b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError:
        pass
    return mo


def _juntar(corpo, ob):
    """Junta a peça no corpo; o grupo 'rigido_cabeca' faz o esqueleto prender a peça 100% no osso da cabeça."""
    vg = ob.vertex_groups.new(name="rigido_cabeca")
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    for o in bpy.context.scene.objects:
        o.select_set(o in (ob, corpo))
    bpy.context.view_layer.objects.active = corpo
    bpy.ops.object.join()


def _srgb_para_linear(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def construir_orelhas(corpo, cfg, cor_pele):
    """Orelhas estilo Pixar: elipsoide achatado com a concha afundada e a borda (hélice) por cima e atrás.
    Coladas na lateral da cabeça (a parte de dentro entra um pouco na cabeça). Devolve {lado: ponto de cima/frente}."""
    import bmesh
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(corpo, bpy.context.evaluated_depsgraph_get())
    h, w, t = cfg["altura_m"], cfg["largura_m"], cfg["espessura_m"]
    zc, yc = cfg["z_centro_m"], cfg["y_centro_m"]
    topo = {}
    mat = _material("orelha", tuple(_srgb_para_linear(cor_pele)), 0.55)
    for lado in (1, -1):
        hit = bvh.ray_cast(Vector((lado * 0.6, yc, zc)), Vector((-lado, 0, 0)))
        xs = hit[0].x if hit[0] is not None else lado * 0.12
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1.0)
        for q in bm.verts:
            x, y, z = q.co
            # concha: bacia na face de fora, um pouco para a frente e para baixo (o lóbulo fica embaixo)
            if x > 0:
                d2 = ((y + 0.18) / 0.62) ** 2 + ((z + 0.08) / 0.62) ** 2
                if d2 < 1:
                    x -= 0.85 * x * (1 - d2) ** 1.5
            # orelha um pouco mais larga em cima que embaixo
            y *= 1.0 + 0.12 * z
            q.co = Vector((x * t / 2, y * w / 2, z * h / 2))
        rot = (Matrix.Rotation(math.radians(-lado * cfg["abertura_graus"]), 4, "Z")
               @ Matrix.Rotation(math.radians(-cfg["inclinacao_graus"]), 4, "X"))
        if lado < 0:
            bmesh.ops.scale(bm, vec=(-1, 1, 1), verts=bm.verts)
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
        bmesh.ops.translate(bm, vec=(xs + lado * (t / 2 - 0.007), yc, zc), verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        cima = max(bm.verts, key=lambda q: q.co.z - 0.3 * q.co.y).co.copy()
        me = bpy.data.meshes.new(f"orelha_{lado}")
        bm.to_mesh(me); bm.free()
        for p_ in me.polygons:
            p_.use_smooth = True
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"orelha_{lado}", me)
        bpy.context.scene.collection.objects.link(ob)
        _juntar(corpo, ob)
        topo[lado] = cima
    print(f"[3d] orelhas modeladas (cor da pele {np.round(cor_pele, 3).tolist()})")
    return topo


def construir_oculos(corpo, m, oc, topo_orelhas=None):
    """Óculos 3D (aro retangular arredondado, ponte e hastes) no lugar exato dos óculos da folha:
    frente lisa e ENCOSTADA no rosto (apoiada no nariz), preto fosco, hastes seguindo a cabeça até as orelhas."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(corpo, bpy.context.evaluated_depsgraph_get())

    def xz(cx, cy):
        if m["aplicado"]:
            cx, cy = (cx - m["tx"]) / m["k"], (cy - m["ty"]) / m["k"]
        return (m["umin"] + (cx - m["x0"]) / (m["x1"] - m["x0"]) * (m["umax"] - m["umin"]),
                m["zmax"] - (cy - m["y0"]) / (m["y1"] - m["y0"]) * (m["zmax"] - m["zmin"]))

    def sup(x, z):   # y da pele vista de frente
        h = bvh.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
        return h[0].y if h[0] is not None else None

    def lateral(y, z, lado):   # x da pele vista de lado
        h = bvh.ray_cast(Vector((lado * 0.6, y, z)), Vector((-lado, 0, 0)))
        return h[0].x if h[0] is not None else None

    af, pf = oc["afastamento_m"], oc["profundidade_m"]
    bm = bmesh.new()

    def contorno(a0, b0, a1, b1, r, n=12):
        pts = []
        for (cx, cy, t0) in ((a0 + r, b0 + r, 180), (a1 - r, b0 + r, 270), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90)):
            for i in range(n + 1):
                t = math.radians(t0 + 90 * i / n)
                pts.append((cx, cy, t))
        return pts

    e, r = oc["espessura"], oc["raio"]
    conts = [contorno(*l, r) for l in oc["lentes"]]
    l0, l1 = oc["lentes"]
    p0, p1 = oc["ponte"]
    # amostras da pele embaixo do aro e da ponte (nariz)
    amostras = []
    for cont in conts:
        for cx, cy, t in cont:
            for rr in (r, r - e / 2, r - e):
                x_, z_ = xz(cx + rr * math.cos(t), cy + rr * math.sin(t))
                y_ = sup(x_, z_)
                if y_ is not None:
                    amostras.append((x_, y_))
    for fx in np.linspace(l0[2] - 2, l1[0] + 2, 7):
        x_, z_ = xz(fx, (p0 + p1) / 2)
        y_ = sup(x_, z_)
        if y_ is not None:
            amostras.append((x_, y_))
    A_ = np.array(amostras)
    xc = (A_[:, 0].min() + A_[:, 0].max()) / 2
    dx = A_[:, 0] - xc
    coef = np.linalg.lstsq(np.c_[np.ones_like(dx), dx ** 2, dx ** 4], A_[:, 1], rcond=None)[0]
    ajuste = coef[0] + coef[1] * dx ** 2 + coef[2] * dx ** 4
    a_ = coef[0] + (A_[:, 1] - ajuste).min()            # encosta no ponto mais saliente (nariz/maçã do rosto)
    placa = lambda x: a_ + coef[1] * (x - xc) ** 2 + coef[2] * (x - xc) ** 4
    folga = (A_[:, 1] - (a_ + coef[1] * dx ** 2 + coef[2] * dx ** 4))
    folgas_aro = []
    for cont in conts:
        ext = [xz(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, t in cont]
        inn = [xz(cx + (r - e) * math.cos(t), cy + (r - e) * math.sin(t)) for cx, cy, t in cont]
        n = len(cont)
        # o aro ACOMPANHA o rosto (encostado, ~af da pele), suavizado ao longo da volta; nunca entra na pele
        ys_o = np.array([sup(x, z) if sup(x, z) is not None else placa(x) for x, z in ext])
        ys_i = np.array([sup(x, z) if sup(x, z) is not None else placa(x) for x, z in inn])
        alvo = np.minimum(ys_o, ys_i) - af
        yf = alvo.copy()
        for _ in range(3):
            yf = np.convolve(np.r_[yf[-6:], yf, yf[:6]], np.ones(13) / 13, "valid")
            yf = np.minimum(yf, alvo)
        folgas_aro.append(np.minimum(ys_o, ys_i) - yf)
        # vértices separados para a FRENTE (lisa) e para as laterais (quina viva): sem facetas e sem "cano"
        OF = [bm.verts.new((x, y_ - pf, z)) for (x, z), y_ in zip(ext, yf)]
        OB = [bm.verts.new((x, y_, z)) for (x, z), y_ in zip(ext, yf)]
        IF = [bm.verts.new((x, y_ - pf, z)) for (x, z), y_ in zip(inn, yf)]
        IB = [bm.verts.new((x, y_, z)) for (x, z), y_ in zip(inn, yf)]
        OF2 = [bm.verts.new(q_.co) for q_ in OF]
        IF2 = [bm.verts.new(q_.co) for q_ in IF]
        OB2 = [bm.verts.new(q_.co) for q_ in OB]
        IB2 = [bm.verts.new(q_.co) for q_ in IB]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((OF2[i], OF2[j], IF2[j], IF2[i])); bm.faces.new((OB2[i], IB2[i], IB2[j], OB2[j]))
            bm.faces.new((OF[i], OB[i], OB[j], OF[j])); bm.faces.new((IF[i], IF[j], IB[j], IB[i]))
    # ponte: segue a curva da placa, entre as lentes
    xa_, za_ = xz(l0[2] - 3, p0)
    xb_, zb2_ = xz(l1[0] + 3, p1)
    xs_p = np.linspace(xa_, xb_, 6)
    yp_ = np.array([min((sup(x, za_) or placa(x)), (sup(x, zb2_) or placa(x))) - af for x in xs_p])
    yp_ = np.minimum(np.convolve(np.r_[yp_[:1], yp_, yp_[-1:]], np.ones(3) / 3, "valid"), yp_)
    fr = [bm.verts.new((x, y_ - pf, za_)) for x, y_ in zip(xs_p, yp_)] + [bm.verts.new((x, y_ - pf, zb2_)) for x, y_ in zip(xs_p[::-1], yp_[::-1])]
    tr = [bm.verts.new((x, y_, za_)) for x, y_ in zip(xs_p, yp_)] + [bm.verts.new((x, y_, zb2_)) for x, y_ in zip(xs_p[::-1], yp_[::-1])]
    bm.faces.new(fr); bm.faces.new(tr[::-1])
    for i in range(len(fr)):
        j = (i + 1) % len(fr)
        bm.faces.new((fr[i], tr[i], tr[j], fr[j]))
    # hastes: tubo fino que sai da quina de fora do aro e vai, rente à cabeça, até o alto da orelha
    h0, h1 = oc["hastes_y"]
    for lado, lente, xa in ((-1, l0, l0[0] + 2), (1, l1, l1[2] - 2)):
        xs_, zs_ = xz(xa, (h0 + h1) / 2)
        ys_ = (sup(xs_, zs_) or placa(xs_)) - af - pf / 2
        if topo_orelhas and lado in topo_orelhas:
            fim = topo_orelhas[lado]
            xe, ye, ze = fim.x - lado * 0.004, fim.y + 0.004, fim.z - 0.004
        else:
            xe, ye, ze = xs_ + lado * 0.02, ys_ + 0.12, zs_ - 0.01
        cam = []
        for k in range(14):
            tt = k / 13
            y_, z_ = ys_ + (ye - ys_) * tt, zs_ + (ze - zs_) * tt
            x_ = xs_ + (xe - xs_) * tt
            xl = lateral(y_, z_, lado)
            if xl is not None and 0.15 < tt < 0.95:
                x_ = lado * max(abs(x_), abs(xl) + 0.003)
            cam.append(Vector((x_, y_, z_)))
        anel_prev = None
        meia_a, meia_l = 0.0028, 0.0016
        for k, pnt in enumerate(cam):
            anel = [bm.verts.new(pnt + Vector((dx_ * lado, 0, dz_))) for dx_, dz_ in
                    ((-meia_l, -meia_a), (meia_l, -meia_a), (meia_l, meia_a), (-meia_l, meia_a))]
            if anel_prev:
                for i in range(4):
                    j = (i + 1) % 4
                    bm.faces.new((anel_prev[i], anel_prev[j], anel[j], anel[i]))
            else:
                bm.faces.new(anel[::-1])
            anel_prev = anel
        bm.faces.new(anel_prev)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("oculos")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("oculos", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(_material("oculos", tuple(oc["cor"]), oc.get("rugosidade", 0.65)))
    for p_ in me.polygons:   # liso dentro de cada parte; as partes têm vértices próprios -> quinas continuam vivas
        p_.use_smooth = True
    _juntar(corpo, ob)
    fa_ = np.concatenate(folgas_aro) * 1000
    print(f"[3d] óculos modelados: {len(me.vertices)} vértices; vão aro-pele: mín {fa_.min():.1f} mm, mediana {np.median(fa_):.1f} mm, máx {fa_.max():.1f} mm")


def construir_oculos_tubo(corpo, m, oc, topo_orelhas=None):
    """Óculos em TUBO (curva com bisel redondo), como na folha: aro retangular de cantos arredondados, preto fosco,
    apoiado no nariz e encostado no rosto; ponte sobre o nariz; hastes rente à cabeça até a concha do fone."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromObject(corpo, bpy.context.evaluated_depsgraph_get())

    def xz(cx, cy):
        if m["aplicado"]:
            cx, cy = (cx - m["tx"]) / m["k"], (cy - m["ty"]) / m["k"]
        return (m["umin"] + (cx - m["x0"]) / (m["x1"] - m["x0"]) * (m["umax"] - m["umin"]),
                m["zmax"] - (cy - m["y0"]) / (m["y1"] - m["y0"]) * (m["zmax"] - m["zmin"]))

    def sup(x, z):
        h = bvh.ray_cast(Vector((x, -3.0, z)), Vector((0, 1, 0)))
        return h[0].y if h[0] is not None else None

    def lateral(y, z, lado):
        h = bvh.ray_cast(Vector((lado * 0.6, y, z)), Vector((-lado, 0, 0)))
        return h[0].x if h[0] is not None else None

    R, Rh, af = oc["raio_tubo_m"], oc["raio_haste_m"], oc["afastamento_m"]
    e, r = oc["espessura"], oc["raio"]
    mat = _material("oculos", tuple(oc["cor"]), oc.get("rugosidade", 0.6))
    objs = []

    def curva(nome, pts, raio, ciclica=False):
        cu = bpy.data.curves.new(nome, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_mode = "ROUND"; cu.bevel_depth = raio; cu.bevel_resolution = 4
        cu.fill_mode = "FULL"
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for pp, c in zip(sp.points, pts):
            pp.co = (c[0], c[1], c[2], 1)
        sp.use_cyclic_u = ciclica
        ob = bpy.data.objects.new(nome, cu)
        bpy.context.scene.collection.objects.link(ob)
        cu.materials.append(mat)
        objs.append(ob)

    folgas = []
    l0, l1 = oc["lentes"]
    bordas_y = {}
    for k_, (a0, b0, a1, b1) in enumerate(oc["lentes"]):
        # linha do MEIO do aro (tubo centrado na faixa preta da folha), cantos arredondados
        A0, B0, A1, B1 = a0 + e / 2, b0 + e / 2, a1 - e / 2, b1 - e / 2
        rc = max(r - e / 2, 3.0)
        pts2 = []
        for (cx, cy, t0) in ((A0 + rc, B0 + rc, 180), (A1 - rc, B0 + rc, 270), (A1 - rc, B1 - rc, 0), (A0 + rc, B1 - rc, 90)):
            for i in range(11):
                t = math.radians(t0 + 90 * i / 10)
                pts2.append((cx + rc * math.cos(t), cy + rc * math.sin(t), math.cos(t), math.sin(t)))
        xzs = [xz(px_, py_) for px_, py_, _, _ in pts2]
        alvo = []
        for (px_, py_, ct, st), (x_, z_) in zip(pts2, xzs):
            ys = [sup(*xz(px_ + d_ * ct, py_ + d_ * st)) for d_ in (-e / 2, 0, e / 2)]
            ys = [q for q in ys if q is not None] or [sup(x_, z_) or -0.15]
            alvo.append(min(ys) - af - R)
        alvo = np.array(alvo)
        # sem "afundar" no buraco do olho da malha: no máximo 4 mm atrás do ponto mais à frente do aro
        alvo = np.minimum(alvo, alvo.min() + 0.004)
        yf = alvo.copy()
        for _ in range(3):
            yf = np.convolve(np.r_[yf[-6:], yf, yf[:6]], np.ones(13) / 13, "valid")
            yf = np.minimum(yf, alvo)
        folgas.append((alvo + af + R) - yf)
        curva(f"aro_{k_}", [(x_, y_, z_) for (x_, z_), y_ in zip(xzs, yf)], R, ciclica=True)
        bordas_y[k_] = (xzs, yf)
    # ponte: do topo de dentro de uma lente à outra, por cima do nariz
    p0, p1 = oc["ponte"]
    pm = (p0 + p1) / 2
    ponte = []
    for fx in np.linspace(l0[2] - e / 2, l1[0] + e / 2, 7):
        x_, z_ = xz(fx, pm)
        ponte.append([x_, (sup(x_, z_) or -0.15) - af - R * 0.8, z_])
    ponte = np.array(ponte)
    ponte[:, 1] = np.minimum(np.convolve(np.r_[ponte[:1, 1], ponte[:, 1], ponte[-1:, 1]], np.ones(3) / 3, "valid"), ponte[:, 1])
    curva("ponte", [tuple(q) for q in ponte], R * 0.85)
    # hastes: da quina de fora até a frente da concha do fone, rente à lateral da cabeça
    h0, h1 = oc["hastes_y"]
    for lado, k_, xa in ((-1, 0, l0[0] + e / 2), (1, 1, l1[2] - e / 2)):
        x0, z0 = xz(xa, (h0 + h1) / 2)
        xzs, yf = bordas_y[k_]
        i0 = int(np.argmin([abs(q[0] - x0) + abs(q[1] - z0) for q in xzs]))
        y0 = yf[i0]
        hx = oc["hastes_x"][0 if lado < 0 else 1]
        xc_, zc_ = xz(hx, (h0 + h1) / 2)
        ycup = sup(xc_, zc_)
        yend = (ycup if ycup is not None else y0 + 0.08) + 0.012
        zend = z0
        if topo_orelhas and lado in topo_orelhas:      # sem fone: a haste vai até o alto da orelha
            fim = topo_orelhas[lado]
            xc_, yend, zend = fim.x - lado * 0.003, fim.y + 0.006, fim.z - 0.003
        cam = []
        for t in np.linspace(0, 1, 12):
            y_ = y0 + (yend - y0) * t
            x_ = x0 + (xc_ - x0) * t
            z_ = z0 + (zend - z0) * t
            xl = lateral(y_, z_, lado)
            if xl is not None and 0.08 < t < 0.9:
                x_ = lado * max(abs(x_), abs(xl) + Rh + 0.001)
            cam.append((x_, y_, z_))
        curva(f"haste_{lado}", cam, Rh)
    # curvas -> malha única
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = "oculos"
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    nv = len(ob.data.vertices)
    _juntar(corpo, ob)
    fa_ = np.concatenate(folgas) * 1000
    print(f"[3d] óculos em tubo: {nv} vértices; tubo {R * 2000:.1f} mm; vão tubo-pele: mín {fa_.min():.1f} mm, mediana {np.median(fa_):.1f} mm")


# cor da pele (para as orelhas): mediana das bochechas na textura final
_k = ALTURA / 1.82
bochecha = (N[:, 1] < -0.6) & (P[:, 2] > 1.575 * _k) & (P[:, 2] < 1.615 * _k) & (np.abs(P[:, 0]) > 0.035 * _k) & (np.abs(P[:, 0]) < 0.07 * _k)
COR_PELE = np.median(final[bochecha], axis=0) if bochecha.sum() > 50 else np.array([0.78, 0.5, 0.33])
topo_or = None
if ACC.get("orelhas") and "fone" in ACC.get("remover", []):
    topo_or = construir_orelhas(obj, ACC["orelhas"], COR_PELE)
OC_CAB = ACC.get("oculos_cabeca")
if OC_CAB:
    construir_oculos_tubo(obj, mapa_frente, OC_CAB, None)
    print("[3d] óculos na cabeça modelados (de sol, no cabelo)")
if OCULOS:
    if OCULOS.get("estilo") == "tubo":
        construir_oculos_tubo(obj, mapa_frente, OCULOS, topo_or)
    else:
        construir_oculos(obj, mapa_frente, OCULOS, topo_or)
bpy.ops.wm.save_as_mainfile(filepath=str(TRAB / f"{SLUG}-malha.blend"))
for o in bpy.context.scene.objects:
    o.select_set(o is obj)
bpy.ops.export_scene.gltf(filepath=str(TRAB / f"{SLUG}-estatico.glb"), export_format="GLB", use_selection=True,
                          export_image_format="JPEG", export_jpeg_quality=90)
print("[3d] FIM", TRAB)
