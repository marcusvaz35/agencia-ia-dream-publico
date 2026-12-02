---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao, culto, igreja, pregacao, legenda, transicoes, editor-de-video]
criado: 2026-11-22
resumo: Como editar corte de CULTO/pregação igual às 2 referências do CEO — trecho contínuo gancho→antítese, troca de câmera na palavra de impacto, legenda A (blocos Helvetica + "Não" gigante atrás da pessoa + cartão branco/vermelho) ou B (Playfair 1 palavra com mescla Diferença), pisca negativo, mergulho no branco, vazamento de luz, trilha + SFX a −14 LUFS; ferramenta HyperFrames
---
# Edição de culto em igreja (referências do CEO)

- **Pedido do CEO (22/11/2026):** acrescentar ao editor de vídeo 2 referências de edição de culto. Estudar:
  - como é feito o corte;
  - que palavras impactam;
  - efeitos, transições e o jeito que a legenda aparece;
  - usar a melhor ferramenta para ficar igual.
- **Guia completo:** `conhecimento/edicao-culto-igreja.md`. Referências e quadros de estudo em `conhecimento/referencias-video/culto/`. Ligado em `.claude/agents/editor-de-video.md`, `editor-de-palestras.md` e `CLAUDE.md`.
- **Corte:** um trecho só e contínuo, de 30 a 65 s. Começa na quebra de crença ("a maior mentira…") ou numa pergunta ao público ("aqui tem alguma grávida…?"). Termina na antítese ("Deus não pula processos. Você é quem pula."). A câmera troca a cada ~2 a 6 s, no fim de frase ou na palavra de impacto.
- **Palavras que impactam:**
  - choque (mentira, anticristo, abortar);
  - "Não!" repetido para derrubar frases da cultura;
  - "você" e "Deus";
  - pergunta que o público faria;
  - metáfora do dia a dia.
- **Legenda A (ref 1):**
  - Helvetica Neue Bold apertada, palavras que entram desfocadas e se acumulam em blocos;
  - o 1º "Não" é gigante, atrás da pessoa, com pisca negativo;
  - cada "Não" amarelo seguinte é um CICLO DE 8 FONTES, cada uma por 2 quadros (~0,53 s), sempre na mesma ordem:
    - Helvetica Bold → Playfair itálico → Bodoni pequeno → Anton → Archivo Expanded Black → SignPainter grosso → pixelado → Marker Felt;
    - amarelo #FDC900;
  - a frase do inimigo em cartão branco com texto vermelho, entrando por mergulho no branco de 6 quadros.
- **Legenda B (ref 2):** Playfair Display Bold, uma palavra por vez com troca seca, branca com mescla **Diferença**, por isso muda de cor com o fundo.
- **B-roll (ref 2):** imagem literal da palavra (ultrassom, bebê em moldura arredondada), com vazamento de luz de ~8 quadros na entrada e na saída.
- **Som (medido):** as duas têm trilha por baixo da voz (~120 e ~94 BPM), impacto antes do 1º "Não", whoosh nas transições, riser antes da frase final e sub drop na antítese, tudo a −14 LUFS.
  - É **diferente da palestra**, que segue sem trilha e sem efeito ([[Palestras so legenda e com contexto]]).
  - **Confirmado pelo CEO (22/11/2026):** o culto leva trilha e efeitos sonoros, igual às referências ("Pode, igual às refs").
- **Ferramenta decidida:** HyperFrames + ffmpeg (skill editor-video). Ela reproduz tudo por código: recorte da pessoa para texto atrás, CSS mix-blend-mode difference, blur GSAP e blocos `light-leak`/`flash-through-white` do registry.
  - CapCut não está instalado e não tem automação.
  - Premiere/After 2027 ficam só para acabamento manual.
- **Fonte larga:** Archivo, licença OFL, baixada com OK do CEO em 22/11/2026. Instalada em ~/Library/Fonts e guardada em `ferramentas/fontes/archivo/`.
- **Pendências do CEO:**
  - logo da igreja para o final;
  - se o culto vem com uma câmera ou várias.

Relacionados: [[Editor de palestras - cortes de impacto]] · [[Legenda e insercoes profissionais nas palestras]] · [[Artes de telao da igreja]]
Projetos: [[Agencia IA Dream]]

