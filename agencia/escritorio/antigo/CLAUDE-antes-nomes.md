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
- `clientes/<nome>/FICHA.md` — ficha de cada cliente da Agência (quem é, canais, o que fazemos, objetivo). Trabalho para um cliente: ler a ficha dele em vez de (ou além de) `PROJETO.md`, e salvar em `entregas/clientes/<nome>/`. Cliente atual: `clientes/eduardo-schroeder/`.
- `conhecimento/mineracao-viral.md` — como minerar frases e vídeos virais (critério mínimo: ≥ 1 mi views, ≥ 5 mil comentários, ≥ 130 mil compartilhamentos), conferir métricas e registrar.
- `conhecimento/padroes-da-empresa.md` — níveis de evidência (FATO / ESTIMATIVA / HIPÓTESE), formato padrão de entrega, checklist universal e passagem de bastão entre agentes.
- `conhecimento/edicao-video.md` — base do `editor-de-video` (Reels virais, legendas, tela dividida, cor, Premiere/After/IA). O motor de edição é a skill `editor-video` (EDIT IA PRO), instalada em `~/.claude/skills/editor-video`; pacote com exemplos em `/Users/marcusbrito/EDIT-IA-PRO`.
- `conhecimento/referencias-2026.md` — práticas atuais pesquisadas (Meta, Google, Instagram, impostos, OWASP, LGPD) com fontes e data. Conferir na fonte oficial antes de decisões que dependam delas.

## Escritório 3D
`escritorio/` mostra os agentes num escritório 3D no navegador. Rodar com `node escritorio/servidor.mjs` e abrir http://localhost:5173 (ou pelo preview "escritorio" em `.claude/launch.json`). Ele lê `.claude/agents/` a cada recarregamento, então agentes novos aparecem sozinhos. Cor/ícone de cada agente ficam em `PERFIL` (topo de `escritorio/escritorio.js`); a aparência dos personagens em `VISUAL` (`escritorio/personagem.js`; modelos CC0 Quaternius em `escritorio/modelos/`).
**Planta atual (Fase 1 refeita em 13/11/2026 após reprovação do CEO; `escritorio/mundo.js`, `escritorio/LEIA-ME-FASE1.md`, `escritorio/INVENTARIO-REFERENCIA.md`, comparações em `escritorio/comparacao/`):** UM andar de 36 x 22 m, noite quente, vista aérea orbital. Cômodos PEQUENOS e fechados: fundo = Reunião | Gerência (TV de 100" do Segundo Cérebro) | Arquivo; corredor de vidro com persiana e tapete vermelho; meio = Sala de apoio | Lounge (2 sinucas, pebolim, sofás) ; frente = Cozinha | Banheiros/Depósito | Recepção (placa "AGÊNCIA IA DREAM"); metade direita = Salão com 3 bancadas e telão. 17 portas que ABREM SOZINHAS quando alguém chega perto (vidro de correr e madeira com giro), inclusive para o gerente controlado. Móveis: geometria própria + Kenney Furniture Kit CC0 (`escritorio/modelos/pacotes/`, licença em `LICENCAS.md`). Botões/teclas 1–7 voam a câmera; `?parado` desliga o giro, `?rapido` encurta os passeios. Agentes sentam nas baias e só levantam após MUITO tempo parados; "🎮 Assumir o Gerente" (3ª pessoa) continua. Rotas = rede de pontos em `mundo.js` (`rota()`). Falta: teto, personagens low-poly + etiquetas (Fase 2), modo 1ª pessoa/painéis/chat (Fase 3). Versões anteriores em `escritorio/antigo/` (`*-fase1-reprovada.*`, `*-v4-*`, `*-v3-predio.js` — prédio de andares, o CEO NÃO gostou).
Status ao vivo: os ganchos (hooks) em `.claude/settings.json` rodam `escritorio/hook.mjs`, que anota em `escritorio/eventos.jsonl` quando o CEO faz um pedido, quando um agente recebe uma tarefa e quando termina. A página consulta `/estado` a cada 2 segundos. Os ganchos só valem em sessões do Claude Code abertas depois que eles foram configurados.

## Vídeos prontos
Todo vídeo finalizado pelo `editor-de-video` é avisado ao CEO com `node ferramentas/video-pronto.mjs "<vídeo>" "<cliente>" "<horário/tipo>" "<descrição>"`: cópia em `VIDEOS-PRONTOS/AAAA-MM-DD/`, linha na lista `PARA-APROVAR.md` do dia, notificação no Mac e aviso no feed do escritório 3D.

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

**Personagens Pixar das folhas do CEO (13/11/2026):** `?bonecos=pixar` carrega TRELLIS das 4 folhas (`escritorio/modelos/entradas-trellis/pixar-*.png`; GLBs em `modelos/trellis-<nome>/`). Só o Noah (especialista-instagram) está pronto; Nunu (editor-de-video), mulher (web-designer) e barba (desenvolvedor) esperam a cota do TRELLIS (libera ~14/11 16:15) — sem o GLB o agente cai no cartoon. Mapa e juntas em `MODELOS_PIXAR` (`personagem.js`); comparação em `escritorio/comparacao/pixar-lado-a-lado.html`.
