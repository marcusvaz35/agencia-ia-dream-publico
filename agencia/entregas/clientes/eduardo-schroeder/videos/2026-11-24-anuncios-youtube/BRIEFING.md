# Briefing: 10 criativos de tráfego pago a partir de vídeos do Eduardo no YouTube

Pedido do CEO em 24/11/2026: "baixe um por vez e cada um baixado faça um criativo pra tráfego pago gerando valor e desejo para comprar a franquia".
Objetivo do anúncio: fazer quem tem perfil de dono querer abrir uma franquia Cheirin Bão e chamar a equipe.

Fontes: `entregas/clientes/eduardo-schroeder/trafego/2026-11-24-youtube-eduardo/10-VIDEOS-PARA-ANUNCIO.md` (lista, trechos e cuidados), `analise-lote-1.md` a `analise-lote-4.md` e `transcricoes/<id>.txt`.
Cada vídeo tem uma pasta aqui (`NN-nome/`), com o trecho baixado em `bruto/` como `<id>_<segundo de início>.mp4`. O nome traz o segundo do vídeo original em que o arquivo começa: some esse valor ao tempo interno para chegar ao tempo da lista.

## Regras do CEO para anúncio de franquia (obrigatórias)
1. **Estrutura:** gancho de até 3 s → contexto → prova ou vantagem concreta → fechamento falado que leva à chamada → cartão final ligado ao gancho. Entre 30 e 60 s; mais curto é melhor do que esticar.
2. **Gerar desejo:** o corpo precisa trazer informação completa e ligada à chamada. Use faturamento real dito na fala e vantagens concretas: suporte, ponto, treinamento, fundo fixo, renovação sem custo, café próprio, padrinho. A tela traduz o benefício em poucas palavras.
3. **Faturamento:** só o número dito na gravação, atribuído a uma loja, e com o aviso na tela **"Resultado de uma loja. Não é promessa de ganho."**. Faixa de faturamento dita como média leva **"Fala do fundador. Não é promessa de ganho."**
4. **Proibido no vídeo e no texto:**
   - lucro, margem, porcentagem, payback, retorno, "seguro", "rentável", "anticrise", "ganhar dinheiro fácil";
   - superlativo sem fonte, como "maior rede do Brasil";
   - oferta de live;
   - SULTS;
   - a parte do avião;
   - preço de outra marca;
   - estatística sem fonte conferida (ex.: "80% dos negócios quebram").
5. **Fala real, sem distorcer.** Só a fala do próprio vídeo. Sem voz gerada e sem frase nova na boca de ninguém.
   - Ao cortar uma sequência de números, compare com a transcrição inteira: mês ou valor ruim não some.
   - A frase cortada não pode, no original, continuar em promessa de ganho.
6. **Nomes:** nome de franqueado ou de terceiro **não aparece escrito na tela**. Na fala, corte o nome quando der sem prejudicar o sentido.
7. **Imagem:** a fonte é 16:9, de podcast ou palco, e o criativo é 9:16 1080x1920 a 30 fps. Use **enquadramento fixo por tomada**: sem pan, sem seguir o rosto e sem zoom animado. Na troca de quem fala, troque o enquadramento fixo. Nada sobre olhos e boca. Texto na zona segura (y 230–1530, x 140–940).
8. **Identidade:** a mesma dos anúncios v03 das 5 lojas, para a marca ter uma cara só.
   - Fonte Montserrat, fundo café-escuro `#120D0A`, destaque amarelo `#FFC22E`.
   - Legenda de até 3 palavras, branca com a palavra-chave em amarelo.
   - Referência: `entregas/clientes/eduardo-schroeder/videos/2026-11-23-5-lojas-abrem-numeros/` (`Renders/*_v03-leve.mp4` e `_CLAUDE/scripts/compor.py`). Dados no estilo de `conhecimento/representar-dados-estilo-editorial.md`, só com número dito.
9. **Som:**
   - voz limpa, -14 LUFS e pico até -1 dBTP;
   - efeitos sonoros maduros e poucos: grave curto na prova, ar discreto na troca, nada de estalo, bipe ou som infantil;
   - trilha opcional, instrumental e discreta, 22 a 24 dB abaixo da voz.
10. **Cartão final:** 2 a 3 s, com a frase ligada ao gancho e o botão **"Fale com a gente"**. O destino do clique ainda é decisão do CEO.
11. **Magnific:** não gere nada, porque cada geração custa crédito e precisa do OK do CEO. Se um efeito melhoraria o vídeo, anote até 2 ideias em `_CLAUDE/magnific-ideias.md`.
12. **Topaz:** não usar.
13. **HyperFrames:** sempre sem as chaves Gemini: `env -u GEMINI_API_KEY -u GEMINI_API_KEY_2 -u GEMINI_API_KEY_3 -u GEMINI_API_KEY_4 -u GOOGLE_API_KEY ...`. Nenhum quadro do vídeo vai para serviço externo.
14. **Disco:** o HD tem só cerca de 30 GB livres. Apague quadros e arquivos temporários grandes ao terminar. Não apague o bruto, renders nem nada de outras pastas.

## Gancho (CEO, 24/11/2026)
Passe por todo o conhecimento de ganchos adaptado à franquia (`conhecimento/ganchos/encaixe-no-nicho.md`, `ganchos-de-psicologia.md`, `taxonomia.md`, `modelos-de-gancho-falado.md`).
- O gancho falado é uma frase real da gravação.
- O molde entra como texto na tela. Ex.: "Quando alguém te oferecer uma franquia, faça isso antes", "Se você se imaginar dono de…", "A pior prisão não é X, é Y".
- No `ENTREGA.md`, diga qual gancho usou, de qual família ele vem e quais são as 2 alternativas.
- Nada de urgência falsa nem de imaginar ganho.

## Conferência antes de entregar ao gerente
- `portao.py` com "PASSOU" e `conferir_dados.py` com 0 achados.
- Folha de quadros a cada ~2 s, olhada por você: rosto inteiro, texto sem colisão, nenhum nome na tela e sem máscara preta.
- Transcrever o áudio final com `whisper-cli` (modelo em `~/Library/Application Support/legendas/models/ggml-large-v3-turbo-q5_0.bin`, `-l pt`) e comparar com a fala pretendida. Toda palavra e número tem que bater.
- **Não rode `video-pronto.mjs` e não poste nada.** O gerente revisa e registra.

## O que entregar em cada pasta
- `Renders/<nome>_v01.mp4` e o relatório `ENTREGA.md`, com:
  - roteiro final, tempo a tempo, com o trecho de origem `[h:mm:ss]` do vídeo original;
  - números mostrados e onde foram ditos;
  - o que foi cortado e por quê;
  - dúvidas de áudio e riscos.
- `textos-meta.md`, com texto principal, título e botão no padrão de `entregas/clientes/eduardo-schroeder/videos/2026-11-23-5-lojas-abrem-numeros/legendas-e-copys.md` (Lote B). Termina com o aviso de não promessa quando houver número. Uma chamada só.

Progresso no escritório 3D: `node "/Volumes/HD 1TB/Agencia IA Dream/escritorio/progresso.mjs" editor-de-video <feito> <total> "<etapa>"`.
