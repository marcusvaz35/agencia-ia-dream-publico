---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, design, telao, igreja, photoshop]
criado: 2026-11-15
atualizado: 2026-11-15
resumo: Telão da igreja = central 1000x600 + 2 laterais 512x768 (esquerda e direita que se completam); arte sempre baseada nas 20 referências do CEO — título curto gigante, tipografia display + manuscrita, fundo com clima, alto contraste
---
# Artes de telão da igreja

- CEO (15/11/2026): "toda vez que pedir arte para o telão, veja as referências e crie baseada nelas; guarde tudo no cérebro".
- **Medidas:** telão central **1000 x 600**; 2 telões laterais **512 x 768** (confirmado pelo CEO em 15/11/2026), esquerdo e direito, que **se completam** (arte única de 1024x768 cortada ao meio, sem cortar letra/rosto na emenda).
- Entrega: 3 PNG nas medidas exatas (central, lateral-esquerda, lateral-direita) + prévia lado a lado + PSD; pasta `entregas/<cliente>/telao/AAAA-MM-DD-<evento>/`.
- DNA: título curto e gigante legível de longe; tipografia é a estrela (serifada display de alto contraste ou sans condensada pesada + manuscrita/ligadura, palavra fantasma gigante, palavrinha em tarja); fundo com clima (natureza, céu, mapa, ilustração gravada, multidão desfocada, ondas de luz); paleta única por série; grão/papel/prisma; alto contraste por causa do LED.
- Referências (20): `conhecimento/referencias-telao/` (Agência); análise e método: `conhecimento/artes-telao-igreja.md`. Responsável: `web-designer`. Irmão de [[Artes de evento no estilo das referencias]] (Instagram).

Projetos: [[Agencia IA Dream]]
- 1º trabalho (15/11/2026, "Culto da Família"): Photoshop 2026 não respondeu ao osascript (timeout -1712, provavelmente janela inicial aberta) → feito em Pillow (`fonte/gerar.py`), Playfair Display + Snell Roundhand, paleta café/terracota/âmbar/creme; laterais "Culto da" | "Família".

- Estilo 'Sunday Service' (ref 21, 16/11/2026): título branco ultra-pesado itálico em 3D de verdade — melhor resultado com Impact itálico, 2 linhas justas, extrusão por cópias empilhadas em cinza-azulado claro, bloco girado em perspectiva e sombra macia; palavra fantasma gigante desfocada atrás; multidão azul desfocada + prismas. Arte pronta v3 em entregas/igreja/telao/2026-11-16-noite-de-sabedoria-v3/ (fundo procedural; trocar por placa do Gemini se possível).

- v4 aprovada em qualidade (16/11/2026): fundo gerado no Gemini web sem texto + título escrito por código (Playfair/manuscrita) = acabamento de designer; arte só por código (v1–v3) foi reprovada duas vezes. 3 direções (A biblioteca azul com luz dourada, B multidão com prisma, C lamparina) em entregas/igreja/telao/2026-11-16-noite-de-sabedoria-v4/. Chrome do CEO tem a pasta de downloads apontando para /Volumes/0=9/Download (inexistente) — corrigir nas configurações do Chrome.

- Preferência (16/11/2026): telão de igreja NÃO pode parecer místico/fantasia (biblioteca encantada, poeira dourada, lamparina mágica); o CEO quer cara de igreja de verdade — cruz de madeira, congregação em louvor (silhueta, mãos levantadas), vitral azul, palco com luzes. v5 em entregas/igreja/telao/2026-11-16-noite-de-sabedoria-v5/ (fundo Gemini realista + letras da v4).

- APROVADO (16/11/2026): 'Noite de Sabedoria' — nave de igreja azul (cruz de madeira, vitrais), letras manuscrita dourada + serifada creme, em entregas/igreja/telao/2026-11-16-noite-de-sabedoria-v5-nave/. Receita aprovada: fundo fotográfico gerado no Gemini web sem texto + título por código; laterais = 2ª foto da mesma nave (cruz inteira na esquerda, vitrais na direita), texto sobre faixa escura suave, fora da emenda.

- **Estilo "pomba no céu turquesa" (CEO, 29/11/2026; ref.: telão LED de cantos arredondados, "entre a PROMESSA e o cumprimento"):**
  - Fundo: céu turquesa com nuvens e uma pomba branca voando no centro.
  - Letras: "palavrinha" pequena arredondada em cima, palavra GIGANTE condensada alta (Oswald) e frase fina só de contorno à direita.
  - Primeiro uso: "Culto da Família", com o versículo Js 24:15 em contorno; laterais com "culto da FAMÍLIA" (esq.) e pomba + versículo (dir.).
  - Prévia com fundo provisório em `entregas/igreja/telao/2026-11-29-culto-da-familia/` (gerador `fonte/gerar.py`, texto em HTML/CSS no Chrome headless).
  - O fundo real vem do Magnific. A conta tem um modo grátis ("Credit-free generations": Nano Banana 2.1, x1, 1K = 0 crédito); 2K custa 65 créditos por imagem.
  - A pomba é recortada com o Vision do macOS e vai por cima das letras.
- **Resultado "Culto da Família" pomba (29/11/2026):** 2 gerações grátis no Magnific (Nano Banana 2.1, 1K, "Relax mode / Credit-free"), com a 2ª usando a 1ª como referência.
  - A pomba foi recortada pelo Vision do macOS e vai por cima das letras.
  - O turquesa da IA foi escurecido ~25%: o ciano original dava contraste de 1,7:1 com letra branca (some no LED); ficou ~3:1, com sombra azulada suave.
  - Versões A (versículo de contorno; recomendada) e B (sem frase), com PNG + prévia no palco + PSD (camadas de pixel; "final" é palavra reservada no ExtendScript).
  - O versículo de contorno não lê a 25%.
  - Os PNG do Magnific chegam em ~/Downloads com 30–60 s de atraso.
  - As criações a apagar depois da aprovação estão em `_CLAUDE/magnific/registro.md`.
- **APROVADO (29/11/2026):** o CEO escolheu a versão B (sem frase) do Culto da Família pomba: só "culto da FAMÍLIA" + pomba, sem o versículo de contorno. Arquivos em `entregas/igreja/telao/2026-11-29-culto-da-familia/` (APROVADO.md).

- **Estilo "arco" (ref "Culto de Missões", CEO 29/11/2026):** papel claro com vinheta cinza e grão; arco (semicírculo) com a foto e a estrada abrindo da linha do diâmetro até as bordas de baixo; título em 2 tempos: palavrinha em sem serifa LARGA (Archivo Expanded ExtraBold, creme) + palavra gigante em serifada de alto contraste (Kalnia ~peso 420/largura 104, creme, a mais próxima da ref entre as grátis) com "O" de traço em S por dentro e "E" com braço do meio ondulado desenhados por código.
  - 1º uso: "Noite de Sabedoria" — foto Magnific grátis (estrada à noite até 3 cruzes, céu estrelado + âmbar no horizonte); laterais = 2 arcos (cruzes à esquerda; estrada + título creme à direita). `entregas/igreja/telao/2026-11-29-noite-de-sabedoria-arco/` (`fonte/gerar.py`). Aguardando aprovação.
  - A fonte exata da ref não foi identificada por busca; para achar fonte de imagem, comparar candidatas lado a lado (`_CLAUDE/comparar-fontes.jpg`).
