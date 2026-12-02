# Reel "Cheirin Bão nos EUA" — relatório (13/11/2026)
**Entendi:** narração do Eduardo (36,3 s) sobre a Cheirin Bão nascer em Minas, crescer no Brasil e inaugurar em 20/11 a primeira unidade nos EUA, em Ashland (região de Boston) — "um negócio sem fronteiras". As imagens da pasta bostom são exatamente essa loja (fachada, interior, rua), então bate com o áudio.
**Material visto:** IMG_6424 = fachada ao entardecer + interior; 6684–6688 = fachada/calçada; 6689 = caminhada até a entrada; 6690/6691/6702/6703 = rua e esquina (6691 é paisagem real, sem rotação); fotos 6662/6664/6665/6677 = letreiro "Cheirin Bão, 12 Pond St" e fachada. Os .MOV eram HDR HLG com rotação -90: convertidos para SDR 1080x1920 (avconvert) em ~/Movies/agencia-bostom/sdr, sem esticar. Originais intactos.
## Plano de cenas
| Tempo | Fala | Visual |
|---|---|---|
| 0,0–4,0 | Quem disse que uma marca brasileira precisa ficar limitada ao Brasil? | gráfico: pílula "marca brasileira" cercada por caixa tracejada "Brasil" + "?" |
| 4,0–7,8 | nasceu em Minas Gerais, cresceu pelo Brasil | gráfico: Minas Gerais → Brasil |
| 7,8–12,3 | agora... um dos passos mais importantes | VÍDEO real 6689 (caminhada até a loja) em cartão |
| 12,3–13,9 | No dia 20 de novembro | gráfico: calendário NOV 20 |
| 13,9–17,2 | primeira unidade nos Estados Unidos | VÍDEO real 6424 (fachada, letreiro aceso) |
| 17,2–19,4 | Ashland, região de Boston | FOTO 6662 (letreiro, 12 Pond St) com push-in + pin |
| 19,4–23,35 | muito mais do que abrir uma cafeteria | VÍDEO real 6424 (porta e interior) + etiqueta "em outro país" |
| 23,35–26,55 | levar uma marca brasileira a um novo mercado | gráfico: Marca brasileira ↓ Novo mercado (azul) |
| 26,55–29,65 | novos consumidores e novas oportunidades | gráfico: checklist com checks azuis |
| 29,65–33,35 | visão, estratégia e execução | gráfico: 3 pílulas com "+" |
| 33,35–37,1 | negócio sem fronteiras | VÍDEO real 6691 (rua) em cartão; a caixa tracejada (do início) se dissolve em "fronteiras" |
Nenhum número além de "20 de novembro" (da fala).
## Técnica
Estilo do exemplo: fundo off-white com grade, etiqueta com quadradinho, título bold + 2ª linha serifa itálica azul, traço preto + um azul, legenda ≤3 palavras com palavra-chave azul sublinhada, easing. Tempos de entrada pelos tempos do Whisper por palavra. Áudio: voz original só com ganho (sem cortes/edição) + trilha sintetizada de pad suave (~22 dB abaixo) + 12 sons sutis (pop/whoosh do pacote); -14,1 LUFS, pico ~-1 dBFS. Conferidos 18 quadros (folha em _fonte), sem cena preta, fundo claro.
## Provisório / diferenças do exemplo
- Rosto do narrador: recorte do desenho do próprio exemplo, **estático** (no exemplo a boca mexe). Trocar por desenho oficial do Eduardo se existir.
- Aplicado limitador suave na voz (TTS tinha pico alto) para chegar a -14 LUFS.
- Cenas reais em cartão arredondado (pedido do CEO); o exemplo só tem gráficos.
- Não rodei o portao.py do EDIT IA PRO (render próprio em Pillow/ffmpeg); conferência manual. Não conferi em celular.
- Trecho interior mostra pessoa de costas/desfocada rapidamente; se preferir sem pessoas, trocar o trecho (6424 a partir de 41,8 s).
## Arquivos
Principal 55 MB e versão leve 6,3 MB (< 9,5) nesta pasta; fontes em _fonte/. Nada postado/agendado.

