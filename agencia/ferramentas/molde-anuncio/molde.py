#!/usr/bin/env python3
"""Molde de anúncio da Agência: lê <pasta>/roteiro.json e faz o resto sozinho.

    molde.sh <pasta-do-criativo> [--so-som] [--rapido] [--workers N] [--sem-editavel] [--sem-conferencia] [--forcar]

Ordem: roteiro (conferência estática) -> transcrição (cache) -> corte pela onda -> palavras no tempo do corte ->
recorte fixo por tomada (YuNet) -> base 1080x1920 -> cenas HTML -> HyperFrames (artes com alfa, ProRes 4444) ->
som (voz + efeitos, -14 LUFS) -> final (base + artes + som) -> versão leve -> pasta editável (XML FCP7) -> conferência.
"""
import argparse, os, shutil, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import Erro, Etapas, ler, gravar, assinatura, sig_arquivo, sh, hf, log, probe
import corte, recorte, cenas, som, editavel, conferir

VERSAO_MOLDE = "1.0 (24/11/2026)"


def carregar(pasta):
    f = pasta / "roteiro.json"
    if not f.exists(): raise Erro(f"não achei {f}")
    rot = ler(f)
    for c in ("falas",):
        if not rot.get(c): raise Erro(f"roteiro.json sem '{c}'")
    rot.setdefault("versao", "v01"); rot.setdefault("nome_saida", rot.get("id") or pasta.name)
    for i, fl in enumerate(rot["falas"]):
        for c in ("bruto", "ini", "fim", "texto"):
            if fl.get(c) in (None, ""): raise Erro(f"fala {i} sem '{c}'")
        b = Path(fl["bruto"]); b = b if b.is_absolute() else (pasta / b)
        if not b.exists(): raise Erro(f"fala {i}: bruto não existe: {b}")
        if float(fl["fim"]) <= float(fl["ini"]): raise Erro(f"fala {i}: fim antes do início")
        fl["_bruto"] = str(b.resolve())
    lay = {"topo": 880, "faixa_topo": 0, "nitidez": True}; lay.update(rot.get("layout") or {})
    return rot, lay


