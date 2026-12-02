# Palestra 1 — "Bilionário de novo" (Eduardo Schroeder)
Corte de 41 s, 1080x1920, -14,6 LUFS. Bruto: 141 s, na verdade VERTICAL (2160x3840 com rotação no arquivo), ~59,55 fps.
- Gancho: "Por que menos de 1% da população é bilionária?" + headline embaixo (caixa branca, sai no 1º corte, ~3,4 s).
- Contexto: 1% milionária, 3% ganha mais de R$ 27 mil (cartão creme), maioria na classe média ou miséria.
- Impacto: dividir a renda por igual, Bíblia/7 anos, "o bilionário era o bilionário de novo... o pobre era o pobre de novo" + clarão e sub-drop final.
- Provisório: trilha (drone grave sintetizado, sem direitos), headline, fontes e cartões. Trilhas do CEO não usadas (não dá para julgar o clima de ouvido; são gravações comerciais).
- Conferir antes de postar: "3% ganha mais de R$ 27 mil" e "Bíblia: riquezas redivididas a cada 7 anos" são afirmações dele, sem fonte.
- Tempos: transcrição 37 s; render 4 min; áudio 1 min; total ~35 min (perdi ~10 min: proxy esticado por rotação, detector de rosto lento).
- Para ganhar velocidade: script único (rotação/proxy certo, rastreio de rosto, render+áudio) — os scripts estão em ~/Movies/agencia-palestras/p1/work/.

## V2 (12/11, após "ficou amador") — palestra-1-bilionario-de-novo-v2.mp4 (+ -leve)
Mesmo corte, mesmo gancho/contexto/impacto, mesma headline embaixo, mesma trilha provisória. Mudou:
- Legenda no padrão do ref-3: pequena (44 px), branca, bloco de 2–4 palavras com troca seca (sem "frase que cresce"), y 1290 (67% da altura, como a ref); enquanto a headline está na tela, sobe para y 1010 para não colidir.
- Destaques estilo ref-3 (palavra enorme em itálico black, gradiente com brilho, blur-in + revelação esquerda→direita): "menos de 1%", "miséria", "Bíblia", "o pobre / de novo." (4 em 41 s; a ref tem 2 em 83 s — está mais carregado, dá para tirar 1–2).
- Inserções refeitas na gramática do exemplo-graficos: fundo off-white com grade, etiqueta com quadradinho, título Montserrat + 2ª linha Playfair itálico azul, diagrama que prova a frase (100 bolinhas com 3 azuis = 3%; 5 pílulas Bilionário→Pobre que igualam = "redivididas por igual"), easing, entrada na palavra, legenda escura com a palavra falada sublinhada em azul.
- Igual à referência: tamanhos/posição/cores medidos. Ainda difere: fontes são substitutas (Montserrat no lugar de Poppins; itálico dos destaques é inclinação digital, não itálico desenhado); sem desenho de rosto/ícones em traço (usei bolinhas e pílulas); o glow é mais simples; a ref não tem headline.
- Ferramenta: ferramentas/palestra/ (render2.py, audio.py, gfx2.py, editar-palestra.sh). Ainda não é um comando que faz tudo do bruto (transcrição, escolha de trechos e rastreio ficam em a1.py/a2.py manuais).
