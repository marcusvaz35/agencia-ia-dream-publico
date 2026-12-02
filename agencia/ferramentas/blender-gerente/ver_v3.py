# Abre a v3 do gerente (modelo da folha) no Blender aberto, no lugar da tentativa feita do zero
import bpy

# esconde a tentativa modelada do zero (fica guardada na coleção "Gerente", desligada)
col = bpy.data.collections.get('Gerente')
if col:
    col.hide_viewport = True
for n in ('Ref_Frente', 'Ref_Lado'):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_set(True)

nova = bpy.data.collections.get('Gerente_v3') or bpy.data.collections.new('Gerente_v3')
if nova.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(nova)
for o in list(nova.objects):
    bpy.data.objects.remove(o, do_unlink=True)

antes = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath="/Volumes/HD 1TB/Agencia IA Dream/escritorio/modelos/3d-folhas/gerente-geral/gerente-geral.glb")
for o in set(bpy.data.objects) - antes:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    nova.objects.link(o)

for area in bpy.context.window.screen.areas:
    if area.type == 'VIEW_3D':
        sp = area.spaces.active
        sp.shading.type = 'MATERIAL'      # mostra a textura de verdade
        sp.shading.show_xray = False
        r3d = sp.region_3d
        r3d.view_perspective = 'PERSP'
        r3d.view_rotation = (0.8001, 0.5332, 0.1544, 0.2317)
        r3d.view_location = (0, 0, 1.55)
        r3d.view_distance = 1.1
print("v3 aberta: gire com o botão do meio do mouse, zoom com a rodinha")
