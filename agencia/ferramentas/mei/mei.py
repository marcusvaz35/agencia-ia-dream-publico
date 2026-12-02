#!/usr/bin/env python3
"""Controle do MEI do CEO: notas, receitas sem nota, limite do ano, DAS e relatório mensal.

Os dados ficam em financeiro/mei/ (só no HD; fora do espelho do GitHub e do cofre).
Este script só anota e calcula. Ele não emite nota, não paga guia e não entra no gov.br.

Uso:
  mei.py nota  --data 2026-12-02 --tomador "Empresa X" --doc 00.000.000/0001-00 --tipo PJ
               --descricao "..." --valor 1500 [--atividade servico] [--status rascunho|emitida|cancelada]
               [--numero 12] [--chave ...] [--pdf caminho] [--obs ...]
  mei.py marcar --id 3 --status emitida [--numero 12] [--chave ...] [--pdf ...]
  mei.py receita --data 2026-12-02 --descricao "Pix de cliente PF" --valor 300 [--atividade servico]
  mei.py das    --competencia 2026-11 --valor 86.05 [--pago 2026-12-18]
  mei.py resumo [--ano 2026]
  mei.py relatorio --mes 2026-11        (Relatório Mensal das Receitas Brutas, em .md)
  mei.py prazos  [--hoje 2026-12-02]
  mei.py notas   [--mes 2026-12]
"""
import argparse, csv, datetime as dt, json, os, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PASTA = Path(os.environ.get('MEI_DIR', RAIZ / 'financeiro' / 'mei'))
NOTAS = PASTA / 'notas.csv'
RECEITAS = PASTA / 'receitas-sem-nota.csv'
DAS = PASTA / 'das.csv'
CONFIG = PASTA / 'config.json'

COL_NOTAS = ['id', 'data', 'competencia', 'tomador', 'doc_tomador', 'tipo_tomador', 'atividade',
             'descricao', 'valor', 'status', 'numero', 'chave', 'pdf', 'obs']
COL_REC = ['id', 'data', 'competencia', 'descricao', 'atividade', 'valor', 'obs']
COL_DAS = ['competencia', 'vencimento', 'valor', 'status', 'pago_em']
ATIVIDADES = ('comercio', 'industria', 'servico')
CONFIG_PADRAO = {
    'abertura': None,                      # "AAAA-MM" do CNPJ; preencher pela ficha
    'limites': {'2026': 81000, '2027': 110000, '2028': 140000},
    'limites_a_confirmar': ['2027', '2028'],
    'limite_mensal_abertura': {'2026': 6750, '2027': 9166.67, '2028': 11666.67},
    'avisos_pct': [70, 90, 100, 120],
}


def brl(v):
    s = f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return f'R$ {s}'


def data(s):
    return dt.date.fromisoformat(s)


def ler(arq, cols):
    if not arq.exists():
        return []
    with arq.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def gravar(arq, cols, linhas):
    PASTA.mkdir(parents=True, exist_ok=True)
    tmp = arq.with_suffix('.tmp')
    with tmp.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for l in linhas:
            w.writerow({c: l.get(c, '') for c in cols})
    tmp.replace(arq)


def config():
    c = dict(CONFIG_PADRAO)
    if CONFIG.exists():
        c.update(json.loads(CONFIG.read_text(encoding='utf-8')))
    return c


def prox_id(linhas):
    return str(max([int(l['id']) for l in linhas if l.get('id', '').isdigit()] or [0]) + 1)


def valor(s):
    s = str(s).replace('R$', '').strip()
    if ',' in s or __import__('re').fullmatch(r'\d{1,3}(\.\d{3})+', s):   # 1.500,00 ou 1.500 (jeito brasileiro)
        s = s.replace('.', '').replace(',', '.')
    v = float(s)
    if v <= 0:
        raise SystemExit('Valor tem que ser maior que zero.')
    return round(v, 2)


