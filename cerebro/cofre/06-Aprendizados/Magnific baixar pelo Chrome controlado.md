---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [magnific, chrome, download]
criado: 2026-11-26
atualizado: 2026-11-26
resumo: No Magnific aberto pelo Claude in Chrome, o botão "PNG" da criação não salvou arquivo em ~/Downloads; usar captura em zoom para mostrar ao CEO e "Use image" para reaproveitar dentro do Magnific
---
# Baixar do Magnific pelo Chrome controlado
- 26/11/2026, ficha da Bia: clicar em "PNG" na tela da criação não gerou arquivo em `~/Downloads` nem em outra pasta recente.
- A URL da imagem fica num CDN com token, e a ferramenta de JavaScript esconde a parte com o token.
- **Saída que funcionou:** abrir a criação e fazer captura em zoom da área da imagem (`zoom` com `save_to_disk`, cerca de 1456x813) para mostrar ao CEO. Para usar a imagem como referência, usar o "Use image" dentro do próprio Magnific, sem baixar.
- **Se precisar do arquivo original em 2K:** testar o menu da seta ao lado de "PNG" ou pedir ao CEO para clicar em baixar.
- Ver [[Influenciadora virtual para vender maquinas de cafe]].
- **Captura de criação recém-aberta:** a imagem carrega borrada por 1 a 3 s. Esperar uns 4 s e tirar o mouse de cima antes da captura em zoom, senão sai borrada ou com a seta do mouse.
- **Gerar em sequência no gerador:** depois de cada "Generate", o botão muda de altura conforme o tamanho do texto. Conferir o custo passando o mouse por cima antes de cada clique. A referência `@img1` continua presa entre uma geração e outra.
- **Atualização (26/11, 12:05):** as PNGs da ficha **chegaram** em `~/Downloads` (11:33), só demoraram a aparecer. O download do MP4 do Kling 2.5 (menu MP4 → Original → Download) não chegou nem depois de 1 min. Suspeita: o Chrome bloqueia "vários downloads automáticos" do mesmo site e espera o OK do usuário numa barra que a extensão não vê. Pedir ao CEO para clicar em Permitir, ou mandar o link da criação para ele assistir.
- **Teste do recebedor local (26/11, 14:20):**
  - `fetch(video.currentSrc)` na página do Magnific funciona: o MP4 vem do CDN pikaso.cdnpk.net como blob (5 MB).
  - O envio para `http://127.0.0.1:8799` fica pendente, mesmo com um corpo de 8 bytes e o recebedor respondendo ao preflight pelo curl. Provável aviso do Chrome de **acesso à rede local** (Local Network Access) esperando o usuário.
  - Também: o `HTTPServer` de uma thread travou com uma conexão presa. Usar `ThreadingHTTPServer` com timeout.
  - O JavaScript do Chrome corta em 45 s: rodar `fetch` sem `await` e guardar o resultado numa variável da janela.
- **RESOLVIDO (26/11, 14:30):**
  - Depois que o CEO clicou em **Permitir** no aviso do Chrome (acesso à rede local), o recebedor `ferramentas/receber-midia-bia.py` (127.0.0.1:8799, só origem magnific.com) passou a receber na hora.
  - **Receita:** abrir a criação → `fetch(video.currentSrc)` → blob → POST `http://127.0.0.1:8799/salvar?nome=...mp4`, sem `await` longo.
  - Para não confundir os arquivos, identificar cada vídeo pelo prompt do painel (procurar o rótulo "Prompt").
  - Também: o download pelo botão MP4 → Original → Download **chega**, só que com atraso, e o horário do arquivo pode enganar.
- **29/11/2026 — quando o botão PNG não salva nada:** o perfil do Chrome estava com a pasta de downloads em `/Volumes/0=9/Download` (não existe), então o download some. Saída sem mexer no Chrome do CEO: um receptor local em Python (`127.0.0.1:8797`, CORS para `https://www.magnific.com` + `Access-Control-Allow-Private-Network: true`), e na página interceptar `HTMLAnchorElement.prototype.click` — quando o Magnific cria o `<a href="blob:…">` do download, ler o blob e fazer `fetch` POST para o receptor. Veio o PNG cheio (1376x768). O `src` das imagens da página é só prévia (800 px, token preso ao `preview=1`; tirar o parâmetro dá 403). Ler o `src` pelo javascript_tool é bloqueado (URL com token).
