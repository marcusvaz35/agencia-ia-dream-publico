---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [edicao, hyperframes, render, disco]
criado: 2026-11-25
atualizado: 2026-11-25
resumo: O overlay com alfa (png-sequence + qtrle) ocupa GBs; com o HD externo cheio, renderizar em pedaços de 10 s e juntar cada pedaço já na base
---
# Render com alfa enche o HD externo
- 25/11/2026, vídeo "A força da sinergia": o HD externo estava com só ~4 GB livres (100% de uso) e o HyperFrames recusou a parte 2 do overlay (pedia ~5,4 GB de quadros temporários).
- Um pedaço de 26 s do overlay em qtrle com alfa ocupou 3,3 GB. Fotos em tela cheia deixam o overlay muito mais pesado que só letra.
- Saída que funcionou: pedaços de 10 s; cada pedaço é renderizado em png, juntado na hora sobre o trecho da base (ffmpeg overlay, H.264 CRF 15) e os png são apagados. No fim, só concat dos pedaços com `-c copy` mais o áudio.
- Antes de um render longo, conferir `df -h "/Volumes/HD 1TB"`.
- Ver [[HD externo cria arquivos ponto-underline que quebram instalacoes]] e [[Agencia IA Dream]].
- 29/11/2026: o HD 1TB chegou a **0 bytes livres** (954 GB usados): `cp` e `yt-dlp` falharam com "No space left on device" e deixaram arquivos quebrados. Saída: apagar só os próprios arquivos quebrados, trabalhar na pasta temporária da sessão (disco do Mac, ~12 GB livres) e pedir ao CEO para liberar espaço; nada do HD apagado sem OK. Maiores itens: noruega 268 GB, Gravação iPhone sombra 149 GB, D014C002_260318HU.MP4 116 GB, Agencia IA Dream 109 GB.
- 29/11/2026: com o OK do CEO ("apaga o cache Premiere"), apaguei só os .cfa/.pek de "Adobe Premiere Pro Audio Previews" (3,5 GB, Premiere fechado). O HD foi a 18 GB livres. Os arquivos "._" somem junto com o principal (o erro "No such file" do find é inofensivo). Primeira opção de limpeza segura quando o HD lotar.
