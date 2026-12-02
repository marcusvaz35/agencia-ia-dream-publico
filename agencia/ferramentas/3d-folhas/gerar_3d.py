"""Gera o modelo 3D de um personagem nos geradores GRÁTIS do Hugging Face (sem conta, sem cartão).

Uso:  ~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/gerar_3d.py <slug> <gerador> [semente] [etiqueta]
  (etiqueta: sufixo do arquivo, ex.: "-semfone" -> opcoes/hunyuan2mv-semfone-s1.glb)
  gerador: trellis2        -> microsoft/TRELLIS.2 (1 imagem: frente)            [melhor qualidade]
           trellis-multi   -> trellis-community/TRELLIS (frente + 3/4 + perfil + costas)
           hunyuan21       -> tencent/Hunyuan3D-2.1 (1 imagem, forma + textura)
           hunyuan2mv      -> tencent/Hunyuan3D-2mv (frente/esq./costas/dir., só forma)

Entradas: escritorio/modelos/3d-folhas/<slug>/entradas/*.png  (rode preparar_entradas.py antes)
Saída:    escritorio/modelos/3d-folhas/<slug>/opcoes/<gerador>-s<semente>.glb  (+ .log com o tempo)
Cota: os Spaces usam ZeroGPU; sem conta a cota diária de GPU é pequena. Se acabar, o erro diz quando libera.
"""
import shutil
import sys
import time
from pathlib import Path

from gradio_client import Client, handle_file

RAIZ = Path(__file__).resolve().parents[2]
slug, gerador = sys.argv[1], sys.argv[2]
semente = int(sys.argv[3]) if len(sys.argv) > 3 else 1
BASE = RAIZ / "escritorio" / "modelos" / "3d-folhas" / slug
ENT, OPC = BASE / "entradas", BASE / "opcoes"
OPC.mkdir(parents=True, exist_ok=True)
etiqueta = sys.argv[4] if len(sys.argv) > 4 else ""
saida = OPC / f"{gerador}{etiqueta}-s{semente}.glb"
t0 = time.time()


def log(msg):
    linha = f"[{time.time() - t0:6.1f}s] {msg}"
    print(linha, flush=True)
    with open(saida.with_suffix(".log"), "a") as f:
        f.write(linha + "\n")


def guardar(caminho):
    if isinstance(caminho, dict):  # alguns Spaces devolvem gr.update({"value": caminho})
        caminho = caminho.get("value") or caminho.get("path")
        if isinstance(caminho, dict):
            caminho = caminho.get("path")
    shutil.copy(caminho, saida)
    log(f"GLB salvo: {saida} ({saida.stat().st_size / 1e6:.1f} MB)")


if gerador == "trellis2":
    c = Client("microsoft/TRELLIS.2", verbose=False)
    c.predict(api_name="/start_session")
    img = c.predict(handle_file(str(ENT / "frente.png")), api_name="/preprocess_image")
    log(f"pré-processada: {img}")
    c.predict(image=handle_file(img if isinstance(img, str) else img["path"]), seed=semente, resolution="1024",
              api_name="/image_to_3d")
    log("forma + textura geradas; extraindo GLB")
    glb, _ = c.predict(decimation_target=150000, texture_size=2048, api_name="/extract_glb")
    guardar(glb)

elif gerador == "trellis-multi":
    c = Client("trellis-community/TRELLIS", verbose=False)
    c.predict(api_name="/start_session")
    nomes = ["frente", "tres_quartos", "perfil_direito", "costas"]
    galeria = [{"image": handle_file(str(ENT / f"{n}.png")), "caption": None} for n in nomes]
    prep = c.predict(images=galeria, api_name="/preprocess_images")
    log(f"pré-processadas: {len(prep)} vistas")
    galeria2 = [{"image": handle_file(p["image"] if isinstance(p["image"], str) else p["image"]["path"]), "caption": None}
                for p in prep]
    _, _, glb = c.predict(image=galeria2[0]["image"], multiimages=galeria2, seed=semente,
                          ss_guidance_strength=7.5, ss_sampling_steps=12, slat_guidance_strength=3.0,
                          slat_sampling_steps=12, multiimage_algo="multidiffusion", mesh_simplify=0.95,
                          texture_size=2048, api_name="/generate_and_extract_glb")
    guardar(glb)

elif gerador == "hunyuan21":
    c = Client("tencent/Hunyuan3D-2.1", verbose=False)
    r = c.predict(image=handle_file(str(ENT / "frente.png")), steps=30, guidance_scale=5.0, seed=semente,
                  octree_resolution=384, check_box_rembg=False, num_chunks=8000, randomize_seed=False,
                  api_name="/generation_all")
    log(f"resposta: {[type(x).__name__ for x in r]}")
    guardar(r[1])  # [0] = só forma, [1] = com textura
    shutil.copy(r[0], saida.with_name(saida.stem + "-forma.glb"))

elif gerador in ("hunyuan2mv", "hunyuan2mv-tex"):
    # 4 vistas para a FORMA; com "-tex" pinta a textura a partir da frente (Hunyuan3D-Paint), GPU de 90 s
    c = Client("tencent/Hunyuan3D-2mv", verbose=False)
    vistas = dict(mv_image_front=handle_file(str(ENT / "frente.png")),
                  mv_image_back=handle_file(str(ENT / "costas.png")),
                  # mesma ordem que deu o melhor resultado na v1 (o Hunyuan chama de "left" a vista espelhada)
                  mv_image_left=handle_file(str(ENT / "perfil_direito.png")),
                  mv_image_right=handle_file(str(ENT / "perfil_esquerdo.png")))
    api = "/generation_all" if gerador.endswith("-tex") else "/shape_generation"
    r = c.predict(caption=None, image=None, **vistas, steps=10, guidance_scale=5.0, seed=semente,
                  octree_resolution=384, check_box_rembg=False, num_chunks=8000, randomize_seed=False,
                  api_name=api)
    log(f"estatísticas: {r[-2]}")
    if api == "/generation_all":
        guardar(r[1])
        shutil.copy(r[0], saida.with_name(saida.stem + "-forma.glb"))
    else:
        guardar(r[0])
else:
    sys.exit("gerador desconhecido")

log("fim")
