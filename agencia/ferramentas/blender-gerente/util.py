# Funções comuns da modelagem do gerente (rodar antes de cada passo: r('util.py'))
import bpy, bmesh, math
from mathutils import Vector

ALTURA = 1.80

def vista(tipo='frente', alvo=(0, 0, 0.9), dist=2.4, xray=True):
    """Muda a vista 3D da aba atual: frente, lado, tres_quartos, costas, topo."""
    rot = {
        'frente': (0.7071068, 0.7071068, 0, 0),
        'lado':   (0.5, 0.5, 0.5, 0.5),          # olhando do lado direito (+X)
        'costas': (0, 0, 0.7071068, 0.7071068),
        'tres_quartos': (0.8001, 0.5332, 0.1544, 0.2317),
    }
    for area in bpy.context.window.screen.areas:
        if area.type == 'VIEW_3D':
            sp = area.spaces.active
            r3d = sp.region_3d
            if tipo in rot:
                r3d.view_rotation = rot[tipo]
            r3d.view_perspective = 'PERSP' if tipo == 'tres_quartos' else 'ORTHO'
            r3d.view_location = alvo
            r3d.view_distance = dist
            sp.shading.type = 'SOLID'
            sp.shading.show_xray = xray
            sp.shading.xray_alpha = 0.55
            sp.overlay.show_wireframes = False
            sp.show_region_ui = False
            area.tag_redraw()

def material(nome, cor, rugosidade=0.6, metal=0.0):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    r, g, b = [int(cor[i:i+2], 16) / 255 for i in (1, 3, 5)]
    # converte sRGB -> linear
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    rgba = (lin(r), lin(g), lin(b), 1)
    bsdf.inputs['Base Color'].default_value = rgba
    bsdf.inputs['Roughness'].default_value = rugosidade
    bsdf.inputs['Metallic'].default_value = metal
    m.diffuse_color = rgba
    return m

def objeto(nome, bm, colecao='Gerente', mat=None, subsurf=2, suave=True):
    """Cria (ou substitui) um objeto a partir de um bmesh."""
    velho = bpy.data.objects.get(nome)
    if velho:
        bpy.data.objects.remove(velho, do_unlink=True)
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me)
    bpy.data.collections[colecao].objects.link(o)
    if suave:
        for p in me.polygons:
            p.use_smooth = True
    if mat:
        me.materials.append(mat)
    if subsurf:
        m = o.modifiers.new('Suavizar', 'SUBSURF')
        m.levels = subsurf
        m.render_levels = subsurf
    return o

def interp(tabela, z, col):
    """Interpolação linear numa tabela [(z, v1, v2, ...)] ordenada por z."""
    if z <= tabela[0][0]:
        return tabela[0][col]
    for a, b in zip(tabela, tabela[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return a[col] + (b[col] - a[col]) * t
    return tabela[-1][col]

def loft(tabela, segmentos=16, expoente=2.0, fechar_baixo=True, fechar_cima=True, cx=0.0):
    """Superfície por seções (anéis). tabela: [(z, meia_largura, frente_y, tras_y)].
    Cada anel é uma superelipse; frente = -Y (o personagem olha para -Y)."""
    bm = bmesh.new()
    aneis = []
    for z, hw, f, t in tabela:
        cy, ry = (f + t) / 2, (t - f) / 2
        anel = []
        for i in range(segmentos):
            a = 2 * math.pi * i / segmentos
            c, s = math.cos(a), math.sin(a)
            x = hw * math.copysign(abs(c) ** (2 / expoente), c)
            y = cy + ry * math.copysign(abs(s) ** (2 / expoente), s)
            anel.append(bm.verts.new((cx + x, y, z)))
        aneis.append(anel)
    for a, b in zip(aneis, aneis[1:]):
        for i in range(segmentos):
            j = (i + 1) % segmentos
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if fechar_baixo:
        bm.faces.new(list(reversed(aneis[0])))
    if fechar_cima:
        bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

print("util carregado")

def suavizar_borda(bm, superficie_eval, it=25, f=0.5, afasta=0.0008):
    """Alisa só o contorno (borda aberta) seguindo a própria borda e cola de volta na superfície."""
    for _ in range(it):
        novos = {}
        for v in bm.verts:
            viz = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(viz) == 2:
                media = (viz[0].co + viz[1].co) / 2
                novos[v] = v.co.lerp(media, f)
        for v, co in novos.items():
            v.co = co
    for v in bm.verts:
        if any(e.is_boundary for e in v.link_edges):
            ok, p, n, i = superficie_eval.closest_point_on_mesh(v.co)
            if ok:
                v.co = p + n * afasta
    bm.normal_update()
