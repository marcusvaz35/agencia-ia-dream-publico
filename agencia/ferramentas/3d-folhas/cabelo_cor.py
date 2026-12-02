"""Uniformiza a COR do cabelo (e da barba) com a cor da folha: tira manchas claras/escuras e riscos da projeção.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/cabelo_cor.py <slug>
Roda DEPOIS de rosto_retrato.py; mexe em trabalho/<slug>-textura.png e -textura-<expressão>.png (guarda as originais
em trabalho/antes-cabelo-cor/ na 1ª vez).

Configuração em acessorios.json:
  "cabelo_cor": {"amostra": [x0, y0, x1, y1],      # caixa no retrato da folha (personagens/<slug>/retrato.png) só com cabelo
                 "dist_max": 30,                   # até que distância de cor (Lab) um pixel 3D conta como cabelo
                 "detalhe": 0.6,                   # quanto da variação de luz (mechas) fica (0 = cor lisa, 1 = como está)
                 "z_min_rel": 0.80}                # só acima dessa fração da altura (cabeça)
  "barba_cor":  {"amostra": [...], "dist_max": 30, "detalhe": 0.5}   # opcional: barba/bigode (só dentro do rosto)
Como: pixels de cabelo = cabeça, fora do rosto (máscara do rosto da frente) e com cor parecida com a da folha;
o brilho (L) é suavizado em 3D (grade de 3 mm) e levado à média/variação da folha; a cor (a, b) vai para a da folha.
"""
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1]
B = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
T, E = B / "trabalho", B / "entradas"
acc = json.load(open(B / "acessorios.json")) if (B / "acessorios.json").exists() else {}
if not acc.get("cabelo_cor") and not acc.get("barba_cor"):
    sys.exit("sem cabelo_cor/barba_cor no acessorios.json: nada a fazer")
d = np.load(T / f"{slug}-bake.npz")
P, N, cobre = d["P"].astype(np.float64), d["N"].astype(np.float64), d["cobre"]
RES = cobre.shape[0]
H = P[:, 2].max()
m = json.load(open(T / f"{slug}-alinhamento.json"))["mapa_frente"]
col = m["x0"] + (P[:, 0] - m["umin"]) / (m["umax"] - m["umin"]) * (m["x1"] - m["x0"])
lin = m["y0"] + (m["zmax"] - P[:, 2]) / (m["zmax"] - m["zmin"]) * (m["y1"] - m["y0"])
if m["aplicado"]:
    col, lin = m["k"] * col + m["tx"], m["k"] * lin + m["ty"]
masc = cv2.imread(str(E / "rosto_mascara.png"), 0) if (E / "rosto_mascara.png").exists() else None
if masc is not None:
    rosto = masc[np.clip(lin.astype(int), 0, masc.shape[0] - 1), np.clip(col.astype(int), 0, masc.shape[1] - 1)] / 255.0
    rosto = rosto * np.clip((-N[:, 1] - 0.1) / 0.3, 0, 1)
else:
    rosto = np.zeros(len(P))
retrato = cv2.imread(str(RAIZ / "escritorio" / "personagens" / slug / "retrato.png"), cv2.IMREAD_UNCHANGED)


def lab(rgb01):
    return cv2.cvtColor(rgb01.reshape(-1, 1, 3).astype(np.float32), cv2.COLOR_RGB2LAB).reshape(-1, 3)


def paleta(caixa):
    x0, y0, x1, y1 = caixa
    c = retrato[y0:y1, x0:x1]
    ok = c[..., 3] > 200
    rgb = cv2.cvtColor(c[..., :3], cv2.COLOR_BGR2RGB)[ok].astype(np.float32) / 255
    L = lab(rgb)
    return L.mean(0), L.std(0)


