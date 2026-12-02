# Passo 5 — cabelo: volume curto nas laterais e topete por cima, puxado para trás (como na folha)
import bpy, bmesh, math
from mathutils import Vector

dg = bpy.context.evaluated_depsgraph_get()
cab_eval = bpy.data.objects['Cabeca'].evaluated_get(dg)
cabelo_m = material('Cabelo', '#4a2c1e', 0.55)

def suave(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)

def linha_cabelo(x, y):
    """Altura mínima do cabelo em cada ponto (testa, têmporas, acima da orelha, nuca)."""
    ax = abs(x)
    frente = interp([(0, 1.0, 1.702), (0.05, 1.0, 1.700), (0.085, 1.0, 1.688), (0.11, 1.0, 1.655)], ax, 2)
    if y < -0.06:
        return frente
    if y < 0.05:   # lateral: acima da orelha (topo da orelha ~1,632)
        lat = 1.640 if ax > 0.09 else frente
        return frente + (lat - frente) * suave(-0.06, 0.0, y)
    return interp([(0.05, 1.0, 1.640), (0.10, 1.0, 1.575), (0.20, 1.0, 1.545)], y, 2)   # nuca

def espessura(x, y, z):
    ax = abs(x)
    topo = suave(1.66, 1.75, z)                 # mais volume em cima
    lado = 1 - suave(0.06, 0.11, ax) * (1 - topo)
    t = 0.004 + 0.022 * topo * lado
    if y < -0.02:                               # topete na frente
        t += 0.012 * suave(1.70, 1.76, z) * suave(-0.02, -0.09, y)
    return t

me = cab_eval.to_mesh()
bm = bmesh.new(); bm.from_mesh(me); cab_eval.to_mesh_clear()
fora = [f for f in bm.faces if f.calc_center_median().z < linha_cabelo(*f.calc_center_median().xy)]
bmesh.ops.delete(bm, geom=fora, context='FACES')
suavizar_borda(bm, cab_eval)
bm.normal_update(); bm.verts.index_update()
pesos = {}
TMAX = 0.040
for v in bm.verts:
    t = espessura(v.co.x, v.co.y, v.co.z)
    pesos[v.index] = t / TMAX
    v.co += v.normal * 0.0008
o = objeto('Cabelo', bm, mat=cabelo_m, subsurf=0)
vg = o.vertex_groups.new(name='Volume')
for i, w in pesos.items():
    vg.add([i], w, 'REPLACE')
sol = o.modifiers.new('Volume', 'SOLIDIFY')
sol.thickness = TMAX; sol.offset = 1; sol.vertex_group = 'Volume'; sol.thickness_vertex_group = 0.1
m = o.modifiers.new('Suavizar', 'SUBSURF'); m.levels = 2; m.render_levels = 2

vista('tres_quartos', alvo=(0, -0.02, 1.64), dist=0.75, xray=False)
print("Passo 5 ok: cabelo")
