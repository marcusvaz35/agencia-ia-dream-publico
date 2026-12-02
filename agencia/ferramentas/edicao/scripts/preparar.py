#!/usr/bin/env python3
"""edit-preparar: inventário + transcrição por palavra + silêncios + notas faladas.

Uso: preparar.py <pasta-do-video> <arquivo-de-video-ou-audio> [--modelo CAMINHO.bin] [--lingua pt] [--termos "Cheirin Bão,Edits"]
Escreve em <pasta>/_CLAUDE/transcricao/: audio16k.wav, palavras.json (ms por palavra), frases.txt (por frase, com pausas) e
atualiza os blocos midia / transcricao / notas_edicao do estado (projeto.json). Não altera o arquivo de origem.
Corrige "Xerimbom/Xeirinbam" -> "Cheirin Bão". Ignora alucinações do Whisper em silêncio ("Obrigado.").
"""
import json
import re
import subprocess
import sys
from pathlib import Path

MODELO = str(Path.home() / "Library/Application Support/legendas/models/ggml-large-v3-turbo-q5_0.bin")
CORRECOES = [(r"\b[Xx]e?ri?n?b[ao]m\b", "Cheirin Bão"), (r"\b[Xx]eirinb[ao]m\b", "Cheirin Bão"), (r"\b[Xx]erimb[ao]m\b", "Cheirin Bão")]
ALUCINACOES = {"obrigado.", "obrigado", "legendas pela comunidade amara.org"}


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(map(str, cmd))[:200]}\n{r.stderr[-800:]}")
    return r.stdout


