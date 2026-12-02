"""Máscara do ROSTO na vista de frente (casco da pele do rosto), usada para o rosto 3D ser pintado SÓ pela frente.
Uso: ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/mascara_rosto.py <slug>
Lê entradas/frente_hd.png (ou frente.png); grava entradas/rosto_mascara.png (cinza, borda suave) e rosto_mascara-conferir.png.
Ajuste manual opcional em acessorios.json: "rosto_mascara": {"tirar": [[x,y],...] polígonos, "por": [...]} (px da frente)."""
import json, sys
from pathlib import Path
import cv2
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1]
B = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
E = B / "entradas"
arq = E / "frente_hd.png" if (E / "frente_hd.png").exists() else E / "frente.png"
im = cv2.imread(str(arq), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
b, g, r, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
ys, xs = np.where(a > 0.5); y0, y1 = ys.min(), ys.max()
hsv = cv2.cvtColor((im[..., :3] * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
H, S, V = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
pele = (a > 0.5) & (r > g) & (g > b) & (r - b > 0.12) & (H > 8) & (H < 38) & (S > 0.25) & (V > 0.42)
pele[int(y0 + 0.26 * (y1 - y0)):] = False
pele = cv2.morphologyEx(pele.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
# só as manchas de pele ligadas ao rosto: a maior e as que ficam perto dela (testa separada pelos óculos/sobrancelhas)
n_, lab_, st_, cen_ = cv2.connectedComponentsWithStats(pele, 8)
if n_ > 1:
    k0 = 1 + int(np.argmax(st_[1:, cv2.CC_STAT_AREA]))
    x_, y_, w_, h_ = st_[k0, :4]
    keep = np.zeros(pele.shape, np.uint8)
    for k in range(1, n_):
        cxk, cyk = cen_[k]
        if (st_[k, cv2.CC_STAT_AREA] >= 0.04 * st_[k0, cv2.CC_STAT_AREA] and x_ - 0.15 * w_ < cxk < x_ + 1.15 * w_
                and y_ - 0.9 * h_ < cyk < y_ + 1.1 * h_):
            keep[lab_ == k] = 1
    pele = keep
# linhas do rosto: da testa (1ª linha com bastante pele) até o queixo (pele cai abaixo de 25% depois das bochechas)
larg = np.convolve(pele.sum(1).astype(float), np.ones(5) / 5, "same")
lmax = int(np.argmax(larg))
l_top = int(np.where(larg > 0.35 * larg.max())[0].min())
abaixo = np.where(larg[lmax:] < 0.25 * larg.max())[0]
l_bot = int(lmax + (abaixo.min() if len(abaixo) else 0))
m = np.zeros(pele.shape, np.uint8)
faixa = pele.copy(); faixa[:l_top] = 0; faixa[l_bot + 1:] = 0
cx = np.average(np.where(faixa)[1])
pts = np.column_stack(np.where(faixa))[:, ::-1].astype(np.int32)
if len(pts) > 50:
    cv2.fillConvexPoly(m, cv2.convexHull(pts), 255)
acc = json.load(open(B / "acessorios.json")) if (B / "acessorios.json").exists() else {}
aj = acc.get("rosto_mascara", {})
if aj.get("poligono"):          # rosto desenhado à mão (quando cabelo tem cor de pele): substitui o automático
    m[:] = 0
    cv2.fillPoly(m, [np.array(aj["poligono"], np.int32)], 255)
for poly in aj.get("tirar", []):
    cv2.fillPoly(m, [np.array(poly, np.int32)], 0)
for poly in aj.get("por", []):
    cv2.fillPoly(m, [np.array(poly, np.int32)], 255)
m = cv2.erode(m, np.ones((5, 5), np.uint8))
m = cv2.GaussianBlur(m, (0, 0), 3)
cv2.imwrite(str(E / "rosto_mascara.png"), m)
viz = (im[..., :3] * 255).astype(np.uint8).copy()
viz[..., 1] = np.maximum(viz[..., 1], (m * 0.6).astype(np.uint8))
yy = np.where(m.any(1))[0]; xx = np.where(m.any(0))[0]
if len(yy):
    cv2.imwrite(str(E / "rosto_mascara-conferir.png"), cv2.resize(viz[max(yy.min() - 40, 0):yy.max() + 40, max(xx.min() - 40, 0):xx.max() + 40], None, fx=2, fy=2))
print(f"máscara do rosto: {int((m > 128).sum())} px")