def receitas_do_ano(ano):
    """Receita bruta = notas emitidas (não canceladas, não rascunho) + receitas sem nota."""
    por_mes = {f'{ano}-{m:02d}': {'com_nota': {a: 0.0 for a in ATIVIDADES}, 'sem_nota': {a: 0.0 for a in ATIVIDADES}}
               for m in range(1, 13)}
    for n in ler(NOTAS, COL_NOTAS):
        if n['status'] == 'emitida' and n['competencia'].startswith(str(ano)):
            por_mes[n['competencia']]['com_nota'][n['atividade']] += float(n['valor'])
    for r in ler(RECEITAS, COL_REC):
        if r['competencia'].startswith(str(ano)):
            por_mes[r['competencia']]['sem_nota'][r['atividade']] += float(r['valor'])
    return por_mes


def limite_do_ano(ano, c):
    lim = float(c['limites'].get(str(ano), c['limites']['2026']))
    ab = c.get('abertura')
    if ab and ab.startswith(str(ano)):
        meses = 12 - int(ab[5:7]) + 1
        lim = round(float(c['limite_mensal_abertura'].get(str(ano), lim / 12)) * meses, 2)
    return lim, str(ano) in c.get('limites_a_confirmar', [])


def cmd_nota(a):
    linhas = ler(NOTAS, COL_NOTAS)
    if a.atividade not in ATIVIDADES:
        raise SystemExit(f'Atividade tem que ser uma destas: {", ".join(ATIVIDADES)}')
    d = data(a.data)
    l = {'id': prox_id(linhas), 'data': d.isoformat(), 'competencia': a.competencia or d.strftime('%Y-%m'),
         'tomador': a.tomador, 'doc_tomador': a.doc, 'tipo_tomador': a.tipo.upper(), 'atividade': a.atividade,
         'descricao': a.descricao, 'valor': f'{valor(a.valor):.2f}', 'status': a.status, 'numero': a.numero or '',
         'chave': a.chave or '', 'pdf': a.pdf or '', 'obs': a.obs or ''}
    linhas.append(l)
    gravar(NOTAS, COL_NOTAS, linhas)
    print(f"Nota {l['id']} anotada ({l['status']}): {l['tomador']} · {brl(float(l['valor']))} · competência {l['competencia']}")
    if a.status == 'rascunho':
        print('Rascunho: só vale no limite depois de marcada como emitida.')


def cmd_marcar(a):
    linhas = ler(NOTAS, COL_NOTAS)
    for l in linhas:
        if l['id'] == str(a.id):
            l['status'] = a.status
            for k in ('numero', 'chave', 'pdf', 'obs'):
                if getattr(a, k):
                    l[k] = getattr(a, k)
            gravar(NOTAS, COL_NOTAS, linhas)
            print(f"Nota {a.id} agora está {a.status}.")
            return
    raise SystemExit(f'Não achei a nota {a.id}.')


def cmd_receita(a):
    linhas = ler(RECEITAS, COL_REC)
    if a.atividade not in ATIVIDADES:
        raise SystemExit(f'Atividade tem que ser uma destas: {", ".join(ATIVIDADES)}')
    d = data(a.data)
    l = {'id': prox_id(linhas), 'data': d.isoformat(), 'competencia': d.strftime('%Y-%m'),
         'descricao': a.descricao, 'atividade': a.atividade, 'valor': f'{valor(a.valor):.2f}', 'obs': a.obs or ''}
    linhas.append(l)
    gravar(RECEITAS, COL_REC, linhas)
    print(f"Receita sem nota anotada: {l['descricao']} · {brl(float(l['valor']))} · {l['competencia']}")


def vencimento_das(comp):
    a, m = int(comp[:4]), int(comp[5:7])
    a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    return dt.date(a, m, 20)


