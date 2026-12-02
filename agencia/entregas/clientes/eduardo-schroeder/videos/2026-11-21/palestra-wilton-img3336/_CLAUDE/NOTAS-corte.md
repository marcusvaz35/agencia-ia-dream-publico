# Notas de edição — corte do Wilton "O próximo passo" (IMG_3336) · 21/11/2026

Bruto: IMG_3336.MOV (70,1 s, iPhone vertical, 60 fps, HDR HLG). Cópia em Brutos/; SDR bt709 feito com avconvert
(~/Movies/agencia-carro/IMG_3336/IMG_3336-sdr.mp4). Plano aberto de uma sala grande, palestrante de corpo inteiro.

## Diagnóstico (edicao-narrativa-e-persuasao.md)
- Ideia única: ninguém tem certeza do resultado daqui a 2, 3 anos; a única certeza é o próximo passo (avião: aponta
  para o destino sem enxergar, desvia da tempestade, mas chega).
- Frase-âncora: "Tem um passo que eu consigo ter certeza, o próximo." (14,4–16,4 s do bruto).
- Arco em ordem? Sim (desejo → verdade dura → âncora → metáfora → fecho). Decisão: Caminho B — cold open da âncora +
  resto em ordem; miolo NÃO embaralhado. A âncora volta no lugar natural (12,8 s do corte), agora com contexto.
- Final: "Mas eu vou conseguir chegar, mesmo que eu precise fazer um desvio." (fecha a metáfora; o loop volta ao gancho).
  O bruto termina em "Mas eu não consigo enxergar o caminho." (frase que continua o raciocínio e não foi gravada até o
  fim): ficou de fora. A ligação explícita "avião = próximo passo" não está na gravação; o loop com o gancho faz essa ponte.

## Ordem e emendas (tempo do bruto)
gancho 14,40–16,47 · desejo 0,93–2,33 | 3,20–7,10 · verdade 7,37–10,17 · vida 10,47–13,10 · virada 14,23–16,47 |
17,07–18,13 | 18,37–20,80 · avião 34,57–37,83 | 37,93–38,83 | 39,73–41,40 · sem ver 44,83–46,60 | 47,47–48,57 |
49,00–49,60 | 50,27–51,07 | 52,17–54,07 | 54,47–55,67 · tempestade 56,73–59,23 | 59,30–61,90 · chegar 63,63–65,30 | 65,40–67,50
(mapa completo: mapa-de-emendas_v01.json). Cortes de 2 palavras grudadas feitos no vale da onda: 14,40 (oclusão do "t"
de "tem", depois de "mas") e 14,23 (entre "Então" e "mas").

## O que saiu
"Então," (muleta); "Hoje eu vou no Brasil, de um lado pro outro, no nosso avião próprio" (repete o avião);
21–34 s: Varginha/sul de Minas/escritórios/onde o Eduardo fica (desvio do assunto); "cara."; a repetição
"Não estou enxergando o destino."; a frase final incompleta. Respiros: nada ≥ 0,12 s (silencedetect −38 dB e respiros.py).

## Ganchos considerados
1) ESCOLHIDO: cold open "Tem um passo que eu consigo ter certeza, o próximo." (tese, frase curta e citável)
2) Abertura natural "Eu quero ter certeza... daqui dois anos, três anos. Você não vai conseguir ter certeza disso nunca."
   (identificação + verdade dura; a frase forte só chega aos ~5 s)
3) "Eu vou voar, milha e milha, sem mesmo ver o destino" (curiosidade; começa no meio da frase)
Headline (caixa branca, 0–10,2 s, até o fim de "nunca."): "Você nunca vai ter certeza / do resultado daqui a 2 anos. /
Do próximo passo, sim."

## Técnica
ferramentas/palestra/palestra_vertical.py (novo, 21/11): blocos em ordem livre, corte pela onda do carro-0830 com limiar
+4 dB (sala com eco: emenda no fim real da voz), reenquadramento que segue o rosto (zoom 1,45/1,65/1,85 alternando por
bloco para esconder os saltos), legenda Helvetica Bold 96 px de 1 palavra (palavra que piscaria < 0,2 s junta com a
próxima, até 14 letras), headline Montserrat 800 52 px. Zona segura do CEO: texto em x 70–1010 e y ≤ 1240.
Sem trilha e sem efeitos sonoros. Voz: passa-alta 80 Hz, compressor leve, −14,1 LUFS, pico −4,8 dBTP.
Grafia corrigida: "prova do avião" (Whisper) → "proa do avião".
