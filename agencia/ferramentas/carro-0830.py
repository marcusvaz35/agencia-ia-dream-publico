"""Edição rápida do vídeo das 08:30 (Eduardo no carro) no padrão do CEO — 2 comandos.

Padrão (clientes/eduardo-schroeder/GRADE-DIARIA.md, seção 08:30; referência referencias/carro-0830-padrao.mp4):
gancho de fala no começo · headline em caixa branca CENTRALIZADA com texto centralizado (preto negrito, altura do peito,
primeiros ~5 s) · legenda 1 palavra por vez (branca, sombra, centro, logo acima da headline) · nenhum respiro
≥ 0,2 s · sem muletas ("éééé", "então", "iiii") e sem frase repetida (fica a última versão, a certa) · sem trilha.

1) PREPARAR (≈ 2–3 min): converte HDR→SDR no disco interno, transcreve palavra por palavra, marca sozinho as
   muletas e repetições e escreve <pasta>/texto.txt (para ler) e <pasta>/plano.json (para ajustar).
     uv run --directory ~/.claude/skills/editor-video python "<este arquivo>" preparar "<bruto.MOV>"
2) Ajustar plano.json: "headline", "gancho" ([i, j] = palavras que vão para o começo), "cortar_extra"
   (["i-j", ...]), "manter" (["i-j"] para desmarcar um corte automático), "trocar" ({"i": "palavra certa"}).
   Opcionais (21/11/2026): "onda": true (corta pelo tempo da onda: emenda ~0,12 s, tira pausa escondida dentro de
   palavra esticada pelo Whisper), "hl_y" (topo da caixa), "leg_y" (centro da legenda com headline),
   "leg_y_depois" (centro da legenda depois que a headline sai), "hl_tam" (fonte da headline) — para respeitar a zona segura do CEO
   (fora dos 14% de cima e dos 35% de baixo: texto entre y 269 e 1248).
3) RENDERIZAR (≈ 3–5 min): corta, monta gancho + corpo, aplica headline e legenda, volume −14 LUFS e grava o
   final + a versão leve (< 9,5 MB, para enviar pelo navegador) + 6 quadros para conferir.
     uv run --directory ~/.claude/skills/editor-video python "<este arquivo>" renderizar "<pasta>/plano.json" "<saida.mp4>"
"""
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
TRABALHO = Path.home() / 'Movies' / 'agencia-carro'
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'  # índice 0 = Bold
SKILL = Path.home() / '.claude' / 'skills' / 'editor-video' / 'helpers'

# Medidas da referência (720x1280 → 1080x1920)
HL_X, HL_Y, HL_TAM, HL_LARG = 140, 1300, 58, 740      # headline: margem esq., topo, fonte, largura máx. do texto
LEG_Y, LEG_TAM = 1230, 76                             # legenda: centro vertical da palavra, fonte
GAP_MAX = 0.16      # silêncio máximo que fica dentro de um trecho (regra: nada ≥ 0,2 s)
PAD_INI, PAD_FIM = 0.05, 0.22  # 18/11: o Whisper marca o fim das palavras cedo; 0.08 cortava a última sílaba

MULETAS_SEMPRE = {'eh', 'ehh', 'ah', 'ahn', 'hã', 'han', 'hum', 'humm', 'hmm', 'uh', 'ãh', 'ã', 'éé', 'ééé', 'eee', 'iii'}
MULETAS_SE_ARRASTADA = {'é', 'e', 'i', 'então', 'entao', 'tipo', 'assim', 'né', 'aí', 'ai', 'bom', 'olha'}


def norm(t):
    t = unicodedata.normalize('NFC', t.lower())
    return re.sub(r"[^\wà-úç]+", '', t)


def sh(cmd):
    subprocess.run(cmd, check=True)


def fonte(tam):
    return ImageFont.truetype(AVENIR, tam, index=0)


