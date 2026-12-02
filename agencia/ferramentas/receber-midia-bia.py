#!/usr/bin/env python3
"""Recebedor local de mídia da Bia (influenciadora virtual): evita o download do Chrome, que trava.
Escuta só em 127.0.0.1:8799 e aceita pedidos só da página do Magnific (CORS restrito).
A página faz fetch(blob) e POST para:
  http://127.0.0.1:8799/salvar?nome=postB-1a-chaleira.mp4
Grava só em entregas/projetos/2026-11-26-influenciadora-ia-cafe/midia/; só .mp4/.png/.jpg/.webp;
até 60 MB; confere a assinatura do arquivo; nunca sobrescreve sem ?sobrescrever=1.
Uso: python3 ferramentas/receber-midia-bia.py   (Ctrl+C para parar)"""
import os, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

RAIZ = os.path.realpath("/Volumes/HD 1TB/Agencia IA Dream/entregas/projetos/2026-11-26-influenciadora-ia-cafe/midia")
ORIGENS = {"https://www.magnific.com", "https://magnific.com"}


class H(BaseHTTPRequestHandler):
    timeout = 60
    def _cors(self):
        o = self.headers.get("Origin", "")
        if o in ORIGENS:
            self.send_header("Access-Control-Allow-Origin", o)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "*")
            self.send_header("Access-Control-Allow-Private-Network", "true")

    def _r(self, code, msg=""):
        self.send_response(code); self._cors()
        self.send_header("Content-Type", "text/plain"); self.end_headers(); self.wfile.write(msg.encode())

    def do_OPTIONS(self):
        self._r(204)

    def do_POST(self):
        if self.headers.get("Origin", "") not in ORIGENS:
            return self._r(403, "origem")
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path != "/salvar":
            return self._r(404, "rota")
        nome = q.get("nome", [""])[0]
        if not re.fullmatch(r"[A-Za-z0-9_\-.]+\.(mp4|png|jpg|jpeg|webp)", nome):
            return self._r(400, "nome invalido")
        n = int(self.headers.get("Content-Length", 0))
        if n <= 0 or n > 60_000_000:
            return self._r(400, "tamanho")
        dados = self.rfile.read(n)
        ok = (dados[4:8] == b"ftyp" or dados[:4] == b"\x89PNG" or dados[:3] == b"\xff\xd8\xff" or dados[:4] == b"RIFF")
        if not ok:
            return self._r(400, "nao e video/imagem")
        os.makedirs(RAIZ, exist_ok=True)
        alvo = os.path.join(RAIZ, nome)
        if os.path.exists(alvo) and q.get("sobrescrever", ["0"])[0] != "1":
            return self._r(409, "ja existe")
        with open(alvo, "wb") as f:
            f.write(dados)
        self._r(200, f"ok {len(dados)} bytes {nome}")

    def log_message(self, *a):
        pass


ThreadingHTTPServer(("127.0.0.1", 8799), H).serve_forever()
