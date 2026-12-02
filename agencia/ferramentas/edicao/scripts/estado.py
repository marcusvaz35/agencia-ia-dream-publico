#!/usr/bin/env python3
"""Script de estado do fluxo de edição (skills /editar e edit-*).

Lê e muda `_CLAUDE/projeto.json` sem abrir o arquivo inteiro.
Uso:
  estado.py <pasta-do-video> init --projeto NOME --perfil agencia --tipo reel|react|podcast|palestra|carro|explicativo|youtube [--cliente X]
  estado.py <pasta> status                 etapas, pendências, alertas, aprendizados
  estado.py <pasta> <bloco> [--json]       resumo de um bloco (midia, transcricao, cortes, motions, camera, sfx, ...)
  estado.py <pasta> --item <id>            um item (s001, mo04, cam07, sfx12, m001, p01) inteiro
  estado.py <pasta> --set <caminho> <valor>   ex.: --set cortes.versao 2   (valor em JSON ou texto)
  estado.py <pasta> --etapa <etapa>=<status>
  estado.py <pasta> --pendencia <etapa> "<texto>"
  estado.py <pasta> --resolver <id>
  estado.py <pasta> --evento <etapa> "<mensagem>" [--tipo ok|info|aviso|erro|render] [--dados JSON]  
Status de etapa: pendente, em_andamento, aguardando_aprovacao, aguardando_ceo, concluido, nao_precisa.
Etapas do fluxo (ordem): iniciar, preparar, cortes, motion_mapa, assets, motion_render, camera, sfx, entrega.
Nunca apaga arquivos do vídeo; só escreve em _CLAUDE/.
"""
import json
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path

ETAPAS = ["iniciar", "preparar", "cortes", "motion_mapa", "assets", "motion_render", "camera", "sfx", "entrega"]
STATUS = {"pendente", "em_andamento", "aguardando_aprovacao", "aguardando_ceo", "concluido", "nao_precisa"}
# etapas que cada tipo usa (as outras ficam nao_precisa)
USA = {
    "palestra": ["iniciar", "preparar", "cortes", "entrega"],
    "podcast": ["iniciar", "preparar", "cortes", "entrega"],
    "carro": ["iniciar", "preparar", "cortes", "entrega"],
    "react": ["iniciar", "preparar", "cortes", "entrega"],
    "reel": ["iniciar", "preparar", "cortes", "motion_mapa", "motion_render", "camera", "sfx", "entrega"],
    "explicativo": ETAPAS,
    "youtube": ETAPAS,
}


def caminho(pasta):
    return Path(pasta) / "_CLAUDE" / "projeto.json"


def carregar(pasta):
    p = caminho(pasta)
    if not p.exists():
        sys.exit(f"Sem {p}. Rode: estado.py {pasta} init --projeto NOME --perfil agencia --tipo reel")
    return json.loads(p.read_text(encoding="utf-8"))


def salvar(pasta, d):
    p = caminho(pasta)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def emitir(pasta, etapa, msg, tipo="info", dados=None):
    """Acrescenta um evento em _CLAUDE/eventos.jsonl. Só registra o que realmente aconteceu."""
    f = Path(pasta) / "_CLAUDE" / "eventos.jsonl"
    f.parent.mkdir(parents=True, exist_ok=True)
    ev = {"ts": round(time.time(), 2), "hora": datetime.now().strftime("%H:%M:%S"), "etapa": etapa, "tipo": tipo, "msg": msg}
    if dados:
        ev["dados"] = dados
    with open(f, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(ev, ensure_ascii=False) + "\n")


def valor(txt):
    try:
        return json.loads(txt)
    except Exception:
        return txt


def achar(d, cam):
    cur = d
    for k in cam.split("."):
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    return cur


def pôr(d, cam, v):
    ks = cam.split(".")
    cur = d
    for k in ks[:-1]:
        cur = cur[int(k)] if isinstance(cur, list) else cur.setdefault(k, {})
    cur[int(ks[-1]) if isinstance(cur, list) else ks[-1]] = v


def itens(d):
    """Percorre o estado procurando dicts com 'id'."""
    achados = []

    def rec(x):
        if isinstance(x, dict):
            if "id" in x and isinstance(x["id"], str):
                achados.append(x)
            for v in x.values():
                rec(v)
        elif isinstance(x, list):
            for v in x:
                rec(v)

    rec(d)
    return achados


def alertas(d):
    al = []
    c = d.get("cortes", {})
    for etapa in ("motion_mapa", "motion_render", "camera", "sfx"):
        base = d.get(etapa.split("_")[0] if etapa != "motion_mapa" else "motions", {})
        v_corte, v_base = c.get("versao"), base.get("baseado_em_corte") if isinstance(base, dict) else None
        if v_corte and v_base and v_base != v_corte and d.get("etapas", {}).get(etapa) not in ("pendente", "nao_precisa"):
            al.append(f"ALERTA: o corte mudou (v{v_corte}) depois da etapa {etapa} (feita sobre v{v_base}); refazer ou confirmar com o CEO.")
    return al