# ---------------------------------------------------------------- preparar
def preparar(bruto):
    t0 = time.time()
    bruto = Path(bruto).absolute()
    pasta = TRABALHO / bruto.stem
    pasta.mkdir(parents=True, exist_ok=True)
    trc = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                          '-of', 'csv=p=0', str(bruto)], capture_output=True, text=True).stdout.strip().strip(',')
    sdr = pasta / f'{bruto.stem}-sdr.mp4'
    if not sdr.exists():
        if trc in ('arib-std-b67', 'smpte2084'):
            sh(['avconvert', '-s', str(bruto), '-p', 'Preset1920x1080', '-o', str(sdr), '--replace'])
        else:
            sh(['ffmpeg', '-v', 'error', '-y', '-i', str(bruto), '-c', 'copy', str(sdr)])
    # Trava (16/11/2026): o -sdr.mp4 tem de ser SDR de verdade (bt709). Uma vez saiu HEVC 10 bits ainda em HLG e o vídeo
    # final ficou amarelado/lavado. Se não for bt709, reconverte com avconvert.
    trc2 = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                           '-of', 'csv=p=0', str(sdr)], capture_output=True, text=True).stdout.strip().strip(',')
    if trc in ('arib-std-b67', 'smpte2084') and trc2 != 'bt709':
        sdr.unlink()
        sh(['avconvert', '-s', str(bruto), '-p', 'Preset1920x1080', '-o', str(sdr), '--replace'])
        trc2 = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                               '-of', 'csv=p=0', str(sdr)], capture_output=True, text=True).stdout.strip().strip(',')
        if trc2 != 'bt709':
            raise SystemExit(f'ERRO: a conversão HDR→SDR não saiu bt709 ({trc2}); não siga: o vídeo ficaria amarelado.')
    t1 = time.time()
    sys.path.insert(0, str(SKILL))
    from transcribe import transcribe_one  # noqa: E402
    tj = transcribe_one(sdr, edit_dir=pasta, verbose=False)
    words = json.loads(Path(tj).read_text())['words']
    t2 = time.time()

    pal = [{'i': i, 'texto': w['text'].strip(), 'ini': round(w['start'], 3), 'fim': round(w['end'], 3), 'cortar': '', }
           for i, w in enumerate(words)]
    # muletas
    for k, p in enumerate(pal):
        n = norm(p['texto'])
        dur = p['fim'] - p['ini']
        antes = p['ini'] - pal[k - 1]['fim'] if k else 1
        depois = pal[k + 1]['ini'] - p['fim'] if k + 1 < len(pal) else 1
        if n in MULETAS_SEMPRE or re.fullmatch(r'(e|é|i|a|ã)\1{1,}', n or 'x'):
            p['cortar'] = 'muleta'
        elif n in MULETAS_SE_ARRASTADA and (dur > 0.45 or (antes > 0.3 and depois > 0.3)):
            p['cortar'] = 'muleta (arrastada/solta)'
    # repetições / começos falsos: bloco de n palavras que se repete logo adiante → corta a 1ª versão
    ns = [norm(p['texto']) for p in pal]
    for n in range(6, 0, -1):
        for i in range(len(pal) - n):
            if any(pal[k]['cortar'] for k in range(i, i + n)) or not all(ns[i:i + n]):
                continue
            for salto in range(0, 4):  # até 3 palavras soltas entre as duas versões
                j = i + n + salto
                if j + n <= len(pal) and ns[i:i + n] == ns[j:j + n]:
                    if salto == 0:  # "a gente dá, a gente dá…" = começo falso → corta a 1ª
                        for k in range(i, j):
                            if not pal[k]['cortar']:
                                pal[k]['cortar'] = f'repetição (fica a de #{j})'
                    elif n >= 3:  # pode ser correção OU paralelismo de propósito → só sugere
                        for k in range(i, j):
                            if not pal[k]['cortar']:
                                pal[k]['sugestao'] = f'talvez repetição (fica a de #{j})'
                    break
    plano = {'fonte': str(sdr), 'headline': '', 'gancho': None, 'cortar_extra': [], 'manter': [], 'trocar': {},
             'headline_seg': 5.0, 'palavras': pal}
    (pasta / 'plano.json').write_text(json.dumps(plano, ensure_ascii=False, indent=1))
    escrever_texto(pasta, pal)
    print(f'pasta: {pasta}\nSDR {t1 - t0:.0f}s · transcrição {t2 - t1:.0f}s · {len(pal)} palavras · '
          f'{sum(1 for p in pal if p["cortar"])} marcadas para cortar')
    print(f'leia: {pasta / "texto.txt"}')


