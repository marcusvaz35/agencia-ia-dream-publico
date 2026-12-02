# Briefing: "Quanto lucra um dono de McDonald's" (Eduardo, tela dividida)

Pedido do CEO em 24/11/2026: "edite esse vídeo, e o segundo vídeo coloque como referência do que o CEO do McDonald's fala, quero como tela dividida exemplificando tudo que ele fala, busque as referências de vídeo que já te mandei para criar esse vídeo". E também: "exporte o vídeo em full HD pra não perder qualidade".

Vídeo orgânico do Eduardo no Instagram (@schroedereduardo). **Não é anúncio.**

## Arquivos
- `bruto/eduardo-mcdonalds.mp4`: o Eduardo lendo o roteiro. 96 s, 1080x1920, **25 fps**, bt709. Transcrição em `referencia/fala-eduardo-whisper.txt` (o Whisper escreve "MEC", que é "Mac", o McDonald's).
- `bruto/presidente-mcdonalds-entrevista.mp4`: a entrevista do presidente do McDonald's no Brasil. 124 s, 720x1280, 30 fps. Transcrição em `referencia/fala-presidente-whisper.txt`.
  - 0:00–0:08: "Quanto custa uma franquia do McDonald's?… mais ou menos 600 mil dólares."
  - 0:08–0:22: depende do tamanho, de ser shopping, rua ou drive-thru.
  - 0:22–0:59: chegou em 1979, mais de 1.200 lojas, cerca de 40% franquias.
  - 1:17–2:03: o franqueado trabalha no balcão e o treinamento leva mais de 9 meses.
- `referencia/referencia-formato-outro-criador.mp4` e `referencia/folha-referencia-formato.jpg`: o vídeo original desse mesmo tema, de outro criador. **É a referência de FORMATO.** Mostra, a cada frase, o que está sendo dito:
  - tela dividida, com o exemplo em cima e o apresentador embaixo;
  - legenda na divisa;
  - o trecho do presidente;
  - a conversão do dólar;
  - o quadro de despesas de cada nível, com a linha falada destacada em vermelho.
  
  Não copie imagens nem trechos desse vídeo: refaça tudo com material nosso.

## Referências de estilo que o CEO já mandou (use)
- Dados e quadros: `conhecimento/representar-dados-estilo-editorial.md` e `conhecimento/referencias-dados/`. Cada número aparece no tempo da fala, e a caneta vermelha circula ou sublinha a linha dita.
- Tela dividida: notas "Tela dividida 16:00" e "Podcast com tela dividida de reação". O gancho fica em caixa branca na divisa, o exemplo em cima e o Eduardo embaixo.
- Ganchos: `conhecimento/ganchos/encaixe-no-nicho.md`, que é a regra do CEO. No `ENTREGA.md`, diga qual gancho usou, de qual família e quais são as 2 alternativas. A fala é a gravação real; o molde vai só no texto da tela.

## Estrutura (casar cada frase com a imagem de cima)
1. **Gancho:** "Quanto ganha um dono de McDonald's no Brasil?", com a caixa branca na divisa.
2. "Quem respondeu foi o presidente do Mac… 600 mil dólares": entra **o trecho real do presidente**, com a pergunta "Quanto custa uma franquia do McDonald's?" e a resposta "600 mil dólares". Rótulo em cima: **"Custo para abrir um restaurante: ~US$ 600 mil"**.
3. "dá 3 milhões de reais": cartão de conversão feito por nós, "US$ 600 mil ≈ mais de R$ 3 milhões". Não invente a cotação exata.
4. "Mac de rua no interior… shopping de luxo na capital": o trecho do presidente sobre shopping, rua e drive-thru (0:08–0:22), ou cartões de tipo de loja.
5. "a pergunta que o apresentador não fez": cartão de lacuna, "A pergunta que ninguém fez".
6. **Nível 1, 2 e 3:** quadro de despesas desenhado por nós, no estilo editorial. A linha aparece quando é falada e a caneta vermelha marca "a última linha". Selo fixo no canto do quadro: **"SIMULAÇÃO · estimativa, não é número oficial do McDonald's"**. Valores da simulação (os mesmos do vídeo original; o Eduardo fala só os totais):
   - **Nível 1:** faturamento 400.000 · mercadorias (CMV 30%) −120.000 · folha (25%) −100.000 · royalties (5%) −20.000 · marketing (4,3%) −17.200 · aluguel (8–10%) −36.000 · outros, inclusive impostos −74.800 · **lucro líquido (~8%) 32.000**.
   - **Nível 2:** 600.000 · −180.000 · −150.000 · −30.000 · −25.800 · −54.000 · −91.200 · **lucro (~11,5%) 69.000**.
   - **Nível 3:** 1.100.000 · −330.000 · −275.000 · −55.000 · −47.300 · −99.000 · −162.700 · **lucro (~12%) 131.000**.
   - Antes de usar, confira que cada quadro soma certo.
7. **CTA:** "vale ou não vale a pena? comenta" e "me segue". Pode entrar 1 trecho curto do presidente sobre o franqueado no balcão (1:17–1:46), só se couber sem passar de ~100 s.

## Regras
- **Exportar em Full HD sem perder qualidade:** 1080x1920 e **25 fps**, a taxa da gravação do Eduardo, para não duplicar quadros. H.264 de alta qualidade (CRF 16 a 18, ou ~20 Mb/s), áudio AAC 320k.
  - O Eduardo fica embaixo com **recorte fixo** da gravação 1080x1920, sem reduzir a resolução, sem pan e sem zoom animado.
  - O trecho do presidente é 720p: ampliar o mínimo possível e encaixar na metade de cima.
- **Corte:** tirar respiros e pausas de 0,25 s ou mais. Manter toda frase.
- **Legenda:** até 3 palavras, na divisa. Escrever "Mac" (não "MEC") e "McDonald's".
- **Som:** voz a −14 LUFS. Efeitos sonoros maduros e poucos: grave curto na revelação do lucro, ar discreto nas trocas, nada infantil. Trilha opcional, instrumental e discreta, 22 a 24 dB abaixo da voz.
- **Sem Topaz.**
- **Magnific:** não gere nada. Se B-roll de cozinha, batata ou loja ajudar, anote até 3 ideias em `_CLAUDE/magnific-ideias.md`, com o momento e o pedido. O gerente pede o custo e o OK ao CEO.
- **Marca:** a logo do McDonald's só aparece no trecho real da entrevista. Nada de inventar imagem de loja real.
- **HyperFrames:** sempre sem as chaves Gemini (`env -u GEMINI_API_KEY -u GEMINI_API_KEY_2 -u GEMINI_API_KEY_3 -u GEMINI_API_KEY_4 -u GOOGLE_API_KEY`).
- **Disco:** o HD tem ~30 GB livres. Apague os temporários grandes ao terminar.

## Conferência e entrega
- `portao.py` tem que dar PASSOU e `conferir_dados.py` tem que achar 0.
- Faça uma folha de quadros a cada ~2 s e olhe: rosto inteiro, texto sem colisão, quadros legíveis no celular.
- `whisper-cli` no áudio final: toda frase e todo número têm que bater.
- **Não rode `video-pronto.mjs` e não poste nada.**
- Entregue:
  - `Renders/quanto-lucra-dono-mcdonalds_v01.mp4`;
  - `ENTREGA.md`, com o roteiro tempo a tempo, a imagem de cima de cada trecho, o gancho e as 2 alternativas, os números e as dúvidas;
  - `legenda-instagram.md`, com a legenda final pronta para colar: primeira linha com o gancho, os números como "simulação", "o custo para abrir é ~US$ 600 mil, segundo o presidente da rede", uma chamada só ("vale ou não vale? comenta") e 3 a 5 hashtags.