def inventario(arq):
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", arq]))
    v = next((s for s in j["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    inv = {"arquivo": str(arq), "duracao": round(float(j["format"]["duration"]), 3), "tem_audio": a is not None}
    if v:
        num, den = (v.get("r_frame_rate", "0/1").split("/") + ["1"])[:2]
        avg = v.get("avg_frame_rate", "0/1").split("/")
        fps = float(num) / float(den) if float(den) else 0
        inv.update(largura=v["width"], altura=v["height"], fps=round(fps, 3), codec=v["codec_name"],
                   color_transfer=v.get("color_transfer", "desconhecido"))
        try:
            fps_avg = float(avg[0]) / float(avg[1])
            inv["vfr"] = abs(fps_avg - fps) > 0.5
        except Exception:
            inv["vfr"] = False
        inv["alertas"] = []
        if inv["color_transfer"] in ("smpte2084", "arib-std-b67"):
            inv["alertas"].append("HDR: converter para SDR bt709 antes de editar")
        if inv["vfr"]:
            inv["alertas"].append("taxa de quadros variável (VFR)")
    return inv


def corrigir(t):
    for pad, rep in CORRECOES:
        t = re.sub(pad, rep, t)
    return t


def palavras(wav, modelo, lingua, termos):
    base = wav.with_suffix("")
    cmd = ["whisper-cli", "-m", modelo, "-f", str(wav), "-l", lingua, "-ml", "1", "-sow", "-oj", "-of", str(base)]
    if termos:
        cmd += ["--prompt", "Termos: " + ", ".join(termos) + "."]
    sh(cmd)
    d = json.loads(Path(str(base) + ".json").read_text(encoding="utf-8"))
    ws = []
    for s in d["transcription"]:
        t = s["text"].strip()
        if not t:
            continue
        ws.append({"p": corrigir(t), "ini": s["offsets"]["from"] / 1000, "fim": s["offsets"]["to"] / 1000})
    return ws


def silencios_audio(wav, db=-45, dur=1.0):
    """Trechos de silêncio REAL do áudio (ffmpeg silencedetect): o Whisper inventa palavras ali."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", f"silencedetect=n={db}dB:d={dur}", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(ini, fim + [1e9] * (len(ini) - len(fim))))


def sem_alucinacao(ws, sil):
    """Remove palavras cujo meio cai dentro de silêncio real de áudio."""
    return [w for w in ws if not any(a <= (w["ini"] + w["fim"]) / 2 <= b for a, b in sil)]


def frases(ws, pausa=0.35):
    """Agrupa palavras em frases por pontuação final ou pausa."""
    fr, cur = [], []
    for i, w in enumerate(ws):
        cur.append(w)
        prox = ws[i + 1] if i + 1 < len(ws) else None
        fim = bool(re.search(r"[.!?…]$", w["p"])) or (prox and prox["ini"] - w["fim"] >= pausa) or prox is None
        if fim:
            txt = " ".join(x["p"] for x in cur)
            if txt.strip().lower() not in ALUCINACOES:
                fr.append({"ini": cur[0]["ini"], "fim": cur[-1]["fim"], "texto": txt,
                           "pausa_depois": round((prox["ini"] - w["fim"]) if prox else 0, 2)})
            cur = []
    # frases curtas (<= 3 palavras) isoladas por >= 5 s de pausa dos dois lados: quase sempre alucinação do Whisper
    ok = []
    for i, f in enumerate(fr):
        antes = f["ini"] - fr[i - 1]["fim"] if i else 99
        curta = len(f["texto"].split()) <= 3 or len(set(f["texto"].lower().split())) <= 2
        if curta and f["pausa_depois"] >= 5 and antes >= 5 and i > 0:
            continue
        ok.append(f)
    return ok


def notas(fr):
    out, aberta = [], None
    for f in fr:
        t = f["texto"].lower()
        if aberta is None and re.search(r"nota de edi[cç][aã]o", t):
            aberta = {"ini": f["ini"], "texto": f["texto"]}
        if aberta is not None and re.search(r"fim da nota", t):
            out.append({"id": f"n{len(out) + 1:02d}", "ini": aberta["ini"], "fim": f["fim"],
                        "texto": aberta["texto"] + " … " + f["texto"] if f["texto"] != aberta["texto"] else f["texto"],
                        "confianca": "alta"})
            aberta = None
    if aberta is not None:
        out.append({"id": f"n{len(out) + 1:02d}", "ini": aberta["ini"], "fim": None, "texto": aberta["texto"],
                    "confianca": "baixa (sem 'fim da nota')"})
    return out


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    pasta, arq = Path(a[0]), a[1]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    modelo, lingua = opt("--modelo", MODELO), opt("--lingua", "pt")
    termos = [t.strip() for t in opt("--termos", "Cheirin Bão, Edits, HyperFrames").split(",") if t.strip()]
    est = pasta / "_CLAUDE" / "projeto.json"
    if not est.exists():
        sys.exit("Sem _CLAUDE/projeto.json. Rode primeiro: estado.py <pasta> init …")
    dest = pasta / "_CLAUDE" / "transcricao"
    dest.mkdir(parents=True, exist_ok=True)
    inv = inventario(arq)
    wav = dest / "audio16k.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", arq, "-vn", "-ar", "16000", "-ac", "1", str(wav)])
    ws = palavras(wav, modelo, lingua, termos)
    n_antes = len(ws)
    ws = sem_alucinacao(ws, silencios_audio(wav))
    fr = frases(ws)
    (dest / "palavras.json").write_text(json.dumps(ws, ensure_ascii=False), encoding="utf-8")
    linhas = []
    for f in fr:
        mm, ss = divmod(f["ini"], 60)
        linhas.append(f"[{int(mm):02d}:{ss:05.2f}] {f['texto']}" + (f"  (pausa {f['pausa_depois']} s)" if f["pausa_depois"] >= 0.3 else ""))
    (dest / "frases.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    # silêncios (> 0,3 s) a partir das palavras
    # NOTA: o whisper-cli devolve palavras coladas (fim = início da próxima), então as pausas vêm do ÁUDIO, não das palavras.
    sil = [{"ini": round(a, 2), "fim": round(b, 2)} for a, b in silencios_audio(wav, db=-35, dur=0.25) if b < 1e8]
    nts = notas(fr)
    d = json.loads(est.read_text(encoding="utf-8"))
    d["midia"] = inv
    d["transcricao"] = {"palavras": "_CLAUDE/transcricao/palavras.json", "frases": "_CLAUDE/transcricao/frases.txt",
                        "n_palavras": len(ws), "n_frases": len(fr), "silencios": sil,
                        "buracos_para_retranscrever": [], "modelo": Path(modelo).name}
    d["notas_edicao"] = nts
    if d.get("tipo") == "react" and fr and fr[0]["ini"] < 1.0:
        d["fala_abertura"] = {"ini": fr[0]["ini"], "fim": fr[0]["fim"], "texto": fr[0]["texto"]}
    est.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"duração {inv['duracao']} s · {inv.get('largura')}x{inv.get('altura')} {inv.get('fps')} fps · {inv.get('color_transfer')} · alertas: {inv.get('alertas')}")
    print(f"{n_antes - len(ws)} palavras removidas por estarem em silêncio real do áudio (alucinação do Whisper)")
    print(f"{len(ws)} palavras, {len(fr)} frases, {len(sil)} silêncios > 0,3 s, {len(nts)} notas de edição")
    if "fala_abertura" in d:
        print("fala_abertura:", d["fala_abertura"])
    print("Próximo: procurar trechos com som e sem palavra (retranscrever sem contexto) e fechar a etapa: estado.py <pasta> --etapa preparar=concluido")


if __name__ == "__main__":
    main()
