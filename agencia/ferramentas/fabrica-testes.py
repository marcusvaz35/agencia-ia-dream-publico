#!/usr/bin/env python3
"""Fábrica de Testes da Agência IA Dream.

Registra um teste de conteúdo antes de postar, guarda as medições reais de cada
post, dá o veredito com regra fixa e só libera a frase de "testamos e descobrimos"
quando existe um vencedor. Método: conhecimento/virar-referencia-fabrica-de-testes.md
"""
import argparse
import json
import os
import re
import statistics as st
import sys
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MIN_POSTS = 5      # posts válidos por variante
MIN_VIEWS = 300    # abaixo disso o post não conta
MARGEM = 1.25      # o 1º precisa ficar 25% acima do 2º
METRICAS = ("compartilhamentos", "seguidores", "comentarios", "curtidas",
            "salvamentos", "cliques", "conversas", "vendas")
FUNCOES = ("atracao", "autoridade", "conversao")
JANELAS = {"1h": (1, 2), "24h": (24, 30), "7d": (168, 180)}  # horas aceitas na leitura
PAINEL = RAIZ / "escritorio" / "fabrica-placar.json"  # lido pelo painel do escritório 3D
LINHA_PLANO = re.compile(r"^\| (\d\d/\d\d) \| ([^|]+)\| ([^|]+)\| ([^|]+)\| (\d\d/\d\d), (\d\d:\d\d) \| ([^|]+)\|$", re.M)


def erro(msg):
    sys.exit(f"Erro: {msg}")


def br(x, casas=1):
    return f"{x:.{casas}f}".replace(".", ",")


def pasta(args):
    if not re.fullmatch(r"[a-z0-9-]+", args.cliente):
        erro("use o nome da pasta do cliente, como eduardo-schroeder ou marcus.")
    if args.base:
        return Path(args.base) / args.cliente / "fabrica-de-testes"
    if not (RAIZ / "clientes" / args.cliente).is_dir():
        erro(f"o cliente '{args.cliente}' não existe em clientes/.")
    return RAIZ / "entregas" / "clientes" / args.cliente / "fabrica-de-testes"


def carregar(p):
    arq = p / "testes.json"
    if not arq.exists():
        return {"testes": []}
    return json.loads(arq.read_text(encoding="utf-8"))


def gravar_texto(arq, texto):
    arq.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=arq.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(texto)
    os.replace(tmp, arq)


def salvar(p, dados):
    gravar_texto(p / "testes.json", json.dumps(dados, ensure_ascii=False, indent=2) + "\n")
    gravar_texto(p / "PLACAR.md", placar_md(dados))
    atualizar_painel(p)


def achar(dados, tid):
    for t in dados["testes"]:
        if t["id"] == tid.upper():
            return t
    erro(f"o teste {tid} não existe.")


def taxa(post):
    return post["valor"] / post["views"] * 1000


def veredito(t):
    grupos = {v: [] for v in t["variantes"]}
    for post in t["posts"]:
        if post["views"] >= MIN_VIEWS:
            grupos[post["variante"]].append(taxa(post))
    medianas = {v: (st.median(x) if x else None) for v, x in grupos.items()}
    r = {"grupos": grupos, "medianas": medianas, "vencedor": None, "segundo": None}
    falta = {v: MIN_POSTS - len(x) for v, x in grupos.items() if len(x) < MIN_POSTS}
    if falta:
        partes = ", ".join(f"{v}: faltam {n}" for v, n in falta.items())
        return {**r, "status": "em teste", "motivo": partes}
    ordem = sorted(grupos, key=lambda v: medianas[v], reverse=True)
    a, b = ordem[0], ordem[1]
    r["segundo"] = b
    if medianas[a] == 0 or medianas[a] < medianas[b] * MARGEM:
        return {**r, "status": "empate",
                "motivo": f"{a} não ficou {round((MARGEM - 1) * 100)}% acima de {b}."}
    if st.median(sorted(grupos[a])[:-1]) <= medianas[b]:
        return {**r, "status": "sem conclusão",
                "motivo": f"a vantagem de {a} depende de um único post."}
    return {**r, "status": "vencedor", "vencedor": a, "motivo": f"{a} venceu {b}."}


def placar_teste(t):
    v = veredito(t)
    linhas = [f"## {t['id']} · {t['pergunta']}", "",
              f"- Variável testada: {t['variavel']}",
              f"- Mantido igual: {t['fixos']}",
              f"- Função: {t['funcao']} · Métrica: {t['metrica']} por mil views · Janela: {t['janela']}",
              f"- Registrado em: {t['criado']}", "",
              "| Variante | Posts válidos | Mediana por mil views |", "|---|---|---|"]
    for nome in t["variantes"]:
        med = v["medianas"][nome]
        linhas.append(f"| {nome} | {len(v['grupos'][nome])} | {'-' if med is None else br(med, 2)} |")
    linhas += ["", f"**Veredito: {v['status'].upper()}.** {v['motivo']}", ""]
    return "\n".join(linhas)


