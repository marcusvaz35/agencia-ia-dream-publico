#!/usr/bin/env python3
"""React do Edu em tela dividida: processo do CEO de 28/11/2026.

O vídeo final tem 3 partes:
  1. o GANCHO do Edu, já em tela dividida: o 1º quadro do minerado fica congelado em cima e o Edu fala embaixo
     (correção do CEO, 28/11/2026). É uma das frases de 1-ganchos-edu.mp4, escolhida pelo contexto do minerado;
  2. a TELA DIVIDIDA: o minerado em cima (1080x960) e a reação do Edu embaixo (2-reacao-edu.mp4);
     o áudio é só o do minerado;
  3. o CTA do Edu em tela cheia (3-cta-edu.mp4).

A base fica em clientes/eduardo-schroeder/react-tela-dividida/base/. Lá estão o ganchos.json (os 63 ganchos com
os tempos) e o LEIA-ME com o processo completo.

Uso (no Python da skill editor-video, que tem o numpy, o PIL e o corte pela onda):
  uv run --directory ~/.claude/skills/editor-video python "<agencia>/ferramentas/react-edu/montar.py" <plano.json>

Campos do plano.json:
  minerado: caminho do vídeo minerado
  faixas: [[a,b], ...]       trechos do minerado; os respiros saem pela onda
  gancho: "G43"              id do gancho em ganchos.json
  topo: como o minerado entra na metade de cima
    {"modo": "cheio", "y0": 480}
        recorte de 1080x960 começando em y0
    {"modo": "encaixe", "ya": 260, "yb": 1330}
        a faixa ya..yb do minerado inteira na metade de cima; as laterais ficam com o próprio vídeo desfocado
    {"modo": "inteiro"}
        o quadro 9:16 inteiro (540x960) com o fundo desfocado; usar quando o minerado já é tela dividida,
        para aparecerem TODAS as imagens dele
  gancho_y: 360              y do recorte 1080x960 do vídeo de ganchos na metade de baixo
  topo.margem_topo: 0        (encaixe/inteiro) desce o minerado N px e o encolhe para 960-N de altura; usar ~200 quando
                             o título ou as frases do minerado ficam no alto (sob a barra do Instagram)
  reacao_ini: 0              segundo da reação em que começa
  reacao_y: 940              y do topo do recorte da reação (a faixa preta do topo dela vai até y=732)
  reacao_zoom: 1.15          aproximação da reação, para casar o tamanho do Edu com o do gancho
  minerado_sem_legenda: []   regra do CEO (29/11/2026): o gancho e o CTA do Edu SEMPRE levam legenda (1 palavra por vez).
                             No minerado, a legenda só entra onde ele NÃO tem legenda queimada: [] se ele tem legenda
                             no vídeo todo, "todo" se não tem nenhuma, ou [[a,b], ...] (segundos do minerado original)
  borrar: [{"x":,"y":,"w":,"h":}]  regiões com @ ou marca do criador a desfocar (pixels do minerado original)
  headline: {"texto": "...", "ate": "inicio"|"split"|segundos, "de_minerado": s opcional}   headline no estilo do modelo do CapCut (faixas brancas,
                             texto preto caixa alta, selo verde de aspas), centrada na emenda; padrão: do gancho até
                             4 s da tela dividida. Ref.: base/ref-headline-capcut.jpg
  leg_y_gancho: 1010 · leg_y_minerado: 870 · leg_y_cta: 1230   centro vertical da legenda em cada parte
  saida: caminho do .mp4 final
  tmp: pasta temporária (de preferência no disco interno)
Os originais nunca são alterados.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AG = Path(__file__).resolve().parents[2]
BASE = AG / "clientes/eduardo-schroeder/react-tela-dividida/base"
W, H, HALF = 1080, 1920, 960
XF = 0.5

_spec = importlib.util.spec_from_file_location("td1600", AG / "ferramentas/tela-dividida-1600.py")
td = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(td)
run, probe, pedacos = td.run, td.probe, td.pedacos

ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


def corte(src: Path, pcs, vf: str, saida: Path):
    """Junta os pedaços (vídeo + áudio) com micro-fade no áudio e aplica o vf no vídeo."""
    fc = []
    for i, (a, b) in enumerate(pcs):
        fa = min(0.008, (b - a) / 4)
        fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d={fa},afade=t=out:st={b - a - fa:.4f}:d={fa}[a{i}]")
    n = len(pcs)
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    fc.append(f"[cv]{vf}[vout]")
    g = saida.with_suffix(".graph")
    g.write_text(";\n".join(fc))
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex_script", str(g), "-map", "[vout]", "-map", "[ca]",
         *ENC, "-c:a", "pcm_s16le", "-ar", "48000", str(saida)])


def normaliza(src: Path, saida: Path, alvo=-14.0):
    """loudnorm em 2 passadas (linear) de um trecho."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(src), "-vn", "-af",
                        f"loudnorm=I={alvo}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={alvo}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:"
          "linear=true,aresample=48000")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-c:v", "copy", "-af", af, "-c:a", "pcm_s16le", "-ar", "48000", str(saida)])


