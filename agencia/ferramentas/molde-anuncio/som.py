# Som: voz com compressão leve + poucos efeitos maduros + loudnorm em duas passadas (-14 LUFS, pico até -1 dBTP).
# Efeitos: SÓ os sons do CEO (catálogo em ferramentas/sfx-ceo, regra de 24/11/2026), só os marcados "maduro".
# Gera também a voz e os efeitos em WAV separados, no nível do final.
import hashlib, json, subprocess
from pathlib import Path
import numpy as np
from comum import Erro, sh

CATALOGO = Path("/Volumes/HD 1TB/Agencia IA Dream/ferramentas/sfx-ceo/catalogo.json")
# tipo: (sons do catálogo em ordem de preferência, dB abaixo da voz no pico, antes do pico, depois do pico, ajuste no tempo)
TIPOS = {
    # Níveis pelo exemplo do CEO (24/11/2026, "video edu avatqr 2"): efeito AUDÍVEL, pico ~6 a 10 dB acima da voz média
    # (aqui medido contra o pico da voz). Antes era 11 a 17 dB abaixo e o CEO refez mais alto.
    "grave":    (["cinematic-boom-sound-effect", "pack-41", "pack-34", "pack-16", "pack-49"], 0, 0.25, 1.4, 0.0),   # prova / número
    "batida":   (["pack-49", "pack-16", "pack-45", "pack-13", "pack-34"], 0, 0.20, 1.2, -0.05),                      # hit com cauda
    "ar":       (["pack-18", "pack-46", "pack-28"], 0, 0.50, 0.50, 0.0),                                             # troca grande
    "entrada":  (["pack-27", "pack-38", "pack-44", "pack-35", "pack-43", "swoosh"], -2, 0.30, 0.30, 0.0),           # cada balão/cartão/item que entra
    "destaque": (["beep-nextel"], -2, 0.10, 0.30, 0.0),                                                           # palavra-chave grande (o CEO usou em VALORIZADO)
    "abertura": (["riser-1"], 2, 0.10, 0.60, 0.0),                                                               # começo de cena de texto
    "cartao":   (["pack-12", "pack-35", "swoosh"], 0, 2.20, 0.25, 0.0),          # swell reverso (pack-12) ou swoosh chegando no cartão
}
_PICO = {}; _CAT = None


def catalogo():
    global _CAT
    if _CAT is None:
        if not CATALOGO.exists(): raise Erro(f"não achei o catálogo de sons do CEO: {CATALOGO}")
        _CAT = {x["nome"]: x for x in json.loads(CATALOGO.read_text(encoding="utf-8")) if x.get("maduro")}
    return _CAT


