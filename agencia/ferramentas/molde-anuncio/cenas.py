# Cenas do anúncio em HTML (HyperFrames) sobre fundo TRANSPARENTE: a base entra depois, no ffmpeg.
# Identidade dos anúncios v03: Montserrat, fundo café-escuro #120D0A, destaque amarelo #FFC22E.
import re, shutil, html as H
from comum import GSAP, FONTE, Erro, norm, sem_marcas, amarelo, gravar
from PIL import ImageFont

AVISO_Y = 1488
ANTECIPA = 0.10                      # tudo entra até 0,1 s antes da palavra
FUNC = {"de", "do", "da", "a", "o", "e", "em", "no", "na", "que", "um", "uma", "não", "pra", "com", "se", "os", "as", "dos", "das",
        "eu", "te", "é", "só", "mas", "nesse", "lá", "ele", "ela", "por", "pro", "ao"}
_F = {}


def _f(t, p):
    k = (t, p)
    if k not in _F:
        f = ImageFont.truetype(str(FONTE), t)
        try: f.set_variation_by_axes([p])
        except Exception: pass
        _F[k] = f
    return _F[k]


def _linhas(txt, t, p, larg):
    f = _f(t, p); s = sem_marcas(txt).replace("~", " "); n = 0
    for par in s.split("\n"):
        n += 1; cur = ""
        for w in par.split():
            q = (cur + " " + w).strip()
            if f.getlength(q) * 1.02 <= larg: cur = q
            else: n += 1; cur = w
    return max(n, 1)


def _larg(txt, t, p):
    return max(_f(t, p).getlength(x) for x in sem_marcas(txt).replace("~", " ").split("\n"))


def tela(txt):
    return amarelo(txt).replace("~", "&nbsp;")


def esc(s): return H.escape(s, quote=False)