def aprendizados(pasta):
    f = Path(pasta) / "_CLAUDE" / "aprendizados.md"
    if not f.exists():
        return 0
    return sum(1 for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("- [ ]"))


def status(pasta, d):
    print(f"Vídeo: {d.get('projeto')} · cliente: {d.get('cliente', '-')} · tipo: {d.get('tipo')} · perfil: {d.get('perfil')}")
    for e in ETAPAS:
        print(f"  {e:14} {d.get('etapas', {}).get(e, 'pendente')}")
    pend = [p for p in d.get("pendencias", []) if not p.get("resolvida")]
    print(f"Pendências abertas: {len(pend)}")
    for p in pend:
        print(f"  {p['id']} [{p['etapa']}] {p['texto']}")
    for a in alertas(d):
        print(a)
    print(f"Aprendizados anotados (não aplicados): {aprendizados(pasta)}")
    prox = next((e for e in ETAPAS if d.get("etapas", {}).get(e, "pendente") not in ("concluido", "nao_precisa")), None)
    print(f"Próxima etapa: {prox or 'todas concluídas'}")


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    pasta, cmd = a[0], a[1]
    if cmd == "init":
        o = {a[i]: a[i + 1] for i in range(2, len(a) - 1, 2) if a[i].startswith("--")}
        tipo = o.get("--tipo", "reel")
        if tipo not in USA:
            sys.exit(f"tipo inválido: {tipo} ({', '.join(USA)})")
        if caminho(pasta).exists():
            sys.exit("Já existe projeto.json; não vou sobrescrever.")
        d = {"projeto": o.get("--projeto", Path(pasta).name), "perfil": o.get("--perfil", "agencia"), "tipo": tipo,
             "cliente": o.get("--cliente", ""), "criado": str(date.today()),
             "etapas": {e: ("pendente" if e in USA[tipo] else "nao_precisa") for e in ETAPAS},
             "pendencias": []}
        salvar(pasta, d)
        (Path(pasta) / "_CLAUDE" / "aprendizados.md").touch()
        emitir(pasta, "iniciar", f"Projeto aberto: {d['projeto']} (tipo {tipo})", "ok")
        print(f"Estado criado em {caminho(pasta)} (tipo {tipo}; etapas usadas: {', '.join(USA[tipo])})")
        return
    d = carregar(pasta)
    if cmd == "status":
        status(pasta, d)
    elif cmd == "--item":
        ach = [x for x in itens(d) if x["id"] == a[2]]
        print(json.dumps(ach[0] if ach else None, ensure_ascii=False, indent=1))
    elif cmd == "--set":
        pôr(d, a[2], valor(a[3]))
        salvar(pasta, d)
        print("ok")
    elif cmd == "--etapa":
        e, s = a[2].split("=")
        if e not in ETAPAS or s not in STATUS:
            sys.exit(f"etapa/status inválido. Etapas: {ETAPAS}; status: {sorted(STATUS)}")
        d.setdefault("etapas", {})[e] = s
        salvar(pasta, d)
        emitir(pasta, e, f"Etapa {e}: {s.replace('_', ' ')}", "ok" if s == "concluido" else "info")
        print(f"{e} = {s}")
    elif cmd == "--pendencia":
        n = len(d.setdefault("pendencias", [])) + 1
        d["pendencias"].append({"id": f"p{n:02d}", "etapa": a[2], "texto": a[3], "resolvida": False})
        salvar(pasta, d)
        emitir(pasta, a[2], f"Pendência p{n:02d}: {a[3]}", "aviso")
        print(f"p{n:02d} anotada")
    elif cmd == "--evento":
        # --evento <etapa> "<mensagem>" [--tipo ok|info|aviso|erro|render] [--dados '{"lufs": -14.1}']
        o = {a[i]: a[i + 1] for i in range(4, len(a) - 1, 2) if a[i].startswith("--")}
        emitir(pasta, a[2], a[3], o.get("--tipo", "info"), json.loads(o["--dados"]) if "--dados" in o else None)
        print("evento ok")
    elif cmd == "--resolver":
        for p in d.get("pendencias", []):
            if p["id"] == a[2]:
                p["resolvida"] = True
        salvar(pasta, d)
        print("ok")
    else:
        bloco = d.get(cmd)
        if bloco is None:
            sys.exit(f"Bloco '{cmd}' não existe. Blocos: {', '.join(k for k in d)}")
        if "--json" in a:
            print(json.dumps(bloco, ensure_ascii=False, indent=1))
        else:
            txt = json.dumps(bloco, ensure_ascii=False, indent=1)
            print(txt if len(txt) < 3000 else txt[:3000] + f"\n… ({len(txt)} caracteres; use --json ou --item <id>)")


if __name__ == "__main__":
    main()
