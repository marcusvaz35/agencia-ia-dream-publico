# Pasta editável: legenda .srt e XML FCP7 (xmeml v4), que o Premiere importa com tudo em faixas.
import uuid, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape as X
from comum import probe


def _tc(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(itens, saida):
    linhas = []
    for n, (a, b, txt) in enumerate(itens, 1):
        linhas += [str(n), f"{_tc(a)} --> {_tc(b)}", txt, ""]
    Path(saida).write_text("\n".join(linhas), encoding="utf-8")


def _url(p):
    return "file://localhost" + urllib.parse.quote(str(Path(p).resolve()))


def _rate(fps):
    return f"<rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>"


def _file(fid, p, fps, n, video=None, audio=None):
    m = ""
    if video:
        m += (f"<video><samplecharacteristics>{_rate(fps)}<width>{video[0]}</width><height>{video[1]}</height><anamorphic>FALSE</anamorphic>"
              f"<pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance></samplecharacteristics></video>")
    if audio:
        m += (f"<audio><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate></samplecharacteristics>"
              f"<channelcount>{audio}</channelcount></audio>")
    return (f'<file id="{fid}"><name>{X(Path(p).name)}</name><pathurl>{_url(p)}</pathurl>{_rate(fps)}<duration>{n}</duration>'
            f"<timecode>{_rate(fps)}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>"
            f"<media>{m}</media></file>")


def _clip(cid, nome, fid_xml, fps, n, tipo, trilha=None, canal=None, extra=""):
    st = f"<sourcetrack><mediatype>{tipo}</mediatype><trackindex>{trilha or 1}</trackindex></sourcetrack>"
    oc = ""
    return (f'<clipitem id="{cid}"><masterclipid>m-{cid}</masterclipid><name>{X(nome)}</name><enabled>TRUE</enabled><duration>{n}</duration>{_rate(fps)}'
            f"<start>0</start><end>{n}</end><in>0</in><out>{n}</out>{fid_xml}{st}{extra}</clipitem>")


def xml(nome, fps, n, corte, artes, voz, efeitos, marcadores, saida):
    """V1 corte limpo, V2 artes (alfa), A1/A2 voz (E/D), A3/A4 efeitos (E/D). Marcadores nas cenas."""
    fA = _file("file-corte", corte, fps, n, video=(1080, 1920))
    fB = _file("file-artes", artes, fps, n, video=(1080, 1920))
    fV = _file("file-voz", voz, fps, n, audio=2)
    fE = _file("file-efeitos", efeitos, fps, n, audio=2)
    v1 = _clip("clip-corte", Path(corte).stem, fA, fps, n, "video")
    v2 = _clip("clip-artes", Path(artes).stem, fB, fps, n, "video", extra="<compositemode>normal</compositemode>")
    tracks_a = []
    for k, (fid, fxml, p) in enumerate((("file-voz", fV, voz), ("file-efeitos", fE, efeitos))):
        for ch in (1, 2):
            fx = fxml if ch == 1 else f'<file id="{fid}"/>'
            c = _clip(f"clip-{fid[5:]}-{ch}", Path(p).stem, fx, fps, n, "audio", trilha=ch)
            tracks_a.append(f"<track>{c}<enabled>TRUE</enabled><locked>FALSE</locked><outputchannelindex>{ch}</outputchannelindex></track>")
    mk = "".join(f"<marker><name>{X(m[1])}</name><comment>{X(m[2])}</comment><in>{m[0]}</in><out>-1</out></marker>" for m in marcadores)
    fmt = (f"<format><samplecharacteristics>{_rate(fps)}<width>1080</width><height>1920</height><anamorphic>FALSE</anamorphic>"
           f"<pixelaspectratio>square</pixelaspectratio><fielddominance>none</fielddominance><colordepth>24</colordepth></samplecharacteristics></format>")
    outs = ("<outputs>" + "".join(f"<group><index>{c}</index><numchannels>1</numchannels><downmix>0</downmix><channel><index>{c}</index></channel></group>" for c in (1, 2))
            + "</outputs>")
    doc = (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="sequence-1">'
           f"<uuid>{uuid.uuid5(uuid.NAMESPACE_URL, str(saida))}</uuid><name>{X(nome)}</name><duration>{n}</duration>{_rate(fps)}"
           f"<timecode>{_rate(fps)}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>"
           f"<in>-1</in><out>-1</out>{mk}"
           f"<media><video>{fmt}<track>{v1}<enabled>TRUE</enabled><locked>FALSE</locked></track>"
           f"<track>{v2}<enabled>TRUE</enabled><locked>FALSE</locked></track></video>"
           f"<audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>24</depth><samplerate>48000</samplerate>"
           f"</samplecharacteristics></format>{outs}{''.join(tracks_a)}</audio></media></sequence></xmeml>\n")
    Path(saida).write_text(doc, encoding="utf-8")


def validar(saida, fps):
    """Lê o XML de volta: estrutura, ids, caminhos que existem e duração de cada arquivo em quadros."""
    prob = []
    try:
        root = ET.parse(saida).getroot()
    except ET.ParseError as e:
        return dict(ok=False, problemas=[f"XML inválido: {e}"])
    if root.tag != "xmeml": prob.append("raiz não é xmeml")
    seq = root.find("sequence"); n = int(seq.findtext("duration"))
    vt = seq.findall("media/video/track"); at = seq.findall("media/audio/track")
    arquivos = {}
    for f in root.iter("file"):
        if f.find("pathurl") is not None:
            if f.get("id") in arquivos: prob.append(f"file id repetido: {f.get('id')}")
            arquivos[f.get("id")] = urllib.parse.unquote(f.findtext("pathurl").replace("file://localhost", ""))
    refs = {f.get("id") for f in root.iter("file")}
    for r in refs - set(arquivos): prob.append(f"file sem definição: {r}")
    det = {}
    for fid, p in arquivos.items():
        if not Path(p).exists():
            prob.append(f"arquivo não existe: {p}"); continue
        pr = probe(p); d = float(pr["format"]["duration"]); q = round(d * fps)
        det[fid] = dict(arquivo=Path(p).name, quadros=q)
        if abs(q - n) > 1: prob.append(f"{Path(p).name}: {q} quadros, sequência {n}")
    for c in root.iter("clipitem"):
        if int(c.findtext("end")) > n: prob.append(f"{c.get('id')} passa do fim")
    return dict(ok=not prob, problemas=prob, faixas_video=len(vt), faixas_audio=len(at), quadros=n, arquivos=det)
