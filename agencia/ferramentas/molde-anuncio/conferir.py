# Conferência automática: roteiro (palavras proibidas, números na tela), formato, volume, portão, dados pessoais na tela
# e whisper-cli no áudio final x fala pretendida. Portão, dados e whisper rodam ao mesmo tempo.
import difflib, json, os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from comum import PY, HELP, SK, WHISPER_MODELO, PROIBIDO, norm, sem_marcas, probe, log


def textos_tela(rot):
    out = []
    for k, c in enumerate(rot.get("cenas", [])):
        for campo in ("texto", "sub", "titulo", "rotulo", "num", "de"):
            if c.get(campo): out.append((f"cena {k} {campo}", str(c[campo])))
        for l in c.get("linhas") or []: out.append((f"cena {k} linha", l))
        for it in c.get("itens") or []: out.append((f"cena {k} item", it["texto"] if isinstance(it, dict) else it))
    avs = rot.get("aviso") or []
    for av in ([avs] if isinstance(avs, dict) else avs): out.append(("aviso", av.get("texto", "")))
    cta = rot.get("cta") or {}
    for campo in ("frase", "marca", "botao"):
        if cta.get(campo): out.append((f"cartão {campo}", cta[campo]))
    return out


def _nums(t):
    t = re.sub(r"\b(\d{1,3})(?:\.(\d{3}))+\b", lambda m: m.group(0).replace(".", ""), t)      # 1.000 -> 1000
    return {re.sub(r"[.,]", ",", x).rstrip(",") for x in re.findall(r"\d+(?:[.,]\d+)?", t)}


def _nums_falados(t):
    """Números da fala, escritos ou por extenso (dois, três, dez, mil...)."""
    return _nums(t) | {x for x in _pal(t) if x.isdigit()} | ({"1000"} if re.search(r"\bmil\b", t.lower()) else set())


def estatica(rot):
    """Antes de gastar render: proibidos na tela/fala, nomes proibidos e número na tela que não foi dito."""
    R = {"proibido_na_tela": [], "proibido_na_fala": [], "nome_proibido_na_tela": [], "numero_na_tela_sem_fala": [], "sem_aviso": []}
    nomes = [n.strip().lower() for n in rot.get("proibidos_na_tela") or [] if n.strip()]
    falas = " ".join(f["texto"] for f in rot["falas"]); nf = _nums_falados(falas.replace("~", " "))
    for onde, t in textos_tela(rot):
        s = sem_marcas(t)
        if re.search(PROIBIDO, s, re.I) and onde != "aviso": R["proibido_na_tela"].append(f"{onde}: {s}")
        for n in nomes:
            if re.search(r"\b" + re.escape(n) + r"\b", s.lower()): R["nome_proibido_na_tela"].append(f"{onde}: {n}")
        for x in _nums(s) - nf:
            R["numero_na_tela_sem_fala"].append(f"{onde}: {x} ('{s[:40]}')")
    for i, f in enumerate(rot["falas"]):
        if re.search(PROIBIDO, f["texto"], re.I): R["proibido_na_fala"].append(f"fala {i}: {f['texto'][:60]}")
    avs = rot.get("aviso") or []; avs = [avs] if isinstance(avs, dict) else avs
    com_aviso = {k for av in avs for k in av.get("nas_cenas", [])}
    for k, c in enumerate(rot.get("cenas", [])):
        if c.get("tipo") == "numero" and k not in com_aviso: R["sem_aviso"].append(f"cena {k} ({c.get('num')})")
    return R


def _run(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=SK)


def _portao(video, projeto):
    r = _run([PY, HELP / "portao.py", video, "--projeto", projeto])
    return dict(resultado="PASSOU" if "PASSOU" in r.stdout else "REPROVOU", log=r.stdout[-1800:] + (r.stderr[-400:] if r.returncode and "PASSOU" not in r.stdout else ""))


def _dados(video, rot, jsonf):
    termos = ", ".join(rot.get("proibidos_na_tela") or [])
    ign = ", ".join(["Eduardo", "Schroeder", "Cheirin", "Bão"] + list(rot.get("ignorar_na_tela") or []))
    cmd = [PY, HELP / "conferir_dados.py", video, "--ignorar", ign, "--json", jsonf]
    if termos: cmd += ["--termos", termos]
    r = _run(cmd); m = re.search(r"(\d+) achado", r.stdout)
    n = int(m.group(1)) if m else (0 if re.search(r"nenhum", r.stdout, re.I) else None)
    return dict(achados=n, log=r.stdout[-900:])


