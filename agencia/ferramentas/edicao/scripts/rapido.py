#!/usr/bin/env python3
"""Modo rápido do /editar (tipo CARRO 08:30): piloto automático com 2 pontos de decisão do CEO (gancho e aprovação final).

  rapido.py novo <bruto> --cliente <cliente> [--horario "08:30 carro"] [--nome <slug>]
      abre o projeto, converte HDR→SDR, transcreve, marca muletas e gera 3 opções de gancho
      (_CLAUDE/opcoes-gancho.json). Para e espera o gancho.
  rapido.py finalizar <pasta> --gancho <i-j> --headline "<texto>"
      [--sem-aviso: não chama video-pronto, para testes]
      corta, renderiza, normaliza −14 LUFS, mede, roda o portão, gera prévia leve, avisa o CEO (video-pronto) e escreve o
      rascunho da legenda. Para e espera a aprovação final. NADA é postado.

Tudo o que acontece vira evento em _CLAUDE/eventos.jsonl (registro do vídeo). Motor: ferramentas/carro-0830.py.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

AG = Path("/Volumes/HD 1TB/Agencia IA Dream")
FER = AG / "ferramentas"
ESTADO = FER / "edicao/scripts/estado.py"
PREPARAR = FER / "edicao/scripts/preparar.py"
CARRO = FER / "carro-0830.py"
SKILL_ED = Path.home() / ".claude/skills/editor-video"
TRABALHO = Path("/Volumes/HD 1TB/Agencia IA Dream") / "agencia-carro"


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit(f"falhou: {' '.join(str(c) for c in cmd)[:160]}\n{(r.stderr or r.stdout)[-700:]}")
    return r.stdout


def est(pasta, *args):
    return run(["python3", ESTADO, pasta, *args])


def ev(pasta, etapa, msg, tipo="info", dados=None):
    a = [pasta, "--evento", etapa, msg, "--tipo", tipo]
    if dados:
        a += ["--dados", json.dumps(dados, ensure_ascii=False)]
    est(*a)


def uvpy(script, *args):
    return run(["uv", "run", "--directory", SKILL_ED, "python", script, *args])


def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def lufs(arq):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def novo(a):
    bruto = Path(a[0]).expanduser()
    cliente = opt(a, "--cliente", "eduardo-schroeder")
    horario = opt(a, "--horario", "08:30 carro")
    slug = opt(a, "--nome", re.sub(r"[^a-z0-9]+", "-", bruto.stem.lower()).strip("-"))
    t0 = time.time()
    pasta = AG / f"entregas/clientes/{cliente}/videos/{date.today()}/{slug}"
    (pasta / "Brutos").mkdir(parents=True, exist_ok=True)
    (pasta / "Renders").mkdir(exist_ok=True)
    copia = pasta / "Brutos" / f"{slug}{bruto.suffix}"
    if not copia.exists():
        shutil.copy2(bruto, copia)  # nunca mexe no original
    p = str(pasta)
    if not (pasta / "_CLAUDE/projeto.json").exists():
        est(p, "init", "--projeto", f"{date.today()}_{slug}", "--perfil", "agencia", "--tipo", "carro", "--cliente", cliente)
    ev(p, "iniciar", f"Modo rápido: {bruto.name} copiado para o projeto (original intocado)", "ok")
    est(p, "--set", "briefing", json.dumps({"horario": horario, "padrao": "carro 08:30: gancho de fala + headline caixa branca + legenda 1 palavra, sem respiro >= 0,25 s, -14 LUFS, sem motion/sfx"}, ensure_ascii=False))
    est(p, "--etapa", "iniciar=concluido")
    # preparar
    est(p, "--etapa", "preparar=em_andamento")
    trc = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", copia]).strip().strip(",")
    ev(p, "preparar", f"Convertendo {'HDR (' + trc + ') → SDR bt709' if trc in ('arib-std-b67', 'smpte2084') else 'vídeo SDR'} e transcrevendo palavra por palavra…", "render")
    t1 = time.time()
    out = uvpy(CARRO, "preparar", copia)
    pt = TRABALHO / copia.stem
    plano_j = pt / "plano.json"
    shutil.copy2(plano_j, pasta / "_CLAUDE/plano-carro.json")
    sdr = pt / f"{copia.stem}-sdr.mp4"
    trc2 = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", sdr]).strip().strip(",")
    if trc2 != "bt709":  # trava: nunca seguir com HDR/HLG (o vídeo sai amarelado/lavado)
        ev(p, "preparar", f"ERRO: o vídeo SDR ficou {trc2}, não bt709; parei para não gerar vídeo amarelado", "erro")
        raise SystemExit(f"SDR não é bt709 ({trc2})")
    run(["python3", PREPARAR, p, sdr, "--termos", "Cheirin Bão, Eduardo, Deus"])
    plano = json.loads(plano_j.read_text())
    mut = sum(1 for w in plano["palavras"] if w["cortar"])
    est(p, "--set", "midia.trabalho", json.dumps(str(plano_j)))
    ev(p, "preparar", f"{len(plano['palavras'])} palavras transcritas, {mut} muletas/começos falsos marcados para cortar ({time.time() - t1:.0f} s)", "ok",
       {"hdr": "convertido (bt709 conferido)" if trc in ('arib-std-b67', 'smpte2084') else "não precisou"})
    est(p, "--etapa", "preparar=concluido")
    # opções de gancho: perguntas e frases fortes
    pal = plano["palavras"]
    frases, ini = [], 0
    for k, w in enumerate(pal):
        if re.search(r"[.?!…]$", w["texto"]) or k == len(pal) - 1:
            frases.append((ini, k)); ini = k + 1
    cand = []
    for (i, j) in frases:
        txt = " ".join(x["texto"] for x in pal[i:j + 1])
        n = j - i + 1
        if n < 6 or n > 40 or pal[i]["ini"] < 1.0:  # a 1ª frase já é o começo; gancho vem de dentro
            continue
        pergunta = txt.rstrip().endswith("?")
        cand.append({"i": i, "j": j, "ini": pal[i]["ini"], "dur": round(pal[j]["fim"] - pal[i]["ini"], 1), "texto": txt,
                     "score": (2 if pergunta else 0) + (1 if 10 <= n <= 28 else 0) + (0.5 if pal[i]["ini"] > 15 else 0)})
    cand.sort(key=lambda c: -c["score"])
    ops = [{"id": "ABC"[k], **c} for k, c in enumerate(cand[:3])]
    (pasta / "_CLAUDE/opcoes-gancho.json").write_text(json.dumps(ops, ensure_ascii=False, indent=1))
    est(p, "--etapa", "cortes=aguardando_ceo")
    ev(p, "cortes", "AGUARDANDO VOCÊ: escolher o gancho (3 opções prontas)", "aviso")
    print(f"pasta: {pasta}\ntempo até aqui: {time.time() - t0:.0f} s\nopções de gancho:")
    for o in ops:
        print(f"  {o['id']}  palavras {o['i']}-{o['j']}  ({o['ini']:.1f}s, {o['dur']}s)  {o['texto']}")


def finalizar(a):
    pasta = Path(a[0]).resolve()
    p = str(pasta)
    g = opt(a, "--gancho")
    headline = opt(a, "--headline", "")
    t0 = time.time()
    d = json.loads((pasta / "_CLAUDE/projeto.json").read_text())
    slug = pasta.name
    plano_j = Path(d["midia"]["trabalho"])
    plano = json.loads(plano_j.read_text())
    if g and g != "nenhum":
        i, j = (int(x) for x in g.split("-"))
        plano["gancho"] = [i, j]
    plano["headline"] = headline
    plano_j.write_text(json.dumps(plano, ensure_ascii=False, indent=1))
    shutil.copy2(plano_j, pasta / "_CLAUDE/plano-carro.json")
    est(p, "--etapa", "cortes=em_andamento")
    ev(p, "cortes", f"Gancho escolhido (palavras {g}); headline: “{headline}”", "ok")
    ev(p, "cortes", "Cortando, montando gancho + corpo e renderizando…", "render")
    t1 = time.time()
    corte = pasta / f"Renders/{slug}_corte_v01.mp4"
    uvpy(CARRO, "renderizar", plano_j, corte)
    ev(p, "cortes", f"Corte renderizado em {time.time() - t1:.0f} s", "ok")
    # normaliza para -14 LUFS (vídeo copiado, só o áudio é refeito)
    final = pasta / f"Renders/{slug}_final_v01.mp4"
    ev(p, "entrega", "Normalizando o volume para −14 LUFS e medindo…", "render")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(corte), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", r, re.S)[-1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    run(["ffmpeg", "-v", "error", "-y", "-i", corte, "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", final])
    L, P = lufs(final)
    info = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,color_transfer:format=duration", "-of", "json", final]))
    dur = round(float(info["format"]["duration"]), 1)
    s = info["streams"][0]
    formato = f"{s['width']}x{s['height']} 30fps {s['color_transfer']}"
    ev(p, "entrega", f"Volume medido: {L} LUFS, pico {P} dBTP · {dur} s", "ok", {"lufs": L, "pico": P, "duracao": dur, "formato": formato})
    # portão
    ev(p, "entrega", "Rodando o portão de conferência…", "render")
    pg = subprocess.run(["uv", "run", "--directory", str(SKILL_ED), "python", "helpers/portao.py", str(final)], capture_output=True, text=True).stdout
    passou = "PASSOU" in pg and "REPROVADO" not in pg
    resp = re.search(r"respiros de 0,25 s ou mais: (\w+)", pg)
    ev(p, "entrega", "Portão: " + ("PASSOU" if passou else "REPROVOU (veja o resumo)"), "ok" if passou else "erro",
       {"portao": "PASSOU" if passou else "REPROVOU", "respiros": 0 if (resp and resp.group(1) == "nenhum") else (resp.group(1) if resp else "?")})
    # prévia leve (VideoToolbox, segundos)
    leve = pasta / f"Renders/{slug}_final_v01-leve.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", final, "-c:v", "h264_videotoolbox", "-b:v", "2M", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", leve])
    # estado, aviso e legenda
    est(p, "--set", "cortes", json.dumps({"versao": 1, "arquivo": f"Renders/{slug}_corte_v01.mp4", "gancho": {"palavras": plano["gancho"], "headline": headline},
        "muletas_cortadas": [w["i"] for w in plano["palavras"] if w["cortar"]], "portao": f"{'PASSOU' if passou else 'REPROVOU'}; {L} LUFS, pico {P} dBTP", "baseado_em_corte": 1}, ensure_ascii=False))
    est(p, "--etapa", "cortes=concluido")
    cliente = d.get("cliente") or "eduardo-schroeder"
    horario = (d.get("briefing") or {}).get("horario", "08:30 carro")
    if "--sem-aviso" not in a:
        run(["node", AG / "ferramentas/video-pronto.mjs", final, cliente, horario, headline.replace("\n", " ")], cwd=AG)
    pal = plano["palavras"]
    hook = " ".join(x["texto"] for x in pal[plano["gancho"][0]:plano["gancho"][1] + 1]) if plano.get("gancho") else ""
    ultimo = " ".join(x["texto"] for x in pal[-9:])
    leg = AG / f"entregas/clientes/{cliente}/legendas/{date.today()}-{slug}.md"
    leg.parent.mkdir(parents=True, exist_ok=True)
    leg.write_text(f"""# Legenda — {headline.replace(chr(10), ' ')} (RASCUNHO do modo rápido; ajustar na voz do cliente; nada postado)
Vídeo: `{final.relative_to(AG)}` (arquivo CHEIO; nunca postar a prévia leve). Só o que o cliente diz no vídeo.

**Versão 1**
```
{headline.replace(chr(10), ' ')}

{hook}

{ultimo}

Comenta aqui o que você pensa. 👇
```

## Pendências do CEO
- Escolher/ajustar a legenda e o dia; conferir a headline na prévia. Nada foi postado nem agendado.
""", encoding="utf-8")
    est(p, "--etapa", "entrega=aguardando_ceo")
    ev(p, "entrega", f"PRONTO — {final.name}. AGUARDANDO SUA APROVAÇÃO (nada foi postado)", "aviso")
    print(f"final: {final}\nprévia: {leve}\nvolume {L} LUFS · pico {P} · {dur} s · portão {'PASSOU' if passou else 'REPROVOU'}\ntempo desta etapa: {time.time() - t0:.0f} s\nlegenda: {leg}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "novo":
        novo(a[1:])
    elif len(a) >= 2 and a[0] == "finalizar":
        finalizar(a[1:])
    else:
        sys.exit(__doc__)