---
# v2 — lip-sync do rosto (13/11/2026)
Arquivos: `boston-expansao-eua-v2.mp4` (55 MB) e `boston-expansao-eua-v2-leve.mp4` (6,3 MB). A v1 foi mantida. Áudio idêntico (mesmo mix.wav) e o resto do vídeo inalterado.
**O que foi feito**
1. Extraí do exemplo.mp4 os 860 quadros do rosto e alinhei cada um ao rosto base (correlação de fase). Agrupei as bocas em 7 grupos (k-means) e escolhi 6 formas reais do desenho do exemplo: fechada, pouco aberta, média, bem aberta ("a"), arredondada ("o/u") e sorriso/dentes ("e/s"). Cada uma foi colada, com borda suave, sobre o MESMO rosto base: o resto do rosto fica idêntico, sem tremer.
2. Faixa de lip-sync a 30 fps a partir do áudio original: energia RMS (janela ~50 ms) para abrir/fechar; centroide espectral para separar "o/u" (grave) de "a/e"; cruzamentos por zero + centroide alto para "s/f/ch" (sorriso); boca fechada em silêncio (< -24 dB do pico); b/p/m: 2 quadros fechados no início da palavra (usa a transcrição); histerese: trechos de 1 quadro viram o vizinho (não pisca). Mais um "respirar" de ±1,2 px no rosto.
3. Rerender só com o rosto trocado, mesma posição/tamanho em todas as cenas.
**Como medi a sincronia:** tira com 3 trechos de 2 s (1,0–3,0 / 13,5–15,5 / 29,7–31,7) com a energia do áudio em cima e os rostos do vídeo final a cada 0,1 s embaixo (`_fonte/lipsync/sincronia-3-trechos.png`): boca fechada nas quedas/pausas de energia, aberta nos picos, nos 3 trechos. É conferência visual por quadros, não vi rodando em tempo real em tela.
**Limites:** a boca segue a energia/timbre do áudio, não é fonema exato (não há aligner fonético); só 6 formas; não incluí piscar de olho (o exemplo não tem quadro de olho fechado utilizável) nem balanço de cabeça. Como é recorte do exemplo, vale trocar por arte oficial do Eduardo se existir.

---
# v3 — rosto que alterna de tamanho (13/11/2026)
Arquivos: `boston-expansao-eua-v3.mp4` (52 MB) e `boston-expansao-eua-v3-leve.mp4` (6,4 MB). v1 e v2 mantidas. Áudio idêntico; lip-sync = mesmo `lipsync.json` (energia + timbre + transcrição). O alinhamento por letra do ElevenLabs NÃO foi usado (chave sem permissão; se vier `lip/eleven-alignment.json`, refina-se numa v4).
| Cena | Tempo | Tipo | Rosto (escala · posição) |
|---|---|---|---|
| S1 pergunta | 0,0–4,0 | gráfico (diagrama reduzido e subido) | GRANDE 2,5× · centro |
| S2 Minas→Brasil | 4,0–7,8 | gráfico | médio 1,6× · centro |
| S3 caminhada | 7,8–12,3 | vídeo real | pequeno 1,0× · rodapé direito |
| S4a calendário | 12,3–13,9 | gráfico | médio 1,6× |
| S4b fachada | 13,9–17,2 | vídeo real | pequeno |
| S4c Ashland | 17,2–19,4 | foto | pequeno |
| S5 interior | 19,4–23,35 | vídeo real | pequeno |
| S6a mercado | 23,35–26,55 | gráfico | médio 1,6× |
| S6b checklist | 26,55–29,65 | gráfico | médio 1,6× |
| S7a visão/estratégia/execução | 29,65–33,35 | gráfico (pílulas subidas 40 px) | médio 1,6× |
| S7b sem fronteiras | 33,35–36,0 | vídeo real | pequeno |
| S8 fecho (novo, 1,1 s) | 36,0–37,1 | gráfico: "Cheirin Bão / nos Estados Unidos." (da fala) | grande 2,2× |
Transições: tamanho e posição mudam com ease suave de 0,45 s, começando 0,1 s antes do corte da cena (sem pulo seco). Sprites refeitos em 4× (alfa com Lanczos + curva de contraste) e reduzidos ao tamanho de cada quadro: linhas nítidas mesmo a 2,5×, embora a arte-base do exemplo tenha só 164 px (um pouco mais suave de perto). Diagrama da S1, calendário e pílulas da S7a foram reposicionados para não bater no rosto; legenda segue em y≈1500, rosto grande termina em y≈1470.
Conferência: 21 quadros incl. transições (`_fonte/conferencia-v3-21-quadros.png`); comparação com v2: só mudam rosto, S1/S4a/S7a (posições) e o fecho S8.
Limite: S8 é um acréscimo meu nos últimos 1,1 s (silêncio após a fala), com texto só de fatos da fala; se preferir sem, é só reverter.

