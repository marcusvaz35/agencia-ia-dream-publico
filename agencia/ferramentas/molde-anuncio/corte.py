# Corte pela onda: roteiro -> edl_manual -> corte_por_onda (skill) -> marcas I/F -> render_cut -> respiros fechados.
# Também leva as palavras da transcrição do bruto para o tempo do corte (sem transcrever o corte de novo).
import copy, difflib, json, re
from pathlib import Path
from comum import Erro, helper, ler, gravar, assinatura, sig_arquivo, norm, log, probe, PROMPT_PADRAO


def nome_fonte(bruto):
    return "b_" + re.sub(r"\W+", "_", Path(bruto).stem)


def transcricao(pasta, bruto, prompt):
    edit = pasta / "_CLAUDE/edit"
    f = edit / "transcripts" / f"{Path(bruto).stem}.json"
    if not f.exists():
        log(f"   transcrevendo {Path(bruto).name} (não há cache)")
        helper("transcribe.py", bruto, "--edit-dir", edit, "--prompt", prompt or PROMPT_PADRAO)
    d = ler(f)
    if not d or not d.get("words"):
        raise Erro(f"transcrição vazia: {f}")
    return d["words"]


def _manual(rot, brutos, edit, v):
    fontes = {nome_fonte(b): str(b) for b in brutos}
    rs = []
    for i, f in enumerate(rot["falas"]):
        rs.append({"id": f"f{i:02d}", "source": nome_fonte(f["_bruto"]), "start": float(f["ini"]), "end": float(f["fim"]),
                   "beat": f"f{i:02d}", "quote": f["texto"], "reason": "fala do roteiro", "gain_db": float(f.get("ganho_db", 0))})
    p = probe(brutos[0]); vs = [s for s in p["streams"] if s["codec_type"] == "video"][0]
    m = {"version": 1, "sources": fontes, "output": {"format": "horizontal", "width": vs["width"], "height": vs["height"]},
         "grade": "", "jcut": {"lead_frames": 0, "tail_trim_frames": 0}, "ranges": rs}
    fm = edit / f"edl_manual_{v}.json"; gravar(fm, m)
    return fm, m


def _palavras_fonte(transcr, bruto, a, b):
    return [w for w in transcr.get(bruto, []) if a <= (w["start"] + w["end"]) / 2 <= b]


