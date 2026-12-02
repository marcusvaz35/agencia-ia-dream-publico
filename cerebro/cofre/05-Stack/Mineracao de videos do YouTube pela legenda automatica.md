---
tipo: stack
projetos: [Agencia IA Dream]
tags: [youtube, yt-dlp, legenda, transcricao, mineracao, pesquisa]
criado: 2026-11-24
atualizado: 2026-11-24
resumo: Achar todos os vídeos de uma pessoa no YouTube e ler as falas sem baixar vídeo, com yt-dlp (busca, canal e legenda automática)
---
# Mineração de vídeos do YouTube pela legenda automática

- Busca: `yt-dlp --flat-playlist -J "ytsearch50:<termo>"` só lista título, canal, duração e views. Usar vários termos (nome, nome + marca, podcast, entrevista, palestra, sócio) e juntar sem repetir.
- Canal inteiro: `.../channel/<id>/videos`, `/streams` e `/shorts`.
- Falas sem baixar o vídeo: `--skip-download --write-info-json --write-auto-subs --sub-langs pt-orig --sub-format vtt`. A legenda automática repete linhas; tirar as repetidas e agrupar em blocos de ~20 s com o tempo.
- Limite: com 6 pedidos ao mesmo tempo, 7 de 87 voltaram com erro 429. Repetir esses um por vez com `--sleep-requests 2` e pausa entre eles.
- Para ler muitas transcrições longas: dividir em lotes para agentes que usam `grep` nos termos do assunto, em vez de ler tudo.
- 1º uso: 87 vídeos do Eduardo, em 24/11/2026. Ver [[Videos do Eduardo em todos os canais]] e [[Agencia IA Dream]].
