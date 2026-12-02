---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, instagram]
criado: 2026-11-11
atualizado: 2026-11-11
resumo: Muitas leituras seguidas no Instagram dão erro 429; minerar em lotes pequenos com pausa
---
# Mineracao no Instagram com limite 429

Ler métricas pelo og:description e pela grade /reels/ do perfil, sem login extra e sem interagir.

- 18/11/2026: chamar a API interna do Instagram por JavaScript (`/api/v1/users/web_profile_info`) foi BLOQUEADO pelo classificador ("Unauthorized Access"); para seguidores/bio usar o texto da própria página do perfil (`main.innerText`) e as views no mosaico da aba `/reels/`. Abas abertas em segundo plano levam ~8–10 s para renderizar o mosaico. As "sugestões de contas parecidas" (botão ao lado de Enviar mensagem) ajudam a achar perfis similares sem seguir ninguém.

Projetos: [[Agencia IA Dream]]

- Limite de métricas (12/11/2026): na tela do Reel só aparecem curtidas, comentários e reposts; views e compartilhamentos vêm dos dados internos da página, e o acesso pode ser negado a subagentes — nesse caso a validação completa depende de o CEO liberar a leitura ou aprovar frases autorais sem métrica.

- Leitura de métricas (12/11/2026, CEO liberou): navegar até `/reels/<código>/` e ler `comment_count`, `like_count`, `reshare_count` no HTML da página — o 1º valor encontrado pode ser de outro objeto; validar contra a contagem na tela. `fetch()` do HTML não traz esses dados. Busca de frase longa dá "Nenhum resultado"; usar termos curtos.