---
# v4 — lip-sync por visemas com o alinhamento letra-a-letra do ElevenLabs (13/11/2026)
Arquivos: `boston-expansao-eua-v4.mp4` (53 MB), `boston-expansao-eua-v4-leve.mp4` (6,6 MB) e o clipe de perto `rosto-lipsync-v4-0-6s.mp4` (rosto grande + palavra atual, 0–6 s, com o áudio). v1–v3 mantidas. Resto idêntico à v3 (cenas, tamanhos do rosto, áudio -14,1 LUFS). Usei só `lip/eleven-alignment.json` (590 letras com tempo); não toquei na chave.
**Visemes (9 bocas, todas do mesmo rosto base):** fechada · estreita "e/i" · pouco aberta (l,n,t,d,r,k) · média ("e/é") · bem aberta ("a, ã") · arredondada ("o, õ") · "u" pequena · dentes (s,z,c,ç,x,ch,j,g) · f/v (dentes no lábio inferior). Seis vêm de quadros reais do desenho do exemplo; "u", "e/i" e "f/v" são derivadas dessas bocas reais (aperto horizontal, alongamento e lábio inferior elevado), sem IA. Folha ampliada: `_fonte/lipsync_v4/v4_mouths_zoom.png`.
**Regras:** b/p/m = boca fechada no instante da letra, mínimo 2 quadros (44 bilabiais no texto); qu/gu sem o "u"; h mudo; dígrafos tratados como um som; espaços ≥ 0,12 s e pontuação = fechada; consoantes rápidas (< 70 ms) misturam com a vogal vizinha (não piscam); visema antecipado 40 ms; formas seguram ≥ 2 quadros a 30 fps; fechada antes da 1ª letra e depois da última. Extras: piscar (~167 ms a cada 3–5 s, olho fechado desenhado em traço), balanço de cabeça ±0,5°, leve vaivém ±1 px, "aceno" de 1,3 px no início de palavras longas, respirar.
**Conferência da sincronia** (tiras a 30 fps, rosto + letra com tempo + visema; `_fonte/lipsync_v4/sincronia-palavras-1.png` e `-2.png`):
| Palavra | Letras → visemas (quadros) | Resultado |
|---|---|---|
| Brasil (3,2 s) | B fechada 3,23 → r,a bem aberta 3,30–3,43 → s dentes 3,47–3,53 → i,l pouco aberta | fecha no B, abre no "a" |
| brasileira (1,2 s) | b fechada 1,33–1,37 → a aberta → s/i estreita → e,i,r | ok; piscada em 1,80 |
| primeira (14,8 s) | p fechada 15,00–15,03 → i estreita → m fechada 15,27 → e,i aberta | fecha em p e m |
| novembro (13,2 s) | o arredondada → v dentes/média → e → m,b fechada 13,57–13,70 | m+b fecham ≥ 4 quadros |
| Estados (16,1 s) | E média → s dentes → t,d pouco aberta → o arredondada → s | ok |
| Boston (18,5 s) | B fechada 18,67–18,77 → o → s dentes → t pouco aberta | fecha no B |
Comparação v3×v4: v3 seguia a energia do áudio (abre/fecha por volume, 6 bocas); v4 segue a palavra (letras, 9 bocas, fechamento real em b/p/m, pausas fechadas). **Limites:** verificação é por quadros e letras, não em tempo real em tela; bocas derivadas ("u", "e/i", f/v) são aproximações no estilo do exemplo; "2" e "0" de "20" mapeados como "e/i" e "média" (o alinhamento dá os dígitos, não "vinte"); 4 sombras de olho fechado são traço simples (curva), sem pálpebra detalhada.