def pico(f):
    """Tempo (s) e nível (dBFS, RMS de 50 ms) do ponto mais forte do arquivo."""
    if f in _PICO: return _PICO[f]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32); n = 2400
    rms = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, max(1, len(x) - n), n // 2)])
    j = int(np.argmax(rms)); _PICO[f] = (float(j * (n // 2) / 48000 + 0.025), float(20 * np.log10(rms[j] + 1e-9)))
    return _PICO[f]


def _escolhe(tipo, semente, k, pedido=None):
    cat = catalogo()
    if pedido:
        if pedido not in cat: raise Erro(f"som '{pedido}' não está no catálogo do CEO (ou não é maduro)")
        return pedido
    ops = [n for n in TIPOS[tipo][0] if n in cat]
    if not ops: raise Erro(f"nenhum som maduro do tipo '{tipo}' no catálogo do CEO")
    h = int(hashlib.sha1(f"{semente}:{tipo}".encode()).hexdigest(), 16)     # varia entre criativos, fixo no mesmo criativo
    return ops[(h + k) % len(ops)]


def eventos(rot, FT, fim, tem_cta, avisos=None):
    from cenas import palavra_seq
    ev = []; avisos = avisos if avisos is not None else []; semente = rot.get("id") or rot.get("nome_saida", ""); usados = {}
    for s in rot.get("sons") or []:
        tp = s.get("tipo", "grave")
        if tp not in TIPOS or tp == "cartao": raise Erro(f"som '{tp}' não existe (grave, batida, ar, entrada, destaque, abertura)")
        F = FT[int(s["fala"])]
        if s.get("palavra"):
            try:
                t, j = palavra_seq(FT, int(s["fala"]), s["palavra"])
                if j != int(s["fala"]): avisos.append(f"som '{s['palavra']}': achado na fala {j}, não na {s['fala']}")
            except Erro:
                avisos.append(f"som '{s['palavra']}' não achado na fala {s['fala']}: pulei esse som"); continue
        else:
            t = F["ini"]
        k = usados.get(tp, 0); usados[tp] = k + 1
        ev.append(dict(tipo=tp, t=round(t + TIPOS[tp][4], 3), db=float(s.get("volume_db", 0)), auto=False, som=_escolhe(tp, semente, k, s.get("arquivo"))))
    if rot.get("sons_auto", True):
        fal = rot["falas"]
        for i in range(1, len(fal)):
            if (fal[i].get("quem") or "") != (fal[i - 1].get("quem") or "") and not any(abs(e["t"] - FT[i]["ini"]) < 1.0 for e in ev):
                k = usados.get("ar", 0); usados["ar"] = k + 1
                ev.append(dict(tipo="ar", t=FT[i]["ini"], db=0.0, auto=True, som=_escolhe("ar", semente, k)))
        if tem_cta: ev.append(dict(tipo="cartao", t=fim, db=0.0, auto=True, som=_escolhe("cartao", semente, 0)))
    return sorted(ev, key=lambda e: e["t"])


def _medir(arq, filtro=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", f"{filtro}loudnorm=I=-14:TP=-1.6:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])


def _nivel_voz(wav):
    """Nível da fala (dBFS, RMS de 50 ms, percentil 80 dos trechos com voz)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32); n = 800
    if len(x) < n: return -20.0
    rms = 20 * np.log10(np.sqrt(np.mean(x[: len(x) // n * n].reshape(-1, n) ** 2, axis=1)) + 1e-9)
    fala = rms[rms > np.percentile(rms, 30)]
    return float(np.percentile(fala, 80)) if len(fala) else -20.0


def mixar(cut, ev, dur, sdir):
    """voz_pre, efeitos_pre, mix (-14 LUFS). Devolve o ganho aplicado na normalização (para os WAV separados)."""
    sdir.mkdir(parents=True, exist_ok=True)
    voz = sdir / "voz_pre.wav"; efe = sdir / "efeitos_pre.wav"; mix = sdir / "mix.wav"; pre = sdir / "mix_pre.wav"
    sh(["ffmpeg", "-v", "error", "-y", "-i", cut, "-vn", "-af",
        f"aresample=48000,aformat=channel_layouts=stereo,acompressor=threshold=-26dB:ratio=2.5:attack=5:release=90:makeup=2dB,apad=whole_dur={dur:.3f}",
        "-t", f"{dur:.3f}", "-c:a", "pcm_f32le", voz])
    V = _nivel_voz(voz)
    if ev:
        cat = catalogo(); ins = []; fl = []; lab = []
        for j, e in enumerate(ev):
            _, abaixo, antes, depois, _ = TIPOS[e["tipo"]]; f = cat[e["som"]]["wav"]
            pk, lv = pico(f); g = (V - abaixo + e["db"]) - lv
            a0 = max(0.0, pk - antes); a1 = pk + depois; d = e["t"] - (pk - a0)
            if d < 0: a0 += -d; d = 0.0
            ln = a1 - a0; fo = min(0.3, ln / 3)
            ins += ["-i", f]; e.update(arquivo=Path(f).name, ganho_db=round(g, 1), abaixo_da_voz_db=round(abaixo - e["db"], 1), pico_no_arquivo=round(pk, 2))
            fl.append(f"[{j}:a]atrim={a0:.3f}:{a1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={max(0.05, ln - fo):.3f}:d={fo:.3f},"
                      f"aresample=48000,aformat=channel_layouts=stereo,volume={g:.1f}dB,adelay={int(d * 1000)}|{int(d * 1000)},apad=whole_dur={dur:.3f}[s{j}]")
            lab.append(f"[s{j}]")
        sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl) + f";{''.join(lab)}amix=inputs={len(lab)}:normalize=0:duration=longest[m]",
            "-map", "[m]", "-t", f"{dur:.3f}", "-c:a", "pcm_f32le", efe])
        sh(["ffmpeg", "-v", "error", "-y", "-i", voz, "-i", efe, "-filter_complex", "[0:a][1:a]amix=inputs=2:normalize=0:duration=first[m]",
            "-map", "[m]", "-c:a", "pcm_f32le", pre])
    else:
        sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{dur:.3f}", "-c:a", "pcm_f32le", efe])
        sh(["ffmpeg", "-v", "error", "-y", "-i", voz, "-c:a", "pcm_f32le", pre])
    m = _medir(pre)
    ln = (f"loudnorm=I=-14:TP=-1.6:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=json,aresample=48000")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", str(pre), "-af", ln, "-c:a", "pcm_s24le", str(mix)], capture_output=True, text=True)
    if r.returncode: raise Erro("loudnorm falhou: " + r.stderr[-800:])
    j2 = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    ganho = float(j2["output_i"]) - float(m["input_i"])
    pre.unlink(missing_ok=True)
    return dict(ganho_db=round(ganho, 2), tipo_normalizacao=j2.get("normalization_type"), entrada_lufs=float(m["input_i"]),
                saida_lufs=float(j2["output_i"]), saida_pico=float(j2["output_tp"]), nivel_voz_dbfs=round(V, 1),
                fonte_dos_efeitos=str(CATALOGO.parent))


def stems(sdir, ganho, destino_voz, destino_efe):
    """Voz e efeitos separados, no mesmo ganho do final (somados no Premiere = o som do vídeo)."""
    for a, b in ((sdir / "voz_pre.wav", destino_voz), (sdir / "efeitos_pre.wav", destino_efe)):
        sh(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"volume={ganho:.2f}dB", "-c:a", "pcm_s24le", "-ar", "48000", b])
        a.unlink(missing_ok=True)
