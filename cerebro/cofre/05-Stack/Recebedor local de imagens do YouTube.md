---
tipo: stack
projeto: Agencia IA Dream
---
# Recebedor local de imagens (YouTube)
- `ferramentas/youtube/receber-imagem.py` sobe em 127.0.0.1:8798; a página do Gemini/AI Studio (via javascript_tool) faz `fetch(img.src)` → blob → `POST /salvar?pasta=EP-0001/cenas&nome=EP0001-cena-NN.png`. Grava só em `entregas/youtube/episodios/`, só png/jpg/webp ≤ 20 MB, 409 se já existe (use `&sobrescrever=1`).
- Por quê: downloads do Chrome pediam aprovação do CEO a cada arquivo, chegavam atrasados, duplicavam e perdiam arquivos (4 perdidos no EP-0001).
- Subir de novo se o Mac reiniciar: `nohup python3 ferramentas/youtube/receber-imagem.py &`. Se o CSP da página bloquear o fetch, tentar canvas.toBlob; só então download. Ver [[Canal YouTube Historias que Ninguem Conta]] e [[Agencia IA Dream]].

- Resultado 16/11/2026: no Gemini web o fetch/canvas para o recebedor NÃO funciona (imagens vêm de lh3.googleusercontent.com sem CORS). Funciona no AI Studio? não testado com êxito. Caminho que deu certo: botão "Baixar no tamanho original" do Gemini + mover de ~/Downloads (recarregar a página antes de clicar; esperar ~1 min; conferir duplicatas). Gemini web gera 2752x1536 com vinheta escura nas bordas (crop 2–3%).