---
# v5 — rosto "humano" copiando o movimento do exemplo (13/11/2026)
Arquivos: `boston-expansao-eua-v5.mp4` (55 MB), `boston-expansao-eua-v5-leve.mp4` (6,6 MB), clipe lado a lado `comparacao-exemplo-x-v5-0-6s.mp4` (esquerda: exemplo; direita: nossa v5, 6 s, mesma escala, com o áudio do Eduardo). v1–v4 mantidas; resto do vídeo e áudio idênticos (-14,1 LUFS). Nenhuma API paga foi chamada e a chave não foi usada.

## A. O que o exemplo realmente faz (medido em 860 quadros a 30 fps)
Método: cada quadro do rosto alinhado ao rosto base por correlação de fase com subpixel, por região (cabelo, sobrancelhas, olhos, nariz, bigode, queixo); curvas em `_fonte/rosto_v5/curvas_exemplo_8-14s.png`, números em `analise.json`.
| Parâmetro | Medida no exemplo |
|---|---|
| Boca | abertura CONTÍNUA: histograma da abertura em 10 faixas = 4/23/72/148/209/238/122/36/5/3 quadros (muitos estados intermediários, sem 6–9 "formas"); variação média por quadro 6% da amplitude, p95 22% (transição suave de 2–4 quadros) |
| Mandíbula/queixo | MOVE: queixo relativo ao nariz tem desvio de 2,4 px e amplitude de -9 a +5 px (a mandíbula cai ao falar) |
| Bigode/bochechas/barba | MOVEM com a boca: desvio 2,4 px (a malha de barba desloca) |
| Sobrancelhas | sutis: desvio 0,56 px, amplitude -3 a +1,7 px, sobem em ênfase |
| Cabeça | desloca devagar e de forma contínua: dy desvio 1,6 px (-4,5 a +4,7), dx 0,75 px; oscilação dominante 0,87 Hz; velocidade média 0,25 px/quadro; tem giro/inclinação 3D (o contorno e o sombreamento mudam) |
| Pausas | o áudio do exemplo quase não tem pausa (0 quadros < -50 dB); a boca fecha entre frases e a cabeça acomoda |
| Piscar | o rosto pisca no meio do vídeo (quadros de olho fechado existem), mas minha medição automática confundiu piscada com giro de cabeça: NÃO tenho frequência confiável |
| Relação com o áudio | boca e energia são ligadas por palavra, não por volume (correlação direta energia×abertura só 0,09; a abertura depende da vogal, não da força) |
**Conclusão (inferência):** o exemplo é um VÍDEO gerado de um retrato (cabeça girando em 3D, mandíbula, barba e sombras mudando, linhas finas variando), não um desenho com 6 bocas trocadas. É compatível com geração de lip-sync por IA a partir de imagem + áudio; não consigo provar qual serviço foi usado.

## Por que a nossa v4 parecia estranha (comparações em `_fonte/rosto_v5/comparacao_quadro_a_quadro.png` e `comparacao_pose_cabeca.png`)
1. Troca seca entre 9 bocas coladas (sem morph); só a boca mexia.
2. Sem mandíbula/queixo, sem bigode e barba acompanhando.
3. Cabeça rígida (±1 px artificial), sem giro 3D.
4. Piscar desenhado como contorno (arco) por cima do olho: parecia um adesivo.
5. Render do rosto com limiar binário: cabelo "empastado" e preto chapado, perdendo as linhas finas do exemplo.

