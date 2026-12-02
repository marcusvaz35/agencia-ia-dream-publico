#!/usr/bin/env python3
"""Recebedor local de imagens para o agente de YouTube (evita downloads do Chrome).
Escuta só em 127.0.0.1:8798. A página (Gemini/AI Studio) faz fetch(blob) e POST para:
  http://127.0.0.1:8798/salvar?pasta=EP-0001/cenas&nome=EP0001-cena-20a.png
Só grava dentro de entregas/youtube/, só .png/.jpg/.webp, até 20 MB, nunca sobrescreve sem ?sobrescrever=1."""
import os, re, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
RAIZ = os.path.realpath("/Volumes/HD 1TB/Agencia IA Dream/entregas/youtube/episodios")
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Private-Network": "true"}
class H(BaseHTTPRequestHandler):
    def _r(self, code, msg=""):
        self.send_response(code); [self.send_header(k, v) for k, v in CORS.items()]; self.send_header("Content-Type", "text/plain"); self.end_headers(); self.wfile.write(msg.encode())
    def do_OPTIONS(self): self._r(204)
    def do_POST(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path != "/salvar": return self._r(404, "rota")
        pasta = (q.get("pasta", [""])[0]).strip("/"); nome = q.get("nome", [""])[0]
        if not re.fullmatch(r"[A-Za-z0-9_\-./]+", pasta) or ".." in pasta or not re.fullmatch(r"[A-Za-z0-9_\-.]+\.(png|jpg|jpeg|webp)", nome): return self._r(400, "nome/pasta invalidos")
        dest = os.path.realpath(os.path.join(RAIZ, pasta)); 
        if not dest.startswith(RAIZ + os.sep): return self._r(400, "fora da pasta")
        n = int(self.headers.get("Content-Length", 0))
        if n <= 0 or n > 20_000_000: return self._r(400, "tamanho")
        dados = self.rfile.read(n)
        if not (dados[:4] == b"\x89PNG" or dados[:3] == b"\xff\xd8\xff" or dados[:4] == b"RIFF"): return self._r(400, "nao e imagem")
        os.makedirs(dest, exist_ok=True); alvo = os.path.join(dest, nome)
        if os.path.exists(alvo) and q.get("sobrescrever", ["0"])[0] != "1": return self._r(409, "ja existe")
        open(alvo, "wb").write(dados); self._r(200, f"ok {len(dados)} bytes {os.path.relpath(alvo, RAIZ)}")
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", 8798), H).serve_forever()
