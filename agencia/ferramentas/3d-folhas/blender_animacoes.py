"""ETAPA 4 (Blender, sem tela): MOVIMENTOS HUMANOS feitos por código + GLB final.

Uso:  blender -b --python ferramentas/3d-folhas/blender_animacoes.py -- <slug> [--conferir]

Lê   escritorio/modelos/3d-folhas/<slug>/trabalho/<slug>-rig.blend
Cria as animações (30 fps, todas em LAÇO, no lugar — quem anda pelo escritório é o código do Three.js):
  parado (4 s)  andando (1,07 s = 2 passos; velocidade natural ~1,2 m/s)  sentado (4 s)  sentado_digitando (2 s)
  acenando (2,5 s)  conversando (4 s)  comemorando (2 s)
Sentado: os pés ficam no chão (origem) e a parte de baixo da coxa a ASSENTO m do chão (padrão 0,49 m, igual ao
escritório: alturaAssento). Exporta escritorio/modelos/3d-folhas/<slug>/<slug>.glb (malha + esqueleto + animações).
--conferir: renderiza quadros de cada animação em trabalho/<slug>-poses.png (Workbench) para conferir dobras.
Ângulos em graus, em eixos do PERSONAGEM: X = esquerda dele, Y = costas, Z = cima (ele olha para -Y).
  girar em X: + = osso de baixo vai para TRÁS (perna/braço) / tronco e cabeça inclinam para a FRENTE
  girar em Z: + = vira para a esquerda dele;  girar em Y: + = topo vai para a esquerda dele
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

args = sys.argv[sys.argv.index("--") + 1:]
SLUG = args[0]
CONFERIR = "--conferir" in args
ASSENTO = 0.49
RAIZ = Path(__file__).resolve().parents[2]
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / SLUG
TRAB = BASE / "trabalho"

bpy.ops.wm.open_mainfile(filepath=str(TRAB / f"{SLUG}-rig.blend"))
cena = bpy.context.scene
cena.render.fps = 30
arm = bpy.data.objects["Armature"]
corpo = bpy.data.objects[SLUG]
pb = arm.pose.bones
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
REST = {b.name: b.bone.matrix_local.to_quaternion() for b in pb}
for b in pb:
    b.rotation_mode = "QUATERNION"

# medidas do esqueleto
ossos = arm.data.bones
Z_QUADRIL = ossos["thigh_l"].head_local.z
L_COXA = (ossos["thigh_l"].tail_local - ossos["thigh_l"].head_local).length
L_CANELA = (ossos["calf_l"].tail_local - ossos["calf_l"].head_local).length
NADEGA = 0.09 * L_COXA / 0.375   # quanto a parte de baixo da coxa fica abaixo da junta do quadril (proporcional)


def zerar():
    for b in pb:
        b.rotation_quaternion = (1, 0, 0, 0)
        b.location = (0, 0, 0)


def girar(nome, *rots):
    q = Quaternion()
    for eixo, g in rots:
        if g:
            q = Quaternion(eixo, math.radians(g)) @ q
    R = REST[nome]
    pb[nome].rotation_quaternion = R.inverted() @ q @ R


def mover(nome, dx, dy, dz):
    pb[nome].location = REST[nome].inverted() @ Vector((dx, dy, dz))


def curva(pontos):
    """Curva periódica suave (Catmull-Rom) por pontos [(fase 0..1, valor)]."""
    ps = sorted(pontos)
    fs = [p[0] for p in ps] + [1.0 + ps[0][0]]
    u = [p[1] for p in ps]
    n = len(u)

    def f(t):
        t = (t - ps[0][0]) % 1.0 + ps[0][0]
        i = max(k for k in range(n) if fs[k] <= t + 1e-9)
        p0, p1, p2, p3 = u[(i - 1) % n], u[i % n], u[(i + 1) % n], u[(i + 2) % n]
        s = (t - fs[i]) / (fs[i + 1] - fs[i])
        return 0.5 * (2 * p1 + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3)
    return f


def suave(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def onda(t, freq, fase=0.0):
    return math.sin(2 * math.pi * (freq * t + fase))


def agachar(desce):
    """Ângulos (coxa, joelho, pé) para baixar o quadril 'desce' m com os pés parados no chão."""
    h = L_COXA + L_CANELA
    c = max(min(1 - desce / h, 1), 0.2)
    a = math.degrees(math.acos(c))
    return -a, 2 * a, -a


def pernas_retas(desce=0.0):
    c, j, p = agachar(desce)
    for s in ("l", "r"):
        girar(f"thigh_{s}", (X, c)); girar(f"calf_{s}", (X, j)); girar(f"foot_{s}", (X, p))
    mover("pelvis", 0, 0, -desce)


def respirar(t, periodo=4.0, forca=1.0):
    r = onda(t, 1 / periodo)
    girar("spine_02", (X, -1.2 * r * forca)); girar("spine_03", (X, -0.8 * r * forca))
    girar("clavicle_l", (Y, -1.5 * r * forca)); girar("clavicle_r", (Y, 1.5 * r * forca))


# ------------------------------------------------------------------ poses (t em segundos, dentro do laço)
def parado(t):
    T = 4.0
    pernas_retas(0.004 + 0.004 * (1 + onda(t, 1 / T)) / 2)
    mover("pelvis", 0.008 * onda(t, 1 / T, 0.1), 0, -0.004)
    girar("pelvis", (Y, 1.2 * onda(t, 1 / T, 0.1)))
    respirar(t, T)
    girar("spine_01", (Y, -1.0 * onda(t, 1 / T, 0.1)))
    girar("neck_01", (Z, 3 * onda(t, 1 / T, 0.3)))
    girar("Head", (Z, 5 * onda(t, 1 / T, 0.35)), (X, 2 * onda(t, 2 / T, 0.2)), (Y, 1.5 * onda(t, 1 / T)))
    for s, sg in (("l", 1), ("r", -1)):
        girar(f"upperarm_{s}", (X, 2 * onda(t, 1 / T, 0.15)), (Y, sg * 3))
        girar(f"lowerarm_{s}", (X, -10 - 2 * onda(t, 1 / T, 0.25)))
        girar(f"hand_{s}", (X, -4))


ANDAR_T = 32 / 30
QUADRIL = curva([(0, -25), (0.25, -6), (0.5, 15), (0.62, 20), (0.75, 2), (0.88, -22)])
JOELHO = curva([(0, 3), (0.12, 16), (0.4, 4), (0.56, 28), (0.7, 62), (0.84, 32), (0.95, 4)])
PE_GLOBAL = curva([(0, -14), (0.08, -2), (0.14, 0), (0.45, 0), (0.55, 10), (0.62, 24), (0.7, 8), (0.8, -4), (0.92, -8)])


def andando(t):
    p = (t / ANDAR_T) % 1.0
    for s, off in (("l", 0.0), ("r", 0.5)):
        q = (p + off) % 1.0
        h, j = QUADRIL(q), JOELHO(q)
        girar(f"thigh_{s}", (X, h)); girar(f"calf_{s}", (X, j)); girar(f"foot_{s}", (X, PE_GLOBAL(q) - h - j))
        girar(f"ball_{s}", (X, -18 * max(0.0, math.sin(math.pi * (q - 0.5) / 0.15)) if 0.5 < q < 0.65 else 0))
    c = math.cos(2 * math.pi * p)
    mover("pelvis", 0.012 * math.sin(2 * math.pi * p), 0, -0.012 - 0.016 * (1 + math.cos(4 * math.pi * p)) / 2)
    girar("pelvis", (Z, -6 * c), (Y, -3 * math.sin(2 * math.pi * p)), (X, 2))
    girar("spine_01", (X, 2))
    girar("spine_02", (Z, 4 * c), (X, 1.5))
    girar("spine_03", (Z, 5 * c), (Y, 1.5 * math.sin(2 * math.pi * p)))
    girar("neck_01", (Z, -1.5 * c))
    girar("Head", (Z, -1.5 * c), (X, -1 + 1.5 * math.cos(4 * math.pi * p)))
    for s, sg, off in (("l", 1, 0.0), ("r", -1, 0.5)):
        a = math.cos(2 * math.pi * (p + off - 0.04))        # braço em oposição à perna do mesmo lado (com atraso)
        girar(f"upperarm_{s}", (X, 20 * a), (Y, sg * 5))
        girar(f"lowerarm_{s}", (X, -12 - 16 * (1 - a) / 2))
        girar(f"hand_{s}", (X, -6 - 4 * (1 - a) / 2))
        girar(f"clavicle_{s}", (Z, sg * 2 * a))


def base_sentado(t, T=4.0):
    desce = Z_QUADRIL - (ASSENTO + NADEGA)
    mover("pelvis", 0, 0.02, -desce)
    girar("pelvis", (X, -6))
    for s, sg in (("l", 1), ("r", -1)):
        girar(f"thigh_{s}", (X, -84), (Z, sg * 7))
        girar(f"calf_{s}", (X, 84))
        girar(f"foot_{s}", (X, 0))


def sentado(t):
    T = 4.0
    base_sentado(t)
    respirar(t, T)
    girar("spine_01", (X, 7)); girar("spine_02", (X, 2))
    girar("Head", (Z, 10 * onda(t, 1 / T, 0.2)), (X, 3 + 3 * onda(t, 2 / T)))
    for s, sg in (("l", 1), ("r", -1)):
        girar(f"upperarm_{s}", (X, -22 + 1.5 * onda(t, 1 / T)), (Y, sg * 4))
        girar(f"lowerarm_{s}", (X, -52), (Z, -sg * 14))
        girar(f"hand_{s}", (X, 8), (Z, -sg * 10))


def sentado_digitando(t):
    T = 2.0
    base_sentado(t)
    respirar(t, 4.0, 0.6)
    girar("spine_01", (X, 9)); girar("spine_02", (X, 4)); girar("spine_03", (X, -1))
    girar("neck_01", (X, 4))
    girar("Head", (X, 9 + 1.5 * onda(t, 1 / T, 0.3)), (Z, 3 * onda(t, 0.5 / T, 0.1)))
    for s, sg, f1 in (("l", 1, 0.0), ("r", -1, 0.37)):
        girar(f"upperarm_{s}", (X, -20 + 1.2 * onda(t, 1 / T, f1)), (Y, sg * 6))
        girar(f"lowerarm_{s}", (X, -60 + 2 * onda(t, 2 / T, f1)), (Z, -sg * 20))
        tecla = 5 * onda(t, 10 / T, f1) + 3 * onda(t, 7 / T, f1 + 0.2)        # dedos batendo (mão inteira)
        girar(f"hand_{s}", (X, 12 + tecla), (Z, sg * 2 * onda(t, 3 / T, f1)))


def acenando(t):
    T = 2.5
    up = suave(0.0, 0.35, t) * (1 - suave(2.05, 2.45, t))
    tchau = 24 * onda(t, 2.4, 0.0) * suave(0.25, 0.5, t) * (1 - suave(1.9, 2.15, t))
    pernas_retas(0.006)
    respirar(t, T)
    girar("pelvis", (Y, 2 * up))
    girar("spine_02", (Y, -2 * up), (Z, -3 * up))
    girar("Head", (Y, -5 * up), (Z, -6 * up), (X, -3 * up))
    girar("clavicle_r", (Y, 8 * up))
    girar("upperarm_r", (Y, 80 * up), (X, -18 * up))
    girar("lowerarm_r", (Y, 85 * up + tchau))
    girar("hand_r", (Y, 0.45 * tchau), (X, -5 * up))
    girar("upperarm_l", (Y, 3)); girar("lowerarm_l", (X, -12)); girar("hand_l", (X, -4))


def conversando(t):
    T = 4.0
    pernas_retas(0.005)
    respirar(t, T)
    girar("pelvis", (Y, 1.5 * onda(t, 1 / T)))
    girar("spine_02", (Z, 4 * onda(t, 1 / T, 0.1)))
    girar("spine_03", (X, 2 * onda(t, 2 / T)))
    girar("Head", (X, 4 * onda(t, 4 / T, 0.1)), (Z, 9 * onda(t, 1 / T, 0.3)), (Y, 3 * onda(t, 2 / T, 0.2)))
    for s, sg, fa, fb in (("l", 1, 2 / T, 0.0), ("r", -1, 3 / T, 0.4)):
        g = onda(t, fa, fb)
        girar(f"upperarm_{s}", (X, -16 - 8 * g), (Y, sg * 10))
        girar(f"lowerarm_{s}", (X, -58 - 14 * g), (Z, -sg * (14 + 8 * onda(t, 1 / T, fb))))
        girar(f"hand_{s}", (Y, sg * 28 * onda(t, fa, fb + 0.25)), (X, -8))


def comemorando(t):
    T = 2.0
    pulso = (1 - math.cos(2 * math.pi * 2 * t / T)) / 2            # 2 socos no ar por laço
    pernas_retas(0.01 + 0.035 * pulso)
    girar("spine_02", (X, -4 - 2 * pulso), (Z, -5))
    girar("spine_03", (X, -3))
    girar("Head", (X, -9 - 4 * pulso), (Y, -4), (Z, -6))
    girar("clavicle_r", (Y, 12 + 6 * pulso))
    girar("upperarm_r", (Y, 82 + 12 * pulso), (X, -10))
    girar("lowerarm_r", (Y, 70 + 25 * pulso))
    girar("hand_r", (Y, 5))
    girar("upperarm_l", (X, -8 + 6 * pulso), (Y, 6))           # punho fechado na altura da barriga ("é isso!")
    girar("lowerarm_l", (X, -80 - 12 * pulso), (Z, -10))
    girar("hand_l", (X, 10 * pulso))


ANIMS = [("parado", 4.0, parado), ("andando", ANDAR_T, andando), ("sentado", 4.0, sentado),
         ("sentado_digitando", 2.0, sentado_digitando), ("acenando", 2.5, acenando),
         ("conversando", 4.0, conversando), ("comemorando", 2.0, comemorando)]

arm.animation_data_create()
for nome, dur, fn in ANIMS:
    act = bpy.data.actions.get(nome) or bpy.data.actions.new(nome)
    act.use_fake_user = True
    arm.animation_data.action = act
    n = round(dur * 30)
    for f in range(n + 1):
        zerar()
        fn((f % n) / 30.0)
        for b in pb:
            b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
        pb["pelvis"].keyframe_insert("location", frame=f, group="pelvis")
    print(f"[anim] {nome}: {n} quadros ({dur:.2f} s)")
arm.animation_data.action = None
zerar()

# ------------------------------------------------------------------ textura final do disco (rosto do retrato, rosto_retrato.py)
tex_disco = TRAB / f"{SLUG}-textura.png"
if tex_disco.exists():
    for mat in corpo.data.materials:
        if mat and mat.use_nodes:
            for no in mat.node_tree.nodes:
                if no.type == "TEX_IMAGE" and no.image and no.image.name.startswith(f"{SLUG}-textura"):
                    novo = bpy.data.images.load(str(tex_disco), check_existing=False)
                    novo.name = f"{SLUG}-textura-final"
                    novo.pack()
                    no.image = novo
                    print("[anim] textura do disco aplicada:", tex_disco.name)

# ------------------------------------------------------------------ exportar GLB
SAIDA = BASE / f"{SLUG}.glb"
for o in cena.objects:
    o.select_set(o in (arm, corpo))
bpy.context.view_layer.objects.active = arm
opts = dict(filepath=str(SAIDA), export_format="GLB", use_selection=True, export_animations=True,
            export_animation_mode="ACTIONS", export_force_sampling=True, export_image_format="JPEG",
            export_jpeg_quality=88, export_skins=True, export_def_bones=False, export_reset_pose_bones=True,
            export_optimize_animation_size=True)
try:
    bpy.ops.export_scene.gltf(**opts)
except TypeError as e:
    print("[anim] opção não aceita, exportando com o básico:", e)
    for k in ("export_reset_pose_bones", "export_optimize_animation_size", "export_def_bones"):
        opts.pop(k, None)
    bpy.ops.export_scene.gltf(**opts)
print(f"[anim] GLB: {SAIDA} ({SAIDA.stat().st_size / 1e6:.2f} MB)")
bpy.ops.wm.save_as_mainfile(filepath=str(TRAB / f"{SLUG}-animado.blend"))

# ------------------------------------------------------------------ conferência (quadros renderizados)
if CONFERIR:
    import array
    import os
    import tempfile
    cena.render.engine = "BLENDER_WORKBENCH"
    cena.display.shading.light = "STUDIO"
    cena.display.shading.color_type = "TEXTURE"
    cena.render.resolution_x, cena.render.resolution_y = 260, 400
    cena.render.film_transparent = False
    cena.world = cena.world or bpy.data.worlds.new("w")
    cam_d = bpy.data.cameras.new("cam"); cam_d.type = "ORTHO"; cam_d.ortho_scale = 2.05
    cam = bpy.data.objects.new("cam", cam_d); cena.collection.objects.link(cam); cena.camera = cam
    tmp = tempfile.mkdtemp()
    linhas = []
    for nome, dur, fn in ANIMS:
        arm.animation_data.action = bpy.data.actions[nome]
        n = round(dur * 30)
        quadros = []
        for k, f in enumerate([0, n // 4, n // 2, 3 * n // 4]):
            cena.frame_set(f)
            ang = math.radians(0 if nome not in ("andando", "sentado", "sentado_digitando") else 70)
            cam.location = Vector((8 * math.sin(ang), -8 * math.cos(ang), 0.95))
            cam.rotation_euler = (math.radians(90), 0, ang)
            cena.render.filepath = os.path.join(tmp, f"{nome}-{k}.png")
            bpy.ops.render.render(write_still=True)
            quadros.append(cena.render.filepath)
        linhas.append(quadros)
    w, h = 260, 400
    cols, rows = 4, len(linhas)
    final = bpy.data.images.new("poses", w * cols, h * rows)
    px = array.array("f", [0.0]) * (w * cols * h * rows * 4)
    for r, quadros in enumerate(linhas):
        for c, q in enumerate(quadros):
            im = bpy.data.images.load(q)
            src = array.array("f", [0.0]) * (w * h * 4)
            im.pixels.foreach_get(src)
            rr = rows - 1 - r
            for y in range(h):
                o = ((rr * h + y) * w * cols + c * w) * 4
                px[o:o + w * 4] = src[y * w * 4:(y + 1) * w * 4]
    final.pixels.foreach_set(px)
    final.filepath_raw = str(TRAB / f"{SLUG}-poses.png")
    final.file_format = "PNG"
    final.save()
    print("[anim] conferência:", TRAB / f"{SLUG}-poses.png")