## Referência 19 (@r07qxo, 29/11/2026) — 3ª referência de culto
- Abre na frase de impacto: palavra em letra de pincel creme escrita letra por letra sobre o pregador desfocado que entra em foco, depois a frase grande ATRÁS da cabeça com complemento pequeno em cursiva.
- Uma citação em máquina de escrever (American Typewriter, palavra-chave em negrito, digitada); legenda corrida pequena sem serifa no centro; ano/palavra solta grande com reflexo espelhado.
- ~40% do tempo é PLATEIA reagindo (choro, mãos levantadas), cortes de 1–2 s; cor quente de cinema; fecha com film burn. Trilha épica por baixo o tempo todo.
- Pedido do CEO: 3 cortes iguais a ela, SFX só da pasta "efeitos sonoros pro claud", Magnific liberado com custo e OK.
- **CEO, 29/11/2026:** "durante o louvor tem algumas cenas de público, acrescente essas cenas como na referência" — nos cortes de culto, intercalar planos da PLATEIA do próprio culto (louvor e ministração), em cortes de 1–2 s na batida da fala, como a ref 19.
- **Correção do CEO no mesmo dia (29/11/2026):** plateia só em alguns momentos — o pastor é o principal (ver [[Pastor e o principal nos cortes de culto]]).
- **Kit reaproveitável (29/11/2026):** os scripts do estilo ref 19 (base 9:16 da live, recorte da pessoa, frases atrás da cabeça, máquina de escrever, plateia, mixagem com os 3 sons da "so use esses", film burn) ficaram em `entregas/culto/2026-11-29-pr-thiago-arquitetura-de-um-legado/_CLAUDE/kit/` (`rodar_corte.sh`), com o plano de cada corte ao lado.
- **29/11/2026, pregação "Cegueira espiritual" (bruto de 43 min em 1920x1080):** referência enviada = a própria Ref 1 (md5 igual ao `ref-culto-1.mp4`), então o estilo A já estava medido. Escolha dos trechos pelo arco da Ref 1: quebra de crença ou pergunta ao público → repetição → virada → antítese final ("Você sabe de tudo. Você só não faz." / "Tem gente hoje sendo discipulada pelo GPT." / "eu não entro em casa suja").
- **Molde do estilo Ref 1 (29/11/2026), ~20 min por corte:** `entregas/culto/2026-11-29-pr-thiago-cegueira-espiritual/_CLAUDE/kit/` (um `plano.py` por corte, `LEIA.md`, `rodar.sh <corte> 1 draft` e depois `4`), com o plano de cada corte ao lado. Faz gancho em blocos, gigante atrás da cabeça com pisca negativo, ciclo de 8 fontes, cartão branco/vermelho, palavras espalhadas, trilha −19 dB e fim seco.
  - Falhas conhecidas: (1) conta cada palavra uma vez só, então um cold open repetido fica sem texto na 2ª vez (`_work/remendo.py` do corte 2); (2) o recorte da pessoa pode pegar pedaços de letra do telão perto do corpo (`_work/limpar_recorte.py` do corte 2); (3) não mede a margem dos BLOCOS do gancho; (4) em CAMERA, zoom 0,75–0,80 só durante os gigantes, para a cabeça não cobrir palavra.
  - Conferência do gerente que achou defeito que o portão não acusou: ampliar 4–6 quadros de cada frase grande e ler as palavras com a cabeça por cima + procurar sobra do telão na borda da pessoa.
- **01/12/2026, molde Ref 1 COM som:** o kit ganhou os 3 sons da "so use esses" nos elementos que entram (riser antes de gigante e cartão, clique em cada linha, film burn nas viradas) e o film burn em vídeo. Fica em `entregas/culto/2026-12-01-pr-thiago-limpe-sua-atmosfera/_CLAUDE/kit/`. Três cortes em cerca de 1 h 20, com a transcrição de 1 h de pregação em 7 min.
- **Escolha dos trechos que funcionou:** demonstração com objeto (o copo), repetição com antítese ("não é opção") e verdade dura do dia a dia ("nem deveria mais responder o WhatsApp"), cada um com gancho que já dá o contexto.