def escrever_texto(pasta, pal):
    linhas, atual = [], []
    for p in pal:
        atual.append(p)
        if re.search(r'[.?!]$', p['texto']) or len(atual) >= 28:
            linhas.append(atual)
            atual = []
    if atual:
        linhas.append(atual)
    out = []
    for ln in linhas:
        txt = ' '.join(f"[{p['texto']}]" if p['cortar'] else ('{' + p['texto'] + '}' if p.get('sugestao') else p['texto'])
                       for p in ln)
        out.append(f"#{ln[0]['i']}-{ln[-1]['i']} ({ln[0]['ini']:.1f}s) {txt}")
    out.append('\n[entre colchetes] = cortado automaticamente (muleta ou começo falso repetido)'
               '\n{entre chaves} = talvez repetição/correção — decidir (cortar_extra) ou deixar')
    (pasta / 'texto.txt').write_text('\n'.join(out))


# ---------------------------------------------------------------- renderizar
def faixas(lista):
    r = set()
    for f in lista:
        a, _, b = str(f).partition('-')
        r.update(range(int(a), int(b or a) + 1))
    return r


def trechos(pal, idx):
    """Palavras mantidas (em ordem) → trechos [ini, fim] da fonte sem respiro ≥ 0,2 s."""
    seg = []
    for k, i in enumerate(idx):
        p = pal[i]
        ini = p['ini'] - PAD_INI
        fim = p['fim'] + PAD_FIM
        if k + 1 < len(idx) and idx[k + 1] == i + 1:
            fim = min(fim, pal[i + 1]['ini'])  # não invade a próxima palavra
        elif k + 1 < len(idx) or True:
            if i + 1 < len(pal):
                fim = min(fim, pal[i + 1]['ini'] + 0.06)  # palavra seguinte cortada: deixa terminar a atual sem pegar a muleta
        if seg and idx[k - 1] == i - 1 and p['ini'] - pal[i - 1]['fim'] < GAP_MAX:
            seg[-1][1] = max(seg[-1][1], fim)
        else:
            if k and seg and idx[k - 1] == i - 1:
                ini = max(ini, pal[i - 1]['fim'])
            seg.append([max(0.0, ini), fim, []])
        seg[-1][2].append(i)
    return seg


def silencios_onda(fonte, min_s=0.10, mais_db=0.0):
    """Silêncios medidos na onda (mesma medida do portão: corte_por_onda, janelas de 10 ms). "mais_db" sobe o limiar:
    depois do loudnorm o portão mede o final com um limiar uns 3–4 dB mais alto (em relação à fala) que o da fonte."""
    sys.path.insert(0, str(SKILL))
    import corte_por_onda as onda  # noqa: E402
    db = onda.envelope(Path(fonte), None)
    th = onda.threshold(db) + mais_db
    runs, ini = [], None
    for k, v in enumerate(db):
        if v < th and ini is None:
            ini = k
        if v >= th and ini is not None:
            if (k - ini) * onda.HOP_S >= min_s:
                runs.append((ini * onda.HOP_S, k * onda.HOP_S))
            ini = None
    return runs