EQUIV = {"pra": "para", "pro": "para", "tô": "estou", "tá": "está", "tava": "estava", "tão": "estão", "cê": "você", "num": "não",
         "um": "1", "uma": "1", "dois": "2", "duas": "2", "três": "3", "quatro": "4", "cinco": "5", "seis": "6", "sete": "7", "oito": "8",
         "nove": "9", "dez": "10", "onze": "11", "doze": "12", "treze": "13", "quatorze": "14", "catorze": "14", "quinze": "15",
         "dezesseis": "16", "dezessete": "17", "dezoito": "18", "dezenove": "19", "vinte": "20", "trinta": "30", "quarenta": "40",
         "cinquenta": "50", "sessenta": "60", "setenta": "70", "oitenta": "80", "noventa": "90", "cem": "100"}
MULETAS = {"né", "ali", "aí", "é", "tipo", "assim", "então", "hein", "ó"}


def _ouvir(wav):
    o = subprocess.run(["whisper-cli", "-m", str(WHISPER_MODELO), "-l", "pt", "-np", "-nt", "-f", str(wav)], capture_output=True, text=True).stdout
    return " ".join(o.split())


def _pal(t):
    out = []
    for x in t.replace("~", " ").split():
        n = norm(x)
        if n: out.append(EQUIV.get(n, n))
    return out


def _whisper(video, rot, tmpdir, FT=None):
    """Áudio final inteiro no whisper-cli; a fala com diferença é ouvida de novo sozinha (o whisper pula palavras em
    texto longo). Sobra só o que faltou também no trecho isolado."""
    w = Path(tempfile.mktemp(suffix=".wav", dir=tmpdir))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-ac", "1", "-ar", "16000", str(w)], check=True)
    ouvido = _ouvir(w)
    falas = [f["texto"] for f in rot["falas"]]
    a = []; dono = []
    for i, t in enumerate(falas):
        for x in _pal(t): a.append(x); dono.append(i)
    b = _pal(ouvido)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    dif = [f"{' '.join(a[i:j]) or '—'} → {' '.join(b[x:y]) or '—'}" for op, i, j, x, y in sm.get_opcodes() if op != "equal"]
    com_dif = sorted({dono[k] for op, i, j, x, y in sm.get_opcodes() if op in ("delete", "replace") for k in range(i, j)})
    por_trecho = []; faltou = []; muletas = []
    for i in com_dif:
        if not FT: break
        seg = Path(tempfile.mktemp(suffix=".wav", dir=tmpdir))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, FT[i]['ini'] - 0.15):.3f}", "-to", f"{FT[i]['fim'] + 0.15:.3f}", "-i", str(w),
                        "-ac", "1", "-ar", "16000", str(seg)], check=True)
        o2 = _ouvir(seg); seg.unlink(missing_ok=True)
        a2 = _pal(falas[i]); b2 = _pal(o2); s2 = difflib.SequenceMatcher(None, a2, b2, autojunk=False)
        falta = []; parecida = []
        for op, i0, j0, x0, y0 in s2.get_opcodes():
            if op not in ("delete", "replace"): continue
            for x in a2[i0:j0]:
                if any(difflib.SequenceMatcher(None, x, y).ratio() >= 0.8 for y in b2[x0:y0]): parecida.append(x)
                else: falta.append(x)
        mul = [x for x in falta if x in MULETAS]; real = [x for x in falta if x not in MULETAS]
        por_trecho.append(dict(fala=i, roteiro=falas[i], ouvido=o2, faltou=real, muletas_nao_ouvidas=mul, grafia_parecida=parecida))
        faltou += [f"fala {i}: {x}" for x in real]; muletas += mul
    w.unlink(missing_ok=True)
    nf = _nums(" ".join(falas).replace("~", " "))
    no = _nums(ouvido + " " + " ".join(p["ouvido"] for p in por_trecho)) | {x for x in b if x.isdigit()} | \
        {x for p in por_trecho for x in _pal(p["ouvido"]) if x.isdigit()}
    return dict(ouvido=ouvido, igual_pct=round(sm.ratio() * 100, 1), diferencas=dif[:40], por_trecho=por_trecho,
                palavras_faltando=faltou, muletas_nao_ouvidas=muletas, numeros_ditos=sorted(nf), numeros_faltando=sorted(nf - no))


def medir(video):
    pr = probe(video); v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return dict(formato=f'{v["width"]}x{v["height"]} {v["r_frame_rate"]} {v.get("color_space")}/{v.get("color_transfer")}',
                duracao=round(float(pr["format"]["duration"]), 2), tamanho_mb=round(os.path.getsize(video) / 1e6, 1),
                lufs=float(re.findall(r"I:\s+(-?\d+\.\d) LUFS", e)[-1]), pico_dbtp=float(re.findall(r"Peak:\s+(-?\d+\.\d) dBFS", e)[-1]))


def tudo(video, rot, projeto, mdir, FT=None):
    with ThreadPoolExecutor(3) as ex:
        fp = ex.submit(_portao, video, projeto); fd = ex.submit(_dados, video, rot, mdir / "conferir_dados.json")
        fw = ex.submit(_whisper, video, rot, mdir, FT)
        m = medir(video)
        return dict(medidas=m, portao=fp.result(), dados_pessoais=fd.result(), whisper=fw.result())
