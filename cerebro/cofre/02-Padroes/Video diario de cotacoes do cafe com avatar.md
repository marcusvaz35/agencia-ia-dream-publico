---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, video, avatar, heygen, cotacoes, cafe, tela-dividida]
criado: 2026-12-02
atualizado: 2026-12-02
resumo: Vídeo diário do cliente Caio, "Abertura do Mercado": quadro de cotações do dia em cima e avatar HeyGen falando embaixo, com roteiro pelo PAE e números só da leitura do dia com fonte e horário
---
# Vídeo diário de cotações do café com avatar

- **Cliente:** Caio (`clientes/caio-cafe/`). Pedido do CEO de 02/12/2026.
- **Formato:**
  - em cima, o quadro de 5 ativos (arábica NY, robusta Londres, soja Chicago, milho Chicago e dólar; o milho ZC1! entrou no lugar do mini soja B3 SJC1! em 02/12/2026), com valor, unidade, variação do dia e fonte com horário;
  - embaixo, o avatar falando;
  - título "Abertura do Mercado", legenda uma palavra por vez e o CTA fixo dele;
  - 30 a 40 s.
- **Roteiro:** Ficha PAE e 3 ganchos. O gancho vem do movimento do dia (contraste dia contra mês, número específico, chamada do público), e o "meus amigos" vem depois do gancho.
- **Dados:**
  - página pública do TradingView, com 10 min de atraso, lida uma vez por dia no ritmo de uma pessoa;
  - o preço está no elemento `.js-symbol-last`, depois que a página carrega;
  - não montar robô para raspar o site sem conferir os termos.
- **Travas:** nada de "compre", "venda" ou "segura", nem promessa de alta ou baixa. É conteúdo informativo, sem número fora da leitura do dia.
- **Modelo e exemplo:** `entregas/clientes/caio-cafe/2026-12-02-formato-abertura-do-mercado.md`.

Projetos: [[Agencia IA Dream]]

## Montagem que passou no portão (02/12/2026)
- **Script:** `agencia-caio-cafe/2026-12-02-avatar-abertura/montar.py`. Recebe o vídeo do HeyGen e as capturas do site.
- **Respiros:** o HeyGen deixa pausas de 0,25 a 0,4 s nas vírgulas. Cortar com `silencedetect` a −30 dB (a −35 dB sobra pausa), deixando 0,06 s de cada lado. Para achar as trocas, transcrever de novo palavra a palavra, porque as frases do Whisper se juntam.
- **Imagens reais do site:**
  - usar só o traço do gráfico (sem os eixos de preço e de hora, sem a marca d'água e sem o rótulo "Fechamento anterior", que o portão lê como texto na borda);
  - logo e nome recortados da página, e a fonte escrita na zona segura;
  - o preço AO VIVO do cabeçalho fica de fora quando a fala usa outra leitura; o número na tela é o falado, com o horário.
- **Conferência da fala:** contar as palavras da transcrição palavra a palavra antes e depois do corte. O Whisper de frase às vezes pula trechos e assusta à toa.
- **Gráfico até a hora da leitura:** a captura do site fica mais nova que a fala. Cortar o gráfico na marca da hora lida (ex.: 12:00), senão a linha mostra outra direção (o dólar subindo quando a fala diz "em queda").
- **Texto da variação curto:** "+45 dólares (+1,54%) · quase nos 3 mil" passou de x 940. Deixar o complemento na fala.
- **Reaproveitar:** copiar `montar.py` para a pasta do dia e trocar só os painéis (valores, notas, `dir_`), as palavras de troca em `ini()` e o texto do gancho.
- **Segundo vídeo no mesmo dia:** não repetir a história da manhã. Em 02/12 à tarde o ângulo foi o arábica subindo no dia mas ainda quase 8% abaixo no último mês, com a frase dele "a gente queria trabalhar acima dos 3 dólares, não estamos lá". Roteiro: `entregas/clientes/caio-cafe/2026-12-02-roteiro-mercado-tarde-com-milho.md`.
- **Soja e milho:** a cotação vem em oitavos de centavo (463'6 = 463 e 6/8); na fala, o número inteiro.
- **Gráfico sem cortar as mínimas (02/12/2026, tarde):** o corte em y 672 achata as mínimas do dia. Melhor cortar em y 705 e tapar a marca e o rótulo "Fechamento anterior" no próprio pixel:
  - **marca (x 34–188, y 674–702):** trocar só o pixel que não é mistura do fundo com a cor da linha (verde 8,153,129 ou vermelho 242,54,69). O fundo é o pixel mais claro ao lado; a mediana pega a linha e pinta a faixa toda;
  - **rótulo:** a linha inteira recebe a cor do lado.
  - O crédito "Gráfico: TradingView" fica escrito no painel. A marca é desenhada no canvas e não se esconde pelo DOM.
- **Painel do mês:** quando o texto fala do mês, entra um painel com o gráfico de 1 mês e a variação em vermelho (ex.: −7,91% em 1 mês). Cumpre o gancho "subiu hoje, mas…".
- **Captura em tamanho cheio:** tirar o print sem `scale`, porque `scale 0.5` salva em 767x392 e os recortes (logo e nome) são medidos em 1534x784.
- **Transcrição de número:** o Whisper pode trocar "setenta" por "sessenta". O HeyGen lê o texto ao pé da letra; conferir no espectrograma e corrigir a legenda pelo texto enviado.
- **Outro visual do avatar com a mesma fala:** reusar o `montar.py` e as capturas e trocar só o recorte da metade de baixo (`CROP_Y`) e o centro do rosto (`CX`, `CY`). Para medir, tirar quadros com uma grade de 100 px (`drawgrid`). O visual da cafeteria é mais perto: cabelo em 180, queixo em ~1200, `CROP_Y` 260.
