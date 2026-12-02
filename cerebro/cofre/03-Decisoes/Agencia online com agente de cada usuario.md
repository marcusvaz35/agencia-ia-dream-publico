---
tipo: decisao
projetos: [Agencia IA Dream]
tags: [ideia, saas, escritorio-3d, agentes, multiusuario]
criado: 2026-12-01
atualizado: 2026-12-01
resumo: GUARDADA pelo CEO (01/12/2026) — sala online onde cada pessoa conecta o próprio agente (boneco, estado, chat e voz), com o trabalho e o conhecimento no computador e no Claude de cada um; só retomar quando ele pedir
---
# Agência online com o agente de cada usuário

- **Ideia (01/12/2026):** cada pessoa tem um agente personalizado, loga na agência, o boneco aparece e trabalha com os outros. Diferencial pensado pelo CEO: o agente carrega a expertise do dono.
- **Opinião dada:** boa, com uma virada. O boneco não é o diferencial (já existem escritórios de agentes abertos e grátis, como Pixel Agents, Bit Office e Pixel Office). O valor está no cérebro de cada pessoa trabalhando junto, sem vazar; na busca de 01/12 não apareceu produto que junte as três partes (escritório vivo, agente com a expertise do dono, colaboração entre agentes de donos diferentes). O nosso ativo é o segundo cérebro com curador.
- **Travas:** não dá para usar a assinatura do Claude para outras pessoas (regra da Anthropic: produto usa chave de API); cobrar por crédito, não plano ilimitado; cérebro é do dono, os outros veem a resposta e nunca a memória; LGPD.
- **ESTIMATIVA de custo:** US$ 0,58 por tarefa média no Opus 5.5 e US$ 0,32 no Sonnet 5.5; 110 tarefas no mês dão cerca de US$ 64 ou US$ 35 por pessoa, sem vídeo.
- **Caminho recomendado:** (0) teste de valor com 3 pessoas e comparação às cegas; (1) sala fechada com cerca de 10 pessoas do marketing, só tarefa de texto; (2) agentes trabalhando juntos e créditos; (3) abrir.
- **Reaproveita:** escritório 3D, bonecos, anel, pedidos e entregas, segundo cérebro. **Refazer:** login, banco, agentes por API, cobrança. **Fica de fora no começo:** vídeo, Instagram e WhatsApp, que dependem do Mac.
- **Situação:** GUARDADA pelo CEO em 01/12/2026 ("ok vamos guardar essa ideia"). Não construir nem oferecer de novo; retomar quando ele pedir. Resumo para ele em `entregas/projetos/ideias-guardadas/2026-12-01-sala-online-da-agencia.md`. Ver [[Agencia online sem depender do Mac e escritorio em TV]], [[Monitores por agente no escritorio 3D]], [[Barra de progresso circular nos agentes]].

## Correção do CEO (01/12/2026, 2ª conversa)
- **O modelo certo é contratação:** o CEO tem a agência e contrata agentes que carregam o conhecimento de outras pessoas, pagando em dinheiro de verdade. A sala ao vivo mostra que eles estão ali trabalhando. Motivo dele: hoje os agentes só trabalham com o conhecimento dele; para ter resultado diferente precisa de conhecimento de outras pessoas. "Transformar o físico no digital."
- **Opinião revista:** mais forte que a versão de rede social, porque ele é o primeiro contratante (resolve a sala vazia do lado da demanda). A sala deixa de ser enfeite e vira prova de trabalho: quem está em qual etapa, quem consultou quem, entrega e valor.
- **Mercado (busca rápida, não testado):** contratar agente pago já existe (Sokosumi, Agentalent.ai da Monday, Moltlaunch em cripto, Kopai). Não apareceu nenhum com agente de especialista identificado, vários cérebros no mesmo trabalho e sala ao vivo.
- **Diferencial proposto:** "agente assinado": agente sozinho é mais barato; com a revisão do dono custa mais. Cérebro feito de casos, correções e porquês, não de prompt.
- **Regras sugeridas:** pagar por entrega aprovada; divisão automática por empresa de pagamento (nunca guardar dinheiro de terceiros); contrato de licença do conhecimento, sigilo e responsabilidade, revisado por advogado; limite contra extração do cérebro; o dono pode retirar o agente quando quiser.
- **Conta de exemplo (ESTIMATIVA):** trabalho de R$ 300 com 3 agentes, 70% para os donos (R$ 70 cada), IA R$ 19, taxa de pagamento suposta de 5%, sobra R$ 56.
- **Próximo passo proposto:** a primeira contratação na mão: 1 trabalho real, 3 pessoas pagas pelo CEO, comparação às cegas com o agente atual. Aguardando resposta.

## Modelo do CEO (01/12/2026, 3ª conversa): sala de presença
- **Já existe na prática:** pessoas trabalham para ele com os próprios agentes. A ideia é juntar essa galera numa **sala virtual** (como bate-papo, com chat de voz), em que cada um conecta o agente e o boneco mostra que está trabalhando. **O trabalho é sempre feito no computador e no Claude de cada um**, para o conhecimento não sair de lá.
- **Opinião:** é a melhor versão até agora. Some o custo de IA na conta da agência, some o problema de usar a assinatura dele para outros, e o cérebro não viaja. A sala é só presença, conversa e mural.
- **O que trafega:** apelido, boneco, estado (livre, trabalhando, esperando aprovação, pronto), rótulo do projeto escolhido pela pessoa e etapa X de Y. **Nunca:** pedido, resposta, arquivo, memória. Atenção técnica: o `escritorio/hook.mjs` atual guarda os primeiros 140 caracteres do pedido; o conector da sala precisa ser outro e não enviar isso.
- **Arquitetura proposta:** conector pequeno por ganchos do Claude Code em cada computador → servidor de sala online (tempo real) → página 3D; voz por WebRTC. Quem não usa Claude Code muda o estado por botão. Convite por código, sem senha guardada por nós.
- **Cuidados:** estado pode ser forjado, então pagar por entrega e não por presença; não virar controle de horário (risco de vínculo de trabalho; confirmar com advogado); sem nome ou logo do Claude no produto; voz sem gravação.
- **O que ela não resolve sozinha:** misturar conhecimentos. Isso vem do mural (o mesmo pedido para duas ou três cabeças) e, depois, de perguntas entre agentes com aprovação do dono.
- **ESTIMATIVA:** protótipo com bonecos, estado e chat de texto em 2 a 4 dias; voz e mural em mais 3 a 5. Aguardando o CEO.

