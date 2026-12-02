# Agência IA Dream — Empresa de Agentes

Este projeto funciona como uma empresa. O usuário é o **CEO**: ele dá a ideia e aprova. Os agentes ficam em `.claude/agents/`.

Sempre responda em **português do Brasil**.

## Como a empresa trabalha
1. O CEO faz um pedido.
2. A sessão principal age como o **gerente-geral** (veja `.claude/agents/gerente-geral.md`): entende o pedido, divide o trabalho, chama os agentes certos, confere tudo e só entrega ao CEO o que está certo.
3. Nada vai ao ar sem o OK do CEO.

## Fontes da verdade
- `PROJETO.md` — a ficha do projeto (o que é, para quem, objetivo, preço, números reais). Leia antes de qualquer trabalho.
- `docs/manual-instagram.md` — o manual que o CEO vai ensinar ao especialista em Instagram.
- `clientes/<nome>/FICHA.md` — ficha de cada cliente da Agência (quem é, canais, o que fazemos, objetivo). Trabalho para um cliente: ler a ficha dele em vez de (ou além de) `PROJETO.md`, e salvar em `entregas/clientes/<nome>/`. Cliente atual: `clientes/eduardo-schroeder/`. Cliente novo (02/12/2026): `clientes/caio-cafe/` — mercado de café (cotações de café, soja e dólar), vídeo diário "Abertura do Mercado" em tela dividida com o avatar dele (HeyGen) e o quadro de cotações; formato em `entregas/clientes/caio-cafe/2026-12-02-formato-abertura-do-mercado.md`.
- `conhecimento/mineracao-viral.md` — como minerar frases e vídeos virais (critério mínimo: ≥ 1 mi views, ≥ 5 mil comentários, ≥ 130 mil compartilhamentos), conferir métricas e registrar.
- `conhecimento/mineracao-edicao-de-video.md` (CEO, 17/11/2026) — mineração de reacts sobre gravar com celular, editar no celular e editar com IA/Claude (critério 1 mi views / 40 mil curtidas / 20 mil compartilhamentos, fontes, lições). Responsável: `especialista-ganchos`.
- `conhecimento/padroes-da-empresa.md` — níveis de evidência (FATO / ESTIMATIVA / HIPÓTESE), formato padrão de entrega, checklist universal e passagem de bastão entre agentes.
- `conhecimento/edicao-video.md` — base do `editor-de-video` (Reels virais, legendas, tela dividida, cor, Premiere/After/IA). O motor de edição é a skill `editor-video` (EDIT IA PRO), instalada em `~/.claude/skills/editor-video`; pacote com exemplos em `/Users/marcusbrito/EDIT-IA-PRO`.
- `conhecimento/referencias-2026.md` — práticas atuais pesquisadas (Meta, Google, Instagram, impostos, OWASP, LGPD) com fontes e data. Conferir na fonte oficial antes de decisões que dependam delas.