## C. O que mudou na v5 (animação gratuita)
Em vez de desenhar bocas, a v5 REUSA os 860 quadros reais do rosto do exemplo (mesmo desenho do Eduardo) e ESCOLHE a sequência quadro a quadro (Viterbi): custo de boca = distância entre a boca do quadro e a forma pedida pelas letras (alinhamento ElevenLabs, visemas suavizados com coarticulação, bilabiais b/p/m com peso 4×) + custo de continuidade de pose (quadros consecutivos do exemplo são "grátis", saltos custam). Resultado: mandíbula, barba, sobrancelhas, giro de cabeça e piscadas vêm do exemplo, naturais; a boca segue a nossa fala. Rosto desenhado agora em tons de cinza (linhas finas, sem limiar) com nitidez extra quando grande.
Medidas da v5: fechamento nos bilabiais = 94% dos quadros "fechada" pedidos; velocidade de cabeça p95 = 0,98 px/quadro (exemplo: 0,93), ou seja, sem tremor; ~460 trocas de trecho em 1113 quadros (corridas médias de 2,4 quadros). Tira de sincronia: `sincronia-palavras-1/2.png` (Brasil: boca fecha no B a 3,20–3,23 s e abre no "a"; primeira: fecha no p a 15,00 e no m a 15,27; novembro: m+b fechados 13,57–13,70).
**Limites (honestos):** (1) o repertório de bocas é o que o exemplo falou em 30 s; vogais/consoantes raras ficam aproximadas (acerto de visema ≈ 67% pelo protótipo mais próximo; bilabiais 94%); (2) em trocas de trecho pode haver microsalto de pose (mantido pequeno pelo custo de continuidade); (3) a pele do exemplo é branca e aqui fica transparente sobre o fundo off-white (diferença sutil); (4) conferência por quadros/tira, não vi rodando em tela cheia; (5) é "marionete de quadros reais", não geração nova: nunca terá a naturalidade de um modelo de vídeo por IA com o áudio exato.

## B. Pesquisa: dá para gerar ESTE rosto falando via ElevenLabs? (só documentação, nada chamado)
- A ElevenLabs tem "Image & Video" com lip-sync imagem→vídeo falando (modelos listados: Creatify Aurora, Veed Fabric, HeyGen Avatar 4, OmniHuman 1.5, MiniMax H3 Max Lip Sync) e vídeo→vídeo (Sync 3, Sync Lipsync 2 Pro, Veed Lipsync). Fonte: elevenlabs.io/docs/overview/capabilities/image-video.
- API: `POST /v1/flows/video` com `model_id` `creatify-aurora` (único de lip-sync listado no endpoint): exige UMA `image` (JPEG/PNG/WebP/HEIC) e UM `audio` (MP3/WAV) que dirige a boca; resolução 480p ou 720p; resposta `id` + status pendente (consultar depois). Fonte: elevenlabs.io/docs/api-reference/flows/video/create. A página de avatares diz que a API de avatares "não está disponível no lançamento". Fonte: elevenlabs.io/docs/overview/capabilities/image-video/avatars.
- Exigências: plano Pro ou superior para a API (senão erro 402), chave com permissão de Image & Video/Flows; modelos ByteDance ficam bloqueados por padrão (Seedance e talvez OmniHuman) até liberação; OmniHuman 1.5 e outros têm restrição nos EUA. Fonte: elevenlabs.io/docs/eleven-api/guides/cookbooks/image-and-video.
- Custo: depende de modelo/resolução/duração, cobrado em créditos; a tabela de referência (Enterprise) lista Creatify Aurora 480p US$ 0,07/s e 720p US$ 0,14/s, OmniHuman 1.5 US$ 0,16/s, Veed Fabric 480p US$ 0,10/s e 720p US$ 0,20/s, HeyGen Avatar 4 US$ 0,10/s. Fonte: elevenlabs.io/scale-tier. Para 36,3 s: Aurora 480p ≈ US$ 2,5; 720p ≈ US$ 5,1 (ESTIMATIVA com a tabela Enterprise; o app mostra o custo em créditos antes de enviar e falha não é cobrada; o preço em créditos do plano do CEO precisa ser conferido).
- Duração máxima do áudio no Aurora: NÃO encontrei na documentação (a Creatify direta cobra 1 crédito/s e não informa limite); 36 s é provavelmente aceito, mas é incerto, e pode-se testar com 6–8 s primeiro.
- O exemplo foi gerado assim? Compatível, mas não confirmável pelo vídeo. Risco: modelos de lip-sync por foto costumam suavizar/alterar o estilo de LINHA (a ilustração pode virar pele "fotográfica" ou perder o traço); só testando.
**O CEO precisaria autorizar:** (a) gasto de créditos (teste de ~6 s antes; completo ≈ US$ 2,5–5 conforme a tabela), (b) plano Pro+ e a permissão Image & Video/Flows na chave, (c) usar o retrato desenhado do Eduardo como entrada (uso de imagem/semelhança, conferir se o desenho tem direitos). Eu não chamei nenhuma API.

