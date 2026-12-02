"""MECHAS de cabelo estilo Pixar, por código (sem depender do borrão da projeção).

O mesmo desenho de mechas é usado em dois lugares, para o relevo e a pintura coincidirem:
  - blender_malha_textura.py: esculpe o topete (volume) e os sulcos entre as mechas na MALHA (só a região do cabelo);
  - cabelo.py: pinta cada pixel de cabelo da textura com cor base + sombra nas divisões + brilho por mecha.

Desenho: as mechas são "meridianos" em volta do eixo frente-trás da cabeça (cabelo puxado para cima e para trás);
na nuca elas viram verticais (caem para baixo). Cada mecha tem largura e ondulação próprias (aleatórias, mas fixas).
Coordenadas do Blender: X = esquerda do personagem, Y = costas, Z = cima. Configuração: acessorios.json -> "cabelo".
"""
import numpy as np

PADRAO = {
    "z_centro": 1.62,          # eixo das mechas (altura do centro da cabeça)
    "y_centro": 0.0,
    "largura_rad": 0.22,       # largura de uma mecha no alto (~3,3 cm: mechas grossas, estilo Pixar)
    "largura_lados_rad": 0.15, # laterais mais curtas/finas
    "z_min": 1.53,             # abaixo disso não há cabelo
    "nuca_z": 1.545,           # linha da nuca (atrás), sobe nas laterais
    "rosto_z": 1.745,          # frente: abaixo disso (e virado para a frente) é testa/rosto
    "testa_y": -0.085,
    "fone_concha": {"x_min": 0.122, "z": [1.522, 1.718], "y": [-0.118, 0.098]},
    "fone_arco": {"y": [-0.058, 0.058], "z_min": 1.64},
    "relevo_m": 0.0055,        # profundidade do sulco entre mechas
    "linha_cabelo": [1.735, 3.0, 0.08, 2.0],   # testa: z = a - b*x^2 até |x|=c; depois desce (costeleta) com inclinação d
    "topete_m": 0.011,         # volume extra do topete (frente-alto)
    "topete_y": -0.055, "topete_z": 1.80, "topete_sy": 0.055, "topete_sx": 0.075,
}


def cfg_cabelo(acc):
    c = dict(PADRAO)
    c.update(acc.get("cabelo", {}))
    c["com_fone"] = "fone" not in acc.get("remover", []) and acc.get("fone") is not None
    return c


def _hash(i):
    return (np.sin(i * 12.9898 + 78.233) * 43758.5453) % 1.0


