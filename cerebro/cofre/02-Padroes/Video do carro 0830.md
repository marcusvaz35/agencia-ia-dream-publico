---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, video, instagram, eduardo]
criado: 2026-11-11
atualizado: 2026-11-24
resumo: Vídeo do Eduardo no carro: gancho de fala, headline em caixa branca, legenda 1 palavra, sem respiros nem muletas
---
# Video do carro 0830

Referência: `clientes/eduardo-schroeder/referencias/carro-0830-padrao.mp4`.
- Abre no **gancho forte de fala** (frase mais forte dele vem para o começo, sem mudar o sentido).
- **Headline**: caixa branca arredondada **centralizada na tela**, texto preto negrito **centralizado dentro da caixa** (correção do CEO 11/11/2026 — antes ficava à esquerda), até 3 linhas, altura do peito, só nos primeiros ~5 s. Vale também para [[Cortes de podcast 1200]].
- **Legenda** uma palavra por vez, branca negrito com sombra, centralizada logo acima da headline.
- Nenhum respiro ≥ 0,2 s; cortes secos. Cortar "éééé", "então", "iiii", começos falsos e frases repetidas (fica a versão certa).
- Sem trilha/animação. Ferramenta rápida: `ferramentas/carro-0830.py` (preparar → ajustar plano → renderizar).

## Atualização de 21/11/2026 (IMG_3284)
- **Sincronia:** a `ferramentas/carro-0830.py` foi corrigida porque, com muitos cortes, a imagem atrasava em relação à voz (0,3 s no fim de um vídeo de 70 s). Agora cada trecho encaixa na grade de quadros. Os carros entregues antes disso podem ter atraso menor.
- **Volume:** passou a ser feito em 2 passos (mede, ganho até −14 LUFS, limitador). Antes saía em −15,6.
- **Novas opções no plano:**
  - `onda`: corta pelo tempo da onda, não pelo do Whisper;
  - `onda_mais_db`;
  - `hl_y`, `leg_y`, `leg_y_depois` e `hl_tam`: posição e tamanho do texto.
- **Rosto baixo (selfie de perto):** o peito cai nos 35% de baixo, que o Instagram cobre. A headline sobe até a borda da zona segura (caixa termina em y ≈ 1242) e fica com 1 linha para não cobrir a boca. A legenda fica no queixo. Perguntado ao CEO se aceita.
- **Política:** o banco de ganchos recomenda evitar política com o Eduardo. Vídeo com crítica ao governo ou impostos vai com pergunta explícita ao CEO.

Projetos: [[Agencia IA Dream]]

## Atualização de 23/11/2026 (IMG_3442, vídeo de emoção)
- A `carro-0830.py` marca como "repetição" as repetições de ênfase ("faz força, faz força", "pedindo, pedindo", "você, você mesmo"). Em vídeo de emoção, ler o texto e devolver essas falas; cortar só começo falso de verdade.
- O Whisper pode trocar a ordem ou perder palavras na fala do carro. Transcrever de novo só a janela de qualquer frase que pareça quebrada antes de montar a legenda.
- Ao trazer uma frase para o gancho, não cortar colado no início de uma palavra ligada à anterior ("E por vezes"): testar o ponto de corte transcrevendo a janela e, na dúvida, manter a palavra de ligação.
- 23/11/2026: o padrão do carro é sem trilha, mas o CEO pediu música instrumental neste vídeo de emoção e aceitou o piano devocional da pasta de efeitos (trecho que cresce, a partir de 1:03; cerca de 20 dB abaixo da voz, com abaixamento leve sob a fala). Só colocar trilha no carro quando ele pedir.

## Atualização de 24/11/2026 (Casa de Bolos, 4:29)
- **Selfie com rosto baixo:** a headline foi para o alto (`hl_y` 300, no teto do carro, acima da cabeça) em 2 linhas, e a legenda ficou embaixo do queixo (`leg_y` e `leg_y_depois` 1300). Assim nada cobre a boca e tudo fica na zona segura do orgânico.
- **`onda_mais_db` não serve em vídeo longo:** com 4 dB a `carro-0830.py` quebrou ("Cannot allocate memory" no `select` do ffmpeg). Mais cortes deixam a expressão grande demais.
- **Saída:** usar o `corte_seco.py` da skill no vídeo pronto, com `--limiar -31 --pausa-min 0,24 --pausa-max 0,15`. Ele corta imagem e som juntos, então a legenda continua no lugar.
  - No limiar padrão (-40 dB) ele não corta nada, porque o ruído do carro fica em -35 a -45 dB.
  - Sobram poucas pausas de cerca de 0,3 s com barulho fraco.
- O disco interno do Mac estava 100% cheio. A pasta de trabalho `~/Movies/agencia-carro` acumula cerca de 5 GB de vídeos antigos.

## Correção do CEO de 25/11/2026: tela dividida com exemplos
- **Pedido:** "o vídeo do carro precisa ter exemplos na tela dividida como essa referência". A referência é o Download 19 (@r07qxo), outro criador contando a mesma notícia da Casa de Bolos.
- **Como ficou:**
  - Em cima vai a foto real do que ele fala: fachada e loja da Casa de Bolos, Sônia Ramos, logo da AB Mauri, Fleischmann, bolos, Ribeirão Preto, Domino's, hambúrguer, pizza e café. Cada foto com uma aproximação lenta.
  - Quando não há foto, entra um quadro editorial: papel, Anton bordô e Playfair, com listas que entram na palavra e um risco vermelho.
  - Embaixo, o Edu em recorte fixo de 1080x960.
  - Ficam como no carro: legenda de 1 palavra na divisa, caixa branca da headline na divisa nos primeiros 5 s, gancho de fala movido (não repetido), sem trilha e sem efeito.
  - Trechos de opinião ou emoção ficam em tela cheia.
- **Fotos:**
  - O CEO autorizou baixar de sites de notícia e das marcas (`og:image` das matérias: Forbes, Bloomberg Línea, Gironews, Brazil Journal) e do Wikimedia (`helpers/fetch_images.py`, CC0).
  - Ficam em `_CLAUDE/imagens/` do projeto.
- **Script:** `entregas/clientes/eduardo-schroeder/videos/2026-11-24-casa-de-bolos-carro/_CLAUDE/montar.py`, com `JANELAS` = palavra de início e de fim e os painéis por palavra.
- **Corte com ruído de carro:** limiar do silêncio em piso + 12 dB.

## Atualização de 25/11/2026 (IMG_3490, "oração não é balcão")
- **Transcrição incompleta:** o `preparar` da `carro-0830.py` achou só 53 das 136 palavras. O vídeo era HDR a 60 fps e o arquivo tinha 2 faixas de áudio.
  - Conserto: rodar `whisper-cli -ml 1 -sow` no áudio da faixa 0 e trocar o `palavras` do `plano.json` por essa lista no formato i, texto, ini, fim, cortar.
  - Conferir sempre: palavras em `texto.txt` contra a duração. Menos de 2 por segundo de fala é sinal de que faltou.
- **Gancho em fala corrida:** a frase "oração não é um balcão" vinha colada em "Só que", sem pausa. O corte pela onda levou o "Só que" junto e aparar o começo não resolveu.
  - Escolher como gancho uma frase com respiro antes, como "Quem só pede, não escuta a resposta".
  - Conferir transcrevendo de novo o vídeo pronto.
- **Palavra errada do Whisper:** "Despedido" era "deixa o pedido". Transcrever de novo a janela com o contexto como `--prompt` e corrigir com `trocar`.

