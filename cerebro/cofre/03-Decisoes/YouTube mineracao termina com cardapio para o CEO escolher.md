---
tipo: decisao
projetos: [Agencia IA Dream]
tags: [youtube, mineracao, especialista-youtube]
criado: 2026-11-16
resumo: Toda mineração do YouTube termina mostrando ao CEO, no chat, miniatura + título + views + inscritos (+ índice, risco) de cada candidato, para ele escolher o próximo vídeo
---
# YouTube: a mineração termina com o "cardápio" para o CEO escolher
- CEO (16/11/2026): "toda vez que minerar tema no YouTube me mostre aqui título e thumb, número de visualizações e número de inscritos, assim posso escolher qual será o próximo vídeo".
- Regra no agente `especialista-youtube`: ao fim de qualquer rodada, gerar o cardápio visual com `ferramentas/youtube/cardapio-mineracao.py` (CSV → folha PNG com miniatura, título e tradução, canal, inscritos, views, índice de explosão, views/dia, data, duração e risco de direitos; baixa só as miniaturas públicas do YouTube), enviar no chat (SendUserFile + resumo em texto), salvar em `entregas/youtube/pesquisa/AAAA-MM-DD/cardapio-mineracao.png/.md` e PARAR até o CEO escolher; só então roteirizar. Números só lidos na tela, com data da coleta.
- Cuidado técnico: CSV com ';' dentro de campo desloca colunas (o script usa nota/status/risco pelas últimas colunas) e títulos com '|' quebram tabela markdown (trocar por '/').
- 1º cardápio gerado para a rodada de 16/11/2026 (7 candidatos). Ver [[YouTube recontar historias mineradas em ingles]] e [[Agencia IA Dream]].
