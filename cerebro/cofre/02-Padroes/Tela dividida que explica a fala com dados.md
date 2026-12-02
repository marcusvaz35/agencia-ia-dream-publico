---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao, tela-dividida, dados, entrevista, eduardo, full-hd]
criado: 2026-11-24
atualizado: 2026-11-24
resumo: Vídeo falado com números (ex.: quanto lucra um dono de McDonald's) em tela dividida; em cima cada frase vira imagem (entrevista real, cartão, quadro de despesas que acende), embaixo a pessoa em recorte fixo
---
# Tela dividida que explica a fala com dados

- 1º uso: 24/11/2026, vídeo do Eduardo "Quanto ganha um dono de McDonald's" (1:33, Full HD a 25 fps). O CEO pediu a tela dividida exemplificando tudo, com a entrevista do CEO do McDonald's como referência.
- **Embaixo:** a pessoa, em recorte fixo da gravação original, sem reduzir a resolução, sem zoom e sem movimento. A legenda fica na divisa.
- **Em cima:** cada frase ganha a sua imagem.
  - Gancho: "R$ ???" com a caneta circulando.
  - Entrevista real: sem som enquanto a pessoa cita; com som e em tela cheia quando o entrevistado fala. O rótulo troca de "???" pelo valor na hora em que o número é falado.
  - Cartão de conversão, colunas de comparação e cartão de lacuna ("a pergunta que ninguém fez").
  - Quadro de despesas no estilo editorial: cada linha acende quando é falada, a caneta marca a última linha e o lucro entra com um grave curto.
  - Fecho: resumo em barras e a chamada.
- **Honestidade:** rótulo "custo para abrir" quando o original confundia custo com ganho, selo "SIMULAÇÃO · estimativa" em número de terceiro e crédito da entrevista na legenda.
- **Tempo:** um agente fazendo do zero levou ~57 min. Para repetir em massa, o caminho é um molde, como em [[Molde de anuncio para edicao em massa]].
- Ver [[Texto de outro criador pode trazer numero trocado]], [[Exportar video em Full HD sem perder qualidade]] e [[Agencia IA Dream]].
- 2º uso (24/11/2026): "Pare de defender o seu preço", que não tem números. Em cima entraram balões de conversa com as falas exatas, crachás que trocam de lugar, uma lista que acende na palavra, um cronômetro de silêncio e palavras-chave com a caneta. O formato serve para qualquer fala de método ou negociação, não só para dados. Ver [[Imagem atras da pessoa tem que mostrar o que ela fala]].
- **3º uso (24/11/2026):** "O segredo dos 85%", no ritmo da referência "o mil e deus", um corte do Edu em podcast.
  - Montagem: gancho frio com a frase forte do fim, tela cheia aproximada alternando com tela dividida, o Edu em cima e o exemplo no papel embaixo.
  - Legenda: Helvetica branca em que a palavra acende quando é falada.
  - Letreiro estilizado: 1 ou 2 por vídeo, com o número em branco itálico e uma palavra em azul pincel.
  - O número que a pessoa diz como "pesquisa atribuída" aparece sempre com essa ressalva.
  - Script: `entregas/clientes/eduardo-schroeder/videos/2026-11-24-segredo-dos-85/_CLAUDE/montar.py`.

- 4º uso (26/11/2026): "Como falar com o RH e ser levada a sério", com outra pessoa, que não é o Eduardo (mulher num estúdio). O CEO pediu o formato do McDonald's **sem efeitos sonoros**, então o grave curto também sai. O formato vira padrão para falas de outras pessoas e outros nichos (carreira e trabalho).
- Resultado do 4º uso (Jéssika, RH): adaptar o script do "Pare de defender o seu preço" (`_CLAUDE/montar.py`) e renderizar em pedaços levou cerca de 34 min, contra 57 do zero. Em cima entram:
  - um diagrama no gancho (o escudo do RH vai para a frente da empresa);
  - balões cinza "em vez de dizer", riscados;
  - balões bordô "você diz", com a frase exata palavra por palavra;
  - numeração 1-2-3-4 das trocas;
  - etiquetas que acendem na palavra;
  - a pasta que cai na gaveta.
