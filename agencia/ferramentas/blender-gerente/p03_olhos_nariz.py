# Passo 3 — olhos (globo, íris, pupila, brilho, pálpebra) e nariz, encaixados na superfície do rosto
import bpy, bmesh, math
from mathutils import Vector

dg = bpy.context.evaluated_depsgraph_get()
cab = bpy.data.objects['Cabeca'].evaluated_get(dg)

def superficie(x, z, de=-1.0):
    """Ponto da pele do rosto em (x, z), vindo da frente (-Y)."""
    ok, p, n, i = cab.ray_cast(Vector((x, de, z)), Vector((0, 1, 0)))
    return (p, n) if ok else (Vector((x, -0.12, z)), Vector((0, -1, 0)))

branco = material('Olho_Branco', '#f4f1ec', 0.25)
iris_m = material('Iris', '#4a2a17', 0.3)
pupila_m = material('Pupila', '#0d0806', 0.2)
brilho_m = material('Brilho', '#ffffff', 0.05)
pele = bpy.data.materials['Pele']

def esfera(nome, raio, centro, escala=(1, 1, 1), mat=None, seg=24, aneis=16, subsurf=1):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=aneis, radius=raio)
    for v in bm.verts:
        v.co = Vector((v.co.x * escala[0], v.co.y * escala[1], v.co.z * escala[2])) + Vector(centro)
    return objeto(nome, bm, mat=mat, subsurf=subsurf)

OLHO_Z, OLHO_X, OLHO_R = 1.606, 0.042, 0.0215
for lado, s in (('E', -1), ('D', 1)):
    x = s * OLHO_X
    p, n = superficie(x, OLHO_Z)
    c = Vector((x, p.y + OLHO_R * 0.62, OLHO_Z))       # o globo afunda um pouco no rosto
    esfera(f'Olho_{lado}', OLHO_R, c, mat=branco)
    frente = c.y - OLHO_R
    esfera(f'Iris_{lado}', OLHO_R * 0.64, (x, frente + 0.0038, OLHO_Z - 0.001), (1, 0.32, 1), iris_m)
    esfera(f'Pupila_{lado}', OLHO_R * 0.33, (x, frente + 0.0022, OLHO_Z - 0.001), (1, 0.30, 1), pupila_m)
    esfera(f'Brilho_{lado}', OLHO_R * 0.12, (x + s * 0.004, frente + 0.0008, OLHO_Z + 0.005), (1, 0.4, 1), brilho_m)
    # pálpebra de cima: casca de pele cobrindo o topo do globo (olhar relaxado)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=OLHO_R * 1.10)
    for v in list(bm.verts):
        if v.co.z < OLHO_R * 0.58 or v.co.y > OLHO_R * 0.35:
            bm.verts.remove(v)
    for v in bm.verts:
        v.co += c
    objeto(f'Palpebra_{lado}', bm, mat=pele, subsurf=1)
    # anel de pele em volta do olho (encaixe na órbita): toro achatado
    bm = bmesh.new(); R1, R2, NU, NV = OLHO_R * 1.0, 0.0032, 32, 8
    vs = [[bm.verts.new((x + (R1 + R2 * math.cos(b)) * math.cos(a), c.y - OLHO_R * 0.62 + R2 * math.sin(b) * 0.8,
                         OLHO_Z + (R1 + R2 * math.cos(b)) * math.sin(a)))
           for b in [2 * math.pi * k / NV for k in range(NV)]] for a in [2 * math.pi * k / NU for k in range(NU)]]
    for u in range(NU):
        for w in range(NV):
            bm.faces.new((vs[u][w], vs[(u + 1) % NU][w], vs[(u + 1) % NU][(w + 1) % NV], vs[u][(w + 1) % NV]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objeto(f'Orbita_{lado}', bm, mat=pele, subsurf=1)

# NARIZ — ponte estreita que desce e alarga até a ponta arredondada (estilo Pixar)
NARIZ = [  # z, meia-largura, frente, trás
    (1.553, 0.014, -0.136, -0.116),
    (1.560, 0.022, -0.150, -0.116),   # base larga
    (1.569, 0.022, -0.158, -0.118),   # ponta redonda
    (1.582, 0.016, -0.153, -0.120),
    (1.600, 0.012, -0.141, -0.121),
    (1.620, 0.011, -0.132, -0.121),   # ponte larga entre os olhos
    (1.632, 0.010, -0.127, -0.120),
]
objeto('Nariz', loft(NARIZ, segmentos=16, expoente=2.0), mat=pele, subsurf=2)
for lado, s in (('E', -1), ('D', 1)):   # asas do nariz, discretas
    esfera(f'Narina_{lado}', 0.0085, (s * 0.019, -0.139, 1.560), (1.0, 0.9, 0.8), pele)

vista('frente', alvo=(0, -0.1, 1.6), dist=0.45, xray=False)
print("Passo 3 ok: olhos e nariz")