def placar_md(dados):
    topo = ["# Placar da Fábrica de Testes", "",
            "Arquivo gerado por `ferramentas/fabrica-testes.py`. Não editar à mão.",
            f"Regra: {MIN_POSTS} posts válidos por variante, {MIN_VIEWS} views ou mais por post, "
            f"1º lugar {round((MARGEM - 1) * 100)}% acima do 2º e sem depender de um único post.", ""]
    return "\n".join(topo) + "\n" + "\n".join(placar_teste(t) for t in dados["testes"])


def calendario(t, pasta_cliente):
    """Lê a tabela do T###-plano.md e marca a situação de cada post."""
    plano = pasta_cliente / f"{t['id']}-plano.md"
    if not plano.exists():
        return []
    criado = date.fromisoformat(t["criado"])
    medidos = {datetime.strptime(x["data"], "%Y-%m-%d").strftime("%d/%m"): x for x in t["posts"]}
    agora = datetime.now()
    saida = []
    for m in LINHA_PLANO.finditer(plano.read_text(encoding="utf-8")):
        dia, variante, texto, _tema, dia_medir, hora, _situacao = [x.strip() for x in m.groups()]
        d, mes = int(dia_medir[:2]), int(dia_medir[3:])
        ano = criado.year + (1 if mes < criado.month else 0)
        h, mi = int(hora[:2]), int(hora[3:])
        limite = datetime(ano, mes, d, h, mi) + timedelta(hours=JANELAS[t["janela"]][1] - JANELAS[t["janela"]][0])
        post = medidos.get(dia)
        taxa_post = None
        if post and post["views"] >= MIN_VIEWS:
            situacao, taxa_post = "medido", round(taxa(post), 2)
        elif post:
            situacao = "nao_contou"
        elif agora > limite:
            situacao = "perdido"
        elif texto.lower() == "a criar":
            situacao = "falta_texto"
        else:
            situacao = "aguardando"
        saida.append({"dia": dia, "variante": variante, "texto": texto,
                      "medir": f"{dia_medir}, depois das {hora}", "situacao": situacao, "taxa": taxa_post})
    return saida


def atualizar_painel(p):
    """Grava o resumo lido pelo painel do escritório 3D. Nunca derruba uma medição."""
    if RAIZ not in p.parents:
        return
    try:
        testes = []
        for arq in sorted((RAIZ / "entregas" / "clientes").glob("*/fabrica-de-testes/testes.json")):
            for t in json.loads(arq.read_text(encoding="utf-8"))["testes"]:
                v = veredito(t)
                cal = calendario(t, arq.parent)
                testes.append({
                    "cliente": arq.parent.parent.name, "id": t["id"], "pergunta": t["pergunta"],
                    "metrica": t["metrica"], "janela": t["janela"], "status": v["status"],
                    "vencedor": v["vencedor"], "medidos": sum(len(x) for x in v["grupos"].values()),
                    "necessarios": MIN_POSTS * len(t["variantes"]),
                    "variantes": [{"nome": n, "validos": len(v["grupos"][n]),
                                   "mediana": None if v["medianas"][n] is None else round(v["medianas"][n], 2)}
                                  for n in t["variantes"]],
                    "calendario": cal,
                    "proxima": next((c for c in cal if c["situacao"] in ("aguardando", "falta_texto")), None)})
        gravar_texto(PAINEL, json.dumps({"atualizado": datetime.now().isoformat(timespec="minutes"),
                                         "minimo": MIN_POSTS, "testes": testes}, ensure_ascii=False) + "\n")
    except Exception as e:  # o painel é só visual
        print(f"Aviso: painel do escritório não atualizado ({e}).", file=sys.stderr)


def cmd_novo(args):
    p = pasta(args)
    dados = carregar(p)
    variantes = [x.strip() for x in args.variantes.split(",") if x.strip()]
    if len(variantes) < 2 or len(set(variantes)) != len(variantes):
        erro("informe pelo menos 2 variantes diferentes, separadas por vírgula.")
    tid = f"T{len(dados['testes']) + 1:03d}"
    dados["testes"].append({
        "id": tid, "pergunta": args.pergunta, "variavel": args.variavel, "fixos": args.fixos,
        "variantes": variantes, "funcao": args.funcao, "metrica": args.metrica,
        "janela": args.janela, "criado": date.today().isoformat(), "posts": []})
    salvar(p, dados)
    print(f"Teste {tid} registrado. Precisa de {MIN_POSTS * len(variantes)} posts válidos no mínimo.")


