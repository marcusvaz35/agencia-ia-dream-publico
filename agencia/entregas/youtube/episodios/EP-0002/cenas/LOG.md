# LOG das imagens — EP-0002 (Codex Gigas)
Data: 16–17/11/2026. 16 de 55 imagens geradas e conferidas; PNG 1920x1080 em `cenas/` (originais brutos em `cenas/originais-brutos/`).
- 01a–02c (6): Google AI Studio, Nano Banana 2.1, 1376x768; a cota diária acabou depois dessas.
- 03a–05b (10): Gemini web. 03a em 2752x1536; as outras 9 só na prévia de 1024x572 (o botão "Baixar no tamanho original" funcionou só uma vez por script). Ampliadas com lanczos + leve grão: ficam mais macias.
- O Gemini bloqueou novas imagens até 22:25; depois a extensão do Chrome desconectou e não consegui retomar.
- Estilo coerente; sem texto legível, gore ou rosto em close. A página do Diabo (01c) é figura estilizada de iluminura, distante.
- PENDENTES (39): cena-06a, cena-06b, cena-06c, cena-06d, cena-07a, cena-07b, cena-07c, cena-07d, cena-08a, cena-08b, cena-08c, cena-08d, cena-09a, cena-09b, cena-09c, cena-09d, cena-10a, cena-10b, cena-10c, cena-10d, cena-11a, cena-11b, cena-11c, cena-11d, cena-12a, cena-12b, cena-12c, cena-12d, cena-13a, cena-13b, cena-13c, cena-13d, cena-14a, cena-14b, cena-14c, cena-14d, cena-15a, cena-15b, cena-15c. Prompts prontos em `storyboard.json`; fila sugerida: a e c das cenas 6 a 15, depois b e d.
- Thumbnails (3) em `../thumbnails/`, feitas com cenas já geradas + texto nosso.

## Tentativa de retomada (17/11/2026, 02:45–04:00)
Gemini foi aberto e a geração das cenas 06a–15c disparada no navegador (fila a e c, depois b e d), mas a extensão do Chrome desconectou de novo (3 verificações com 60 s de intervalo, lista vazia) e não consegui capturar nenhuma imagem para o disco. Nada novo em cenas/ (continuam 16). Se houve imagens geradas, estão só no histórico do Gemini (chats novos de hoje, prompts "Gere uma imagem em formato 16:9..."); para retomar: reconectar a extensão, abrir esses chats, capturar pelo visualizador (método do LOG acima) e salvar com os nomes do storyboard.json.

## Nova tentativa (17/11/2026, ~04:20–05:30)
Chrome reconectou por poucos segundos, mas caiu de novo a cada chamada longa (7 verificações). Vi no histórico do Gemini 2 chats novos de hoje com prompts das cenas 6 (provavelmente 06a e 06c): `/app/7d7c1052287e9b9e` ("Biblioteca Monástica Medieval em Bohemia") e `/app/ba40579939613f9d` ("Silêncio Monástico na Idade Média"). NÃO foram capturados para o disco. Continuam 16 imagens em cenas/. Para retomar: abrir esses dois chats, capturar pelo visualizador e salvar como EP0002-cena-06a e 06c (confirmar pelo conteúdo), depois seguir a fila.


## Conclusão (17/11/2026, 09:15–09:50)
Com o Mac acordado e o Chrome conectado, as 39 imagens que faltavam (06a a 15c) foram geradas no Gemini web (conta Pro; sem aviso de limite desta vez; fila a e c, depois b e d) e capturadas do visualizador pelo receptor local. Total: 55 de 55, todas PNG 1920x1080 (ampliadas com FFmpeg Lanczos + grão leve; brutos em `originais-brutos/`). Conferidas: 55 arquivos, sem duplicata (hash), sem barras pretas. Contact sheets revisadas: estilo coerente, livro de couro branco com coroa, sem texto legível, sem gore, sem rosto em close; a página do Diabo (07c) é estilizada e distante.
- Resolução: 01a–02c (1376x768) e 03a (2752x1536) melhores; 03b–15c são prévias de 1024x572 ampliadas (mais macias; o download em tamanho original não funcionou por script). Na montagem, evitar zoom forte.
- Olhar com atenção: silhuetas com mãos/cabeça simplificadas (ex.: 08b, 15a); 04d tem escrita abstrata. Nada impede o uso.
- Regerar em tamanho original as 9 macias de 03b–05b: NÃO feito (opcional).
