# Passo 0 — deixa a tela de trabalho: aba Layout com a vista 3D grande e um console Python embaixo
import bpy

ws = bpy.data.workspaces.get("Layout")
bpy.context.window.workspace = ws

def ajustar():
    tela = bpy.context.window.screen
    for area in tela.areas:
        if area.type in ('DOPESHEET_EDITOR', 'TIMELINE'):
            area.type = 'CONSOLE'
    return None  # roda uma vez só

# espera a troca de aba terminar antes de mexer nas áreas
bpy.app.timers.register(ajustar, first_interval=0.3)
print("Painel pronto: Layout + console embaixo")