def trechos_onda(pal, idx, sil, pad_ini=0.05, pad_fim=0.07, gap_max=0.14):
    """21/11/2026 — trechos pelo tempo da ONDA (não do Whisper): cada emenda deixa ~0,12 s e nenhum silêncio
    medido de 0,14 s ou mais fica dentro de um trecho (o Whisper às vezes "estica" a palavra por cima de uma pausa).
    Grava em cada palavra 'ini_onda' (início real da fala), usado na legenda."""
    def dentro(t):
        return next(((a, b) for a, b in sil if a <= t < b), None)

    for p in pal:  # início real: se o Whisper pôs o começo dentro de um silêncio, a fala começa no fim dele
        s = dentro(p['ini'])
        p['ini_onda'] = round(s[1], 3) if s and s[1] < p['fim'] + 0.4 else p['ini']
    for k, p in enumerate(pal):  # fim real: o Whisper costuma marcar cedo; vai até o silêncio seguinte
        ini, fim = p['ini'], p['fim']
        prox = pal[k + 1]['ini_onda'] if k + 1 < len(pal) else fim + 1
        s = next(((a, b) for a, b in sil if a < fim <= b), None)
        if s:
            fim2 = s[0]
        else:
            s = next(((a, b) for a, b in sil if fim < a <= min(fim + 0.35, prox)), None)
            fim2 = s[0] if s else fim
        fim2 = min(fim2, prox)
        if fim2 <= p['ini_onda'] + 0.03:  # palavra "dentro" de um silêncio (som baixinho): fica o tempo do Whisper
            p['ini_onda'], fim2 = ini, min(fim, prox)
        p['fim_onda'] = round(fim2, 3)
    # grupos de palavras seguidas (sem palavra cortada no meio)
    grupos = []
    for k, i in enumerate(idx):
        if grupos and idx[k - 1] == i - 1:
            grupos[-1].append(i)
        else:
            grupos.append([i])
    seg = []
    for g in grupos:
        p0, p1 = pal[g[0]], pal[g[-1]]
        a = p0['ini_onda'] - pad_ini
        b = p1['fim_onda'] + pad_fim
        if g[0] > 0:  # a palavra anterior foi cortada: não pega o fim dela
            a = max(a, pal[g[0] - 1]['fim_onda'])
        if g[-1] + 1 < len(pal):  # a próxima foi cortada: não pega o começo dela
            b = min(b, pal[g[-1] + 1]['ini_onda'])
        a = max(0.0, a)
        # quebra nos silêncios que ficaram dentro do grupo
        partes, cur = [], a
        for s0, s1 in sil:
            if s1 - s0 >= gap_max and s0 + pad_fim > cur + 0.02 and s1 - pad_ini < b - 0.02 and s0 >= a and s1 <= b:
                partes.append([cur, s0 + pad_fim])
                cur = s1 - pad_ini
        partes.append([cur, b])
        meus = [[pa, pb, []] for pa, pb in partes]
        for i in g:  # cada palavra vai para o pedaço em que ela começa
            t = pal[i]['ini_onda']
            alvo = next((x for x in meus if x[0] - 0.01 <= t < x[1]), None)
            if alvo is None:
                alvo = min(meus, key=lambda x: min(abs(t - x[0]), abs(t - x[1])))
            alvo[2].append(i)
        # pedaço sem palavra logo depois de um com 2+ palavras: se a última palavra do anterior está mais nele
        # (o Whisper esticou a palavra por cima da pausa), ela passa para ele e a legenda entra no tempo certo
        for k in range(1, len(meus)):
            ant, x = meus[k - 1], meus[k]
            if not x[2] and len(ant[2]) >= 2:
                p = pal[ant[2][-1]]
                if min(p['fim'], x[1]) - max(p['ini'], x[0]) > min(p['fim'], ant[1]) - max(p['ini'], ant[0]):
                    x[2].append(ant[2].pop())
                    p['ini_onda'] = round(x[0] + pad_ini, 3)
        # pedaço sem palavra e curto (< 0,3 s) = estalo de boca, respiração ou ruído entre frases: sai.
        # Pedaço sem palavra e mais longo fica (pode ser fala que o Whisper não pegou): conferir na folha/ouvindo.
        seg.extend(x for x in meus if x[2] or x[1] - x[0] >= 0.3)
    return [x for x in seg if x[1] - x[0] > 0.02]


def no_quadro(segs):
    """21/11/2026: encaixa cada trecho na grade de quadros (1/30 s) e tira sobreposição. Antes, o vídeo ganhava
    até 1 quadro por trecho e o áudio era escolhido em blocos de 1024 amostras: com muitos trechos a imagem
    atrasava em relação à voz (0,3 s no fim de um vídeo de 67 trechos)."""
    out, ult = [], 0
    for a, b, ids in segs:
        i0, i1 = max(round(a * FPS), ult), round(b * FPS)
        if i1 > i0:
            out.append([i0 / FPS, i1 / FPS, ids])
            ult = i1
        elif out:
            out[-1][2].extend(ids)
    return out


def render_parte(fonte, segs, saida):
    # quadros k/30 com início ≤ k/30 < fim (tolerância de meio quadro); o áudio em blocos de exatamente 1 quadro
    expr = '+'.join(f'between(t,{a - 0.008:.4f},{b - 0.025:.4f})' for a, b, _ in segs)
    sr = int(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=sample_rate',
                             '-of', 'csv=p=0', fonte], capture_output=True, text=True).stdout.strip() or 48000)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', fonte, '-filter_complex',
        f"[0:v]fps={FPS},select='{expr}',setpts=N/{FPS}/TB,scale={W}:{H},setsar=1[v];"
        f"[0:a]asetnsamples=n={sr // FPS}:p=1,aselect='{expr}',asetpts=N/SR/TB[a]",
        '-map', '[v]', '-map', '[a]', '-c:v', 'h264_videotoolbox', '-b:v', '20M', '-c:a', 'pcm_s16le', saida])


