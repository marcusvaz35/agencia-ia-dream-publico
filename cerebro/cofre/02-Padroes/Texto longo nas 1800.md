---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, frases, retencao, instagram, eduardo]
criado: 2026-11-12
atualizado: 2026-11-29
resumo: 18:00 do Eduardo passa a ter texto LONGO que faz pensar (formato "Já percebeu que..." + lista numerada + fechamento), aprovado pelo CEO antes do vídeo
---
# Texto longo nas 1800

- Pedido do CEO em 12/11/2026, com referência (McDonald's/Netflix/Starbucks/Amazon/Sephora/Spotify → "as grandes marcas constroem o caminho da sua decisão").
- Estrutura: abertura curiosa · 5–7 itens curtos e concretos com o porquê · fechamento que amarra · ~100–170 palavras · texto branco negrito centralizado sobre vídeo escurecido.
- Temas: psicologia de vendas/marcas, negócios e franquias, visão de dono, liderança, dinheiro, fé e trabalho.
- Fluxo: `especialista-instagram` minera (critério da casa) e adapta ao Eduardo → **CEO aprova os textos** → editor gera o vídeo (duração suficiente para leitura).
- Substitui a frase curta das 18:00 descrita em [[Frases 0600 e 1800]]; mantém a regra de letra grande ([[Texto maior nas frases 0600 e 1800]]) dentro do possível.

- Mineração de 12/11: texto longo em PT quase nunca bate o critério da casa (a própria referência teve 128 comentários e 4,7 mil compartilhamentos); o que viraliza é vídeo falado → minerar o **tema** validado e reescrever no formato. Pendentes do CEO: aprovar textos, centralizado × esquerda, vídeo de 6–8 s.

Projetos: [[Agencia IA Dream]]

## Produção (12/11/2026)
Gerar com `uv run --directory ~/.claude/skills/editor-video python ferramentas/frase-sobre-video.py --video "<base>" --texto-longo <arquivo.txt> --dur 8 --loop --saida <mp4>` (texto em .txt, parágrafos separados por linha em branco; fonte automática: a maior que cabe na zona segura, ~42–46 px) + música Sparks via `adicionar-musica.sh` + `video-pronto.mjs`. Textos aprovados ficam em `entregas/.../mineracao/textos-1800/`. Padrão assumido: centralizado e 8 s (CEO não escolheu).

- Lote 20/11–01/12 (15/11/2026): formatos que variam bem — "Sinais de que…", "Coisas que…", "Regras de…", "Já percebeu que…"; 105–130 palavras; cada item com o porquê; trocar "bastam/garante" por "podem/pode virar" (sem promessa); fé de empresas reais só com fato conferido (Alaska Airlines parou cartões de oração em 2012; Forever 21 não confirmado). Textos em entregas/.../mineracao/textos-1800/AAAA-MM-DD-*.txt.
- Produção 15/11: bases claras (jatinho, escritório tijolo, restaurante) pedem escurecimento 0,5 (padrão 0,36) para ficar no brilho médio 68–78 dos que foram ao ar; variar a base por dia (pastas Videos bases para textos: poltrona "reacao 1–6" + A001_*).
- MARGEM (CEO, 15/11/2026): "dê mais margem nas frases longas" — texto longo sempre dentro de x 140–940 e y 230–1530 (zona segura rígida); a letra diminui o necessário (até 32 px).
- **29/11/2026: SUBSTITUÍDO** pelo [[Frase de empresario nas 1800]] (pedido do CEO).
