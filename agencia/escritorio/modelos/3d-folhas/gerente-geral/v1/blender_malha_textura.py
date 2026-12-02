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
    # tira a borda do recorte (5 px: franja escura do fundo + LUZ DE CONTORNO clara da folha) e espalha as cores para fora
    dentro = alfa > 0.5
    for _ in range(5):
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

    # ------------------------------------------------------------ 2. reduzir e suavizar
    faces = len(obj.data.polygons)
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

    # ------------------------------------------------------------ 3. UV
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004, area_weight=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")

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
    np.minimum.at(zb, (cz + 1, cu + 1), prof)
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

cego = pesos < 0.02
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


def construir_oculos(corpo, m, oc):
    """Óculos 3D (aro arredondado + ponte + hastes) no lugar exato dos óculos da folha, seguindo o rosto."""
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

    af, pf = oc["afastamento_m"], oc["profundidade_m"]
    bm = bmesh.new()

    def contorno(a0, b0, a1, b1, r, n=10):
        pts = []
        for (cx, cy, t0) in ((a0 + r, b0 + r, 180), (a1 - r, b0 + r, 270), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90)):
            for i in range(n + 1):
                t = math.radians(t0 + 90 * i / n)
                pts.append((cx, cy, t))
        return pts

    def caixa(cantos2d, yf, yb):   # 4 cantos (x, z) em volta -> prisma de yf (frente) a yb (trás)
        f = [bm.verts.new((x, yf, z)) for x, z in cantos2d]
        b = [bm.verts.new((x, yb, z)) for x, z in cantos2d]
        bm.faces.new(f); bm.faces.new(b[::-1])
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((f[i], b[i], b[j], f[j]))

    e, r = oc["espessura"], oc["raio"]
    # frente dos óculos = UMA placa curva lisa (y = a + b*(x - xc)^2) logo à frente do rosto: sem facetas nos cantos
    conts = [contorno(*l, r) for l in oc["lentes"]]
    amostras = []
    for cont in conts:
        for cx, cy, t in cont:
            for rr in (r, r - e):
                x_, z_ = xz(cx + rr * math.cos(t), cy + rr * math.sin(t))
                y_ = sup(x_, z_)
                if y_ is not None:
                    amostras.append((x_, y_))
    A_ = np.array(amostras)
    xc = (A_[:, 0].min() + A_[:, 0].max()) / 2
    b_ = np.polyfit((A_[:, 0] - xc) ** 2, A_[:, 1], 1)[0]
    a_ = (A_[:, 1] - b_ * (A_[:, 0] - xc) ** 2).min()          # placa inteira na frente da pele
    placa = lambda x: a_ + b_ * (x - xc) ** 2
    for cont in conts:
        ext = [xz(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, t in cont]
        inn = [xz(cx + (r - e) * math.cos(t), cy + (r - e) * math.sin(t)) for cx, cy, t in cont]
        n = len(cont)
        OF = [bm.verts.new((x, placa(x) - af - pf, z)) for x, z in ext]
        OB = [bm.verts.new((x, placa(x) - af, z)) for x, z in ext]
        IF = [bm.verts.new((x, placa(x) - af - pf, z)) for x, z in inn]
        IB = [bm.verts.new((x, placa(x) - af, z)) for x, z in inn]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((OF[i], OF[j], IF[j], IF[i])); bm.faces.new((OB[i], IB[i], IB[j], OB[j]))
            bm.faces.new((OF[i], OB[i], OB[j], OF[j])); bm.faces.new((IF[i], IF[j], IB[j], IB[i]))
    l0, l1 = oc["lentes"]
    p0, p1 = oc["ponte"]
    (xa_, za_), (xb_, zb2_) = xz(l0[2] - 2, p0), xz(l1[0] + 2, p1)
    v_ = [bm.verts.new(q_) for q_ in ((xa_, placa(xa_) - af - pf, za_), (xb_, placa(xb_) - af - pf, za_), (xb_, placa(xb_) - af - pf, zb2_), (xa_, placa(xa_) - af - pf, zb2_),
                                     (xa_, placa(xa_) - af, za_), (xb_, placa(xb_) - af, za_), (xb_, placa(xb_) - af, zb2_), (xa_, placa(xa_) - af, zb2_))]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v_[i] for i in f])
    # hastes finas: saem por TRÁS do aro e entram no fone
    h0, h1 = oc["hastes_y"]
    hm = (h0 + h1) / 2
    for xa, xb in ((l0[0] + 3, oc["hastes_x"][0]), (l1[2] - 3, oc["hastes_x"][1])):
        (xs_, za), (xe, zb_) = xz(xa, hm - 2), xz(xb, hm + 2)
        ys0 = placa(xs_) - af
        ye0 = (sup(xe, (za + zb_) / 2) or ys0 + 0.05) + 0.03
        lado = math.copysign(0.0015, xe - xs_)
        v = [bm.verts.new(q_) for q_ in ((xs_ - lado, ys0, za), (xs_ - lado, ys0, zb_), (xs_ + lado, ys0, zb_), (xs_ + lado, ys0, za),
                                         (xe - lado, ye0, za), (xe - lado, ye0, zb_), (xe + lado, ye0, zb_), (xe + lado, ye0, za))]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("oculos")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("oculos", me)
    bpy.context.scene.collection.objects.link(ob)
    mo = bpy.data.materials.new("oculos")
    mo.use_nodes = True
    b = mo.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*oc["cor"], 1)
    b.inputs["Roughness"].default_value = 0.35
    me.materials.append(mo)
    for p in me.polygons:   # sombreado plano: aro reto e nítido como na folha (liso parecia "cano")
        p.use_smooth = False
    vg = ob.vertex_groups.new(name="oculos")
    vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
    for o in bpy.context.scene.objects:
        o.select_set(o in (ob, corpo))
    bpy.context.view_layer.objects.active = corpo
    bpy.ops.object.join()
    print(f"[3d] óculos modelados: {len(me.vertices)} vértices")


if OCULOS:
    construir_oculos(obj, mapa_frente, OCULOS)
bpy.ops.wm.save_as_mainfile(filepath=str(TRAB / f"{SLUG}-malha.blend"))
for o in bpy.context.scene.objects:
    o.select_set(o is obj)
bpy.ops.export_scene.gltf(filepath=str(TRAB / f"{SLUG}-estatico.glb"), export_format="GLB", use_selection=True,
                          export_image_format="JPEG", export_jpeg_quality=90)
print("[3d] FIM", TRAB)
