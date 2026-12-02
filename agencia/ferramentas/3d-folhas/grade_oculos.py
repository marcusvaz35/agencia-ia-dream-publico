"""Grade de coordenadas sobre a região dos olhos de entradas/frente_hd.png (para medir as lentes à mão).
Uso: ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/grade_oculos.py <slug> <saida.png> [dy0=45] [dy1=145]"""
import sys
from pathlib import Path
import cv2
import numpy as np
RAIZ = Path(__file__).resolve().parents[2]
slug, saida = sys.argv[1], sys.argv[2]
d0 = int(sys.argv[3]) if len(sys.argv) > 3 else 45
d1 = int(sys.argv[4]) if len(sys.argv) > 4 else 145
im = cv2.imread(str(RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug / "entradas" / "frente_hd.png"), -1)
a = im[..., 3] > 128
ys, xs = np.where(a); y0 = ys.min()
cx = int(np.mean(np.where(a[y0:y0 + 120])[1]))
x0, x1, yy0, yy1 = cx - 80, cx + 80, y0 + d0, y0 + d1
k = 5
t = cv2.resize(im[yy0:yy1, x0:x1, :3], None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
for y in range(yy0, yy1):
    if y % 5: continue
    cv2.line(t, (0, (y - yy0) * k), (t.shape[1], (y - yy0) * k), (0, 255, 0) if y % 10 == 0 else (0, 90, 0), 1)
    if y % 10 == 0: cv2.putText(t, str(y), (2, (y - yy0) * k + 12), 0, 0.4, (0, 255, 0), 1)
for x in range(x0, x1):
    if x % 5: continue
    cv2.line(t, ((x - x0) * k, 0), ((x - x0) * k, t.shape[0]), (255, 0, 255) if x % 10 == 0 else (90, 0, 90), 1)
    if x % 10 == 0: cv2.putText(t, str(x), ((x - x0) * k + 2, 10), 0, 0.35, (255, 0, 255), 1)
cv2.imwrite(saida, t)
