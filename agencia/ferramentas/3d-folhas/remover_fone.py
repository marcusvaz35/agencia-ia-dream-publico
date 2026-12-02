"""Apaga o FONE DE OUVIDO (conchas, arco e o "M") das imagens da folha, para personagens que NÃO devem ter fone.

Regra (CEO, 20/11/2026): acessórios (fone, chapéu, óculos, bolsa) só em quem tem de verdade. O gerente-geral fica
SEM fone por decisão do CEO, mesmo a folha mostrando um. Ative com "remover": ["fone"] em <slug>/acessorios.json.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/remover_fone.py <slug>
  - vistas em entradas/*.png  -> apagadas no lugar (originais guardadas em entradas/originais/)
  - closes da folha (retrato, rosto_neutro, rosto_rindo, rosto_pensando...) -> entradas/<nome>.png sem fone
  - entradas/sem-fone-conferir.png  (antes x depois, para conferir)
Como: fone = pixels pretos/cinza sem saturação + o amarelo do "M", só na altura da cabeça; os óculos pintados
também somem (eles viram óculos 3D). Preenchimento: inpainting do OpenCV (local, grátis).
"""
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1] if len(sys.argv) > 1 else "gerente-geral"
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
ENT, REC = BASE / "entradas", RAIZ / "escritorio" / "personagens" / slug
acc = json.load(open(BASE / "acessorios.json")) if (BASE / "acessorios.json").exists() else {}
TIRAR_FONE = "fone" in acc.get("remover", [])
if not TIRAR_FONE:
    # fone fica (ex.: gerente v3): só apaga os ÓCULOS PINTADOS dos closes que têm o aro medido (oculos_<close>),
    # porque os óculos viram 3D
    feitos = 0
    for nome in ("retrato", "rosto_neutro"):
        orr = acc.get(f"oculos_{nome}")
        if not orr or not (REC / f"{nome}.png").exists():
            continue
        im = cv2.imread(str(REC / f"{nome}.png"), cv2.IMREAD_UNCHANGED)
        pm = np.zeros(im.shape[:2], np.uint8)
        for fora, dentro in orr["aros"]:
            anel = np.zeros_like(pm)
            cv2.fillPoly(anel, [np.array(fora, np.int32)], 255)
            cv2.fillPoly(anel, [np.array(dentro, np.int32)], 0)
            pm |= anel
        for ex in orr.get("extras", []):
            cv2.fillPoly(pm, [np.array(ex, np.int32)], 255)
        pm = cv2.dilate(pm, np.ones((7, 7), np.uint8))
        rgb = cv2.inpaint(np.ascontiguousarray(im[..., :3]), pm, 5, cv2.INPAINT_TELEA)
        cv2.imwrite(str(ENT / f"{nome}.png"), np.dstack([rgb, im[..., 3]]))
        feitos += 1
        print(f"{nome}: óculos pintados apagados ({int((pm > 0).sum())} px); fone mantido")
    sys.exit(0 if feitos else "nada a fazer (fone fica e não há aro medido)")
(ENT / "originais").mkdir(exist_ok=True)


