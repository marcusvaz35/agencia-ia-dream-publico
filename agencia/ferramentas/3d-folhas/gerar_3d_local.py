"""Gera a FORMA 3D de um personagem no PRÓPRIO Mac (sem Hugging Face online, sem cota, sem token).
Mesmo modelo do 1º personagem (Hunyuan3D-2mv, 4 vistas), rodando no chip da Apple (MPS).

Uso:  ~/.venvs/hunyuan3d/bin/python -I ferramentas/3d-folhas/gerar_3d_local.py <slug> [semente] [passos] [octree]
Entradas: escritorio/modelos/3d-folhas/<slug>/entradas/{frente,costas,perfil_direito,perfil_esquerdo}.png
Saída:    escritorio/modelos/3d-folhas/<slug>/opcoes/local2mv-s<semente>.glb (+ .log com o tempo)
Código oficial (Tencent) e pesos ficam no HD externo: /Volumes/HD 1TB/AI-models/hunyuan3d/
"""
import sys
import time
from pathlib import Path

CODIGO = "/Volumes/HD 1TB/AI-models/hunyuan3d/codigo"
PESOS = "/Volumes/HD 1TB/AI-models/hunyuan3d/pesos/Hunyuan3D-2mv"
sys.path.insert(0, CODIGO)

import torch  # noqa: E402
from PIL import Image  # noqa: E402
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
slug = sys.argv[1]
semente = int(sys.argv[2]) if len(sys.argv) > 2 else 1
passos = int(sys.argv[3]) if len(sys.argv) > 3 else 30
octree = int(sys.argv[4]) if len(sys.argv) > 4 else 384
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
ENT, OPC = BASE / "entradas", BASE / "opcoes"
OPC.mkdir(parents=True, exist_ok=True)
saida = OPC / f"local2mv-s{semente}.glb"
t0 = time.time()


def log(msg):
    linha = f"[{time.time() - t0:7.1f}s] {msg}"
    print(linha, flush=True)
    with open(saida.with_suffix(".log"), "a") as f:
        f.write(linha + "\n")


dispositivo = "mps" if torch.backends.mps.is_available() else "cpu"
log(f"{slug}: semente {semente}, {passos} passos, octree {octree}, dispositivo {dispositivo}")

# mesma ordem de vistas que deu o melhor resultado no gerente (o Hunyuan chama de "left" a vista espelhada)
vistas = {
    "front": ENT / "frente.png",
    "back": ENT / "costas.png",
    "left": ENT / "perfil_direito.png",
    "right": ENT / "perfil_esquerdo.png",
}
imagens = {k: Image.open(v).convert("RGBA") for k, v in vistas.items() if v.exists()}
log(f"vistas: {', '.join(imagens)}")

pipe = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
    PESOS, subfolder="hunyuan3d-dit-v2-mv", variant="fp16", use_safetensors=True,
    device=dispositivo, dtype=torch.float16,
)
log("modelo carregado")

malha = pipe(
    image=imagens,
    num_inference_steps=passos,
    guidance_scale=5.0,
    octree_resolution=octree,
    num_chunks=8000,
    generator=torch.Generator(device="cpu").manual_seed(semente),
    output_type="trimesh",
)[0]
log(f"forma pronta: {len(malha.vertices)} vértices, {len(malha.faces)} faces")
malha.export(str(saida))
log(f"salvo: {saida}")