def caixa_headline(img, texto):
    f = fonte(HL_TAM)
    palavras, linhas, atual = texto.split(), [], ''
    for w in palavras:
        t = (atual + ' ' + w).strip()
        if f.getlength(t) <= HL_LARG:
            atual = t
        else:
            linhas.append(atual)
            atual = w
    linhas.append(atual)
    d = ImageDraw.Draw(img)
    # Padrão do CEO (11/11/2026): caixa centralizada na tela e texto centralizado dentro dela
    passo, padx, pady = int(HL_TAM * 1.25), 30, 14
    larg = max(f.getlength(ln) for ln in linhas) + 2 * padx
    x0 = (W - larg) / 2
    alt = passo * len(linhas) + 2 * pady
    d.rounded_rectangle([x0, HL_Y, x0 + larg, HL_Y + alt], radius=22, fill='white')
    y = HL_Y + pady
    for ln in linhas:
        topo = f.getbbox(ln)
        d.text(((W - f.getlength(ln)) / 2, y + (passo - (topo[3] + topo[1])) / 2), ln, font=f, fill='black')
        y += passo


def quadro(palavra, headline, caminho, leg_y=None):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if headline:
        caixa_headline(img, headline)
    if palavra:
        f = fonte(LEG_TAM)
        lw = f.getlength(palavra)
        x, y = (W - lw) / 2, (leg_y or LEG_Y) - LEG_TAM * 0.6
        sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).text((x + 2, y + 3), palavra, font=f, fill=(0, 0, 0, 200))
        img = Image.alpha_composite(img, sombra.filter(ImageFilter.GaussianBlur(4)))
        ImageDraw.Draw(img).text((x, y), palavra, font=f, fill='white')
    img.save(caminho)