CTA_TEXTO = "Deixe seu comentário e segue se você gosta desse tipo de conteúdo."
FONTE_LEG = "/System/Library/Fonts/Avenir Next.ttc"   # índice 0 = Bold (mesma legenda do vídeo do carro do Eduardo)
LEG_TAM = 76
MODELO = Path.home() / "Library/Application Support/legendas/models/ggml-large-v3-turbo-q5_0.bin"


def palavras(midia: Path, tmp: Path, nome: str) -> list[tuple[float, float, str]]:
    """Palavras com tempo (whisper-cli local, uma palavra por segmento)."""
    wav = tmp / f"{nome}.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(midia), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
    subprocess.run(["whisper-cli", "-m", str(MODELO), "-l", "pt", "-ml", "1", "-sow", "-osrt", "-of", str(tmp / nome),
                    "-f", str(wav)], capture_output=True)

    def s(t):
        h, m, r = t.split(":"); sec, ms = r.split(",")
        return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
    out, linhas = [], (tmp / f"{nome}.srt").read_text(encoding="utf-8").split("\n")
    for i, ln in enumerate(linhas):   # o whisper deixa blocos sem texto; ler linha a linha pela seta do tempo
        if " --> " not in ln:
            continue
        a, b = ln.split(" --> ")
        txt = linhas[i + 1].strip() if i + 1 < len(linhas) else ""
        if txt and " --> " not in txt and not txt.isdigit():
            out.append((s(a.strip()), s(b.strip()), txt))
    return out


def alinhar(ws, texto: str):
    """Quando o texto certo é conhecido (gancho, CTA) e o número de palavras bate, usa a grafia certa."""
    alvo = texto.split()
    return [(a, b, t) for (a, b, _), t in zip(ws, alvo)] if len(ws) == len(alvo) else ws


def legenda_lista(ws, pasta: Path) -> Path:
    """Uma palavra por vez, branca em negrito com sombra suave. Gera os PNGs e a lista do concat do ffmpeg."""
    pasta.mkdir(parents=True, exist_ok=True)
    f = ImageFont.truetype(FONTE_LEG, LEG_TAM, index=0)
    vazio = pasta / "vazio.png"
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(vazio)
    linhas, t = [], 0.0
    for i, (a, b, p, y) in enumerate(ws):
        p = p.strip().strip(".,;:!\"'“”")
        if not p:
            continue
        fim = min(ws[i + 1][0], b + 0.35) if i + 1 < len(ws) else b + 0.35
        if a > t:
            linhas.append((vazio, a - t))
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        x, yy = (W - f.getlength(p)) / 2, y - LEG_TAM * 0.6
        sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).text((x + 2, yy + 3), p, font=f, fill=(0, 0, 0, 210))
        img = Image.alpha_composite(img, sombra.filter(ImageFilter.GaussianBlur(4)))
        ImageDraw.Draw(img).text((x, yy), p, font=f, fill="white")
        arq = pasta / f"p{i:04d}.png"
        img.save(arq)
        linhas.append((arq, max(0.04, fim - max(a, t))))
        t = fim
    linhas.append((vazio, 1.0))
    lista = pasta / "lista.txt"
    lista.write_text("".join(f"file '{p}'\nduration {d:.3f}\n" for p, d in linhas) + f"file '{vazio}'\n")
    return lista