def mascara_fone(im, ate_frac, de_frac=0.0, min_area=0.0015, k_grosso=9, borda=9, folga=3):
    """Devolve (fone, oculos): fone = partes GROSSAS escuras/cinza + o 'M' amarelo; oculos = aro fino pintado.
    ate_frac: até que fração da altura do recorte é cabeça (abaixo disso não mexe: colarinho/blazer)."""
    a = im[..., 3] > 128
    ys, xs = np.where(a)
    y0, y1 = ys.min(), ys.max()
    hsv = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    H, S, V = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    escuro = ((S < 0.30) & (V < 0.42)) | ((S < 0.18) & (V < 0.66))
    ouro = (H > 34) & (H < 62) & (S > 0.60) & (V > 0.50)          # o "M" (a pele fica em ~15-30 graus)
    zona = np.zeros_like(a)
    zona[int(y0 + de_frac * (y1 - y0)):int(y0 + ate_frac * (y1 - y0))] = True
    m = (escuro | ouro) & a & zona
    m8 = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m8, 8)
    area_min = min_area * a.sum()
    tudo = np.zeros_like(m8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] >= area_min:
            tudo[lab == i] = 1
    # partes grossas (conchas, arco) sobrevivem a uma "abertura"; o aro dos óculos (fino) não
    kg = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_grosso, k_grosso))
    grosso = cv2.morphologyEx(tudo, cv2.MORPH_OPEN, kg)
    grosso = cv2.dilate(grosso, np.ones((5, 5), np.uint8)) & tudo           # recupera a borda, sem invadir o aro
    grosso = grosso | (ouro & zona & a).astype(np.uint8)
    # reflexos cinza-claros e o anel dourado colados no fone também saem
    cinza_claro = ((S < 0.16) & (V < 0.88)) | ((H > 28) & (H < 62) & (S > 0.35) & (V > 0.35))
    perto_fone = cv2.dilate(grosso, np.ones((2 * borda + 1, 2 * borda + 1), np.uint8)) > 0
    grosso = grosso | (perto_fone & cinza_claro & zona & a).astype(np.uint8)
    grosso = cv2.dilate(grosso, np.ones((borda, borda), np.uint8))
    fino = (tudo > 0) & ~(grosso > 0)
    fino = cv2.dilate(fino.astype(np.uint8), np.ones((folga, folga), np.uint8)) > 0
    return (grosso > 0) & a, fino & a


def contorno_por_linha(a, m, r0, r1, fino_px=14):
    """Nas linhas da cabeça, refaz a borda esquerda/direita sem o fone: linha sem fone na borda = borda real;
    arco fino na borda = borda do cabelo logo ao lado; concha cobrindo a borda = interpola entre as linhas boas."""
    resto = a & ~m
    novo = a.copy()
    rows = np.arange(r0, r1)
    bordas = {}
    for lado in (-1, 1):
        val = np.full(len(rows), np.nan)
        for i, r in enumerate(rows):
            cr = np.where(resto[r])[0]
            if not len(cr):
                continue
            cm = np.where(m[r] & a[r])[0]
            e_in = cr.min() if lado < 0 else cr.max()
            fora = cm[cm < e_in] if lado < 0 else cm[cm > e_in]
            if not len(fora):
                val[i] = e_in
            else:
                larg = (e_in - fora.min()) if lado < 0 else (fora.max() - e_in)
                if larg < fino_px:
                    val[i] = e_in + lado * 0.4 * larg
        ok = ~np.isnan(val)
        if ok.sum() < 2:
            return a
        val = np.interp(np.arange(len(rows)), np.where(ok)[0], val[ok])
        val = np.convolve(np.pad(val, 3, mode="edge"), np.ones(7) / 7, mode="valid")
        bordas[lado] = val
    cols = np.arange(a.shape[1])
    for i, r in enumerate(rows):
        dentro = (cols >= bordas[-1][i]) & (cols <= bordas[1][i])
        novo[r] = a[r] & dentro | (dentro & m[r])
    return novo


