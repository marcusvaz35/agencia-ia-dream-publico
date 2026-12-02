"""Prepara as entradas do gerador 3D a partir dos recortes da folha do personagem.

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/preparar_entradas.py gerente-geral

Lê  escritorio/personagens/<slug>/{frente,tres_quartos,perfil,costas,tres_quartos_costas}.png
Gera escritorio/modelos/3d-folhas/<slug>/entradas/*.png  (1024x1024, fundo transparente, personagem
centralizado, ampliado com Lanczos + nitidez leve). Também cria a vista do outro lado (perfil espelhado).
Tudo local e grátis (Pillow).
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1] if len(sys.argv) > 1 else "gerente-geral"
ORIG = RAIZ / "escritorio" / "personagens" / slug
DEST = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug / "entradas"
DEST.mkdir(parents=True, exist_ok=True)

LADO = 1024          # tamanho final (quadrado)
OCUPA = 0.90         # o corpo ocupa 90% da altura


def preparar(nome, espelhar=False, saida=None):
    im = Image.open(ORIG / f"{nome}.png").convert("RGBA")
    im = im.crop(im.split()[-1].getbbox())
    if espelhar:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    k = (LADO * OCUPA) / im.height
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    # nitidez leve só nas cores (o alfa fica liso)
    r, g, b, a = im.split()
    rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    im = Image.merge("RGBA", (*rgb.split(), a))
    tela = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0))
    tela.paste(im, ((LADO - im.width) // 2, (LADO - im.height) // 2), im)
    destino = DEST / f"{saida or nome}.png"
    tela.save(destino)
    # versão com fundo branco (alguns geradores preferem RGB)
    branco = Image.new("RGB", (LADO, LADO), (255, 255, 255))
    branco.paste(tela, (0, 0), tela)
    branco.save(DEST / f"{saida or nome}_branco.png")
    print("ok", destino.name, im.size)


preparar("frente")
preparar("tres_quartos")
# Na folha o perfil olha para a esquerda da imagem: vemos o lado ESQUERDO dele (o relógio no pulso esquerdo aparece).
# O lado direito não existe na folha: usamos o espelho (o relógio "aparece" no pulso errado, detalhe pequeno).
preparar("perfil", saida="perfil_esquerdo")
preparar("perfil", espelhar=True, saida="perfil_direito")
preparar("costas")
preparar("tres_quartos_costas")
