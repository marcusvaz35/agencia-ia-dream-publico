# Passo 2 — forma da cabeça (crânio + rosto) e pescoço, pelas medidas da folha (frente e lado)
# O personagem olha para -Y. Medidas em metros. Sem fone de ouvido (decisão do CEO).
import bpy

pele = material('Pele', '#d99a6c', 0.55)

# z, meia-largura, frente(-Y), trás(+Y)
CABECA = [
    (1.494, 0.020, -0.100, -0.075),   # ponta do queixo
    (1.502, 0.050, -0.118, -0.040),
    (1.515, 0.075, -0.124,  0.000),   # mandíbula
    (1.532, 0.093, -0.127,  0.040),
    (1.552, 0.104, -0.130,  0.075),   # boca / bochecha
    (1.575, 0.110, -0.130,  0.105),   # base do nariz
    (1.600, 0.113, -0.127,  0.132),
    (1.628, 0.115, -0.124,  0.152),   # olhos
    (1.658, 0.115, -0.121,  0.163),   # sobrancelha
    (1.690, 0.110, -0.114,  0.165),
    (1.718, 0.099, -0.102,  0.152),
    (1.742, 0.080, -0.083,  0.128),
    (1.760, 0.054, -0.055,  0.092),
    (1.770, 0.024, -0.024,  0.050),   # topo do crânio (o cabelo vem por cima)
]
cab = objeto('Cabeca', loft(CABECA, segmentos=24, expoente=2.2), mat=pele, subsurf=2)

PESCOCO = [
    (1.380, 0.068, -0.060, 0.070),
    (1.420, 0.062, -0.055, 0.066),
    (1.470, 0.060, -0.050, 0.064),
    (1.530, 0.060, -0.040, 0.070),
]
objeto('Pescoco', loft(PESCOCO, segmentos=16, fechar_baixo=False, fechar_cima=False), mat=pele, subsurf=2)

vista('lado', alvo=(0, 0, 1.6), dist=0.9)
print("Passo 2 ok: cabeça e pescoço")
