---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [carrossel, instagram, web-designer, eduardo]
criado: 2026-11-12
resumo: Carrossel do Eduardo — 6 slides 4:5 (1080x1350) com textos do CEO EXATOS, estilo copiado de post de referência (análise só leitura), foto real do produto, pelo web-designer
---
# Carrossel do Eduardo

- Pedido do CEO (12/11/2026): carrossel com os textos que ele manda, "igual" a um post de referência do Instagram, com fotos reais enviadas por ele. Executor: `web-designer`.
- Regras: texto do CEO sem alterar palavras; 1080x1350 (4:5); texto grande dentro da zona segura; marca de terceiros só como texto; analisar a referência em modo SOMENTE LEITURA (sem curtir/seguir/comentar/salvar); template com marcador de foto até chegarem as fotos; nada vai ao ar sem OK.
- Primeiro: expansão da Cheirin Bão (capa com máquina, quebra de expectativa, novidade, oportunidade, visão comercial, fechamento) em `entregas/clientes/eduardo-schroeder/carrossel/2026-11-12-expansao-cheirin-bao/`.

Projetos: [[Agencia IA Dream]]

- Resultado 12/11: template HTML/CSS + 6 prévias PNG 1080x1350 em `.../2026-11-12-expansao-cheirin-bao/` (`template/carrossel.html`, `template/fotos.js` para trocar fotos, `render.sh previa|final`, `referencia/ANALISE.md`). Referência analisada (post da V4 Company, 9 slides): capa com foto cheia + palavra gigante condensada + pílula; miolo com título bold, texto menor, imagem arredondada, fundos alternados; fechamento com letra condensada e destaque amarelo; assinatura pequena no topo. Aplicado com fontes Anton + IBM Plex Sans, paleta café/âmbar (SUPOSIÇÃO — sem manual da marca). Pendentes: fotos da máquina do CEO e cores/logo oficiais.

- 12/11 (noite): CEO reenviou prints da referência V4 ("essa é a que eu quero") e 6 fotos reais da máquina (Downloads → `.../fotos/`: mão+copo, dois homens, máquina inteira nos tijolos, vapor no copo, homem de costas, tela do menu). Pedi ao designer: layout mais fiel (palavra gigante + pílula com glow, imagem que sangra na borda, caixas coloridas, barra de chamada "Veja a … →" com textos curtos a aprovar, fechamento com palavra amarela e "Comente aqui ↓" opcional, 2 temas: café/âmbar e vermelho/branco/preto). Regra aprendida: pessoas em foto de terceiros — confirmar quem aparece antes de publicar. Fotos do chat do CEO não ficam em arquivo; procurar em ~/Downloads (WhatsApp Image…).

- Versão 2 (12/11, 20:50): carrossel refeito no layout da referência V4 com as 6 fotos reais; prévias PNG dos 2 temas (café/âmbar e vermelho/branco/preto) em `.../previa/cafe|vermelho/` e montagens `previa/montagem-*.png`; tema trocado em `template/config.js` (`tema`); `./render.sh final` gera os PNGs finais. Capa = máquina inteira nos tijolos; fechamento com palavra amarela + "Comente aqui ↓". Elementos ADICIONADOS fora do texto do CEO (aprovar): barras "Veja a novidade/oportunidade/visão comercial/fechamento", "Comente aqui", assinatura @ no topo. Alerta: fotos 4 e 5 mostram máquina com marca JETTINO (modelo diferente da capa). Pendências do CEO: escolher tema, aprovar textos extras, dizer quem aparece nas fotos 2 e 5. Aprendido: no layout o designer só conferiu parte do tema vermelho — conferir todos os slides antes de entregar.

- Final 12/11 (~21h): CEO delegou ("faça do jeito que achar melhor visualmente, bonito e chamativo"). Decidi: tema VERMELHO padrão (mais chamativo/igual à referência), manter barras "Veja a…", "Comente aqui" e assinatura; tirar foto de máquina que não é da marca (foto5) e a dos dois homens (pessoas não identificadas). PNGs finais em `.../final/vermelho/slide-01..06.png` (1080x1350), conferidos; café em `previa/cafe/`. Regra: só usar nos carrosséis fotos da máquina/marca do cliente; conferir marcas de terceiros (JETTINO apareceu no slide 5). Falta: CEO decidir se agenda/posta (dia e hora).

- Ajustes 12/11 (noite): (1) capa — o CEO pediu que "A PRÓXIMA GRANDE EXPANSÃO DA CHEIRIN BÃO" seja o destaque: agora vai em letra condensada gigante (EXPANSÃO maior), "NÃO VAI ACONTECER" menor e pílula "SÓ EM LOJAS."; a foto da capa sobe (`dy` em `template/fotos.js`) para os logos da máquina não ficarem cobertos. (2) O CEO mandou tirar a assinatura @schroedereduardo para poder postar em OUTROS perfis: oculta via CSS `.assinatura{display:none}` em `template/carrossel.html` (remover para voltar). Preferência: carrosséis saem SEM @ do perfil por padrão. Edição no macOS: `sed -i` exige `''`; usar python para editar. Final em `final/vermelho/`.

- Agendamento: OK do CEO (12/11 21h) para 13/11 10:00 com legenda própria (`legenda.txt` na pasta do carrossel); 6 PNGs de `final/vermelho/` em ordem, recorte Original, botão Programar. Para agendar carrossel, o executor é o `social-media`.

- **01/12/2026, Natal/BYD (3 slides):** "referências de slide que já te mandei" = post da V4 (12/11), tema vermelho. Modelo enxuto em `entregas/clientes/eduardo-schroeder/carrossel/2026-12-01-natal-byd-cheirin-bao/` (`template/carrossel.html`, `fundo.py`, `render.sh`). Capa: linha pequena + palavra gigante Anton + pílula com seta; a seta é ícone, sem inventar chamada. Foto 4 (vapor) mostra JETTINO: não usar; a foto 1 com brilho 1,35 serve.
- **Foto de produto de terceiro (carro):** Wikimedia Commons pela API, filtrar por CC0 (CC BY-SA obriga atribuição e mesma licença). Recorte: `recorta.swift` (Vision, foreground instance) + GrabCut na borda. Conferir se partes finas (espelho) sumiram no recorte.
- Post de sorteio: lembrar do número do certificado de autorização, regulamento e período na legenda.