def borrar_vf(regs) -> str:
    """Desfoca @ e marcas gravadas na imagem do minerado (regra do CEO: sem @ do criador na tela).
    regs = [{"x":, "y":, "w":, "h":}] em pixels do minerado ORIGINAL; vale para o vídeo todo."""
    out = ""
    for k, r in enumerate(regs):
        x, y, w, h = (int(r[c]) for c in ("x", "y", "w", "h"))
        out += (f"split=2[bo{k}][bc{k}];[bc{k}]crop={w}:{h}:{x}:{y},boxblur=lr=18:lp=2:cr=12:cp=2[bk{k}];"
                f"[bo{k}][bk{k}]overlay={x}:{y}[bz{k}];[bz{k}]")
    return out


FONTE_HL = Path.home() / ".claude/skills/editor-video/assets/fonts/montserrat/Montserrat-Variable.ttf"
VERDE_HL = (92, 200, 160, 255)


def headline_png(hl: dict, saida: Path):
    """Headline no estilo do modelo do CapCut que o CEO mandou (base/ref-headline-capcut.jpg): cada linha numa faixa
    branca justa, texto preto em caixa alta (Montserrat ExtraBold), entre aspas, com o selo verde de aspas em cima.
    hl = {"texto": "...", "linhas": [opcional], "y_meio": 960 (centro das faixas; padrão: a emenda), "tam": opcional}."""
    S = 3
    linhas = hl.get("linhas")
    texto = ('"' + hl["texto"].strip().strip('"“”') + '"').upper() if not linhas else None
    larg_max = 840                                   # x 110–950: fora dos botões do Instagram
    for tam in ([hl["tam"]] if hl.get("tam") else range(80, 48, -2)):
        f = ImageFont.truetype(str(FONTE_HL), tam)
        f.set_variation_by_axes([800])
        padx = round(tam * 0.24)
        ls = [l.upper() for l in linhas] if linhas else quebrar_hl(texto, f, larg_max - 2 * padx)
        if linhas:
            ls[0], ls[-1] = '"' + ls[0].lstrip('"'), ls[-1].rstrip('"') + '"'
        if max(f.getlength(l) for l in ls) + 2 * padx <= larg_max and len(ls) <= hl.get("max_linhas", 3):
            break
    alt_faixa, gap = round(tam * 1.2), round(tam * 0.1)
    bloco = len(ls) * alt_faixa + (len(ls) - 1) * gap
    y0 = round(hl.get("y_meio", HALF) - bloco / 2)
    x0 = 110
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fS = ImageFont.truetype(str(FONTE_HL), tam * S)
    fS.set_variation_by_axes([800])
    # selo verde de aspas, acima da 1ª faixa
    selo = round(tam * 1.3)
    sy = y0 - round(tam * 0.3) - selo
    if hl.get("selo", True):   # "selo": false quando o selo tapar a legenda do próprio minerado (ex.: react 08)
        d.rounded_rectangle([(x0 + 18) * S, sy * S, (x0 + 18 + selo) * S, (sy + selo) * S],
                            radius=round(tam * 0.22) * S, fill=VERDE_HL)
        # aspas CENTRADAS no quadrado verde pela tinta real do glifo (correção do CEO, 29/11/2026: "as aspas estão
        # fora do quadrado verde"); a altura da tinta fica ~46% do quadrado
        fq = ImageFont.truetype(str(FONTE_HL), round(tam * 1.9) * S)
        fq.set_variation_by_axes([900])
        l, t, r, b = d.textbbox((0, 0), "“", font=fq, anchor="lt")
        esc = (selo * S * 0.62) / max(1, r - l)   # largura da tinta ~62% do quadrado (aspas grandes, como na ref.)
        fq = ImageFont.truetype(str(FONTE_HL), max(8, round(tam * 1.9 * S * esc)))
        fq.set_variation_by_axes([900])
        l, t, r, b = d.textbbox((0, 0), "“", font=fq, anchor="lt")
        cx, cy = (x0 + 18 + selo / 2) * S, (sy + selo / 2) * S
        d.text((cx - (l + r) / 2, cy - (t + b) / 2 + selo * S * 0.04), "“", font=fq, fill=(255, 255, 255, 255),
               anchor="lt")
    y = y0
    for l in ls:
        w = fS.getlength(l) / S
        d.rectangle([x0 * S, y * S, (x0 + w + 2 * padx) * S, (y + alt_faixa) * S], fill=(255, 255, 255, 255))
        d.text(((x0 + padx) * S, (y + alt_faixa / 2) * S), l, font=fS, fill=(0, 0, 0, 255), anchor="lm")
        y += alt_faixa + gap
    img.resize((W, H), Image.LANCZOS).save(saida)
    return {"tam": tam, "linhas": ls, "topo": sy, "base": y0 + bloco, "y0": y0, "selo": selo}


