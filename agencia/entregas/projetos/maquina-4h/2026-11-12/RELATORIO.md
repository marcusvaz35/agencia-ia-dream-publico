# Relatório — Máquina das 4:00, rodada 1 (12/11/2026, 16:32–16:45, ~13 min)
| Etapa | O que foi feito | Tempo |
|---|---|---|
| 3 Baixar | 3 reels baixados com yt-dlp (sem login), em 03-brutos/ (só análise, não repostar) | ~1 min |
| 3 Transcrever | hyperframes transcribe 0.9.39, Whisper "small", pt: SRT + palavra a palavra + txt em 03-transcricoes/ | ~2 min |
| 4 Estruturas | 04-estruturas.md (gancho, problema, virada, chamada, tempos) | ~2 min |
| 5 Roteiro | 05-roteiro.md, 44 s, 13 cartões | ~2 min |
| 6 Voz | NÃO feita (chave ElevenLabs ausente); vídeo sem narração | — |
| 7 Vídeo | Texto grande animado (fade) sobre vídeo EAC77794 escurecido 40%, música Sparks, -14,1 LUFS, 1080x1920 h264 yuv420p, 44 s | ~6 min |
| 7 Conferência | 13+ quadros espalhados vistos, brilho mínimo 69,8 (>45), acentos ok, nada cortado, zona segura ok; leve 8,4 MB | incluso |
| 8 Aviso | video-pronto.mjs rodado | <1 min |

## Onde travou
- Nada grave. Erros pequenos meus: yuvj (faixa de cor) corrigida para yuv420p tv; sed do macOS; orfã "O" no gancho, reescrito.
- Transcrição Whisper small erra palavras em português (ex.: "porta close", "praia"); basta para estrutura, não para citação.

## O que a máquina ainda NÃO faz sozinha
1. Escolher bons virais: a busca achou reels abaixo do critério; precisa de busca por perfis grandes confirmados.
2. Voz: sem ElevenLabs configurado o vídeo é só texto. Narração/voz clonada depende de chave + OK do CEO.
3. Escolher o vídeo base sem repetir: não há registro automático de quais trechos dos posts já agendados foram usados; usei EAC77794 (46 s) sem poder confirmar que não foi usado. Falta um registro de uso.
4. Copiar/roteirizar com julgamento: o roteiro foi escrito por mim; revisão de tom pelo CEO ainda necessária (fé/obras).
5. Animação é simples (fade); sem 3D nem sincronia com fala; sem legenda palavra a palavra porque não há voz.
6. Envio ao celular: canal não definido (só video-pronto: cópia, lista, notificação no Mac).
7. Agendador das 4:00: Mac ligado, Chrome logado e limite 429 do Instagram.
8. Download funcionou sem login, mas pode falhar com reels privados/limite.
