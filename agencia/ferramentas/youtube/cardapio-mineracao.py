#!/usr/bin/env python3
"""Cardápio visual da mineração de YouTube para o CEO escolher o próximo vídeo.
Uso: uv run --with pillow python ferramentas/youtube/cardapio-mineracao.py <02b-selecionados-detalhe.csv> <pasta-saida> [--top N]
Lê o CSV (separador ';' ou ','), baixa SÓ a miniatura pública (i.ytimg.com) de cada vídeo para <pasta-saida>/thumbs/
e gera <pasta-saida>/cardapio-mineracao.png (uma folha) e cardapio-mineracao.md (tabela). Nada é estimado: só os números do CSV."""
import csv, os, sys, urllib.request, textwrap
from PIL import Image, ImageDraw, ImageFont

def fonte(tam, negrito=False):
    for p in (["/System/Library/Fonts/Supplemental/Arial Bold.ttf"] if negrito else []) + ["/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
        try: return ImageFont.truetype(p, tam)
        except Exception: pass
    return ImageFont.load_default()

def num(s):
    try: return int(float(str(s).replace('.', '').replace(',', '.'))) if str(s).strip().isdigit() or True else 0
    except Exception: return 0

def humano(n):
    try: n = float(n)
    except Exception: return "?"
    if n >= 1e6: return f"{n/1e6:.1f} mi".replace('.', ',')
    if n >= 1e3: return f"{n/1e3:.0f} mil"
    return str(int(n))

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    csv_path, saida = sys.argv[1], sys.argv[2]
    top = int(sys.argv[sys.argv.index('--top') + 1]) if '--top' in sys.argv else 7
    txt = open(csv_path, encoding='utf-8').read()
    delim = ';' if txt.split('\n', 1)[0].count(';') > txt.split('\n', 1)[0].count(',') else ','
    leitor = list(csv.reader(txt.splitlines(), delimiter=delim)); cab = leitor[0]; rows = []
    for lin in leitor[1:]:
        r = dict(zip(cab, lin))
        if len(lin) > len(cab):  # campo de texto com ';' dentro desloca colunas: nota e status são sempre as 2 últimas, risco a 3ª de trás
            r['nota_100'], r['status'], r['risco_direitos'] = lin[-2], lin[-1], lin[-3]
        rows.append(r)
    rows = rows[:top]
    os.makedirs(os.path.join(saida, 'thumbs'), exist_ok=True)
    W, H, TW, TH, PAD = 1500, 330, 480, 270, 24
    folha = Image.new('RGB', (W, PAD + len(rows) * (H + PAD)), (16, 17, 22))
    d = ImageDraw.Draw(folha)
    md = ["# Cardápio da mineração — escolha o próximo vídeo", "",
          "| # | Título original | Tradução | Canal | Inscritos | Views | Índice | Views/dia | Publicado | Duração | Risco de direitos | Nota | Link |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows):
        vid = r.get('id', '')
        th = os.path.join(saida, 'thumbs', f'{vid}.jpg')
        if not os.path.exists(th):
            for nome in ('maxresdefault', 'hqdefault'):
                try:
                    urllib.request.urlretrieve(f'https://i.ytimg.com/vi/{vid}/{nome}.jpg', th); Image.open(th).verify(); break
                except Exception:
                    if os.path.exists(th): os.remove(th)
        y = PAD + i * (H + PAD)
        d.rounded_rectangle([PAD, y, W - PAD, y + H], 14, fill=(28, 30, 38))
        try: folha.paste(Image.open(th).convert('RGB').resize((TW, TH)), (PAD + 20, y + 30))
        except Exception: d.rectangle([PAD + 20, y + 30, PAD + 20 + TW, y + 30 + TH], outline=(90, 90, 100)); d.text((PAD + 40, y + 150), "miniatura indisponível", font=fonte(22), fill=(160, 160, 170))
        x = PAD + 20 + TW + 30
        d.text((x, y + 24), f"{r.get('posicao', i+1)}.  Nota {r.get('nota_100','?')}/100", font=fonte(30, True), fill=(255, 205, 80))
        for k, linha in enumerate(textwrap.wrap(r.get('titulo_original', ''), 62)[:2]): d.text((x, y + 70 + k * 30), linha, font=fonte(26, True), fill=(245, 245, 250))
        for k, linha in enumerate(textwrap.wrap('(' + r.get('traducao_literal', '') + ')', 78)[:2]): d.text((x, y + 138 + k * 24), linha, font=fonte(19), fill=(170, 175, 190))
        d.text((x, y + 196), f"Canal: {r.get('canal','?')}   |   {humano(r.get('inscritos'))} inscritos   |   {humano(r.get('views'))} views", font=fonte(26, True), fill=(120, 220, 160))
        d.text((x, y + 236), f"Índice de explosão {r.get('indice','?')}x   |   {humano(r.get('views_dia'))} views/dia   |   {r.get('data_pub','?')}   |   {r.get('duracao','?')}", font=fonte(22), fill=(210, 215, 230))
        risco = r.get('risco_direitos', '')
        d.text((x, y + 274), "Direitos: " + textwrap.shorten(risco, 78, placeholder='…'), font=fonte(20), fill=(255, 150, 130))
        r = {k: str(v).replace('|', '/') for k, v in r.items() if k}; risco = risco.replace('|', '/')
        md.append(f"| {r.get('posicao', i+1)} | {r.get('titulo_original','')} | {r.get('traducao_literal','')} | {r.get('canal','')} | {r.get('inscritos','')} | {r.get('views','')} | {r.get('indice','')}x | {r.get('views_dia','')} | {r.get('data_pub','')} | {r.get('duracao','')} | {risco} | {r.get('nota_100','')} | {r.get('url','')} |")
    folha.save(os.path.join(saida, 'cardapio-mineracao.png'), optimize=True)
    open(os.path.join(saida, 'cardapio-mineracao.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n\nNúmeros lidos na tela do YouTube na data da coleta (coluna data_coleta do CSV). Índice = views ÷ inscritos.\n')
    print('ok', os.path.join(saida, 'cardapio-mineracao.png'))
main()