def quebrar_hl(texto, fonte, largura):
    linhas, atual = [], ""
    for p in texto.split():
        t = (atual + " " + p).strip()
        if fonte.getlength(t) <= largura:
            atual = t
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def topo_vf(topo: dict, info: dict) -> str:
    """Filtro que leva o minerado (já cortado, em [cv]) para 1080x960."""
    modo = topo.get("modo", "cheio")
    fundo = (f"scale={W}:{HALF}:force_original_aspect_ratio=increase,crop={W}:{HALF},"
             "boxblur=lr=28:lp=2:cr=20:cp=2,eq=brightness=-0.10:saturation=0.85")
    if modo == "cheio":
        y0 = max(0, min(topo.get("y0", 0), info["h"] - HALF))
        return f"fps=30,scale={W}:-2,crop={W}:{HALF}:0:{y0},setsar=1"
    # margem_topo (29/11/2026): texto do minerado colado no alto ficava sob a barra do Instagram (y < ~200 no
    # quadro final). Com margem, o minerado encolhe para HALF-margem de altura e desce; o fundo desfocado completa.
    mt = int(topo.get("margem_topo", 0))
    alt = HALF - mt
    if modo == "encaixe":
        ya, yb = topo["ya"], topo["yb"]
        frente = f"crop={W}:{yb - ya}:0:{ya},scale=-2:{alt}:flags=lanczos"
    else:  # inteiro
        frente = f"scale=-2:{alt}:flags=lanczos"
    return (f"fps=30,scale={W}:-2,split[f0][b0];[b0]{fundo}[bg];[f0]{frente}[fg];"
            f"[bg][fg]overlay=(W-w)/2:{mt},setsar=1")