---
# Versão SEM rosto (13/11/2026)
Arquivos: `boston-expansao-eua-sem-rosto.mp4` (57 MB) e `boston-expansao-eua-sem-rosto-leve.mp4` (6,5 MB). Mesmo Reel (cenas, textos, legenda, sons, transições, áudio idêntico a -14,1 LUFS), rosto desenhado em nenhum momento. Script: `_fonte/render_v5_flag_sem_rosto.py` (flag `--sem-rosto`, também `SEMROSTO=1`; reutilizável).
Layout: cartões de imagem real maiores (900×800, antes 900×590) e mais baixos (centro y 1010, de y 610 a 1410); diagramas descem 150 px para o centro do espaço livre e crescem 20–30% (calendário, pílulas, checklist, pilares); na abertura a caixa tracejada "Brasil" e a pílula ficam bem maiores (860×520); o fecho com rosto (S8) foi removido e o cartão da rua segue até o fim, com a caixa tracejada se dissolvendo em "fronteiras". Legenda mantida em y≈1500; textos importantes em y 230–1530.
Conferência: 18 quadros (`_fonte/conferencia-sem-rosto-18-quadros.png`), incluindo transições; vs v3/v4: mesmas cenas, sem rosto, sem buraco no rodapé, nada fora da zona segura. Limite: o cartão de rua (S7b) tem a caixa tracejada perto da legenda (≈30 px de folga); conferência por quadros, não em tela cheia.

