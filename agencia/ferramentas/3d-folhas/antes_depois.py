"""Imagem ANTES x DEPOIS da cabeça: linha 1 = folha, linha 2 = 3D antes do refino, linha 3 = 3D agora.
Uso: ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/antes_depois.py <slug> [prefixo-antes]
Lê escritorio/comparacao/3d-<slug>-antes-refino-cabeca-comparacao.png (linha de baixo = 3D antes) e os prints atuais."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1]
C = RAIZ / "escritorio" / "comparacao"
antes = Image.open(C / f"3d-{slug}-antes-refino-cabeca-comparacao.png").convert("RGB")
agora = Image.open(C / f"3d-{slug}-cabeca-comparacao.png").convert("RGB")
W = max(antes.width, agora.width)
h1 = antes.height // 2
o = Image.new("RGB", (W, agora.height + h1 + 10), (43, 45, 49))
o.paste(agora.crop((0, 0, agora.width, agora.height // 2)), (0, 0))            # folha
o.paste(antes.crop((0, h1, antes.width, antes.height)), (0, agora.height // 2))  # 3D antes
o.paste(agora.crop((0, agora.height // 2, agora.width, agora.height)), (0, agora.height // 2 + h1 + 10))
d = ImageDraw.Draw(o)
d.rectangle((10, agora.height // 2 + 4, 260, agora.height // 2 + 22), fill=(43, 45, 49))
d.text((14, agora.height // 2 + 6), "3D ANTES do refino", fill=(200, 120, 120))
d.rectangle((10, agora.height // 2 + h1 + 14, 260, agora.height // 2 + h1 + 32), fill=(43, 45, 49))
d.text((14, agora.height // 2 + h1 + 16), "3D DEPOIS do refino", fill=(242, 182, 48))
o.save(C / f"3d-{slug}-antes-depois-cabeca.png")
print((C / f"3d-{slug}-antes-depois-cabeca.png").name, o.size)
