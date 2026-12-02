"""CABELO pintado por mechas (cor base + sombra nas divisões + brilho por mecha) e limpeza de manchas.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/cabelo.py <slug>
Roda DEPOIS de rosto_retrato.py; mexe em trabalho/<slug>-textura.png e trabalho/<slug>-textura-<expressão>.png.
  1. cabelo: onde mechas.mascara_geo diz que é cabelo (fora do rosto, do fone e da nuca) e a cor atual NÃO é pele da testa,
     a cor vira a das mechas (mechas.cor), com as mesmas mechas esculpidas na malha (sulco = sombra, crista = brilho);
  2. pescoço: manchas CLARAS soltas logo abaixo da barba viram a cor da vizinhança (mediana num raio de 1,2 cm);
  3. bochecha (vista de lado): pintinhas ESCURAS soltas viram a cor da vizinhança.
Cores do cabelo: acessorios.json -> "cabelo" -> "cores" (sRGB 0-255); padrão tirado do retrato da folha, um pouco mais claro
(para ler castanho e não preto com a luz da cena).
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import cKDTree

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechas  # noqa: E402

slug = sys.argv[1] if len(sys.argv) > 1 else "gerente-geral"
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
TRAB = BASE / "trabalho"
acc = json.load(open(BASE / "acessorios.json"))
c = mechas.cfg_cabelo(acc)
CORES = c.get("cores", {"sombra": [40, 22, 13], "base": [74, 46, 31], "meio": [96, 63, 44], "brilho": [140, 95, 68]})
d = np.load(TRAB / f"{slug}-bake.npz")
P, N, cobre = d["P"].astype(np.float64), d["N"].astype(np.float64), d["cobre"]
RES = cobre.shape[0]
cab = P[:, 2] > 1.42
iC = np.where(cab)[0]
Pc, Nc = P[iC], N[iC]
w_geo = mechas.mascara_geo(Pc, Nc, c)
w_tudo = mechas.mascara_geo(Pc, Nc, c, com_fone=False)    # inclui a área do fone: lá decide a cor
cor_cab = mechas.cor(Pc, Nc, c, CORES)
arv = cKDTree(Pc[::6])


def limpar(C, regiao, claro, raio=0.012, limiar=0.16):
    """Troca manchas soltas (claras ou escuras) pela mediana da vizinhança em 3D."""
    idx = np.where(regiao)[0]
    if not len(idx):
        return C, 0
    amostra = C[::6]
    viz = arv.query_ball_point(Pc[idx], raio)
    lum = C @ np.array([0.3, 0.59, 0.11])
    lum_a = amostra @ np.array([0.3, 0.59, 0.11])
    n = 0
    for k, i in enumerate(idx):
        vv = viz[k]
        if len(vv) < 8:
            continue
        med = np.median(lum_a[vv])
        if (claro and lum[i] > med + limiar) or (not claro and lum[i] < med - limiar):
            C[i] = np.median(amostra[vv], axis=0)
            n += 1
    return C, n


def processar(arq):
    tex = cv2.cvtColor(cv2.imread(str(arq)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    tex = tex[::-1]
    C = tex[cobre][iC].astype(np.float64)
    r, g, b = C[:, 0], C[:, 1], C[:, 2]
    # pele da testa/rosto fica (a linha do cabelo é a da folha)
    hsv = cv2.cvtColor((C[None].astype(np.float32)), cv2.COLOR_RGB2HSV)[0]
    H_, S_, V_ = hsv[:, 0], hsv[:, 1], hsv[:, 2]
    # fone = preto/cinza sem saturação ou o dourado do "M"/anéis: fica; o resto da área do fone (restos claros) vira cabelo
    fone = ((S_ < 0.35) & (V_ < 0.5)) | ((S_ < 0.2) & (V_ < 0.7)) | ((H_ > 30) & (H_ < 62) & (S_ > 0.5) & (V_ > 0.45))
    w_fone_zona = w_tudo * ~fone
    # decisão suave na emenda cabelo/fone (sem chuviscado): média do "não é fone" num raio de 4 mm
    zona = np.where(w_tudo > w_geo + 0.05)[0]
    if len(zona):
        arv_z = cKDTree(Pc[zona])
        viz = arv_z.query_ball_point(Pc[zona], 0.004)
        nf = (~fone[zona]).astype(float)
        media = np.array([nf[v].mean() for v in viz])
        w_fone_zona[zona] = w_tudo[zona] * np.clip((media - 0.35) / 0.3, 0, 1)
    w = np.maximum(w_geo, w_fone_zona)
    # pele da testa fica (só no meio da testa; nas têmporas é cabelo)
    pele = (r > 0.42) & (r - b > 0.17) & (g > 0.25) & (Nc[:, 1] < -0.3) & (np.abs(Pc[:, 0]) < 0.07) & (Pc[:, 2] < 1.745)
    w = w * np.where(pele, 0.25, 1.0)    # na testa a pele ainda manda, mas a ponta das mechas pode passar por cima
    # borda suave entre testa e cabelo: um pouco de mistura onde a pele encosta
    C = C * (1 - w[:, None]) + cor_cab * w[:, None]
    # pescoço logo abaixo da barba (frente e lados): manchas claras soltas
    pesc = (Pc[:, 2] > 1.45) & (Pc[:, 2] < 1.535) & (Nc[:, 1] < 0.3) & (np.abs(Pc[:, 0]) < 0.1)
    C, n1 = limpar(C, pesc, claro=True)
    # bochecha vista de lado: pintinhas escuras soltas (resto dos óculos pintados da vista de perfil)
    boch = (Pc[:, 2] > 1.55) & (Pc[:, 2] < 1.69) & (np.abs(Pc[:, 0]) > 0.045) & (np.abs(Pc[:, 0]) < 0.115) & (Pc[:, 1] < 0.0)
    C, n2 = limpar(C, boch, claro=False, raio=0.01, limiar=0.14)
    full = tex[cobre].astype(np.float64)
    full[iC] = C
    t2 = np.zeros((RES, RES, 3), np.float32)
    t2[cobre] = full
    ok = cobre.copy()
    for _ in range(24):   # margem das ilhas de UV
        s = np.zeros_like(t2); cc = np.zeros((RES, RES), np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s += np.roll(np.roll(t2 * ok[..., None], dy, 0), dx, 1)
            cc += np.roll(np.roll(ok.astype(np.float32), dy, 0), dx, 1)
        novo = (~ok) & (cc > 0)
        t2[novo] = s[novo] / cc[novo][:, None]
        ok |= novo
    out = (np.clip(t2[::-1], 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(str(arq), cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
    print(f"[cabelo] {arq.name}: {int((w > 0.5).sum())} px de cabelo pintados; pescoço {n1} manchas; bochecha {n2} pintinhas")


for arq in [TRAB / f"{slug}-textura.png"] + sorted(TRAB.glob(f"{slug}-textura-*.png")):
    if arq.name.endswith("-base.png"):
        continue
    processar(arq)