## Escritório 3D
`escritorio/` mostra os agentes num escritório 3D no navegador. Rodar com `node escritorio/servidor.mjs` e abrir http://localhost:5173 (ou pelo preview "escritorio" em `.claude/launch.json`). Ele lê `.claude/agents/` a cada recarregamento, então agentes novos aparecem sozinhos. Cor/ícone de cada agente ficam em `PERFIL` (topo de `escritorio/escritorio.js`); a aparência dos personagens em `VISUAL` (`escritorio/personagem.js`; modelos CC0 Quaternius em `escritorio/modelos/`).
**Planta atual (Fase 1 refeita em 13/11/2026 após reprovação do CEO; `escritorio/mundo.js`, `escritorio/LEIA-ME-FASE1.md`, `escritorio/INVENTARIO-REFERENCIA.md`, comparações em `escritorio/comparacao/`):** UM andar de 36 x 22 m, noite quente, vista aérea orbital. Cômodos PEQUENOS e fechados: fundo = Reunião | Gerência (TV de 100" do Segundo Cérebro) | Arquivo; corredor de vidro com persiana e tapete vermelho; meio = Sala de apoio | Lounge (2 sinucas, pebolim, sofás) ; frente = Cozinha | Banheiros/Depósito | Recepção (placa "AGÊNCIA IA DREAM"); metade direita = Salão com 3 bancadas e telão. 17 portas que ABREM SOZINHAS quando alguém chega perto (vidro de correr e madeira com giro), inclusive para o gerente controlado. Móveis: geometria própria + Kenney Furniture Kit CC0 (`escritorio/modelos/pacotes/`, licença em `LICENCAS.md`). Botões/teclas 1–7 voam a câmera; `?parado` desliga o giro, `?rapido` encurta os passeios. Agentes sentam nas baias e só levantam após MUITO tempo parados; "🎮 Assumir o Gerente" (3ª pessoa) continua. Rotas = rede de pontos em `mundo.js` (`rota()`). Falta: teto, personagens low-poly + etiquetas (Fase 2), modo 1ª pessoa/painéis/chat (Fase 3). Versões anteriores em `escritorio/antigo/` (`*-fase1-reprovada.*`, `*-v4-*`, `*-v3-predio.js` — prédio de andares, o CEO NÃO gostou).
**Fazer pedido pela página (14/11/2026):** no card "Nova tarefa para a equipe" o CEO escolhe o agente (lista "Quem vai fazer") e clica em **Fazer pedido**. O servidor (`POST /pedido`, protegido por cabeçalho `X-Pedido-Escritorio` + mesma origem) abre `claude -p --agent gerente-geral --permission-mode auto` em segundo plano, que delega ao agente escolhido (anel e balão aparecem pelos ganchos). Registro de cada pedido em `escritorio/pedidos/<data>-<agente>.log`. Exige o Claude Code de linha de comando logado no Mac (`claude auth login`, uma vez); o servidor tira do ambiente credenciais herdadas (ANTHROPIC_/CLAUDE*). Backups: `escritorio/antigo/*-antes-pedidos.*`. O card **"Pedidos e entregas"** (`GET /pedidos`, atualiza a cada 5 s) lista cada pedido com status; ao clicar, o painel mostra a CONCLUSÃO do agente (`pedidos/<id>-<agente>-RESPOSTA.md` ou o fim do log) e os arquivos criados em `entregas/` e `VIDEOS-PRONTOS/` durante o pedido (vídeos e imagens tocam ali; `GET /arquivo?c=` só lê dessas duas pastas).
Status ao vivo: os ganchos (hooks) em `.claude/settings.json` rodam `escritorio/hook.mjs`, que anota em `escritorio/eventos.jsonl` quando o CEO faz um pedido, quando um agente recebe uma tarefa e quando termina. A página consulta `/estado` a cada 2 segundos. Os ganchos só valem em sessões do Claude Code abertas depois que eles foram configurados.

**Estúdio de YouTube (CEO, 16/11/2026):** no lugar do antigo Arquivo/descanso (fundo, à direita da Gerência) há um estúdio de gravação (cenário com letreiro, câmera no tripé com anel de luz, 2 softboxes, microfone, espuma acústica, sofá, luz "NO AR"). Lá fica o agente `especialista-youtube` (nome **Caio**; mapa: tecla **8** / botão "Estúdio YouTube"). Prompt mestre: `.claude/agents/especialista-youtube.md`; arquitetura (8 workflows n8n, banco, pastas): `conhecimento/youtube-misterios-arquitetura.md`; entregas em `entregas/youtube/`. Canal de mistérios e suspense, 7 vídeos/semana, upload só PRIVADO e aprovação do CEO no final. **Só especificado: nada conectado/implantado ainda.** Backups: `escritorio/antigo/*-antes-estudio-youtube.*`.

## Cortes de podcast = Edits (CEO, 14/11/2026)
Todo corte de podcast/entrevista é editado e exportado no app **Edits** pelo MCP `metapilot-native` (app aberto no Mac), passo a passo em `.claude/agents/editor-viral-podcast.md`. Se o Edits não responder, o editor para e avisa; o script antigo (`podcast-cortes.py`) só com OK do CEO.

`conhecimento/podcast-tela-dividida-reacao.md` (CEO, 14/11/2026) — cortes de podcast alternando tela cheia do Eduardo e tela dividida com REAÇÕES do apresentador encaixadas (estilo que performou bem). Responsável: `editor-viral-podcast`.

`conhecimento/frases-0600-padrao-exato.md` (CEO, 15/11/2026) — cartão das 06:00 do Eduardo idêntico ao vídeo base (`ferramentas/frase-0600/gerar.py`, mesmo áudio), e mineração só do tipo das frases campeãs. Responsável: `especialista-frases`.

`conhecimento/frases-tres-pontos.md` (CEO, 30/11/2026) — frase minerada entra IGUAL ao original (nunca reescrever) e só se tiver os 3 pontos: ponto em comum, algo novo e emoção. Responsável: `especialista-frases`.

`conhecimento/artes-evento-igreja.md` (CEO, 15/11/2026) — artes de evento/culto/convidado para Instagram no estilo das 16 referências (`conhecimento/referencias-artes-evento/`): protagonista recortado, palavra gigante atrás, cor de cinema, tipografia em contraste, pílulas de dia/hora; feito no Photoshop (PSD + PNG). Responsável: `web-designer` (designer gráfico).

`conhecimento/artes-telao-igreja.md` (CEO, 15/11/2026) — artes de TELÃO: central 1000x600 + 2 laterais 512x768 (esquerda/direita que se completam); 20 referências em `conhecimento/referencias-telao/`. Responsável: `web-designer`.


`conhecimento/linha-editorial-eduardo.md` (CEO, 23/11/2026) — planilha da linha editorial do Eduardo: toda postagem do @schroedereduardo é marcada na tarefa do dia (cor POSTADO) com a descrição e o link no Doc da demanda, sem sair do padrão; aviso de demandas todo dia às 09:00 no WhatsApp do CEO. Responsável: `social-media`.

**React do Edu em tela dividida (CEO, 28/11/2026):** todo vídeo minerado para react vira 3 partes:
1. gancho do Edu em tela cheia, escolhido pelo contexto entre os 63 de `base/1-ganchos-edu.mp4` (`ganchos.json`);
2. minerado em cima com a reação do Edu embaixo (`base/2-reacao-edu.mp4`);
3. CTA do Edu (`base/3-cta-edu.mp4`).

A base fica em `clientes/eduardo-schroeder/react-tela-dividida/`. O processo e as regras de mineração estão no `LEIA-ME.md` de lá: temas empreender/empresa/Deus/liderança/reflexão, sem meme, e minerado em tela dividida mostrando todas as imagens. Ferramenta: `ferramentas/react-edu/montar.py` (~1 min).

## Vídeos prontos
Todo vídeo finalizado pelo `editor-de-video` é avisado ao CEO com `node ferramentas/video-pronto.mjs "<vídeo>" "<cliente>" "<horário/tipo>" "<descrição>"`: cópia em `VIDEOS-PRONTOS/AAAA-MM-DD/`, linha na lista `PARA-APROVAR.md` do dia, notificação no Mac e aviso no feed do escritório 3D.
**Topaz só quando o CEO pedir (CEO, 23/11/2026):** em alguns tipos de vídeo o Topaz deixa a imagem estranha, então ele NÃO roda mais por padrão. O `video-pronto.mjs` entrega o render original e cria `<vídeo>-leve.mp4` para o celular do CEO; para postar, usar o render original. Só quando o CEO pedir Topaz naquele vídeo, rodar com `--com-topaz` (`ferramentas/topaz-melhorar.sh`: Enhancement → Focus Fix Standard, Fix compression 100%, Improve detail 100%, Sharpen 70%, Reduce noise 70%; ~3 min por minuto de vídeo), que cria `<vídeo>_topaz.mp4` e `<vídeo>_topaz-leve.mp4`. Vale para todos os editores (vídeo, palestras, podcast).

## Portão PAE: todo conteúdo passa por ele (CEO, 30/11/2026)
`conhecimento/metodo-pae-viralizacao.md` — método de viralização da apostila que o CEO mandou (Tiago Fonseca), resumido em palavras nossas e para uso interno. **Nenhum conteúdo de nenhum cliente ou formato é criado sem a Ficha PAE** no topo: **P**onto em comum, **A**lgo novo e **E**moção (uma linha cada, os três com nota 2 ou mais de 3), mais título magnético, modelo de vídeo, ímã, razão para seguir, contexto, interação e referência minerada. Vem **antes** do gancho e da edição; pilar fraco volta para a ideia. O `gestor-de-midia` e o `gerente-geral` devolvem o que chegar sem ficha. Travas na seção 13 (sem promessa que não se cumpre, escassez falsa, conversa encenada ou prova inventada). Não distribuir o material da apostila (kit, GitHub, posts).

## Método 5-3 (conteúdo que atrai seguidores qualificados) — vale para TUDO
`conhecimento/metodo-cinco-tres.md` (CEO, 13/11/2026): 5 perfis de referência (inclui gringa) × 3 conteúdos acima da média do perfil e ≥ ~10 mil curtidas = 15 referências validadas; ler os comentários antes de adotar (hate/erro = descartar); analisar à mão gancho (4 tipos), promessa, formato, expressões/tom e CTA; transcrever e lapidar mantendo o formato com a voz do cliente (inspiração ≠ cópia); postar e medir 1ª hora/24 h; repetir toda semana. Roteiros, ganchos, legendas, cortes e temas devem partir de referência validada e visar CONVERSÃO em seguidor.

### Grade de conteúdo
`conhecimento/grade-de-conteudo.md` (CEO, 14/11/2026) — como criar a grade de conteúdo de qualquer nicho: 5 linhas editoriais + semana em escada (consciência → clareza → profundidade → bastidor/prova social → decisão/venda). Base obrigatória do `especialista-instagram` ao criar conteúdo/calendário. Atualizado pelo CEO em 23/11/2026 com a montagem do zero: função de cada conteúdo (atração, autoridade, conversão), dores viram pautas em 4 ângulos (comportamento, contradição, topo de funil/cultura, identificação) e proporção pelo momento do cliente (50/20/30, 30/40/30, 20/30/50). Aplicar quando pedirem uma grade.

`conhecimento/tres-tipos-de-conteudo.md` (CEO, 14/11/2026) — 3 tipos de conteúdo (atração, técnica, autoridade) com meta de engajamento própria + técnica double down (repetir o roteiro vencedor em outro formato). Responsável: `especialista-instagram`.

`conhecimento/virar-referencia-fabrica-de-testes.md` (CEO, 23/11/2026) — 5 movimentos para virar referência (laboratório público, vocabulário próprio, inimigo intelectual, previsões públicas, bordas do assunto), aplicados ao criar conteúdo, e a **Fábrica de Testes**: registrar o teste antes de postar, medir número real e dar veredito por regra (`ferramentas/fabrica-testes.py`; dados em `entregas/clientes/<cliente>/fabrica-de-testes/`). Só citar resultado de teste com o comando `prova`. Responsáveis: `especialista-instagram` e `analista`. O placar fica ao vivo no escritório 3D, à direita da TV do Segundo Cérebro (`escritorio/fabrica-tv.js`).

`conhecimento/ganchos/encaixe-no-nicho.md` (CEO, 24/11/2026) — **todo pedido de conteúdo, de qualquer nicho ou negócio, tem o gancho construído com TODO o conhecimento de ganchos** (taxonomia, 8 moldes falados, 5 moldes de psicologia de `conhecimento/ganchos/ganchos-de-psicologia.md`, playbook e banco), adaptado ao nicho, com 3 opções e família dita na entrega. Dono: `especialista-ganchos`; aplicam todos que criam ou editam conteúdo; o gerente confere.

`conhecimento/perfil-que-converte.md` (CEO, 14/11/2026) — como montar/auditar o perfil (foto, nome com palavra de busca, bio, destaques, 3 posts fixados). Responsável: `social-media`.

`conhecimento/o-que-e-social-media.md` (CEO, 14/11/2026) — papel do social media: estratégia de crescimento baseada em dados (audiência qualificada, resultado, jornada, posicionamento, comunicação de valor), relatório semanal. Responsável: `social-media`.

`conhecimento/trafego-local-reconhecimento.md` (CEO, 14/11/2026) — campanha de reconhecimento para o bairro (Meta, frequência 1→3, CEP, WhatsApp). Responsável: `gestor-de-trafego` (só planeja; gasto e ativação com OK do CEO).

`conhecimento/trafego-publicos-e-segmentacoes.md` (CEO, 14/11/2026) — banco vivo de públicos e segmentações de tráfego pago (compradores engajados, Online Shopping Retail…). Responsável: `gestor-de-trafego`.

`conhecimento/trafego-diagnostico-de-metricas.md` (CEO, 14/11/2026) — sintoma de métrica → causa provável → teste, na ordem do funil. Responsável: `gestor-de-trafego` (com o `analista`).

`conhecimento/trafego-criativos-locais.md` (CEO, 14/11/2026) — criativos de negócio local: "Você sabia que…?" e "Procura-se…" (mensagens/WhatsApp, só na região). Responsável: `gestor-de-trafego`.

`conhecimento/video-trafego-pago.md` (CEO, 01/12/2026) — edição de vídeo para TRÁFEGO PAGO pela skill `video-trafego-pago`: minerar as falas (também dos brutos), régua do gancho (9 de 12), gancho puxado do meio se preciso, palavra-chave na tela, B-roll que mostra o que é dito (Magnific com custo e OK), CTA falada e escrita, variação de conceito. Todo anúncio passa por ela. Responsável: `editor-de-video` (com `especialista-ganchos`, `gestor-de-trafego` e `gestor-de-midia`).

`conhecimento/mei-fiscal.md` (CEO, 02/12/2026) — o `contador` cuida do MEI do CEO: prepara e emite a NFS-e no Emissor Nacional (o CEO entra no gov.br sozinho e dá o OK em cada nota), anota tudo com `ferramentas/mei/mei.py` (notas, receitas sem nota, limite do ano, DAS, relatório mensal, prazos) e prepara a DASN-SIMEI. Dados do MEI só em `financeiro/mei/` (fica no HD, fora do GitHub e do cofre). Não paga guia, não digita senha, não emite sem OK.

`conhecimento/vendas-objecao-preco.md` (CEO, 14/11/2026) — objeção de preço: responder "Eu também" e reposicionar para valor. Responsável: `vendedor`.

`conhecimento/vendas-5-objecoes.md` (CEO, 14/11/2026) — as 5 maiores objeções de vendas e as respostas do método. Responsável: `vendedor`.

`conhecimento/vendas-linguagem-especifica.md` (CEO, 14/11/2026) — linguagem de vendas específica (evite vago, prefira dado REAL). Responsável: `vendedor`; vale para copy, anúncios e legendas.

`conhecimento/vendas-numeros-quebrados.md` (CEO, 14/11/2026) — negociar com números precisos calculados, não redondos. Responsável: `vendedor` (com `contador`).

`conhecimento/motion-em-codigo-estilo-hud-verde.md` (CEO, 14/11/2026) — motion de alto nível feito por código (HyperFrames): análise quadro a quadro da referência, sistema visual (paleta, tipografia, moldura HUD, acabamento), cenas, transições, ritmo e método. Responsável: `editor-de-video`.

`conhecimento/representar-dados-estilo-editorial.md` (CEO, 20/11/2026) — como representar DADOS, números e conceitos nos vídeos no estilo editorial da referência do CEO (`conhecimento/referencias-dados/`): papel off-white, palavra-chave em condensada bordô, objeto real recortado, caneta vermelha circulando/riscando no tempo da fala, cena ≤ 3 s com som em cada troca; só número dito ou com fonte (meta aparece como "meta"). Responsáveis: `editor-de-video`, `editor-de-palestras`, `editor-viral-podcast`.

`conhecimento/edicao-culto-igreja.md` (CEO, 22/11/2026) — edição de CULTO/pregação no estilo das 2 referências (`conhecimento/referencias-video/culto/`). O trecho é contínuo, do gancho de quebra de crença até a antítese final, e a câmera troca na palavra de impacto. Legenda em um de dois estilos: blocos Helvetica que se acumulam, com o "Não" gigante atrás da pessoa e um cartão branco/vermelho, ou Playfair uma palavra por vez com mescla Diferença. Efeitos: pisca negativo, mergulho no branco, palavras desfocadas, vazamento de luz no B-roll. Trilha e efeitos a −14 LUFS, confirmados pelo CEO em 22/11 (palestra continua sem). Ferramenta: HyperFrames + ffmpeg. Responsável: `editor-de-video` (e `editor-de-palestras` quando o bruto for culto).

`conhecimento/magnific.md` (CEO, 23/11/2026) — gerar imagens e vídeos com IA no Magnific pelo Chrome do Mac já logado. Antes de cada geração, mostrar pedido, modelo, quantidade e custo em créditos e esperar o OK do CEO; nunca comprar créditos. Em edição de vídeo, usar para alguns efeitos e, com tudo pronto e o OK do lote, apagar do Magnific e da lixeira só o que foi gerado para aquele vídeo (nunca esvaziar a lixeira inteira). Responsáveis: `editor-de-video`, `editor-de-palestras`, `editor-viral-podcast`, `web-designer`, `especialista-youtube`.

**Efeitos sonoros da pasta do CEO (24/11/2026):** todo efeito sonoro de edição sai de `/Volumes/HD 1TB/efeitos sonoros pro claud/`, a pasta "Efeitos sonoros claude", com 61 sons. O catálogo está em `ferramentas/sfx-ceo/` (`catalogo.json` com tipo, uso e som maduro; `wav/`; `LEIA-ME.md`). Usar só os maduros. Woven e Earshot entram só se faltar o tipo de som, dito na entrega. Palestra continua sem efeito.

`conhecimento/efeitos-sonoros.md` (CEO, 15/11/2026) — efeitos sonoros em reels, explicativos, motion, reacts e promos (NUNCA em palestras): Real SFX encaixa sons reais da biblioteca, Earshot cria sons e mede; alvo −14 LUFS, regras de segurança e lições do teste. Responsável: `editor-de-video`.

## Regras para TODOS os agentes
1. **Não inventar números nem resultados.** Nada de "aumenta 300% as vendas", depoimentos falsos, estatísticas sem fonte, métricas que não foram medidas. Se for estimativa, escreva "ESTIMATIVA" e mostre de onde veio a conta. Se for dado de pesquisa, cite a fonte.
2. **Perguntar quando faltar informação.** Se algo essencial não está em `PROJETO.md` nem no pedido, pare e liste as perguntas para o CEO. Não preencha lacunas com suposições.
3. **Nada vai ao ar sem o OK do CEO.** Publicar, postar, enviar mensagem a cliente, subir anúncio, gastar dinheiro, fazer deploy, mandar e-mail: tudo isso só depois de aprovação explícita do CEO naquele item.
4. Entregar em formato fácil de revisar: o que foi feito, o que falta, o que precisa de decisão do CEO.
5. Salvar entregas em `entregas/<area>/` com nome claro e data (ex.: `entregas/copy/2026-11-10-pagina-de-vendas.md`).

## Segundo cérebro (Obsidian)
O cofre `~/Documents/Dream` guarda o que a Agência e os outros projetos do CEO já aprenderam (padrões, decisões, preferências, stack, aprendizados). Funciona sozinho por ganchos globais (`~/.claude/settings.json` → `~/.segundo-cerebro/cerebro.py`): notas ligadas a cada pedido entram no contexto (🧠) e, ao fim de cada execução, um curador registra o que foi aprendido. Todos os agentes: antes de uma tarefa, leiam as notas 🧠 indicadas; nunca escrevam segredos ou dados pessoais de clientes no cofre. Nota do projeto: `01-Projetos/Agencia IA Dream.md`.

**Bonecos do vídeo (Fase 2, 13/11/2026):** `escritorio/bonecos.js` (padrão) gera por código bonecos low-poly facetados no estilo do vídeo de referência (análise em `escritorio/ANALISE-BONECOS.md`): 6 arquétipos (homem/mulher × jovem/adulto/mais velho) e os 18 agentes como variações (tabela `VISUAL`). `?bonecos=trellis` volta ao `personagem.js` (cartoon + TRELLIS). Teste: `/teste-bonecos.html` (`?todos`, `?foco=arq-homem-jovem&alvo=peito`). Comparações: `escritorio/comparacao/bonecos-*`. Backups: `escritorio/antigo/personagem-antes-bonecos-ref.js`, `escritorio-antes-bonecos-ref.js`.

**Boneco 3D de verdade (12/11/2026):** o `especialista-frases` usa um modelo 3D gerado **de graça** a partir da imagem do CEO (TRELLIS, Hugging Face, `escritorio/modelos/trellis-masculino/`) com esqueleto feito por código (`escritorio/boneco-trellis.js`, ligado em `personagem.js` por `MODELOS_TRELLIS`). Poses: sentado, digitando, em pé, andando. Para trocar mais agentes: gerar o GLB no TRELLIS (`trellis-community-trellis.hf.space`), pôr em `modelos/` e listar em `MODELOS_TRELLIS`. Página de teste: `/teste-trellis.html`. Meshy foi descartado (download com esqueleto é pago). Backup anterior: `escritorio/antigo/personagem-antes-trellis.js`.

## Barra de progresso (anel sobre a cabeça no Escritório 3D)
Quando um agente trabalha, aparece um anel circular sobre a cabeça dele que enche no sentido horário. Arco **sólido** = progresso REAL (etapas reportadas); arco **tracejado com "≈"** = ESTIMATIVA pelo tempo (média das execuções passadas do agente; nunca passa de 95% até o "terminou"; se demorar mais que o normal, pulsa e avisa). Para ser real, quem trabalha (ou o gerente que delegou) informa cada etapa concluída:
`node escritorio/progresso.mjs <slug> <feito> <total> "<etapa>"` (ex.: início `progresso.mjs especialista-frases 0 5 "minerando"`, depois `1 5 ...`, `2 5 ...`) ou `progresso.mjs <slug> --pct 40 "<etapa>"`. Ao terminar a tarefa o anel fecha em 100% com ✔ sozinho (vem dos ganchos). Detalhes e limites: `escritorio/LEIA-ME-PROGRESSO.md`.

## Nomes dos agentes e tarefa ao lado do anel (13/11/2026)
- **Nomes:** cada agente tem um nome de pessoa em `escritorio/nomes-agentes.json` (`{"slug": {"nome": "Marina", "apelido": "opcional"}}`). Para trocar, edite o arquivo e recarregue a página. O apelido, se existir, aparece no lugar do nome. Agente que não estiver na tabela usa o cargo. A etiqueta mostra o NOME em destaque e, embaixo, o cargo e o status; o nome também aparece na lista, no painel de detalhe, no feed, no aviso do modo "Assumir o Gerente".
- **Tarefa ao lado do anel:** quando o anel está visível, um balão escuro ao lado dele mostra "tarefa · etapa" (até ~50 caracteres, 2 linhas, corta com "…"; passe o mouse para ver inteiro). A tarefa vem do `description` que o gerente passa ao chamar o agente (gancho `hook.mjs`, campo `desc`, máx. 80 caracteres; para o gerente é o início do pedido do CEO). A etapa vem de `progresso.mjs`. Ao terminar, o balão mostra "✔ concluído" por ~4 s e some junto com o anel.
- **Regra para todos os agentes e para o gerente:** ao delegar, escreva um `description` curto e claro (ele vira o texto do balão) e reporte cada etapa com `node escritorio/progresso.mjs <slug> <feito> <total> "<etapa curta>"`.

**Personagens Pixar das folhas do CEO (13/11/2026):** `?bonecos=pixar` carrega TRELLIS das 4 folhas (`escritorio/modelos/entradas-trellis/pixar-*.png`; GLBs em `modelos/trellis-<nome>/`). Só o Noah (especialista-instagram) está pronto; Nunu (editor-de-video), mulher (web-designer) e barba (desenvolvedor) esperam a cota do TRELLIS (libera ~14/11 16:15) — sem o GLB o agente cai no cartoon. Mapa e juntas em `MODELOS_PIXAR` (`personagem.js`); comparação em `escritorio/comparacao/pixar-lado-a-lado.html`.

`conhecimento/premiere-legendas-e-destaques.md` (CEO, 17/11/2026) — edição no Adobe Premiere: destaques de frase com modelos de gráficos (.mogrt) e legenda pelo painel "Legendas" (transcrever → efeito → fonte Helvetica Neue, padrão). Responsáveis: `editor-de-video`, `editor-de-palestras`, `editor-viral-podcast`.

`conhecimento/fluxo-de-edicao-8-etapas.md` (CEO, 17/11/2026) — fluxo de edição em 8 etapas do Lucas Leite (iniciar → preparar → cortes → motion-mapa → assets → motion-render → câmera → sfx), princípios (etapa travada, estado em `_CLAUDE/projeto.json`, caderno de aprendizados, ofício separado de gosto) e guias completos em `conhecimento/fluxo-de-edicao/`; skill `/fluxo-de-edicao` instalada. Responsáveis: `editor-de-video`, `editor-de-palestras`, `editor-viral-podcast`.

## Pastas de trabalho só no HD 1TB (CEO, 30/11/2026)
As pastas `agencia-*` (5empresas, bostom, carro, estilo-r07qxo, organico, palestras, podcast, youtube) saíram de `~/Movies` e ficam em `/Volumes/HD 1TB/Agencia IA Dream/`. Toda pasta nova desse tipo é criada ali, nunca em Filmes nem em outro lugar do Mac. O HD é exFAT e está quase cheio: antes de um trabalho grande, conferir o espaço (`df -h "/Volumes/HD 1TB"`) e avisar o CEO se não couber. Exceção técnica: o Edits só exporta dentro de `~/Movies`; exportar, copiar para o HD e tirar a cópia do Mac.
