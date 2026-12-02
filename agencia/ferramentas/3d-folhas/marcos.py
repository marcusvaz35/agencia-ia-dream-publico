"""Ajuda a marcar os PONTOS DE ENCAIXE do rosto (acessorios.json -> "marcos_frente").
Uso: ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/marcos.py <slug> <saida.png>
Gera, lado a lado e com a mesma grade (px de entradas/frente_hd.png): o desenho da frente e o RELEVO da malha (vermelho =
saliente: nariz, maçãs, queixo). Imprime a ponta do nariz da malha (ponto mais à frente). Rode depois de um passo 5."""
import json, sys
from pathlib import Path
import cv2
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
slug, saida = sys.argv[1], sys.argv[2]
B = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
d = np.load(B / "trabalho" / f"{slug}-bake.npz"); P, N = d["P"].astype(float), d["N"].astype(float)
m = json.load(open(B / "trabalho" / f"{slug}-alinhamento.json"))["mapa_frente"]
col = m["x0"] + (P[:, 0] - m["umin"]) / (m["umax"] - m["umin"]) * (m["x1"] - m["x0"])
lin = m["y0"] + (m["zmax"] - P[:, 2]) / (m["zmax"] - m["zmin"]) * (m["y1"] - m["y0"])
if m["aplicado"]:
    col, lin = m["k"] * col + m["tx"], m["k"] * lin + m["ty"]
aba_f = B / "trabalho" / f"{slug}-aba.npy"
aba = np.load(aba_f) if aba_f.exists() else np.zeros(len(P), bool)
H_ = m["zmax"] - m["zmin"]
sel = (P[:, 2] > m["zmax"] - 0.27 * H_) & (N[:, 1] < -0.2) & ~aba
img = cv2.imread(str(B / "entradas" / "frente_hd.png"), -1)
zb = np.full(img.shape[:2], np.inf)
li, ci = np.clip(lin.astype(int), 0, img.shape[0] - 1), np.clip(col.astype(int), 0, img.shape[1] - 1)
np.minimum.at(zb, (li[sel], ci[sel]), P[sel, 1])
a = img[..., 3] > 128
ys, xs = np.where(a); y0 = ys.min()
cx = int(np.mean(np.where(a[y0:y0 + 120])[1]))
d0 = int(sys.argv[3]) if len(sys.argv) > 3 else 30; d1 = int(sys.argv[4]) if len(sys.argv) > 4 else 200
x0, x1, yy0, yy1 = cx - 85, cx + 85, y0 + d0, y0 + d1
p = zb[yy0:yy1, x0:x1]; ok = np.isfinite(p)
pf = np.where(ok, p, np.nanmean(np.where(ok, p, np.nan)))
det = -(pf - cv2.GaussianBlur(pf, (0, 0), 7)); det[~ok] = 0
rel = cv2.applyColorMap(np.clip(128 + det * 9000, 0, 255).astype(np.uint8), cv2.COLORMAP_JET)
# malha SOMBREADA (luz de cima/esquerda) no mesmo enquadramento: olhos, nariz e boca esculpidos aparecem bem
L = np.array([-0.35, -1.0, 0.6]); L /= np.linalg.norm(L)
somb = np.clip(N @ L, 0, 1)
ordem = np.argsort(-P[sel, 1])              # do fundo para a frente: o último (mais à frente) fica
idx = np.where(sel)[0][ordem]
sh = np.zeros(img.shape[:2], np.float32)
sh[li[idx], ci[idx]] = somb[idx]
sh = (np.clip(sh[yy0:yy1, x0:x1], 0, 1) ** 0.8 * 255).astype(np.uint8)
sh = cv2.cvtColor(sh, cv2.COLOR_GRAY2BGR)
k = 4
def grade(t):
    t = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
    for y in range(yy0, yy1):
        if y % 5: continue
        cv2.line(t, (0, (y - yy0) * k), (t.shape[1], (y - yy0) * k), (255, 255, 255) if y % 10 == 0 else (90, 90, 90), 1)
        if y % 10 == 0: cv2.putText(t, str(y), (2, (y - yy0) * k + 12), 0, 0.4, (255, 255, 255), 1)
    for x in range(x0, x1):
        if x % 5: continue
        cv2.line(t, ((x - x0) * k, 0), ((x - x0) * k, t.shape[0]), (255, 0, 255) if x % 10 == 0 else (90, 0, 90), 1)
        if x % 10 == 0: cv2.putText(t, str(x), ((x - x0) * k + 2, 10), 0, 0.35, (255, 0, 255), 1)
    return t
cv2.imwrite(saida, np.concatenate([grade(img[yy0:yy1, x0:x1, :3].copy()), grade(sh), grade(rel)], 1))
face = sel & (np.abs(P[:, 0]) < 0.03) & (P[:, 2] < m["zmax"] - 0.07 * H_)
i = np.argmin(np.where(face, P[:, 1], np.inf))
print(f"ponta do nariz (malha): x={col[i]:.0f} y={lin[i]:.0f}   janela x {x0}-{x1}, y {yy0}-{yy1}")
