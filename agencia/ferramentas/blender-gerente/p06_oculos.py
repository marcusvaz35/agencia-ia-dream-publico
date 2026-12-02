# Passo 6 — óculos de aro grosso preto, retangulares com cantos arredondados, apoiados no nariz
import bpy, math
from mathutils import Vector

aro_m = material('Oculos', '#121212', 0.25)

def curva(nome, pontos, raio, ciclica=False, mat=aro_m):
    velho = bpy.data.objects.get(nome)
    if velho:
        bpy.data.objects.remove(velho, do_unlink=True)
    cu = bpy.data.curves.new(nome, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_mode = 'ROUND'; cu.bevel_depth = raio; cu.bevel_resolution = 4
    cu.resolution_u = 12
    sp = cu.splines.new('POLY'); sp.points.add(len(pontos) - 1)
    for p, c in zip(sp.points, pontos):
        p.co = (c[0], c[1], c[2], 1)
    sp.use_cyclic_u = ciclica
    o = bpy.data.objects.new(nome, cu)
    bpy.data.collections['Gerente'].objects.link(o)
    cu.materials.append(mat)
    return o

def retangulo_arredondado(cx, cz, w, h, r, y, n=8):
    """Contorno da lente (largura w, altura h, cantos com raio r) no plano do rosto."""
    pts = []
    cantos = [(cx + w/2 - r, cz + h/2 - r, 0), (cx - w/2 + r, cz + h/2 - r, 90),
              (cx - w/2 + r, cz - h/2 + r, 180), (cx + w/2 - r, cz - h/2 + r, 270)]
    for x0, z0, a0 in cantos:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            # a frente das lentes acompanha levemente a curva do rosto
            x = x0 + r * math.cos(a)
            pts.append((x, y + 0.10 * x * x, z0 + r * math.sin(a)))
    return pts

Y = -0.150          # plano dos óculos (na frente dos olhos)
Z = 1.607
LW, LH, R = 0.064, 0.047, 0.011
for lado, s in (('E', -1), ('D', 1)):
    cx = s * 0.043
    curva(f'Aro_{lado}', retangulo_arredondado(cx, Z, LW, LH, R, Y), 0.0034, ciclica=True)
    # haste: do canto de fora até a orelha, rente à lateral da cabeça
    x0 = s * (0.043 + LW / 2)
    haste = [(x0, Y + 0.10 * x0 * x0, Z + 0.016), (s * 0.104, -0.105, Z + 0.016),
             (s * 0.121, -0.040, Z + 0.015), (s * 0.123, 0.010, Z + 0.012), (s * 0.118, 0.032, Z - 0.004)]
    curva(f'Haste_{lado}', haste, 0.0022)
# ponte sobre o nariz
xi = 0.043 - LW / 2
curva('Ponte_Oculos', [(-xi, Y + 0.0002, Z + 0.006), (0, Y - 0.002, Z + 0.009), (xi, Y + 0.0002, Z + 0.006)], 0.0030)

vista('frente', alvo=(0, -0.1, 1.61), dist=0.42, xray=False)
print("Passo 6 ok: óculos")
