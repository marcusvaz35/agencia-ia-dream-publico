# Representar dados, números e conceitos — estilo editorial (papel + bordô)

Base da Agência para mostrar **dado, número, comparação, etapa ou conceito** dentro de um vídeo (Reels, anúncio, explicativo). Origem: referência enviada pelo CEO em 20/11/2026 (`conhecimento/referencias-dados/ref-dados-editorial-01.mp4`, 18,6 s, 720x1280, 30 fps, narração em português com palavras na tela em inglês). Analisada quadro a quadro (4 quadros/s + tiras a 15 quadros/s nas transições) e com o som medido no Earshot. Quadros de exemplo em `conhecimento/referencias-dados/frames/` (`ref01_tSS.ss.png`, o número é o segundo do vídeo).

Responsáveis: `editor-de-video` (e `editor-viral-podcast` / `editor-de-palestras` quando a fala citar número). Primeiro uso: anúncios Cheirin Bão IMG_3281 (20/11/2026).

**Regra de ouro:** só entra número, nome, prazo ou comparação que a pessoa DISSE no vídeo (ou que está numa fonte que o CEO deu). O estilo dá peso ao dado; por isso um dado inventado fica ainda mais grave. Meta/plano dito como "queremos" vira "meta", nunca "resultado".

---

## 1. O que é o estilo (em uma frase)
Uma folha de papel off-white com riscos de desenho técnico, onde a palavra-chave aparece GRANDE em letra condensada bordô, acompanhada de um objeto real fotografado (recortado, com sombra macia) que é a metáfora da ideia, e de uma marca de caneta vermelha que circula ou risca a palavra — tudo entrando no tempo exato da fala.

## 2. Paleta medida (pixels dos 14 quadros)
| Papel | Cor | Onde |
|---|---|---|
| Fundo (papel) | `#F0F0F0` (240,240,240), neutro, sem amarelar | 79% da imagem |
| Bordô (palavra-chave) | `#7E0102` (126,1,2) | OVEREDITING, USELESS, STRUCTURE, SCRIPT |
| Vermelho médio (marcador, borda) | `#AC453D` (172,69,61) | círculo do "Weak", cantoneiras |
| Brilho do risco | `#E68065` (230,128,101) | linha que corta INVISIBLE (glow) |
| Preto texto | `#181113` (24,17,19) | sans e "#" |
| Cinzas (objetos, linhas) | `#5D595C` · `#7B777A` · `#949091` | tijolos, coluna, desenho técnico |

Proporção de uso: ~80% papel, ~12% cinzas/objetos, ~5% preto, ~3% bordô/vermelho. O vermelho é raro: por isso chama o olho. Nunca mais de UMA palavra bordô por cena.

## 3. Tipografia (equivalentes livres, licença OFL)
| Papel na cena | Na referência | Equivalente livre | Uso |
|---|---|---|---|
| Palavra-chave / número | condensada extra-pesada, caixa alta, entreletra apertada | **Anton** (`~/.claude/skills/editor-video/assets/fonts/anton/Anton-Regular.ttf`) | 1 palavra, 110–220 px em 1080 de largura, bordô |
| Frase de apoio | serifada itálica fina ("if your script is", "Solves it", "framework") | **Playfair Display Italic** (400–500) | 40–70 px, preto/cinza escuro, com traço fino embaixo |
| Texto corrido curto | sans grotesca preta, peso 500–700 ("Your content is", "Want my", "Problem") | **Inter** (incluída no HyperFrames) | 34–90 px |
| "Verbete de dicionário" | sans 9–11 px a 720 de largura, bloco justificado com título em negrito + travessão ("Structure –") | **Inter** 18–22 px em 1080 | bloco de 6–10 linhas, 300–360 px de largura |
| Pílula/etiqueta | sans branca sobre retângulo preto ("It's a", "hides") | Inter 600 | etiqueta que pisca 2–3 vezes ao entrar |

Mistura que dá o "editorial": numa mesma cena, 1 condensada + 1 serifada itálica + 1 sans pequena. Hierarquia por TAMANHO e COR, não por efeito.