def main():
    plano = json.loads(Path(sys.argv[1]).read_text())
    tmp = Path(plano["tmp"]); tmp.mkdir(parents=True, exist_ok=True)
    gj = json.loads((BASE / "ganchos.json").read_text())
    gan = next(g for g in gj["ganchos"] if g["id"] == plano["gancho"])
    fs = f"fps=30,scale={W}:{H}:flags=lanczos,setsar=1"

    # 2a. minerado já no formato da metade de cima (é feito antes, porque o gancho usa o 1º quadro dele)
    msrc = Path(plano["minerado"])
    info = probe(msrc)
    mp = pedacos(msrc, plano["faixas"])
    dur = sum(b - a for a, b in mp)
    corte(msrc, mp, borrar_vf(plano.get("borrar", [])) + topo_vf(plano.get("topo", {}), info), tmp / "2a-topo.mov")

    # 1. gancho do Edu JÁ em tela dividida (correção do CEO, 28/11/2026): o 1º quadro do minerado fica congelado
    #    em cima enquanto o Edu fala o gancho embaixo. As pontas do gancho são apertadas pela onda.
    gsrc = BASE / "1-ganchos-edu.mp4"
    gp = pedacos(gsrc, [[max(0, gan["ini"] - 0.25), gan["fim"] + plano.get("gancho_cauda", 0.3)]])  # 0.15 se sobrar respiro na emenda
    corte(gsrc, gp, fs, tmp / "1a-gancho-cheio.mov")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "2a-topo.mov"), "-frames:v", "1", str(tmp / "1b-congelado.png")])
    gy = plano.get("gancho_y", 360)
    gdur = probe(tmp / "1a-gancho-cheio.mov")["dur"]
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "1a-gancho-cheio.mov"), "-loop", "1", "-framerate", "30",
         "-i", str(tmp / "1b-congelado.png"), "-filter_complex",
         f"[1:v]scale={W}:{HALF},setsar=1,format=yuv420p[t];[0:v]crop={W}:{HALF}:0:{gy},setsar=1,format=yuv420p[b];"
         "[t][b]vstack[v]", "-map", "[v]", "-map", "0:a", "-t", f"{gdur:.3f}", *ENC,
         "-c:a", "pcm_s16le", "-ar", "48000", str(tmp / "1-gancho.mov")])

    # 2. tela dividida: minerado em cima e reação do Edu embaixo
    rsrc = BASE / "2-reacao-edu.mp4"
    rdur = probe(rsrc)["dur"] - 0.1
    ini, ry = plano.get("reacao_ini", 0.0), plano.get("reacao_y", 940)
    # aproximação da reação: o Edu do vídeo de ganchos está mais perto da câmera; 1,15 deixa a troca gancho→reação
    # sem salto grande de tamanho (1,3 aperta demais os planos fechados da reação)
    rz = plano.get("reacao_zoom", 1.15)
    rw, rh = round(W / rz / 2) * 2, round(HALF / rz / 2) * 2
    rcrop = f"crop={rw}:{rh}:{(W - rw) // 2}:{ry},scale={W}:{HALF}:flags=lanczos"
    partes, t, pos = [], 0.0, ini
    while t < dur + 0.2:
        ln = min(rdur - pos, dur + 0.2 - t + (XF if partes else 0))
        partes.append((pos, pos + ln)); t += ln - (XF if len(partes) > 1 else 0); pos = 0.0
    fc = [f"[1:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,{rcrop},setsar=1,format=yuv420p[r{j}]"
          for j, (a, b) in enumerate(partes)]
    if len(partes) == 1:
        fc.append("[r0]null[rx]")
    else:
        prev, acc = "r0", partes[0][1] - partes[0][0]
        for j in range(1, len(partes)):
            o = "rx" if j == len(partes) - 1 else f"rr{j}"
            fc.append(f"[{prev}][r{j}]xfade=transition=fade:duration={XF}:offset={acc - XF:.3f}[{o}]")
            acc += partes[j][1] - partes[j][0] - XF; prev = o
    fc.append(f"[rx]trim=0:{dur:.3f},setpts=PTS-STARTPTS[bot]")
    fc.append("[0:v]format=yuv420p[top];[top][bot]vstack[vout]")
    g = tmp / "2-split.graph"; g.write_text(";\n".join(fc))
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "2a-topo.mov"), "-i", str(rsrc), "-filter_complex_script", str(g),
         "-map", "[vout]", "-map", "0:a", "-t", f"{dur:.3f}", *ENC, "-c:a", "pcm_s16le", "-ar", "48000", str(tmp / "2-split.mov")])

    # 3. CTA do Edu (tela cheia)
    csrc = BASE / "3-cta-edu.mp4"
    cp = pedacos(csrc, [[0.0, probe(csrc)["dur"]]])
    corte(csrc, cp, fs, tmp / "3-cta.mov")

    # volume de cada parte a -14 LUFS, depois junta tudo e confere o total
    for n in ("1-gancho", "2-split", "3-cta"):
        normaliza(tmp / f"{n}.mov", tmp / f"{n}-n.mov")
    d1, d2 = probe(tmp / "1-gancho-n.mov")["dur"], probe(tmp / "2-split-n.mov")["dur"]

    # legenda (regra do CEO, 29/11/2026): o gancho e o CTA do Edu sempre levam legenda. No minerado, só onde ELE
    # não tem legenda queimada ("minerado_sem_legenda": "todo" ou [[a,b], ...] em tempo do minerado original).
    ws = []
    hl = plano.get("headline")
    # com headline na emenda, a legenda do gancho fica na altura do selo verde, à direita dele (ou logo acima da 1ª
    # faixa, sem selo): perto da headline e longe do rosto do quadro congelado (a 560 ela caía no rosto do minerado)
    leg_g = 1010
    if hl:
        info_hl = headline_png(hl, tmp / "headline.png")
        leg_g = (info_hl["topo"] + info_hl["selo"] // 2) if hl.get("selo", True) else (info_hl["y0"] - 55)
        if hl.get("de_minerado") is not None:   # headline só entra depois do gancho: a legenda fica no lugar de sempre
            leg_g = 1010
    for a, b, p in alinhar(palavras(tmp / "1a-gancho-cheio.mov", tmp, "w-gancho"), gan["texto"]):
        ws.append((a, b, p, plano.get("leg_y_gancho", leg_g)))
    sem = plano.get("minerado_sem_legenda", [])
    if sem:
        sem = [[0, info["dur"]]] if sem == "todo" else sem
        for a, b, p in palavras(msrc, tmp, "w-minerado"):
            if not any(x <= a < y for x, y in sem):
                continue
            acc = 0.0
            for pa, pb in mp:
                if pa <= a < pb:
                    ws.append((d1 + acc + a - pa, d1 + acc + min(b, pb) - pa, p, plano.get("leg_y_minerado", 870)))
                    break
                acc += pb - pa
    for a, b, p in alinhar(palavras(tmp / "3-cta.mov", tmp, "w-cta"), CTA_TEXTO):
        ws.append((d1 + d2 + a, d1 + d2 + b, p, plano.get("leg_y_cta", 1230)))
    lista = legenda_lista(sorted(ws), tmp / "legenda")

    fc = ("[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a];[3:v]fps=30,format=rgba[leg];"
          "[v][leg]overlay=0:0:format=auto:eof_action=pass,format=yuv420p[vl]")
    extra = []
    if hl:
        # headline no estilo do modelo do CapCut (CEO, 29/11/2026): do começo até o fim da tela dividida (o CTA fica limpo)
        # (headline.png já foi desenhada acima, junto com a posição da legenda do gancho)
        # padrão: gancho + 4 s da tela dividida (depois a headline sai para não cobrir a legenda do próprio minerado);
        # "ate": "split" deixa até o fim da tela dividida, ou um número de segundos do vídeo final
        # "de_minerado": N (s do minerado) = o minerado ABRE com título próprio na emenda; a headline só entra quando
        # esse título sai (d1 + N), para não tampar pela metade. Sem isso, começa junto com o gancho.
        ini = d1 + float(hl["de_minerado"]) if hl.get("de_minerado") is not None else 0.0
        ate = hl.get("ate", "inicio")
        fim = (max(d1, ini) + 4.0) if ate == "inicio" else (d1 + d2 if ate == "split" else float(ate))
        fc = fc.replace(",format=yuv420p[vl]", "[vl0]") + (
            f";[4:v]format=rgba[hl];[vl0][hl]overlay=0:0:format=auto:shortest=1:"
            f"enable='between(t,{ini:.3f},{fim:.3f})',format=yuv420p[vl]")
        d3 = probe(tmp / "3-cta-n.mov")["dur"]
        extra = ["-loop", "1", "-framerate", "30", "-t", f"{d1 + d2 + d3:.3f}", "-i", str(tmp / "headline.png")]
    junto = tmp / "junto.mov"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "1-gancho-n.mov"), "-i", str(tmp / "2-split-n.mov"),
         "-i", str(tmp / "3-cta-n.mov"), "-f", "concat", "-safe", "0", "-i", str(lista), *extra, "-filter_complex", fc,
         "-map", "[vl]", "-map", "[a]", *ENC, "-c:a", "pcm_s16le", "-ar", "48000", str(junto)])
    out = Path(plano["saida"]); out.parent.mkdir(parents=True, exist_ok=True)
    normaliza(junto, tmp / "final.mov")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "final.mov"), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", str(out)])
    rel = {"saida": str(out), "gancho": gan, "gancho_pedacos": gp, "minerado_pedacos": mp, "split_dur": round(dur, 2),
           "reacao_partes": partes, "cta_pedacos": cp, "dur_total": round(probe(out)["dur"], 2)}
    (out.parent / "_CLAUDE").mkdir(exist_ok=True)
    (out.parent / "_CLAUDE" / "montagem.json").write_text(json.dumps(rel, indent=1, ensure_ascii=False))
    print(json.dumps({k: rel[k] for k in ("saida", "split_dur", "dur_total")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
