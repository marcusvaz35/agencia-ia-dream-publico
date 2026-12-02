"""Encaixa o close do rosto da folha (rosto_neutro, ~2,4x mais detalhe) na vista de FRENTE.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/rosto_hd.py <slug>

Lê   escritorio/modelos/3d-folhas/<slug>/entradas/frente.png  e  escritorio/personagens/<slug>/rosto_neutro.png
Gera escritorio/modelos/3d-folhas/<slug>/entradas/frente_hd.png  (a frente com a cabeça trocada pelo close alinhado)
     escritorio/modelos/3d-folhas/<slug>/entradas/frente_hd-conferir.png  (antes | close alinhado | resultado)
Alinhamento: escala/posição pela largura da cabeça -> ECC afim (OpenCV) -> fluxo óptico DIS para o ajuste fino.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1] if len(sys.argv) > 1 else "gerente-geral"
ENT = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug / "entradas"
# alinhamento SEMPRE entre as imagens originais da folha (iguais entre si: com fone e óculos);
# o close alinhado é colado no centro do rosto da frente LIMPA (sem fone), se ela existir
frente_limpa = cv2.imread(str(ENT / "frente.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
orig = ENT / "originais" / "frente.png"
frente = cv2.imread(str(orig if orig.exists() else ENT / "frente.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
rosto = cv2.imread(str(RAIZ / "escritorio" / "personagens" / slug / "rosto_neutro.png"), cv2.IMREAD_UNCHANGED)
rosto = rosto.astype(np.float32) / 255
H, W = frente.shape[:2]

af = frente[..., 3] > 0.5
ys, xs = np.where(af)
y0, y1 = ys.min(), ys.max()
cab = int(y0 + 0.20 * (y1 - y0))                     # linhas da cabeça (com fone) na frente
lf = af[y0:cab].sum(1).max()
ar = rosto[..., 3] > 0.5
rys, rxs = np.where(ar)
ry0, ry1 = rys.min(), rys.max()
lr = ar[ry0:int(ry0 + 0.62 * (ry1 - ry0))].sum(1).max()
k = lf / lr
# centro horizontal da cabeça em cada imagem (linhas de cima)
cxf = np.mean(np.where(af[y0:cab].any(0))[0])
cxr = np.mean(np.where(ar[ry0:int(ry0 + 0.62 * (ry1 - ry0))].any(0))[0])
M0 = np.array([[k, 0, cxf - k * cxr], [0, k, y0 - k * ry0]], np.float32)   # rosto -> frente


def cinza(img):
    g = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY) * img[..., 3]
    return cv2.GaussianBlur(g, (0, 0), 1.2)


gf = cinza(frente)


def pele_bbox(img, ate):
    b_, g_, r_, a_ = img[..., 0], img[..., 1], img[..., 2], img[..., 3]
    m = (a_ > 0.5) & (r_ > g_) & (g_ > b_) & (r_ - b_ > 0.12) & (r_ > 0.35)
    m[ate:] = False
    ys_, xs_ = np.where(m)
    return ys_, xs_


import json as _j0
_acc0 = ENT.parent / "acessorios.json"
if _acc0.exists() and _j0.load(open(_acc0)).get("close_frente") is False:
    # o close "neutro" da folha não serve (ex.: piscando): fica a frente da folha
    cv2.imwrite(str(ENT / "frente_hd.png"), np.clip(frente_limpa * 255, 0, 255).astype(np.uint8))
    print("close_frente desligado: fica a frente da folha")
    sys.exit(0)
# escala/posição de partida pela PELE DO ROSTO (boné, gorro, cabelo e fone enganam a largura da cabeça);
# depois várias escalas de partida no ECC e fica a melhor nota
yf_, xf_ = pele_bbox(frente, cab)
yr_, xr_ = pele_bbox(rosto, int(ry0 + 0.8 * (ry1 - ry0)))
melhor = None
if len(yf_) > 50 and len(yr_) > 50:
    k_pele = np.ptp(xf_) / max(np.ptp(xr_), 1)
    for fk in (0.85, 1.0, 1.15, 1.3):
        kk = k_pele * fk
        M0 = np.array([[kk, 0, xf_.mean() - kk * xr_.mean()], [0, kk, yf_.min() - kk * yr_.min()]], np.float32)
        rw = cv2.warpAffine(rosto, M0, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        mascara = np.zeros((H, W), np.uint8)
        mascara[max(y0 - 6, 0):cab, :] = 255
        mascara &= ((frente[..., 3] > 0.5) & (rw[..., 3] > 0.5)).astype(np.uint8) * 255
        E = np.eye(2, 3, dtype=np.float32)
        try:
            nota, E = cv2.findTransformECC(gf, cinza(rw), E, cv2.MOTION_AFFINE,
                                           (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6), mascara, 5)
        except cv2.error:
            continue
        if melhor is None or nota > melhor[0]:
            melhor = (nota, rw, E, mascara, kk)
if melhor is None or melhor[0] < 0.5:
    print(f"AVISO: encaixe do close fraco (nota {melhor[0] if melhor else 'nenhuma'}): fica a frente original da folha")
    res8 = np.clip(frente_limpa * 255, 0, 255).astype(np.uint8)
    cv2.imwrite(str(ENT / "frente_hd.png"), res8)
    sys.exit(0)
nota_ecc, rw, Mecc, mascara, k = melhor
print(f"encaixe do close: nota {nota_ecc:.3f}")
rw2 = cv2.warpAffine(rw, Mecc, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(0, 0, 0, 0))
# fluxo óptico (ajuste fino, só na cabeça): onde cada pixel da frente está no close alinhado
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
a8 = lambda g: np.clip(g * 255, 0, 255).astype(np.uint8)
fluxo = dis.calc(a8(gf), a8(cinza(rw2)), None)
fluxo = cv2.GaussianBlur(fluxo, (0, 0), 6)       # deformação suave (sem "derreter" o rosto)
fluxo *= (mascara > 0)[..., None] * 1.0
fluxo = cv2.GaussianBlur(fluxo, (0, 0), 4)
mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
rw3 = cv2.remap(rw2, mx + fluxo[..., 0], my + fluxo[..., 1], cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

# mistura: só a cabeça (até um pouco acima do queixo/ombro), com borda suave
peso = np.zeros((H, W), np.float32)
peso[:cab - 10, :] = 1
import json as _json
_acc = ENT.parent / "acessorios.json"
_oc = _json.load(open(_acc)).get("oculos") if _acc.exists() else None
if orig.exists() and _oc:   # sem fone: só o centro do rosto (entre as hastes dos óculos) vem do close
    cx0, cx1 = _oc["hastes_x"]
    col = np.zeros(W, np.float32); col[int(cx0) + 14:int(cx1) - 14] = 1
    peso *= col[None, :]
peso = cv2.GaussianBlur(peso, (0, 0), 6) * np.clip((rw3[..., 3] - 0.5) * 4, 0, 1) * (frente_limpa[..., 3] > 0.5)
frente = frente_limpa
res = frente.copy()
res[..., :3] = frente[..., :3] * (1 - peso[..., None]) + rw3[..., :3] * peso[..., None]
res8 = np.clip(res * 255, 0, 255).astype(np.uint8)
# óculos: se o personagem tem óculos MODELADOS em 3D (acessorios.json), apaga os pintados (preenche com pele)
import json

acc = ENT.parent / "acessorios.json"
oc = json.load(open(acc)).get("oculos") if acc.exists() else None
if oc:
    cv2.imwrite(str(ENT / "frente_hd_com_oculos.png"), res8)
    m = np.zeros((H, W), np.uint8)
    e, r = oc["espessura"], oc["raio"]
    for (a0, b0, a1, b1) in oc.get("lentes_desenho", oc["lentes"]):
        ext = np.zeros_like(m)
        cv2.rectangle(ext, (int(a0 + r), int(b0)), (int(a1 - r), int(b1)), 255, -1)
        cv2.rectangle(ext, (int(a0), int(b0 + r)), (int(a1), int(b1 - r)), 255, -1)
        for cx_, cy_ in ((a0 + r, b0 + r), (a1 - r, b0 + r), (a0 + r, b1 - r), (a1 - r, b1 - r)):
            cv2.circle(ext, (int(cx_), int(cy_)), int(r), 255, -1)
        inn = np.zeros_like(m)
        ri = max(r - e, 1)
        cv2.rectangle(inn, (int(a0 + e + ri), int(b0 + e)), (int(a1 - e - ri), int(b1 - e)), 255, -1)
        cv2.rectangle(inn, (int(a0 + e), int(b0 + e + ri)), (int(a1 - e), int(b1 - e - ri)), 255, -1)
        for cx_, cy_ in ((a0 + e + ri, b0 + e + ri), (a1 - e - ri, b0 + e + ri), (a0 + e + ri, b1 - e - ri), (a1 - e - ri, b1 - e - ri)):
            cv2.circle(inn, (int(cx_), int(cy_)), int(ri), 255, -1)
        m |= ext & ~inn
    l0, l1 = oc.get("lentes_desenho", oc["lentes"])
    cv2.rectangle(m, (int(l0[2] - 2), oc["ponte"][0]), (int(l1[0] + 2), oc["ponte"][1]), 255, -1)
    cv2.rectangle(m, (oc["hastes_x"][0], oc["hastes_y"][0]), (int(l0[0] + 2), oc["hastes_y"][1]), 255, -1)
    cv2.rectangle(m, (int(l1[2] - 2), oc["hastes_y"][0]), (oc["hastes_x"][1], oc["hastes_y"][1]), 255, -1)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    m &= (res8[..., 3] > 128).astype(np.uint8) * 255
    rgb = cv2.inpaint(np.ascontiguousarray(res8[..., :3]), m, 6, cv2.INPAINT_TELEA)
    res8 = np.dstack([rgb, res8[..., 3]])
    res = res8.astype(np.float32) / 255
    print("óculos pintados apagados (", int((m > 0).sum()), "px )")
cv2.imwrite(str(ENT / "frente_hd.png"), res8)

x0c, x1c = int(cxf - 110), int(cxf + 110)
tiras = [frente, rw3, res]
conf = np.concatenate([cv2.resize(t[max(y0 - 8, 0):cab + 20, x0c:x1c, :3], None, fx=2, fy=2) for t in tiras], 1)
cv2.imwrite(str(ENT / "frente_hd-conferir.png"), np.clip(conf * 255, 0, 255).astype(np.uint8))
print(f"escala {k:.3f}  ECC {np.round(Mecc, 3).tolist()}  fluxo médio {np.abs(fluxo).mean():.2f}px  máx {np.abs(fluxo).max():.1f}px")