## 4. Tipos de cena (o que a referência tem) e para que dado servem
| # | Cena da referência (tempo) | Como é | Use para |
|---|---|---|---|
| 1 | **Palavra riscada com brilho** (0,0–2,3 s: INVISIBLE) | condensada preta gigante, uma linha vermelha com glow atravessa no meio; "#" pretos grandes com glitch RGB | negar/derrubar uma ideia ("não é X") |
| 2 | **Objeto que lê a palavra** (0,0–1,6 s: óculos sobre "content") | objeto real por cima do texto, a lente aumenta/distorce a letra | "olha isso", detalhe, curiosidade |
| 3 | **Verbete de dicionário** (2,3–4,1 s e 5–6,5 s: "Video Editing –", "Structure –") | bloco pequeno de texto justificado com título em negrito, ao lado da palavra grande | definir um termo (franquia, margem, unidade) — texto VERDADEIRO e genérico |
| 4 | **Etiqueta que pisca** (4,1–5 s: "It's a") | retângulo preto vazio aparece, pisca, aí surge o texto branco | virada ("na verdade é…") |
| 5 | **Objeto que quebra** (5–6,5 s: coluna grega que desmorona) | objeto clássico; o topo se parte quando a palavra entra | "problema de base/estrutura", algo que cai |
| 6 | **Bloco de notas com tachinha + caneta** (6,5–9,2 s: "if your script is Weak") | papel pautado com picote, tachinha vermelha, caneta na diagonal; a palavra é CIRCULADA à mão em vermelho | meta, lista, plano, "anota isso" |
| 7 | **Palavra-sentença** (8,3–9,2 s: USELESS) | a conclusão entra embaixo, enorme, bordô, com grave forte | o veredito / o número final |
| 8 | **Parede que esconde + lupa que revela** (10,1–12,8 s: OVEREDITING / "hides the Problem") | tijolos cinza caem um a um formando uma faixa; a lupa entra e mostra a frase dentro da lente, com cantoneiras vermelhas | "o que ninguém vê", revelar dado escondido |
| 9 | **Chave + cantoneiras** (12,8–14,8 s: STRUCTURE / "Solves it") | palavra bordô dentro de cantoneiras (marcas de corte) com sombra, chave antiga girando, "+" vermelho | a solução, o "como" |
| 10 | **Busca / CTA** (14,8–18,6 s: "Want my SCRIPT framework" + pílula "structure") | objeto (documento) dentro de órbitas tracejadas; pílula branca em relevo (neumórfica) onde a palavra é digitada letra a letra | chamada para ação, palavra para comentar, busca |

Elementos de fundo em quase todas: desenho técnico cinza-claro (planta, cotas, "X1 X2", miras "+"), cacos de papel, sombras suaves de objeto (desfoque grande, ~20% de opacidade, deslocada para baixo-direita).

## 5. Como o NÚMERO/DADO entra (receita da Agência a partir da referência)
1. **Número = palavra-chave da cena.** Anton bordô, o maior elemento da tela (180–260 px). Sinal e unidade separados: "+300" grande, "cidades" em serifada itálica ao lado/abaixo.
2. **Entra na sílaba do número** (tempo medido na onda; pode antecipar até 0,15 s): desfoque 20→0 px + subir 30–40 px em 0,35–0,45 s, `power3.out`. Contador rápido (0→300) só se couber em ≤ 0,5 s; senão, número já pronto.
3. **A caneta vermelha marca o dado** 0,2–0,4 s depois: círculo à mão (elipse imperfeita, 2 voltas, traço 5–7 px `#AC453D`) ou sublinhado. Desenho em 0,3–0,45 s.
4. **Contexto em 1 linha** (serifada itálica): de onde vem o dado, com as palavras da fala ("presente em mais de 300 cidades", "meta: nos próximos meses").
5. **Verbete opcional** (Inter pequena): só definição genérica e verdadeira ("franquia — modelo em que…"). Nunca número que não foi dito.
6. **Comparação/rota** (A → B): duas palavras em pesos diferentes com uma seta fina preta; a que "vence" em bordô, a outra em preto ou riscada.
7. **Meta x resultado:** se a pessoa disse "queremos/vamos", escrever "META" ou "o plano" — nunca apresentar como conquistado.

## 6. Movimento e tempo (medidos)
- **7 cenas em 18,6 s** → uma troca de cena a cada **2,65 s** em média (mín. 0,9 s, máx. 3,7 s). Dentro da cena, uma palavra nova a cada **0,4–0,8 s**, sempre no tempo da narração.
- **12 cortes/transições**; 67% caem a até 1 quadro de um som e 100% a até 100 ms (Earshot). Ou seja: **cada troca tem um som**.
- Entradas: palavras grandes com desfoque→nítido + leve escala (1,08→1,0); objetos deslizam com motion blur e param com pequeno assentamento; tijolos caem em sequência (40–60 ms entre um e outro); a chave gira em perspectiva (parece 3D, é 2,5D).
- Câmera: deslizamento lateral lento do "papel" inteiro (paralaxe entre texto, objeto e desenho técnico).
- **Transições:** (a) desfoque + dissolve curto (4,1 s: ~0,3 s); (b) zoom com desfoque + entrada em chicote pela direita com motion blur (12,8 s: ~0,2 s); (c) glitch RGB curto no "#" e na etiqueta (2–3 quadros). Nada de transição "de programa" (cubo, página virando, estrela).