def cmd_das(a):
    linhas = [l for l in ler(DAS, COL_DAS) if l['competencia'] != a.competencia]
    venc = vencimento_das(a.competencia)
    linhas.append({'competencia': a.competencia, 'vencimento': venc.isoformat(), 'valor': f'{valor(a.valor):.2f}',
                   'status': 'pago' if a.pago else 'pendente', 'pago_em': a.pago or ''})
    linhas.sort(key=lambda l: l['competencia'])
    gravar(DAS, COL_DAS, linhas)
    print(f"DAS {a.competencia}: {brl(valor(a.valor))}, vence {venc:%d/%m/%Y}, {'pago em ' + a.pago if a.pago else 'pendente'}.")


def cmd_resumo(a):
    c = config()
    ano = a.ano or dt.date.today().year
    pm = receitas_do_ano(ano)
    lim, a_conf = limite_do_ano(ano, c)
    total = 0.0
    print(f'Faturamento do MEI em {ano} (notas emitidas + receitas sem nota)')
    print(f"{'Mês':8} {'Com nota':>14} {'Sem nota':>14} {'Total':>14}")
    for mes, v in pm.items():
        cn, sn = sum(v['com_nota'].values()), sum(v['sem_nota'].values())
        if cn or sn:
            print(f'{mes:8} {brl(cn):>14} {brl(sn):>14} {brl(cn + sn):>14}')
        total += cn + sn
    pct = total / lim * 100 if lim else 0
    print(f'\nTotal do ano: {brl(total)}')
    print(f"Limite{' (A CONFIRMAR)' if a_conf else ''}: {brl(lim)} · usado {pct:.1f}% · sobra {brl(max(lim - total, 0))}")
    if not c.get('abertura'):
        print('Atenção: falta o mês de abertura do CNPJ em financeiro/mei/config.json (muda o limite no 1º ano).')
    for p in sorted(c['avisos_pct'], reverse=True):
        if pct >= p:
            if p >= 120:
                print('ALERTA: passou mais de 20% do limite. Desenquadramento retroativo: falar com contador CRC já.')
            elif p >= 100:
                print('ALERTA: passou do limite. Até 20% a mais paga DAS complementar e vira ME no ano seguinte.')
            else:
                print(f'Aviso: já usou {p}% do limite do ano.')
            break
    rasc = [n for n in ler(NOTAS, COL_NOTAS) if n['status'] == 'rascunho']
    if rasc:
        print(f'{len(rasc)} nota(s) em rascunho, fora da conta: ' + ', '.join(f"#{n['id']} {n['tomador']}" for n in rasc))


def cmd_relatorio(a):
    mes = a.mes
    ano = int(mes[:4])
    v = receitas_do_ano(ano)[mes]
    rotulo = {'comercio': 'Revenda de mercadorias (comércio)', 'industria': 'Venda de produtos industrializados (indústria)',
              'servico': 'Prestação de serviços'}
    linhas = [f'# Relatório Mensal das Receitas Brutas · {mes[5:]}/{ano}', '',
              'MEI: ver `financeiro/mei/FICHA-MEI.md` (CNPJ e nome empresarial).', '',
              '| Atividade | Com documento fiscal | Sem documento fiscal | Total |', '|---|---|---|---|']
    tg = 0.0
    for at in ATIVIDADES:
        cn, sn = v['com_nota'][at], v['sem_nota'][at]
        tg += cn + sn
        linhas.append(f'| {rotulo[at]} | {brl(cn)} | {brl(sn)} | {brl(cn + sn)} |')
    linhas += [f'| **Total geral** | | | **{brl(tg)}** |', '',
               'Guardar junto: as notas de venda emitidas e as notas de compra do mês.', '',
               f'Gerado por `ferramentas/mei/mei.py` em {dt.date.today():%d/%m/%Y}. Conferido pelo CEO: [ ]', '',
               'Local e data: ______________________   Assinatura: ______________________']
    (PASTA / 'relatorios').mkdir(parents=True, exist_ok=True)
    arq = PASTA / 'relatorios' / f'{mes}-relatorio-mensal-receitas-brutas.md'
    arq.write_text('\n'.join(linhas) + '\n', encoding='utf-8')
    print(f'Relatório de {mes}: total {brl(tg)} · salvo em {arq.relative_to(RAIZ) if arq.is_relative_to(RAIZ) else arq}')


