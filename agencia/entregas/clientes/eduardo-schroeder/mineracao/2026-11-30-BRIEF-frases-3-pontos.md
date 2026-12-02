# Briefing: minerar frases das 18:00 com os 3 pontos (CEO, 30/11/2026)

Palavras do CEO: "não é pra mudar o texto, a frase minerada é pra usar a mesma frase… quero frases que gere impacto e faça a pessoa refletir ou sentir algo… faz o empresário refletir sobre o negócio dele… ponto em comum (coisas que todo mundo que ler vai saber o que é), algo novo (trazer aquela mensagem de uma forma que destrave a cabeça ou desperte um insight), emoção (se a mensagem não gera emoção ninguém compartilha). Busque essas mensagens."

## Ler antes
`conhecimento/frases-tres-pontos.md` (a regra e o modelo) · a imagem `clientes/eduardo-schroeder/referencias/frase-1800-estilo-empresario/ref-6-marcas-conhecidas-deu-certo.webp` · `conhecimento/mineracao-viral.md` seções 3 a 5 · o que já foi usado: `mineracao/textos-1800/`, `2026-11-29-frases-1800-*.md`, `calendario-agendado.md`.

## Entregar: 12 posts, em 2 grupos
- **Grupo A (8): lista com ponto em comum + fecho** no formato do modelo: "já percebeu que…", "já reparou…", "ninguém te contou…", marcas/empresas/dinheiro/tempo/filhos/pais/comportamento de cliente, cada item com o porquê. Pode ser Reel de texto sobre vídeo, cartão ou carrossel de texto (a 1ª tela já tem que ter a mensagem).
- **Grupo B (4): frase curta** (até ~45 palavras) que tem os 3 pontos e faz o dono de negócio refletir ou sentir.
- A força tem que estar no TEXTO ESCRITO na tela. Fala, podcast, esquete e piada visual não entram.
- Números: buscar ≥ 1 mi views; aceitar abaixo só com envios altos (≥ 20 mil) ou ≥ 50 mil curtidas. Dizer sempre o que foi lido e o que não deu para ler. Ordenar por envios.
- Brasileiros, sem gente muito famosa, um post por criador. Ler os comentários de CADA um (o que a pessoa sentiu; hate ou "isso é mentira" = descartar).
- Fato sobre marca dentro do texto: marcar "a conferir" e checar na web os principais. Se for falso, descartar e dizer.

## Passo 0 (rápido, vale ouro)
Abra o perfil @schroedereduardo em modo leitura e anote os 5 posts de frase das 18:00 (texto sobre vídeo, desde 11/11) com mais views e envios, e os 3 piores. Diga o que os melhores têm em comum pelos 3 pontos. Verifique se a lista do print ref-6 já foi postada e quanto deu.

## Como registrar cada post
- **Print do original** (a tela do post com o texto legível): salvar com `save_to_disk` e copiar para `entregas/clientes/eduardo-schroeder/mineracao/2026-11-30-prints-3-pontos/NN-perfil.jpg`. O print é o que o CEO vai ler.
- **NÃO transcreva o texto inteiro no relatório nem na sua resposta.** Escreva só o começo (no máximo 10 palavras), o resumo da ideia com as suas palavras, link, perfil, data, views, curtidas, comentários, envios, nota dos 3 pontos (0–3 cada, com uma linha de motivo), o que os comentários mostram e autoria (dono identificado / circula sem dono / ditado / versículo). Se a mesma frase aparece em vários perfis, diga quantos e qual o mais antigo que você achou.
- Arquivo: `entregas/clientes/eduardo-schroeder/mineracao/2026-11-30-frases-3-pontos.md` + folha com os prints lado a lado numerados (`folha-grupo-a.jpg`, `folha-grupo-b.jpg`, texto legível; ffmpeg daqui não tem drawtext: use Pillow via `uv run --directory ~/.claude/skills/editor-video python`).

## Regras de acesso
- Instagram só em leitura, no Chrome do Mac, na SUA aba (crie uma; a aba de outro agente fica intocada). Nada de curtir, comentar, seguir, salvar, baixar ou chamar API interna.
- **Outro agente está usando a mesma conta agora.** Ande devagar: ≥ 10 s entre páginas. No primeiro 429, pare 15 min; no segundo, entregue o que tem.
- Login, captcha ou bloqueio: não contornar; parar e avisar.
- Também vale buscar fora (WebSearch: Threads, Pinterest, TikTok, LinkedIn públicos) para achar textos; o número só vale se for lido na página do post.
- Nada vira vídeo e nada é agendado. Não escreva no cofre. Feche a sua aba no fim.
- Progresso: `node escritorio/progresso.mjs especialista-frases <feito> 5 "<etapa>"`.