## 7. Som (medido com Earshot, `mcp__earshot__timeline`)
- Trilha: batida hip-hop/trap com *vocal chops*, ~109 BPM, "confiante e tranquila". −14,1 LUFS integrado, LRA 4,7 LU. (Pico real +0,8 dBTP: estoura — NÃO copiar; nosso alvo é ≤ −1 dBTP.)
- Narração por cima, sempre inteligível; a trilha baixa quando a voz fala.
- Efeitos casados com o quadro: **pop** quando a primeira palavra aparece (0,13 s), **grave/sub drop** nas palavras-veredito (INVISIBLE 1,31 s; USELESS 8,28 s, +20 dB sobre a base), **cliques/tecla** nas etiquetas e na digitação da pílula (4,06 s, 6,45 s, 14,81 s), **whoosh** na transição chicote (10,15 s), **brilho agudo** curto no CTA (15,26 s).
- Na Agência: efeitos da pasta do CEO (`/Volumes/HD 1TB/efeitos sonoros pro claud/`) ou Real SFX/Earshot (`conhecimento/efeitos-sonoros.md`), 5–12 dB abaixo da voz, **nunca em palestra**.

## 8. Como aplicar em vídeo com pessoa falando (anúncio/Reels)
- A pessoa é a protagonista: a cena de dados é **curta (1,2–2,5 s)**, no máximo **1 cena de tela cheia a cada 12–15 s**; a voz continua por baixo e a legenda some enquanto o cartão escreve a fala.
- Entre as telas cheias, versão "folha acima da cabeça": um recorte de papel com a palavra/número entra por cima do vídeo SEM cobrir olhos e boca.
- Zona segura de anúncio Reels/Stories (Meta): texto e objetos importantes entre ~14% do topo e ~35% da base (em 1080x1920: y 270–1250) e a ~6% das laterais (x 65–1015). Fonte: Meta Ads Guide, vídeo para Reels do Instagram ("Deixe pelo menos 14% da parte superior, 35% da parte inferior e 6% de cada lado do seu ativo sem texto, logotipos ou outros elementos criativos importantes"), https://www.facebook.com/business/ads-guide/update/video/instagram-reels (conferido em 20/11/2026). Em post orgânico, a zona do EDIT IA PRO (y 230–1530, x 140–940). Na prática, palavra grande com no máximo 730 px de largura: o leitor do portão soma a borda do traço e reprova a 800 px.
- Transição para o cartão: flash suave de papel (0,1 s) ou desfoque; volta para a pessoa com corte seco.

## 9. O que NÃO fazer
- Número, ranking, "o maior", porcentagem ou prazo que não foi dito (ou sem fonte). Em anúncio, nada de faturamento, margem, lucro ou "retorno garantido" (Políticas de Publicidade da Meta).
- Mais de uma palavra bordô por cena; vermelho como fundo; papel amarelado ou com textura forte (o papel é liso e frio).
- Objetos de banco de imagem com fundo sujo, sem sombra ou "flutuando" sem contato; ícone vetorial genérico no lugar de objeto real (o estilo é fotográfico).
- Texto pequeno demais para o celular: o verbete é decoração; o dado precisa ler em 1 s.
- Cena longa (> 3 s) ou parada; animação sem som; som sem animação.
- Copiar a referência: os textos, o "Comente STRUCTURE", a música e os objetos dela são de terceiros. Copiamos estrutura, paleta e ritmo.
- Pico acima de −1 dBTP (a referência passa de 0).

## 10. Kit pronto
- Fontes: Anton, Playfair Display Italic, Inter (OFL).
- Objetos livres já baixados (CC0/domínio público, licenças em `credits.json`): xícara e café (`entregas/clientes/eduardo-schroeder/videos/2026-11-20/anuncio-cheirin-bao-img3281/apoio/obj/assets/`). Buscar mais com `helpers/fetch_images.py` do EDIT IA PRO (padrão: só CC0/PD, bom para anúncio pago).
- Cena HyperFrames de exemplo (papel + número + marcador + verbete + pílula): `entregas/clientes/eduardo-schroeder/videos/2026-11-20/anuncio-cheirin-bao-img3281/montagem/` (`montar.py`: `cartao_numero`, `cartao_cafe`, `cartao_meta`, `faixa`, `cartao_cta`).
- Lições técnicas do primeiro uso: (1) o círculo de caneta é um `<path>` em pixels reais com `pathLength="100"` e `stroke-dashoffset` 100→0; com `vector-effect: non-scaling-stroke` ou `preserveAspectRatio="none"` o traço vira tracejado e aparece antes da hora; (2) objeto de foto com fundo branco: recortar para PNG com transparência (o `mix-blend-mode: multiply` não funciona dentro de camada animada); (3) faixa/cartão não pode ficar vazio esperando a palavra: a frase grande entra com a faixa; (4) `hyperframes snapshot` com `--describe false` (sem isso ele manda os quadros para o Gemini quando há chave no ambiente).
