#!/usr/bin/env python3
"""Molde "estilo r07qxo": acabamento de corte de palestra no estilo da referência medida em
conhecimento/referencias-video/palestras/r07qxo-download8-estilo.md.

Entra: um corte limpo vertical (1080x1920, 30 qps, só voz a -14 LUFS), o tempo de cada palavra e a
lista de destaques. Sai: o vídeo final com cor de cinema escura, texto branco palavra por palavra perto
da pessoa (pequeno, médio e GRANDE nos destaques), riscos de luz nas viradas, pisca preto numa pergunta,
plateia em preto e branco (quando a fonte tem), cartão opcional e um destaque atrás da pessoa.
SEM efeito sonoro e SEM trilha: o áudio do corte é copiado intacto.

Uso (sempre pelo Python da skill editor-video, que tem numpy/opencv/pillow):
  uv run --directory ~/.claude/skills/editor-video python \
    "/Volumes/HD 1TB/Agencia IA Dream/ferramentas/estilo-r07qxo/aplicar.py" \
    --corte CORTE.mp4 --palavras palavras.json --ganchos ganchos.md --saida FINAL.mp4

Opções principais (todas opcionais além das três de cima):
  --destaques "real, invisível, os exames"   lista direta (soma com a do ganchos.md)
  --plateia "12.3-14.1, 30-31.5"             trechos DO CORTE que já mostram plateia -> preto e branco
  --insercoes insercoes.json                  planos de plateia tirados da fonte (ver LEIA-ME.md)
  --cartao "8.2-10.4"                         cartão de anéis com a frase dita nesse trecho (no máximo 1)
  --atras auto|off|<palavra>                  um destaque atrás da pessoa (recorte local, ~25 s por 1,5 s)
  --pisca auto|off|<s>                        pisca preto na primeira pergunta (padrão auto) ou no tempo dado
  --saltos zoom|nada                          disfarça salto de corte com aproximação de 7% (padrão zoom)
  --fim-pb 0                                  segundos finais dessaturados (padrão 0 = desligado)
  --ocultar "Patrícia,André"                  palavras que não vão para a tela (ex.: nome de pessoa)
  --nomes "Wall Street"                       palavras que mantêm maiúscula (nomes próprios)
  --corrigir "pitir=piti, ..."                conserta palavra errada da transcrição
  --max-palavras 3                            palavras por grupo na tela (padrão 3, regra da Agência)
  --de 0 --ate 15                             aplica só num trecho do corte (amostra)
  --trabalho DIR                              pasta de temporários (padrão: disco interno)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
from PIL import ImageFont

AQUI = Path(__file__).resolve().parent
MODELO = AQUI / "modelo"
FONTE = MODELO / "assets" / "fonts" / "Archivo-VF.ttf"
SKILL = Path.home() / ".claude" / "skills" / "editor-video"
sys.path.insert(0, str(SKILL / "helpers"))
HF = "hyperframes@0.8.79"
SEM_CHAVES = ["GEMINI_API_KEY", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GEMINI_API_KEY_4", "GOOGLE_API_KEY"]
TRABALHO_PADRAO = Path.home() / "Movies" / "agencia-estilo-r07qxo" / "trabalho"

W, H, FPS = 1080, 1920, 30
ZONA = (140, 230, 940, 1530)          # x0, y0, x1, y1 do Reels
TAM = {"P": 64, "M": 96, "G": 150}    # px em 1080 de largura (medido na referência: ~60 / ~92 / 130-190)
G_MAX_LARG = 780
BRANCO, CINZA = "#F6FAFB", "#9A918A"
EIXOS = (700, 108)                    # Archivo: peso, largura
TRACKING = -0.02                      # em
TOM = "padrao"                        # "sobrio": luto/tema delicado (entradas calmas, sem risco de luz nem pisca)

# ---------------------------------------------------------------- cor (ffmpeg, ponto a ponto)
# curva medida na referência: pretos em ~6/255 com sombra roxo-azulada, meio-tom (pele) preservado, luz creme que
# não chega no branco. (1ª versão escurecia o meio-tom e a pele ficava com metade do brilho da referência.)
COR = ("eq=contrast=1.08:saturation=0.92,"
       "curves=r='0/0.026 0.15/0.075 0.4/0.41 0.7/0.75 1/0.95':g='0/0.018 0.15/0.06 0.4/0.38 0.7/0.71 1/0.92':"
       "b='0/0.045 0.15/0.085 0.4/0.37 0.7/0.65 1/0.86'")
PB = ("hue=s=0,eq=contrast=1.10,"
      "curves=r='0/0.040 0.15/0.08 0.5/0.52 1/0.93':g='0/0.038 0.15/0.075 0.5/0.50 1/0.90':b='0/0.058 0.15/0.09 0.5/0.47 1/0.84'")
DESSAT = ("hue=s=0.45,eq=contrast=1.08,"
          "curves=r='0/0.03 0.15/0.07 0.5/0.50 1/0.93':g='0/0.025 0.15/0.06 0.5/0.47 1/0.89':b='0/0.045 0.15/0.08 0.5/0.44 1/0.83'")
# tom claro (CEO, 28/11/2026, Jéssika: "tá muito escuro"): pretos em ~16-20/255, meio-tom para cima, vinheta leve
COR_CLARO = ("eq=contrast=1.0:saturation=0.95,"
             "curves=r='0/0.07 0.15/0.18 0.4/0.47 0.7/0.79 1/0.96':g='0/0.065 0.15/0.17 0.4/0.45 0.7/0.76 1/0.94':"
             "b='0/0.08 0.15/0.18 0.4/0.44 0.7/0.71 1/0.90'")
PB_CLARO = ("hue=s=0,eq=contrast=1.04,"
            "curves=r='0/0.075 0.15/0.17 0.5/0.56 1/0.95':g='0/0.072 0.15/0.165 0.5/0.54 1/0.93':b='0/0.085 0.15/0.175 0.5/0.51 1/0.88'")
DESSAT_CLARO = ("hue=s=0.45,eq=contrast=1.0,"
                "curves=r='0/0.07 0.15/0.17 0.5/0.55 1/0.95':g='0/0.065 0.15/0.16 0.5/0.52 1/0.92':b='0/0.08 0.15/0.17 0.5/0.49 1/0.87'")
ACABAMENTO_CLARO = "vignette=angle=0.3:mode=forward,noise=alls=2:allf=t"
ALVO_PELE = 0.52
ACABAMENTO = "vignette=angle=0.55:mode=forward,noise=alls=2:allf=t"   # grão 2: o 5 deixava o arquivo 12x maior

FUNCAO = set("""o a os as um uma uns umas de do da dos das em no na nos nas num numa por pelo pela pelos pelas
para pra pro pros pras e ou que se é eu tu você vocês ele ela eles elas nós me te lhe nos vos lhes meu minha
meus minhas seu sua seus suas teu tua com sem mas como já não lá aí isso isto aquilo esse essa esses essas
este esta estes estas ao à às aos então mais muito bem só tá tem há foi era vai""".split())
NUMERAIS = set("dois duas tres quatro cinco seis sete oito nove dez onze doze vinte trinta quarenta cinquenta sessenta "
               "setenta oitenta noventa cem cento mil milhao milhoes bilhao bilhoes".split())
PRONOMES = {"ele", "dele", "nele", "ela", "dela", "eles", "deles", "voce", "seu", "sua", "teu", "tua", "meu", "minha",
            "tu", "te", "lhe", "o", "a"}
SEMPRE_MAIUSCULA = {"deus": "Deus", "jesus": "Jesus", "cristo": "Cristo", "espírito": None}


def erro(msg: str) -> None:
    print(f"ERRO: {msg}", file=sys.stderr)
    sys.exit(2)


def run(cmd: list, **kw) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-4000:], sep="\n", file=sys.stderr)
        erro(f"comando falhou: {' '.join(map(str, cmd[:6]))} ...")
    return r


def sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def chave(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", sem_acento(s))


def probe(p: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate",
             "-show_entries", "format=duration", "-of", "json", str(p)])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in d["streams"])
    num, den = (v["r_frame_rate"].split("/") + ["1"])[:2]
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": float(num) / float(den or 1),
            "dur": float(d["format"]["duration"]), "audio": a}


# ---------------------------------------------------------------- entradas
def carregar_palavras(p: Path) -> list[dict]:
    d = json.loads(p.read_text(encoding="utf-8"))
    achadas: list[dict] = []

    def pega(o: dict, nomes: tuple):
        for n in nomes:
            if n in o and o[n] is not None:
                return o[n]
        return None

    def anda(o):
        if isinstance(o, dict):
            t = pega(o, ("palavra", "word", "text", "w", "texto"))
            s = pega(o, ("inicio", "ini", "start", "s", "de", "em"))
            e = pega(o, ("fim", "end", "e", "ate"))
            if isinstance(t, str) and isinstance(s, (int, float)) and isinstance(e, (int, float)) \
                    and len(t.split()) == 1:
                achadas.append({"bruto": t.strip(), "inicio": float(s), "fim": float(e)})
                return
            for v in o.values():
                anda(v)
        elif isinstance(o, list):
            for v in o:
                anda(v)
    anda(d)
    achadas = [w for w in achadas if w["bruto"]]
    # a ordem do arquivo é a ordem falada; só garante tempos que nunca voltam
    for i in range(1, len(achadas)):
        if achadas[i]["inicio"] < achadas[i - 1]["inicio"] + 0.01:
            achadas[i]["inicio"] = achadas[i - 1]["inicio"] + 0.01
    for w in achadas:
        w["fim"] = max(w["fim"], w["inicio"] + 0.05)
    if not achadas:
        erro(f"não achei palavras com tempo em {p} (esperado: lista de {{palavra, inicio, fim}})")
    return achadas


def ler_destaques(ganchos: Path | None, lista: str | None) -> list[dict]:
    """Destaques do ganchos.md: itens de lista debaixo de um título com "destaque". Aceita
    `- "o pior emprego do mundo": 1,61–2,67 s` (frase entre aspas + tempo no corte) ou o texto solto."""
    out: list = []
    if lista:
        out += [x.strip() for x in re.split(r"[,;\n]", lista) if x.strip()]
    if ganchos and ganchos.exists():
        linhas = ganchos.read_text(encoding="utf-8").splitlines()
        dentro = False
        for ln in linhas:
            s = ln.strip()
            if re.match(r"^#+\s", s):
                dentro = "destaque" in sem_acento(s)
                continue
            m = re.match(r"^\**\s*destaques?\s*\**\s*[:\-]\s*(.+)$", sem_acento(s))
            if m:
                orig = s.split(":", 1)[1] if ":" in s else s
                out += [x for x in re.split(r"[,;]", orig)]
                continue
            if dentro and re.match(r"^([-*+]|\d+[.)])\s+", s):
                item = re.sub(r"^([-*+]|\d+[.)])\s+", "", s)
                q = re.search(r'["“]([^"”]+)["”]', item)
                tempo = re.search(r"(\d+(?:[.,]\d+)?)\s*[–-]\s*(\d+(?:[.,]\d+)?)\s*s", item)
                txt = q.group(1) if q else re.split(r"\s+[—–-]\s+|\s*\(|:", item)[0]
                t0 = float(tempo.group(1).replace(",", ".")) if tempo else None
                t1 = float(tempo.group(2).replace(",", ".")) if tempo else None
                out.append({"texto": txt, "t0": t0, "t1": t1})
    limpos, vistos = [], set()
    for x in out:
        d = x if isinstance(x, dict) else {"texto": x, "t0": None, "t1": None}
        d["texto"] = re.sub(r"[*_`\"“”'«»]", "", d["texto"]).strip(" .:")
        k = (chave(d["texto"]), d["t0"])
        if d["texto"] and chave(d["texto"]) and k not in vistos:
            vistos.add(k)
            limpos.append(d)
    return limpos


def texto_na_tela(ws: list[dict], nomes: set[str], ocultar: set[str], corrigir: dict) -> None:
    for i, w in enumerate(ws):
        t = w["bruto"].strip("\"“”«»'")
        k = chave(t)
        if k in corrigir:
            t = corrigir[k] + (t[-1] if t[-1:] in ".,?!;:" else "")
        pergunta = t.endswith("?")
        nucleo = re.sub(r"^[¿¡\-–—]+", "", re.sub(r"[.,;:!?…]+$", "", t))
        prev = ws[i - 1]["bruto"] if i else "."
        inicio_frase = i == 0 or re.search(r"[.!?…]$", prev) is not None
        kn = sem_acento(nucleo)
        if kn in SEMPRE_MAIUSCULA and SEMPRE_MAIUSCULA[kn]:
            nucleo = SEMPRE_MAIUSCULA[kn]
        elif chave(nucleo) in nomes:
            pass
        elif len(nucleo) >= 2 and nucleo.isupper():
            pass  # sigla
        else:   # regra da Agência: maiúscula só em Deus, Jesus, siglas e nomes próprios passados em --nomes
            nucleo = nucleo.lower()
        w["tela"] = nucleo + ("?" if pergunta else "")
        w["oculta"] = chave(nucleo) in ocultar or not chave(nucleo)
        w["funcao"] = sem_acento(nucleo) in {sem_acento(x) for x in FUNCAO}
        w["pontua"] = re.search(r"[.,;:!?…]$", w["bruto"]) is not None
        w["fecha"] = re.search(r"[.!?…]$", w["bruto"]) is not None


def marcar_destaques(ws: list[dict], destaques: list[dict], todas: bool = False, forcar: set | None = None) -> list[str]:
    """Na frase de destaque UMA palavra fica GRANDE (a palavra de conteúdo mais longa; empate: a última) e as
    outras palavras de conteúdo ficam no médio. Com tempo no ganchos.md, marca a ocorrência daquele tempo."""
    for w in ws:
        w["destaque"] = False
        w["frase_destaque"] = False
    faltou = []
    usados: dict[str, float] = {}
    chaves = [chave(w["bruto"]) for w in ws]
    for d in destaques:
        partes = [chave(x) for x in d["texto"].split() if chave(x)]
        if not partes:
            continue
        achou = False
        ocorr = [i for i in range(len(ws) - len(partes) + 1) if chaves[i:i + len(partes)] == partes]
        if d.get("t0") is not None:
            perto = [i for i in ocorr if d["t0"] - 0.8 <= ws[i]["inicio"] <= (d.get("t1") or d["t0"]) + 0.8]
            ocorr = perto or ocorr
        for i in ocorr:
            frase = ws[i:i + len(partes)]
            conteudo = [x for x in frase if not x["funcao"]] or [frase[-1]]
            escolhidas = [x for x in frase if forcar and chave(x["bruto"]) in forcar]
            numeros = [x for x in conteudo if re.search(r"\d", x["bruto"]) or
                       sem_acento(re.sub(r"[^\wÀ-ú]", "", x["bruto"])) in NUMERAIS]
            # a mesma palavra GRANDE duas vezes em menos de 15 s fica repetitiva: vai a seguinte
            livres = [x for x in conteudo if abs(usados.get(chave(x["bruto"]), -99) - x["inicio"]) > 15] or conteudo
            chave_g = escolhidas[0] if escolhidas else numeros[0] if numeros else \
                max(enumerate(livres), key=lambda e: (len(chave(e[1]["bruto"])), e[0]))[1]
            usados[chave(chave_g["bruto"])] = chave_g["inicio"]
            chave_g["destaque"] = True
            for x in frase:
                x["frase_destaque"] = True
            achou = True
            if not todas:
                break
        if not achou:
            faltou.append(d["texto"])
    return faltou


# ---------------------------------------------------------------- grupos
def agrupar(ws: list[dict], maxp: int) -> list[list[dict]]:
    vis = [w for w in ws if not w["oculta"]]
    frases, cur = [], []
    for k, w in enumerate(vis):
        cur.append(w)
        nx = vis[k + 1] if k + 1 < len(vis) else None
        if nx is None or w["pontua"] or nx["inicio"] - w["fim"] > 0.35:
            frases.append(cur)
            cur = []
    grupos = []
    for fr in frases:
        n = len(fr)
        best = [(0.0, [])] + [(math.inf, [])] * n
        for j in range(1, n + 1):
            for L in range(1, min(maxp, j) + 1):
                g = fr[j - L:j]
                c = best[j - L][0]
                if L == 1 and not g[0]["destaque"]:
                    c += 2.2 if g[0]["funcao"] else 1.0
                if g[-1]["funcao"] and j < n:
                    c += 4.0
                if g[-1]["funcao"] and j == n and L > 1:
                    c += 1.5
                dur = g[-1]["fim"] - g[0]["inicio"]
                if dur > 1.9:
                    c += 3.0
                if sum(1 for x in g if x["destaque"]) and any(not x["destaque"] for x in g[g.index(next(x for x in g if x["destaque"])) + 1:]):
                    c += 1.2  # destaque no fim do grupo fica melhor
                c += 0.3 * (maxp - L)
                if c < best[j][0]:
                    best[j] = (c, best[j - L][1] + [g])
        grupos += best[n][1]
    return grupos


def largura(texto: str, tam: float, fonte: ImageFont.FreeTypeFont) -> float:
    return (fonte.getlength(texto) / 100.0 + TRACKING * len(texto)) * tam


def montar_grupos(grupos: list[list[dict]], fonte) -> list[dict]:
    out = []
    for gi, g in enumerate(grupos):
        tem_g = any(w["destaque"] for w in g)
        chars = sum(len(w["tela"]) for w in g)
        for w in g:
            if w["destaque"]:
                w["nivel"] = "G"
            elif w.get("frase_destaque") and not w["funcao"]:
                w["nivel"] = "M"
            elif tem_g:
                w["nivel"] = "P" if (len(g) >= 3 or w["funcao"]) else "M"
            else:
                w["nivel"] = "M" if (len(g) <= 2 and chars <= 13) else "P"
            w["tam"] = TAM[w["nivel"]]
        for w in g:  # GRANDE cabe na zona
            lw = largura(w["tela"], w["tam"], fonte)
            if lw > G_MAX_LARG:
                w["tam"] = math.floor(w["tam"] * G_MAX_LARG / lw)
        # linhas
        if tem_g:
            linhas, cur, est = [], [], "pilha"
            for w in g:
                if w["destaque"]:
                    if cur:
                        linhas.append(cur)
                    linhas.append([w])
                    cur = []
                else:
                    cur.append(w)
            if cur:
                linhas.append(cur)
        elif len(g) == 1:
            linhas, est = [g], "linha"
        else:
            r = gi % 5
            est = ["linha", "escada", "espalhado", "escada", "linha"][r]
            if est == "espalhado" and (chars > 16 or len(g) < 2):
                est = "escada"
            if est == "escada":
                if len(g) == 3:
                    corte = 2 if len(g[2]["tela"]) >= 6 else 1
                else:
                    corte = 1
                linhas = [g[:corte], g[corte:]]
            else:
                linhas = [g]
        # medidas locais (origem 0,0 no topo esquerdo do bloco)
        itens, y, larg_bloco = [], 0.0, 0.0
        prev_tam = None
        x_ind = 0.0
        for li, ln in enumerate(linhas):
            tam_ln = max(w["tam"] for w in ln)
            if prev_tam is not None:
                y += 0.86 * prev_tam + 0.08 * tam_ln
            x = 0.0
            if est == "escada" and li == 1:
                x = x_ind
            esp = 0.26
            larguras = [largura(w["tela"], w["tam"], fonte) for w in ln]
            if est == "espalhado":
                natural = sum(larguras) + esp * tam_ln * (len(ln) - 1)
                alvo = min(660.0, max(natural * 1.6, 480.0))   # cabe na zona mesmo com a folga
                gap = (alvo - sum(larguras)) / max(1, len(ln) - 1)
                # 02/12/2026: palavras largas somavam mais que o alvo e o espaço ficava negativo (palavras
                # encavaladas: "tem regras sobre", "eu tô enxergando"). Nunca menos que o espaço normal;
                # se o bloco passar de 750 px, ele é reduzido inteiro mais abaixo.
                gap = max(gap, esp * tam_ln)
            else:
                gap = esp * tam_ln
            for w, lw in zip(ln, larguras):
                base = y + (tam_ln - w["tam"]) * 0.834  # alinha pela linha de base
                itens.append({"w": w, "x": x, "y": base, "lw": lw})
                x += lw + gap
            fim_ln = x - gap
            if li == 0:
                x_ind = max(40.0, 0.42 * fim_ln)
            larg_bloco = max(larg_bloco, fim_ln)
            prev_tam = tam_ln
        alt = y + 1.04 * (prev_tam or 64)
        # folga para o "_" da digitação e para o navegador desenhar um pouco mais largo que a medida
        larg_bloco = larg_bloco * 1.04 + 0.55 * max(w["tam"] for w in g)
        if larg_bloco > 750:          # nunca mais largo que a zona segura: diminui o bloco inteiro
            k = 750 / larg_bloco
            for it in itens:
                it["x"], it["y"], it["lw"] = it["x"] * k, it["y"] * k, it["lw"] * k
                it["w"]["tam"] = int(it["w"]["tam"] * k)
            larg_bloco, alt = 750.0, alt * k
        out.append({"id": f"g{gi + 1:03d}", "palavras": g, "itens": itens, "estilo": est, "larg": larg_bloco,
                    "alt": alt, "inicio": g[0]["inicio"], "fim": g[-1]["fim"], "tem_g": tem_g})
    return out


# ---------------------------------------------------------------- imagem: rosto, saltos, luz
def ler_quadros(video: Path, fps: float, w: int, h: int, de: float = 0, ate: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{de}", "-i", str(video)]
    if ate is not None:
        cmd += ["-t", f"{ate - de}"]
    cmd += ["-vf", f"fps={fps},scale={w}:{h}:flags=area", "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    b = subprocess.run(cmd, capture_output=True).stdout
    n = len(b) // (w * h * 3)
    return np.frombuffer(b[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def medir_rostos(video: Path, dur: float) -> list[tuple]:
    import face_layout  # noqa: E402  (helper da skill editor-video, YuNet)
    q = ler_quadros(video, 5, 540, 960)
    out = []
    for k, f in enumerate(q):
        d = face_layout.detect_array(np.ascontiguousarray(f[:, :, ::-1]))
        if d:
            x0, y0, x1, y1 = d["x0"], d["y0"], d["x1"], d["y1"]
            if max(x1, y1) > 1.5:
                x0, x1, y0, y1 = x0 / 540, x1 / 540, y0 / 960, y1 / 960
            out.append((k / 5, x0 * W, y0 * H, x1 * W, y1 * H))
        else:
            out.append((k / 5, None, None, None, None))
    return out


def rosto_no_trecho(rostos: list[tuple], a: float, b: float):
    xs = [r for r in rostos if a - 0.1 <= r[0] <= b + 0.1 and r[1] is not None]
    if not xs:
        return None
    arr = np.array([r[1:] for r in xs])
    return (float(arr[:, 0].min()), float(arr[:, 1].min()), float(arr[:, 2].max()), float(arr[:, 3].max()))


def exposicao_rosto(video: Path, rostos: list[tuple]) -> float:
    """Gama para a parte iluminada do rosto (90º percentil da pele, que não depende do tom de pele) chegar ao
    nível de pele bem exposta (0,52) antes da cor escura. 1,0 quando já está bom."""
    q = ler_quadros(video, 2, 540, 960).astype(np.float32) / 255
    vals = []
    for k, f in enumerate(q):
        t = k / 2
        r = min(rostos, key=lambda r: abs(r[0] - t)) if rostos else None
        if not r or r[1] is None or abs(r[0] - t) > 0.3:
            continue
        x0, y0, x1, y1 = [int(v / 2) for v in r[1:]]
        cx0, cx1 = x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4
        cy0, cy1 = y0 + (y1 - y0) // 4, y1 - (y1 - y0) // 4
        if cx1 > cx0 and cy1 > cy0:
            pele = f[cy0:cy1, cx0:cx1]
            vals.append(float(np.percentile(0.2126 * pele[..., 0] + 0.7152 * pele[..., 1] + 0.0722 * pele[..., 2], 90)))
    if not vals:
        return 1.0
    lf = float(np.median(vals))
    g = math.log(max(lf, 0.02)) / math.log(ALVO_PELE)
    return round(min(1.6, max(1.0, g)), 2) if g > 1.05 else 1.0


def trechos_escuros(video: Path) -> list[tuple[float, float, float]]:
    """Trechos em que a própria transmissão ficou muito escura (câmera trocando a exposição). Sem isso a cor
    escura do estilo vira quadro preto. Devolve (de, até, gama)."""
    q = ler_quadros(video, 5, 108, 192).astype(np.float32)
    lum = (0.2126 * q[..., 0] + 0.7152 * q[..., 1] + 0.0722 * q[..., 2]).mean(axis=(1, 2))
    out, ini = [], None
    for k, v in enumerate(list(lum) + [255.0]):
        escuro = v < 12.0
        if escuro and ini is None:
            ini = k
        elif not escuro and ini is not None:
            if k - ini >= 2:
                med = float(np.median(lum[ini:k]))
                gama = 2.0 if med < 7 else 1.6
                out.append((max(0.0, ini / 5 - 0.1), k / 5 + 0.1, gama))
            ini = None
    return out


def achar_juntas(video: Path, dur: float) -> list[tuple[float, float]]:
    q = ler_quadros(video, FPS, 96, 170).astype(np.float32)
    if len(q) < 3:
        return []
    d = np.abs(np.diff(q, axis=0)).mean(axis=(1, 2, 3))
    med = float(np.median(d)) + 0.3
    out = []
    for i, v in enumerate(d):
        if v > max(7.0, 5.5 * med) and (i == 0 or v >= d[i - 1]) and (i + 1 >= len(d) or v >= d[i + 1]):
            out.append(((i + 1) / FPS, float(v)))
    return out


def achar_logo(video: Path) -> list[tuple]:
    """Acha o logo da transmissão (canto de cima), inteiro ou cortado, 2 vezes por segundo, pelo texto ou pelo
    ícone. Devolve [(t, caixa ou None)] em px do corte. Os moldes ficam em modelo/ só para a detecção."""
    import cv2  # noqa: PLC0415
    moldes = []
    for nome, limiar, tipo in (("logo_transmissao_cn.png", 0.62, "texto"), ("logo_transmissao_cn_icone.png", 0.66, "icone")):
        pth = MODELO / nome
        if pth.exists():
            t0 = cv2.imread(str(pth), cv2.IMREAD_GRAYSCALE)
            for e in (0.85, 1.0, 1.15, 1.3):
                tp = cv2.resize(t0, (max(8, int(t0.shape[1] * e / 2)), max(8, int(t0.shape[0] * e / 2))),
                                interpolation=cv2.INTER_AREA)
                moldes.append((tp, limiar, tipo, e, t0.shape[1], t0.shape[0]))
    if not moldes:
        return []
    q = ler_quadros(video, 4, 540, 960)
    out = []
    for k, f in enumerate(q):
        g = cv2.cvtColor(np.ascontiguousarray(f[:200, 120:]), cv2.COLOR_RGB2GRAY)   # faixa de cima, lado direito
        melhor = None
        for tp, limiar, tipo, e, tw0, th0 in moldes:
            if tp.shape[0] >= g.shape[0] or tp.shape[1] >= g.shape[1]:
                continue
            r = cv2.matchTemplate(g, tp, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if mx >= limiar and (melhor is None or mx - limiar > melhor[0]):
                melhor = (mx - limiar, loc, tipo, e, tw0, th0)
        if melhor:
            _, (lx, ly), tipo, e, tw0, th0 = melhor
            x, y = (lx + 120) * 2, ly * 2
            if tipo == "texto":
                caixa = (x - 110 * e, y - 18 * e, x + tw0 * e + 30 * e, y + th0 * e + 40 * e)
            else:
                caixa = (x - 12 * e, y - 12 * e, float(W), y + th0 * e + 40 * e)
            out.append((k / 4, caixa))
        else:
            out.append((k / 4, None))
    return out


def plano_camera(ws, rostos, logos, dur, z_alto, z_medio, sem_rosto) -> list[dict]:
    """Um enquadramento parado por frase (sem zoom contínuo): aproxima no gancho e nas frases de destaque, alterna
    aberto e médio nas frases comuns, nunca corta rosto nem a mão com o microfone e tenta tirar o logo do canto."""
    vis = [w for w in ws if not w["oculta"]]
    frases, cur = [], []
    for k, w in enumerate(vis):
        cur.append(w)
        nx = vis[k + 1] if k + 1 < len(vis) else None
        if nx is None or w["pontua"] or nx["inicio"] - w["fim"] > 0.35:
            frases.append(cur)
            cur = []
    juntas = []
    for f in frases:
        if juntas and (f[-1]["fim"] - f[0]["inicio"] < 1.0 or juntas[-1][-1]["fim"] - juntas[-1][0]["inicio"] < 1.0):
            juntas[-1] = juntas[-1] + f
        else:
            juntas.append(f)
    cam, alterna = [], 0
    for i, f in enumerate(juntas):
        de = 0.0 if i == 0 else round((f[0]["inicio"] - 0.03) * FPS) / FPS
        ate = dur if i == len(juntas) - 1 else round((juntas[i + 1][0]["inicio"] - 0.03) * FPS) / FPS
        if f[0]["inicio"] < 3.2:
            tipo, z = "gancho", z_alto
        elif any(w.get("frase_destaque") for w in f):
            tipo, z = "destaque", z_alto
        else:
            tipo, z = "comum", (z_medio if alterna % 2 else 1.0)
            alterna += 1
        cam.append({"de": de, "ate": ate, "tipo": tipo, "z": z, "X": 0.0, "Y": 0.0})
    for c in cam:
        if any(p < c["ate"] and c["de"] < q for p, q in sem_rosto):
            c["z"] = 1.0
        face = rosto_no_trecho(rostos, c["de"], c["ate"])          # união (o rosto nunca sai)
        amostras_r = [r[1:] for r in rostos if c["de"] - 0.1 <= r[0] <= c["ate"] + 0.1 and r[1] is not None]
        mediana = tuple(float(v) for v in np.median(np.array(amostras_r), axis=0)) if amostras_r else None
        caixas = [b for t, b in logos if c["de"] <= t < c["ate"] and b]
        n_amostras = max(1, sum(1 for t, _ in logos if c["de"] <= t < c["ate"]))
        logo = None
        if caixas and len(caixas) / n_amostras >= 0.12:
            arr = np.array(caixas)
            logo = (float(arr[:, 0].min()), float(arr[:, 1].min()), float(arr[:, 2].max()), float(arr[:, 3].max()))
        tentativas = [c["z"]] + [z for z in (z_medio, 1.0) if z < c["z"]]
        if logo and c["z"] == 1.0:
            tentativas = [1.0, z_medio]
        escolha = None
        for z in tentativas:
            if face is None:
                if z == 1.0:
                    escolha = (1.0, 0.0, 0.0)
                    break
                continue
            mx0, my0, mx1, my1 = mediana
            mw_, mh_ = mx1 - mx0, my1 - my0
            fx0, fy0, fx1, fy1 = face
            # rosto (todas as posições do trecho) e a mão com o microfone (perto do queixo, na posição típica)
            rx0, rx1 = min(fx0 - 0.2 * mw_, mx0 - 0.6 * mw_), max(fx1 + 0.2 * mw_, mx1 + 0.6 * mw_)
            ry0, ry1 = min(fy0 - 0.35 * mh_, my0 - 0.35 * mh_), max(fy1 + 0.2 * mh_, my1 + 1.4 * mh_)
            xmin, xmax = max(0.0, rx1 * z - W), min(W * (z - 1), rx0 * z)
            ymin, ymax = max(0.0, ry1 * z - H), min(H * (z - 1), ry0 * z)
            if xmin > xmax or ymin > ymax:
                continue
            X = min(max((mx0 + mx1) / 2 * z - W / 2, xmin), xmax)
            Y = min(max((my0 + my1) / 2 * z - 0.32 * H, ymin), ymax)
            if logo:
                xl = logo[0] * z - W                     # borda direita do quadro antes do logo
                yl = logo[3] * z                         # topo do quadro abaixo do logo
                if xmin <= xl <= xmax and xl >= 0:
                    X = min(X, xl)
                elif ymin <= yl <= ymax:
                    Y = max(Y, yl)
            escolha = (z, X, Y)
            if not logo or z > 1.0 or logo[0] * z - X >= W or logo[3] * z - Y <= 0:
                break
        if escolha is None:
            escolha = (1.0, 0.0, 0.0)
        c["z"], c["X"], c["Y"] = escolha
        if logo:
            z, X, Y = escolha
            # a câmera do corte acompanha a pessoa: o logo anda no quadro; a janela cobre com folga à esquerda
            bx = (logo[0] * z - X - 150, logo[1] * z - Y - 25, float(W), logo[3] * z - Y + 25)
            if face:                                           # nunca escurece o rosto
                fx0_t, fy0_t = face[0] * z - X, face[1] * z - Y
                fx1_t, fy1_t = face[2] * z - X, face[3] * z - Y
                fh_t = fy1_t - fy0_t
                topo = fy0_t - 0.35 * fh_t                      # alto da cabeça (cabelo)
                cruza = not (bx[2] < fx0_t - 20 or bx[0] > fx1_t + 20 or bx[3] < topo or bx[1] > fy1_t)
                if cruza:
                    if bx[1] < topo - 60:                       # o logo fica acima da cabeça: corta por baixo
                        bx = (bx[0], bx[1], bx[2], min(bx[3], topo - 10))
                    else:                                       # o logo fica ao lado: começa depois do rosto
                        bx = (max(bx[0], fx1_t + 30), bx[1], bx[2], bx[3])
            if bx[0] < W - 20 and bx[3] > 0:
                c["logo_tela"] = (max(0.0, bx[0]), max(0.0, bx[1]), min(float(W), bx[2]), min(float(H), bx[3]))
    return cam


def logo_manchas(logos, cam, rostos_z, dur) -> list[tuple]:
    """Mancha escura suave em cima do logo, quadro a quadro (4 por segundo), seguindo o logo que anda com a câmera
    do corte e nunca em cima do rosto daquele instante. Devolve [(de, até, x0, y0, x1, y1)] no quadro final."""
    out = []
    for t, b in logos:
        if not b:
            continue
        c = next((c for c in cam if c["de"] <= t < c["ate"]), None)
        z, X, Y = (c["z"], c["X"], c["Y"]) if c else (1.0, 0.0, 0.0)
        bx = [b[0] * z - X - 110, b[1] * z - Y - 25, float(W), b[3] * z - Y + 25]
        r = min(rostos_z, key=lambda r: abs(r[0] - t)) if rostos_z else None
        if r and r[1] is not None and abs(r[0] - t) < 0.4:
            fx0, fy0, fx1, fy1 = r[1:]
            topo = fy0 - 0.4 * (fy1 - fy0)
            if not (bx[2] < fx0 - 20 or bx[0] > fx1 + 20 or bx[3] < topo or bx[1] > fy1):
                if bx[1] < topo - 50:
                    bx[3] = min(bx[3], topo - 10)
                else:
                    bx[0] = max(bx[0], fx1 + 30)
        if bx[0] >= W - 20 or bx[3] <= bx[1] + 20 or bx[3] <= 0:
            continue
        bx = [max(0.0, bx[0]), max(0.0, bx[1]), min(float(W), bx[2]), min(float(H), bx[3])]
        a, z_ = max(0.0, t - 0.125), min(dur, t + 0.125)
        if out and abs(out[-1][1] - a) < 0.01 and all(abs(out[-1][2 + i] - bx[i]) < 40 for i in range(4)):
            o = out[-1]
            out[-1] = (o[0], z_, min(o[2], bx[0]), min(o[3], bx[1]), max(o[4], bx[2]), max(o[5], bx[3]))
        else:
            out.append((a, z_, *bx))
    # meia folga nas pontas de cada sequência (o logo entra e sai entre duas amostras)
    return [(max(0.0, a - 0.12), min(dur, z_ + 0.12), x0, y0, x1, y1) for a, z_, x0, y0, x1, y1 in out]


def mascara_logo(caixa, saida: Path) -> None:
    """Janela de cor que escurece só o canto do logo (bordas bem suaves)."""
    from PIL import Image, ImageDraw, ImageFilter  # noqa: PLC0415
    x0, y0, x1, y1 = caixa
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1 + 80, y1], radius=50, fill=252)
    im = im.filter(ImageFilter.GaussianBlur(22))
    rgba = Image.new("RGBA", (W, H), (6, 5, 8, 0))
    rgba.putalpha(im)
    rgba.save(saida)


# ---------------------------------------------------------------- posição do texto
def posicionar(blocos: list[dict], rostos, luz: np.ndarray, luz_fps: float, zonas_sem_rosto) -> None:
    x0z, y0z, x1z, y1z = ZONA[0] + 18, ZONA[1] + 40, ZONA[2] - 18, ZONA[3] - 45   # folga: o leitor do portão mede a caixa da letra maior
    for bi, b in enumerate(blocos):
        a, z = b["inicio"], max(b["fim"], b["inicio"] + 0.3)
        face = None if any(p <= a <= q for p, q in zonas_sem_rosto) else rosto_no_trecho(rostos, a, z)
        k = min(len(luz) - 1, max(0, int(((a + z) / 2) * luz_fps)))
        L = luz[k]  # 240x427, luminância 0..1
        ii = np.pad(L.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        sx, sy = L.shape[1] / W, L.shape[0] / H
        bw, bh = b["larg"], b["alt"]
        if bw > x1z - x0z:
            bw = x1z - x0z
        if face:
            fx0, fy0, fx1, fy1 = face
            fw, fh = fx1 - fx0, fy1 - fy0
            proib = (fx0 - 0.12 * fw, fy0 - 0.05 * fh, fx1 + 0.12 * fw, fy1 + 0.20 * fh)
            ax, ay = (fx0 + fx1) / 2, fy1 + 1.6 * fh
        else:
            proib = None
            ax, ay = W / 2, H * 0.50
        jit = [(-60, 0), (50, 40), (-20, 90), (70, -30), (0, 60)][bi % 5]
        ant = blocos[bi - 1] if bi else None
        mesma_frase = ant is not None and not ant["palavras"][-1]["fecha"] and a - ant["fim"] < 0.4
        if mesma_frase and "x" in ant:
            # dentro da mesma frase o texto fica na mesma região (a referência pula de lugar entre frases)
            ax = ant["x"] + ant["larg"] / 2 + (-70 if bi % 2 else 70)
            ay = ant["y"] + ant["alt"] / 2 + (-40 if bi % 2 else 40)
        else:
            ax += jit[0]
            ay += jit[1]
        melhor, mx, my, mlum = math.inf, x0z, y0z, 0.0
        for x in np.arange(x0z, x1z - bw + 1, 20):
            for y in np.arange(y0z, y1z - bh + 1, 20):
                if proib and not (x + bw < proib[0] or x > proib[2] or y + bh < proib[1] or y > proib[3]):
                    continue
                X0, Y0 = int(x * sx), int(y * sy)
                X1, Y1 = max(X0 + 1, int((x + bw) * sx)), max(Y0 + 1, int((y + bh) * sy))
                lum = (ii[Y1, X1] - ii[Y0, X1] - ii[Y1, X0] + ii[Y0, X0]) / ((X1 - X0) * (Y1 - Y0))
                cx, cy = x + bw / 2, y + bh / 2
                dist = math.hypot((cx - ax) / W, (cy - ay) / H)
                custo = 3.0 * lum + 1.4 * dist
                if custo < melhor:
                    melhor, mx, my, mlum = custo, x, y, lum
        b["x"], b["y"], b["lum"] = float(mx), float(my), float(mlum)
        b["face"] = face


def posicionar_atras(b: dict, pessoa_mov: Path, ja: float, jb: float) -> None:
    """Põe SÓ a palavra GRANDE atrás da pessoa, onde ela tapa o miolo (~28%) e deixa as pontas, como o
    "no co[cabeça]ção" da referência. As palavras pequenas do grupo ficam onde estavam, na frente."""
    mw, mh = 270, 480
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(pessoa_mov), "-vf", f"alphaextract,scale={mw}:{mh}",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    n = len(r.stdout) // (mw * mh)
    b["oclusao"] = -1.0
    if n == 0:
        return
    m = (np.frombuffer(r.stdout[:n * mw * mh], np.uint8).reshape(n, mh, mw).astype(np.float32) / 255).mean(0)
    ii = np.pad(m.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    sx, sy = mw / W, mh / H

    def cobre(x0, y0, x1, y1):
        X0, Y0 = int(max(0, x0) * sx), int(max(0, y0) * sy)
        X1, Y1 = max(X0 + 1, int(min(W, x1) * sx)), max(Y0 + 1, int(min(H, y1) * sy))
        return (ii[Y1, X1] - ii[Y0, X1] - ii[Y1, X0] + ii[Y0, X0]) / ((X1 - X0) * (Y1 - Y0))

    fx0, fy0, fx1, fy1 = b["face"]
    fh = fy1 - fy0
    g = next(it for it in b["itens"] if it["w"]["destaque"])
    f0, lw0 = g["w"]["tam"], g["lw"]
    outros = [(b["x"] + it["x"] - 20, b["y"] + it["y"] - 20, b["x"] + it["x"] + it["lw"] + 20,
               b["y"] + it["y"] + it["w"]["tam"] * 1.05 + 20) for it in b["itens"] if it is not g]
    melhor = (math.inf, 0.0, 0.0, 0.0, 1.0)
    for esc in sorted({1.0, min(1.25, 770 / lw0), min(1.45, 770 / lw0)}):
      f, lw = f0 * esc, lw0 * esc
      for x in range(ZONA[0] + 10, int(ZONA[2] - 10 - lw) + 1, 10):
        for y in range(ZONA[1] + 40, int(ZONA[3] - 45 - 1.05 * f) + 1, 8):
            meio = y + 0.55 * f
            if not (fy0 + 0.3 * fh <= meio <= fy1 + 1.3 * fh):      # dos olhos ao alto do peito
                continue
            caixa = (x, y, x + lw, y + 1.05 * f)
            if any(not (caixa[2] < o[0] or caixa[0] > o[2] or caixa[3] < o[1] or caixa[1] > o[3]) for o in outros):
                continue
            gy0, gy1 = y + 0.30 * f, y + 0.83 * f
            c = cobre(x, gy0, x + lw, gy1)
            pontas = cobre(x, gy0, x + 0.28 * lw, gy1) + cobre(x + lw - 0.28 * lw, gy0, x + lw, gy1)
            custo = abs(c - 0.28) * 4 + 5 * pontas + abs(meio - (fy1 + 0.2 * fh)) / H + 0.3 * (esc - 1)
            if custo < melhor[0]:
                melhor = (custo, x, y, c, esc)
    if melhor[0] == math.inf or not (0.10 <= melhor[3] <= 0.45):
        return
    g["abs"] = (float(melhor[1]), float(melhor[2]))
    g["w"]["tam"] = int(round(f0 * melhor[4]))
    g["lw"] = lw0 * melhor[4]
    b["oclusao"] = float(melhor[3])


# ---------------------------------------------------------------- tempos de entrada e saída
def cronometrar(blocos: list[dict], dur: float, cartao_janela) -> None:
    for i, b in enumerate(blocos):
        nx = blocos[i + 1] if i + 1 < len(blocos) else None
        ent0 = b["palavras"][0]["inicio"] - 0.04
        b["start"] = max(0.0, ent0)
        tipo = "sobe"
        if not b["tem_g"]:
            longas = [w for w in b["palavras"] if len(w["tela"]) >= 5]
            tempo_ok = all((w["fim"] - w["inicio"]) >= 0.03 * len(w["tela"]) for w in b["palavras"])
            if i % 4 == 2 and longas and tempo_ok:
                tipo = "digita"
            elif i % 8 == 4:
                tipo = "desfoca"
            elif i % 4 == 0 and i > 0:
                tipo = "fade"
        if TOM == "sobrio":
            tipo = "acende"
        b["entrada"] = tipo
        ultimo = b["palavras"][-1]["fim"]
        if TOM == "sobrio":
            if nx is None:
                b["saida"], b["saida_t"] = "some", min(dur - 0.30, max(ultimo + 0.05, b["palavras"][-1]["inicio"] + 0.45))
                b["end"] = min(dur, b["saida_t"] + 0.30)
            else:
                prox = nx["palavras"][0]["inicio"] - 0.06
                if prox - ultimo >= 0.30:
                    b["saida"], b["saida_t"] = "some", min(ultimo + 0.25, prox - 0.28)
                    b["end"] = b["saida_t"] + 0.30
                else:
                    b["saida"], b["saida_t"], b["end"] = "corte", prox, prox
            b["end"] = max(b["end"], b["start"] + 0.2)
            continue
        if nx is None:
            # fim da referência: o texto fica até a última sílaba, escorre para a direita e entra o preto
            b["saida"] = "borrao"
            b["saida_t"] = min(dur - 0.27, max(ultimo - 0.05, b["palavras"][-1]["inicio"] + 0.45))
            b["end"] = min(dur, b["saida_t"] + 0.30)
            continue
        prox = nx["palavras"][0]["inicio"] - 0.04
        livre = prox - ultimo
        sobrepoe = not (b["x"] + b["larg"] < nx["x"] or nx["x"] + nx["larg"] < b["x"] or
                        b["y"] + b["alt"] < nx["y"] or nx["y"] + nx["alt"] < b["y"])
        if livre >= 0.30:
            b["saida"] = "borrao" if i % 2 else "some"
            b["saida_t"] = min(ultimo + 0.25, prox - 0.25)
            b["end"] = b["saida_t"] + 0.26
        elif b["palavras"][-1]["fecha"] and not sobrepoe and prox - b["palavras"][-1]["inicio"] > 0.35:
            b["saida"] = "borrao"
            b["saida_t"] = prox - 0.08
            b["end"] = b["saida_t"] + 0.26
        else:
            b["saida"] = "corte"
            b["saida_t"] = prox
            b["end"] = prox
        b["end"] = max(b["end"], b["start"] + 0.2)


# ---------------------------------------------------------------- HTML (HyperFrames)
def h(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def html_palavra(gid: str, k: int, it: dict, bx: float, by: float, tipo: str) -> str:
    w = it["w"]
    x, y, f = bx + it["x"], by + it["y"], w["tam"]
    if "abs" in it:
        x, y = it["abs"]
    wid = f"{gid}-w{k}"
    if tipo == "digita" and not w["destaque"]:
        letras = "".join(f'<span class="c">{h(ch)}<span class="u">_</span></span>' for ch in w["tela"])
        return (f'<div class="w dig" id="{wid}" style="left:{x:.0f}px;top:{y - 0.18 * f:.0f}px;font-size:{f}px">'
                f'<span class="i">{letras}</span></div>')
    return (f'<div class="w" id="{wid}" style="left:{x:.0f}px;top:{y - 0.18 * f:.0f}px;font-size:{f}px">'
            f'<span class="i">{h(w["tela"])}</span></div>')


def riscos_html(rid: str, t: float, dur: float, semente: int) -> str:
    rnd = np.random.default_rng(semente)
    linhas = []
    for j in range(11):
        top = float(rnd.uniform(4, 78))
        alt = float(rnd.uniform(2, 16))
        larg = float(rnd.uniform(35, 110))
        esq = float(rnd.uniform(-40, 60))
        op = float(rnd.uniform(0.35, 0.95))
        bl = float(rnd.uniform(1.5, 7))
        linhas.append(f'<div class="rl" style="top:{top:.1f}%;height:{alt:.1f}px;width:{larg:.0f}%;left:{esq:.0f}%;'
                      f'opacity:{op:.2f};filter:blur({bl:.1f}px)"></div>')
    return (f'<div id="{rid}" class="clip fx risco" data-start="{t:.3f}" data-duration="{dur:.3f}" '
            f'data-track-index="4"><div class="rin" id="{rid}-in">{"".join(linhas)}</div></div>')


def gerar_html(blocos, dur, riscos, pisca, cartao, preto_inicio, fim_preto, atras_id, so_atras=False,
               desloc=0.0, dur_comp=None, telas_html=None, manchas=None) -> str:
    dur_comp = dur_comp or dur
    css = f"""