class Comp:
    def __init__(s, dur): s.d = dur; s.el = []; s.tw = []; s.n = 0; s.srt = []; s.camadas = []

    def add(s, t0, t1, html, style="", tr=2, anim="in", nome=""):
        s.n += 1; i = f"e{s.n}"; t1 = min(t1, s.d)
        if t1 - t0 < 0.02: return i
        if t0 < 0.01 and anim == "in": anim = "none"            # o 1º quadro já mostra o gancho
        s.el.append(f'<div id="{i}" class="clip a" data-layout-allow-overlap data-start="{t0:.3f}" data-duration="{t1-t0:.3f}" '
                    f'data-track-index="{tr}" style="{style}"><div id="{i}i" class="in">{html}</div></div>')
        if anim == "in": s.tw.append(f'tl.fromTo("#{i}i",{{opacity:0,y:14}},{{opacity:1,y:0,duration:.16,ease:"power2.out"}},{t0:.3f});')
        if anim == "pop": s.tw.append(f'tl.fromTo("#{i}i",{{scale:.93}},{{scale:1,duration:.09,ease:"power2.out"}},{t0:.3f});')
        s.camadas.append(dict(id=i, nome=nome, ini=round(t0, 3), fim=round(t1, 3), faixa=tr))
        return i

    def legenda(s, gs, y=702):
        for g in gs:
            ws = " ".join((f'<b>{esc(x["t"].rstrip(",.?!…:;")).replace("~", "&nbsp;")}</b>' if x.get("am") else esc(x["t"].rstrip(",.…:;")).replace("~", "&nbsp;")) for x in g["ws"])
            s.add(g["a"], g["b"], f'<div class="cap">{ws}</div>', f"left:140px;width:800px;top:{y}px;height:92px", tr=5, anim="pop", nome="legenda")
            s.srt.append((g["a"], g["b"], " ".join(x["t"].replace("~", " ").rstrip(",.…:;") for x in g["ws"])))

    def headline(s, linhas, t0, t1):
        tam = 54 if len(linhas) <= 2 else 48
        while tam > 38 and max(_f(tam, 900).getlength(l) for l in linhas) > 820: tam -= 1
        h = f'<div class="hl" style="font-size:{tam}px">' + "".join(f"<div>{esc(l)}</div>" for l in linhas) + "</div>"
        s.add(t0, t1, h, "left:90px;width:900px;top:790px;height:190px;display:flex;align-items:center;justify-content:center", tr=6, nome="gancho")

    def titulo(s, txt, t0, t1, y=1004):
        s.add(t0, t1, f'<div class="tit">{tela(txt)}</div>', f"left:140px;width:800px;top:{y}px", tr=3, nome="titulo")

    def fg(s, txt, a, b, top=1020, nome="frase"):
        tam = 74
        while tam > 46 and _linhas(txt, tam, 900, 748) * tam * 1.14 > 400: tam -= 2
        s.add(a, b, f'<div style="height:450px;display:flex;align-items:center;justify-content:center"><div class="fr frg" style="font-size:{tam}px">{tela(txt)}</div></div>',
              f"left:140px;width:800px;top:{top}px;height:450px", tr=4, nome=nome)

    def caixa(s, txt, sub, a, b):
        tam = 66
        while tam > 44 and _linhas(txt, tam, 900, 700) > 3: tam -= 2
        so = f'<div style="margin-top:16px;font:700 33px/1.2 Mont;color:#E9C793">{tela(sub)}</div>' if sub else ""
        s.add(a, b, f'<div style="height:450px;display:flex;align-items:center;justify-content:center"><div class="cx" style="font-size:{tam}px">{tela(txt)}{so}</div></div>',
              "left:140px;width:800px;top:1020px;height:450px", tr=4, nome="caixa")

    def lista(s, itens, tempos, fim, top=1110):
        n = len(itens); tam = 70 if n <= 3 else (58 if n == 4 else 50)
        while tam > 40 and max(_larg(x, tam, 900) for x in itens) + 90 > 800: tam -= 2
        for k in range(n):
            b = tempos[k + 1] if k + 1 < n else fim
            h = '<div class="lst">' + "".join(f'<div class="it" style="font-size:{tam}px"><i>✓</i>{tela(x)}</div>' for x in itens[:k + 1]) + '</div>'
            s.add(tempos[k], b, h, f"left:140px;width:800px;top:{top}px", tr=4, anim="in" if k == 0 else "none", nome="lista")

    def numero(s, num, sub, a, b, circ_t=None, antes=None, meta=False, top=1085):
        i = f"n{s.n + 1}"
        pre = f'<div class="ant"><s>{esc(antes).replace(" ", "&nbsp;")}</s><i>→</i></div>' if antes else ""
        tag = '<div class="meta">META</div>' if meta else ""
        circ = (f'<svg class="circ" viewBox="0 0 640 40" preserveAspectRatio="none"><path id="{i}c" d="M 14 26 C 140 14, 300 12, 430 18 C 520 22, 590 20, 628 12" '
                f'fill="none" stroke="#FFC22E" stroke-width="9" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>') if circ_t is not None else ""
        tb = 150 if not (antes and meta) else 118
        while tb > 80 and _f(tb, 900).getlength(num) > 700: tb -= 4
        h = f'{pre}{tag}<div class="bigw"><div class="big" style="font-size:{tb}px">{esc(num).replace(" ", "&nbsp;")}</div>{circ}</div><div class="sub">{tela(sub)}</div>'
        s.add(a, b, h, f"left:140px;width:800px;top:{top}px", tr=4, nome="numero")
        if circ_t is not None and circ_t < b:
            s.tw.append(f'tl.to("#{i}c",{{strokeDashoffset:0,duration:.42,ease:"power2.inOut"}},{circ_t:.3f});')

    def aviso(s, t0, t1, txt):
        s.add(t0, t1, f'<div class="av">{esc(txt)}</div>', f"left:140px;width:800px;top:{AVISO_Y}px", tr=7, anim="none", nome="aviso")

    def cta(s, t0, t1, frase, marca, bt):
        tam = 74
        while tam > 52 and _linhas(frase, tam, 900, 800) > 3: tam -= 2
        mk = f'<div style="font:900 56px/1 Mont;color:#FFC22E">{esc(marca).replace(" ", "&nbsp;")}</div>' if marca else ""
        s.add(t0, t1, f'<div class="cta"><div class="ctat" style="font-size:{tam}px">{tela(frase)}</div>{mk}<div class="ctab">{esc(bt)}</div></div>',
              "left:0;top:0;width:1080px;height:1920px", tr=8, nome="cartao_final")

    def html(s, titulo):
        css = '''@font-face{font-family:Mont;src:url(assets/Montserrat.ttf);font-weight:100 900}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:transparent;font-family:Mont}.a{position:absolute}
.in{width:100%;height:100%;transform-origin:50% 50%}
.cap{height:92px;display:flex;align-items:center;justify-content:center;gap:16px;font:800 58px/1.1 Mont;color:#fff;text-shadow:0 3px 6px rgba(0,0,0,.95),0 0 18px rgba(0,0,0,.75),0 0 3px #000;white-space:nowrap}.cap b{color:#FFC22E;font-weight:900}
.hl{background:#fff;color:#000;border-radius:26px;padding:20px 36px;text-align:center;font:900 54px/1.14 Mont;letter-spacing:-.015em;white-space:nowrap}
.tit{font:800 33px/1.2 Mont;color:#E9C793;letter-spacing:.015em;text-align:center}.tit em{font-style:normal;color:#FFC22E}
.big{font:900 150px/1 Mont;color:#fff;text-align:center;letter-spacing:-.03em;position:relative;z-index:2}
.bigw{position:relative;width:800px;margin:0 auto}.circ{display:block;margin:4px auto 0;width:600px;height:34px}
.sub{margin-top:22px;padding:0 16px;font:700 38px/1.22 Mont;color:#E9C793;text-align:center}.sub em{font-style:normal;color:#FFC22E}
.ant{font:800 52px/1 Mont;color:#8E8378;text-align:center;margin-bottom:26px}.ant s{text-decoration-thickness:5px}.ant i{font-style:normal;color:#FFC22E;margin:0 14px}
.meta{display:block;width:fit-content;margin:0 auto 22px;background:#FFC22E;color:#120D0A;font:900 40px/1 Mont;letter-spacing:.08em;border-radius:14px;padding:12px 26px}
.fr{padding:0 26px;font:800 56px/1.18 Mont;color:#fff;text-align:center;letter-spacing:-.015em}.fr em{font-style:normal;color:#FFC22E}
.frg{font:900 74px/1.14 Mont}.av{font:600 29px/1.2 Mont;color:#B9AEA3;text-align:center}
.cx{width:790px;background:#211810;border:4px solid #FFC22E;border-radius:30px;padding:46px 34px;text-align:center;font:900 66px/1.14 Mont;color:#fff}.cx em{font-style:normal;color:#FFC22E}
.lst{display:flex;flex-direction:column;gap:30px;align-items:flex-start;width:fit-content;margin:0 auto}.it{font:900 70px/1.1 Mont;color:#fff}.it i{font-style:normal;color:#FFC22E;margin-right:20px}.it em{font-style:normal;color:#FFC22E}
.cta{position:absolute;inset:0;background:#120D0A;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:40px;text-align:center;padding:0 140px}
.ctat{font:900 74px/1.1 Mont;color:#fff;letter-spacing:-.02em}.ctat em{font-style:normal;color:#FFC22E}.ctab{background:#FFC22E;color:#120D0A;font:900 54px/1 Mont;border-radius:20px;padding:30px 44px}'''
        d = f"{s.d:.3f}"
        return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{esc(titulo)}</title><script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{d}">
{chr(10).join(s.el)}
</div><script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});{"".join(s.tw)}tl.set({{}},{{}},{d});window.__timelines["main"]=tl;</script></body></html>'''


def _palavra(F, p, depois=None):
    alvo = norm(p.split()[0]) if p.strip() else ""
    ws = [w for w in F["ws"] if depois is None or w["s"] >= depois - 0.01]
    for w in ws:
        if norm(w["t"]) == alvo: return w["s"]
    for w in ws:
        if norm(w["t"]).startswith(alvo): return w["s"]
    raise Erro(f"a palavra '{p}' não está na fala '{' '.join(w['t'] for w in F['ws'])[:60]}'")


def palavra_seq(FT, i, p, depois=None, ate=3):
    """Procura a palavra na fala i e, se não achar, nas falas seguintes (até 'ate' falas depois). Devolve (tempo, fala)."""
    for j in range(i, min(len(FT), i + ate)):
        try:
            return _palavra(FT[j], p, depois), j
        except Erro:
            continue
    raise Erro(f"a palavra '{p}' não está na fala {i} ('{' '.join(w['t'] for w in FT[i]['ws'])[:60]}') nem nas {ate - 1} seguintes")


def grupos(ws, cortes):
    gs = []; g = []

    def fecha():
        nonlocal g
        if g: gs.append(g); g = []
    for w in ws:
        if g and any(g[-1]["s"] < c <= w["s"] + 0.01 for c in cortes): fecha()
        if g and re.search(r"[.,?!…:;]$", g[-1]["t"]): fecha()
        if g and w["s"] - g[-1]["e"] > 0.45: fecha()
        if g and re.search(r"\d", w["t"]) and not (len(g) == 1 and norm(g[0]["t"]) in FUNC): fecha()
        if len(g) >= 3 or (g and sum(len(x["t"]) for x in g) + len(w["t"]) + len(g) > 17):
            if len(g) > 1 and norm(g[-1]["t"]) in FUNC: u = g.pop(); fecha(); g = [u]
            else: fecha()
        g.append(w)
    fecha(); return gs


def _cobre(texto_tela, fala):
    a = [norm(x) for x in sem_marcas(texto_tela).replace("~", " ").split()]; a = {x for x in a if x}
    b = [norm(x) for x in fala.split()]; b = [x for x in b if x]
    if not b: return 0.0
    return sum(1 for x in b if x in a) / len(b)


def montar(rot, FT, fim, dur, hdir, nome):
    """FT: por fala {ini, fim, ws}. fim: início do cartão final. dur: duração total."""
    (hdir / "assets").mkdir(parents=True, exist_ok=True)
    for a in (GSAP, FONTE): shutil.copy(a, hdir / "assets" / a.name)
    (hdir / "hyperframes.json").write_text('{"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","paths":{"blocks":"compositions","components":"compositions/components","assets":"assets"},"media":{"autoProxy":false}}')
    (hdir / "package.json").write_text('{"name":"%s","private":true,"dependencies":{}}' % re.sub(r"[^a-z0-9-]", "-", nome.lower()))
    c = Comp(dur); cenas = rot.get("cenas", []); falas = rot["falas"]; nf = len(falas)

    def T(i): return FT[i]["ini"]

    def Tf(i): return FT[i]["fim"]
    ini = []; avisos = []
    for k, ce in enumerate(cenas):
        i = ce["fala"]
        if not 0 <= i < nf: raise Erro(f"cena {k}: fala {i} não existe")
        if ce.get("palavra"):
            t, j = palavra_seq(FT, i, ce["palavra"])
            if j != i: avisos.append(f"cena {k}: a palavra '{ce['palavra']}' não está na fala {i}; usei a da fala {j}")
            a = max(T(i), t - ANTECIPA)
        else:
            a = T(i)
        if k == 0 and i == 0 and not ce.get("palavra"): a = 0.0
        ini.append(round(a, 3))
    for k in range(1, len(ini)):
        if ini[k] < ini[k - 1] - 0.001:
            raise Erro(f"cena {k} começa antes da cena {k-1}: ponha as cenas na ordem do vídeo")
    spans = []
    for k, ce in enumerate(cenas):
        a = ini[k]; b = ini[k + 1] if k + 1 < len(cenas) else fim
        if ce.get("ate_fala") is not None and ce["tipo"] != "gancho": b = min(b, Tf(int(ce["ate_fala"])))
        spans.append((a, b))
    # títulos: cenas seguidas com o mesmo título viram um elemento só
    tit = []
    for k, ce in enumerate(cenas):
        t = ce.get("titulo") if ce["tipo"] not in ("citacao", "gancho") else None
        if not t: continue
        y = 1010 if ce["tipo"] == "lista" else 1004
        if tit and tit[-1][0] == t and abs(tit[-1][2] - spans[k][0]) < 0.05: tit[-1][2] = spans[k][1]
        else: tit.append([t, spans[k][0], spans[k][1], y])
    for t, a, b, y in tit: c.titulo(t, a, b, y)
    sem_legenda = []; sons_auto = []
    for k, ce in enumerate(cenas):
        a, b = spans[k]; tp = ce["tipo"]; i = ce["fala"]
        if tp == "gancho":
            hb = Tf(int(ce["ate_fala"])) if ce.get("ate_fala") is not None else b
            if ce.get("linhas"): c.headline(ce["linhas"], a, max(hb, b))
            if ce.get("sub"): c.fg(ce["sub"], a, b, nome="gancho_sub")
        elif tp == "frase":
            c.fg(ce["texto"], a, b)
        elif tp == "caixa":
            c.caixa(ce["texto"], ce.get("sub", ""), a, b)
        elif tp == "lista":
            ts = []; dep = a
            for it in ce["itens"]:
                txt = it["texto"] if isinstance(it, dict) else it; p = it.get("palavra") if isinstance(it, dict) else None
                t = max(a, palavra_seq(FT, i, p, dep)[0] - ANTECIPA) if p else (ts[-1] + 0.6 if ts else a)
                if ts and t < ts[-1]: t = ts[-1] + 0.3
                ts.append(round(t, 3)); dep = t + ANTECIPA + 0.05
            c.lista([(it["texto"] if isinstance(it, dict) else it) for it in ce["itens"]], ts, b)
        elif tp == "numero":
            de = ce.get("de"); caneta = ce.get("caneta", bool(de))
            c.numero(ce["num"], ce.get("sub", ""), a, b, circ_t=(a + 0.35) if caneta else None, antes=de, meta=bool(ce.get("meta")))
        elif tp == "citacao":
            if ce.get("rotulo"): c.titulo(ce["rotulo"], a, b, 1060)
            c.fg(ce["texto"], a, b, top=1060, nome="citacao")
        else:
            raise Erro(f"cena {k}: tipo '{tp}' não existe (gancho, frase, caixa, lista, numero, citacao)")
        leg = ce.get("legenda")
        txt = ce.get("texto") or ""
        if leg is False or (leg is None and (tp == "citacao" or (len(falas[i]["texto"].split()) >= 4 and _cobre(txt, falas[i]["texto"]) >= 0.8))):
            sem_legenda.append((a, b))
    # aviso de não promessa
    avs = rot.get("aviso") or []
    if isinstance(avs, dict): avs = [avs]
    for av in avs:
        sp = sorted(spans[k] for k in av.get("nas_cenas", []) if 0 <= k < len(spans))
        m = []
        for a, b in sp:
            if m and a <= m[-1][1] + 0.05: m[-1][1] = max(m[-1][1], b)
            else: m.append([a, b])
        for a, b in m: c.aviso(a, b, av["texto"])
    # legenda: até 3 palavras, número e palavras pedidas em amarelo; some onde a frase já está grande
    ws = []
    for i, F in enumerate(FT):
        am = {norm(x) for x in (falas[i].get("amarelo") or [])}
        for w in F["ws"]: ws.append(dict(w, am=bool(re.search(r"\d", w["t"])) or norm(w["t"]) in am))
    gs = grupos(ws, [F["ini"] for F in FT])
    leg = []
    for j, g in enumerate(gs):
        a = g[0]["s"]; b = gs[j + 1][0]["s"] if j + 1 < len(gs) else fim
        b = min(b, g[-1]["e"] + 0.55, fim)
        if any(x0 - 0.05 <= a < x1 for x0, x1 in sem_legenda): continue
        b = min([b] + [x0 for x0, x1 in sem_legenda if a < x0 < b])
        leg.append(dict(a=round(a, 3), b=round(b, 3), ws=g))
    c.legenda(leg)
    cta = rot.get("cta") or {}
    if cta: c.cta(fim, dur, cta.get("frase", ""), cta.get("marca", ""), cta.get("botao", "Fale com a gente"))
    (hdir / "index.html").write_text(c.html(nome), encoding="utf-8")
    gravar(hdir / "projeto.json", {"cartao_final": {"ligado": bool(cta), "segundos": round(dur - fim, 3)}})
    return dict(spans=spans, sem_legenda=sem_legenda, camadas=c.camadas, srt=c.srt, ini=ini, avisos=avisos)