def cmd_prazos(a):
    hoje = data(a.hoje) if a.hoje else dt.date.today()
    comp = (hoje.replace(day=1) - dt.timedelta(days=1)).strftime('%Y-%m')
    venc = vencimento_das(comp)
    das = {l['competencia']: l for l in ler(DAS, COL_DAS)}
    st = das.get(comp, {}).get('status', 'não anotado')
    print(f'DAS de {comp}: vence {venc:%d/%m/%Y} ({(venc - hoje).days} dias) · {st}')
    pend = [l for l in das.values() if l['status'] != 'pago' and data(l['vencimento']) < hoje]
    for l in pend:
        print(f"ATRASADO: DAS {l['competencia']} venceu {data(l['vencimento']):%d/%m/%Y} ({brl(float(l['valor']))})")
    print(f'Relatório mensal de {comp}: fazer até {venc:%d/%m/%Y} (mei.py relatorio --mes {comp})')
    dasn = dt.date(hoje.year if hoje.month <= 5 else hoje.year + 1, 5, 31)
    print(f'Declaração anual (DASN-SIMEI) do ano {dasn.year - 1}: até {dasn:%d/%m/%Y} ({(dasn - hoje).days} dias)')


def cmd_notas(a):
    for n in ler(NOTAS, COL_NOTAS):
        if a.mes and n['competencia'] != a.mes:
            continue
        print(f"#{n['id']} {n['data']} {n['status']:9} nº{n['numero'] or '-':>5} {brl(float(n['valor'])):>14}  {n['tomador']} · {n['descricao'][:50]}")


def main():
    p = argparse.ArgumentParser(description='Controle do MEI (só anota e calcula).')
    s = p.add_subparsers(dest='cmd', required=True)
    n = s.add_parser('nota'); n.set_defaults(f=cmd_nota)
    for k in ('data', 'tomador', 'doc', 'descricao', 'valor'):
        n.add_argument('--' + k, required=True)
    n.add_argument('--tipo', default='PJ', choices=['PJ', 'PF', 'pj', 'pf'])
    n.add_argument('--atividade', default='servico')
    n.add_argument('--competencia')
    n.add_argument('--status', default='rascunho', choices=['rascunho', 'emitida', 'cancelada'])
    for k in ('numero', 'chave', 'pdf', 'obs'):
        n.add_argument('--' + k)
    m = s.add_parser('marcar'); m.set_defaults(f=cmd_marcar)
    m.add_argument('--id', required=True); m.add_argument('--status', required=True, choices=['rascunho', 'emitida', 'cancelada'])
    for k in ('numero', 'chave', 'pdf', 'obs'):
        m.add_argument('--' + k)
    r = s.add_parser('receita'); r.set_defaults(f=cmd_receita)
    for k in ('data', 'descricao', 'valor'):
        r.add_argument('--' + k, required=True)
    r.add_argument('--atividade', default='servico'); r.add_argument('--obs')
    d = s.add_parser('das'); d.set_defaults(f=cmd_das)
    d.add_argument('--competencia', required=True); d.add_argument('--valor', required=True); d.add_argument('--pago')
    x = s.add_parser('resumo'); x.set_defaults(f=cmd_resumo); x.add_argument('--ano', type=int)
    x = s.add_parser('relatorio'); x.set_defaults(f=cmd_relatorio); x.add_argument('--mes', required=True)
    x = s.add_parser('prazos'); x.set_defaults(f=cmd_prazos); x.add_argument('--hoje')
    x = s.add_parser('notas'); x.set_defaults(f=cmd_notas); x.add_argument('--mes')
    a = p.parse_args()
    a.f(a)


if __name__ == '__main__':
    main()
