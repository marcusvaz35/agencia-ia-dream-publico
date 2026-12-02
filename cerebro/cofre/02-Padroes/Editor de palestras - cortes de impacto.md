---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [editor-de-palestras, cortes, cinematografico, agente]
criado: 2026-11-12
resumo: Novo agente editor-de-palestras — corta palestras quase em tempo real no estilo cinematográfico das referências do CEO; sem efeitos cômicos/alegres; análise quadro a quadro em conhecimento/edicao-palestras.md
---
# Editor de palestras — cortes de impacto

- Pedido do CEO (12/11/2026): agente sênior que recebe a palestra gravada e devolve o corte pronto para aprovar/postar, quase em tempo real, "igual" a 2 referências (`conhecimento/referencias-video/palestras/ref-palestra-1.mp4` 66 s e `ref-palestra-2.mp4` 26,5 s, 720x1280, 30 fps).
- Regras do CEO: gancho forte, headline forte, inserções; clima CINEMATOGRÁFICO de impacto — trilha com peso/emoção, efeitos sonoros que prendem e seguem a mesma linha; PROIBIDO efeito cômico/alegre; rápido (do arquivo ao vídeo em minutos).
- Arquivos: agente `.claude/agents/editor-de-palestras.md` (também no gerente e em `PERFIL`/`VISUAL` do escritório 3D, cor #0f766e, 🎤); receita/checklist em `conhecimento/edicao-palestras.md` (análise feita pelo editor-de-video; em andamento ao registrar). Diferente do [[Editor Viral AI - inteligencia do editor de podcasts]] (podcast, base visual caixa branca/legenda 1 palavra): palestra segue as referências, mais cinematográfica.
- Cada novo agente: ver [[Como adicionar agente na agencia]].

Projetos: [[Agencia IA Dream]]

## Resultado da análise (12/11, ~22h) — `conhecimento/edicao-palestras.md`
- Referência 1 (66 s): entrevista em cafeteria, 19 planos (~3,3 s cada), tela dividida 50/50 em ~60% do tempo, 3 inserções (2 cartões creme com lettering de caneta/pincel + B-roll de mãos em oração com miniatura redonda). Referência 2 (26,4 s): palestra ao vivo, câmera em movimento, cor teal + laranja escura. Clarão amarelo-laranja de ~0,1 s (3 quadros) entre ideias, corte no pico (6 no v1, 4 no v2); v2 termina no clarão (loop).
- Regras de ouro: frase de maior impacto abre (primeiros ~3 s) e volta/fecha; headline 3 linhas, caixa branca arredondada, texto preto negrito, presente desde o quadro 0 sem animação e sai no 1º corte; zero silêncio ≥0,12 s e sem muletas; voz ~−14 LUFS comprimida; plano muda a cada 3–5 s, inserção a cada ~20 s ligada à palavra dita; legenda sem caixa que cresce com a fala (2–5 palavras), destaque em serifa negrito; lettering da palavra-chave com elipse (JESUS) 2,5D; sem emoji/sticker/logo/CTA/glitch/transição de slide.
- Áudio (medido, não ouvido): sem trilha detectável nas referências; só 1 som projetado (varredura 3–9 kHz em 1,0–2,7 s + batida 20–100 Hz em 2,75–3,4 s, 5–7 dB acima da voz, após o 1º clarão). Receita de trilha de peso (22–24 dB abaixo da voz, ducking 3 dB) é PROPOSTA do editor, precisa de OK do CEO.
- Incertezas: headline da referência começa em y 170 (acima da zona segura de 230) × padrão do carro (altura do peito); fontes aproximadas; origem do B-roll/clarão desconhecida. Fluxo rápido realista 10–20 min (ESTIMATIVA) — falta criar 6 scripts (ingestão, headline PNG, legenda crescente, clarão, áudio, entrega) e banco de sons livres.
- Pendentes do CEO: posição da headline, trilha (receita do editor × músicas dele), Apple ID/iCloud + OK do vigia ([[Fluxo celular para editor de palestras]]).

- Regra do CEO (12/11, noite): TODO corte tem GANCHO (0–3 s) → CONTEXTO (~3–20 s, só o essencial) → IMPACTO (frase final/virada) e é feito para viralizar; precisa de motivo para compartilhar/comentar/salvar; 20–60 s. Se a gravação não sustenta isso, o editor avisa com franqueza o que falta e propõe o melhor corte — não entrega corte morno; nunca promete viralização nem inventa métricas. Gravado em `.claude/agents/editor-de-palestras.md` e `conhecimento/edicao-palestras.md`.

- Decisão do CEO (12/11): HEADLINE do corte de palestra vai na parte de BAIXO, em caixa branca arredondada com texto preto negrito centralizado (até 3 linhas), borda inferior acima de ~y 1540 (1080×1920), centralizada, do quadro 0 até o 1º corte (~3 s); substitui a posição da referência (topo). Legenda não colide com a headline. Gravado no agente e em `conhecimento/edicao-palestras.md`. Pendentes: trilha (receita do editor × músicas do CEO) e vigia iCloud.

- 1º teste real (12/11, noite): `A001_11101447_F684.mov` (4K horizontal, 141 s). Brutos 4K/HEVC pesados: trabalhar em cópia/proxy no disco interno (`~/Movies/agencia-palestras/`) e renderizar só o final em 1080×1920. Resultado e tempos vão no RELATORIO ao lado do vídeo.

## 1º corte real entregue (12/11, ~23h) — `palestra-1-bilionario-de-novo` (Eduardo, "Escola do Franchising")
- 41 s, 1080×1920, 70 MB + leve 7,9 MB em `entregas/clientes/eduardo-schroeder/videos/2026-11-12/` (+ RELATORIO). Gancho: "Por que menos de 1% da população é bilionária?" com headline embaixo (caixa branca, 3 linhas, borda em y 1500); contexto: cartões creme "3%" e "SETE ANOS,"; impacto: "o bilionário era o bilionário de novo… o pobre era o pobre de novo" + clarão + sub-drop. 14 enquadramentos com push-in, sem silêncio ≥0,12 s, −14,6 LUFS. Trilha = drone grave sintetizado (−23 dB sob a voz, ducking 3 dB) + hit/whoosh/riser/sub-drop; PROVISÓRIA (CEO não escolheu). Não usou Sparks/In This Shirt (risco de direitos).
- Aprendizados: (1) o bruto A001_… do iPhone é VERTICAL 2160×3840 com rotação gravada no arquivo (ffprobe engana; proxy sai esticado) — ler a rotação (displaymatrix) antes de criar proxy; (2) tempo real ~35 min (meta 10–20): faltam scripts (ler rotação, rastrear rosto direto no proxy certo, render+áudio+mux em 1 comando; scripts de trabalho em `~/Movies/agencia-palestras/p1/work/`: render.py, audio.py, gfx.py); (3) conferir fatos ditos sem fonte antes de postar ("3% ganha mais de R$ 27 mil", "a cada 7 anos redividia a riqueza na Bíblia"); (4) gancho em forma de pergunta é mais fraco que frase de choque — avisar o CEO.
- Pendentes do CEO: aprovar corte e trilha; OK para o editor criar os scripts de velocidade; iCloud/vigia.

## v2 do 1º corte (12/11, ~00h) — `palestra-1-bilionario-de-novo-v2` (legenda/inserções profissionais)
- Legenda (medida na ref-3): sans geométrica branca ~44 px, blocos de 2–4 palavras com troca seca (sem fade nem "frase que cresce"), ~67% da altura (y ~1290); sobe para y ~1010 enquanto a headline está na tela. Nas inserções, legenda escura com a palavra falada sublinhada em azul.
- Destaques de palavra: palavra grande em itálico extra-pesado com gradiente/brilho, entrada blur→nítido com revelação esq→dir na palavra falada, saída seca. v2 usou 4 ("menos de 1%", "miséria", "Bíblia", "o pobre de novo") — a ref-3 tem só 2 em 83 s; em um quadro "miséria" (vermelho) cruza o rosto → sugerir reduzir para 2 e manter longe do rosto.
- Inserções (gramática do exemplo de gráficos): off-white com grade, etiqueta com quadradinho, título bold + 2ª linha serifa itálica azul, easing; "Somente 3%" = 100 bolinhas (3 azuis); "Sete anos" = 5 pílulas que igualam de largura. Difere da referência: sem rosto do narrador no rodapé, sem ícones desenhados em traço; fontes substitutas (Montserrat no lugar de Poppins; itálico digital); inserção em tela cheia 3–4 s.
- Ferramentas: `ferramentas/palestra/` (render2.py, audio.py, gfx2.py, `editar-palestra.sh` não testado como comando único); transcrição, escolha de trechos (a1.py) e rastreio de rosto (a2.py) ainda manuais; render ~4,5 min; docs atualizadas em `conhecimento/edicao-palestras.md`. Lição: parâmetros errados custaram 3 renders — validar legenda/posição em 1 quadro antes de renderizar tudo.
- Pendente do CEO: aprovar v2, reduzir destaques, trilha, fontes finais; fatos sem fonte a conferir. Relacionado: [[Legenda e insercoes profissionais nas palestras]].

## PADRÃO APROVADO (CEO, 12/11 ~00h30): o v2 é o modelo
- CEO viu `palestra-1-bilionario-de-novo-v2` ("bem melhor agora") e mandou guardar na memória do editor de palestras. Cópia de referência: `conhecimento/referencias-video/palestras/APROVADO-v2-bilionario-de-novo.mp4`; seção "PADRÃO APROVADO" adicionada a `.claude/agents/editor-de-palestras.md` (legenda ~44 px em blocos de 2–4 palavras com troca seca a ~67% da altura, sobe para y ~1010 com headline; poucos destaques em itálico extra-pesado revelando esq→dir sem cobrir o rosto; inserções na gramática do vídeo de gráficos que PROVAM a frase; mantém gancho→contexto→impacto, headline embaixo, −14 LUFS, trilha de peso). Interpretação: "bem melhor" = v2 do corte (se fosse o escritório, confirmar).

- Velocidade (12/11 ~01h): os vídeos de palestra serão editados e postados NA HORA do evento. Pedi ao editor meta ≤ 5 min (ideal 2–3) do bruto ao vídeo, num comando (`ferramentas/palestra/editar-palestra.sh <bruto> --modo rapido|completo`): proxy correto com hwaccel videotoolbox, transcrição rápida em paralelo, escolha de trecho em 1 passo, rastreio de rosto leve, encoder por hardware (h264_videotoolbox), render em 1 passada, pré-render paralelo de legenda/destaques/inserções, banco de sons pronto, versão leve na mesma passada. Entrada do material: AIRDROP do iPhone (cai em ~/Downloads) + aviso no chat; sem iCloud/vigia. Em andamento (benchmark no mesmo bruto A001_…F684.mov, baseline ~35 min).

## Só o conteúdo e gancho que se entende sozinho (CEO, 26/11/2026)
- Pedido do CEO no F712: "corte poderoso com gancho que faça sentido, retire a parte que ele fala da gravação e deixe só o conteúdo".
- Regra que fica: tirar do corte toda fala sobre a filmagem e o bastidor ("vou repetir porque estão filmando", brincadeira com quem filma, troca de nome do evento).
- O gancho precisa ser entendido por quem nunca viu o vídeo. Não pode ter pronome sem dono, frase pela metade nem contexto que só chega depois. A headline em caixa branca completa o sentido.
- Pode puxar a frase do fim para abrir, se ela for a mais forte e se entender sozinha. Exemplo: "O problema que você vive hoje, eu não sei qual é, mas alguém já viveu."
- Também saem críticas a terceiros, palavrão e linhas que confundem fora do contexto.
- Resultado: 47,9 s, entregue em cerca de 8 min pela mesma conversa do editor.
- (CEO, 26/11/2026, F723) Quando o CEO pede "deixe os participantes falando também":
  - a plateia entra no corte (pergunta → resposta → conclusão);
  - a voz dela sobe por trecho até o nível do palestrante;
  - ela entra na legenda;
  - fala incompreensível sai;
  - nunca nome, @ ou cargo de participante na tela.
- (27/11/2026) **Mesmo evento filmado por várias câmeras** (iPhone IMG_ e câmera A001_): antes de cortar, comparar a fala com os cortes já entregues do mesmo evento. O IMG_5290 repetia o trecho do F691, já aprovado. Avisar o CEO para não postar conteúdo repetido. Se aparecer o nome de alguém na fala (ex.: "Wilton"), isso ajuda a identificar quem fala e em qual perfil o corte sai, mas o nome sai do corte.
- (27/11/2026) **Como reconhecer quem fala nos cortes do evento X Franchise 5.0 e eventos parecidos:**
  - o **Wilton** (confirmado pelo CEO) é o homem de terno escuro, sem óculos, que media os painéis e conduz dinâmicas com a plateia (F723, F748);
  - o **Eduardo** usa óculos;
  - a convidada de terno lilás não tem o nome identificado e não aparece com nome na tela.
  - Corte do Wilton vai para `entregas/clientes/wilton-bezerra/`, com a legenda na voz dele.
- Momento de homenagem ou gratidão no palco (F753, 27/11/2026): o corte junta a fala de quem homenageia e a resposta do homenageado. Os nomes ditos de terceiros ficam fora. Número dito pelo convidado entra na legenda com "segundo ele". O convidado aparece sem nome na tela, e a autorização de imagem fica com o CEO.
- Bruto com piada ou crítica política (F755, 27/11/2026): o editor transcreve e para antes de cortar. Leva ao CEO as opções: não usar, corte curto sem a política ou, só com OK escrito do CEO, usar o tema político. Motivo: o playbook não usa tema político como gancho do Eduardo, e corte não leva crítica a terceiros.
- Maiúscula na emenda (F759, 27/11/2026): quando o corte emenda o começo de outra frase, a legenda da tela pode mostrar uma palavra com maiúscula no meio da frase (ex.: "linha reta, Tem"). Antes de entregar, conferir a legenda inteira e trocar só essas palavras. "Deus" e nomes próprios continuam com maiúscula.
- QR code e palestrante desconhecido (F768, 27/11/2026):
  - Evite os trechos em que um QR code do telão aparece legível, porque ele leva o público para o link de outra pessoa.
  - Palestrante que não é o Eduardo nem o Wilton:
    - o corte vai para `entregas/palestras/<data>-palestra-<id>/`;
    - a legenda fica em 1ª pessoa, sem nome nem @;
    - pergunte ao CEO quem é e para qual perfil vai.
- Palestrante que vende um serviço (F766, 27/11/2026): no corte fica só o conteúdo que ensina, por exemplo uma história real com virada ou um fato público, como as 45 classes de marca.
  - Saem a lista de clientes (nomes de pessoas e marcas, inclusive o Eduardo e a Cheirin Bão), os números da empresa dele e a oferta do serviço no fim.
  - Reordenar um bloco é aceito quando não muda o sentido e o relatório avisa a troca.
- História de luto ou de doença (CN Business Conf, 28/11/2026):
  - O editor deixa fora por padrão e só faz o corte com o OK do CEO.
  - Quando faz:
    - gancho respeitoso, com frase de sentido ou de fé, nunca a mais chocante;
    - sem detalhe médico desnecessário, sem promessa de cura e sem culpar terceiros;
    - sem o nome de quem faleceu;
    - destaques com palavras de sentido;
    - legenda acolhedora, sem chamada agressiva.
  - A autorização de imagem de quem conta fica com o CEO.
