---
tipo: stack
projeto: Agencia IA Dream
---
# Canal YouTube — Histórias que Ninguém Conta
- Canal do agente `especialista-youtube` (Caio): @HistóriasqueNinguémContaHC (definido pelo CEO em 16/11/2026).
- Acesso: logado no perfil do Chrome "Marcus • Trabalho" (Mac). Usar sempre esse perfil via extensão Claude in Chrome; CEO autorizou abrir o perfil mesmo fechado.
- Cuidado: o Chrome conectado em 16/11 estava em outro perfil (canal "Marcus Alves"); conferir o canal antes de qualquer ação. Só leitura até o CEO liberar; upload só privado.
- Pendente: extensão Claude instalada no perfil "Marcus • Trabalho". Ver [[Agencia IA Dream]].
- Perfil do Chrome: pasta `Profile 10` (nome "Trabalho"); abrir com `open -na "Google Chrome" --args --profile-directory="Profile 10" <url>`. Não confundir com o outro "Trabalho" (Profile 15) nem com o Default. Descobrir perfis: Local State do Chrome (info_cache).
- DECISÃO 16/11/2026: extensão no perfil Trabalho exigiria plano próprio, então o agente não usa esse perfil. Pesquisa pelo Chrome Default (leitura); o CEO sobe e agenda os vídeos; o agente entrega o pacote de publicação pronto.
- Voz do canal (aprovada 16/11/2026): Lax Whisper, ElevenLabs Eleven v4, plano Creator (licença comercial; 121.002 créditos/mês, renova dia 3). Créditos acabam rápido: 1 crédito por caractere; conferir saldo em elevenlabs.io/app/subscription antes de gerar vídeo inteiro.
- ATUALIZAÇÃO 16/11/2026: voz do canal passa a ser Gemini TTS pelo AI Studio (voz Riko; CEO tem créditos no Google); ElevenLabs/Lax Whisper (v4) fica como reserva até renovar em 3/12.
- EP-0001 Tromelin montado (16/11/2026): entregas/youtube/episodios/EP-0001/render/ (final 697 MB sem legenda queimada, SRT, prévias). Pipeline que funcionou: narração Gemini TTS por blocos → whisper por palavra → imagens (AI Studio + Gemini web) com zoom/Ken Burns → render em segmentos (sobrevive a queda de sessão) → conferência por folha de quadros. portao.py é só para Reels (−14 LUFS/sem pausas); para YouTube longo usar checagens próprias (−16 LUFS, pico ≤ −1 dBTP).