def limpar(im, mascaras, raio_contorno, por_linha=None):
    """Refaz o contorno da cabeça sem o fone (fecha o 'dente' deixado pelas conchas/arco) e preenche por dentro.
    O aro fino dos óculos pintados é preenchido à parte, com raio pequeno (não borra os olhos)."""
    m, fino = mascaras
    a = im[..., 3] > 128
    resto = (a & ~m).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * raio_contorno + 1, 2 * raio_contorno + 1))
    envelope = cv2.morphologyEx(resto, cv2.MORPH_CLOSE, k)
    # buracos internos (a concha no meio da cabeça, vista de lado) também viram cabeça
    cheio = envelope.copy()
    h_, w_ = cheio.shape
    ff = np.zeros((h_ + 2, w_ + 2), np.uint8)
    cv2.floodFill(cheio, ff, (0, 0), 2)
    envelope = (cheio != 2)
    a_novo = (a & ~m) | (m & envelope)
    if por_linha is not None:
        a_novo = contorno_por_linha(a, m, *por_linha) & (a_novo | m)
    a_novo = cv2.morphologyEx(a_novo.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    perto = cv2.dilate(a.astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
    base = im[..., :3].copy()
    base[~a_novo] = 0
    rgb = cv2.inpaint(np.ascontiguousarray(base), (fino & a_novo).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
    tapar = ((m & a_novo) | (~a_novo & perto)).astype(np.uint8) * 255
    rgb = cv2.inpaint(rgb, tapar, 9, cv2.INPAINT_TELEA)
    alfa = np.where(a_novo, 255, 0).astype(np.uint8)
    alfa = cv2.GaussianBlur(alfa, (3, 3), 0)
    return np.dstack([rgb, np.minimum(alfa, im[..., 3])])


conf = []
# vistas do corpo inteiro (cabeça = 19% de cima)
for nome in ("frente", "tres_quartos", "perfil_esquerdo", "perfil_direito", "costas", "tres_quartos_costas"):
    arq = ENT / f"{nome}.png"
    orig = ENT / "originais" / f"{nome}.png"
    if not orig.exists():
        shutil.copy(arq, orig)
    im = cv2.imread(str(orig), cv2.IMREAD_UNCHANGED)
    m = mascara_fone(im, 0.185, k_grosso=11, borda=9, folga=3)
    ys_, _ = np.where(im[..., 3] > 128)
    faixa = None if nome.startswith("perfil") else (ys_.min(), int(ys_.min() + 0.19 * (ys_.max() - ys_.min())))
    out = limpar(im, m, 32, faixa)
    cv2.imwrite(str(arq), out)
    ys, xs = np.where(im[..., 3] > 128)
    y0, y1 = ys.min(), ys.max()
    c0 = slice(max(y0 - 6, 0), int(y0 + 0.2 * (y1 - y0))), slice(max(xs.min() - 6, 0), xs.max() + 6)
    conf.append((im[c0][..., :3], out[c0][..., :3]))
    print(f"{nome}: fone {m[0].sum()} px, óculos pintados {m[1].sum()} px")
# closes (resolução original da folha): a cabeça ocupa a parte de cima
for nome, ate in (("retrato", 0.66), ("rosto_neutro", 0.78), ("rosto_rindo", 0.78), ("rosto_pensando", 0.78),
                  ("rosto_surpreso", 0.78), ("rosto_bravo", 0.78)):
    if not (REC / f"{nome}.png").exists():
        continue
    im = cv2.imread(str(REC / f"{nome}.png"), cv2.IMREAD_UNCHANGED)
    m = mascara_fone(im, ate, min_area=0.002, k_grosso=max(7, im.shape[1] // 28), borda=max(5, im.shape[1] // 45), folga=5)
    orr = acc.get(f"oculos_{nome}")
    if orr:   # aro pintado medido à mão (pega as partes iluminadas que a cor não pega)
        pm = np.zeros(im.shape[:2], np.uint8)
        for fora, dentro in orr["aros"]:
            anel = np.zeros_like(pm)
            cv2.fillPoly(anel, [np.array(fora, np.int32)], 255)
            cv2.fillPoly(anel, [np.array(dentro, np.int32)], 0)
            pm |= anel
        for ex in orr.get("extras", []):
            cv2.fillPoly(pm, [np.array(ex, np.int32)], 255)
        pm = cv2.dilate(pm, np.ones((3, 3), np.uint8)) > 0
        m = (m[0], m[1] | (pm & (im[..., 3] > 128)))
    out = limpar(im, m, max(8, int(0.09 * im.shape[1])))
    cv2.imwrite(str(ENT / f"{nome}.png"), out)
    conf.append((im[..., :3], out[..., :3]))
    print(f"{nome}: fone {m[0].sum()} px, óculos pintados {m[1].sum()} px")

# folha de conferência
alt = 420
lin = []
for a, b in conf:
    k = alt / a.shape[0]
    lin.append(np.concatenate([cv2.resize(a, None, fx=k, fy=k), cv2.resize(b, None, fx=k, fy=k)], 0))
w = sum(x.shape[1] + 8 for x in lin)
folha = np.zeros((alt * 2, w, 3), np.uint8)
x = 0
for t in lin:
    folha[:, x:x + t.shape[1]] = t
    x += t.shape[1] + 8
cv2.imwrite(str(ENT / "sem-fone-conferir.png"), folha)
meio = len(lin) // 2   # também em duas partes (mais fácil de ver)
for i, parte in enumerate((lin[:6], lin[6:])):
    if parte:
        cv2.imwrite(str(ENT / f"sem-fone-conferir-{i + 1}.png"), np.concatenate([np.pad(t, ((0, 0), (0, 8), (0, 0))) for t in parte], 1))