def renderizar(plano_path, saida):
    t0 = time.time()
    plano_path = Path(plano_path)
    pasta = plano_path.parent
    pl = json.loads(plano_path.read_text())
    # 21/11/2026: posição ajustável pelo plano ("hl_y" = topo da caixa, "leg_y" = centro da legenda), para manter
    # o texto fora dos 14% de cima e dos 35% de baixo (zona segura pedida pelo CEO) quando o peito fica baixo.
    global HL_Y, LEG_Y, HL_TAM
    HL_Y, LEG_Y = int(pl.get('hl_y', HL_Y)), int(pl.get('leg_y', LEG_Y))
    HL_TAM = int(pl.get('hl_tam', HL_TAM))  # headline de 1 linha curta pode ser um pouco maior (largura máx. 740)
    pal = pl['palavras']
    for k, v in pl.get('trocar', {}).items():
        pal[int(k)]['texto'] = v
    cortar = {p['i'] for p in pal if p['cortar']} | faixas(pl.get('cortar_extra', []))
    cortar -= faixas(pl.get('manter', []))
    gancho = set(range(pl['gancho'][0], pl['gancho'][1] + 1)) if pl.get('gancho') else set()
    corpo_idx = [p['i'] for p in pal if p['i'] not in cortar and p['i'] not in gancho]
    gancho_idx = [i for i in sorted(gancho) if i not in cortar]

    partes, tempo_palavra = [], []  # (arquivo, duração) e (i, t_saida_ini)
    sil = None
    t_out = 0.0
    for nome, idx in (('gancho', gancho_idx), ('corpo', corpo_idx)):
        if not idx:
            continue
        if pl.get('onda'):
            if sil is None:
                sil = silencios_onda(pl['fonte'], mais_db=float(pl.get('onda_mais_db', 0)))
            segs = trechos_onda(pal, idx, sil)
        else:
            segs = trechos(pal, idx)
        segs = no_quadro(segs)
        arq = pasta / f'parte-{nome}.mov'
        render_parte(pl['fonte'], segs, str(arq))
        for a, b, ids in segs:
            for i in ids:
                tempo_palavra.append((i, t_out + max(0.0, pal[i].get('ini_onda', pal[i]['ini']) - a)))
            t_out += round((b - a) * FPS) / FPS
        partes.append(arq)
    dur = t_out
    t1 = time.time()

    # legenda (1 palavra por vez) + headline nos primeiros segundos → sequência de PNG com duração
    qd = pasta / 'quadros'
    qd.mkdir(exist_ok=True)
    for f in qd.glob('*.png'):
        f.unlink()
    hl_fim = min(pl.get('headline_seg', 5.0), dur)
    eventos = []
    for k, (i, t) in enumerate(tempo_palavra):
        fim = tempo_palavra[k + 1][1] if k + 1 < len(tempo_palavra) else dur
        eventos.append((t, fim, pal[i]['texto']))
    cortes_t = sorted({0.0, hl_fim, dur} | {e[0] for e in eventos} | {e[1] for e in eventos})
    lista, cache = [], {}
    for a, b in zip(cortes_t, cortes_t[1:]):
        if b - a < 1e-3:
            continue
        palavra = next((tx for s, e, tx in eventos if s <= a < e), '')
        hl = pl['headline'] if a < hl_fim else ''
        # 21/11/2026: "leg_y_depois" = onde a legenda fica depois que a headline sai (padrão: o mesmo lugar)
        ly = LEG_Y if hl else int(pl.get('leg_y_depois', LEG_Y))
        chave = (palavra, hl, ly)
        if chave not in cache:
            cache[chave] = qd / f'{len(cache):04d}.png'
            quadro(palavra, hl, cache[chave], ly)
        lista.append((cache[chave], b - a))
    txt = pasta / 'quadros.txt'
    txt.write_text(''.join(f"file '{p}'\nduration {d:.4f}\n" for p, d in lista) + f"file '{lista[-1][0]}'\n")
    conc = pasta / 'partes.txt'
    conc.write_text(''.join(f"file '{p}'\n" for p in partes))
    t2 = time.time()

    saida = Path(saida)
    leve = saida.with_name(saida.stem + '-leve.mp4')
    # 21/11/2026: volume em 2 passos. O loudnorm de 1 passo deixava o vídeo em −15,6 LUFS (o portão aceita
    # −14 ± 1,5). Mede a voz montada, aplica o ganho até −14 e um limitador em −1,8 dBFS (pico real ≤ −1 dBTP).
    med = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'concat', '-safe', '0', '-i', str(conc), '-vn', '-af',
                          'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    i0 = float(json.loads(med[med.rindex('{'):med.rindex('}') + 1])['input_i'])
    ganho = -14.0 - i0
    lim = f'alimiter=limit={10 ** (-1.8 / 20):.4f}:attack=5:release=60:level=0'
    for _ in range(4):  # o limitador come um pouco do volume: mede o resultado e corrige o ganho
        r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'concat', '-safe', '0', '-i', str(conc), '-vn', '-af',
                            f'volume={ganho:.2f}dB,{lim},aresample=48000,ebur128=peak=true', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        i1 = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
        if abs(i1 + 14.0) <= 0.15:
            break
        ganho += -14.0 - i1
    cadeia_audio = f'volume={ganho:.2f}dB,{lim},aresample=48000,asplit[a1][a2]'
    kbps = int(9.3 * 8 * 1024 / dur) - 130
    sh(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(conc),
        '-f', 'concat', '-safe', '0', '-i', str(txt), '-filter_complex',
        f'[1:v]fps={FPS},format=rgba[t];[0:v][t]overlay=0:0:shortest=1,format=yuv420p,split[v1][v2];'
        '[0:a]' + cadeia_audio,
        '-map', '[v1]', '-map', '[a1]', '-c:v', 'h264_videotoolbox', '-b:v', '12M',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(saida),
        '-map', '[v2]', '-map', '[a2]', '-c:v', 'libx264', '-preset', 'fast', '-b:v', f'{kbps}k',
        '-maxrate', f'{int(kbps * 1.5)}k', '-bufsize', f'{kbps * 2}k',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(leve)])
    t3 = time.time()
    folha = saida.with_name(saida.stem + '-conferir.jpg')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(saida), '-vf',
        f'fps=6/{dur:.2f},scale=270:-1,tile=6x1', '-frames:v', '1', str(folha)])
    texto_final = ' '.join(pal[i]['texto'] for i, _ in tempo_palavra)
    (saida.with_name(saida.stem + '-texto.txt')).write_text(texto_final)
    print(f'final: {saida} ({dur:.1f}s) · leve: {leve} ({leve.stat().st_size / 1e6:.1f} MB) · conferir: {folha}')
    print(f'tempos: cortes {t1 - t0:.0f}s · textos {t2 - t1:.0f}s · render {t3 - t2:.0f}s · total {time.time() - t0:.0f}s')


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'preparar':
        preparar(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == 'renderizar':
        renderizar(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