def compor_final(base, artes, mix, saida, dur, rapido):
    enc = (["-c:v", "h264_videotoolbox", "-b:v", "14M"] if rapido else ["-c:v", "libx264", "-preset", "medium", "-crf", "16"])
    tmp = saida.with_name(saida.stem + ".tmp.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", artes, "-i", mix, "-filter_complex",
        "[0:v]format=gbrp[b];[1:v]format=gbrap[a];[b][a]overlay=0:0:format=gbrp:eof_action=pass,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a", *enc, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", "-movflags", "+faststart", tmp])
    os.replace(tmp, saida)


def trocar_som(saida, mix, dur):
    tmp = saida.with_name(saida.stem + ".tmp.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-i", saida, "-i", mix, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{dur:.3f}", "-movflags", "+faststart", tmp])
    os.replace(tmp, saida)


def leve(saida, destino):
    sh(["ffmpeg", "-v", "error", "-y", "-i", saida, "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "4M", "-bufsize", "8M",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", destino])


def main():
    ap = argparse.ArgumentParser(description="Molde de anúncio: roteiro.json -> vídeo pronto, versão leve, pasta editável e conferência.")
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--so-som", action="store_true", help="refaz só o áudio (efeitos, mix e volume) do vídeo já feito")
    ap.add_argument("--rapido", action="store_true", help="prévia rápida (h264_videotoolbox), sem pasta editável e sem conferência")
    ap.add_argument("--workers", type=int, default=0, help="workers do HyperFrames (padrão: núcleos - 2, até 8)")
    ap.add_argument("--so-conferencia", action="store_true", help="refaz só a conferência do vídeo já pronto")
    ap.add_argument("--sem-editavel", action="store_true")
    ap.add_argument("--sem-conferencia", action="store_true")
    ap.add_argument("--forcar", action="store_true", help="segue mesmo com palavra ou nome proibido na tela (não recomendado)")
    a = ap.parse_args()
    pasta = a.pasta.resolve(); et = Etapas()
    rot, lay = carregar(pasta); v = rot["versao"]; nome = rot["nome_saida"]
    mdir = pasta / "_CLAUDE/molde" / v; mdir.mkdir(parents=True, exist_ok=True); hdir = mdir / "hf"
    est = ler(mdir / "estado.json", {})
    ren = pasta / "Renders"; ren.mkdir(exist_ok=True); ed = pasta / "editavel"
    saida = ren / (f"{nome}_{v}-previa.mp4" if a.rapido else f"{nome}_{v}.mp4")
    if saida.exists() and not est.get("feito_pelo_molde"):
        raise Erro(f"{saida.name} já existe e não foi feito pelo molde: troque a 'versao' no roteiro (nunca sobrescrevo entrega)")
    est["feito_pelo_molde"] = True; est["molde"] = VERSAO_MOLDE
    conf = dict(versao=v, saida=str(saida), molde=VERSAO_MOLDE, inicio=time.strftime("%Y-%m-%d %H:%M:%S"))
    log(f"molde · {pasta.name} · {v} · {len(rot['falas'])} falas · {len(rot.get('cenas', []))} cenas")
    if a.so_conferencia:
        if not saida.exists(): raise Erro(f"não há {saida.name} para conferir")
        antes = ler(pasta / "_CLAUDE/conferencia.json", {}) or {}
        FT = ler(mdir / "palavras.json"); conf = dict(antes)
        conf["roteiro"] = conferir.estatica(rot)
        with et("conferencia"): conf.update(conferir.tudo(saida, rot, hdir, mdir, FT))
        conf["reconferencia_s"] = et.t.get("conferencia")
        return fechar(conf, pasta, mdir, et, saida, so_conf=True)

    with et("roteiro"):
        conf["roteiro"] = conferir.estatica(rot)
        grave = conf["roteiro"]["proibido_na_tela"] + conf["roteiro"]["nome_proibido_na_tela"]
        if grave and not a.forcar:
            gravar(pasta / "_CLAUDE/conferencia.json", conf)
            raise Erro("palavra ou nome proibido no texto da tela: " + "; ".join(grave))
    with et("transcricao"):
        transcr = {}
        for f in rot["falas"]:
            if f["_bruto"] not in transcr: transcr[f["_bruto"]] = corte.transcricao(pasta, f["_bruto"], rot.get("prompt"))
    with et("corte"):
        cut, tl, novo = corte.cortar(pasta, rot, v, est, transcr, manter=a.so_som); gravar(mdir / "estado.json", est)
        conf["corte"] = dict(est.get("corte", {}), duracao_fala=round(tl["duration"], 2), trechos=len(tl["segments"]))
    with et("palavras"):
        FT = corte.palavras(rot, tl, transcr); gravar(mdir / "palavras.json", FT)
    fps = tl["fps"]; fim = tl["frames"] / fps
    cta = rot.get("cta") or {}
    extra = float(cta.get("dur", 3.0)) if cta else float(rot.get("segura_fim", 0.0))
    dur = fim + round(extra * fps) / fps
    ed.mkdir(exist_ok=True)
    base = (mdir / "base-previa.mp4") if a.rapido else (ed / f"{nome}_{v}_corte-limpo.mp4")
    artes = (mdir / "artes-previa.mov") if a.rapido else (ed / f"{nome}_{v}_artes.mov")
    if not a.so_som:
        with et("recorte"):
            pl = recorte.planos(pasta, rot, tl, cut, mdir, lay)
            recorte.folha_recortes(cut, pl, tl, mdir / "recortes.jpg")
            conf["recortes"] = [dict(de=p["ini_s"], ate=p["fim_s"], quem=p["quem"], tipo=p["tipo"], zoom=p["e"], motivo=p["motivo"],
                                     incerto=p["incerto"], vizinho_cortado=p["vizinho_cortado"], grupo=p["grupo"]) for p in pl]
        with et("base"):
            bs = assinatura(pl, tl.get("edl_sig"), lay, round(dur, 3), a.rapido, sig_arquivo(cut))
            if est.get("base_sig") != bs or not base.exists():
                recorte.render_base(cut, pl, tl, dur - fim, base, lay, a.rapido); est["base_sig"] = bs; gravar(mdir / "estado.json", est)
            else:
                log("   base já feita (cache)")
        # texto da própria gravação fora da zona segura: lido no corte limpo enquanto o HyperFrames renderiza
        rtx = {}; tt = None
        if est.get("texto_base_sig") != est.get("base_sig"):
            def _ler():
                try: rtx["r"] = recorte.texto_na_base(base, pl, lay, rot, mdir)
                except Exception as ex: rtx["erro"] = str(ex)
            tt = threading.Thread(target=_ler); tt.start()
        with et("cenas"):
            info = cenas.montar(rot, FT, fim, dur, hdir, f"{nome}_{v}")
            gravar(mdir / "cenas.json", info)
        with et("render_artes"):
            hs = assinatura((hdir / "index.html").read_text(encoding="utf-8"))
            if est.get("artes_sig") != hs or not artes.exists():
                w = a.workers or max(1, min(8, (os.cpu_count() or 4) - 2))
                tmp = hdir / "renders" / "artes.mov"; tmp.unlink(missing_ok=True)
                r = hf(hdir, "render", ".", "-o", "renders/artes.mov", "--format", "mov", "--fps", str(fps), "--workers", str(w), "--quiet", ok=False)
                if not tmp.exists(): raise Erro("render do HyperFrames falhou:\n" + (r.stdout or "")[-2000:] + (r.stderr or "")[-2000:])
                # camada das artes em QuickTime Animation (sem perda, com alfa): ~10x menor que o ProRes 4444 do render
                sh(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "qtrle", "-pix_fmt", "argb", artes]); tmp.unlink()
                est["artes_sig"] = hs; est["workers"] = w; gravar(mdir / "estado.json", est)
            else:
                log("   artes já renderizadas (cache)")
        if tt:
            with et("texto_da_gravacao"):
                tt.join(); feitos = []
                for volta in range(3):
                    ach = (rtx.get("r") or ([], None))[0]
                    if not ach: break
                    aj = ler(mdir / "ajustes_texto.json", {})
                    if aj.get("cut") != sig_arquivo(cut): aj = {"cut": sig_arquivo(cut)}
                    mudou = set()
                    for k, caixa, txt, sair in ach:
                        if k in mudou: continue
                        q = pl[k]; novo = recorte.desviar_texto(q, caixa, lay, tl["width"], tl["height"], sair)
                        if novo:
                            aj[f'{q["a"]}-{q["b"]}'] = {"recorte": novo, "motivo": f"texto da gravação: {txt[:30]}"}; mudou.add(k)
                            feitos.append(dict(tomada=k, de=q["ini_s"], ate=q["fim_s"], texto=txt, recorte=novo))
                            log(f"   texto da gravação '{txt[:30]}' em {q['ini_s']}-{q['fim_s']} s: recorte ajustado")
                        else:
                            log(f"   texto da gravação '{txt[:30]}' em {q['ini_s']}-{q['fim_s']} s: sem ajuste possível")
                    if not mudou: break
                    gravar(mdir / "ajustes_texto.json", aj)
                    pl = recorte.planos(pasta, rot, tl, cut, mdir, lay)
                    recorte.render_base(cut, pl, tl, dur - fim, base, lay, a.rapido)
                    est["base_sig"] = assinatura(pl, tl.get("edl_sig"), lay, round(dur, 3), a.rapido, sig_arquivo(cut))
                    rtx["r"] = recorte.texto_na_base(base, pl, lay, rot, mdir)
                if feitos: recorte.folha_recortes(cut, pl, tl, mdir / "recortes.jpg")
                sobra = (rtx.get("r") or ([], None))[0]
                conf["texto_da_gravacao"] = dict(ajustes=feitos, sobrou=[dict(tomada=k, texto=t) for k, _, t, _ in sobra],
                                                 leitor=(rtx.get("r") or ([], None))[1], erro=rtx.get("erro"))
                est["texto_base_sig"] = est["base_sig"]; gravar(mdir / "estado.json", est)
                conf["recortes"] = [dict(de=p["ini_s"], ate=p["fim_s"], quem=p["quem"], tipo=p["tipo"], zoom=p["e"], motivo=p["motivo"],
                                         incerto=p["incerto"], vizinho_cortado=p["vizinho_cortado"], grupo=p["grupo"], ajuste=p.get("ajuste"))
                                    for p in pl]
    else:
        info = ler(mdir / "cenas.json")
        if not info or not saida.exists(): raise Erro("--so-som precisa do vídeo já feito uma vez por este molde")
    with et("som"):
        av_som = []; ev = som.eventos(rot, FT, fim, bool(cta), av_som); sdir = mdir / "som"
        conf["som"] = som.mixar(cut, ev, dur, sdir); conf["som"]["efeitos"] = ev; conf["som"]["avisos"] = av_som
    with et("final"):
        if a.so_som: trocar_som(saida, sdir / "mix.wav", dur)
        else: compor_final(base, artes, sdir / "mix.wav", saida, dur, a.rapido)
    if not a.so_som and not a.rapido:
        with et("texto_no_final"):                          # texto da gravação que o portão leria fora da zona: reenquadra
            feitos = (conf.get("texto_da_gravacao") or {}).get("ajustes", []) if isinstance(conf.get("texto_da_gravacao"), dict) else []
            ach = recorte.texto_fora_final(saida, pl, lay, artes); volta = 0
            while ach and volta < 3:
                volta += 1
                aj = ler(mdir / "ajustes_texto.json", {})
                if aj.get("cut") != sig_arquivo(cut): aj = {"cut": sig_arquivo(cut)}
                mudou = set()
                for k, caixa, txt, sair, *_ in ach:
                    if k in mudou: continue
                    q = pl[k]; novo = recorte.desviar_texto(q, caixa, lay, tl["width"], tl["height"], sair)
                    if novo:
                        aj[f'{q["a"]}-{q["b"]}'] = {"recorte": novo, "motivo": f"texto da gravação: {txt[:30]}"}; mudou.add(k)
                        feitos.append(dict(tomada=k, de=q["ini_s"], ate=q["fim_s"], texto=txt, recorte=novo, onde="final"))
                        log(f"   texto da gravação '{txt[:30]}' em {q['ini_s']}-{q['fim_s']} s: recorte ajustado")
                    else:
                        log(f"   texto da gravação '{txt[:30]}' em {q['ini_s']}-{q['fim_s']} s: sem ajuste possível")
                if not mudou: break
                gravar(mdir / "ajustes_texto.json", aj)
                pl = recorte.planos(pasta, rot, tl, cut, mdir, lay)
                recorte.render_base(cut, pl, tl, dur - fim, base, lay, a.rapido)
                est["base_sig"] = assinatura(pl, tl.get("edl_sig"), lay, round(dur, 3), a.rapido, sig_arquivo(cut))
                est["texto_base_sig"] = est["base_sig"]; gravar(mdir / "estado.json", est)
                compor_final(base, artes, sdir / "mix.wav", saida, dur, a.rapido)
                ach = recorte.texto_fora_final(saida, pl, lay, artes)
            if ach:
                # o que sobrou é texto da PRÓPRIA GRAVAÇÃO (a camada das artes está transparente ali): o portão não lê esses
                # instantes, como faz com tela gravada (bloco "contida" da skill). Fica anotado na conferência.
                fx = []
                for *_, t0, t1 in sorted(ach, key=lambda z: z[-2]):
                    a0, a1 = max(0.0, t0 - 0.4), t1 + 0.4
                    if fx and a0 <= fx[-1][1]: fx[-1][1] = max(fx[-1][1], a1)
                    else: fx.append([a0, a1])
                pj = ler(hdir / "projeto.json", {}); pj["blocos"] = [{"cena": "contida", "de": round(x, 2), "ate": round(y, 2)} for x, y in fx]
                gravar(hdir / "projeto.json", pj)
                conf.setdefault("texto_da_gravacao", {})["portao_sem_ler"] = [dict(de=round(x, 2), ate=round(y, 2)) for x, y in fx]
                conf["texto_da_gravacao"]["textos_que_sobraram"] = sorted({z[2] for z in ach})
                log(f"   texto da gravação que não saiu do quadro: {sorted({z[2] for z in ach})}; o portão não lê {fx}")
            if feitos:
                recorte.folha_recortes(cut, pl, tl, mdir / "recortes.jpg")
                conf.setdefault("texto_da_gravacao", {})["ajustes"] = feitos
                conf["recortes"] = [dict(de=p["ini_s"], ate=p["fim_s"], quem=p["quem"], tipo=p["tipo"], zoom=p["e"], motivo=p["motivo"],
                                         incerto=p["incerto"], vizinho_cortado=p["vizinho_cortado"], grupo=p["grupo"], ajuste=p.get("ajuste"))
                                    for p in pl]
    (sdir / "mix.wav").unlink(missing_ok=True)
    leve_f = ren / f"{nome}_{v}-leve.mp4"; th = None
    if not a.rapido:
        th = threading.Thread(target=leve, args=(saida, leve_f)); th.start(); t_leve = time.time()
    if not a.rapido and not a.sem_editavel:
        with et("editavel"):
            vz = ed / f"{nome}_{v}_voz.wav"; ef = ed / f"{nome}_{v}_efeitos.wav"
            som.stems(sdir, conf["som"]["ganho_db"], vz, ef)
            editavel.srt(info["srt"], ed / f"{nome}_{v}.srt")
            mk = [(int(round(s[0] * fps)), f"{k:02d} {c['tipo']}", (c.get("texto") or c.get("num") or c.get("titulo") or " / ".join(c.get("linhas") or []) or "").replace("*", ""))
                  for k, (c, s) in enumerate(zip(rot.get("cenas", []), info["spans"]))]
            n = int(round(dur * fps)); xf = ed / f"{nome}_{v}.xml"
            editavel.xml(f"{nome}_{v}", int(fps), n, base, artes, vz, ef, mk, xf)
            conf["editavel"] = dict(pasta=str(ed), arquivos=sorted(p.name for p in ed.glob(f"{nome}_{v}*")),
                                    xml=editavel.validar(xf, fps), tamanho_mb=round(sum(p.stat().st_size for p in ed.glob(f"{nome}_{v}*")) / 1e6, 1))
    else:
        for x in ("voz_pre.wav", "efeitos_pre.wav"): (sdir / x).unlink(missing_ok=True)
    if not a.rapido and not a.sem_conferencia:
        with et("conferencia"):
            conf.update(conferir.tudo(saida, rot, hdir, mdir, FT))
    else:
        conf["medidas"] = conferir.medir(saida)
    if th:
        th.join(); et.t["leve (em paralelo)"] = round(time.time() - t_leve, 1)
        conf["leve"] = dict(arquivo=str(leve_f), tamanho_mb=round(leve_f.stat().st_size / 1e6, 1))
    # limpeza: clipes de trabalho do render_cut e sobras
    for p in (pasta / "_CLAUDE/edit/clips").glob("full_*"): p.unlink(missing_ok=True)
    shutil.rmtree(hdir / "renders" / ".hf-segments", ignore_errors=True)
    conf["tempos_s"] = dict(et.t, total=et.total())
    est["ultima"] = dict(saida=str(saida), quando=time.strftime("%Y-%m-%d %H:%M:%S"), total_s=et.total()); gravar(mdir / "estado.json", est)
    gravar(pasta / "_CLAUDE/conferencia.json", conf); gravar(mdir / "conferencia.json", conf)
    return fechar(conf, pasta, mdir, et, saida)


def fechar(conf, pasta, mdir, et, saida, so_conf=False):
    p = conf.get("portao", {}).get("resultado", "—"); m = conf.get("medidas", {})
    log(f"\nPRONTO {saida.name} · {m.get('duracao')} s · {m.get('lufs')} LUFS · pico {m.get('pico_dbtp')} dBTP · portão {p} · "
        f"dados {conf.get('dados_pessoais', {}).get('achados', '—')} · fala {conf.get('whisper', {}).get('igual_pct', '—')}% · "
        f"{'reconferência' if so_conf else 'total'} {et.total()} s")
    av = []
    inc = [f"{r['de']}-{r['ate']} s" for r in conf.get("recortes", []) if r.get("incerto")]
    if inc: av.append(f"rosto de quem fala INCERTO em {', '.join(inc)}: confira {mdir / 'recortes.jpg'} e ponha quem_x no roteiro")
    viz = [f"{r['de']}-{r['ate']} s" for r in conf.get("recortes", []) if r.get("vizinho_cortado")]
    if viz: av.append(f"rosto vizinho cortado na borda em {', '.join(viz)}")
    av += list((ler(mdir / "cenas.json", {}) or {}).get("avisos") or []) + list((conf.get("som") or {}).get("avisos") or [])
    if (conf.get("texto_da_gravacao") or {}).get("portao_sem_ler"): av.append(f"texto da gravação que não saiu do quadro {conf['texto_da_gravacao'].get('textos_que_sobraram')}: o portão não leu {conf['texto_da_gravacao']['portao_sem_ler']} (olhar a folha)")
    if (conf.get("corte") or {}).get("fala_baixa_protegida"): av.append(f"fala baixa mantida no corte (ouvir): {conf['corte']['fala_baixa_protegida']}")
    for k in ("numero_na_tela_sem_fala", "sem_aviso", "proibido_na_fala"):
        if conf["roteiro"].get(k): av.append(f"{k.replace('_', ' ')}: {'; '.join(conf['roteiro'][k])}")
    if (conf.get("whisper") or {}).get("palavras_faltando"): av.append(f"palavra do roteiro que o whisper não ouviu nem no trecho isolado (ouvir): {conf['whisper']['palavras_faltando']}")
    if (conf.get("whisper") or {}).get("numeros_faltando"): av.append(f"número dito que o whisper não ouviu no final: {conf['whisper']['numeros_faltando']}")
    if (conf.get("dados_pessoais") or {}).get("achados"): av.append(f"dados pessoais na tela: {conf['dados_pessoais']['achados']} achado(s)")
    if (conf.get("editavel") or {}).get("xml", {}).get("problemas"): av.append(f"XML: {conf['editavel']['xml']['problemas']}")
    conf["avisos"] = av; gravar(pasta / "_CLAUDE/conferencia.json", conf); gravar(mdir / "conferencia.json", conf)
    for x in av: log(f"ATENÇÃO: {x}")
    return 0 if p in ("PASSOU", "—") else 3


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Erro as e:
        print(f"\nERRO: {e}", file=sys.stderr); sys.exit(2)
