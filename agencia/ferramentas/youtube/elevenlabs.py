#!/usr/bin/env python3
"""Ferramenta mínima da ElevenLabs para o canal de YouTube (agente especialista-youtube).
A chave NUNCA é impressa nem gravada aqui: vem da variável ELEVENLABS_API_KEY ou da linha
ELEVENLABS_API_KEY=... do arquivo ~/.maquina-4h/segredos.env.
Comandos:
  plano                          -> lê plano e créditos (não gasta nada)
  buscar "Lax Whisper"           -> procura a voz na biblioteca pública (não gasta nada)
  adicionar <public_owner_id> <voice_id> "Nome"  -> põe a voz da biblioteca nas vozes da conta (não gasta créditos)
  teste <voice_id> <texto.txt> <saida.mp3> --confirmo  -> gera áudio (GASTA 1 crédito por caractere; só com --confirmo)
"""
import json, os, re, sys, urllib.request, urllib.parse
BASE = "https://api.elevenlabs.io"

def chave():
    k = os.environ.get("ELEVENLABS_API_KEY")
    if k: return k.strip()
    p = os.path.expanduser("~/.maquina-4h/segredos.env")
    try:
        for linha in open(p, encoding="utf-8"):
            m = re.match(r"\s*(?:export\s+)?ELEVENLABS_API_KEY\s*=\s*(.+)", linha)
            if m: return m.group(1).strip().strip("'\"")
    except OSError:
        pass
    sys.exit("ERRO: chave da ElevenLabs não encontrada (ELEVENLABS_API_KEY).")

def req(metodo, caminho, corpo=None, bruto=False):
    r = urllib.request.Request(BASE + caminho, method=metodo, headers={"xi-api-key": chave(), "Content-Type": "application/json", "Accept": "application/json" if not bruto else "audio/mpeg"},
                               data=json.dumps(corpo).encode() if corpo is not None else None)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            d = resp.read()
            return d if bruto else json.loads(d or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"ERRO {e.code}: {e.read().decode()[:300]}")

a = sys.argv[1:]
if not a: sys.exit(__doc__)
if a[0] == "plano":
    s = req("GET", "/v1/user/subscription")
    print(json.dumps({k: s.get(k) for k in ("tier", "status", "character_count", "character_limit", "next_character_count_reset_unix", "can_use_instant_voice_cloning", "currency")}, ensure_ascii=False, indent=1))
elif a[0] == "buscar":
    q = urllib.parse.urlencode({"search": a[1], "language": "pt", "gender": "male", "page_size": 10})
    for v in req("GET", "/v1/shared-voices?" + q).get("voices", []):
        print(v.get("name"), "|", v.get("public_owner_id"), "|", v.get("voice_id"), "|", v.get("category"), "|", (v.get("description") or "")[:80])
elif a[0] == "adicionar":
    print(req("POST", f"/v1/voices/add/{a[1]}/{a[2]}", {"new_name": a[3]}))
elif a[0] == "teste":
    if "--confirmo" not in a: sys.exit("Sem --confirmo: não gera (isso gasta créditos).")
    vid, txt, saida = a[1], open(a[2], encoding="utf-8").read(), a[3]
    print(f"Gerando {len(txt)} caracteres (~{len(txt)} créditos)...")
    open(saida, "wb").write(req("POST", f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", {"text": txt, "model_id": "eleven_multilingual_v2"}, bruto=True))
    print("Salvo em", saida)
else:
    sys.exit(__doc__)
