# Plano de edição — Interioriza (Eduardo Schroeder) — 17/11/2026
STATUS: plano pronto, vídeo NÃO montado (MCP do Edits recusou conexão: ECONNREFUSED; o app está aberto na porta 19501, mas a sessão não conectou. Precisa reconectar com /mcp -> metapilot-native).
Episódio: 55:05, 1920x1080, 29,97 fps, 3 câmeras alternadas (Eduardo close, Izabella close, plano aberto). Transcrição: `2026-11-17-interioriza-transcricao.txt` (tempos do Whisper, ±0,5 s; refinar com palavra a palavra no Edits).

## Assunto escolhido
Entregar a empresa a Deus (evento em 2020) -> dívida de R$ 10 mi vira 281 lojas vendidas no ano seguinte e um avião. É o assunto do exemplo do CEO (empresário + Deus + negócios), é história completa e tem número.

## Corte (alvo ~88-92 s antes da limpeza de respiros)
| # | Origem | Fala (resumo, do SRT) | Câmera do Eduardo |
|---|---|---|---|
| A (gancho de fala) | 16:41-16:50 | "...a gente precisa corrigir o modelo e seguir as regras. Então, em tudo na nossa vida, a partir de hoje, passa a ser 100% dos princípios de Deus." | sim, tela cheia |
| B | 16:03-16:10 | "...falei, Deus, se você quer que eu levante daqui, você me ajuda. Porque com as minhas próprias pernas eu não consigo." | sim |
| C | 17:16-18:34 | "A partir do momento que eu fiz isso, coisas começaram a acontecer... Michel Teló... fundo emprestou 300 mil... vendi 1,5 milhão a mais... 281 lojas... 283... 277... saímos de uma dívida de 10 milhões e em agosto do ano seguinte eu estava comprando um avião... falava assim: Deus." | sim até 18:29; 18:30-18:44 só plano aberto (Eduardo de lado) |
Cortes entre A, B e C caem em fim de frase. B->C pula 16:10-17:16 (renúncias, 110 kg): não muda o sentido. Atenção: de 16:10 a 16:25 (a frase "100% entregue para Deus") o episódio só mostra o plano aberto, sem close do Eduardo; por isso a frase-chave vem de A (16:44, com close).
Material já pré-cortado (originais intactos) em `~/Movies/agencia-podcast/interioriza/material/`: A-gancho, B-conversao, C-milagre.

## Banco de reações da Izabella (close, ouvindo, sem falar; áudio sempre só do Eduardo)
Pré-cortes em `~/Movies/agencia-podcast/interioriza/material/`:
| Arquivo | Origem | Emoção | Usar em |
|---|---|---|---|
| R3 | 18:11-18:14 | sorriso aberto/admirada | "281 lojas" / "comprando um avião" |
| R2 | 16:55-16:58 | atenta, sorrindo | B ("você me ajuda") |
| R5 | 49:02-49:06 | sorriso ouvindo | "coisas começaram a acontecer" |
| R4 | 33:50-33:54 | séria, empática | "dívida de 10 milhões" |
| R1 | 14:10-14:14 | risada | só se houver trecho leve (Michel Teló) |
Fraco: cada reação tem só 3-4 s (a câmera da Izabella aparece em pedaços curtos); para divididas de 7+ s é preciso encadear 2 reações ou fazer loop ida-e-volta. A caminho: conferir no Edits a boca fechada de cada reação e quadros R4/R5 (classificação foi por cor + olho, não por áudio). Não usar reação em trecho de fala sensível.

## Estrutura tela cheia / dividida (tempos relativos ao corte)
0-2,5 s DIVIDIDA com gancho em faixas brancas (Eduardo em cima, R2 embaixo) | até ~12 s CHEIA | B+início C DIVIDIDA (R5) ~8 s | CHEIA ~14 s | DIVIDIDA no "281 lojas" (R3) ~7 s | CHEIA | DIVIDIDA no "dívida de 10 milhões... avião" (R4 -> R3) ~9 s | final CHEIA em "Deus.". ~45% dividido, trocas em virada de frase.

## Ganchos (escolha do CEO; recomendo o 1)
Texto exato da caixa branca, 3 linhas alinhadas à esquerda, ~2,5 s (formato da referência), e se quiser falado, usa A (16:44) como gancho de fala.
1. (padrão, referência do CEO) "Eu entreguei minha empresa / pra Deus e o milagre / aconteceu" — Eduardo não diz "milagre" no trecho; ele diz que passou a viver "100% dos princípios de Deus" e depois "coisas começaram a acontecer". [CEO/EDUARDO CONFIRMA a palavra "milagre"; mais seguro: "...e tudo começou a mudar"].
2. (número, FATO da fala) "Saí de 10 milhões de / dívida e, no ano seguinte, / eu estava comprando um avião" — fiel a 18:24-18:33.
3. (molde 3, vida real) "Sabe o que mudou na minha / empresa quando eu parei / de fazer 'só um jeitinho'?" — cumpre com 16:27-16:44 (impostinho, dois CNPJs, andar dentro da regra); precisa que A/B tragam esse trecho (16:24-16:44), +20 s.
4. (molde 2) "Ninguém fala, mas eu vou falar: / empresário que se afasta de Deus / chega perto de dívida" — vem de 19:28 ("quanto mais distante da espiritualidade, mais perto de dívida"), fora do trecho principal: serve para outro corte.
5. (molde 6, quebra) "Parece só fé, mas foi uma / decisão de negócio: / seguir as regras" — cumpre com 16:27-16:44 ("se não for sustentável dentro da regra, o modelo está errado"). [CEO confirma tom].
Gancho padrão = 1 (ou 2, que é 100% literal). Banco de ganchos: nenhum registro anterior sobre Deus/dívida; registrar o escolhido com tipo=escrito.

## Legenda / áudio / final
Uma palavra por vez branca negrito com sombra (Edits generateCaptions + setCaptionStyle); corrigir "Cheirimbão"->"Cheirinho Bão", "Teló", "Hilton/Wilton" (conferir grafia com o Eduardo). Sem efeitos sonoros nem trilha. -14 LUFS, 1080x1920 30 fps bt709. Exportar como `12h-podcast-1-entreguei-a-empresa-a-deus.mp4` + `-leve.mp4`; depois portão e video-pronto.mjs.
