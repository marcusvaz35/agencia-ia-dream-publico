# Molde de anúncio: peças comuns (caminhos, comandos, tempo por etapa, texto).
import hashlib, json, os, re, subprocess, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
SK = Path.home() / ".claude/skills/editor-video"
HELP = SK / "helpers"
PY = sys.executable                      # roda dentro do ambiente da skill (uv run --directory <SK>)
YUNET = SK / "assets/models/face_detection_yunet_2023mar.onnx"
SFX = SK / "assets/sfx/woven"
GSAP = AQUI / "assets/gsap.min.js"
FONTE = AQUI / "assets/Montserrat.ttf"
HF_VER = "0.8.79"
SEM_CHAVES = ["env", "-u", "GEMINI_API_KEY", "-u", "GEMINI_API_KEY_2", "-u", "GEMINI_API_KEY_3", "-u", "GEMINI_API_KEY_4",
              "-u", "GOOGLE_API_KEY", "DO_NOT_TRACK=1", "HYPERFRAMES_NO_TELEMETRY=1"]
WHISPER_MODELO = Path.home() / "Library/Application Support/legendas/models/ggml-large-v3-turbo-q5_0.bin"
PROMPT_PADRAO = "Cheirin Bão, franqueado, franqueadora, royalty"
# Briefing, regra 4 (proibido no vídeo e no texto)
PROIBIDO = r"lucr|%|margem|retorno|payback|rent[aá]v|\bseguro|anticrise|ganhar dinheiro|maior rede|melhor do brasil|\bsults\b|\blive\b|avi[aã]o"
AMARELO = "#FFC22E"


class Erro(Exception):
    pass


def log(*a):
    print(*a, flush=True)


def sh(cmd, cwd=None, ok=True, **kw):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, **kw)
    if ok and r.returncode:
        raise Erro(f"falhou: {' '.join(map(str, cmd))[:300]}\n{(r.stdout or '')[-1500:]}\n{(r.stderr or '')[-1500:]}")
    return r


def helper(nome, *args, ok=True):
    """Roda um helper da skill editor-video com o mesmo Python (caminhos absolutos)."""
    return sh([PY, HELP / nome, *args], cwd=SK, ok=ok)


def hf(dirp, *args, ok=True):
    return sh([*SEM_CHAVES, "npx", "--yes", f"hyperframes@{HF_VER}", *args], cwd=dirp, ok=ok)


def ler(p, padrao=None):
    p = Path(p)
    if not p.exists():
        return padrao
    return json.loads(p.read_text(encoding="utf-8"))


def _json(o):
    if hasattr(o, "item"): return o.item()          # números do numpy
    if isinstance(o, (set, tuple)): return list(o)
    if isinstance(o, Path): return str(o)
    raise TypeError(type(o).__name__)


def gravar(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=_json), encoding="utf-8"); os.replace(tmp, p)


def assinatura(*partes):
    h = hashlib.sha1()
    for x in partes:
        h.update(json.dumps(x, sort_keys=True, ensure_ascii=False, default=str).encode())
    return h.hexdigest()[:16]


def sig_arquivo(p):
    p = Path(p)
    if not p.exists():
        return None
    s = p.stat(); return f"{s.st_size}:{int(s.st_mtime)}"


def norm(w):
    """Palavra comparável: minúscula, sem pontuação, sem 'R$' e sem o '~' de cola da legenda."""
    w = w.lower().replace("~", "").replace("r$", "")
    w = re.sub(r",00$", "", w.rstrip(".,?!…:;\"”“'"))
    return re.sub(r"[^\wáàâãéêíóôõúüç%]+", "", w)


def sem_marcas(txt):
    """Texto de tela sem HTML e sem os asteriscos do amarelo."""
    return re.sub(r"<[^>]+>", " ", txt or "").replace("*", "")


def amarelo(txt):
    """'*palavra*' vira o destaque amarelo; o resto é escapado."""
    import html as H
    partes = re.split(r"(\*[^*]+\*)", txt or "")
    out = []
    for p in partes:
        if len(p) > 2 and p.startswith("*") and p.endswith("*"):
            out.append(f"<em>{H.escape(p[1:-1], quote=False)}</em>")
        else:
            out.append(H.escape(p, quote=False))
    return "".join(out).replace("\n", "<br>")


def probe(p):
    r = sh(["ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,color_space,color_transfer,color_primaries,pix_fmt,channels,sample_rate",
            "-show_entries", "format=duration", "-of", "json", p])
    return json.loads(r.stdout)


class Etapas:
    """Tempo de cada etapa (vai para a conferência)."""
    def __init__(s):
        s.t = {}; s.ini = time.time()

    def __call__(s, nome):
        et = s

        class C:
            def __enter__(c):
                c.t0 = time.time(); log(f"\n== {nome}"); return c

            def __exit__(c, *a):
                d = round(time.time() - c.t0, 1); et.t[nome] = round(et.t.get(nome, 0) + d, 1)
                log(f"   ({d:.1f} s)")
        return C()

    def total(s):
        return round(time.time() - s.ini, 1)
