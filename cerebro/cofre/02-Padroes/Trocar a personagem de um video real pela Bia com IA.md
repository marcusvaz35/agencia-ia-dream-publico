---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, influenciadora-virtual, bia, magnific, kling, nano-banana, video]
criado: 2026-11-30
atualizado: 2026-11-30
resumo: Refazer um vídeo de celular (mesmo ambiente e movimento) com a Bia no lugar da pessoa, sem cara de IA e por 0 crédito - quadro-chave limpo como referência no Nano Banana + Kling 2.5 a partir do quadro de baixo
---
# Trocar a pessoa de um vídeo real pela Bia (0 crédito)
Feito em 30/11/2026 (agachamento na academia, referência Download 24). Aguarda a aprovação do CEO.
1. **Medir a referência** quadro a quadro e anotar o ritmo do movimento.
2. **Escolher 2 quadros-chave** (posições extremas) e limpá-los antes de subir: apagar texto (inpaint), marcas e **borrar o rosto da pessoa**, para a IA não herdar o rosto. Apagar com inpaint, não com borrão: o borrão vira mancha na imagem gerada.
3. **Nano Banana 2.1 (1K, relax, grátis)** com o quadro limpo + a ficha do rosto: "edit the first image, keep exactly the same place, camera, pose and clothes; replace only the woman…". Para não parecer IA: "ordinary frame of a phone video, low light, a little noise, natural skin, no beauty filter, no background blur, no cinematic look".
4. **Segunda pose** usando a primeira imagem pronta como base (mesma roupa, cabelo e academia) e o segundo quadro só para a pose. Conferir o tom de pele das duas e corrigir de graça antes de animar.
5. **Kling 2.5 em 720p (grátis)** só aceita quadro inicial (quadro final só no pago). Gerar a partir das duas poses, 10 s cada, "camera completely still". **Partir do quadro de baixo deu melhor**: o fundo inteiro aparece no 1º quadro e não é inventado; partindo de pé surgiu uma anilha laranja no fundo que a pessoa tapava.
6. **Montagem:** achar o trecho com o mesmo ciclo da referência, ajustar a velocidade (0,73x) com `minterpolate`, ampliar para 1080x1920 e pôr ruído só na luminância (`noise=c0s=5:c0f=t`; ruído em todos os canais mancha o preto de vermelho e infla o arquivo).
7. **Baixar vídeo do Magnific:** o botão MP4 clica num link; interceptar `HTMLAnchorElement.click`, pegar o href e fazer fetch → recebedor local.
## Lote de 5 vídeos (30/11, Download 26 a 30): o que acelerou
- Os 5 saíram em ~35 min e 0 crédito. Uma aba do Magnific para imagem e outra para vídeo, com a fila cheia: o Kling 720p roda vários ao mesmo tempo.
- **Trocar só o quadro:** passar o mouse no @img1 → Replace → enviar. A ficha, o 9:16 e o 1K ficam. No histórico, escolher a imagem pelo número do arquivo (a ordem muda quando algo novo fica pronto).
- **Kling inventa objeto** onde o corpo tapava o fundo (copo, quadro com letras). Pedir o que existe ali ("only the plain wall and a plain dark box, no cup, no letters, hands only touch the keyboard") e gerar de novo, é grátis.
- **Meme de filme na referência não se reaproveita** (direito de terceiros, gente famosa, criança): trocar por cenas da própria Bia. Ficou mais forte, porque vira a vida dela.
- **Texto:** letra Apple Garamond apertada, amarelo claro (249,247,199) ou branco; medir a caixa e subir o bloco se passar por cima dos olhos.
- Pedir seguidor em troca de seguidor e dica para criador não passam no PAE da Bia: entregar a igual e a versão PAE marcada.

- Opção paga, se precisar do movimento idêntico: Kling 2.6 Motion Control (a partir de 150 créditos) ou 3.0 (a partir de 330). Não usada.
- Rótulo de IA sempre ligado: parecer natural não é fingir que é pessoa real. Áudio de trend entra pela biblioteca do Instagram.
- Ver [[Magnific por conector oficial]], [[Bia e influenciadora de lifestyle e nao perfil de cafe]] e [[Metodo PAE de viralizacao]].

Projetos: [[Agencia IA Dream]]

## Lições do lote 31 a 33 (30/11/2026)
- **Cabelo e joias escapam da referência:** a imagem herda o cabelo comprido da pessoa original. Corrigir com uma segunda edição só de cabelo ("SHORT bob that ends at the shoulders, remove every long strand") sobre a imagem pronta, e depois refazer o clipe. Anel volta no clipe mesmo com "no rings".
- **Objeto inventado no meio do clipe:** celular na mão, elástico que vira bloco preto. Não descartar o clipe: usar só os trechos limpos e montar com cortes.
- **Rastro no corte:** mão rápida nos primeiros quadros vira mancha na interpolação 24→30; começar o trecho depois que a mão parou.
- **Motion Control (Kling 2.6) não é grátis:** o selo "Credit-free" fica na tela até pôr o vídeo de movimento; aí o botão mostra o preço. Lido em 30/11: **200 créditos** por 3,87 s em 720p (perto de 50 por segundo).
- **Saldo muda sem a gente:** a conta tem outros projetos e o saldo caiu de 26,5 para 24,5 mil em minutos sem geração nossa. Ler o saldo antes e depois não prova custo; provar pelo preço escrito no botão.