---
# v6 — rosto gerado por IA (HeyGen Avatar 4 via ElevenLabs) (13/11/2026)
Arquivos: `boston-expansao-eua-v6.mp4` (56 MB) e `boston-expansao-eua-v6-leve.mp4` (6,7 MB). v1–v5 e sem-rosto mantidas. Áudio, trilha, sons e mix idênticos às versões anteriores (-14,1 LUFS); o áudio do clipe só serviu para alinhar.
**Fonte:** `_fonte/heygen/rosto-heygen-avatar4.mp4` (1080×1080, 25 fps, 36,32 s, fundo branco). **Custo já gasto pelo CEO: 22.420 créditos** (não gastei nada nesta etapa).
**Parâmetros:** alinhamento: correlação cruzada do áudio do clipe × voz original = deslocamento 0 ms (clipe 36,284 s = voz 36,285 s); conferi também o movimento da boca × envelope do áudio: pico a -40 ms (1 quadro, é a antecipação natural da articulação), então sem correção. Fundo branco: mistura "multiply" por alfa de tinta (alfa = (253 − luminância)/253, abaixo de 2% = 0), sobre o fundo off-white com grade: linhas finas e barba pontilhada preservadas, sem halo (ampliação 5× em `_fonte/rosto_v6/zoom_barba_v6_5x.png` e `zoom_olhos_v6_5x.png`). 25→30 fps: `fps=30` (repete 1 quadro a cada 5, regular; sem interpolação para não borrar as linhas) e congelamento do último quadro depois de 36,3 s. Recorte da cabeça 704×960 (x188 y112), redimensionado por Lanczos conforme a cena: tamanhos iguais à v3 (grande 2,5× no início, pequeno nas cenas com imagem real, médio 1,6× nas gráficas, grande 2,2× no fecho), transições de 0,45 s começando 0,1 s antes do corte. Resto igual à v3/v5.
**Conferência:** 17 quadros ao longo do vídeo (`conferencia-v6-17-quadros.png`), comparação lado a lado exemplo × v5 × v6 (`comparacao_exemplo_v5_v6.png`: v6 tem o traço fino, a barba pontilhada e o movimento de cabeça/mandíbula do exemplo, sem os saltos de pose da v5), tiras de sincronia para brasileira, Brasil, novembro, primeira, Estados e Boston (`sincronia-palavras-1/2.png`): a boca se mexe com a fala (abre nas vogais, "o" arredondado em novembro, fecha entre palavras). **Ressalva honesta:** nos b/p/m o rosto da IA nem sempre fecha por completo a 30 fps (em "Brasil" o B fecha parcialmente, ~1–2 quadros); a sincronia é a da IA (pelo áudio), não a do meu alinhamento por letra. Não há halos nem cortes no rosto nas ampliações conferidas.
**Limites:** 1 quadro em 5 repetido pelo 25→30 fps (leve cadência, imperceptível na prática, não conferi em tela cheia); o fundo branco do clipe tem pequena variação (253–255) tratada pelo limiar; custo dos créditos é do CEO e não pode ser refeito sem novo gasto.

---
# Sem rosto com a voz do Wilton (13/11/2026)
Arquivos: `boston-expansao-eua-sem-rosto-wilton.mp4` (58 MB) e `boston-expansao-eua-sem-rosto-wilton-leve.mp4` (6,6 MB); voz copiada em `_fonte/wilton/wilton.mp3`. Todas as versões anteriores mantidas.
**O que mudou na voz:** o TEXTO é o mesmo (as 96 palavras idênticas, conferido por transcrição local com tempo por palavra; a chave do ElevenLabs não foi usada). Mudou o ritmo e a duração: 36,6 s (antes 36,28 s), pausas um pouco diferentes (ex.: "Brasil?" termina em 3,44 s e "A Cheirin" começa em 4,00 s; "país." em 22,94 e "representa" em 23,57); voz mais forte (−19 LUFS contra −22,6 LUFS antes).
**Ajustes:** nenhuma cena nova; todas as cenas, textos, imagens e gráficos iguais à versão sem rosto anterior. Reajuste dos tempos: as entradas já seguem as palavras; os cortes de cena e os tempos fixos passam por um mapa linear palavra-a-palavra (antiga voz → nova voz); a legenda usa os tempos novos; efeitos sonoros recalculados nas novas palavras; vídeo com 37,42 s (voz + 0,8 s de fecho, antes 37,1). Mix refeito: voz −14,0 LUFS, trilha ~22,5 dB abaixo, mesmos sons sutis, nada cômico, pico −1 dBFS. O script de render agora aceita `WORDS_PATH`, `TOTAL`, `SFX_OUT` e `VOZ` (reutilizável para outras vozes).
**Conferência:** 18 quadros (`_fonte/wilton/conferencia-sem-rosto-wilton-18-quadros.png`), sem cena preta (0 detecções), fundo off-white em todos, textos dentro da zona segura, legenda em y≈1500. Sincronia legenda×voz: o início das palavras que seguem pausa coincide com a subida de energia do áudio em 6 pontos: "A" 4,00 s, "No" 12,32, "E" 19,42, "representa" 23,57, "Porque," 30,12, "agora" 7,78 (diferença ≤ 1 quadro). **Limites:** conferência por quadros e curva de energia, não vi rodando em tela cheia; tempos por palavra do Whisper local (erro típico ≤ 0,1 s).
