"""Renderiza 4 vistas (frente, 3/4, perfil, costas) de um GLB para conferir com a folha.

Uso: blender -b --python ferramentas/3d-folhas/blender_previa.py -- <entrada.glb> <saida.png> [cinza]
Junta as 4 vistas lado a lado num PNG. "cinza" ignora a textura (para ver só a forma).
"""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
entrada, saida = args[0], args[1]
so_forma = "cinza" in args[2:]
rosto = "rosto" in args[2:]  # close no rosto (frente, 3/4, perfil, costas da cabeça)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=entrada)
malhas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in malhas for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centro, altura = (mn + mx) / 2, (mx.z - mn.z)

cena = bpy.context.scene
cena.render.engine = "BLENDER_WORKBENCH"
cena.display.shading.light = "STUDIO"
cena.display.shading.color_type = "SINGLE" if so_forma else "TEXTURE"
cena.display.shading.single_color = (0.8, 0.8, 0.8)
cena.display.shading.show_cavity = True
cena.render.resolution_x, cena.render.resolution_y = 512, 900
cena.render.film_transparent = True
cena.view_settings.view_transform = "Standard"

cam_d = bpy.data.cameras.new("cam")
cam_d.type = "ORTHO"
cam_d.ortho_scale = altura * 1.08
if rosto:
    centro = Vector((centro.x, centro.y, mx.z - 0.15 * altura / 1.82))
    cam_d.ortho_scale = 0.36 * altura / 1.82
    cena.render.resolution_x, cena.render.resolution_y = 600, 600
cam = bpy.data.objects.new("cam", cam_d)
cena.collection.objects.link(cam)
cena.camera = cam

import os
import tempfile

tmp = tempfile.mkdtemp()
quadros = []
# glTF importa com +Y para cima virado para Z; a frente do personagem fica olhando para -Y no Blender
for i, (nome, ang) in enumerate([("frente", 0), ("tres_quartos", 35), ("perfil", 90), ("costas", 180)]):
    a = math.radians(ang)
    d = 10
    cam.location = centro + Vector((d * math.sin(a), -d * math.cos(a), 0))
    cam.rotation_euler = (math.radians(90), 0, a)
    cena.render.filepath = os.path.join(tmp, f"{i}.png")
    bpy.ops.render.render(write_still=True)
    quadros.append(cena.render.filepath)

# junta as imagens
imgs = [bpy.data.images.load(q) for q in quadros]
w, h = imgs[0].size
final = bpy.data.images.new("final", w * len(imgs), h, alpha=True)
import array

px = array.array("f", [0.0]) * (w * len(imgs) * h * 4)
for k, im in enumerate(imgs):
    src = array.array("f", [0.0]) * (w * h * 4)
    im.pixels.foreach_get(src)
    for y in range(h):
        o = (y * w * len(imgs) + k * w) * 4
        px[o:o + w * 4] = src[y * w * 4:(y + 1) * w * 4]
final.pixels.foreach_set(px)
final.filepath_raw = saida
final.file_format = "PNG"
final.save()
print("PREVIA", saida, "altura", round(altura, 3))