@font-face {{ font-family: "ArchivoR"; src: url("assets/fonts/Archivo-VF.ttf"); font-weight: 100 900; font-stretch: 62% 125%; }}
html, body {{ margin: 0; padding: 0; background: transparent; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: transparent; font-family: "ArchivoR", sans-serif; }}
.g {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; z-index: 20; }}
.w {{ position: absolute; white-space: nowrap; line-height: 1; overflow: hidden; padding: 0.18em 0.06em 0.26em 0.02em; }}
.w.dig {{ overflow: visible; }}
.i {{ display: inline-block; color: {BRANCO}; font-weight: {EIXOS[0]}; font-stretch: {EIXOS[1]}%;
      letter-spacing: {TRACKING}em; transform-origin: 0% 50%; text-shadow: 0 2px 14px rgba(0,0,0,0.28); }}
.forte .i {{ text-shadow: 0 0 26px rgba(0,0,0,0.55), 0 2px 8px rgba(0,0,0,0.45); }}
.c {{ position: relative; display: inline-block; }}
.u {{ position: absolute; left: 100%; bottom: 0; opacity: 0; }}
.fx {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; }}
.risco {{ z-index: 12; background: #060608; overflow: hidden; }}
.tela {{ z-index: 25; background: radial-gradient(ellipse 80% 55% at 40% 45%, #1b1517 0%, #0b0a0d 62%, #050406 100%); }}
.rin {{ position: absolute; inset: 0; }}
.rl {{ position: absolute; background: linear-gradient(90deg, rgba(255,255,255,0), rgba(236,236,232,1) 45%, rgba(255,255,255,0)); border-radius: 50%; }}
.preto {{ z-index: 11; background: #000; }}
.mancha {{ z-index: 4; }}
.min {{ position: absolute; background: rgba(7, 6, 9, 0.96); border-radius: 60px; filter: blur(18px); }}
.pisca {{ z-index: 11; }}
.pin {{ position: absolute; inset: 0; background: #000; opacity: 0; }}
.cartao {{ z-index: 30; background: #0b0a0d; overflow: hidden; }}
.cin {{ position: absolute; left: -10%; top: 8%; width: 120%; height: 62%;
        background: repeating-radial-gradient(circle at 50% 50%, #E8DFCB 0 85px, #C2321F 85px 170px); }}
.cmeio {{ position: absolute; left: 50%; top: 50%; width: 680px; height: 680px; margin: -340px 0 0 -340px; border-radius: 50%; background: #C2321F; }}
.ctxt {{ position: absolute; left: 0; right: 0; top: 50%; transform: translateY(-50%); text-align: center; color: #F1E8D4;
         font-weight: 800; font-stretch: 62%; line-height: 0.92; letter-spacing: 0.01em; }}
.cscan {{ position: absolute; inset: 0; background: repeating-linear-gradient(0deg, rgba(0,0,0,0.16) 0 2px, rgba(0,0,0,0) 2px 5px); }}
.cbase {{ position: absolute; left: 0; right: 0; bottom: 0; height: 32%; background: linear-gradient(#0b0a0d00, #0b0a0d 30%); }}
.fim {{ z-index: 40; overflow: hidden; }}
.fimin {{ position: absolute; inset: 0; background: #000; }}
"""
    corpo, js = [], []
    for b in blocos:
        if b.get("suprimido") or (so_atras and b["id"] != atras_id):
            continue
        # no grupo "atrás da pessoa" só a palavra GRANDE vai para trás; as pequenas ficam na frente
        if b["id"] == atras_id:
            ks = [k for k, it in enumerate(b["itens"]) if bool(it["w"]["destaque"]) == so_atras]
        else:
            ks = list(range(len(b["itens"])))
        if not ks:
            continue
        st, en = b["start"] - desloc, b["end"] - desloc
        partes = [html_palavra(b["id"], k, b["itens"][k], b["x"], b["y"], b["entrada"]) for k in ks]
        claro = " forte" if b.get("lum", 0) > 0.40 else ""
        corpo.append(f'<div id="{b["id"]}" class="clip g{claro}" data-start="{st:.3f}" data-duration="{en - st:.3f}" '
                     f'data-track-index="2">{"".join(partes)}</div>')
        for k in ks:
            it = b["itens"][k]
            w = it["w"]
            sel = f'#{b["id"]}-w{k}'
            t = max(st, w["inicio"] - desloc - 0.03)
            if TOM == "sobrio":
                d_ = 0.6 if w["destaque"] else 0.42
                js.append(f'tl.fromTo("{sel} .i",{{opacity:0,filter:"blur(7px)"}},'
                          f'{{opacity:1,filter:"blur(0px)",duration:{d_},ease:"sine.out"}},{t:.3f});')
            elif w["destaque"]:
                js.append(f'tl.fromTo("{sel} .i",{{yPercent:118,opacity:0.5,filter:"blur(6px)"}},'
                          f'{{yPercent:0,opacity:1,filter:"blur(0px)",duration:0.22,ease:"power3.out"}},{t:.3f});')
            elif b["entrada"] == "digita":
                n = len(w["tela"])
                dt = min(0.045, max(0.02, (w["fim"] - w["inicio"]) / max(1, n)))
                for c in range(n):
                    tc = t + c * dt
                    js.append(f'tl.fromTo("{sel} .c:nth-child({c + 1})",{{opacity:0}},{{opacity:1,duration:0.001}},{tc:.3f});')
                    js.append(f'tl.fromTo("{sel} .c:nth-child({c + 1}) .u",{{opacity:0}},{{opacity:1,duration:0.001}},{tc:.3f});')
                    fim_u = t + (c + 1) * dt if c < n - 1 else t + n * dt + 0.22
                    js.append(f'tl.to("{sel} .c:nth-child({c + 1}) .u",{{opacity:0,duration:0.001}},{fim_u:.3f});')
            elif b["entrada"] == "desfoca":
                js.append(f'tl.fromTo("{sel} .i",{{opacity:0,x:-22,filter:"blur(14px)"}},'
                          f'{{opacity:1,x:0,filter:"blur(0px)",duration:0.28,ease:"power2.out"}},{t:.3f});')
            elif b["entrada"] == "fade":
                js.append(f'tl.fromTo("{sel} .i",{{opacity:0,color:"{CINZA}"}},'
                          f'{{opacity:1,color:"{BRANCO}",duration:0.32,ease:"power1.out"}},{t:.3f});')
            else:
                js.append(f'tl.fromTo("{sel} .i",{{yPercent:118}},{{yPercent:0,duration:0.19,ease:"power3.out"}},{t:.3f});')
        ts = b["saida_t"] - desloc
        if b["saida"] == "borrao":
            for k in ks:
                js.append(f'tl.fromTo("#{b["id"]}-w{k} .i",{{x:0,scaleX:1,opacity:1,filter:"blur(0px)"}},'
                          f'{{x:70,scaleX:1.75,opacity:0,filter:"blur(9px)",duration:0.22,ease:"power2.in",'
                          f'immediateRender:false}},{ts + 0.03 * k:.3f});')
        elif b["saida"] == "some":
            dy, dd = (0, 0.3) if TOM == "sobrio" else (-16, 0.2)
            js.append(f'tl.fromTo("#{b["id"]} .i",{{y:0,opacity:1}},{{y:{dy},opacity:0,duration:{dd},ease:"power1.in",'
                      f'immediateRender:false}},{ts:.3f});')
    if not so_atras:
        for j, (rid, t, d) in enumerate(riscos):
            corpo.append(riscos_html(rid, t, d, 17 + j))
            js.append(f'tl.fromTo("#{rid}-in",{{xPercent:-22}},{{xPercent:24,duration:{d:.3f},ease:"none"}},{t:.3f});')
        if preto_inicio > 0:
            corpo.append(f'<div id="preto0" class="clip fx preto" data-start="0" data-duration="{preto_inicio:.3f}" '
                         f'data-track-index="4"></div>')
        if pisca:
            a, d = pisca
            a = round(a * FPS) / FPS - 0.008          # trava no quadro (tempo de quadro com folga de 1/4)
            corpo.append(f'<div id="pisca" class="clip fx pisca" data-start="{a:.4f}" data-duration="{d:.3f}" '
                         f'data-track-index="4"><div class="pin" id="pisca-in"></div></div>')
            nq = int(round(d * FPS))
            for q in range(nq):
                js.append(f'tl.set("#pisca-in",{{opacity:{1 if q % 2 == 0 else 0}}},{a + q / FPS:.4f});')
        for mi, (ma, mz, x0, y0, x1, y1) in enumerate(manchas or [], start=1):
            corpo.append(f'<div id="logo{mi}" class="clip fx mancha" data-start="{ma:.3f}" data-duration="{mz - ma:.3f}" '
                         f'data-track-index="3"><div class="min" style="left:{x0:.0f}px;top:{y0:.0f}px;'
                         f'width:{x1 - x0 + 60:.0f}px;height:{y1 - y0:.0f}px"></div></div>')
        for ti, tb_ in enumerate(telas_html or [], start=1):
            tid = f"tela{ti}"
            partes = []
            for k, it in enumerate(tb_["itens"]):
                partes.append(f'<div class="w" id="{tid}-w{k}" style="left:{it["x"]:.0f}px;top:{it["y"] - 0.18 * it["tam"]:.0f}px;'
                              f'font-size:{it["tam"]}px"><span class="i">{h(it["w"]["tela"])}</span></div>')
                t = max(tb_["de"], it["w"]["inicio"] - 0.03)
                js.append(f'tl.fromTo("#{tid}-w{k} .i",{{yPercent:118}},{{yPercent:0,duration:0.2,ease:"power3.out"}},{t:.3f});')
            corpo.append(f'<div id="{tid}" class="clip fx tela" data-start="{tb_["de"]:.3f}" '
                         f'data-duration="{tb_["ate"] - tb_["de"]:.3f}" data-track-index="5">{"".join(partes)}</div>')
            if TOM == "sobrio":
                js.append(f'tl.fromTo("#{tid}",{{opacity:0}},{{opacity:1,duration:0.35,ease:"sine.inOut"}},{tb_["de"]:.3f});')
                js.append(f'tl.fromTo("#{tid}",{{opacity:1}},{{opacity:0,duration:0.3,ease:"sine.inOut",immediateRender:false}},'
                          f'{tb_["ate"] - 0.3:.3f});')
        if cartao:
            a, d, txt, tam = cartao
            linhas = quebrar_cartao(txt)
            corpo.append(f'<div id="cartao" class="clip fx cartao" data-start="{a:.3f}" data-duration="{d:.3f}" '
                         f'data-track-index="5"><div class="cin" id="cartao-in"><div class="cmeio"></div>'
                         f'<div class="ctxt" style="font-size:{tam}px">{"<br>".join(h(x) for x in linhas)}</div></div>'
                         f'<div class="cscan"></div><div class="cbase"></div></div>')
            js.append(f'tl.fromTo("#cartao-in",{{scale:1}},{{scale:1.06,duration:{d:.3f},ease:"none"}},{a:.3f});')
        if fim_preto:
            a, d = fim_preto
            corpo.append(f'<div id="fimpreto" class="clip fx fim" data-start="{a:.3f}" data-duration="{d:.3f}" '
                         f'data-track-index="6"><div class="fimin" id="fimpreto-in"></div></div>')
            if TOM == "sobrio":
                js.append(f'tl.fromTo("#fimpreto-in",{{opacity:0}},{{opacity:1,duration:{3 / FPS:.3f},ease:"sine.in"}},{a:.3f});')
            else:
                js.append(f'tl.fromTo("#fimpreto-in",{{xPercent:100}},{{xPercent:0,duration:{3 / FPS:.3f},ease:"power1.in"}},{a:.3f});')
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur_comp:.3f}" data-width="{W}" data-height="{H}" data-fps="{FPS}">
{chr(10).join(corpo)}
</div>
<script src="assets/gsap.min.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""


def montar_tela(dentro: list[dict], fonte) -> list[dict]:
    """Destaque em tela cheia sobre fundo escuro: a frase dita, grande, uma palavra por vez, alinhada à esquerda.
    Palavra de ligação fica grudada na palavra seguinte ("de gestação"), a GRANDE ganha a linha dela."""
    S, LARG = 150, 720   # o navegador desenha ~4% mais largo que a medida
    for w in dentro:
        w["tam_tela"] = int(S * (1.3 if w["destaque"] else (0.6 if w["funcao"] else 1.0)))
    blocos, cur = [], []
    for w in dentro:          # pedaços: ligação + conteúdo
        cur.append(w)
        if not w["funcao"]:
            blocos.append(cur)
            cur = []
    if cur:
        if blocos:
            blocos[-1] += cur
        else:
            blocos.append(cur)

    def larg_de(ws_):
        return sum(largura(x["tela"], x["tam_tela"], fonte) for x in ws_) + 0.26 * S * (len(ws_) - 1)
    linhas, atual = [], []
    for b in blocos:
        tem_g = any(x["destaque"] for x in b)
        if tem_g:
            if atual:
                linhas.append(atual)
            linhas.append(list(b))
            atual = []
            continue
        teste = atual + b
        if atual and (len(teste) > 3 or larg_de(teste) > LARG):
            linhas.append(atual)
            atual = list(b)
        else:
            atual = teste
    if atual:
        linhas.append(atual)
    for ln in linhas:
        lg = larg_de(ln)
        if lg > LARG:
            for x in ln:
                x["tam_tela"] = int(x["tam_tela"] * LARG / lg)
    itens, y, alturas = [], 0.0, []
    for li, ln in enumerate(linhas):
        t = max(x["tam_tela"] for x in ln)
        if li:
            y += 0.90 * alturas[-1] + 0.08 * t
        alturas.append(t)
        x = 0.0
        for w in ln:
            itens.append({"w": w, "x": x, "y": y + (t - w["tam_tela"]) * 0.834, "tam": w["tam_tela"]})
            x += largura(w["tela"], w["tam_tela"], fonte) + 0.26 * t
    alt = y + 1.04 * alturas[-1]
    x0, y0 = 150.0, H * 0.46 - alt / 2
    for it in itens:
        it["x"] += x0
        it["y"] += y0
    return itens


def quebrar_cartao(txt: str) -> list[str]:
    ps = txt.split()
    if len(ps) <= 2:
        return [" ".join(ps)]
    n = 2 if len(ps) <= 5 else 3
    tam = math.ceil(len(ps) / n)
    return [" ".join(ps[i:i + tam]) for i in range(0, len(ps), tam)]


def tamanho_cartao(txt: str) -> int:
    f = ImageFont.truetype(str(FONTE), 100)
    f.set_variation_by_axes([800, 62])
    maior = max(f.getlength(x) for x in quebrar_cartao(txt))
    linhas = len(quebrar_cartao(txt))
    return int(min(170, 560 / max(1.0, maior) * 100, 520 / (0.95 * linhas)))


def renderizar_hf(proj: Path, html_nome: str, saida: Path) -> Path:
    """Camada com transparência em MOV ProRes 4444 (o render vai direto para o arquivo; a sequência de PNG
    pedia ~15 GB de reserva de disco para 60 s e o disco interno não tinha)."""
    env = {k: v for k, v in os.environ.items() if k not in SEM_CHAVES}
    saida = saida.with_suffix(".mov")
    if saida.exists():
        saida.unlink()
    cmd = ["npx", "--yes", HF, "render", str(proj), "--format", "mov", "--fps", str(FPS),
           "--output", str(saida), "--quiet", "--workers", "1"]   # 1 trabalhador = vai direto para o arquivo
    if html_nome != "index.html":
        cmd += ["-c", html_nome]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(proj))
    if r.returncode != 0 or not saida.exists():
        print(r.stdout[-3000:], r.stderr[-3000:], sep="\n", file=sys.stderr)
        erro("o render do HyperFrames falhou")
    return saida


def preparar_projeto(proj: Path) -> None:
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    for nome in ("Archivo-VF.ttf", "OFL.txt"):
        shutil.copyfile(MODELO / "assets" / "fonts" / nome, proj / "assets" / "fonts" / nome)
    for nome in ("package.json", "hyperframes.json"):
        shutil.copyfile(MODELO / nome, proj / nome)
    shutil.copyfile(MODELO / "assets" / "gsap.min.js", proj / "assets" / "gsap.min.js")


def rodar_hf(proj: Path, *args) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in SEM_CHAVES}
    return subprocess.run(["npx", "--yes", HF, *args], capture_output=True, text=True, env=env, cwd=str(proj))


# ---------------------------------------------------------------- ffmpeg
def entre(trechos) -> str:
    return "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in trechos) or "0"


def expr_por_trecho(trechos: list[tuple], idx: int) -> str:
    e = "0"
    for t in reversed(trechos):
        e = f"if(between(t,{t[0]:.3f},{t[1]:.3f}),{t[idx]:.1f},{e})"
    return e


def main() -> int:
    ap = argparse.ArgumentParser(description="Acabamento no estilo r07qxo")
    ap.add_argument("--corte", type=Path, required=True)
    ap.add_argument("--palavras", type=Path, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--ganchos", type=Path)
    ap.add_argument("--destaques")
    ap.add_argument("--plateia", default="")
    ap.add_argument("--insercoes", type=Path)
    ap.add_argument("--cartao", default="")
    ap.add_argument("--atras", default="auto")
    ap.add_argument("--pisca", default="auto")
    ap.add_argument("--claro", action="store_true", help="tom claro: pretos ~16-20/255, exposição para cima, vinheta leve (pedido do CEO para a Jéssika)")
    ap.add_argument("--tom", default="padrao", choices=("padrao", "sobrio"),
                    help="sobrio: tema delicado (luto). Palavras acendem devagar, sem risco de luz, sem pisca, sem digitação")
    ap.add_argument("--aproximar", type=float, default=1.25, help="aproximação no gancho e nas frases de destaque (1,0 desliga)")
    ap.add_argument("--medio", type=float, default=1.12, help="plano médio que alterna com o aberto nas frases comuns")
    ap.add_argument("--tela", default="", help="trechos do corte cobertos por destaque em tela cheia sobre fundo escuro, ex.: 17.2-20.4")
    ap.add_argument("--pb", default="auto", help="auto: palestrante em preto e branco em 1 frase de destaque a cada ~25 s; off desliga")
    ap.add_argument("--logo", default="auto", help="auto: tira ou escurece o logo da transmissão no canto de cima; off desliga")
    ap.add_argument("--fim-pb", default="auto", help="auto (última frase dessaturada, como a referência), off ou segundos")
    ap.add_argument("--segura-fim", type=float, default=0.45, help="segundos depois da última palavra para o texto escorrer e entrar o preto")
    ap.add_argument("--ocultar", default="")
    ap.add_argument("--nomes", default="")
    ap.add_argument("--corrigir", default="")
    ap.add_argument("--max-palavras", type=int, default=3)
    ap.add_argument("--grande", default="", help="palavra que fica GRANDE dentro da frase de destaque, ex.: câncer")
    ap.add_argument("--destaque-todas", action="store_true", help="destaque em toda vez que a palavra é dita (padrão: só a primeira)")
    ap.add_argument("--de", type=float)
    ap.add_argument("--ate", type=float)
    ap.add_argument("--trabalho", type=Path)
    ap.add_argument("--crf", type=int, default=17)
    ap.add_argument("--mover", default="", help='desloca grupos depois do posicionamento: "g075:-80,0;g012:0,-40"')
    a = ap.parse_args()
    global TOM, COR, PB, DESSAT, ACABAMENTO, ALVO_PELE
    TOM = a.tom
    if a.claro:
        COR, PB, DESSAT, ACABAMENTO, ALVO_PELE = COR_CLARO, PB_CLARO, DESSAT_CLARO, ACABAMENTO_CLARO, 0.60
    if TOM == "sobrio":
        a.pisca = "off"

    if not a.corte.exists():
        erro(f"corte não encontrado: {a.corte}")
    info = probe(a.corte)
    if (info["w"], info["h"]) != (W, H):
        erro(f"o corte precisa ser {W}x{H}; veio {info['w']}x{info['h']}")
    if not info["audio"]:
        erro("o corte não tem áudio")
    nome = a.saida.stem
    trab = (a.trabalho or TRABALHO_PADRAO / nome).resolve()
    trab.mkdir(parents=True, exist_ok=True)
    print(f"1/8 lendo entradas · temporários em {trab}", flush=True)

    ws = carregar_palavras(a.palavras)
    corte = a.corte
    audio_copia = True
    if a.de is not None or a.ate is not None:
        de = a.de or 0.0
        ate = a.ate or info["dur"]
        corte = trab / "trecho.mov"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{de}", "-i", str(a.corte), "-t", f"{ate - de}",
             "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-r", str(FPS), "-c:a", "pcm_s16le", str(corte)])
        ws = [dict(w, inicio=w["inicio"] - de, fim=w["fim"] - de) for w in ws if de <= w["inicio"] < ate - 0.05]
        audio_copia = False
        info = probe(corte)
    dur_audio = info["dur"]
    dur = dur_audio
    nomes = {chave(x) for x in a.nomes.split(",") if x.strip()}
    ocultar = {chave(x) for x in a.ocultar.split(",") if x.strip()}
    corrigir = {}
    for par in a.corrigir.split(","):
        if "=" in par:
            e, c = par.split("=", 1)
            corrigir[chave(e)] = c.strip()
    texto_na_tela(ws, nomes, ocultar, corrigir)
    destaques = ler_destaques(a.ganchos, a.destaques)
    if a.de:
        for d in destaques:
            d["t0"] = d["t0"] - a.de if d.get("t0") is not None else None
            d["t1"] = d["t1"] - a.de if d.get("t1") is not None else None
    faltou = marcar_destaques(ws, destaques, a.destaque_todas, {chave(x) for x in a.grande.split(",") if x.strip()})
    if faltou:
        print(f"   aviso: destaques não achados na fala deste corte (ficaram de fora): {', '.join(faltou)}")
    fonte = ImageFont.truetype(str(FONTE), 100)
    fonte.set_variation_by_axes(list(EIXOS))

    plateia = []
    for p in filter(None, [x.strip() for x in a.plateia.split(",")]):
        m = re.match(r"^([\d.]+)\s*-\s*([\d.]+)$", p)
        if not m:
            erro(f"trecho de plateia inválido: {p} (use 12.3-14.1)")
        plateia.append((float(m.group(1)), float(m.group(2))))
    insercoes = []
    if a.insercoes:
        for ins in json.loads(a.insercoes.read_text(encoding="utf-8")):
            insercoes.append({"em": float(ins["em"]), "dur": float(ins["dur"]), "arquivo": Path(ins["arquivo"]),
                              "inicio": float(ins["inicio"]), "modo": ins.get("modo", "faixas"),
                              "x": float(ins.get("x", 0.5))})
    sem_rosto = plateia + [(i["em"], i["em"] + i["dur"]) for i in insercoes]
    ultimo_fim = max(w["fim"] for w in ws if not w["oculta"])
    extra = max(0.0, a.segura_fim - (dur_audio - ultimo_fim))
    extra = math.ceil(extra * FPS) / FPS
    dur = dur_audio + extra          # o vídeo pode passar do áudio: o último quadro fica parado e vai para o preto

    # ------------------------------------------------ 2. imagem do corte: rosto, juntas, logo, plano de câmera
    print("2/8 medindo rosto, juntas e logo da transmissão; plano de aproximação", flush=True)
    rostos = medir_rostos(corte, dur)
    juntas = achar_juntas(corte, dur)
    logos = achar_logo(corte) if a.logo != "off" else []
    telas = []
    for p in filter(None, [x.strip() for x in a.tela.split(",")]):
        m = re.match(r"^([\d.]+)\s*-\s*([\d.]+)$", p)
        if not m:
            erro(f"--tela inválido: {p} (use 17.2-20.4)")
        telas.append((float(m.group(1)), float(m.group(2))))
    cam = plano_camera(ws, rostos, logos, dur, a.aproximar, a.medio, sem_rosto + telas)
    rostos_z = []
    for r in rostos:
        t, x0, y0, x1, y1 = r
        sg = next((c for c in cam if c["de"] <= t < c["ate"]), None)
        if sg and x0 is not None and sg["z"] > 1.0:
            z, X, Y = sg["z"], sg["X"], sg["Y"]
            x0, x1, y0, y1 = x0 * z - X, x1 * z - X, y0 * z - Y, y1 * z - Y
        rostos_z.append((t, x0, y0, x1, y1))
    # preto e branco no palestrante em momento de impacto (a fonte não tem plateia: respiro visual honesto)
    pb_trechos = []
    if a.pb == "auto":
        cands = [c for c in cam if c["tipo"] == "destaque" and c["de"] > 3.5 and c["ate"] < dur - 3.0
                 and c["ate"] - c["de"] >= 1.0 and not any(p < c["ate"] and c["de"] < q for p, q in telas)]
        n = max(1, int(round(dur / 25)))
        alvo_t = [dur * (k + 1) / (n + 1) for k in range(n)]
        for t in alvo_t:
            livres = [c for c in cands if all(abs(c["de"] - x[0]) > 12 for x in pb_trechos)]
            if livres:
                c = min(livres, key=lambda c: abs((c["de"] + c["ate"]) / 2 - t))
                pb_trechos.append((c["de"], c["ate"]))
        pb_trechos.sort()
    elif a.pb not in ("off", "0", ""):
        for p in filter(None, [x.strip() for x in a.pb.split(",")]):
            m = re.match(r"^([\d.]+)\s*-\s*([\d.]+)$", p)
            if not m:
                erro(f"--pb inválido: {p} (use auto, off ou 30.2-32.0)")
            pb_trechos.append((float(m.group(1)), float(m.group(2))))

    # ------------------------------------------------ 3. base: aproximação + cor + inserções
    print("3/8 cor e base (aproximações, preto e branco de impacto, logo escurecido)", flush=True)
    base = trab / "base.mov"
    ins_args, fc = [], []
    pad = f",tpad=stop_mode=clone:stop_duration={extra:.4f}" if extra > 0 else ""
    niveis_z = sorted({c["z"] for c in cam if c["z"] > 1.0})
    fc.append(f"[0:v]fps=30{pad},format=yuv444p,split={1 + len(niveis_z)}" + "".join(f"[v{i}]" for i in range(1 + len(niveis_z))))
    atual_v = "v0"
    for i, z in enumerate(niveis_z, start=1):
        segs = [(c["de"], c["ate"], c["X"], c["Y"]) for c in cam if c["z"] == z]
        zw, zh = int(round(W * z / 2) * 2), int(round(H * z / 2) * 2)
        fc.append(f"[v{i}]scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:x='{expr_por_trecho(segs, 2)}':"
                  f"y='{expr_por_trecho(segs, 3)}'[vz{i}]")
        fc.append(f"[{atual_v}][vz{i}]overlay=enable='{entre([(x[0], x[1]) for x in segs])}'[vm{i}]")
        atual_v = f"vm{i}"
    fc.append(f"[{atual_v}]null[vzz]")
    t_pb = None
    if a.fim_pb == "auto":
        frases = [w["inicio"] for i, w in enumerate(ws) if not w["oculta"] and (i == 0 or ws[i - 1]["fecha"])]
        boas = [t for t in frases if t >= 0.6 * dur_audio and ultimo_fim - t >= 1.5]
        t_pb = boas[-1] - 0.08 if boas else None
    elif a.fim_pb not in ("off", "0", ""):
        t_pb = max(0.0, ultimo_fim - float(a.fim_pb))
    escuros = trechos_escuros(corte)
    ult = "vzz"
    g_rosto = exposicao_rosto(corte, rostos)
    if g_rosto > 1.0:
        print(f"   rosto escuro na fonte: exposição levantada (gama {g_rosto}) antes da cor", flush=True)
        fc.append(f"[{ult}]eq=gamma={g_rosto}[vexp]")
        ult = "vexp"
    for i, (ea, eb, eg) in enumerate(escuros):
        fc.append(f"[{ult}]eq=gamma={eg}:enable='between(t,{ea:.2f},{eb:.2f})'[ve{i}]")
        ult = f"ve{i}"
    fc.append(f"[{ult}]split=3[c0][c1][c2]")
    fc.append(f"[c0]{COR}[cc]")
    fc.append(f"[c1]{PB}[cp]")
    fc.append(f"[c2]{DESSAT}[cd]")
    fc.append(f"[cc][cp]overlay=enable='{entre(plateia + pb_trechos)}'[k1]")
    if t_pb is not None:
        k = f"clip((T-{t_pb:.3f})/0.25\\,0\\,1)"   # fusão de ~6 quadros, como em 60,9 s da referência
        fc.append(f"[k1][cd]blend=all_expr='A*(1-{k})+B*{k}'[k2]")
    else:
        fc.append("[cd]nullsink")
        fc.append("[k1]null[k2]")
    ultimo = "k2"
    n_in = 1
    for c in cam:   # logo que o enquadramento não conseguiu tirar: escurecido como uma janela de cor
        if c.get("logo_tela") and False:   # trocado pelas manchas por tempo na camada (logo_manchas)
            png = trab / f"logo_{n_in:02d}.png"
            mascara_logo(c["logo_tela"], png)
            ins_args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(png)]
            fc.append(f"[{n_in}:v]format=rgba[lg{n_in}]")
            fc.append(f"[{ultimo}][lg{n_in}]overlay=format=auto:enable='between(t,{c['de']:.3f},{c['ate']:.3f})'[kl{n_in}]")
            ultimo = f"kl{n_in}"
            n_in += 1
    for ins in insercoes:
        n = n_in
        if not ins["arquivo"].exists():
            erro(f"inserção: arquivo não encontrado {ins['arquivo']}")
        ins_args += ["-ss", f"{ins['inicio']:.3f}", "-t", f"{ins['dur'] + 0.1:.3f}", "-i", str(ins["arquivo"])]
        if ins["modo"] == "faixas":
            g = (f"[{n}:v]fps=30,scale=1080:-2:flags=lanczos,scale=1210:640:force_original_aspect_ratio=increase,"
                 f"crop=1080:640,split=3[f{n}a][f{n}b][f{n}c];[f{n}a][f{n}b][f{n}c]vstack=3")
        else:
            g = (f"[{n}:v]fps=30,crop=ih*9/16:ih:(iw-ih*9/16)*{ins['x']:.3f}:0,scale={W}:{H}:flags=lanczos")
        fc.append(f"{g},format=yuv444p,{PB},setpts=PTS-STARTPTS+{ins['em']:.3f}/TB[i{n}]")
        fc.append(f"[{ultimo}][i{n}]overlay=eof_action=pass:enable='between(t,{ins['em']:.3f},{ins['em'] + ins['dur']:.3f})'[ki{n}]")
        ultimo = f"ki{n}"
        n_in += 1
    fc.append(f"[{ultimo}]format=yuv420p[out]")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(corte), *ins_args, "-filter_complex", ";".join(fc),
         "-map", "[out]", "-an", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "10", "-preset", "fast",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(base)])

    # ------------------------------------------------ 4. texto: grupos, posição, tempos
    print("4/8 texto: grupos, tamanhos e posição perto da pessoa", flush=True)
    grupos = agrupar(ws, a.max_palavras)
    blocos = montar_grupos(grupos, fonte)
    lq = ler_quadros(base, 5, 240, 427).astype(np.float32) / 255.0
    luz = (0.2126 * lq[..., 0] + 0.7152 * lq[..., 1] + 0.0722 * lq[..., 2])
    posicionar(blocos, rostos_z, luz, 5, sem_rosto)
    # 01/12/2026: --mover "g075:-80,0" desloca um grupo (o leitor do portão juntou a palavra com folhas claras do
    # fundo e mediu a caixa fora da zona). Fica preso à zona segura com a mesma folga do posicionar.
    for item in filter(None, [x.strip() for x in (a.mover or "").split(";")]):
        mm = re.match(r"^(g\d+)\s*:\s*(-?\d+)\s*,\s*(-?\d+)$", item)
        if not mm:
            erro(f'--mover espera "g075:-80,0" (separe vários com ;), veio "{item}"')
        for gi, b in enumerate(blocos):
            if b.get("id", f"g{gi + 1:03d}") == mm.group(1) and "x" in b:
                b["x"] = float(min(max(b["x"] + int(mm.group(2)), ZONA[0] + 18), ZONA[2] - 18 - b["larg"]))
                b["y"] = float(min(max(b["y"] + int(mm.group(3)), ZONA[1] + 40), ZONA[3] - 45 - b["alt"]))
                print(f"   grupo {mm.group(1)} movido para x {b['x']:.0f}, y {b['y']:.0f}", flush=True)

    cartao = None
    if a.cartao:
        m = re.match(r"^([\d.]+)\s*-\s*([\d.]+)$", a.cartao.strip())
        if not m:
            erro("--cartao precisa de um trecho, ex.: 8.2-10.4 (o texto é a fala desse trecho)")
        ca, cb = float(m.group(1)), float(m.group(2))
        dentro = [w for w in ws if ca - 0.05 <= w["inicio"] and w["fim"] <= cb + 0.05 and not w["oculta"]]
        if not dentro:
            erro("--cartao: não há fala nesse trecho")
        txt = " ".join(w["tela"].rstrip("?") for w in dentro)
        a0, a1 = dentro[0]["inicio"] - 0.05, min(dur, dentro[-1]["fim"] + 0.45)
        cartao = (a0, a1 - a0, txt, tamanho_cartao(txt))
        for b in blocos:
            if a0 - 0.05 <= b["inicio"] and b["fim"] <= a1 + 0.05:
                b["suprimido"] = True
        print(f"   cartão {a0:.2f}-{a1:.2f}: \"{txt}\"")
    telas_html = []
    for ta, tb in telas:
        dentro = [w for w in ws if ta - 0.05 <= w["inicio"] < tb and not w["oculta"]]
        if not dentro:
            erro(f"--tela {ta}-{tb}: não há fala nesse trecho")
        for b in blocos:
            nd = sum(1 for w in b["palavras"] if ta - 0.05 <= w["inicio"] < tb)
            if nd * 2 >= len(b["palavras"]):
                b["suprimido"] = True
        telas_html.append({"de": ta, "ate": tb, "itens": montar_tela(dentro, fonte)})
        print(f"   tela cheia {ta:.2f}-{tb:.2f}: \"{' '.join(w['tela'] for w in dentro)}\"")
    blocos_vis = [b for b in blocos if not b.get("suprimido")]
    cronometrar(blocos_vis, dur, None)
    for b in blocos_vis:   # nenhum grupo atravessa a tela cheia
        for ta, tb in telas:
            if b["start"] < ta < b["end"]:
                b["end"], b["saida"], b["saida_t"] = ta, "corte", ta

    # pisca preto na primeira pergunta
    pisca = None
    if a.pisca == "auto":
        for w in ws:
            if w["tela"].endswith("?") and w["inicio"] > 1.5 and not any(p <= w["inicio"] <= q for p, q in sem_rosto + telas):
                pisca = (w["inicio"] + 0.06, 0.5)
                break
    elif re.match(r"^\d+(?:[.,]\d+)?$", a.pisca.strip()):
        # 01/12/2026: pisca no tempo dado (s no corte), para escolher a pergunta forte em vez da 1ª pergunta
        pisca = (float(a.pisca.strip().replace(",", ".")), 0.5)
    # riscos de luz: abertura, cartão, entrada/saída de inserções e juntas grandes (1 a cada ~12 s)
    PRETO0, RD = 0.10, 4 / FPS
    riscos = [("r00", PRETO0, RD)] if TOM != "sobrio" else []
    marcas = []
    if cartao:
        marcas += [cartao[0] - RD / 2, cartao[0] + cartao[1] - RD / 2]
    for ins in insercoes:
        marcas += [ins["em"] - RD / 2]
    for ta, tb in telas:
        marcas += [ta - RD, tb]
    grandes = sorted([j for j in juntas if j[1] > 16], key=lambda j: -j[1])
    for t, _ in grandes:
        if all(abs(t - m) > 10 for m in marcas + [0]) and 2.0 < t < dur - 1.5 and \
                not any(p - 0.3 < t < q + 0.3 for p, q in telas):
            marcas.append(t - RD / 2)
    for k, t in enumerate(sorted(marcas), start=1):
        if TOM == "sobrio" or (pisca and abs(t - pisca[0]) < 0.8):
            continue
        riscos.append((f"r{k:02d}", max(0.0, t), RD))
    fim_preto = None
    if dur - ultimo_fim >= 0.30:
        # limpada para o preto nos últimos 5 quadros: 3 de limpada + 2 pretos (o portão barra preto de 0,08 s ou mais)
        tfp = round((dur - 5 / FPS) * FPS) / FPS - 0.008
        fim_preto = (tfp, dur - tfp)

    # texto atrás da pessoa (1 por vídeo)
    atras_id = None
    if a.atras != "off":
        cand = [b for b in blocos_vis if b["tem_g"] and b["face"] and 0.9 <= b["end"] - b["start"] <= 3.0
                and not any(re.search(r"\d", w["tela"]) for w in b["palavras"] if w["destaque"])   # número não vai atrás
                and not any(p < b["end"] and b["start"] < q for p, q in sem_rosto + telas)
                and not (cartao and cartao[0] < b["end"] and b["start"] < cartao[0] + cartao[1])]
        if a.atras != "auto":
            cand = [b for b in cand if any(chave(w["tela"]) == chave(a.atras) for w in b["palavras"])]
        if cand:
            atras_cands = sorted(cand, key=lambda b: -(b["end"] - b["start"]))[:3]
            atras_id = atras_cands[0]["id"]

    pessoa_mov, fundo_pngs, atras_janela = None, None, None
    if atras_id:
        atras_id = None
        for b in atras_cands:
            ja, jb = max(0.0, b["start"] - 0.05), min(dur, b["end"] + 0.05)
            print(f"   texto atrás da pessoa: \"{' '.join(w['tela'] for w in b['palavras'])}\" ({ja:.2f}-{jb:.2f} s); "
                  f"recortando a pessoa (uns 20 s por segundo de vídeo)", flush=True)
            clip = trab / "atras_base.mp4"
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ja:.3f}", "-i", str(base), "-t", f"{jb - ja:.3f}",
                 "-c:v", "libx264", "-crf", "10", "-preset", "fast", str(clip)])
            pm = trab / "atras_pessoa.mov"
            r = rodar_hf(trab, "remove-background", str(clip), "-o", str(pm))
            if r.returncode != 0 or not pm.exists():
                print("   aviso: o recorte falhou", flush=True)
                continue
            posicionar_atras(b, pm, ja, jb)
            if b["oclusao"] < 0:
                print("   aviso: a pessoa tapava demais (ou de menos) a palavra; tento o próximo destaque", flush=True)
                continue
            print(f"   palavra GRANDE atrás da pessoa: {b['oclusao']:.0%} dela coberta (o miolo)", flush=True)
            atras_id, pessoa_mov, atras_janela = b["id"], pm, (ja, jb)
            break
        if not atras_id:
            print("   sem destaque atrás da pessoa neste vídeo (todos ficam na frente)", flush=True)

    plano = {"corte": str(a.corte), "duracao": dur, "destaques": destaques, "destaques_faltando": faltou,
             "juntas": juntas, "camera": cam, "pb_trechos": pb_trechos, "telas": telas, "pisca": pisca, "riscos": riscos, "cartao": cartao,
             "atras": atras_id, "fim_preto": fim_preto,
             "grupos": [{"id": b["id"], "texto": " ".join(w["tela"] for w in b["palavras"]),
                         "niveis": [w["nivel"] for w in b["palavras"]], "estilo": b["estilo"],
                         "entrada": b.get("entrada"), "saida": b.get("saida"), "inicio": round(b.get("start", b["inicio"]), 3),
                         "fim": round(b.get("end", b["fim"]), 3), "x": round(b["x"]), "y": round(b["y"]),
                         "larg": round(b["larg"]), "alt": round(b["alt"]), "suprimido": bool(b.get("suprimido"))}
                        for b in blocos]}
    (trab / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")

    # ------------------------------------------------ 5. HyperFrames
    print("5/8 HyperFrames: escrevendo e conferindo a camada de texto", flush=True)
    proj = trab / "hf"
    preparar_projeto(proj)
    manchas = logo_manchas(logos, cam, rostos_z, dur) if logos else []
    (proj / "index.html").write_text(gerar_html(blocos_vis, dur, riscos, pisca, cartao, PRETO0, fim_preto, atras_id,
                                                telas_html=telas_html, manchas=manchas), encoding="utf-8")
    lint = rodar_hf(proj, "lint")
    (trab / "hf_lint.txt").write_text(lint.stdout + lint.stderr, encoding="utf-8")
    if lint.returncode != 0:
        print(lint.stdout[-2500:], lint.stderr[-1500:], sep="\n")
        erro("o lint do HyperFrames reprovou a camada de texto (veja hf_lint.txt)")
    print("6/8 HyperFrames: render da camada (quadros com transparência)", flush=True)
    pngs = renderizar_hf(proj, "index.html", trab / "camada")
    if atras_id and pessoa_mov:
        ja, jb = atras_janela
        (proj / "fundo.html").write_text(gerar_html(blocos_vis, dur, [], None, None, 0, None, atras_id,
                                                    so_atras=True, desloc=ja, dur_comp=jb - ja), encoding="utf-8")
        fundo_pngs = renderizar_hf(proj, "fundo.html", trab / "camada_fundo")

    # ------------------------------------------------ 7. composição final
    print("7/8 juntando tudo e exportando (H.264, CRF %d, áudio copiado)" % a.crf, flush=True)
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    entradas = ["-i", str(base), "-i", str(corte),
                "-i", str(pngs)]
    fc = ["[0:v]format=rgba[b0]"]
    atual = "b0"
    if fundo_pngs and pessoa_mov:
        ja, jb = atras_janela
        entradas += ["-i", str(fundo_pngs),
                     "-i", str(pessoa_mov)]
        fc.append(f"[3:v]setpts=PTS-STARTPTS+{ja:.3f}/TB[fd]")
        fc.append(f"[4:v]format=rgba,setpts=PTS-STARTPTS+{ja:.3f}/TB[ps]")
        fc.append(f"[{atual}][fd]overlay=eof_action=pass:enable='between(t,{ja:.3f},{jb:.3f})'[b1]")
        fc.append(f"[b1][ps]overlay=eof_action=pass:enable='between(t,{ja:.3f},{jb - 0.5 / FPS:.3f})'[b2]")
        atual = "b2"
    fc.append(f"[{atual}][2:v]overlay=eof_action=pass,format=yuv420p,{ACABAMENTO},format=yuv420p[out]")
    run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(fc),
         "-map", "[out]", "-map", "1:a", *(["-c:a", "copy"] if audio_copia else ["-c:a", "aac", "-b:a", "320k"]), "-t", f"{dur:.3f}",
         "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-movflags", "+faststart", str(a.saida)])

    # ------------------------------------------------ 8. resumo
    s = probe(a.saida)
    print(f"8/8 pronto: {a.saida} · {s['w']}x{s['h']} · {s['fps']:.0f} qps · {s['dur']:.2f} s")
    print(f"   grupos de texto: {len(blocos_vis)} · destaques GRANDES: "
          f"{sum(1 for b in blocos_vis for w in b['palavras'] if w['destaque'])} · riscos de luz: {len(riscos)} · "
          f"pisca: {'sim' if pisca else 'não'} · cartão: {'sim' if cartao else 'não'} · "
          f"atrás da pessoa: {'sim' if atras_id else 'não'} · aproximações: {sum(1 for c in cam if c['z'] > 1.0)} de {len(cam)} frases · "
          f"preto e branco: {len(pb_trechos)} · tela cheia: {len(telas)} · logo escurecido: {len(manchas)} trecho(s)")
    print(f"   plano: {trab / 'plano.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