## Motion Control testado e custo corrigido (30/11/2026, noite)
- **Resultado:** com o primeiro quadro na pose exata do vídeo (as duas mãos no lugar) e "Scene: Image", o movimento sai quase idêntico e o rosto fica o da Bia. Anéis do vídeo de movimento passam para a mão.
- **Custo de verdade:** cada plano paga no mínimo 3 s (150 créditos). Vídeo com muitos cortes curtos fica caro: 32 planos = 4.950, e não 3.000. Somar por plano, nunca por segundo.
- **Receita mais barata:** Motion Control só nos gestos difíceis (mão no rosto, pincel, esponja); pose, selfie e sorriso saem grátis no Kling 2.5.
- **Roupa:** biquíni vira camiseta no próprio pedido da imagem, sem perder a pose.
- **Prova de custo zero:** ler o saldo logo antes e logo depois (17,3 mil nos dois) quando ninguém mais está gerando.

## Vídeo com muitos gestos (32, maquiagem, 30/11/2026)
- **Movimento de 3,000 s em vai e volta:** o plano original tem 1 a 1,8 s; repetir os quadros para a frente e para trás até 90 quadros (30 fps). Paga o mínimo (150) e rende 2,67 s em velocidade natural. Evitar trechos em que a mão entra ou sai.
- **Primeiro quadro por gesto:** quadro original com rosto e marca apagados (mão e pincel visíveis) + uma imagem da Bia já no mesmo cenário. Saíram 7 de 7 na primeira.
- **Trava de preço no clique:** função que só aperta Generate se o botão disser exatamente o valor aprovado e o total não passar do teto. Gerou 7 clipes a 150 = 1.050, saldo 17,3 → 16,2 mil.
- **Formato que nasceu:** relógio na tela (06:40 a 06:50) com um passo por corte, no lugar da fala da criadora original. Resolve a boca que se mexe e segura até o final.
- **Scripts:** `mov32.py`, `prep32.py`, `textos32.py`, `cenas32.py`, `montar32.py` em `lote-videos-31-33/_CLAUDE/`.

## Corpo inteiro em exercício: Kling 3.0 Motion Control (01/12/2026)
- **Fonte por gravação de tela serve:** recortar só o vídeo, achar o laço completo pelos cortes e completar o pedaço de chão que faltar.
- **Limpar o vídeo de movimento:** apagar o texto da tela e desfocar o fundo com outras pessoas, para só o corpo principal ser copiado.
- **Imagem base:** usar um quadro em que o rosto aparece, mesmo que não seja o primeiro do plano; gerar primeiro uma imagem e usá-la como padrão de roupa e cabelo nas outras. Pedir a academia vazia (pessoas do fundo ficariam congeladas).
- **Resultado em 1080p:** pés, mãos e objeto parado sem defeito, movimento quase idêntico; a expressão sai mais calma que a da pessoa original.
- **Preço:** 450 por 3 s em 1080p (cerca de 9 min de fila). Baixar tudo no mesmo dia: criações da conta já sumiram do histórico.
- **Expressão forte:** pedir a cara exagerada na imagem base E no pedido do clipe; no teste sem isso ela saiu calma.
- **"Phone camera on the floor" no pedido da imagem** fez aparecer um celular no quadro; dizer "low angle framing" e "foreground completely empty".
- **Texto:** quando a altura do original cobre o rosto ou some em fundo claro, levar para a faixa escura do chão (y 1455–1513).
- **Roupa:** ver [[Roupa igual ao video original na Bia]].

## Rosto certo em plano aberto: passe de cabeça (01/12/2026)
- **Quando:** rosto com menos de ~200 px no quadro. Fazer direto, sem esperar reprovação.
- **Passos:** (1) gerar o corpo no Motion Control; (2) rastrear o rosto e recortar uma janela 9:16 que acompanha a cabeça (~380 px viram 1080); (3) quadro-chave com o rosto borrado + ficha no Nano Banana (grátis); (4) Kling 2.6 Motion Control 720p, Scene: Video, na janela (150 por plano); (5) colar só o rosto de volta, alinhado pelos pontos, com diferença em YUV.
- **Cuidados:** achar o atraso entre os clipes (1 a 3 quadros); nunca cobrir pé ou perna que passa na frente, nem colar a perna do clipe novo; em perfil, limitar à silhueta (câmera parada permite tirar o fundo pela mediana); casar cor sem regravar o quadro inteiro.
- **Conferir:** ficha ao lado de cada plano e tremor medido (ficou igual ao de antes).
- **Scripts:** `cabeca.py`, `colar.py`, `montar.py` em `reel-barriga-chapada/_CLAUDE/`.
- **Alternativas lidas e caras:** MiniMax H3 880 e Runway Aleph 2 1.755 por 2,7 s.
- **Conexão caiu no clique pago:** ler contador e fila antes de repetir; nunca reenviar às cegas.

