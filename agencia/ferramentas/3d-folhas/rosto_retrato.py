"""Rosto NÍTIDO a partir do RETRATO GRANDE da folha + EXPRESSÕES (troca de textura do rosto).

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/rosto_retrato.py <slug>
Roda DEPOIS de blender_malha_textura.py (usa trabalho/<slug>-bake.npz e trabalho/<slug>-textura.png).

Como funciona (local e grátis: numpy + OpenCV):
  1. "renderiza" a cabeça 3D já texturizada no mesmo ângulo do close (ortográfico, com z-buffer);
  2. acha o ângulo do close (20 a 40 graus) e alinha o close a esse render: afim (ECC, corrige a inclinação da
     cabeça) + fluxo óptico suave (olhos, nariz, boca e barba no lugar);
  3. projeta as cores do close (ampliado 2x com Lanczos + nitidez leve) nos pixels da textura visíveis daquele
     ângulo, com borda suave; refaz a margem das ilhas de UV.
Saídas (em trabalho/):
  <slug>-textura.png              = rosto NEUTRO (retrato grande: sorriso de boca fechada) -> textura padrão
  <slug>-textura-sorrindo.png     = sorriso com dentes (close "rosto_neutro" da folha, a textura de antes)
  <slug>-textura-<expressao>.png  = outras expressões da folha que derem certo (pensando, rindo)
  <slug>-rosto-conferir.png       = render x close alinhado x resultado, para conferir
"""
import json
import os
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1] if len(sys.argv) > 1 else "gerente-geral"
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
TRAB, ENT = BASE / "trabalho", BASE / "entradas"
dados = np.load(TRAB / f"{slug}-bake.npz")
P, N, cobre = dados["P"].astype(np.float64), dados["N"].astype(np.float64), dados["cobre"]
RES = cobre.shape[0]
arq_tex = TRAB / f"{slug}-textura.png"
base_png = TRAB / f"{slug}-textura-base.png"          # textura vinda das vistas (salva por blender_malha_textura.py)
tex0 = cv2.cvtColor(cv2.imread(str(base_png)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
tex0 = tex0[::-1]                                      # PNG de cima p/ baixo -> linhas do Blender (de baixo p/ cima)
C0 = tex0[cobre]
# ---- geometria do ROSTO deste personagem, medida na folha (pele na vista de frente -> 3D pelo mapa da frente)
_al = json.load(open(TRAB / f"{slug}-alinhamento.json")).get("mapa_frente")
_fr = cv2.imread(str(ENT / ("frente_hd.png" if (ENT / "frente_hd.png").exists() else "frente.png")), cv2.IMREAD_UNCHANGED)
_a = _fr[..., 3] > 128
_ys, _xs = np.where(_a)
_y0, _y1 = _ys.min(), _ys.max()
_hsv = cv2.cvtColor(_fr[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32)
_pele = _a & (_hsv[..., 0] * 2 > 5) & (_hsv[..., 0] * 2 < 40) & (_hsv[..., 1] / 255 > 0.25) & (_hsv[..., 2] / 255 > 0.45)
_cab_lin = int(_y0 + 0.26 * (_y1 - _y0))
_larg = _pele[:_cab_lin].sum(1).astype(float)
_larg = np.convolve(_larg, np.ones(5) / 5, "same")
_lmax = int(np.argmax(_larg))
# testa = 1ª linha com bastante pele; queixo = 1ª linha DEPOIS das bochechas em que a pele cai abaixo de 25%
_l_top = int(np.where(_larg > 0.35 * _larg.max())[0].min())
_abaixo = np.where(_larg[_lmax:] < 0.25 * _larg.max())[0]
_l_bot = int(_lmax + (_abaixo.min() if len(_abaixo) else (_cab_lin - _lmax)))
_cols = np.where(_pele[_l_top:_l_bot].sum(0) > 0.2 * (_l_bot - _l_top))[0]
def _z(l):
    return _al["zmax"] - (l - _al["y0"]) / (_al["y1"] - _al["y0"]) * (_al["zmax"] - _al["zmin"])
def _x(c_):
    return _al["umin"] + (c_ - _al["x0"]) / (_al["x1"] - _al["x0"]) * (_al["umax"] - _al["umin"])
ALT = _al["zmax"] - _al["zmin"]
GR = dict(z0=_z(_l_bot) - 0.025 * ALT / 1.82, z1=_z(_l_top) + 0.015 * ALT / 1.82,
          xmeia=max(abs(_x(_cols.min())), abs(_x(_cols.max()))) * 1.08,
          olho_z=(_z(_l_top + 0.55 * (_l_bot - _l_top)), _z(_l_top + 0.12 * (_l_bot - _l_top))))
print("[rosto] geometria do rosto (m):", {k: (np.round(v, 3).tolist() if isinstance(v, tuple) else round(float(v), 3)) for k, v in GR.items()})
cab = P[:, 2] > GR["z0"] - 0.07 * ALT / 1.82
_aba_arq = TRAB / f"{slug}-aba.npy"
ABA = np.load(_aba_arq) if _aba_arq.exists() else np.zeros(len(P), bool)
cab = cab & ~ABA                      # aba de boné/chapéu: nem tapa o rosto nem recebe o desenho do rosto
iC = np.where(cab)[0]
Pc, Nc = P[iC], N[iC]
PX = 0.0007                                           # 0,7 mm por pixel no render


def render(az_graus, cores):
    a = np.radians(az_graus)
    d = np.array([np.sin(a), -np.cos(a), 0.0]); r = np.array([np.cos(a), np.sin(a), 0.0])
    u, z = Pc @ r, Pc[:, 2]
    dist = -(Pc @ d)
    c = ((u - u.min()) / PX + 10).astype(int); l = ((z.max() - z) / PX + 10).astype(int)
    H, W = l.max() + 11, c.max() + 11
    zb = np.full((H, W), np.inf)
    np.minimum.at(zb, (l, c), dist)
    zb2 = zb.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            zb2 = np.minimum(zb2, np.roll(np.roll(zb, dy, 0), dx, 1))
    vis = dist <= zb2[l, c] + 0.004
    img = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)
    np.add.at(img, (l[vis], c[vis]), cores[vis]); np.add.at(cnt, (l[vis], c[vis]), 1)
    ok = cnt > 0
    img[ok] /= cnt[ok][:, None]
    buraco = (~ok).astype(np.uint8)
    img = cv2.inpaint((img * 255).astype(np.uint8), buraco & cv2.dilate(ok.astype(np.uint8), np.ones((5, 5), np.uint8)), 3, cv2.INPAINT_TELEA)
    ok = cv2.dilate(ok.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    dot = Nc @ d
    return dict(img=img, ok=ok, l=l, c=c, vis=vis, dot=dot, H=H, W=W)


def mascara_rosto_render(R, zmin=None, zmax=None):
    zmin = GR["z0"] if zmin is None else zmin
    zmax = GR["z1"] - 0.015 if zmax is None else zmax
    m = np.zeros((R["H"], R["W"]), np.uint8)
    sel = R["vis"] & (R["dot"] > 0.35) & (Pc[:, 2] > zmin) & (Pc[:, 2] < zmax) & (Nc[:, 1] < -0.1)   # só o rosto (sem a concha do fone)
    m[R["l"][sel], R["c"][sel]] = 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return m


def pele(img):
    f = img.astype(np.float32) / 255
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    return (r > g) & (g > b) & (r - b > 0.15) & (r > 0.35) & (g < 0.72 * r)   # sem o amarelo-dourado do "M"


def alinhar(R, close_rgb, close_a, mascara):
    """Afim (ECC) + fluxo óptico do close para o render. Devolve (close alinhado RGB, alfa, nota)."""
    H, W = R["H"], R["W"]
    # início: caixas da pele (render) x pele do close
    pr = pele(R["img"]) & (mascara > 0)
    pc = pele(close_rgb) & (close_a > 128)
    if pr.sum() < 100 or pc.sum() < 100:
        return None
    yr, xr = np.where(pr); yc, xc = np.where(pc)
    k0 = np.sqrt(np.ptp(yr) * np.ptp(xr) / max(np.ptp(yc) * np.ptp(xc), 1))
    g_r = cv2.GaussianBlur(cv2.cvtColor(R["img"], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255, (0, 0), 1.5)
    melhor = None
    # várias escalas de partida (a caixa da pele do close inclui o pescoço e engana a escala)
    for fk in (0.8, 1.0, 1.2, 1.4, 1.6, 1.85):
        k = k0 * fk
        # topo da pele (testa) e centro na horizontal coincidem
        M = np.array([[k, 0, xr.mean() - k * xc.mean()], [0, k, yr.min() - k * yc.min()]], np.float32)
        warp0 = cv2.warpAffine(close_rgb, M, (W, H), flags=cv2.INTER_LINEAR)
        g_c = cv2.GaussianBlur(cv2.cvtColor(warp0, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255, (0, 0), 1.5)
        E = np.eye(2, 3, dtype=np.float32)
        try:
            nota, E = cv2.findTransformECC(g_r, g_c, E, cv2.MOTION_AFFINE,
                                           (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), mascara, 5)
        except cv2.error:
            continue
        if melhor is None or nota > melhor[0]:
            melhor = (nota, M, E, warp0)
    if melhor is None:
        return None
    nota, M, E, warp0 = melhor
    w1 = cv2.warpAffine(warp0, E, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    import os
    if os.environ.get("RETRATO_DEBUG"):
        dbg = np.concatenate([R["img"], warp0, w1, cv2.cvtColor(mascara, cv2.COLOR_GRAY2RGB)], 1)
        cv2.imwrite(os.environ["RETRATO_DEBUG"], cv2.cvtColor(dbg, cv2.COLOR_RGB2BGR))
    a0 = cv2.warpAffine(close_a, M, (W, H)); a1 = cv2.warpAffine(a0, E, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fl = dis.calc((g_r * 255).astype(np.uint8), cv2.cvtColor(w1, cv2.COLOR_RGB2GRAY), None)
    fl = cv2.GaussianBlur(fl, (0, 0), 7) * (cv2.GaussianBlur(mascara.astype(np.float32) / 255, (0, 0), 9)[..., None])
    mag = np.linalg.norm(fl, axis=2, keepdims=True)
    fl = fl * np.minimum(1.0, 6.0 / np.maximum(mag, 1e-6))      # ajuste fino só (no máximo 6 px)
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    w2 = cv2.remap(w1, mx + fl[..., 0], my + fl[..., 1], cv2.INTER_LINEAR)
    a2 = cv2.remap(a1, mx + fl[..., 0], my + fl[..., 1], cv2.INTER_LINEAR)
    return w2, a2, float(nota)


def projetar(nome_close, faixa_az, z_corte=None, z_excluir_abaixo=None, dot_min=(0.30, 0.6)):
    z_corte = (GR["z0"], GR["z1"]) if z_corte is None else z_corte
    arq = ENT / f"{nome_close}.png"
    if not arq.exists():   # sem versão limpa (nada a apagar): usa o recorte original da folha
        arq = RAIZ / "escritorio" / "personagens" / slug / f"{nome_close}.png"
    if not arq.exists():
        return None, None
    im = cv2.imread(str(arq), cv2.IMREAD_UNCHANGED)
    # o fone do close NÃO entra na projeção do rosto (senão a concha e o "M" vão parar na bochecha)
    hsv = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    Hh, Ss, Vv = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    fone = ((((Ss < 0.30) & (Vv < 0.45)) | ((Ss < 0.18) & (Vv < 0.7)) | ((Hh > 34) & (Hh < 62) & (Ss > 0.5) & (Vv > 0.45)))
            & (im[..., 3] > 128)).astype(np.uint8)
    kk = max(7, im.shape[1] // 28)
    fone = cv2.morphologyEx(fone, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk)))
    fone = cv2.dilate(fone, np.ones((9, 9), np.uint8))
    im = im.copy(); im[..., 3] = np.where(fone > 0, 0, im[..., 3])
    im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    rgb = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2RGB)
    bl = cv2.GaussianBlur(rgb, (0, 0), 1.2)
    rgb = cv2.addWeighted(rgb, 1.5, bl, -0.5, 0)       # nitidez leve
    melhor = None
    for az in faixa_az:
        R = render(az, C0[iC])
        msk = mascara_rosto_render(R, z_corte[0], z_corte[1] - 0.015)
        res = alinhar(R, rgb, im[..., 3], msk)
        print(f"   {nome_close}: {az} graus -> nota {res[2] if res else 'falhou'}")
        if res and (melhor is None or res[2] > melhor[0]):
            melhor = (res[2], az, R, res, msk)
    if melhor is None:
        return None, None
    nota, az, R, (w2, a2, _), msk = melhor
    # cor do close para cada pixel de textura visível desse ângulo
    sel = R["vis"]
    cols = np.zeros((len(iC), 3), np.float32)
    cols[sel] = w2[R["l"][sel], R["c"][sel]].astype(np.float32) / 255
    alfa = np.zeros(len(iC)); alfa[sel] = a2[R["l"][sel], R["c"][sel]] / 255
    t = np.clip((R["dot"] - dot_min[0]) / (dot_min[1] - dot_min[0]), 0, 1)
    z = Pc[:, 2]
    fz = np.clip((z - z_corte[0]) / 0.02, 0, 1) * np.clip((z_corte[1] - z) / 0.02, 0, 1)
    if z_excluir_abaixo is not None:
        fz *= np.clip((z - z_excluir_abaixo) / 0.012, 0, 1)
    so_rosto = np.clip((GR["xmeia"] - np.abs(Pc[:, 0])) / 0.012, 0, 1)      # só o rosto (nada de fone/orelha/cabelo do lado)
    w = (t * t * (3 - 2 * t)) * fz * np.clip((alfa - 0.5) * 3, 0, 1) * sel * so_rosto
    # conferência
    conf = np.concatenate([R["img"], w2, (R["img"] * (1 - 0.0)).astype(np.uint8)], 1)
    return dict(az=az, nota=nota, cols=cols, w=w, R=R, w2=w2), conf


def aplicar(proj, C_base):
    C = C_base.copy()
    Cc = C[iC]
    w = proj["w"][:, None]
    Cc = Cc * (1 - w) + proj["cols"] * w
    C[iC] = Cc
    return C


def salvar(C, destino):
    tex = np.zeros((RES, RES, 3), np.float32)
    tex[cobre] = C
    ok = cobre.copy()
    for _ in range(24):   # margem das ilhas de UV
        s = np.zeros_like(tex); c = np.zeros((RES, RES), np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s += np.roll(np.roll(tex * ok[..., None], dy, 0), dx, 1)
            c += np.roll(np.roll(ok.astype(np.float32), dy, 0), dx, 1)
        novo = (~ok) & (c > 0)
        tex[novo] = s[novo] / c[novo][:, None]
        ok |= novo
    out = (np.clip(tex[::-1], 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(str(destino), cv2.cvtColor(out, cv2.COLOR_RGB2BGR))


relat = {}
confs = []
NOTA_MIN = 0.6   # abaixo disso o encaixe do close não ficou natural (ex.: mão no queixo, cabeça jogada para trás)
# SORRINDO = textura de antes (close "rosto_neutro" da folha, de frente, sorriso com dentes)
shutil.copy(base_png, TRAB / f"{slug}-textura-sorrindo.png")
# NEUTRO = retrato grande (boca fechada) -> textura padrão
p_neutro, conf = projetar("retrato", range(24, 43, 3))   # o retrato está a ~30 graus
if p_neutro and p_neutro["nota"] < float(os.environ.get("NOTA_RETRATO", 0.72)):
    print("[rosto] retrato com encaixe fraco (nota %.2f): fica o rosto do close de frente" % p_neutro["nota"])
    shutil.copy(base_png, arq_tex); shutil.copy(base_png, TRAB / f"{slug}-textura-neutro.png")
    relat["neutro"] = dict(descartado=round(p_neutro["nota"], 3)); p_neutro = None
if p_neutro:
    C_neutro = aplicar(p_neutro, C0)
    # O retrato está a ~40 graus: o lado de LONGE fica borrado/esticado e o sorriso de canto, torto.
    # Lado de longe = ESPELHO do lado de perto (sorriso fechado simétrico); olhos (dentro das lentes) = close de frente.
    from scipy.spatial import cKDTree
    lado_perto = 1 if p_neutro["az"] > 0 else -1
    Pf = P[iC]
    rosto3d = (((N[iC][:, 1] < -0.15) & (Pf[:, 2] > GR["z0"]) & (Pf[:, 2] < GR["z1"])).astype(float)
               * np.clip((GR["xmeia"] - np.abs(Pf[:, 0])) / 0.012, 0, 1))    # só o rosto
    arv = cKDTree(Pf)
    espelho = Pf * np.array([-1, 1, 1])
    _, j = arv.query(espelho, k=1)
    Cc = C_neutro[iC].copy()
    Cesp = Cc[j]
    xs = Pf[:, 0] * lado_perto                      # > 0 = lado de perto
    t = np.clip((0.008 - xs) / 0.016, 0, 1)          # 0 no lado de perto, 1 no de longe (emenda de 1,6 cm no meio)
    t = t * t * (3 - 2 * t) * rosto3d
    # espelho só da linha dos olhos para baixo (boca, bochechas, queixo); acima (testa/franja, que pode ser assimétrica)
    # o lado de longe vem da frente
    baixo = np.clip((GR["olho_z"][0] + 0.01 - Pf[:, 2]) / 0.02, 0, 1)
    Cc = Cc * (1 - t[:, None]) + (Cesp * baixo[:, None] + C0[iC] * (1 - baixo[:, None])) * t[:, None]
    # olhos de frente (o olhar espelhado ficaria divergente): dentro das lentes medidas na frente
    alin = json.load(open(TRAB / f"{slug}-alinhamento.json")).get("mapa_frente")
    acc = json.load(open(BASE / "acessorios.json")) if (BASE / "acessorios.json").exists() else {}
    if not acc.get("oculos"):
        # sem óculos medidos: a faixa dos olhos e sobrancelhas (largura do rosto) vem do close de frente
        za_, zb_ = GR["olho_z"]
        fz_ = np.clip((Pf[:, 2] - za_) / 0.006, 0, 1) * np.clip((zb_ - Pf[:, 2]) / 0.006, 0, 1)
        fx_ = np.clip((GR["xmeia"] * 0.85 - np.abs(Pf[:, 0])) / 0.008, 0, 1)
        w_olho = fz_ * fx_ * (N[iC][:, 1] < -0.3)
        Cc = Cc * (1 - w_olho[:, None]) + C0[iC] * w_olho[:, None]
    if alin and acc.get("oculos"):
        def xz(cx, cy):
            if alin["aplicado"]:
                cx, cy = (cx - alin["tx"]) / alin["k"], (cy - alin["ty"]) / alin["k"]
            return (alin["umin"] + (cx - alin["x0"]) / (alin["x1"] - alin["x0"]) * (alin["umax"] - alin["umin"]),
                    alin["zmax"] - (cy - alin["y0"]) / (alin["y1"] - alin["y0"]) * (alin["zmax"] - alin["zmin"]))
        w_olho = np.zeros(len(iC))
        e_ = acc["oculos"]["espessura"]
        l0_, l1_ = acc["oculos"]["lentes"]
        mg = acc["oculos"].get("margem_frente_px", 7)
        caixas = [(a0 - mg, b0 - 28, a1 + mg, b1 + mg) for (a0, b0, a1, b1) in acc["oculos"]["lentes"]]
        caixas.append((l0_[2] - 4, min(l0_[1], l1_[1]) - 28, l1_[0] + 4, acc["oculos"]["ponte"][1] + 3))   # entre as lentes
        for (a0, b0, a1, b1) in caixas:
            xa, za = xz(a0, b1); xb, zb = xz(a1, b0)      # lente + aro + SOBRANCELHA (+ entre as lentes): vêm da frente limpa
            mx_, mz_ = 0.006, 0.005
            fx = np.clip((Pf[:, 0] - xa) / mx_, 0, 1) * np.clip((xb - Pf[:, 0]) / mx_, 0, 1)
            fz_ = np.clip((Pf[:, 2] - za) / mz_, 0, 1) * np.clip((zb - Pf[:, 2]) / mz_, 0, 1)
            w_olho = np.maximum(w_olho, fx * fz_ * (N[iC][:, 1] < -0.3))
        Cc = Cc * (1 - w_olho[:, None]) + C0[iC] * w_olho[:, None]
    C_neutro[iC] = Cc
    conf = np.concatenate([conf[:, :2 * p_neutro["R"]["W"]], render(p_neutro["az"], C_neutro[iC])["img"]], 1)
    salvar(C_neutro, arq_tex)
    shutil.copy(arq_tex, TRAB / f"{slug}-textura-neutro.png")
    relat["neutro"] = dict(fonte="retrato", angulo=p_neutro["az"], nota=round(p_neutro["nota"], 3),
                           pixels=int((p_neutro["w"] > 0.5).sum()))
    confs.append(conf)
    # PENSANDO: olhos/sobrancelhas/boca do close "pensando" (a mão no queixo fica de fora: só acima da boca)
    # expressões extras da folha: desligadas por padrão (o encaixe "passa" na nota mas sai girado; ver relatório 20/11)
    extras = (("pensando", range(-20, 21, 5), GR["z0"] + 0.35 * (GR["z1"] - GR["z0"])), ("rindo", range(-15, 16, 5), None)) if os.environ.get("EXPRESSOES_EXTRAS") else ()
    for nome, faixa, corte in extras:
        p, conf = projetar(f"rosto_{nome}", faixa, z_excluir_abaixo=corte)
        if p and p["nota"] >= NOTA_MIN:
            C = aplicar(p, C_neutro)
            salvar(C, TRAB / f"{slug}-textura-{nome}.png")
            relat[nome] = dict(fonte=f"rosto_{nome}", angulo=p["az"], nota=round(p["nota"], 3))
            confs.append(conf)
        elif p:
            relat[nome] = dict(fonte=f"rosto_{nome}", descartado=f"encaixe fraco (nota {p['nota']:.2f} < {NOTA_MIN})")
            (TRAB / f"{slug}-textura-{nome}.png").unlink(missing_ok=True)
if confs:
    alt = 360
    linhas = [cv2.resize(c, None, fx=alt / c.shape[0], fy=alt / c.shape[0]) for c in confs]
    larg = max(l.shape[1] for l in linhas)
    folha = np.concatenate([cv2.copyMakeBorder(l, 0, 6, 0, larg - l.shape[1], cv2.BORDER_CONSTANT) for l in linhas], 0)
    cv2.imwrite(str(TRAB / f"{slug}-rosto-conferir.png"), cv2.cvtColor(folha, cv2.COLOR_RGB2BGR))
json.dump(relat, open(TRAB / f"{slug}-expressoes.json", "w"), indent=1, ensure_ascii=False)
print("[rosto]", relat)
