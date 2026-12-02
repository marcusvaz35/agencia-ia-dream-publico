---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [mineracao, react, transcricao, conferencia]
criado: 2026-11-29
atualizado: 2026-11-29
resumo: Sem baixar o áudio (yt-dlp bloqueado na mineração), o tema do minerado é deduzido pela legenda/tela e pode estar errado — o react 01 "Deus tem grandes planos" era na verdade uma declaração de prosperidade; transcrever logo após o download e antes de montar
---
# Mineração sem transcrição erra o tema do vídeo

- **29/11/2026:** na mineração dos reacts do Edu, o especialista-ganchos não pôde baixar o áudio, porque o yt-dlp estava bloqueado pela permissão do subagente. Ele descreveu o nº 01 como "Deus tem grandes planos, mas exige preparo".
- Depois do download, com o OK do CEO, o editor transcreveu o vídeo. Era uma declaração profética de prosperidade:
  - "período de bonança", "não vai precisar recorrer a empréstimo";
  - "digite Eu Creio", "manda pra ela".
  - Isso esbarra na regra do CEO de não fazer promessa de ganho, e o CTA do criador compete com o do Edu.
- **Como aplicar:**
  - transcrever cada minerado assim que ele for baixado, ANTES de montar e antes de entregar;
  - se o tema real não bater com a mineração, avisar o CEO e oferecer a reserva;
  - na mineração, marcar como "tema deduzido da tela" quando não houver transcrição.
- **Dica técnica:** o boxblur do ffmpeg recusa região menor que ~52 px (raio de croma 12). A caixa do `borrar` precisa ter pelo menos ~56 px.
- Ver [[React do Edu em tela dividida com gancho e CTA]] e [[Agencia IA Dream]].
