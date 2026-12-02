---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, frases, instagram, eduardo, empresario, legibilidade]
criado: 2026-11-29
atualizado: 2026-11-30
resumo: Desde 29/11/2026 as 18:00 do Eduardo são frases de EMPRESÁRIO (vida real, verdade crua, ironia, identificação) em letra grande 96–64 px, centralizada, com sombra e dentro da margem do Instagram, sobre vídeo de vida real dele — substitui o texto longo de lista
---
# Frase de empresário nas 18:00

- **Pedido do CEO (29/11/2026), com 5 prints de referência** (guardados em `clientes/eduardo-schroeder/referencias/frase-1800-estilo-empresario/`): "as frases de 18:00 vamos mudar para algo mais assim nesse sentimento e contexto, minere frases no mesmo contexto e use essas que já enviei; o preenchimento das frases tem sempre que ficar bem visível, não pode ficar fontes pequenas e respeita a margem do Instagram pra palavra não ficar cortada".
- **O sentimento das referências:**
  - "Ser empresário é glamuroso até você ser um";
  - "o maior patrimônio do negócio é a tua cabeça";
  - "nunca subestime um empreendedor de 30 e poucos anos";
  - "são ossos do ofício";
  - "sinceridade brutal… sou uma companhia agradável".
  - Em resumo: a vida real do dono de negócio, com verdade crua, ironia e o "sou eu" que faz marcar o amigo.
- **Formato:**
  - 1 a 3 blocos curtos (~15–45 palavras), na voz do Eduardo; as frases das referências são reescritas.
  - Letra branca, em negrito, centralizada, com sombra escura (contorno desfocado), sempre de 96 a 64 px.
  - Zona segura: x 140–940 e y 300–1450.
  - Vídeo de vida real do Eduardo (jatinho, academia, reunião, restaurante), escurecido em 0,28 e em loop de 5–10 s.
  - Na ref 4 do CEO as palavras encostavam na borda: é o exemplo do que NÃO fazer.
- **Ferramenta:** `ferramentas/frase-sobre-video.py --empresario <txt>`. Ela avisa quando a frase não cabe com 64 px; aí é preciso encurtar.
- **Prévia de 29/11:** 94 px e 76 px; a amostra está em `entregas/clientes/eduardo-schroeder/videos/2026-11-29-frase-1800-teste-estilo/`. Esperando o OK do CEO no visual.
- **Cuidados de imagem:** "falta de paciência com pessoas" soa mal para um líder, citar marcas (Monster, Claude) não combina, e nada pode virar promessa de riqueza.
- Substitui [[Texto longo nas 1800]] e vale junto com [[Texto maior nas frases 0600 e 1800]]. Ver [[DNA das frases virais do Eduardo]] e [[Agencia IA Dream]].
- **1ª mineração (29/11/2026):** 15 frases (5 das refs reescritas + 10 mineradas) em `entregas/clientes/eduardo-schroeder/mineracao/2026-11-29-frases-1800-estilo-empresario.md`. Estão esperando a aprovação do CEO.
  - **Nenhuma bate o critério de frases** (1 mi views / 5 mil comentários / 130 mil envios). Nesse nicho o melhor é ~16,6 mil envios.
    - A maioria vem de cartão de texto (foto), que não mostra views nem envios.
    - A exceção é a frase da ref 2 ("glamuroso até você ser um") repostada sobre o vídeo de @midocesconfeitaria: 229 mil curtidas e 65 mil envios.
  - **Pendentes com o CEO:** régua menor para o nicho, se aceita frase vinda de cartão ou legenda, se o Eduardo "treina de madrugada" e se usa "mais de 2 mil franquias vendidas" (número da bio).
- **Rodada 2 (29/11/2026):** 9 frases novas (meta 10) em `entregas/clientes/eduardo-schroeder/mineracao/2026-11-29-frases-1800-rodada-2.md`.
  - Os perfis que rendem são pequenos negócios BR (atacadista, confeitaria, variedades), com cena de humor ou vídeo com texto.
  - A melhor, @coferatacadista (1,2 mi curtidas, 8,3 mil comentários, 297 mil envios), passa no critério de comentários e envios; as views não foram conferidas.
  - Posts de 2023 e 2024 mostram envios baixos porque o Instagram só passou a contar envios depois.
  - O que tem número alto nesse tema quase sempre é fala ou esquete, não frase. Por isso fica difícil chegar a 10.
  - Pendente com o CEO: quais das 24 (15 + 9) viram vídeo.
- **Vídeos da rodada 2 (29/11/2026, o CEO aprovou "Todas as 9"):** `entregas/clientes/eduardo-schroeder/videos/2026-11-29-frases-1800-rodada-2/` (`18h-01…09.mp4` + textos/).
  - Letra de 82–94 px, duração = palavras/3 + 2 s (9–14 s), escurecer 0,28, música Sparks pelo `adicionar-musica.sh` (−13 a −14 LUFS).
  - Fundos de vida real do Eduardo: escritório, restaurante, reunião, academia e poltrona.
  - Registrados no PARA-APROVAR. Não agendados (18:00 ocupado até 01/12).
- **30/11/2026:** rodada 2 (9 frases) programada de 02 a 10/12; rodada 3 (7 frases, letra 78–90 px) esperando OK para 11–17/12.
  - Volume: o `adicionar-musica.sh` pode sair até 1,4 dB acima do alvo em vídeo curto (chegou a −12,6 LUFS). Medir e baixar para −14 antes de entregar.
  - Conferir o 1º quadro: o fundo `reacao 1.MP4` começa preto e vira a capa no Instagram.
- **30/11/2026, mudou:** o texto não é mais reescrito "na voz do Eduardo". Vale [[Frase minerada igual e com os 3 pontos]]. Da rodada 3 (7 frases) nenhuma foi usada.