def mascara_geo(P, N, c, borda_m=0.012, com_fone=None):
    """Peso 0..1 de 'é cabelo' só pela forma (sem cor): fora do rosto, do fone e do pescoço; borda suave.
    com_fone=False não exclui a área do fone (quem chama decide pela cor)."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    def suave(a, b, v):
        t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    w = suave(c["z_min"], c["z_min"] + borda_m, z)
    # rosto/testa: frente e abaixo da LINHA DO CABELO (arco na testa que desce até o fone nas costeletas)
    a_, b_, c_, d_ = c["linha_cabelo"]
    zl = np.where(ax < c_, a_ - b_ * ax ** 2, a_ - b_ * c_ ** 2 - d_ * (ax - c_))
    # linha do cabelo IRREGULAR: o meio de cada mecha desce um pouco mais que a divisão (sem corte reto de "capacete")
    perfil_, i_, _ = padrao(P, c)
    amp = c.get("linha_irregular_m", 0.007)
    zl = zl - amp * perfil_ ** 2 + 0.43 * amp * (_hash(i_ + 1.3) - 0.5)
    frente = suave(-0.1, -0.35, N[:, 1]) * suave(c["testa_y"] + 0.07, c["testa_y"] + 0.02, y)
    w *= 1 - frente * (1 - suave(zl - 0.004, zl + 0.009, z))
    # nuca: atrás e abaixo da linha da nuca (que sobe para os lados)
    nuca_z = c["nuca_z"] + 0.03 * np.clip(ax / 0.09, 0, 1) ** 2
    atras = suave(0.0, 0.05, y)
    w *= 1 - atras * (1 - suave(nuca_z - 0.006, nuca_z + 0.006, z))
    # fone: conchas e arco (o arco passa por cima do cabelo)
    fc, fa = c["fone_concha"], c["fone_arco"]
    concha = (suave(fc["x_min"] - 0.008, fc["x_min"], ax) * suave(fc["z"][0], fc["z"][0] + 0.008, z)
              * (1 - suave(fc["z"][1] - 0.008, fc["z"][1], z)) * suave(fc["y"][0], fc["y"][0] + 0.008, y)
              * (1 - suave(fc["y"][1] - 0.008, fc["y"][1], y)))
    arco = (suave(fa["y"][0] - 0.006, fa["y"][0] + 0.004, y) * (1 - suave(fa["y"][1] - 0.004, fa["y"][1] + 0.006, y))
            * suave(fa["z_min"], fa["z_min"] + 0.01, z))
    if com_fone is None:
        com_fone = c.get("com_fone", True)
    if com_fone:
        w *= (1 - concha) * (1 - arco)
    return np.clip(w, 0, 1)


def padrao(P, c):
    """Devolve (perfil 0..1 = 0 na divisão e 1 no meio da mecha, id da mecha, coordenada ao longo da mecha)."""
    x, y, z = P[:, 0], P[:, 1] - c["y_centro"], P[:, 2] - c["z_centro"]
    phi_m = np.arctan2(x, np.maximum(z, -0.05) + 0.06)   # meridianos em volta do eixo frente-trás (laterais)
    # no alto e nas costas: fileiras por x (retas para trás no alto e caindo na nuca, sem "redemoinho" atrás)
    phi_x = x / 0.155
    t_lado = np.clip((np.abs(phi_m) - 0.55) / 0.45, 0, 1)
    phi = phi_x * (1 - t_lado) + phi_m * t_lado
    largura = c["largura_rad"] + (c["largura_lados_rad"] - c["largura_rad"]) * t_lado
    # ondulação (mechas curvas, não retas) e variação de largura por região
    phi_o = phi + 0.05 * np.sin(7.0 * y + 1.3) + 0.025 * np.sin(17.0 * y + 2.1 * phi)
    u = phi_o / largura
    i = np.floor(u)
    jit = (_hash(i) - 0.5) * 0.35                        # cada mecha um pouco deslocada
    u2 = u + jit * np.clip(np.abs(np.sin(5 * y + i)), 0.2, 1)
    i2 = np.floor(u2)
    f = u2 - i2
    perfil = np.sin(np.pi * f)
    return perfil, i2, y


def relevo(P, N, c):
    """Deslocamento (m) ao longo da normal para cada vértice de cabelo: sulcos entre mechas + volume do topete."""
    w = mascara_geo(P, N, c)
    perfil, _, _ = padrao(P, c)
    sulco = c["relevo_m"] * (perfil ** 0.7 - 0.65)
    t = np.exp(-(((P[:, 1] - c["topete_y"]) / c["topete_sy"]) ** 2 + ((P[:, 0] - c.get("topete_x", 0.0)) / c["topete_sx"]) ** 2)) \
        * np.clip((P[:, 2] - (c["topete_z"] - 0.06)) / 0.05, 0, 1)
    return w * (sulco + c["topete_m"] * t)


def cor(P, N, c, cores):
    """Cor sRGB (0..1) de cada pixel de cabelo: base + sombra nas divisões + brilho por mecha."""
    perfil, i, ao_longo = padrao(P, c)
    sombra, base, meio, brilho = (np.array(cores[k], float) / 255 for k in ("sombra", "base", "meio", "brilho"))
    var = (_hash(i + 3.7) - 0.5) * 0.18                 # cada mecha com tom levemente diferente
    t = np.clip(perfil ** 0.55 + var, 0, 1)[:, None]
    col = sombra * (1 - t) + base * t
    # faixa de brilho no meio da mecha, mais forte onde a luz de cima bate e variando ao longo da mecha
    luz = np.clip(N @ np.array([0.25, -0.35, 0.9]) / 1.0, 0, 1)
    ao = 0.55 + 0.45 * np.sin(9.0 * ao_longo + 2.3 * i)
    b = (perfil ** 5 * (0.35 + 0.65 * luz) * ao)[:, None]
    col = col * (1 - b) + (meio * 0.4 + brilho * 0.6) * b
    return np.clip(col, 0, 1)