def suaviza(vals, pts, sel, voxel=0.003, sigma=1.6):
    p = pts[sel]
    lo = p.min(0) - 3 * voxel
    idx = ((p - lo) / voxel).astype(int)
    shp = idx.max(0) + 4
    soma = np.zeros(shp, np.float32); cont = np.zeros(shp, np.float32)
    np.add.at(soma, tuple(idx.T), vals[sel]); np.add.at(cont, tuple(idx.T), 1)
    soma = ndimage.gaussian_filter(soma, sigma); cont = ndimage.gaussian_filter(cont, sigma)
    return (soma / np.maximum(cont, 1e-6))[tuple(idx.T)]


def processar(arq):
    tex = cv2.cvtColor(cv2.imread(str(arq)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    tex = tex[::-1]
    C = tex[cobre]
    Lab = lab(C)
    rel = {}
    for chave, dentro_rosto in (("cabelo_cor", False), ("barba_cor", True)):
        cfg = acc.get(chave)
        if not cfg:
            continue
        mu, sd = paleta(cfg["amostra"])
        cab = P[:, 2] > cfg.get("z_min_rel", 0.80) * H
        zona = cab & ((rosto > 0.5) if dentro_rosto else (rosto < 0.5))
        # distância de cor com peso forte no BRILHO (pele e cabelo castanho têm o mesmo tom; o que separa é a luz)
        # e sem pegar cinza/preto (fone, boné, óculos): croma mínimo
        dist = np.sqrt(((Lab[:, 1:] - mu[1:]) ** 2).sum(1) + (cfg.get("peso_luz", 0.9) * (Lab[:, 0] - mu[0])) ** 2)
        croma_pal = np.hypot(mu[1], mu[2])
        croma = np.hypot(Lab[:, 1], Lab[:, 2])
        sel = zona & (dist < cfg.get("dist_max", 24)) & (croma > 0.45 * croma_pal)
        if sel.sum() < 500:
            rel[chave] = "poucos pixels"; continue
        Ls = suaviza(Lab[:, 0], P, sel)
        a_s = suaviza(Lab[:, 1], P, sel); b_s = suaviza(Lab[:, 2], P, sel)
        det = cfg.get("detalhe", 0.6)
        Lcur = Ls * (1 - det) + Lab[sel, 0] * det
        Lnovo = mu[0] + sd[0] * (Lcur - Lcur.mean()) / max(Lcur.std(), 1e-3)
        anovo = mu[1] + 0.4 * (a_s - a_s.mean()); bnovo = mu[2] + 0.4 * (b_s - b_s.mean())
        novo = np.stack([Lnovo, anovo, bnovo], 1).astype(np.float32)
        rgb = cv2.cvtColor(novo.reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(-1, 3)
        # borda suave: quanto mais longe da cor do cabelo, menos muda
        w = np.clip((cfg.get("dist_max", 24) - dist[sel]) / 8, 0, 1)[:, None]
        C[sel] = C[sel] * (1 - w) + np.clip(rgb, 0, 1) * w
        rel[chave] = int(sel.sum())
    tex[cobre] = C
    ok = cobre.copy()
    for _ in range(24):
        s = np.zeros_like(tex); cc = np.zeros((RES, RES), np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s += np.roll(np.roll(tex * ok[..., None], dy, 0), dx, 1)
            cc += np.roll(np.roll(ok.astype(np.float32), dy, 0), dx, 1)
        nv = (~ok) & (cc > 0)
        tex[nv] = s[nv] / cc[nv][:, None]
        ok |= nv
    cv2.imwrite(str(arq), cv2.cvtColor((np.clip(tex[::-1], 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    print(f"[cabelo_cor] {arq.name}: {rel}")


guarda = T / "antes-cabelo-cor"
guarda.mkdir(exist_ok=True)
for arq in [T / f"{slug}-textura.png"] + sorted(T.glob(f"{slug}-textura-*.png")):
    if arq.name.endswith("-base.png"):
        continue
    shutil.copy(arq, guarda / arq.name)      # (rode sobre texturas recém-geradas: refazer.sh/pipeline.sh fazem isso)
    processar(arq)
