# Passo 4 — boca sorrindo com dentes, sobrancelhas, orelhas, bigode e barba (casca sobre a pele)
import bpy, bmesh, math
from mathutils import Vector

dg = bpy.context.evaluated_depsgraph_get()
cab_eval = bpy.data.objects['Cabeca'].evaluated_get(dg)
pele = bpy.data.materials['Pele']

def sup(x, z):
    ok, p, n, i = cab_eval.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
    return p if ok else Vector((x, -0.125, z))

def tira(nome, cima, baixo, mat, afasta=0.0012, espessura=0.0, subsurf=1):
    """Faixa colada no rosto entre duas linhas de pontos (x, z)."""
    bm = bmesh.new()
    a = [bm.verts.new(sup(x, z) + Vector((0, -afasta, 0))) for x, z in cima]
    b = [bm.verts.new(sup(x, z) + Vector((0, -afasta, 0))) for x, z in baixo]
    for i in range(len(a) - 1):
        bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = objeto(nome, bm, mat=mat, subsurf=0)
    if espessura:
        s = o.modifiers.new('Volume', 'SOLIDIFY'); s.thickness = espessura; s.offset = 1
    if subsurf:
        m = o.modifiers.new('Suavizar', 'SUBSURF'); m.levels = subsurf; m.render_levels = subsurf
    return o

# ---------- BOCA (sorriso aberto com dentes de cima) ----------
boca_m = material('Boca', '#4a1414', 0.5)
dente_m = material('Dentes', '#f6f1ea', 0.25)
W, ZB = 0.040, 1.533
N = 14
xs = [-W + 2 * W * i / N for i in range(N + 1)]
cima = [(x, ZB + 0.008 + 0.004 * (abs(x) / W) ** 2) for x in xs]          # cantos sobem (sorriso)
baixo = [(x, ZB + 0.006 - 0.017 * (1 - (x / W) ** 2)) for x in xs]       # lábio de baixo curvo
tira('Boca', cima, baixo, boca_m, afasta=0.0006)
dentes_b = [(x, max(b, c - 0.0075)) for (x, c), (_, b) in zip(cima, baixo)]
tira('Dentes', [(x, c - 0.0007) for x, c in cima], dentes_b, dente_m, afasta=0.0012)

# ---------- SOBRANCELHAS (grossas, escuras) ----------
pelo_m = material('Pelos', '#2b1a12', 0.8)
for lado, s in (('E', -1), ('D', 1)):
    pts = [(0.014, 1.641), (0.028, 1.646), (0.046, 1.649), (0.062, 1.648), (0.078, 1.643)]
    alt = [0.0165, 0.0160, 0.0145, 0.0125, 0.0090]
    cima_s = [(s * x, z + h / 2) for (x, z), h in zip(pts, alt)]
    baixo_s = [(s * x, z - h / 2) for (x, z), h in zip(pts, alt)]
    tira(f'Sobrancelha_{lado}', cima_s, baixo_s, pelo_m, afasta=0.0015, espessura=0.004)

# ---------- ORELHAS ----------
orelha_in = material('Pele_Sombra', '#b97a52', 0.6)
for lado, s in (('E', -1), ('D', 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.010, v.co.y * 0.018, v.co.z * 0.029))
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__('mathutils').Matrix.Rotation(math.radians(-12), 3, 'X'))
    for v in bm.verts:
        v.co += Vector((s * 0.112, 0.022, 1.603))
    objeto(f'Orelha_{lado}', bm, mat=pele, subsurf=1)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.004, v.co.y * 0.010, v.co.z * 0.017)) + Vector((s * 0.1205, 0.020, 1.602))
    objeto(f'Orelha_Dentro_{lado}', bm, mat=orelha_in, subsurf=1)

# ---------- BARBA + BIGODE: casca recortada da própria pele ----------
barba_m = material('Barba', '#2e1b12', 0.85)
def limite_z(ax):   # até onde a barba sobe, conforme a distância do centro
    return interp([(0, 1.0, 1.553), (0.032, 1.0, 1.551), (0.050, 1.0, 1.547), (0.070, 1.0, 1.546),
                   (0.090, 1.0, 1.562), (0.105, 1.0, 1.585), (0.130, 1.0, 1.618)], ax, 2)
def na_barba(co):
    x, y, z = co
    ax = abs(x)
    if z > limite_z(ax):
        return False
    if y > (-0.004 if z > 1.53 else 0.045):    # costeleta para antes da orelha; embaixo cobre a mandíbula
        return False
    if ((x / 0.041) ** 2 + ((z - 1.533) / 0.0115) ** 2) < 1:   # buraco da boca
        return False
    return True
me = cab_eval.to_mesh()
bm = bmesh.new(); bm.from_mesh(me); cab_eval.to_mesh_clear()
fora = [f for f in bm.faces if not na_barba(f.calc_center_median())]
bmesh.ops.delete(bm, geom=fora, context='FACES')
suavizar_borda(bm, cab_eval)
bm.normal_update()
for v in bm.verts:
    v.co += v.normal * 0.0012
o = objeto('Barba', bm, mat=barba_m, subsurf=0)
sol = o.modifiers.new('Volume', 'SOLIDIFY'); sol.thickness = 0.0042; sol.offset = 1
m = o.modifiers.new('Suavizar', 'SUBSURF'); m.levels = 1; m.render_levels = 2

vista('frente', alvo=(0, -0.1, 1.59), dist=0.42, xray=False)
print("Passo 4 ok: boca, sobrancelhas, orelhas e barba")
