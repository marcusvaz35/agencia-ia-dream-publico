"""ETAPA 3 (Blender, sem tela): ESQUELETO humanoide + pesos automáticos.

Uso:  blender -b --python ferramentas/3d-folhas/blender_esqueleto.py -- <slug>

Lê   escritorio/modelos/3d-folhas/<slug>/trabalho/<slug>-malha.blend  (+ <slug>-bake.npz: pontos da superfície)
Mede o corpo fatiando a malha (axila, punho, virilha, joelho, tornozelo, pescoço...), cria os ossos com os NOMES do
padrão Quaternius/Unreal (root, pelvis, spine_01..03, neck_01, Head, clavicle_l, upperarm_l, lowerarm_l, hand_l,
thigh_l, calf_l, foot_l, ball_l e os _r) — compatível com a Universal Animation Library (CC0) para um retarget futuro.
"_l" = lado ESQUERDO do personagem (+X no Blender; ele olha para -Y).
Pesos: "Automatic Weights" (bone heat) do Blender; peças rígidas da cabeça (grupo "rigido_cabeca": óculos, orelhas) 100% no osso Head.
Ajuste manual: escritorio/modelos/3d-folhas/<slug>/juntas.json com {"nome_da_junta": [x, y, z]} sobrescreve a medida.
Saída: trabalho/<slug>-rig.blend e trabalho/<slug>-juntas.json (posições usadas).
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
SLUG = args[0]
RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / SLUG
TRAB = BASE / "trabalho"

bpy.ops.wm.open_mainfile(filepath=str(TRAB / f"{SLUG}-malha.blend"))
corpo = bpy.data.objects[SLUG]
P = np.load(TRAB / f"{SLUG}-bake.npz")["P"].astype(np.float64)   # pontos densos da superfície (sem óculos)
H = P[:, 2].max()
K = H / 1.82          # tudo medido no gerente (1,82 m) escala com a altura do personagem


def fatia(z0, dz=0.006, xmax=None):
    m = np.abs(P[:, 2] - z0) < dz
    if xmax is not None:
        m &= np.abs(P[:, 0]) < xmax
    return P[m]


def grupos_x(z0, gap=0.012):
    pts = fatia(z0)
    if len(pts) < 30:
        return []
    o = np.argsort(pts[:, 0])
    xs = pts[o, 0]
    cortes = np.where(np.diff(xs) > gap)[0]
    return [pts[g] for g in np.split(o, cortes + 1) if len(g) > 25]


def centro(pts):
    return np.array([pts[:, 0].mean(), (pts[:, 1].min() + pts[:, 1].max()) / 2, pts[:, 2].mean()])


zs = np.arange(0.02, 0.92 * H, 0.004)
_cache = {}


def GX(z):
    k = round(float(z), 4)
    if k not in _cache:
        _cache[k] = grupos_x(k)
    return _cache[k]


# --- braços: grupos de fora (|x| > 0.17) separados do tronco
def braco(z, lado, busca=True):
    for dz in ((0, 0.004, -0.004, 0.008, -0.008, 0.012, -0.012) if busca else (0,)):
        gs = [g for g in GX(z + dz) if np.sign(g[:, 0].mean()) == lado and abs(g[:, 0].mean()) > 0.17 * K]
        if gs:
            return max(gs, key=lambda g: abs(g[:, 0].mean()))
    return None


J = {}


def run_braco(lado):
    zb_ = np.array(sorted(z for z in zs if braco(z, lado, False) is not None))
    if len(zb_) == 0:
        return None
    run_ = max(np.split(zb_, np.where(np.diff(zb_) > 0.012)[0] + 1), key=len)
    return run_ if (run_.max() - run_.min()) > 0.12 * H else None   # trecho curto = não é braço solto


BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / SLUG
RUNS = {1: run_braco(1), -1: run_braco(-1)}
BRACO_SOLTO = all(r is not None for r in RUNS.values())
if BRACO_SOLTO:
    Z_AXILA = float(np.mean([RUNS[l].max() for l in (1, -1)]))
    faixa_p = [z for z in np.arange(Z_AXILA + 0.12 * K, 0.9 * H, 0.004)]
else:
    faixa_p = [z for z in np.arange(0.72 * H, 0.9 * H, 0.004)]
Z_PESC = faixa_p[int(np.argmin([np.ptp(fatia(z)[:, 0]) for z in faixa_p]))]


def maos_pela_folha():
    """Acha as MÃOS (pele) nas laterais da vista de frente, entre 30% e 65% da altura. Devolve {lado: (z_punho, z_ponta, x)}."""
    import json as _j
    al = TRAB / f"{SLUG}-alinhamento.json"
    if not al.exists():
        return {}
    m = _j.load(open(al)).get("mapa_frente")
    im = bpy.data.images.load(str(BASE / "entradas" / "frente.png"))
    w_, h_ = im.size
    a = np.empty(w_ * h_ * 4, np.float32); im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(h_, w_, 4)[::-1]
    r, g, b, al_ = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    pele = (al_ > 0.5) & (r > g) & (g > b) & (r - b > 0.15) & (r > 0.38)
    zrow = lambda l: m["zmax"] - (l - m["y0"]) / (m["y1"] - m["y0"]) * (m["zmax"] - m["zmin"])
    xcol = lambda c: m["umin"] + (c - m["x0"]) / (m["x1"] - m["x0"]) * (m["umax"] - m["umin"])
    rows = np.arange(h_)
    zr = zrow(rows)
    faixa = (zr > 0.30 * H) & (zr < 0.65 * H)
    cx_img = (m["x0"] + m["x1"]) / 2
    out = {}
    for lado in (1, -1):
        cols = np.arange(w_)
        lado_ok = (np.sign(cols - cx_img) == lado) & (np.abs(xcol(cols)) > 0.12 * K)
        mk = pele & faixa[:, None] & lado_ok[None, :]
        if mk.sum() < 80:
            continue
        # só a MAIOR mancha de pele (a mão); respingos/estampas cor de pele na roupa ficam de fora
        from collections import deque
        lab = np.zeros(mk.shape, np.int32); n_ = 0; tam = {}
        for y_, x_ in zip(*np.where(mk)):
            if lab[y_, x_]:
                continue
            n_ += 1; fila = deque([(y_, x_)]); lab[y_, x_] = n_; c_ = 0
            while fila:
                a_, b_ = fila.popleft(); c_ += 1
                for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q1, q2 = a_ + da, b_ + db
                    if 0 <= q1 < mk.shape[0] and 0 <= q2 < mk.shape[1] and mk[q1, q2] and not lab[q1, q2]:
                        lab[q1, q2] = n_; fila.append((q1, q2))
            tam[n_] = c_
        # a MÃO é a mancha de pele grande mais BAIXA (listras bege da manga ou respingos não contam)
        grandes = [k for k, v in tam.items() if v >= 0.25 * max(tam.values())]
        fundo = {k: np.where(lab == k)[0].max() for k in grandes}
        maior = max(grandes, key=lambda k: fundo[k])
        mk = lab == maior
        ys_, xs_ = np.where(mk)
        out[lado] = (float(zrow(ys_.min())), float(zrow(ys_.max())), float(xcol(xs_.mean())))
    return out


MAOS = maos_pela_folha()


def contorno_fora(z, lado, r):
    """Plano B (braço encostado no corpo, ex.: manga larga/saia): centro do braço = contorno de fora - raio."""
    sl = fatia(z, 0.008)
    sl = sl[np.sign(sl[:, 0]) == lado]
    xo = np.abs(sl[:, 0]).max()
    perto = sl[np.abs(sl[:, 0]) > xo - 1.2 * r]
    return np.array([lado * (xo - r), float(np.median(perto[:, 1])), z])   # mediana: alça/mochila não puxa para trás


def braco_solto(lado):
        run = RUNS[lado]
        zb = run
        z_alto, z_mao = float(run.max()), float(run.min())
        # punho: o ponto mais fino do braço entre 9 e 25 cm acima do fundo da mão
        cand = [z for z in zb if z_mao + 0.09 * K < z < z_mao + 0.25 * K]
        larg = [np.ptp(braco(z, lado)[:, 0]) * np.ptp(braco(z, lado)[:, 1]) for z in cand]
        z_punho = cand[int(np.argmin(larg))]
        c_ax = centro(braco(z_alto - 0.03, lado))
        ombro = np.array([c_ax[0] - lado * 0.02, c_ax[1], z_alto + 0.55 * (Z_PESC - z_alto)])
        punho = centro(braco(z_punho, lado)); punho[2] = z_punho
        z_cot = z_punho + 0.5 * (ombro[2] - z_punho)
        cotovelo = centro(braco(z_cot, lado)); cotovelo[2] = z_cot; cotovelo[1] += 0.012
        ponta = centro(braco(z_mao + 0.015, lado)); ponta[2] = z_mao + 0.015
        return ombro, cotovelo, punho, ponta, z_alto


for lado, suf in ((1, "l"), (-1, "r")):
    solto_ok = False
    if BRACO_SOLTO:
        try:
            ombro, cotovelo, punho, ponta, z_alto = braco_solto(lado)
            solto_ok = True
        except (TypeError, ValueError, IndexError):
            print(f"[rig] braço {suf}: medição do braço solto falhou -> plano B")
    if not solto_ok:
        # proporções medidas no gerente (ombro 0,741H, cotovelo 0,626H, punho 0,51H, ponta da mão 0,395H),
        # ancoradas no pescoço deste personagem
        z_sh = Z_PESC - 0.09 * H
        r_b = 0.045 * K
        ombro = contorno_fora(z_sh - 0.03 * K, lado, 0.06 * K); ombro[2] = z_sh
        mao_img = MAOS.get(lado)
        if mao_img:     # mão achada pela pele na vista de frente: topo = punho, fundo = ponta
            z_topo_pele, z_po, x_m = mao_img
            z_pu = min(z_topo_pele, z_po + 0.105 * H)       # a pele pode incluir o antebraço (manga 3/4)
            punho = contorno_fora(z_pu, lado, r_b * 0.8); punho[0] = x_m
            ponta = contorno_fora(z_po + 0.015 * K, lado, r_b * 0.9); ponta[0] = x_m
            ponta[2] = z_po + 0.015 * K
            print(f"[rig] mão {suf} pela pele da folha: punho z={z_pu:.3f}, ponta z={z_po:.3f}")
        else:
            punho = contorno_fora(z_sh - 0.231 * H, lado, r_b * 0.8)
            ponta = contorno_fora(z_sh - 0.346 * H, lado, r_b * 0.9)
        cotovelo = contorno_fora((z_sh + punho[2]) / 2, lado, r_b); cotovelo[1] += 0.012
        z_alto = z_sh - 0.11 * H
        print(f"[rig] braço {suf}: encostado no corpo -> plano B (proporções + contorno)")
    J[f"ombro_{suf}"], J[f"cotovelo_{suf}"], J[f"punho_{suf}"], J[f"mao_{suf}"] = ombro, cotovelo, punho, ponta
    J[f"_axila_{suf}"] = z_alto

# --- pernas: abaixo da virilha o tronco se divide em 2 grupos centrais
def pernas(z):
    # perto do quadril as mãos ficam do lado (|x| > 0,2); mais embaixo só há pernas (pés podem ser bem abertos)
    return [g for g in GX(z) if abs(g[:, 0].mean()) < (0.2 * K if z > 0.6 * K else 0.6 * K)]


z_virilha = max(z for z in zs if z < 0.6 * H and len(pernas(z)) >= 2)
for lado, suf in ((1, "l"), (-1, "r")):
    def perna(z):
        for dz in (0, 0.004, -0.004, 0.008, -0.008):
            gs = [g for g in pernas(z + dz) if np.sign(g[:, 0].mean()) == lado]
            if gs:
                return max(gs, key=len)
        return None
    c_v = centro(perna(z_virilha - 0.04))
    tronco = fatia(z_virilha + 0.075 * K, xmax=0.17 * K)
    z_q = z_virilha + 0.075 * K
    if z_q < 0.43 * H:   # saia/vestido: a "virilha" medida é a barra da saia -> quadril pela proporção
        z_q = 0.46 * H
        tronco = fatia(z_q, xmax=0.2 * K)
        print("[rig] quadril pela proporção (saia/vestido esconde a virilha)")
    quadril = np.array([c_v[0] * 0.8, (tronco[:, 1].min() + tronco[:, 1].max()) / 2, z_q])
    # sapato: onde a perna "cresce" para a frente (profundidade 1,5x a da canela)
    prof_canela = np.ptp(perna(0.25 * K)[:, 1])
    z_sap = max(z for z in zs if z < 0.25 * K and perna(z) is not None and np.ptp(perna(z)[:, 1]) > 1.5 * prof_canela)
    canela = centro(perna(z_sap + 0.03))
    tornozelo = np.array([canela[0], canela[1] + 0.008, z_sap - 0.02])
    z_joe = tornozelo[2] + 0.5 * (quadril[2] - tornozelo[2]) + 0.01
    joelho = centro(perna(z_joe)); joelho[2] = z_joe; joelho[1] -= 0.01
    pe = P[(P[:, 2] < 0.05) & (np.sign(P[:, 0]) == lado) & (np.abs(P[:, 0]) > 0.02)]
    ponta_pe = np.array([pe[:, 0].mean(), pe[:, 1].min() + 0.005, 0.03])
    bola = np.array([ponta_pe[0], ponta_pe[1] + 0.07, 0.03])
    J[f"quadril_{suf}"], J[f"joelho_{suf}"], J[f"tornozelo_{suf}"] = quadril, joelho, tornozelo
    J[f"bola_{suf}"], J[f"ponta_pe_{suf}"] = bola, ponta_pe

# --- coluna, pescoço e cabeça
z_quad = (J["quadril_l"][2] + J["quadril_r"][2]) / 2
z_ombro = (J["ombro_l"][2] + J["ombro_r"][2]) / 2
z_pesc = Z_PESC


def eixo(z):
    t = fatia(z, xmax=0.15)
    y0, y1 = t[:, 1].min(), t[:, 1].max()
    prof = min(y1 - y0, 0.27 * K)            # mochila/capuz atrás não empurram a coluna para trás
    return np.array([0.0, y0 + 0.575 * prof, z])


for nome, frac in (("pelvis", 0), ("spine_01", 0.22), ("spine_02", 0.45), ("spine_03", 0.70)):
    J[nome] = eixo(z_quad + frac * (z_pesc - 0.06 - z_quad))
J["neck_01"] = eixo(z_pesc - 0.06)
J["cabeca_base"] = eixo(z_pesc - 0.01)
J["topo"] = np.array([0.0, J["cabeca_base"][1], H])
for lado, suf in ((1, "l"), (-1, "r")):
    J[f"clavicula_{suf}"] = np.array([lado * 0.03, J["spine_03"][1], z_pesc - 0.07])

# ajustes manuais (se existirem)
aj = BASE / "juntas.json"
if aj.exists():
    for k_, v_ in json.load(open(aj)).items():
        if not k_.startswith("_"):
            J[k_] = np.array(v_, float)
json.dump({k_: (np.round(v_, 4).tolist() if hasattr(v_, "tolist") else v_) for k_, v_ in J.items()},
          open(TRAB / f"{SLUG}-juntas.json", "w"), indent=1)
print("[rig] juntas:", {k_: np.round(v_, 3).tolist() for k_, v_ in J.items() if hasattr(v_, "tolist")})
print(f"[rig] virilha {z_virilha:.3f}  pescoço {z_pesc:.3f}  axilas {J['_axila_l']:.3f}/{J['_axila_r']:.3f}")

# ---------------------------------------------------------------- armadura
arm_d = bpy.data.armatures.new(f"{SLUG}-esqueleto")
arm = bpy.data.objects.new("Armature", arm_d)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
for o in bpy.context.scene.objects:
    o.select_set(o is arm)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm_d.edit_bones
OSSOS = []


def osso(nome, a, b, pai=None, conecta=False, deforma=True, frente=False):
    o = eb.new(nome)
    o.head, o.tail = Vector(a), Vector(b)
    if pai:
        o.parent = eb[pai]
        o.use_connect = conecta
    o.use_deform = deforma
    o.align_roll(Vector((0, 0, 1)) if frente else Vector((0, -1, 0)))
    OSSOS.append(nome)
    return o


osso("root", (0, 0, 0), (0, 0, 0.12), deforma=False)
osso("pelvis", J["pelvis"], J["spine_01"], "root")
osso("spine_01", J["spine_01"], J["spine_02"], "pelvis", True)
osso("spine_02", J["spine_02"], J["spine_03"], "spine_01", True)
osso("spine_03", J["spine_03"], J["neck_01"], "spine_02", True)
osso("neck_01", J["neck_01"], J["cabeca_base"], "spine_03", True)
osso("Head", J["cabeca_base"], J["topo"], "neck_01", True)
for suf in ("l", "r"):
    osso(f"clavicle_{suf}", J[f"clavicula_{suf}"], J[f"ombro_{suf}"], "spine_03")
    osso(f"upperarm_{suf}", J[f"ombro_{suf}"], J[f"cotovelo_{suf}"], f"clavicle_{suf}", True)
    osso(f"lowerarm_{suf}", J[f"cotovelo_{suf}"], J[f"punho_{suf}"], f"upperarm_{suf}", True)
    osso(f"hand_{suf}", J[f"punho_{suf}"], J[f"mao_{suf}"], f"lowerarm_{suf}", True)
    osso(f"thigh_{suf}", J[f"quadril_{suf}"], J[f"joelho_{suf}"], "pelvis")
    osso(f"calf_{suf}", J[f"joelho_{suf}"], J[f"tornozelo_{suf}"], f"thigh_{suf}", True)
    osso(f"foot_{suf}", J[f"tornozelo_{suf}"], J[f"bola_{suf}"], f"calf_{suf}", True, frente=True)
    osso(f"ball_{suf}", J[f"bola_{suf}"], J[f"ponta_pe_{suf}"], f"foot_{suf}", True, frente=True)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- pesos automáticos (sem os óculos) + óculos na cabeça
oculos = None
GRUPO_RIGIDO = "rigido_cabeca" if "rigido_cabeca" in corpo.vertex_groups else "oculos"   # óculos, orelhas...
if GRUPO_RIGIDO in corpo.vertex_groups:
    bpy.context.view_layer.objects.active = corpo
    for o in bpy.context.scene.objects:
        o.select_set(o is corpo)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    corpo.vertex_groups.active_index = corpo.vertex_groups[GRUPO_RIGIDO].index
    bpy.ops.object.vertex_group_select()
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    oculos = [o for o in bpy.context.selected_objects if o is not corpo][0]
    corpo.vertex_groups.remove(corpo.vertex_groups[GRUPO_RIGIDO])

for o in bpy.context.scene.objects:
    o.select_set(o in (corpo, arm))
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
sem_peso = sum(1 for vv in corpo.data.vertices if not any(g.weight > 1e-4 for g in vv.groups))
print(f"[rig] vértices sem peso depois do automático: {sem_peso}")

bpy.context.view_layer.objects.active = corpo
for o in bpy.context.scene.objects:
    o.select_set(o is corpo)
bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)

if oculos:
    for g in list(oculos.vertex_groups):
        oculos.vertex_groups.remove(g)
    vg = oculos.vertex_groups.new(name="Head")
    vg.add(list(range(len(oculos.data.vertices))), 1.0, "REPLACE")
    for o in bpy.context.scene.objects:
        o.select_set(o in (corpo, oculos))
    bpy.context.view_layer.objects.active = corpo
    bpy.ops.object.join()
for m in list(corpo.modifiers):
    if m.type == "ARMATURE":
        m.object = arm
corpo.parent = arm
bpy.ops.wm.save_as_mainfile(filepath=str(TRAB / f"{SLUG}-rig.blend"))
print("[rig] FIM", len(OSSOS), "ossos")
