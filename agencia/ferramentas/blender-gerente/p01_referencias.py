# Passo 1 — prepara a cena e coloca a folha do gerente como referência (frente e lado)
import bpy, math, os

PASTA = "/Volumes/HD 1TB/Agencia IA Dream/escritorio/personagens/gerente-geral"
ALTURA = 1.80  # altura do personagem em metros

# limpa a cena padrão (cubo, câmera, luz)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

cena = bpy.context.scene
cena.unit_settings.system = 'METRIC'

# coleções organizadas
def colecao(nome):
    c = bpy.data.collections.get(nome) or bpy.data.collections.new(nome)
    if c.name not in cena.collection.children:
        cena.collection.children.link(c)
    return c

ref = colecao("Referencias")
colecao("Gerente")

def imagem_ref(nome, arquivo, rot, loc):
    img = bpy.data.images.load(os.path.join(PASTA, arquivo), check_existing=True)
    o = bpy.data.objects.new(nome, None)
    o.empty_display_type = 'IMAGE'
    o.data = img
    w, h = img.size
    # o tamanho vale para o lado maior (altura): fica com 1,80 m de altura
    o.empty_display_size = ALTURA
    o.empty_image_offset = (-0.5, 0.0)       # pés na origem
    o.empty_image_depth = 'BACK'
    o.show_empty_image_only_axis_aligned = True  # só aparece na vista de frente/lado
    o.color[3] = 0.6
    o.use_empty_image_alpha = True
    o.rotation_euler = rot
    o.location = loc
    ref.objects.link(o)
    o.hide_select = True
    return o

imagem_ref("Ref_Frente", "frente.png", (math.radians(90), 0, 0), (0, 0.6, 0))
imagem_ref("Ref_Lado",   "perfil.png", (math.radians(90), 0, math.radians(90)), (-0.6, 0, 0))

# vista de frente ortográfica, centrada no personagem
for area in bpy.context.window.screen.areas:
    if area.type == 'VIEW_3D':
        r3d = area.spaces.active.region_3d
        r3d.view_perspective = 'ORTHO'
        r3d.view_rotation = (0.7071068, 0.7071068, 0, 0)  # vista de frente
        r3d.view_location = (0, 0, ALTURA / 2)
        r3d.view_distance = 2.4
        area.spaces.active.shading.type = 'SOLID'
print("Passo 1 ok: referências de frente e de lado no lugar")