def _reforco(bruto, fala, baixa):
    """dB para a fala baixa chegar perto da fala do trecho (até +12 dB)."""
    import numpy as np, subprocess
    def niv(a, b):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(bruto), "-vn", "-ac", "1", "-ar", "16000",
                            "-f", "f32le", "-"], capture_output=True)
        x = np.frombuffer(r.stdout, np.float32); n = 320
        if len(x) < n: return None
        return float(np.percentile(20 * np.log10(np.sqrt(np.mean(x[: len(x) // n * n].reshape(-1, n) ** 2, axis=1)) + 1e-9), 85))
    f, q = niv(*fala), niv(*baixa)
    if f is None or q is None: return 0.0
    return float(min(12.0, max(0.0, f - q - 4)))


def _marcas(d, rot, transcr=None):
    rr = []
    for x in d["ranges"]:                                  # junta pedaços da mesma fala separados por menos de 0,12 s
        if rr and x["source"] == rr[-1]["source"] and x.get("beat") == rr[-1].get("beat") and 0 <= x["start"] - rr[-1]["end"] < 0.12:
            rr[-1]["end"] = x["end"]
        else:
            rr.append(x)
    for i, f in enumerate(rot["falas"]):
        fl = (f.get("marca") or "").upper(); qs = [x for x in rr if x.get("beat") == f"f{i:02d}"]
        if not qs:
            raise Erro(f"a fala {i} ('{f['texto'][:40]}') sumiu no corte pela onda: confira ini/fim no roteiro")
        if "I" in fl: qs[0]["start"] = float(f["ini"])
        if "F" in fl: qs[-1]["end"] = float(f["fim"])
        # nunca comer palavra: fala baixa no começo ou no fim que o corte pela onda tirou volta pelo tempo da transcrição,
        # num trecho próprio com ganho (clip gain) para ficar audível e não virar "respiro"
        if transcr:
            ws = _palavras_fonte(transcr, f["_bruto"], float(f["ini"]) - 0.05, float(f["fim"]) + 0.05)
            todas = transcr.get(f["_bruto"], [])
            if ws and "F" not in fl and qs[-1]["end"] < ws[-1]["end"] - 0.06:
                prox = [w["start"] for w in todas if w["start"] >= ws[-1]["end"] - 0.01]
                fim2 = round(min(ws[-1]["end"] + 0.05, (min(prox) - 0.02) if prox else 1e9), 3)
                n = copy.deepcopy(qs[-1]); n.update(id=qs[-1]["id"] + "baixa", start=qs[-1]["end"], end=fim2, fala_baixa=True)
                n["gain_db"] = round(float(qs[-1].get("gain_db", 0)) + _reforco(f["_bruto"], (float(f["ini"]), qs[-1]["end"]), (n["start"], fim2)), 1)
                rr.insert(rr.index(qs[-1]) + 1, n)
            if ws and "I" not in fl and qs[0]["start"] > ws[0]["start"] + 0.06:
                ant = [w["end"] for w in todas if w["end"] <= ws[0]["start"] + 0.01]
                ini2 = round(max(ws[0]["start"] - 0.04, (max(ant) + 0.02) if ant else 0), 3)
                n = copy.deepcopy(qs[0]); n.update(id=qs[0]["id"] + "baixa", start=ini2, end=qs[0]["start"], fala_baixa=True)
                n["gain_db"] = round(float(qs[0].get("gain_db", 0)) + _reforco(f["_bruto"], (qs[0]["start"], float(f["fim"])), (ini2, n["end"])), 1)
                rr.insert(rr.index(qs[0]), n)
    d["ranges"] = rr
    return d


def _respiros(cut):
    r = helper("respiros.py", cut, "--json", ok=False)
    try:
        j = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return []
    return [(x["de"], x["ate"]) for x in j.get("respiros", [])]


def _render(edl_f, cut):
    r = helper("render_cut.py", edl_f, "-o", cut, "--no-jcut", ok=False)
    if r.returncode or not Path(cut).exists():
        raise Erro("render_cut falhou:\n" + (r.stdout or "")[-1500:] + (r.stderr or "")[-1500:])


def cortar(pasta, rot, v, estado, transcr=None, manter=False):
    edit = pasta / "_CLAUDE/edit"; (edit / "cortes").mkdir(parents=True, exist_ok=True)
    brutos = []
    for f in rot["falas"]:
        if f["_bruto"] not in brutos: brutos.append(f["_bruto"])
    cut = edit / "cortes" / f"{v}.mp4"; tlf = edit / "cortes" / f"{v}_timeline.json"
    msig = assinatura([(f["_bruto"], f["ini"], f["fim"], f.get("marca", ""), f.get("ganho_db", 0)) for f in rot["falas"]],
                      [sig_arquivo(b) for b in brutos], "guarda-palavra-2")
    c = estado.get("corte") or {}
    if manter and cut.exists() and tlf.exists():
        log("   corte mantido (--so-som)"); return cut, ler(tlf), False
    if c.get("manual_sig") == msig and cut.exists() and tlf.exists():
        log("   corte já feito (cache)")
        return cut, ler(tlf), False
    fm, _ = _manual(rot, brutos, edit, v)
    fe = edit / f"edl_{v}.json"
    r = helper("corte_por_onda.py", fm, "-o", fe, ok=False)
    if r.returncode:
        raise Erro("corte_por_onda falhou:\n" + r.stdout[-1500:] + r.stderr[-1500:])
    avisos = [l.strip() for l in (r.stdout + r.stderr).splitlines() if "pode cortar" in l or "colado" in l]
    d = _marcas(ler(fe), rot, transcr); gravar(fe, d)
    baixas = [dict(fala=r["beat"], de=r["start"], ate=r["end"], ganho_db=r["gain_db"]) for r in d["ranges"] if r.get("fala_baixa")]
    fechou = []; protegidos = []
    for volta in range(4):                                  # respiro é erro: parte o trecho no respiro que sobrou
        _render(fe, cut)
        tl = ler(tlf); dur = tl["duration"]
        rs = [x for x in _respiros(cut) if x[1] < dur - 0.03]
        if not rs or volta == 3:
            break
        segs = tl["segments"]; d = ler(fe)
        if len(segs) != len(d["ranges"]):
            log("   aviso: timeline e EDL com tamanhos diferentes; não parti os respiros"); break
        feitos = set()
        for a, b in sorted(rs, reverse=True):
            for i, s in enumerate(segs):
                if s["out_start"] - 0.01 <= a < s["out_end"]:
                    if i in feitos: break
                    feitos.add(i); r0 = d["ranges"][i]
                    sa = s["src_start"] + (a - s["out_start"]); sb = sa + (min(b, s["out_end"]) - a)
                    if r0.get("fala_baixa"):
                        protegidos.append(round(a, 2)); break           # é fala baixa recuperada, não respiro: não corta palavra
                    if b >= s["out_end"] - 0.02:
                        r0["end"] = round(sa + 0.09, 3)
                    elif sb - 0.07 > sa + 0.10:
                        n = copy.deepcopy(r0); n["id"] = f"{r0['id']}b{len(d['ranges'])}"
                        n["start"] = round(sb - 0.07, 3); r0["end"] = round(sa + 0.08, 3); d["ranges"].insert(i + 1, n)
                    break
        gravar(fe, d); fechou += [x for x in rs if round(x[0], 2) not in protegidos]
        if all(round(x[0], 2) in protegidos for x in rs): break
    sobrou = [x for x in _respiros(cut) if x[1] < ler(tlf)["duration"] - 0.03]
    estado["corte"] = dict(manual_sig=msig, respiros_fechados=len(fechou), respiros_sobrando=sobrou, avisos_onda=avisos[:12],
                           fala_baixa_recuperada=baixas, fala_baixa_protegida=protegidos)
    return cut, ler(tlf), True


def alinhar(fala, tx, t0, t1):
    """Palavras do roteiro com o tempo das palavras transcritas (difflib); buracos repartidos no intervalo."""
    pl = fala.split(); a = [norm(x) for x in pl]; b = [norm(w["text"]) for w in tx]
    st = [None] * len(pl); en = [None] * len(pl)
    for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for i in range(m.size):
            st[m.a + i] = tx[m.b + i]["s"]; en[m.a + i] = tx[m.b + i]["e"]
    n = len(pl); i = 0
    while i < n:
        if st[i] is None:
            j = i
            while j < n and st[j] is None: j += 1
            a0 = en[i - 1] if i > 0 else t0; a1 = st[j] if j < n else t1; k = j - i
            for q in range(k):
                st[i + q] = a0 + (a1 - a0) * q / k; en[i + q] = a0 + (a1 - a0) * (q + 1) / k
            i = j
        else:
            i += 1
    return [dict(t=pl[i], s=round(st[i], 3), e=round(en[i], 3)) for i in range(n)]


def palavras(rot, tl, transcr):
    """Por fala: início/fim no corte e as palavras do roteiro no tempo do corte."""
    segs = tl["segments"]; out = []
    for i, f in enumerate(rot["falas"]):
        ss = [s for s in segs if s.get("beat") == f"f{i:02d}"]
        if not ss:
            raise Erro(f"fala {i} não está no corte")
        ws = []
        for s in ss:
            for w in transcr[f["_bruto"]]:
                m = (w["start"] + w["end"]) / 2
                if s["src_start"] - 0.02 <= m <= s["src_end"] + 0.02:
                    a = s["out_start"] + max(0.0, w["start"] - s["src_start"]); e = s["out_start"] + min(s["src_end"], w["end"]) - s["src_start"]
                    ws.append(dict(text=w["text"], s=min(a, s["out_end"]), e=max(min(e, s["out_end"]), a + 0.02)))
        t0 = min(s["out_start"] for s in ss); t1 = max(s["out_end"] for s in ss)
        out.append(dict(ini=round(t0, 3), fim=round(t1, 3), ws=alinhar(f["texto"], ws, t0, t1)))
    return out