def cmd_medir(args):
    p = pasta(args)
    dados = carregar(p)
    t = achar(dados, args.teste)
    if args.variante not in t["variantes"]:
        erro(f"variante inválida. Opções: {', '.join(t['variantes'])}.")
    if args.views <= 0 or args.valor < 0:
        erro("views precisa ser maior que zero e o valor não pode ser negativo.")
    if args.valor > args.views:
        erro("o valor está maior que as views. Confira o número lido.")
    try:
        publicado = datetime.strptime(args.publicado, "%Y-%m-%dT%H:%M")
    except ValueError:
        erro("publicado no formato AAAA-MM-DDTHH:MM, no horário de Brasília.")
    horas = (datetime.now() - publicado).total_seconds() / 3600
    ini, fim = JANELAS[t["janela"]]
    if not ini <= horas <= fim:
        erro(f"o post tem {br(horas)} horas. Este teste só aceita leitura entre {ini} e {fim} horas.")
    if not re.match(r"https://(www\.)?instagram\.com/", args.post):
        erro("informe o link completo do post no Instagram.")
    link = args.post.split("?")[0].rstrip("/") + "/"
    if not args.corrigir and any(x["post"] == link for x in t["posts"]):
        erro("este post já foi medido. Use --corrigir só se o número lançado estiver errado.")
    registro = {"post": link, "variante": args.variante, "data": publicado.date().isoformat(),
                "publicado": args.publicado, "horas": round(horas, 1),
                "views": args.views, "valor": args.valor,
                "medido_em": datetime.now().isoformat(timespec="minutes")}
    t["posts"] = [x for x in t["posts"] if x["post"] != link] + [registro]
    salvar(p, dados)
    aviso = "" if args.views >= MIN_VIEWS else f" (não conta: menos de {MIN_VIEWS} views)"
    print(f"{t['id']} · {args.variante}: {br(taxa(registro), 2)} por mil views{aviso}.")
    print(f"Veredito atual: {veredito(t)['status']}.")


def cmd_placar(args):
    p = pasta(args)
    dados = carregar(p)
    atualizar_painel(p)
    testes = [achar(dados, args.teste)] if args.teste else dados["testes"]
    if not testes:
        print("Nenhum teste registrado.")
    for t in testes:
        print(placar_teste(t))


def cmd_prova(args):
    dados = carregar(pasta(args))
    t = achar(dados, args.teste)
    v = veredito(t)
    if v["status"] != "vencedor":
        erro(f"{t['id']} está como '{v['status']}'. Não use como resultado em conteúdo. {v['motivo']}")
    validos = [x for x in t["posts"] if x["views"] >= MIN_VIEWS]
    datas = sorted(x["data"] for x in validos)
    fmt = lambda d: datetime.strptime(d, "%Y-%m-%d").strftime("%d/%m/%Y")
    a, b = v["vencedor"], v["segundo"]
    ma, mb = v["medianas"][a], v["medianas"][b]
    comparacao = f", {round((ma / mb - 1) * 100)}% acima de \"{b}\"" if mb else f", contra zero em \"{b}\""
    print(f"Testamos {len(t['variantes'])} opções de {t['variavel']} em {len(validos)} posts, "
          f"de {fmt(datas[0])} a {fmt(datas[-1])}. A que mais gerou {t['metrica']} foi \"{a}\": "
          f"mediana de {br(ma)} por mil views{comparacao}, medida em {t['janela']}.")
    print("Limite: vale para este perfil e este período. Não é promessa de resultado.")


def main():
    ap = argparse.ArgumentParser(description="Fábrica de Testes da Agência IA Dream")
    ap.add_argument("--base", help=argparse.SUPPRESS)
    sub = ap.add_subparsers(dest="comando", required=True)

    def com_cliente(nome, ajuda):
        c = sub.add_parser(nome, help=ajuda)
        c.add_argument("--cliente", required=True)
        return c

    c = com_cliente("novo", "registra um teste antes de postar")
    c.add_argument("--pergunta", required=True)
    c.add_argument("--variavel", required=True, help="a única coisa que muda")
    c.add_argument("--fixos", required=True, help="o que fica igual")
    c.add_argument("--variantes", required=True, help="opções separadas por vírgula")
    c.add_argument("--funcao", required=True, choices=FUNCOES)
    c.add_argument("--metrica", required=True, choices=METRICAS)
    c.add_argument("--janela", default="24h", choices=("1h", "24h", "7d"))
    c.set_defaults(fn=cmd_novo)

    c = com_cliente("medir", "guarda o número real de um post")
    c.add_argument("--teste", required=True)
    c.add_argument("--variante", required=True)
    c.add_argument("--post", required=True, help="link do post")
    c.add_argument("--publicado", required=True, help="AAAA-MM-DDTHH:MM, horário de Brasília")
    c.add_argument("--views", required=True, type=int)
    c.add_argument("--valor", required=True, type=int, help="valor da métrica do teste")
    c.add_argument("--corrigir", action="store_true", help="troca um número lançado errado")
    c.set_defaults(fn=cmd_medir)

    c = com_cliente("placar", "mostra o resultado")
    c.add_argument("--teste")
    c.set_defaults(fn=cmd_placar)

    c = com_cliente("prova", "gera a frase de resultado, só se houver vencedor")
    c.add_argument("--teste", required=True)
    c.set_defaults(fn=cmd_prova)

    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
